# CHANGELOG — AI Privacy & Ethics Boundary Assistant

> 本项目当前处于 **P13 Pre-Publication（发布前定稿）**，发布包已生成，**尚未正式对外发布**（等待发布确认）。

## [1.1.0] — 2026-08-25（P13 Pre-Publication Finalization）

### 变更（P13）
- **License 定稿**：CC BY-NC-ND 4.0（CANDIDATE）→ **MIT License**（用户确认，2026-08-25 定稿）：
  - SKILL.md frontmatter `license: MIT`；
  - README 版本块 License 行更新，明确 **MIT 仅适用于本项目自身创作内容**，第三方被引用材料归各权利方所有；
  - LICENSE 重写为 MIT 全文 + 覆盖范围说明（原创内容界定 / 第三方不覆盖 / 53 份 PDF 不随包分发）；
  - NOTICE.md §3 原创内容分区许可引用同步为 MIT（§1/§2/§4/§5 第三方声明**零改动**）；
  - 发布清单与发布前检查报告同步更新。
- 版本号保持 v1.1.0（License 定稿不构成功能变更，按语义化版本不升版本号）。

### 验证（P13 重跑）
- validate_skill.py：10/10 结构 + 26/26 断言；
- regression_30_queries.py：30/30 ALL PASS；
- regression_external_knowledge_boundary.py：红线 9/9 + EB 6/6 + 反向 PASS；
- 四 JSON SHA-256 与 P9.1/P11/P11.1/P11.2 基线完全一致（零修改）。

## [1.1.0] — 2026-08-25（Release Candidate）

### 新增
- **P11.2 External Knowledge Boundary（外部知识边界）**：
  - 双操作模式：默认 Knowledge-Base Grounded Mode / 显式触发的 External Research Mode（SKILL.md §15、evidence_rules.md §7、query_routing.md §7）；
  - 四类信息分类标注（知识库事实 / 外部资料 / 分析性推论 / 假设）与标注模板（response_templates.md §7）；
  - not_disclosed 认知边界铁律（SKILL.md §3.3、evidence_rules.md §7.4）；
  - SKILL.md 禁止行为 13 → 14 条；test_cases.md 33 → 39 题（新增 EB-01~EB-06）；
  - 新增回归基线 `regression_external_knowledge_boundary.py`（红线 9/9 + EB 6/6 + 反向检查 PASS）；
  - 真实查询回归：Query A/B/C 修复前后对照全部合规。
- **P12 Release Packaging（本阶段）**：
  - SKILL.md frontmatter 补齐 `version` / `license`（CANDIDATE）/ `category` / `platforms`；
  - README 版本块同步 v1.1.0；License 标注候选（CC BY-NC-ND 4.0 CANDIDATE，未启用）；
  - 新增 LICENSE（候选声明）、NOTICE.md（第三方资料声明）、CHANGELOG.md；
  - 发布包结构对齐 SkillHub 推荐（SKILL.md / references / scripts / docs / LICENSE / NOTICE / CHANGELOG）。

### 修复
- （无业务数据变更；四核心 JSON 零修改）

### 验证
- validate_skill.py：10/10 结构 + 26/26 断言 + 基线 239/264 MATCH；
- regression_30_queries.py：30/30 ALL PASS；
- regression_external_knowledge_boundary.py：红线 9/9 + EB 6/6 + 反向 PASS；
- 四 JSON SHA-256 与 P9.1/P11/P11.1/P11.2 基线完全一致。

## [1.0.0] — 2026-08-25

### 新增
- P10 Skill 封装层构建（SKILL.md / schema.md / evidence_rules.md / query_routing.md / response_templates.md / test_cases.md / validate_skill.py / README.md）；
- P11 Final Release Candidate Audit：15 处测试断言 ID 错位发现；
- P11.1 Release Fix：14 行断言（15 个映射点）ID 修正、opt-out 语义铁律（一般拒绝权 ≠ AI training opt-out）、schema.md 主库/补充库字段集分离、README 补齐（版本号/安装使用/最小示例/Limitations）、新增 `regression_30_queries.py`（30/30 回归基线）。

### 验证
- validate_skill.py：10/10 + 26/26（修正后）；regression_30_queries.py：30/30（含 Q28 opt-out 规则专项 PASS）。

## 说明

- 四份核心知识库（products.json / laws.json / standards.json / source_registry.json）自基线冻结后**零修改**，SHA-256 基线持续一致。
- License 状态：**MIT License（2026-08-25 定稿）**——仅适用于本项目自身创作内容；第三方被引用材料归各权利方所有（见 NOTICE.md）；第三方原始文档不随包分发。

### 变更（P14-A Pre-Deployment）
- **发布阻塞修复（P14-A 合规检查发现并处理）**：
  - 4 个验证脚本移除默认参数中的本机绝对路径（改为基于 `__file__` 的相对推导 + 中性默认值），消除用户名与目录结构泄露；
  - 脚本注释、SKILL.md、test_cases.md 中的内部审计报告文件名引用中性化；
  - 包内 README 重写为发布包布局适配版（`references/` 相对路径、安装/验证命令与包结构一致、目录结构图更新、移除对包内不存在文件的引用）；
  - LICENSE/NOTICE 清理发布阻塞项：移除对包内不存在目录与内部文档的悬空引用、内部阶段代号、本地语料数量与本地目录路径等内部痕迹，NOTICE 改为纯第三方版权与来源边界声明（保留 CC BY-NC-ND 历史实录与 MIT 覆盖范围声明）；
  - README 中阶段代号统一为日期（2026-08-25），悬空的"报告"引用改为"验证脚本"；
  - 四核心 JSON 零修改（SHA-256 与冻结基线一致）。
