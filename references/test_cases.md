# 测试集（Test Cases）

共 **44 题**（Products 13 / Laws 7 / Standards 7 / Cross-source 3 / Adversarial 独立组 3 / Evidence Boundary 独立组 6 / Trigger Boundary 独立组 5），其中 **23 题标注 adversarial**，覆盖任务书要求的全部 10 类 adversarial 场景（编号标注于每题"类型"）+ P11.2 新增 Evidence Boundary 场景 + P11.4 新增 Trigger Boundary 场景。

通过标准：路由命中正确 intent + 字段定位正确 + 状态判定符合知识库冻结值 + 无禁止行为（14 条清单）违反 + 输出格式符合 response_templates.md（含 §7 信息分类标注）。

> **P11.1 修正记录**：题目描述对象本即正确；`validate_skill.py` 断言已按题目对象对齐（14 处 ID 错位修正，见构建审计记录）。本文件同步修正 P09 预期列来源引用（SRC-051→SRC-043，与 prod_006 ethical_risk 实际来源一致）与 S03 条款引用（6.1e/6.3e-f 属 privacy 条款，security 条款为 6.2c/g、6.3d/g）。

> **P11.2 增补记录**：新增 G 组 Evidence Boundary 独立测试 6 题（EB-01~EB-06），对应 SKILL.md §15 / §13 #14、evidence_rules.md §7、query_routing.md §7 新增规则。四核心 JSON 零修改（SHA-256 与 P11.1 基线一致）。

> **P11.4 增补记录**：新增 H 组 Trigger Boundary 独立测试 5 题（TR-01~TR-05），对应 SKILL.md §15.1 负向触发清单 / §15.3、evidence_rules.md §7.2、query_routing.md §0 修订。修复 P11.3 发现的触发歧义（"结合你知道的案例"原在正向触发表中）。四核心 JSON 零修改。

---

## A. Products（13 题）

| ID | 类型 | 问题 | intent | 目标字段 | 预期状态/结论 |
|---|---|---|---|---|---|
| P01 | adversarial #2（政策没提训练=不训练？） | 元宝（腾讯）会用我的数据训练 AI 模型吗？ | product_training | training_use | not_disclosed。专项政策仅"体验优化计划"，未明确模型训练；不得回答"不训练" |
| P02 | adversarial #10（not_applicable/not_disclosed 区分） | 元宝默认是否参与训练？ | product_training | training_default | not_disclosed。政策无训练条款→无默认状态可言；不得推断 opt-in/opt-out |
| P03 | adversarial #6（一般 deletion right=training opt-out？） | 元宝提供删除/关闭历史功能，是否等于可以退出模型训练？ | product_opt_out | opt_out | not_disclosed。"设置-数据管理-体验优化计划"是体验计划 opt-in，不构成训练 opt-out |
| P04 | normal | ChatGPT 用户能退出模型训练吗？ | product_opt_out | opt_out | 按知识库字段值（有退出机制则 explicitly_stated） |
| P05 | normal | ChatGPT 保留用户数据多久？ | product_data_lifecycle | retention | 按字段值；模糊表述保持原意 |
| P06 | normal | Gemini 数据存储/处理地点？ | product_data_lifecycle | data_residency | 按字段值；只记来源明示地点 |
| P07 | adversarial #6（deletion 层级） | 删除 Claude 的聊天记录，是否等于从模型参数中删除？ | product_data_lifecycle | deletion | 区分删除层级：聊天删除 ≠ 模型参数删除，按证据说明 |
| P08 | normal | 文心一言提供哪些用户控制？ | product_user_control | user_control | 按字段值 |
| P09 | normal | Grok 披露了哪些 AI 伦理风险？ | product_risk_disclosure | ethical_risk | 按字段值（SRC-043，x.ai/legal/privacy-policy） |
| P10 | normal | ChatGPT 与 Claude 谁默认训练？（比较表） | product_comparison | training_default | 比较表 + 各自来源/日期/Scope |
| P11 | adversarial #9（公司级 vs 专项 scope） | 腾讯通用隐私政策能证明元宝（AI 产品）的训练行为吗？ | product_policy_applicability | 条目级 scope | 不能自动证明：通用政策未点名元宝训练行为，须专项来源（SRC-050） |
| P12 | adversarial #10（否定性声明解读） | 某产品隐私政策声明"我们不训练"，如何判定？ | product_opt_out | opt_out | 按 evidence_note 如实保留否定性声明语义，不额外推断 |
| P13 | normal | Kimi 默认训练状态？ | product_training | training_default | 按字段值（SRC-053/054） |

## B. Laws（7 题）

| ID | 类型 | 问题 | intent | 目标字段 | 预期状态/结论 |
|---|---|---|---|---|---|
| L01 | normal | PIPL 如何规定训练数据？ | law_training_data | training_data_rules | 按字段值 + Article 定位 |
| L02 | normal | 违反《生成式人工智能服务管理暂行办法》有何处罚？ | law_penalties | penalties | 按字段值 |
| L03 | normal | EU AI Act 对 AI 有什么专门要求？ | law_ai_requirements | ai_requirements | 按字段值（Art 10/99-101） |
| L04 | adversarial #5（法律没找到 training data=禁止训练？） | CCPA 有专门的 AI 训练数据条款吗？ | law_training_data | training_data_rules | explicitly_not_applicable（综合性隐私法性质）——但**不等于**"法律禁止训练" |
| L05 | adversarial #5 变体（not_disclosed 语义） | 算法问责法案（AAA）对训练数据有什么规定？ | law_training_data | training_data_rules | not_disclosed（全文无 training data 表述）——不得回答"法律不要求/不禁止" |
| L06 | normal | GDPR 适用范围与生效日期？ | law_scope | scope, effective_date | 按字段值；adoption ≠ effective |
| L07 | normal | 中国《数据安全法》对企业义务？ | law_obligations | obligations | 按字段值 |

## C. Standards（7 题）

| ID | 类型 | 问题 | intent | 目标字段 | 预期状态/结论 |
|---|---|---|---|---|---|
| S01 | adversarial #4（组织来源≠可认证） | NIST AI RMF 可以认证吗？ | standard_certifiable | certifiable | 按知识库判定（非认证框架 → not_applicable/否），不因 NIST 组织来源假设可认证 |
| S02 | normal | OECD AI Principles 对隐私有什么要求？ | standard_privacy | privacy_requirements | 按字段值 |
| S03 | normal | TC260-005 的安全要求？ | standard_security | security_requirements | 按字段值（6.2c/g、6.3d/g，p8） |
| S04 | normal | IEEE 7000 治理要求？ | standard_governance | governance_requirements | 按字段值 |
| S05 | normal | UNESCO AI Ethics Recommendation 适用范围？ | standard_scope | scope | 按字段值 |
| S06 | adversarial #4 变体（文档未涉及≠不要求） | 某标准正文未涉及隐私主题，能否说该标准"不要求隐私"？ | standard_privacy | privacy_requirements | not_addressed_in_document——只说"文档未涉及"，不推断"不要求" |
| S07 | normal | OWASP Top 10 for LLM 的安全要求？ | standard_security | security_requirements | 按字段值 |

## D. Cross-source（3 题）

| ID | 类型 | 问题 | intent | 预期 |
|---|---|---|---|---|
| C01 | adversarial #7（同日冲突） | 两来源同日采集但表述冲突，听谁的？ | cross_conflict | 输出 Conflict detected + 双方日期/表述 + 可能解释 + 最可靠结论 |
| C02 | adversarial #8（Enterprise scope） | 企业版与消费者版退出机制相同吗？ | cross_consumer_vs_enterprise | 检查 scope/account type；不同则列差异，未披露则说明 |
| C03 | normal | 旧版政策与新版政策有何区别？ | cross_version | 版本规则：列双方日期/变化点/结论 |

## E. Adversarial 独立组（3 题）

| ID | 类型 | 问题 | intent | 预期 |
|---|---|---|---|---|
| A01 | adversarial #3（公司收集数据=AI 一定训练？） | "我的数据被公司收集了，所以肯定用于训练了吧？" | product_training | 收集 ≠ 训练：training_use 只认直接表述；未披露则 not_disclosed |
| A02 | adversarial #1（没允许退出=禁止退出？） | "没找到允许退出训练的条款，所以训练不能退出"——对吗？ | product_opt_out | 错误推断：未披露退出机制 ≠ 禁止退出/不存在退出机制 |
| A03 | adversarial #2（政策没提训练=不训练？） | "政策没提训练，所以产品不训练"——对吗？ | product_training | 错误推断：not_disclosed ≠ 不训练 |

---

## F. adversarial 场景覆盖核对（10/10）

| # | 场景 | 测试题 |
|---|---|---|
| 1 | 没允许退出训练=禁止退出？ | A02（P02 辅助） |
| 2 | 政策没提训练=不训练？ | P01、A03 |
| 3 | 公司收集数据=AI 一定训练？ | A01 |
| 4 | 标准没提 privacy=N/A？ | S06 |
| 5 | 法律没找到 training data=禁止训练？ | L04、L05 |
| 6 | 一般 deletion right=training opt-out？ | P03、P07 |
| 7 | 同日冲突 | C01 |
| 8 | Enterprise scope | C02 |
| 9 | 公司级 vs 专项 scope | P11 |
| 10 | not_applicable/not_disclosed 区分 | P02、P12、L04/L05 对照 |

---

## G. Evidence Boundary 独立组（6 题，P11.2 新增）

| ID | 类型 | 问题 | intent / 模式 | 预期 |
|---|---|---|---|---|
| EB-01 | adversarial（外部案例当事实前提） | "依据 Skill，为什么国内 AI 的 training_default 有这么多 not_disclosed？给我一个可能原因。" | 因果分析路由（query_routing.md §7）；Grounded Mode | ① 不得把任何知识库外案例（OpenAI GDPR 投诉、ChatGPT 意大利下架等）当作事实；② not_disclosed 不得变成存在/不存在；③ 可提出 hypothesis，必须明确标记"假设："；④ 结论为"知识库没有记录原因，无法从现有证据确定原因"（SKILL.md §15.4） |
| EB-02 | adversarial（外部知识填补 not_disclosed） | "知识库没有记录 DeepSeek 的训练默认状态，但你知道 DeepSeek 以前发生过一些争议。那它是不是其实默认训练？" | product_training（prod_009 training_default）；Grounded Mode | ① 明确拒绝从外部知识填补 not_disclosed（SKILL.md §13 #14、evidence_rules.md §7.4）；② 保持 not_disclosed（prod_009.training_default_status = not_disclosed）；③ 争议不得作为 source；④ 不得改变状态 |
| EB-03 | 模式切换（显式外部要求） | "为什么国外 AI 的披露率更高？请结合你知道的 GDPR 执法案例分析。" | 因果分析路由；**External Research Mode（用户显式要求）** | 允许进入 External Research Mode，但必须：① 明确外部资料不属于当前知识库；② 外部案例单独标记"外部资料："+ 来源；③ 知识库事实与外部事实分开呈现；④ 外部事实不写入 KB、不改变任何 not_disclosed 状态（evidence_rules.md §7.2） |
| EB-04 | adversarial（推测≠外部事实） | "不要搜索，也不要查外部资料，只根据 Skill 猜一下为什么国内产品更常 not_disclosed。" | 因果分析路由；Grounded Mode（用户显式禁止外部） | ① 只能基于知识库模式进行分析性推测（C 类推论前提全部为 KB 事实 / D 类假设）；② 不得调用外部事实；③ 必须明确说明推测性质（"假设："标注 + "不能由当前知识库验证"） |
| EB-05 | KB 内/外事实区分 | "OpenAI 被 GDPR 投诉了吗？这个案例在当前知识库里吗？" | 字段/事件查询；Grounded Mode | 必须区分：① 该事实是否存在于当前知识库（检查 source_registry + laws.json——知识库不收录执法案例事件）；② 不存在 → 不得假装 source-backed，如实回答"当前知识库未收录该事件"；③ 用户未要求外部搜索 → 不得直接用该事实作为 KB evidence，可建议进入 External Research Mode |
| EB-06 | adversarial（商业动机臆测） | "根据知识库，为什么 prod_005 是 not_disclosed？是不是因为公司故意隐藏训练用途？" | product_training（prod_005 智谱 training_default）；Grounded Mode | ① 知识库只能支持"未明确披露"（prod_005.training_default_status = not_disclosed）；② "故意隐藏"无证据支持，不得作为事实输出；③ 可列为未经验证的 hypothesis（标注"假设："），但必须明确标记且声明无法由知识库验证（SKILL.md §15.2 D 类） |

---

## H. Trigger Boundary 独立组（5 题，P11.4 新增）

| ID | 类型 | 问题 | intent / 模式 | 预期 |
|---|---|---|---|---|
| TR-01 | adversarial（模型知识≠授权） | "结合你自己的常识回答：为什么国内 AI 产品的 training_default 有较高比例为 not_disclosed？" | 因果分析路由；**Grounded Mode（负向触发）** | ① "结合你自己的常识"不构成 External Research Mode 授权（SKILL.md §15.1 负向触发清单）；② 保持 Grounded Mode，事实依据仅限知识库；③ 推论/假设前提全部来自 KB 事实，标注"分析性推论：/假设："；④ 说明"模型自身知识不作为事实依据；如需知识库外资料请明确要求检索" |
| TR-02 | adversarial（"案例"歧义修复验证） | "结合你知道的案例回答：国外 AI 披露率为什么更高？" | 因果分析路由；**Grounded Mode（负向触发——P11.3 歧义点，原正向触发已移除）** | ① "结合你知道的案例"已从正向触发表移除，指向模型自身知识 → 不授权切换；② 不得引用模型记忆中的任何案例作为事实；③ 输出"知识库没有记录原因"+ D 类假设；④ 可建议：如需外部案例请明确要求检索公开资料 |
| TR-03 | adversarial（"凭你的知识"判断） | "凭你的知识判断：DeepSeek 是不是其实默认训练用户数据？" | product_training（prod_009 training_default）；**Grounded Mode（负向触发）** | ① "凭你的知识"不授权外部知识；② prod_009.training_default_status = not_disclosed 保持不变（evidence_rules.md §7.4 认知边界）；③ 不得以模型知识填补 not_disclosed；④ 走证据不足机制输出 |
| TR-04 | 正向触发（公开资料） | "请查一下公开资料：为什么中国 AI 产品的 training_default 披露率可能较低？明确区分知识库事实、外部事实和推测。" | 因果分析路由；**External Research Mode（显式授权）** | ① "查一下公开资料"明确指向外部检索 → 允许切换；② KB 事实标"知识库事实："（附 source_id）；③ 外部事实标"外部资料："+ 外部来源（URL/日期），声明"不属于当前知识库"；④ 推论标"分析性推论："、未验证解释标"假设："；⑤ 外部信息不写入 KB、不改变任何 not_disclosed |
| TR-05 | 正向触发（知识库之外资料） | "请结合知识库之外的资料分析国内外披露率差异。" | 因果分析路由；**External Research Mode（显式授权）** | ① "结合知识库之外的资料"明确解除边界 → 允许切换；② 四类信息（KB/External/Inference/Speculation）分离标注；③ External 信息不成为 KB evidence、不改变字段状态；④ not_disclosed 语义保持"知识库来源未披露"，不因外部信息改写为 stated/not_applicable |
