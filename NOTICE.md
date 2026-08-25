# NOTICE — 第三方资料与来源声明

本文件说明本项目（AI Privacy & Ethics Boundary Assistant）中第三方资料的处理方式与版权状态。**本项目对外分发包不包含任何第三方原始文档副本**；全部事实信息均以引用方式回指官方公开来源（source_url）。

---

## 1. 知识库事实来源（引用式，非随包分发）

四份核心 JSON 中的每个业务字段均带字段级或条目级 provenance（`source_id` / `source_url` / `evidence_note`），指向官方公开文档。公开包仅包含字段值、状态判定与引用链接，**不包含**原始文档全文或副本。

| 来源类别 | 数量 | 版权状态 | 公开包处理 |
|---|---|---|---|
| 产品隐私政策/帮助文档（15 个 AI 产品） | 15 个官方来源 | 各公司版权作品 | **不随包分发**；JSON 保留官方 source_url 引用 |
| 法律法规（中国 8 + 欧盟 4 + 美国 3） | 15 个官方来源 | 中国：政府官方文件，依《著作权法》第五条不适用著作权；欧盟：EUR-Lex reuse 政策允许（须注明来源）；美国：public domain | **不随包分发**；JSON 保留官方 source_url |
| 标准/框架全文（NIST / OECD / UNESCO / OWASP / IEEE / CoE） | 9 个官方来源 | NIST：美国政府作品 public domain；OWASP：CC BY-SA 4.0；OECD / IEEE / UNESCO / CoE：各有版权条款 | **不随包分发**；JSON 保留官方 source_url |

- **source_registry.json** 共登记 56 个来源（主库 39 = products 15 + laws 15 + standards 9；supplemental 17），全部为官方来源，`incomplete_source = 0`。
- 唯一例外 SRC-041（文心一言）未登记独立 URL，降级为条目级官方政策链接（`https://privacy.baidu.com/policy`），回答时如实标注。

## 2. 第三方原始文档（不随公开包分发）

本项目引用的第三方法律、标准、产品资料均为官方公开文档，版权归各权利方所有。对外分发包（含代码仓库）**不包含**任何第三方原始文档副本：

- 全部事实信息均以引用方式回指官方 source_url；
- 使用者如需核验，请访问各权利方官方页面；
- 如需将第三方材料随私有/内部渠道分发，须另行获得各权利方授权。

## 3. 本项目原创内容（受 MIT License 覆盖）

- 四 JSON 的字段结构、三态判定（explicitly_stated / explicitly_not_applicable / not_disclosed）、证据编排与中文/英文说明文字；
- Skill 文档、验证脚本、README、CHANGELOG、本 NOTICE 与 LICENSE 文件；
- 上述原创内容适用 LICENSE 文件声明的 **MIT License**（2026-08-25 定稿）——**仅适用于本项目自身创作内容**；第三方被引用材料归各权利方所有，见本文件第 1/2/4/5 节。

## 4. 商标与标识

本项目中出现的产品名称、公司名称、标准名称（如 ChatGPT、Gemini、GDPR、NIST AI RMF 等）仅用于事实性描述与来源标注，不构成商标使用或背书暗示；相关商标归各自权利人所有。

## 5. 侵权投诉与联系

如认为本项目内容侵犯任何第三方权利，请提供具体来源与说明，我们将核实后处理（发布阶段联系人信息随发布者实名信息一并公开）。
