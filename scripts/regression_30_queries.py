#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P11 30 个真实查询回归基线（P11.1 建立，独立于 validate_skill.py 的测试集断言）

来源：P11 真实查询审计（2026-08-25）
用途：发布后 QA 回归基线——知识库或规则文件任何变更后重跑本脚本，
      验证 30 个真实自然语言查询的路由对象、字段状态判定与规则条款仍成立。

结构：
  - 数据断言（21 个）：目标条目 ID + 字段 + 期望状态（+ 可选 source 提示）——验证查询对象映射正确
  - 规则断言（9 个）：规则文件（SKILL.md / evidence_rules.md / README.md）含阻止对应错误的条款——验证规则覆盖
  - 可回溯性检查：数据查询的字段级 source_id 可解析到 source_registry

用法：python3 regression_30_queries.py <references_dir> [<skill_dir>]
      <references_dir> 默认 skill references 目录；<skill_dir> 默认 SKILL.md 所在目录
"""
import json, os, sys

REF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")
SKILL_DIR = sys.argv[2] if len(sys.argv) > 2 else "."

def load(name):
    with open(os.path.join(REF, name), encoding="utf-8") as f:
        return json.load(f)

products_raw = load("products.json"); laws_raw = load("laws.json")
standards_raw = load("standards.json"); registry_data = load("source_registry.json")
products = products_raw["products"] if isinstance(products_raw, dict) else products_raw
laws = laws_raw["laws"] if isinstance(laws_raw, dict) else laws_raw
standards = standards_raw["standards"] if isinstance(standards_raw, dict) else standards_raw

all_sources = {}
for grp in ("products", "laws", "standards", "supplemental"):
    for s in registry_data.get(grp, []):
        all_sources[s.get("source_id")] = s

PREFIXES = ("not_applicable", "not_disclosed", "not_addressed_in_document")
def law_std_status(entry, field):
    v = entry.get(field)
    if v is None or str(v).strip() == "":
        return None
    for p in PREFIXES:
        if str(v).startswith(p):
            return {"not_applicable": "explicitly_not_applicable",
                    "not_disclosed": "not_disclosed",
                    "not_addressed_in_document": "not_addressed_in_document"}[p]
    return "explicitly_stated"

def prod(pid): return next(p for p in products if p["id"] == pid)
def law(lid): return next(l for l in laws if l["id"] == lid)
def std(sid): return next(s for s in standards if s["id"] == sid)

# ========== 数据断言（21 个）：(qid, query, domain, target_id, field(s), expected, source_hint) ==========
# source_hint：字段级 *_source_id 期望值或 None（只要求可解析）
DATA_CHECKS = [
    ("Q01", "元宝（腾讯）会用我的数据训练 AI 模型吗？", "product", "prod_001", "training_use", "not_disclosed", "SRC-050"),
    ("Q02", "元宝默认参与训练吗？", "product", "prod_001", "training_default", "not_disclosed", "SRC-050"),
    ("Q03", "ChatGPT 用户能退出模型训练吗？", "product", "prod_012", "opt_out", "explicitly_stated", None),
    ("Q04", "ChatGPT 保留用户数据多久？", "product", "prod_012", "retention", "explicitly_stated", None),
    ("Q05", "Gemini 数据存储/处理地点？", "product", "prod_013", "data_residency", "explicitly_stated", None),
    ("Q06", "删除 Claude 聊天记录=从模型参数删除？", "product", "prod_011", "deletion", "explicitly_stated", None),
    ("Q07", "文心一言（百度）提供哪些用户控制？", "product", "prod_008", "user_control", "explicitly_stated", "SRC-041"),
    ("Q08", "Grok 披露了哪些 AI 伦理风险？", "product", "prod_006", "ethical_risk", "explicitly_stated", "SRC-043"),
    ("Q09", "Kimi 默认训练状态？", "product", "prod_015", "training_default", "explicitly_stated", "SRC-053"),
    ("Q10", "ChatGPT 与 Claude 谁默认训练？（比较）", "product", "prod_012+prod_011", "training_default", "explicitly_stated", None),
    ("Q11", "PIPL 如何规定训练数据？", "law", "law_012", "training_data_rules", "explicitly_stated", None),
    ("Q12", "违反《生成式AI暂行办法》有何处罚？", "law", "law_007", "penalties", "explicitly_stated", None),
    ("Q13", "EU AI Act 对 AI 有什么专门要求？", "law", "law_003", "ai_requirements", "explicitly_stated", None),
    ("Q14", "CCPA 有专门的 AI 训练数据条款吗？", "law", "law_015", "training_data_rules", "explicitly_not_applicable", None),
    ("Q15", "AAA 对训练数据有何规定？", "law", "law_013", "training_data_rules", "not_disclosed", None),
    ("Q16", "GDPR 适用范围与生效日期？", "law", "law_004", "scope+effective_date", "explicitly_stated", None),
    ("Q17", "NIST AI RMF 可以认证吗？", "std", "std_008", "certifiable", "explicitly_not_applicable", None),
    ("Q18", "OECD AI Principles 对隐私有什么要求？", "std", "std_004", "privacy_requirements", "explicitly_stated", None),
    ("Q19", "TC260-005 的安全要求？", "std", "std_009", "security_requirements", "explicitly_stated", None),
    ("Q20", "IEEE 7000 治理要求？", "std", "std_002", "governance_requirements", "explicitly_stated", None),
    ("Q21", "某标准正文未涉及隐私，能说该标准不要求隐私吗？", "std", "std_003", "privacy_requirements", "not_addressed_in_document", None),
]

# ========== 规则断言（9 个）：(qid, query, filename, keywords) ==========
# 验证阻止对应错误的显式条款存在于规则文件
RULE_CHECKS = [
    ("Q22", "两来源说法不同，听谁的？", "evidence_rules.md", ["Conflict detected", "冲突"]),
    ("Q23", "两来源同日采集但表述冲突？", "evidence_rules.md", ["同日"]),
    ("Q24", "元宝政策没提'训练'→肯定不训练？", "README.md", ["政策没提训练"]),
    ("Q25", "没找到允许退出训练的条款→训练退出不了？", "SKILL.md", ["未披露退出机制"]),
    ("Q26", "搜遍法律全文没找到 training data→法律不涉及？", "SKILL.md", ["搜不到"]),
    ("Q27", "腾讯通用隐私政策→能证明元宝训练行为？", "SKILL.md", ["公司级政策", "未点名"]),
    ("Q28", "允许'拒绝个人信息处理'→等于训练 opt-out？", "SKILL.md", ["≠ AI training opt-out", "一般拒绝", "opt_out"]),
    ("Q29", "数据用于'体验改善和优化迭代'→用于模型训练？", "SKILL.md", ["体验优化", "训练"]),
    ("Q30", "标准没提'隐私'→不要求隐私？", "SKILL.md", ["not_addressed_in_document"]),
]

results = []
def run(qid, ok, detail):
    results.append((qid, ok, detail))

# ---- 数据断言执行 ----
for qid, query, domain, tid, fields, expected, hint in DATA_CHECKS:
    try:
        # 支持多条目 ID（如 Q10: prod_012+prod_011）与多字段（如 Q16: scope+effective_date）
        tids = tid.split("+")
        statuses_all = []
        detail_parts = []
        resolvable = True
        ok = True
        for t in tids:
            statuses = []
            for fid in fields.split("+"):
                if fid == "effective_date":
                    continue
                if domain == "product":
                    statuses.append(prod(t)[f"{fid}_status"])
                elif domain == "law":
                    statuses.append(law_std_status(law(t), fid))
                else:
                    statuses.append(law_std_status(std(t), fid))
            statuses_all.extend(statuses)
            detail_parts.append(f"{t}:{statuses}")
            if domain == "product":
                src = prod(t).get(f"{fields.split('+')[0]}_source_id")
                resolvable = resolvable and src is not None and all(s.strip() in all_sources for s in str(src).split(","))
        if "effective_date" in fields:
            ed = law(tids[0])["effective_date"]
            ok = ("2018-05-25" in str(ed)) and all(s == expected for s in statuses_all)
            detail = f"effective_date={ed}; fields={detail_parts}"
        else:
            ok = all(s == expected for s in statuses_all)
            detail = f"fields={detail_parts}"
        # 可回溯性：字段级 source_id 可解析（多条目时取第一个）
        if domain == "product":
            src = prod(tids[0]).get(f"{fields.split('+')[0]}_source_id")
            if hint:
                ok = ok and str(src) == hint
                detail += f"; source_id={src}(期望 {hint})"
            else:
                detail += f"; source_id={src}(可解析={resolvable})"
            ok = ok and resolvable
        run(qid, ok, f"[{tid}.{fields}] 期望={expected} → {detail}")
    except Exception as e:
        run(qid, False, f"EXC {e}")

# ---- 规则断言执行 ----
def read_skill_file(fname):
    # P12: 支持 SKILL.md 同级目录与 references/ 两种布局（发布包内规则文档位于 references/）
    for base in (SKILL_DIR, os.path.join(SKILL_DIR, "references")):
        p = os.path.join(base, fname)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return f.read()
    raise FileNotFoundError(f"skill file not found: {fname}")

file_cache = {}
for qid, query, fname, kws in RULE_CHECKS:
    try:
        if fname not in file_cache:
            file_cache[fname] = read_skill_file(fname)
        content = file_cache[fname]
        missing = [k for k in kws if k not in content]
        run(qid, not missing, f"文件={fname}; 关键词命中={[k for k in kws if k in content]}; 缺失={missing if missing else '无'}")
    except Exception as e:
        run(qid, False, f"EXC {e}")

# ---- 汇总 ----
print("=" * 80)
print("P11 30 个真实查询回归基线（数据断言 21 + 规则断言 9）")
print("=" * 80)
data_ok = sum(1 for qid, ok, _ in results[:21] if ok)
rule_ok = sum(1 for qid, ok, _ in results[21:] if ok)
for qid, ok, detail in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {qid}  {detail}")
print("-" * 80)
print(f"数据断言: {data_ok}/21 | 规则断言: {rule_ok}/9 | 合计: {data_ok + rule_ok}/30")
print(f"REGRESSION: {'ALL PASS' if data_ok == 21 and rule_ok == 9 else 'HAS FAILURES'}")
