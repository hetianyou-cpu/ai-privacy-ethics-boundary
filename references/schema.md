# Schema 定义（知识库封装版）

对应文件：`references/products.json`、`references/laws.json`、`references/standards.json`、`references/source_registry.json`。
本文件定义查询与回答所用的字段结构、状态取值与语义。**冻结基线：业务字段值与业务字段状态不得修改。**

---

## 1. 状态体系总览

### 1.1 Products：独立状态字段
Products 每个核心字段采用扁平结构 + 独立状态字段：

```
<field>                 字段值（value）
<field>_status          字段状态：explicitly_stated | explicitly_not_applicable | not_disclosed
<field>_source_id       该字段引用的来源 ID（prod_xxx / SRC-xxx）
<field>_source_url      该字段引用的来源 URL
<field>_collected_at    该字段采集/核验日期 YYYY-MM-DD
<field>_evidence_note   该字段证据备注（回指具体位置）
```

### 1.2 Laws / Standards：状态前缀编码
Laws / Standards 字段值为扁平字符串/结构化描述；适用性通过**字段值前缀**编码：

```
"not_applicable: <reason>"            → explicitly_not_applicable（须含 reason）
"not_disclosed: <reason>"             → not_disclosed
"not_addressed_in_document: ..."      → 文档本身未涉及该主题
其余（无前缀、非空）                    → explicitly_stated
```

解析函数：读取字段值 → 检查前缀 → 映射状态。**不得**仅凭值非空/为空判定状态。

### 1.3 条目级状态
- `evidence_status`：来源质量（complete_source / incomplete_source / third_party_source / unreadable_source / verified_official / other）。描述**来源质量**，不是字段状态，二者不得混用。
- `document_status`：文档核验备注（如"通用政策 + 专项政策双重核验"）。
- `incomplete_source`：当前知识库为 **0** 条目。

### 1.4 完整度口径
```
完整字段 = explicitly_stated + explicitly_not_applicable（含 not_addressed_in_document）
不完整字段 = not_disclosed（+ incomplete_source / unknown，若存在）
完整度 = 完整字段 / 264 × 100% = 239/264 = 90.53%
metadata（id、名称、日期、来源字段）不计入 264。
```

---

## 2. Products Schema（15 条目 × 8 核心字段）

### 2.1 元数据字段
`id` / `product_name` / `company` / `region` / `product_type` / `source_id` / `source_url` / `source_type` / `evidence_status` / `collected_at` / `last_verified` / `document_status` / `supplemental_source_id`（可选）。

### 2.2 八核心字段语义

| 字段 | 回答的问题 | 判定要点 |
|---|---|---|
| `training_use` | 用户输入/数据是否用于模型训练或改进 | 只认直接表述；"服务提供/体验优化"不构成训练表述 |
| `training_default` | 默认是否参与训练（opt-in / opt-out / 依计划/地区而异） | 只说明"可训练"未说明默认 → not_disclosed，不推断 |
| `opt_out` | 用户能否退出训练/数据改进计划，路径为何 | 删除/关闭历史 ≠ 退出训练 |
| `deletion` | 数据删除能力（聊天/账户/个人信息/训练集/模型参数） | 区分删除层级，不得混同 |
| `retention` | 保留期限（明确期限/事件后期限/分类型期限/模糊表述） | 模糊表述保持原意，不转成具体天数 |
| `data_residency` | 数据存储/处理地点 | 只记来源明示地点，不按公司总部推断 |
| `user_control` | 用户可执行的控制（访问/更正/删除/导出/设置/退出） | 法律权利 ≠ 产品 UI 控制 |
| `ethical_risk` | 来源明确披露的 AI 伦理风险 | 一般安全措施不自动升级；分析性判断须标注 |

### 2.3 Products 状态分布（冻结基线）
97 explicitly_stated + 23 not_disclosed + 0 N/A + 0 incomplete。字段级示例：
- prod_001：training_use/opt_out 等引用 SRC-050 元宝专项政策，evidence_note 注明"体验优化计划 ≠ 模型训练"。
- prod_002/005/014：opt_out 否定性/限定性声明在 evidence_note 中如实保留。

---

## 3. Laws Schema（15 条目 × 6 核心字段）

### 3.1 元数据字段
`id` / `law_name` / `jurisdiction` / `issuing_authority` / `law_type` / `legal_status` / `adoption_date` / `effective_date` / `source_id` / `source_url` / `source_type` / `evidence_status` / `collected_at` / `last_verified` / `verification_notes`。

### 3.2 六核心字段语义

| 字段 | 回答的问题 | 判定要点 |
|---|---|---|
| `scope` | 法律适用范围（主体/地域/行为） | 同名字段与 Standards.scope 证据域不同 |
| `obligations` | 义务主体与核心义务 | 不得与用户权利混淆 |
| `user_rights` | 数据主体/用户权利 | 区分权利来源与推论 |
| `ai_requirements` | AI 专门监管要求 | 综合性隐私法无 AI 专门制度 → not_applicable |
| `training_data_rules` | 训练数据专门规定 | law_004/015 = not_applicable（综合隐私法）；law_013 = not_disclosed（全文无 training data 表述，但法律性质不能排除 AI 训练数据适用） |
| `penalties` | 处罚机制 | 只填来源明示，不按其他法律推测 |

### 3.3 Laws 状态分布（冻结基线）
81 explicitly_stated + 8 explicitly_not_applicable + 1 not_disclosed + 0 not_addressed_in_document。
关键数值：law_001 effective_date=2024-02-17（Art 93(2) p102）；law_002 effective=not_specified；law_003 effective_date=2026-08-02（Art 113 p123）。

---

## 4. Standards Schema（9 条目 × 6 核心字段）

### 4.1 元数据字段
`id` / `name` / `organization` / `year` / `type` / `binding_level` / `source_id` / `source_url` / `source_type` / `evidence_status` / `collected_at` / `last_verified` / `verification_notes`。

### 4.2 六核心字段语义

| 字段 | 回答的问题 | 判定要点 |
|---|---|---|
| `certifiable` | 是否存在认证机制 | 不得因组织来源自动假设；按知识库判定（9 条目均无可认证机制） |
| `scope` | 标准适用范围 | 与 Laws.scope 证据域不同 |
| `principles` | 核心原则 | 如 TC260-005 5.2 原则 p6 |
| `privacy_requirements` | 隐私要求 | 文档未涉及 → not_addressed_in_document |
| `security_requirements` | 安全要求 | 按正文定位（如 6.1e p7、6.3e/f p8） |
| `governance_requirements` | 治理要求 | 按正文定位（如 6.4e p9） |

### 4.3 Standards 状态分布（冻结基线）
47 explicitly_stated + 6 explicitly_not_applicable + 1 not_addressed_in_document（std_003 某字段）。
certifiable 判定明细：std_001 否（国际条约）；std_002/004/006/007/008 not_applicable（非认证标准）；std_003/005 否（Concept Note / Profile）；std_009 否（TC260-005 技术文件）。

---

## 5. source_registry Schema

分组结构：`{products: 15, laws: 15, standards: 9, supplemental: 17}`，共 **56 sources**。

**两类条目字段集不同（P11.1 修正）**：主库条目（39 条，ID 前缀 `prod_xxx` / `law_xxx` / `std_xxx`）与补充条目（17 条，`SRC-040~056`）持有不同的元数据字段。以下分别列出，**不得将补充条目独有字段描述为所有来源的通用字段**。

### 5.1 主 registry（39 条：products 15 + laws 15 + standards 9）

公共字段（三分组条目均存在）：

| 字段 | 说明 |
|---|---|
| `source_id` | 主库前缀式 ID（prod_xxx / law_xxx / std_xxx），与对应 JSON 条目 `source_id` 一致 |
| `source_file` | 证据 PDF 文件名（对应 `references/products|laws|standards/` 下文件） |
| `source_url` | 来源 URL |
| `source_url_status` | URL 核验状态（verified_official 等） |
| `url_verification_note` | URL 核验备注 |
| `source_type` | 来源类型（official_privacy_policy / legal_text / standard_text 等） |
| `collected_at` | 采集日期 YYYY-MM-DD |

分组独有字段：

| 分组 | 独有字段 |
|---|---|
| products | `product_name`（对应产品名） |
| laws | `law_name` |
| standards | `standard_name` |

少量条目附加字段：`replaced_by_source_id` / `replacement_note`（被替代来源标记，如 prod_006 → SRC-043，共 1 条）。

**注意**：主库条目的**证据信息**（`evidence_status` / `document_status` / `last_verified` / `verification_notes` 等）位于**对应 JSON 条目**（products.json / laws.json / standards.json）内，registry 主库条目不含这些字段。

### 5.2 supplemental registry（17 条，SRC-040~056）

公共字段（与主库相同）：`source_id`（SRC-040~056）/ `source_file` / `source_url` / `source_url_status` / `source_type` / `collected_at`。

补充条目独有字段：

| 字段 | 说明 |
|---|---|
| `category` | 证据类别（如 product） |
| `entity` | 来源主体（公司/机构） |
| `document_name` | 文档名称 |
| `document_status` | 文档核验备注（如"General Privacy Policy（非混元专项政策）"） |
| `evidence_status` | 来源质量（complete_source / verified_official 等） |
| `original_filename` | 原始文件名（可能含中文） |
| `related_product_id` | 关联产品条目（→ prod_xxx） |
| `note` | 登记备注（如重复快照说明、URL 提取自页眉等） |
| `evidence_role` | 证据角色（仅个别条目存在） |

**注意**：补充条目**无** `last_verified` 字段；其时效信息以 `collected_at` 与关联 JSON 条目的 `last_verified` 为准。

### 5.3 引用解析规则
- source_id 唯一；两套 ID 并存（主库前缀式 + 补充序号式 SRC-040~056）。
- 解析字段引用 source_id 时：先查主库分组（products/laws/standards），再查 supplemental 分组（经 related_product_id 关联产品）。
- URL 三级降级解析：字段级 `*_source_url` → 来源级（registry `source_url`）→ 条目级（JSON `source_url`）。
- 关键补充来源：SRC-040/050（腾讯）、SRC-041（文心一言，URL 缺失——已知 P2）、SRC-042（Google）、SRC-043（xAI，替代 prod_006）、SRC-044（Microsoft）、SRC-045~049（Anthropic）、SRC-051（Grok FAQ）、SRC-052（Gemini）、SRC-053/054（Kimi）、SRC-055/056（Perplexity）。

---

## 6. 字段解析函数（验证用）

```python
# Products 字段状态
def prod_status(entry, field):
    return entry.get(f"{field}_status")          # explicitly_stated | explicitly_not_applicable | not_disclosed

# Laws/Standards 字段状态（前缀编码）
def law_std_status(entry, field):
    v = entry.get(field)
    if not v or v.strip() == "":
        return None                              # 缺失（知识库当前为 0）
    for prefix in ("not_applicable", "not_disclosed", "not_addressed_in_document"):
        if v.startswith(prefix):
            return prefix
    return "explicitly_stated"
```
