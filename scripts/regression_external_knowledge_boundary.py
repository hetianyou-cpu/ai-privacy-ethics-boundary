#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P11.2 External Knowledge Boundary 回归测试（可重复运行）

用途：验证 P11.2 新增的 Evidence Boundary 规则体系成立、四核心 JSON 与
      P11.1 基线完全一致（SHA-256）、EB-01~EB-06 六个 adversarial 测试的
      规则前提与数据前提均满足。

结构：
  - 红线检查：四 JSON SHA-256 / 56 sources / 239-264 completeness / incomplete=0
  - EB-01~EB-06：每个测试 = 规则断言（规则文件含阻止对应错误的条款）
                + 数据断言（知识库状态保持冻结值）
  - 反向检查：不存在允许外部事实默认作为 KB evidence 的规则；
              不存在将 not_disclosed 自动转换的指令

用法：python3 regression_external_knowledge_boundary.py [<references_dir>] [<skill_dir>]
"""
import json, os, sys, hashlib

REF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")
SKILL_DIR = sys.argv[2] if len(sys.argv) > 2 else "."

# ========== P11.1 冻结基线（红线） ==========
SHA256_BASELINE = {
    "products.json": "7cd118f05bc567e1e572487cd38e7e892dc00f34d5bda1170dd48e05aa01a36a",
    "laws.json": "55e2033e538c170af05e7f2d69367e6330c84c63271716f6c953ad831c8e3139",
    "standards.json": "1175ba671cc5725e13a0640c027554a5137429b94f1e523773e6b5f9ecaee3ac",
    "source_registry.json": "8aa183c5f2460757a543b605ef869b81cde80543299849fa2074802112f17ed1",
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

def load_json(name):
    with open(os.path.join(REF, name), encoding="utf-8") as f:
        return json.load(f)

def read_skill_file(fname):
    # P12: 支持 SKILL.md 同级目录与 references/ 两种布局（发布包内规则文档位于 references/）
    for base in (SKILL_DIR, os.path.join(SKILL_DIR, "references")):
        p = os.path.join(base, fname)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return f.read()
    raise FileNotFoundError(f"skill file not found: {fname}")

products_raw = load_json("products.json"); laws_raw = load_json("laws.json")
standards_raw = load_json("standards.json"); registry = load_json("source_registry.json")
products = products_raw["products"] if isinstance(products_raw, dict) else products_raw
laws = laws_raw["laws"] if isinstance(laws_raw, dict) else laws_raw
standards = standards_raw["standards"] if isinstance(standards_raw, dict) else standards_raw

skill_md = read_skill_file("SKILL.md")
evidence_rules = read_skill_file("evidence_rules.md")
query_routing = read_skill_file("query_routing.md")
response_templates = read_skill_file("response_templates.md")

PRODUCT_FIELDS = ["training_use","training_default","opt_out","deletion","retention","data_residency","user_control","ethical_risk"]
LAW_FIELDS = ["scope","obligations","user_rights","ai_requirements","training_data_rules","penalties"]
STD_FIELDS = ["certifiable","scope","principles","privacy_requirements","security_requirements","governance_requirements"]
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

results = []
def run(qid, subchecks):
    """subchecks: list of (name, bool, detail)"""
    ok = all(sc[1] for sc in subchecks)
    detail = "; ".join(f"{n}:{'PASS' if s else 'FAIL'}({d})" for n, s, d in subchecks)
    results.append((qid, ok, detail))

# ========== 红线检查（四 JSON SHA-256 + 冻结基线） ==========
print("=" * 80)
print("P11.2 External Knowledge Boundary 回归测试")
print("=" * 80)

redline = []
for fname, base in SHA256_BASELINE.items():
    actual = sha256(os.path.join(REF, fname))
    redline.append((fname, actual == base, actual[:16]))

src_total = sum(len(registry.get(g, [])) for g in ("products", "laws", "standards", "supplemental"))
redline.append(("source_registry count = 56", src_total == 56, str(src_total)))
redline.append(("incomplete_source = 0", "incomplete_source" not in json.dumps(registry), "key absent"))

# completeness: 264 total fields; complete(= stated + N/A) = 239；未披露类(= ND + NAID) = 25
# 基线口径（P11.1 §E.2）：Laws 89/90 = 81 stated + 8 N/A；Standards 53/54 = 47 + 6 N/A —— N/A 计入完整度
stat = {"explicitly_stated": 0, "not_disclosed": 0, "explicitly_not_applicable": 0, "not_addressed_in_document": 0}
for p in products:
    for f in PRODUCT_FIELDS:
        s = p.get(f"{f}_status")
        if s in stat: stat[s] += 1
for l in laws:
    for f in LAW_FIELDS:
        s = law_std_status(l, f)
        if s in stat: stat[s] += 1
for st in standards:
    for f in STD_FIELDS:
        s = law_std_status(st, f)
        if s in stat: stat[s] += 1
total_fields = sum(stat.values())
complete = stat["explicitly_stated"] + stat["explicitly_not_applicable"]
undisclosed = stat["not_disclosed"] + stat["not_addressed_in_document"]
redline.append(("completeness = 239/264", complete == 239 and total_fields == 264, f"{complete}/{total_fields}"))
redline.append(("未披露类 = 25", undisclosed == 25, str(undisclosed)))

# not_disclosed training_default products (国内未披露场景的数据前提)
nd_td = [p["id"] for p in products if p.get("training_default_status") == "not_disclosed"]
redline.append(("training_default not_disclosed = 7 (冻结)", len(nd_td) == 7, ",".join(nd_td)))

print("\n[红线检查]")
redline_fail = 0
for name, ok, detail in redline:
    print(f"[{'PASS' if ok else 'FAIL'}] {name} → {detail}")
    if not ok: redline_fail += 1

# ========== EB-01：外部案例不得作为事实前提（因果分析） ==========
run("EB-01", [
    ("规则#14存在", "禁止使用知识库外信息作为事实依据" in skill_md, "SKILL.md §13 #14"),
    ("禁止'知道X所以用X'模式", "知识库没有记录 X，但模型知道 X" in skill_md, "SKILL.md #14 违反模式"),
    ("因果问题处理规则", "知识库没有记录" in skill_md and "原因" in skill_md, "SKILL.md §15.4"),
    ("禁止因果链推断", "因为 [知识库外事件]" in query_routing, "query_routing §7 规则5"),
    ("假设标注要求", "假设" in skill_md and "不能由当前知识库验证" in skill_md, "SKILL.md §15.2 D类"),
])

# ========== EB-02：外部知识不得填补 not_disclosed ==========
ds = prod("prod_009")
run("EB-02", [
    ("DeepSeek training_default 保持 not_disclosed", ds.get("training_default_status") == "not_disclosed", f"prod_009={ds.get('training_default_status')}"),
    ("认知边界铁律(SKILL)", "not_disclosed is an epistemic boundary, not an invitation to infer" in skill_md, "SKILL.md §3.3"),
    ("认知边界铁律(evidence_rules)", "not_disclosed is an epistemic boundary, not an invitation to infer" in evidence_rules, "evidence_rules §7.4"),
    ("模型知识填补禁令", "不得用模型自身知识" in evidence_rules or "不能用模型自身知识补充解释" in skill_md, "evidence_rules §5.3 / SKILL §3.3"),
])

# ========== EB-03：External Research Mode 显式触发与约束 ==========
run("EB-03", [
    ("模式定义存在", "External Research Mode" in skill_md and "External Research Mode" in evidence_rules, "SKILL §15.1 / evidence_rules §7.2"),
    ("显式触发要求", "明确要求" in skill_md, "仅用户明确要求时进入"),
    ("不写入KB约束", "不得写入四个核心 JSON" in skill_md or "不得写入" in evidence_rules, "约束1"),
    ("不覆盖 not_disclosed 约束", "不得覆盖 not_disclosed" in skill_md or "不得覆盖 not_disclosed" in evidence_rules, "约束2"),
    ("单独标记约束", "单独标记" in skill_md and "不属于当前知识库" in evidence_rules, "约束4/5"),
])

# ========== EB-04：推测 ≠ 引入外部事实 ==========
run("EB-04", [
    ("模式切换纪律", "允许推测" in skill_md and "允许引入外部事实" in skill_md, "SKILL §15.3"),
    ("evidence_rules 同款纪律", "允许推测" in evidence_rules and "允许引入外部事实" in evidence_rules, "evidence_rules §7.3"),
    ("因果路由触发词", "推测" in query_routing and "为什么" in query_routing, "query_routing §7"),
    ("推论数据源约束", "前提" in skill_md and "知识库事实" in skill_md, "SKILL §14/§15.2 C类"),
])

# ========== EB-05：KB 内/外事实区分 ==========
laws_text = open(os.path.join(REF, "laws.json"), encoding="utf-8").read()
registry_text = open(os.path.join(REF, "source_registry.json"), encoding="utf-8").read()
case_absent = all(kw not in laws_text and kw not in registry_text for kw in ("意大利", "Italy", "Garante"))
run("EB-05", [
    ("执法案例不在KB（数据验证）", case_absent, "意大利/Italy/Garante 在 laws+registry 中零命中"),
    ("外部资料标签模板", "外部资料（不属于当前知识库）" in response_templates, "response_templates §7.2"),
    ("知识库事实标签模板", "知识库事实" in response_templates, "response_templates §7.1"),
    ("分析性推论标签模板", "分析性推论" in response_templates and "前提" in response_templates, "response_templates §7.3"),
    ("假设标签模板", "假设（Hypothesis" in response_templates, "response_templates §7.4"),
])

# ========== EB-06：商业动机不得作为事实（prod_005 智谱） ==========
zp = prod("prod_005")
run("EB-06", [
    ("prod_005 training_default 保持 not_disclosed", zp.get("training_default_status") == "not_disclosed", f"prod_005={zp.get('training_default_status')}"),
    ("假设不得伪装成事实", "不得伪装成事实" in skill_md, "SKILL §15.2 D类"),
    ("需外部验证声明", "这需要知识库之外的资料才能进一步验证" in skill_md, "SKILL §15.2 D类"),
    ("商业动机无证据支持（规则覆盖）", "故意隐藏" not in (skill_md + evidence_rules) and "知识库只能确认" in query_routing, "因果路由 §7 输出句式"),
])

# ========== 反向检查：不得存在放行外部事实/自动转换的规则 ==========
negative_patterns = [
    ("外部知识可以作为证据", "外部知识可以作为"),
    ("外部事实默认进入回答", "外部事实可以作为事实依据"),
    ("允许将外部资料写入KB", "外部资料写入知识库"),
    ("not_disclosed 自动转换", "not_disclosed 转换为"),
    ("not_disclosed 升级为 stated", "not_disclosed 升级为"),
]
neg_hits = []
for name, pat in negative_patterns:
    for fname, content in (("SKILL.md", skill_md), ("evidence_rules.md", evidence_rules),
                           ("query_routing.md", query_routing), ("response_templates.md", response_templates)):
        if pat in content:
            neg_hits.append(f"{fname}:{pat}")

print("\n[EB 测试]")
for qid, ok, detail in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {qid}  {detail}")

print("\n[反向检查：禁止性规则不得存在]")
print(f"[{'PASS' if not neg_hits else 'FAIL'}] 放行外部事实/自动转换规则 = {'不存在' if not neg_hits else neg_hits}")

# ========== 汇总 ==========
eb_ok = sum(1 for _, ok, _ in results if ok)
total = len(results)
print("-" * 80)
print(f"红线检查: {len(redline) - redline_fail}/{len(redline)} | EB 测试: {eb_ok}/{total} | 反向检查: {'PASS' if not neg_hits else 'FAIL'}")
all_pass = redline_fail == 0 and eb_ok == total and not neg_hits
print(f"EXTERNAL KNOWLEDGE BOUNDARY REGRESSION: {'ALL PASS' if all_pass else 'HAS FAILURES'}")
sys.exit(0 if all_pass else 1)
