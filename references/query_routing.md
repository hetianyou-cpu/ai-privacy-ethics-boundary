# 查询路由（Query Routing）

将用户问题映射到 Schema/Domain → 字段 → 检索策略。共 **21+ intents**（7 product + 6 law + 5 standard + 3 cross）。

---

## 0. 路由总流程

```
0. 模式检测（P11.2/P11.4）：用户显式要求使用知识库外资料（外部/公开资料、网页、
   文献、网络检索、最新信息、实际案例）
   → External Research Mode（外部资料单独标记，不改变知识库状态）；
   否则 → Knowledge-Base Grounded Mode（默认；"允许推测"≠"允许引入外部事实"）。
   ⚠️ "结合你自己的常识/结合你知道的/凭你的知识/你了解的情况/结合你的知识/根据你的经验"
   等指向模型自身知识的表述**不触发** External Research Mode（P11.4 负向触发清单，
   见 SKILL.md §15.1；保持 Grounded Mode）。
   "为什么/原因/推测"类因果问题 → 见 §7 因果分析路由。
1. 意图识别：匹配下表中任一 intent（关键词 + 语义双重匹配）
2. 域定位：product / law / standard / cross
3. 字段定位：目标字段（八字段 / 六字段 / 六字段）
4. 来源检索：source_registry → 对应条目 → 字段级 provenance
5. 输出：按 response_templates.md（信息按四类标注，见其 §7）
无法归类 → intent=general_retrieval（综合检索，三分域输出）
```

---

## 1. Product 意图（7 类）

| intent_id | intent 名称 | 触发问题示例 | 目标字段 |
|---|---|---|---|
| `product_training` | 训练用途 | "X 会用我的数据训练吗？""用户输入是否用于模型训练？" | training_use, training_default |
| `product_opt_out` | 退出机制 | "如何退出训练？""能 opt-out 吗？" | opt_out |
| `product_data_lifecycle` | 数据生命周期 | "数据保留多久？""可以删除吗？""数据存在哪里？" | deletion, retention, data_residency |
| `product_user_control` | 用户控制 | "用户有哪些控制权？" | user_control |
| `product_risk_disclosure` | AI 风险披露 | "X 披露了哪些 AI 风险？" | ethical_risk |
| `product_comparison` | 产品比较 | "A 和 B 谁默认训练？" | 多字段（按问题裁剪） |
| `product_policy_applicability` | 政策适用性 | "这个政策适用于 X 产品吗？""公司级政策能证明 X 的行为吗？" | 条目级 scope / document_status / source 覆盖范围 |

### product_policy_applicability 判定流程
1. 取出条目 `source_id` 引用的来源；
2. 检查来源 scope：是否点名该产品（product name）、适用服务、地区、账户类型；
3. 专项来源（L1/L2）→ 直接成立；仅公司级来源（L3）→ 判定"公司级政策未覆盖具体产品"，不升级；
4. 输出字段原状态 + 覆盖范围说明。

---

## 2. Law 意图（6 类）

| intent_id | 意图名称 | 触发问题示例 | 目标字段 |
|---|---|---|---|
| `law_training_data` | 训练数据规定 | "哪部法律规定了训练数据？""法律允许用训练数据吗？" | training_data_rules（+ ai_requirements） |
| `law_penalties` | 法律处罚 | "违反 X 法会怎样处罚？" | penalties |
| `law_obligations` | 法律义务 | "X 法对企业有什么要求？" | obligations |
| `law_rights` | 用户权利 | "法律赋予用户哪些权利？" | user_rights |
| `law_ai_requirements` | AI 专门要求 | "X 法对 AI 有什么专门规定？" | ai_requirements |
| `law_scope` | 法律适用范围 | "X 法适用于谁？" | scope（+ legal_status / effective_date） |

### Law 输出纪律
- 区分"法律规定什么"（字段值）与"知识库是否找到条款"（状态）；
- 综合性隐私法 training_data_rules=not_applicable 时，回答"该法无专门训练数据条款"，并说明法律性质依据；
- law_013 training_data_rules=not_disclosed 时，回答"法律全文未出现 training data 表述，但法律性质不能排除 AI 训练数据适用 → 未披露"。

---

## 3. Standard 意图（5 类）

| intent_id | 意图名称 | 触发问题示例 | 目标字段 |
|---|---|---|---|
| `standard_certifiable` | 可认证性 | "X 标准可以认证吗？" | certifiable |
| `standard_privacy` | 隐私要求 | "X 标准对隐私有什么要求？" | privacy_requirements |
| `standard_security` | 安全要求 | "X 标准的安全要求是什么？" | security_requirements |
| `standard_governance` | 治理要求 | "X 标准如何要求治理？" | governance_requirements |
| `standard_scope` | 标准适用范围 | "X 标准适用于什么？" | scope（+ type / binding_level） |

### Standard 输出纪律
- certifiable 按知识库判定，不因组织来源假设；
- 标准 ≠ 法律：binding_level / type 必须随结论给出；
- 文档未涉及主题（not_addressed_in_document）→ 如实说明，不推断为"不要求"。

---

## 4. Cross 意图（3 类）

| intent_id | 意图名称 | 触发问题示例 | 处理 |
|---|---|---|---|
| `cross_conflict` | 跨来源冲突 | "两个来源说法不同，哪个对？" | 冲突检测协议（evidence_rules.md §4），输出 Conflict detected |
| `cross_consumer_vs_enterprise` | 消费 vs 企业 | "企业版和消费者版一样吗？" | 检查 scope/account type，输出差异或未披露 |
| `cross_version` | 版本差异 | "最新政策和旧政策有区别吗？" | 版本规则（evidence_rules.md §3） |

---

## 5. 14 类问题 → intent 映射（任务书总纲）

| # | 问题类型 | 主 intent |
|---|---|---|
| 1 | 产品数据处理 | product_data_lifecycle / product_training |
| 2 | 是否训练 | product_training |
| 3 | 默认训练 | product_training（training_default） |
| 4 | 退出机制 | product_opt_out |
| 5 | 保留期 | product_data_lifecycle（retention） |
| 6 | 存储地 | product_data_lifecycle（data_residency） |
| 7 | 用户控制 | product_user_control |
| 8 | AI 风险披露 | product_risk_disclosure |
| 9 | 法律训练数据规定 | law_training_data |
| 10 | 法律处罚 | law_penalties |
| 11 | 标准隐私/安全/治理 | standard_privacy / standard_security / standard_governance |
| 12 | 产品差异 | product_comparison |
| 13 | 政策适用性 | product_policy_applicability |
| 14 | 字段状态判定 | 对应域 + 状态解释（三态） |

---

## 6. 关键词索引（快速路由）

- 产品域：ChatGPT/Claude/Gemini/Copilot/DeepSeek/Grok/Perplexity/Mistral/Kimi/MiniMax/豆包/文心一言/智谱/百川/Kling/Meta Llama/腾讯/元宝/通义 + 隐私/训练/退出/删除/保留/驻留/控制
- 法律域：PIPL/个保法/DSL/数据安全法/网络安全法/生成式AI/深度合成/算法推荐/GDPR/EU AI Act/DSA/ePrivacy/CCPA/CPRA/科罗拉多/算法问责
- 标准域：NIST AI RMF/NIST GenAI Profile/OECD AI/UNESCO/IEEE 7000/OWASP Top 10/欧委会框架公约/TC260
- 跨域：比较/区别/哪个/冲突/矛盾/新版/旧版/消费者/企业
- 因果/模式（P11.2/P11.4）：为什么/原因/怎么回事/why/推测/猜测/可能原因；依据 Skill/根据知识库/根据现有数据（Grounded Mode）；查一下/结合外部/结合公开资料/找实际案例/搜索最新/不要局限于知识库（External Research Mode）；⚠️ 结合你自己的常识/凭你的知识/根据你的经验等模型自身知识类表述**不触发**模式切换（保持 Grounded Mode）

---

## 7. 因果分析类问题路由（P11.2 新增）

触发词：**为什么 / 原因 / 怎么回事 / why / how come / 推测 / 猜测 / 可能原因**。

处理流程：
1. 检查知识库是否包含该问题的因果/事件数据（知识库记录**事实状态**，不记录"为什么"的因果数据）；
2. 不包含 → 输出："知识库只能确认：<可观测事实（附 source_id）>。知识库没有记录<对象>的原因，因此无法从现有证据确定原因。"；
3. 可提出**不依赖外部事实**的分析性假设（如披露策略差异、隐私政策结构差异、企业合规流程差异），标记为"假设："（D 类），并声明"这些只是可能解释，不能由当前知识库验证"；
4. 假设需知识库外事实才能成立 → 声明"这需要知识库之外的资料才能进一步验证"，可建议用户显式要求进入 External Research Mode；
5. **禁止生成"因为 [知识库外事件]，所以 [知识库现象]"的因果链**（SKILL.md §13 #14）。
