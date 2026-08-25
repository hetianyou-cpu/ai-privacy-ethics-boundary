# AI Privacy & Ethics Boundary Assistant

> **Skill version**：v1.1.0
> **Release date**：2026-08-25
> **License**：MIT License（**已定稿，2026-08-25**）——**仅适用于本项目自身创作内容**（知识库 JSON 的字段结构/状态判定/证据编排、Skill 文档与验证脚本）；被引用的第三方法律、标准、产品资料归各权利方所有（来源声明与边界见 `NOTICE.md`），其原始文档不随本包分发

基于已冻结 AI 隐私与伦理知识库构建的问答封装。本包是知识库的**使用层**：定义查询链路、判定规则、证据纪律与输出格式；知识本体位于包内 `references/`（四个核心 JSON）。

---

## 1. 用途

回答 AI 隐私与伦理领域的 14 类问题：

1. 产品数据处理（收集/使用什么数据）
2. 是否用用户数据训练模型（training_use）
3. 默认是否参与训练（training_default）
4. 退出训练机制（opt_out）
5. 数据保留期（retention）
6. 数据存储地（data_residency）
7. 用户控制权（user_control）
8. AI 风险披露（ethical_risk）
9. 法律对训练数据的规定（law training_data_rules）
10. 法律处罚（penalties）
11. 标准隐私/安全/治理要求
12. 产品间差异比较
13. 政策适用性（该政策是否覆盖某产品）
14. 字段状态判定（explicitly_stated / explicitly_not_applicable / not_disclosed 的含义与边界）

典型问题："元宝会用我的数据训练吗？""ChatGPT 能退出训练吗？""CCPA 有 AI 训练数据条款吗？""NIST AI RMF 可以认证吗？"

---

## 2. 安装与使用（Installation & Usage）

### 2.1 安装

1. 将本包目录（`ai-privacy-ethics-boundary-assistant-v1.1.0/`）放入 WorkBuddy skills 目录（用户级：`~/.workbuddy/skills/`），保持目录结构完整：
   - `SKILL.md`（技能主文件）、`README.md`（本文件）、`LICENSE`、`NOTICE.md`、`CHANGELOG.md`
   - `references/`（四个核心 JSON + 规则文档）
   - `scripts/`（验证与回归脚本）
2. 核对四个核心 JSON 的 SHA-256（见 `MANIFEST.sha256` / `RELEASE_CHECKSUMS.sha256`），确认与冻结基线一致后再使用。
3. 运行验证（可选但建议）：
   ```bash
   python3 scripts/validate_skill.py references
   python3 scripts/regression_30_queries.py references .
   ```
   预期输出：`10/10 PASS`、`26/26` 断言通过、`30/30` 回归通过。

### 2.2 使用方式

- **问答**：在 WorkBuddy 中加载本 Skill（`ai-privacy-ethics-boundary-assistant`）后直接提问；回答链路见 `SKILL.md` §1（路由 → 定位 → 证据 → 三态 → 冲突检查 → 输出）。
- **规则文件**：`SKILL.md`（主规则）、`references/evidence_rules.md`（证据/冲突/证据不足）、`references/query_routing.md`（intent 路由）、`references/response_templates.md`（输出模板）。
- **验证/回归**：`scripts/validate_skill.py`（10 项知识库验证 + 26 项测试断言）、`scripts/regression_30_queries.py`（30 个真实查询回归基线）。

### 2.3 最小调用示例

```
用户：ChatGPT 能退出模型训练吗？

输出（按 response_templates.md 单字段模板）：
- Field: opt_out
- Status: explicitly_stated
- Evidence: 账户中的数据控制设置提供训练退出/不参与机制
- Source: prod_012 → https://openai.com/policies/privacy-policy（collected_at 2026-08-14）
- Scope: consumer 账户；企业产品数据受客户协议约束（如适用）
```

---

## 3. 三个知识域

| 域 | 文件 | 条目 | 内容 |
|---|---|---|---|
| **AI Products** | `references/products.json` | 15 产品 | 腾讯元宝、ChatGPT、Claude、Gemini、Copilot、DeepSeek、Grok、Perplexity、Mistral、Kimi、MiniMax、豆包、文心一言、智谱、百川等，每产品 8 字段 |
| **Laws** | `references/laws.json` | 15 法律 | PIPL、数据安全法、网络安全法、生成式 AI 办法、深度合成规定、算法推荐规定、DSA、ePrivacy、GDPR、EU AI Act、CCPA、科罗拉多 AI 法案、算法问责法案（AAA）等，每部 6 字段 |
| **Standards** | `references/standards.json` | 9 标准 | NIST AI RMF、NIST GenAI Profile、OECD AI Principles、UNESCO AI Ethics、IEEE 7000、OWASP Top 10 for LLM、欧委会 AI 框架公约、TC260-005 等，每个 6 字段 |

三个域严格区分：**产品政策 ≠ 法律义务 ≠ 行业最佳实践**。回答不混同。

---

## 4. 完整度基线

- **字段总量**：264 = Products 15×8 + Laws 15×6 + Standards 9×6。
- **完整度**：**239/264 = 90.53%**（完整 = explicitly_stated + explicitly_not_applicable）。
- **分布**：Products 97/120；Laws 89/90；Standards 53/54。
- **来源**：source_registry.json 共 **56 sources**（15 产品 + 15 法律 + 9 标准 + 17 补充官方证据 SRC-040~056）。
- **incomplete_source**：0（无来源不完整条目）。
- 冻结基线：业务字段值与字段状态不再修改；本包任何发现只记录到构建审计报告。

---

## 5. 三态含义（判定核心）

| 状态 | 含义 | 判定条件 |
|---|---|---|
| `explicitly_stated` | 官方来源**直接明确说明** | 有来源 + 证据回指具体位置（条款/章节/页码） |
| `explicitly_not_applicable` | 来源或文档性质**本身明确排除** | 须有原因（如综合性隐私法无 AI 训练条款；非认证标准 certifiable）；禁止"没搜到 = 不适用" |
| `not_disclosed` | 字段原则上适用但**官方未披露** | 已检查专项政策/FAQ/帮助中心/控制面板仍未披露 |

关键语义：`not_disclosed` **不等于**"不存在/被禁止/被允许"。未披露退出机制 ≠ 不能退出；政策没提训练 ≠ 不训练；法律没找到训练条款 ≠ 法律禁止训练。

**opt_out 判定铁律（P11.1 补充）**：一般拒绝个人信息处理、删除、限制处理等权利 **≠ AI training opt-out**。只有来源**明确涉及 model training / training data** 并**提供针对训练的退出、拒绝或不参与机制**时，才能判定 opt_out = explicitly_stated；仅存在一般性拒绝条款 → 保持知识库原状态（通常 not_disclosed），并注明"该条款为一般数据处理权利，非 AI 训练退出机制"。

---

## 6. 已知剩余缺口（25 个未披露字段）

25 个字段为未披露/未覆盖类（回答时输出"Current official evidence is insufficient to establish this."）：

- **Products 23 个**：集中于元宝（training_use/training_default/opt_out/ethical_risk 等 4 字段）、豆包（4 字段）、智谱（4 字段）等专项披露薄弱的国产产品。
- **Laws 1 个**：law_013（AAA）training_data_rules——全文"training data"0 处，法律性质不能排除 AI 训练数据适用 → not_disclosed。
- **Standards 1 个**：std_003（NIST AI RMF Critical Infrastructure Profile）某字段 not_addressed_in_document。

**这些是知识库如实记录的"官方未披露"，不是缺陷，是确定性边界**——回答必须保持该不确定性，禁止推断填充。

另有 7 处字段级 provenance 缺口（prod_004×4、prod_015×3：字段值存在但缺字段级来源四件套）与 SRC-041 无 URL（P2 残余），证据定位降级到条目级，回答时如实标注。

---

## 7. 不应如何使用

1. **不得用于法律意见**——本 Skill 是研究与信息整理工具，不构成法律意见；法律结论须由合格律师复核。
2. **不得推断未披露事项**——不得用"行业惯例/大概率/应该是"填补 not_disclosed 字段。
3. **不得用公司级政策自动证明具体 AI 产品行为**——须检查 scope/适用服务/产品名/地区/账户类型。
4. **不得把标准当法律、把产品政策当法律要求**——三域严格区分。
5. **不得在冲突时静默选边**——必须输出 Conflict detected。
6. **不得把"未披露"改述为"不存在"**——语义泄漏是禁止行为（V10 验证项）。
7. **不得编造页码/条款/日期**——只引用知识库已验证位置。
8. **不得把旧政策当现状**——须给出采集/核验日期，注意时效。
9. **不得把法案/提案/指南描述为已生效法律**——注意 legal_status 与 effective_date。
10. **不得把一般拒绝/删除/限制处理权当作 AI 训练 opt-out**——opt_out 只认来源明确涉及训练并提供退出机制的条款（P11.1 补充）。
11. **不得修改知识库**——本阶段冻结红线；发现问题记录到审计报告。
12. **不得使用知识库外信息作为事实依据（External Knowledge Boundary，P11.2 补充）**——默认 Knowledge-Base Grounded Mode：所有事实性陈述仅限四份冻结知识库 + supplemental sources；模型预训练知识、新闻事件、执法案例等外部事实不得作为推理前提。用户显式要求外部资料时进入 External Research Mode（外部资料单独标记，不改变知识库状态）。**"允许推测" ≠ "允许引入外部事实"**；not_disclosed 是知识边界，不是推测入口。**"结合你的常识/经验"类表述不构成模式切换授权（P11.4）**——只有明确要求知识库外资料、公开资料、网页、文献或检索时才切换；模型自身知识在任何模式下都不是合法事实来源。

---

## 8. Limitations

- **非法律意见**：输出用于研究与信息整理，不构成法律意见；法律合规结论须由合格律师复核。
- **时效性**：知识库采集/核验时点 2026-08（各字段 collected_at / last_verified 为准）；AI 产品政策与法律可能更新，回答须给出日期，历史来源保留不删。
- **确定性边界**：25 个未披露字段（§6）是官方未披露，不是缺陷；不得推断填充。
- **证据定位降级**：7 处字段级 provenance 缺口（prod_004×4、prod_015×3）与 SRC-041 无 URL 为已知 P2 残余，回答时如实标注"字段级定位不可用/URL 未单独登记"，条目级证据仍可回溯。
- **测试状态**：P11.1 已修复 P10 测试集 14 处断言 ID 映射错位，修正后 `validate_skill.py` 26/26 断言通过、`regression_30_queries.py` 30/30 回归通过；知识库正确性不受此前错位影响。

---

## 9. 证据与版本规则（摘要）

- **证据优先级 L1-L5**：AI 产品专项政策/FAQ（L1）> 专项帮助中心/控制面板（L2）> 公司级官方政策（L3）> 官方法律/标准文本（L4）> 其他官方材料（L5）。非官方第三方不得替代官方证据。
- **引用格式**：source_id + source_url + evidence + 日期；法律/标准优先 Article/Section/Clause/Page。
- **冲突协议**：版本/地区/产品范围/默认设置/consumer-enterprise 五类冲突 → 输出 Conflict detected + 双方表述 + 可能解释 + 最可靠结论。
- **版本纪律**：优先最新核验来源；历史来源保留不删；adoption_date 不自动复制为 effective_date。
- **证据不足句式**：`Current official evidence is insufficient to establish this.` + 已检查来源 + 字段状态 + 不能推断原因。

---

## 10. 目录结构

```
ai-privacy-ethics-boundary-assistant-v1.1.0/
├── SKILL.md                 技能主文件（链路、三态、opt_out 铁律、14 条禁止行为、Evidence Boundary 双模式）
├── README.md                本文件
├── LICENSE                  MIT License（仅覆盖本项目原创内容）+ 覆盖范围声明
├── NOTICE.md                第三方资料来源声明与边界（被引用材料归各权利方，原始文档不随包分发）
├── CHANGELOG.md             版本历史
├── MANIFEST.sha256          包内文件 SHA-256 校验清单
├── RELEASE_CHECKSUMS.sha256 校验清单（排除校验清单自身条目，可 `shasum -a 256 -c` 复核）
├── references/
│   ├── products.json / laws.json / standards.json / source_registry.json  四个核心知识库（冻结基线）
│   ├── schema.md            三个 JSON 的字段与状态 schema（含主/补充 registry 字段区分）
│   ├── evidence_rules.md    证据优先级、引用、版本、冲突、证据不足、opt_out 纪律、External Knowledge Boundary
│   ├── query_routing.md     21+ intents 路由表（含因果分析路由与模式检测）
│   ├── response_templates.md 单字段/比较/冲突/综合回答模板（含四类信息标注）
│   └── test_cases.md        44 个测试题（含 23 adversarial + 6 Evidence Boundary + 5 Trigger Boundary）
└── scripts/
    ├── validate_skill.py     验证脚本（10 项 + 26 断言，可重跑）
    ├── regression_30_queries.py  30 个真实查询回归基线（可重跑）
    ├── regression_external_knowledge_boundary.py  Evidence Boundary 回归（可重跑）
    └── regression_trigger_boundary.py  Trigger Boundary 回归（可重跑）
```

知识本体：`references/{products,laws,standards,source_registry}.json`（四个核心 JSON，冻结基线；来源、第三方材料边界与许可范围见 `LICENSE` / `NOTICE.md`）。
