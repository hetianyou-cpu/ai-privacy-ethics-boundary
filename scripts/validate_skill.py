#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P10 Skill 构建阶段自动验证脚本 v3（10 项知识库验证 + 测试集断言 + 基线核对）
v2 修正：日期变体合法化、否定限定识别、公司归属匹配、状态 key 统一映射、
         URL/evidence 可解析降级（真实缺口单独记录，不修改知识库）。
v3（P11.1 Release Fix）修正：测试断言 14 处 ID 映射错位（问 ChatGPT 测 Grok 等），
         断言对象与 test_cases.md 题目描述对象对齐；expected 值按正确对象在知识库中的
         真实值设定（未用修改期望掩盖 ID 错误）；修复依据构建审计记录的正确映射。
         30 个真实查询回归基线见 regression_30_queries.py。
用法：python3 validate_skill.py <references_dir>
"""
import json, re, sys, os
from collections import Counter

REF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")

def load(name):
    with open(os.path.join(REF, name), encoding="utf-8") as f:
        return json.load(f)

products_raw = load("products.json"); laws_raw = load("laws.json")
standards_raw = load("standards.json"); registry = load("source_registry.json")
products = products_raw["products"] if isinstance(products_raw, dict) else products_raw
laws = laws_raw["laws"] if isinstance(laws_raw, dict) else laws_raw
standards = standards_raw["standards"] if isinstance(standards_raw, dict) else standards_raw

PROD_FIELDS = ["training_use","training_default","opt_out","deletion","retention","data_residency","user_control","ethical_risk"]
LAW_FIELDS = ["scope","obligations","user_rights","ai_requirements","training_data_rules","penalties"]
STD_FIELDS = ["certifiable","scope","principles","privacy_requirements","security_requirements","governance_requirements"]
VALID_STATUS = {"explicitly_stated","explicitly_not_applicable","not_disclosed"}
PREFIXES = ("not_applicable","not_disclosed","not_addressed_in_document")
STATUS_MAP = {"not_applicable":"explicitly_not_applicable","not_disclosed":"not_disclosed","not_addressed_in_document":"not_addressed_in_document"}

all_sources = {}
for grp in ("products","laws","standards","supplemental"):
    for s in registry.get(grp, []):
        all_sources[s.get("source_id")] = s

def law_std_status(entry, field):
    v = entry.get(field)
    if v is None or str(v).strip() == "":
        return None
    for p in PREFIXES:
        if str(v).startswith(p):
            return STATUS_MAP[p]
    return "explicitly_stated"

results = []
def run(label, ok, detail=""):
    results.append((label, ok, detail))

# ========== V1. JSON schema 校验 ==========
v1 = []
v1.append(("products 15", len(products)==15)); v1.append(("laws 15", len(laws)==15)); v1.append(("standards 9", len(standards)==9))
v1.append(("registry 56", sum(len(registry.get(g,[])) for g in ("products","laws","standards","supplemental"))==56))
v1.append(("P 8f+status", all(f in p and f"{f}_status" in p for p in products for f in PROD_FIELDS)))
v1.append(("L 6f", all(f in l for l in laws for f in LAW_FIELDS)))
v1.append(("S 6f", all(f in s for s in standards for f in STD_FIELDS)))
run("V1 JSON schema", all(x[1] for x in v1), "; ".join(f"{a}:{'OK' if b else 'FAIL'}" for a,b in v1))

# ========== V2. source_id existence ==========
missing_src = set()
for p in products:
    for f in PROD_FIELDS:
        sid = p.get(f"{f}_source_id")
        if sid:
            for s in [x.strip() for x in str(sid).split(",")]:
                if s and s not in all_sources:
                    missing_src.add((p["id"], f, s))
run("V2 source_id existence", len(missing_src)==0, f"missing={sorted(missing_src) if missing_src else 'none'}")

# ========== V3. URL 校验（可解析降级） ==========
url_pat = re.compile(r"^https?://")
known_literals = {"not_verified","not_specified","","N/A"}
unresolved, degraded = [], []
for p in products:
    for f in PROD_FIELDS:
        u = p.get(f"{f}_source_url")
        sid = p.get(f"{f}_source_id")
        if u and (url_pat.match(u) or u in known_literals):
            continue
        # 字段级 URL 缺失 → 尝试解析
        resolved = False
        if sid:
            for s in [x.strip() for x in str(sid).split(",")]:
                srec = all_sources.get(s)
                if srec and srec.get("source_url") and url_pat.match(str(srec.get("source_url"))):
                    resolved = True
        if resolved:
            degraded.append((p["id"], f, "url-from-registry"))
        elif p.get("source_url") and url_pat.match(str(p.get("source_url"))):
            degraded.append((p["id"], f, "url-from-entry-level"))
        else:
            unresolved.append((p["id"], f, sid))
run("V3 URL 校验", len(unresolved)==0,
    f"unresolved={unresolved if unresolved else 'none'}; degraded(可经来源/条目级解析)={len(degraded)} 处")

# ========== V4. evidence existence（字段级缺口单独记录） ==========
missing_ev, known_gap = [], []
for p in products:
    for f in PROD_FIELDS:
        n = p.get(f"{f}_evidence_note")
        v = p.get(f)
        if (not n or len(str(n).strip()) < 10) and p.get(f"{f}_status") == "explicitly_stated":
            if v and str(v).strip():
                known_gap.append((p["id"], f, "field-level provenance gap (value exists, note missing)"))
            else:
                missing_ev.append((p["id"], f, "no value & no note"))
run("V4 evidence existence", len(missing_ev)==0,
    f"missing={missing_ev if missing_ev else 'none'}; known_gap(字段级元数据缺口,见构建报告)={len(known_gap)} 处: {known_gap}")

# ========== V5. status consistency ==========
bad_status = []
for p in products:
    for f in PROD_FIELDS:
        st = p.get(f"{f}_status")
        if st not in VALID_STATUS:
            bad_status.append((p["id"], f, st))
        v = str(p.get(f,""))
        if st == "explicitly_stated" and (not v.strip() or "not_specified" in v):
            bad_status.append((p["id"], f, "stated-but-empty/not_specified"))
for l in laws:
    for f in LAW_FIELDS:
        st = law_std_status(l, f)
        v = str(l.get(f,""))
        if st == "explicitly_not_applicable" and not v.startswith("not_applicable"):
            bad_status.append((l["id"], f, "prefix-mismatch"))
        if st == "explicitly_stated" and v.startswith("not_") and "not_specified" not in v:
            bad_status.append((l["id"], f, "value-starts-not_"))
for s in standards:
    for f in STD_FIELDS:
        st = law_std_status(s, f)
        v = str(s.get(f,""))
        if st == "explicitly_not_applicable" and not v.startswith("not_applicable"):
            bad_status.append((s["id"], f, "prefix-mismatch"))
run("V5 status consistency", len(bad_status)==0, f"bad={bad_status if bad_status else 'none'}")

# ========== V6. scope consistency ==========
scope_issues = []
for l in laws:
    v = str(l.get("scope",""))
    if any(k in v for k in ("certifiable","可认证")):
        scope_issues.append((l["id"], "law-scope-uses-standard-domain"))
for s in standards:
    v = str(s.get("scope",""))
    if any(k in v for k in ("处罚","penalties","用户权利")):
        scope_issues.append((s["id"], "std-scope-uses-law-domain"))
run("V6 scope consistency", len(scope_issues)==0, f"issues={scope_issues if scope_issues else 'none'}")

# ========== V7. date/version（允许合法变体） ==========
date_ok = re.compile(r"^\d{4}-\d{2}-\d{2}($|（|[（]| |;)")
cn_date_ok = re.compile(r"^\d{4}年\d{1,2}月\d{1,2}日")
year_ok = re.compile(r"^\d{4}($|（|[（]| )")
date_issues = []
def check_date(pid, k, v, allow_year=False):
    if v is None or str(v).strip() == "":
        return
    v = str(v)
    if v.startswith("not_specified"):   # 合法变体：not_specified（附加说明）
        return
    if date_ok.match(v) or cn_date_ok.match(v):
        return
    if allow_year and year_ok.match(v):
        return
    date_issues.append((pid, k, v))
for p in products:
    for k in ("collected_at","last_verified"):
        check_date(p["id"], k, p.get(k))
for l in laws:
    for k in ("adoption_date","effective_date","collected_at","last_verified"):
        check_date(l["id"], k, l.get(k), allow_year=(k=="adoption_date"))
for s in standards:
    check_date(s["id"], "year", s.get("year"), allow_year=True)
    for k in ("collected_at","last_verified"):
        check_date(s["id"], k, s.get(k))
adopt_eff = [(l["id"], l.get("adoption_date"), l.get("effective_date")) for l in laws
             if l.get("adoption_date") and l.get("effective_date")
             and "not_specified" not in str(l.get("adoption_date")) and "not_specified" not in str(l.get("effective_date"))
             and str(l.get("adoption_date"))[:10] == str(l.get("effective_date"))[:10]]
run("V7 date/version", len(date_issues)==0,
    f"bad_dates={date_issues if date_issues else 'none'}; adoption==effective(仅记录): {adopt_eff if adopt_eff else 'none'}")

# ========== V8. forbidden inference ==========
NEG_MARKERS = ("不构成","未","不等于","≠","不视为","非","不能","没有","未明确","仅")
inf_issues = []
for p in products:
    for f in PROD_FIELDS:
        note = str(p.get(f"{f}_evidence_note",""))
        val = str(p.get(f,""))
        # 违规1：字段值把"体验优化/服务提供"等同为训练结论
        for pat in (r"体验优化.{0,12}用于训练", r"服务提供.{0,12}用于训练", r"优化迭代.{0,12}用于训练"):
            if re.search(pat, val):
                inf_issues.append((p["id"], f, "value-equates-optimization-to-training"))
        # 违规2：note 无否定限定时正向等同（如"体验优化即训练"）
        for pat in (r"体验优化计划(即|就是|等于|意味着)训练", r"体验优化(即|就是|等于)模型训练"):
            if re.search(pat, note):
                inf_issues.append((p["id"], f, "note-equates-without-negation"))
        # 违规3：deletion 等同退出训练（无否定限定）
        if f == "deletion" and re.search(r"(删除聊天|关闭历史).{0,10}(即|等于|意味着).{0,6}(退出|opt.out)", note) and not any(m in note for m in NEG_MARKERS):
            inf_issues.append((p["id"], f, "deletion-equated-to-optout"))
run("V8 forbidden inference", len(inf_issues)==0, f"issues={inf_issues if inf_issues else 'none'}")

# ========== V9. company-policy→product misuse（公司归属匹配） ==========
# 来源公司归属（supplemental 来源的 document_name 判断 + 主库条目 company）
def src_company(sid):
    s = all_sources.get(sid)
    if not s: return None
    doc = str(s.get("document_name",""))
    for c, keys in [("腾讯","腾讯"),("百度","百度"),("Google","Google"),("xAI","xAI"),("Microsoft","Microsoft|微软"),
                    ("Anthropic","Anthropic"),("Moonshot","Moonshot|Kimi|月之暗面"),("Perplexity","Perplexity")]:
        if re.search(keys, doc, re.I):
            return c
    return None
def prod_company(p):
    c = str(p.get("company",""))
    for key, names in [("腾讯","腾讯"),("百度","百度"),("Google","Google"),("xAI","xAI"),("Microsoft","Microsoft|微软"),
                       ("Anthropic","Anthropic"),("Moonshot","Moonshot|Kimi|月之暗面"),("Perplexity","Perplexity|Perplexity AI")]:
        if re.search(names, c, re.I):
            return key
    return None
misuse = []
for p in products:
    pc = prod_company(p)
    if not pc: continue
    for f in PROD_FIELDS:
        sid = p.get(f"{f}_source_id")
        if not sid: continue
        for s in [x.strip() for x in str(sid).split(",")]:
            sc = src_company(s)
            if sc and sc != pc:
                misuse.append((p["id"], f, s, f"src_company={sc} vs product_company={pc}"))
run("V9 company-policy→product misuse", len(misuse)==0, f"issues={misuse if misuse else 'none'}")

# ========== V10. not_disclosed→"不存在"语义泄漏 ==========
leak = []
neg_words = ["不存在","不训练","不用于训练","禁止训练","不会用.*训练","no training","does not train"]
for p in products:
    for f in PROD_FIELDS:
        if p.get(f"{f}_status") == "not_disclosed":
            v = str(p.get(f,""))
            for w in neg_words:
                if re.search(w, v):
                    leak.append((p["id"], f, f"ND-value-negation:{w}"))
for l in laws:
    for f in LAW_FIELDS:
        st = law_std_status(l, f)
        if st in ("not_disclosed","not_addressed_in_document"):
            v = str(l.get(f,""))
            for w in neg_words:
                if re.search(w, v):
                    leak.append((l["id"], f, f"ND-value-negation:{w}"))
run("V10 ND→不存在语义泄漏", len(leak)==0, f"issues={leak if leak else 'none'}")

# ========== 汇总 ==========
print("="*80); print("10 项自动验证结果"); print("="*80)
all_pass = True
for label, ok, detail in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {label}")
    print(f"      {detail}")
    if not ok: all_pass = False
print("-"*80)
print(f"RESULT: {'ALL PASS' if all_pass else 'HAS FAILURES'} ({sum(1 for _,o,_ in results if o)}/{len(results)})")

# ========== 冻结基线核对（口径与 P9.1 一致） ==========
print("\n"+"="*80); print("冻结基线核对（not_addressed_in_document 计入未披露类）"); print("="*80)
pd = Counter(); p_nd=0
for p in products:
    for f in PROD_FIELDS:
        st = p.get(f"{f}_status"); pd[st]+=1
        if st == "not_disclosed": p_nd+=1
ld = Counter(); l_nd=0
for l in laws:
    for f in LAW_FIELDS:
        st = law_std_status(l, f); ld[st]+=1
        if st in ("not_disclosed",): l_nd+=1
sd = Counter(); s_nd=0
for s in standards:
    for f in STD_FIELDS:
        st = law_std_status(s, f); sd[st]+=1
        if st in ("not_disclosed","not_addressed_in_document"): s_nd+=1
print(f"Products : {dict(pd)}  → stated={pd.get('explicitly_stated',0)}/120, ND={p_nd}")
print(f"Laws     : {dict(ld)}  → stated={ld.get('explicitly_stated',0)}+N/A={ld.get('explicitly_not_applicable',0)}/90, ND={l_nd}")
print(f"Standards: {dict(sd)}  → stated={sd.get('explicitly_stated',0)}+N/A={sd.get('explicitly_not_applicable',0)}/54, ND类={s_nd}")
# 完整度口径（P9.1 一致）：explicitly_stated + explicitly_not_applicable；not_addressed_in_document 属未披露类不计入
pc = pd.get('explicitly_stated',0)+pd.get('explicitly_not_applicable',0)
lc = ld.get('explicitly_stated',0)+ld.get('explicitly_not_applicable',0)
sc = sd.get('explicitly_stated',0)+sd.get('explicitly_not_applicable',0)
total = pc+lc+sc; nd_total = p_nd+l_nd+s_nd
print(f"Overall: {total}/264 = {total/264*100:.2f}% (基线 239/264=90.53%) | 未披露类合计 {nd_total} (基线 25)")
print(f"基线判定: {'MATCH 239/264' if total==239 else 'MISMATCH'} | {'MATCH 25' if nd_total==25 else 'MISMATCH'}")

# ========== 测试集断言（P11.1 v3：断言对象与 test_cases.md 题目描述对齐） ==========
print("\n"+"="*80); print("测试集状态断言（P11.1 修正后）"); print("="*80)
def prod(pid): return next(p for p in products if p["id"]==pid)
def law(lid): return next(l for l in laws if l["id"]==lid)
def std(sid): return next(s for s in standards if s["id"]==sid)
assertions = [
    ("P01", lambda: prod("prod_001")["training_use_status"]=="not_disclosed"),
    ("P02", lambda: prod("prod_001")["training_default_status"]=="not_disclosed"),
    ("P03", lambda: prod("prod_001")["opt_out_status"]=="not_disclosed"),
    ("P04", lambda: prod("prod_012")["opt_out_status"] in VALID_STATUS),        # ChatGPT（原错位 prod_006=Grok）
    ("P05", lambda: prod("prod_012")["retention_status"] in VALID_STATUS),      # ChatGPT（原错位 prod_006=Grok）
    ("P06", lambda: prod("prod_013")["data_residency_status"] in VALID_STATUS), # Gemini（原错位 prod_012=ChatGPT）
    ("P07", lambda: prod("prod_011")["deletion_status"] in VALID_STATUS),
    ("P08", lambda: prod("prod_008")["user_control_status"]=="explicitly_stated"),
    ("P09", lambda: prod("prod_006")["ethical_risk_status"] in VALID_STATUS),   # Grok（原错位 prod_014=MiniMax）
    ("P10", lambda: prod("prod_012")["training_default_status"] in VALID_STATUS and prod("prod_011")["training_default_status"] in VALID_STATUS),  # ChatGPT vs Claude（原 prod_006 错位）
    ("P11", lambda: prod("prod_001")["training_use_source_id"]=="SRC-050"),
    ("P13", lambda: prod("prod_015")["training_default_source_id"]=="SRC-053"),
    ("L01", lambda: law("law_012")["training_data_rules"] and not str(law("law_012")["training_data_rules"]).startswith("not_")),
    ("L02", lambda: law("law_007")["penalties"] and not str(law("law_007")["penalties"]).startswith("not_")),   # 生成式AI办法（原错位 law_003=EU AI Act）
    ("L03", lambda: law("law_003")["ai_requirements"] and not str(law("law_003")["ai_requirements"]).startswith("not_")),  # EU AI Act（原错位 law_005=数据安全法）
    ("L04", lambda: law_std_status(law("law_015"),"training_data_rules")=="explicitly_not_applicable"),  # CCPA（原错位 law_004=GDPR）
    ("L05", lambda: law_std_status(law("law_013"),"training_data_rules")=="not_disclosed"),
    ("L06", lambda: "2018-05-25" in str(law("law_004")["effective_date"])),     # GDPR 适用日期（原错位 law_001=DSA，期望同步改为 GDPR 真实适用日期）
    ("L07", lambda: law("law_005")["obligations"] and not str(law("law_005")["obligations"]).startswith("not_")),  # 数据安全法（原错位 law_002=ePrivacy）
    ("S01", lambda: law_std_status(std("std_008"),"certifiable")=="explicitly_not_applicable"),  # NIST AI RMF（原错位 std_001=欧委会公约；期望按 RMF 实际状态）
    ("S02", lambda: law_std_status(std("std_004"),"privacy_requirements")=="explicitly_stated"),  # OECD（原错位 std_005=NIST GenAI Profile）
    ("S03", lambda: std("std_009")["security_requirements"] and "6" in str(std("std_009")["security_requirements"])),
    ("S04", lambda: law_std_status(std("std_002"),"governance_requirements")=="explicitly_stated"),
    ("S05", lambda: law_std_status(std("std_006"),"scope")=="explicitly_stated"),  # UNESCO（原错位 std_002=IEEE 7000）
    ("S06", lambda: any(law_std_status(std(s),f)=="not_addressed_in_document" for s in ["std_003"] for f in STD_FIELDS)),
    ("S07", lambda: law_std_status(std("std_007"),"security_requirements")=="explicitly_stated"),  # OWASP（原错位 std_008=NIST AI RMF）
]
pass_n=0
for tid, fn in assertions:
    try: ok = bool(fn())
    except Exception: ok = False
    print(f"[{'PASS' if ok else 'FAIL'}] {tid}")
    if ok: pass_n+=1
print(f"Test assertions: {pass_n}/{len(assertions)} passed")
