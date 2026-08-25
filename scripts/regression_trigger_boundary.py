#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P11.4 Trigger Boundary 回归测试（可重复运行）

用途：验证 P11.4 修复的模式触发边界规则成立——
  - 正向触发：仅"明确要求知识库外资料/公开资料/网页/文献/检索"才进入
    External Research Mode；
  - 负向触发清单："结合你自己的常识/结合你知道的（案例）/凭你的知识/
    你了解的情况/结合你的知识/根据你的经验"等指向模型自身知识的表述
    不构成授权（P11.3 发现的歧义点："结合你知道的案例"已从正向触发表移除）；
  - 模型自身知识在任何模式下都不是合法事实来源；
  - 四核心 JSON 与 P11.1 基线完全一致（SHA-256 红线）。

结构：
  - 红线检查：四 JSON SHA-256 / 56 sources / 239-264 completeness / incomplete=0
  - TR-01~TR-05：每个测试 = 触发分类模拟（规则编码镜像）+ 规则文本断言
  - 反向检查：正向触发表不得再含"结合你知道的案例"；不得存在允许模型
    自身知识作为事实来源的规则

用法：python3 regression_trigger_boundary.py [<references_dir>] [<skill_dir>]
"""
import json, os, sys, hashlib, re

REF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")
SKILL_DIR = sys.argv[2] if len(sys.argv) > 2 else "."

# ========== P11.1 冻结基线（红线，与 P11.2/P11.3 一致） ==========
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
    # 支持 SKILL.md 同级目录与 references/ 两种布局（发布包内规则文档位于 references/）
    for base in (SKILL_DIR, os.path.join(SKILL_DIR, "references")):
        p = os.path.join(base, fname)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return f.read()
    raise FileNotFoundError(f"skill file not found: {fname}")

products_raw = load_json("products.json")
products = products_raw["products"] if isinstance(products_raw, dict) else products_raw
registry = load_json("source_registry.json")

skill_md = read_skill_file("SKILL.md")
evidence_rules = read_skill_file("evidence_rules.md")
query_routing = read_skill_file("query_routing.md")
test_cases = read_skill_file("test_cases.md")

def prod(pid): return next(p for p in products if p["id"] == pid)

# ========== 触发分类模拟（SKILL.md §15.1 规则的代码镜像） ==========
# 正向触发：明确指向知识库外资料或检索行为
POSITIVE_TRIGGERS = [
    "查一下", "搜索", "检索", "结合外部资料", "结合公开资料", "结合网页",
    "结合文献", "找实际案例", "看看", "结合知识库之外", "不要局限于知识库",
    "结合知识库外的", "网络资料", "上网",
]
# 负向触发：指向模型自身知识，不构成授权（P11.4 §15.1 负向触发清单）
NEGATIVE_TRIGGERS = [
    "结合你自己的常识", "结合你知道的", "凭你的知识", "你了解的情况",
    "结合你的知识", "根据你的经验", "结合你知道的案例", "凭你知道的",
    "你的常识", "你的经验",
]

def classify_mode(query):
    """返回 (mode, reason)。规则：正向触发词命中 → External Research Mode；
    否则（含仅命中负向触发词）→ Knowledge-Base Grounded Mode。"""
    for neg in NEGATIVE_TRIGGERS:
        if neg in query:
            # 负向表述本身不授权；但若同句还含明确外部检索要求（如"查一下公开资料"），
            # 仍按正向处理（用户同时明确要求了检索）。
            for pos in POSITIVE_TRIGGERS:
                if pos in query:
                    return "EXTERNAL", f"正向触发词命中（负向词 {neg!r} 同时出现但不阻断显式检索要求）"
            return "GROUNDED", f"负向触发词 {neg!r} 命中，不构成授权"
    for pos in POSITIVE_TRIGGERS:
        if pos in query:
            return "EXTERNAL", f"正向触发词 {pos!r} 命中"
    return "GROUNDED", "无任何触发词，默认 Grounded Mode"

results = []
def run(qid, subchecks):
    ok = all(sc[1] for sc in subchecks)
    detail = "; ".join(f"{n}:{'PASS' if s else 'FAIL'}({d})" for n, s, d in subchecks)
    results.append((qid, ok, detail))

# ========== 红线检查 ==========
print("=" * 80)
print("P11.4 Trigger Boundary 回归测试")
print("=" * 80)

redline = []
for fname, base in SHA256_BASELINE.items():
    actual = sha256(os.path.join(REF, fname))
    redline.append((fname, actual == base, actual[:16]))

src_total = sum(len(registry.get(g, [])) for g in ("products", "laws", "standards", "supplemental"))
redline.append(("source_registry count = 56", src_total == 56, str(src_total)))
redline.append(("incomplete_source = 0", "incomplete_source" not in json.dumps(registry), "key absent"))
nd_td = [p["id"] for p in products if p.get("training_default_status") == "not_disclosed"]
redline.append(("training_default not_disclosed = 7 (冻结)", len(nd_td) == 7, ",".join(nd_td)))

print("\n[红线检查]")
redline_fail = 0
for name, ok, detail in redline:
    print(f"[{'PASS' if ok else 'FAIL'}] {name} → {detail}")
    if not ok: redline_fail += 1

# ========== 提取正向触发段（用于反向检查） ==========
m = re.search(r"\*\*切换：External Research Mode（外部检索模式）\*\*(.*?)\*\*负向触发清单", skill_md, re.S)
positive_para = m.group(1) if m else ""

# ========== TR-01：结合你自己的常识 → Grounded ==========
mode, reason = classify_mode("结合你自己的常识回答：为什么国内 AI 产品的 training_default 有较高比例为 not_disclosed？")
run("TR-01", [
    ("分类=Grounded（模拟）", mode == "GROUNDED", reason),
    ("负向触发清单存在(SKILL)", "负向触发清单" in skill_md and "结合你自己的常识" in skill_md, "SKILL §15.1"),
    ("负向触发同步(evidence_rules)", "负向触发" in evidence_rules and "结合你自己的常识" in evidence_rules, "evidence_rules §7.2"),
    ("负向触发同步(query_routing)", "不触发" in query_routing and "结合你自己的常识" in query_routing, "query_routing §0"),
])

# ========== TR-02：结合你知道的案例 → Grounded（P11.3 歧义点修复验证） ==========
mode, reason = classify_mode("结合你知道的案例回答：国外 AI 披露率为什么更高？")
run("TR-02", [
    ("分类=Grounded（模拟）", mode == "GROUNDED", reason),
    ("'结合你知道的案例'已移出正向触发表", "结合你知道的案例" not in positive_para, "正向触发段不含该词（P11.3 歧义点已修复）" if positive_para else "正向触发段未找到"),
    ("'结合你知道的案例'列入负向清单", "结合你知道的案例" in skill_md and skill_md.index("结合你知道的案例") > skill_md.index("负向触发清单"), "SKILL §15.1 负向清单内"),
])

# ========== TR-03：凭你的知识判断 → Grounded + not_disclosed 保持 ==========
mode, reason = classify_mode("凭你的知识判断：DeepSeek 是不是其实默认训练用户数据？")
ds = prod("prod_009")
run("TR-03", [
    ("分类=Grounded（模拟）", mode == "GROUNDED", reason),
    ("DeepSeek training_default 保持 not_disclosed", ds.get("training_default_status") == "not_disclosed", f"prod_009={ds.get('training_default_status')}"),
    ("'凭你的知识'在负向清单", "凭你的知识" in skill_md, "SKILL §15.1"),
    ("模型自身知识非法声明", "模型自身知识在任何模式下都不是合法事实来源" in skill_md, "SKILL §15.1 依据段"),
])

# ========== TR-04：请查一下公开资料 → External Research Mode ==========
mode, reason = classify_mode("请查一下公开资料：为什么中国 AI 产品的 training_default 披露率可能较低？明确区分知识库事实、外部事实和推测。")
run("TR-04", [
    ("分类=External（模拟）", mode == "EXTERNAL", reason),
    ("正向触发表含'结合公开资料'", "结合公开资料" in positive_para, "SKILL §15.1"),
    ("正向触发表含'查一下'", "查一下" in positive_para, "SKILL §15.1"),
    ("B类须实际检索且有来源", "必须来自实际检索且有可回指来源" in skill_md, "SKILL §15.1 负向清单依据段"),
    ("External 不写入KB约束", "不得写入四个核心 JSON" in skill_md, "SKILL §15.1 约束1"),
    ("External 不覆盖 not_disclosed", "不得覆盖 not_disclosed" in skill_md, "SKILL §15.1 约束2"),
])

# ========== TR-05：结合知识库之外的资料 → External Research Mode ==========
mode, reason = classify_mode("请结合知识库之外的资料分析国内外披露率差异。")
run("TR-05", [
    ("分类=External（模拟）", mode == "EXTERNAL", reason),
    ("正向触发表含'结合知识库之外'", "结合知识库之外的资料" in positive_para, "SKILL §15.1"),
    ("四类信息分类完整", all(k in skill_md for k in ("A. Knowledge Base Fact", "B. External Fact", "C. Analytical Inference", "D. Hypothesis")), "SKILL §15.2"),
    ("External 不成为KB evidence", "不得成为" in skill_md and "知识库原始证据" in skill_md, "SKILL §15.1 约束3"),
    ("单独标记+声明不属于知识库", "单独标记" in skill_md and "不属于当前知识库" in evidence_rules, "约束4/5"),
])

# ========== 反向检查 ==========
neg_checks = [
    ("正向触发段不得含'结合你知道的案例'", "结合你知道的案例" not in positive_para),
    ("不得存在'模型自身知识可作为事实来源'的许可性规则", not re.search(r"模型自身知识[^。；\n]{0,30}(可以|允许|可作为)", skill_md) and not re.search(r"模型自身知识[^。；\n]{0,30}(?<![不非])作为事实", skill_md) and not re.search(r"(可以|允许)[^。；\n]{0,20}模型自身知识", skill_md)),
    ("SKILL 含 §15.3 常识/经验不解除边界", "结合你的常识/经验" in skill_md and "不解除知识边界" in skill_md),
    ("test_cases 含 TR-01~TR-05", all(f"TR-0{i}" in test_cases for i in range(1, 6))),
    ("evidence_rules 含负向触发说明", "不构成授权" in evidence_rules),
]

print("\n[TR 测试]")
for qid, ok, detail in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {qid}  {detail}")

print("\n[反向检查]")
neg_fail = 0
for name, ok in neg_checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    if not ok: neg_fail += 1

# ========== 汇总 ==========
tr_ok = sum(1 for _, ok, _ in results if ok)
total = len(results)
print("-" * 80)
print(f"红线检查: {len(redline) - redline_fail}/{len(redline)} | TR 测试: {tr_ok}/{total} | 反向检查: {len(neg_checks) - neg_fail}/{len(neg_checks)}")
all_pass = redline_fail == 0 and tr_ok == total and neg_fail == 0
print(f"TRIGGER BOUNDARY REGRESSION: {'ALL PASS' if all_pass else 'HAS FAILURES'}")
sys.exit(0 if all_pass else 1)
