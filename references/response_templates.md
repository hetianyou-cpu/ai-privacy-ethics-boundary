# 回答模板（Response Templates）

所有回答遵循以下模板。目标：**Field → Status → Evidence → Source → Scope** 结构化输出，不确定性显式化。

---

## 1. 单字段模板（Product / Law / Standard 通用）

```
### <对象名称> — <问题主题>

**字段**：<field>
**状态**：<explicitly_stated | explicitly_not_applicable | not_disclosed>
**结论**：<字段值的忠实表述；not_disclosed 时使用证据不足句式>

**证据**：
- <evidence_note 摘要或字段值直接引用>

**来源**：
- source_id: <id>
- source_url: <url>
- collected_at: <YYYY-MM-DD>（last_verified: <YYYY-MM-DD>，如适用）

**范围（Scope）**：<适用服务/地区/账户类型/政策覆盖范围；公司级政策须注明是否点名产品>
```

### 模板使用规则
- 结论与证据必须可分：结论是字段值的改述，证据是来源原文位置。
- `explicitly_not_applicable` 必须附原因（applicability_reason）。
- `not_disclosed` 结论行固定为：
  ```
  Current official evidence is insufficient to establish this.
  （后接已检查来源 / 字段状态 / 未披露原因 / 不能推断原因，见 evidence_rules.md §5）
  ```

---

## 2. 产品比较模板（含表格）

```
### 产品比较 — <主题>（如 默认训练 / 退出机制 / 数据保留）

| 产品 | 字段值 | 状态 | 证据（来源） | 采集日期 | Scope |
|---|---|---|---|---|---|
| <A> | <值或"未披露"> | <status> | <source_id> + <evidence_note 摘要> | <collected_at> | <范围> |
| <B> | <值或"未披露"> | <status> | <source_id> + <evidence_note 摘要> | <collected_at> | <范围> |

**冲突说明**：<若两产品/来源存在版本/地区/范围/默认设置/consumer-enterprise 冲突，按 §4 输出>
**版本说明**：<各来源日期与版本，谁更新>
```

### 比较纪律
- 每个单元格必须可溯源；不允许"推测列"。
- 状态为 not_disclosed 的单元格写"官方未披露"，不写"无"或"不存在"。
- 公司级 vs 专项来源混用时，Scope 列必须标明证据层级（L1-L3）与覆盖范围。

---

## 3. 法律/标准回答模板

```
### <法律/标准名称> — <问题主题>

**法律状态**：<legal_status；adoption_date；effective_date（未写明则注明 not_specified）>
**适用范围**：<scope 字段值>
**法律规定 / 标准要求**：<对应字段值的忠实表述；标准须附 type + binding_level>
**知识库证据状态**：<explicitly_stated / not_applicable / not_disclosed / not_addressed_in_document>

**证据**：
- 条款/章节/页码：<evidence_note 或 verification_notes 中已验证的位置；不得编造>
- source_id: <id>
- source_url: <url>

**说明**：
- 若字段为 not_applicable：注明"该法/标准无此专门条款，依据其性质判定不适用（reason）"。
- 若字段为 not_disclosed：注明"法律规定什么 vs 知识库是否找到条款"的差异，禁止推断为"法律禁止/允许"。
```

---

## 4. 冲突输出模板

```
Conflict detected: Source A（<source_id>, <source_url>, <日期>）表示 "<A 表述>"；
Source B（<source_id>, <source_url>, <日期>）表示 "<B 表述>"。
Possible explanation: <版本更新 / 地区差异 / 范围差异 / 默认设置差异 / consumer-enterprise 差异>
结论：<最可靠结论（如最新版本/最具体产品政策/最匹配地区），其余按证据强度排序>
```

### 冲突输出纪律
- 不得静默选边；不得"两者都对"含糊带过；
- 同日冲突（两来源同日采集但表述冲突）同样触发本模板；
- 结论保留日期与范围限定。

---

## 5. 综合问题模板（产品实践 + 法律要求 + 行业标准）

```
### <主题> 综合分析

#### 产品实践
- 数据训练政策：<值>（<status>）
- 默认设置：<值>（<status>）
- 退出机制：<值>（<status>）
- 数据删除/保留/驻留：<值>（<status>）
- 用户控制：<值>（<status>）
- AI 风险披露：<值>（<status>）
来源：source_id / source_url / collected_at

#### 法律要求
- 适用法规：<jurisdiction + law_name + legal_status>
- 核心义务：<obligations>
- 用户权利：<user_rights>
- AI 专门要求：<ai_requirements>
- 训练数据规定：<training_data_rules>（注明状态）
- 处罚：<penalties>
来源：source_id / source_url / effective_date

#### 行业标准参考
- 标准名称/组织/类型/约束力：<name / organization / type / binding_level>
- 相关要求：<对应字段值>
来源：source_id / source_url

#### 三者关系
产品政策 ≠ 法律义务 ≠ 行业最佳实践（显式说明，不混同）

#### 风险与局限
- 证据时效：<collected_at / last_verified 日期>
- 未披露字段：<列出 not_disclosed 字段，说明不确定性>
- 冲突情况：<如有，引用 §4>
```

---

## 6. 回答通用规则

1. **确定性分级**：explicitly_stated = 确定；explicitly_not_applicable = 确定（基于性质）；not_disclosed = 不确定（官方未披露）；conflict = 需用户注意。
2. **禁止语义泄漏**：任何模板中 not_disclosed 不得改述为"不存在/被禁止/被允许"。
3. **时间戳**：关键结论后附日期。
4. **法律免责**：综合/法律类回答末尾加："本回答基于知识库当前版本（<日期>）整理，不构成法律意见。"
5. **推论标注**：分析性结论标注 "Analytical inference"。
6. **信息归类与模式纪律（P11.2）**：回答中所有事实/推论/假设按 §7 归类标注。默认 Knowledge-Base Grounded Mode 下**不得出现"外部资料"类内容**；External Research Mode 下外部资料必须单独标记并声明不属于当前知识库。**"允许推测"≠"允许引入外部事实"**——推测请求下仍处于 Grounded Mode。

---

## 7. 信息分类标注模板（P11.2 新增）

对应 SKILL.md §15.2 四类信息。任何回答中的事实/推论/假设必须显式归类标注：

### 7.1 知识库事实（A 类）

```
知识库事实：<陈述>（source_id: <id>, source_url: <url>, collected_at: <日期>）
```

### 7.2 外部资料（B 类，仅 External Research Mode）

```
外部资料（不属于当前知识库）：<陈述>（外部来源: <URL/出处>, 检索日期: <日期>）
```

### 7.3 分析性推论（C 类）

```
分析性推论（Analytical inference，前提为上述知识库事实）：<推理结论>。
前提：<列出所依据的知识库事实（source_id）>。
```

### 7.4 假设（D 类）

```
假设（Hypothesis，未经知识库验证）：<可能解释>。
说明：这只是可能解释，不能由当前知识库验证。
<若该假设需知识库外事实支撑>：这需要知识库之外的资料才能进一步验证。
```

### 7.5 因果分析问题（"为什么"类）

```
知识库只能确认：<可观测事实（附 source_id）>。
知识库没有记录<对象>的原因，因此无法从现有证据确定原因。
<如有不依赖外部事实的假设，按 7.4 输出；不得以知识库外事件作为因果前提>
```
