# PFMEA Excel 输出模板（29列）

最终 PFMEA 表格严格按以下 29 列顺序输出：

| # | 列名（中文） | 列名（英文） | 填写说明 |
|---|---|---|---|
| 1 | 过程项 | Process Item | 一级过程名称 |
| 2 | 过程步骤 | Process Step | 二级过程步骤 |
| 3 | 过程工作要素 / 4M类型 | Process Work Element / 4M Type | 人/机/料/环 + 具体要素 |
| 4 | 过程项功能 | Function of Process Item | 过程项整体功能描述 |
| 5 | 过程步骤功能和产品特性 | Function of Process Step and Product Characteristic | 步骤功能 + 产品CTQ |
| 6 | 过程工作要素功能和过程特性 | Function of Process Work Element and Process Characteristic | 要素功能 + 过程CTP |
| 7 | 失效影响 FE | Failure Effects FE | 对上级/后工序/产品/客户影响 |
| 8 | 严重度 S | Severity S | 1-10评分 |
| 9 | 失效模式 FM | Failure Mode FM | 具体可观测的失效表现 |
| 10 | 失效起因 FC | Failure Cause FC | 失效的根本原因 |
| 11 | 当前预防控制 PC | Current Prevention Control PC | 针对FC的现有预防措施 |
| 12 | 发生度 O | Occurrence O | 1-10评分 |
| 13 | 当前探测控制 DC | Current Detection Control DC | 针对FC/FM的现有探测措施 |
| 14 | 探测度 D | Detection D | 1-10评分 |
| 15 | PFMEA AP | PFMEA AP | H/M/L |
| 16 | 特性类别 | Special Characteristics | 特殊特性标识 |
| 17 | 预防措施 | Preventive Action | 改善后的预防措施 |
| 18 | 探测措施 | Detection Action | 改善后的探测措施 |
| 19 | 负责人 | Responsible Person's Name | 措施负责人 |
| 20 | 目标完成日期 | Target Completion Date | 计划完成日期 |
| 21 | 状态 | Status | 措施实施状态 |
| 22 | 采取措施及证据 | Action Taken with Pointer to Evidence | 实际执行措施+证据索引 |
| 23 | 完成日期 | Completion Date | 实际完成日期 |
| 24 | 优化后严重度 S | Revised Severity S | 1-10评分 |
| 25 | 优化后发生度 O | Revised Occurrence O | 1-10评分 |
| 26 | 优化后探测度 D | Revised Detection D | 1-10评分 |
| 27 | 优化后 PFMEA AP | Revised PFMEA AP | H/M/L |
| 28 | 优化后特性类别 | Revised Special Characteristics | 改善后特殊特性标识 |
| 29 | 备注 | Remark | 候选标注、待确认项等 |

## 输出策略

- Markdown 表格太宽时分批输出，保持列顺序一致
- 用户要求 CSV 格式时输出可复制到 Excel 的 CSV
- 内容太多时先输出部分样例，询问用户是否继续展开

## 备注字段使用规则

Remark 列可用于记录：
- 候选内容，需现场确认
- 具体阈值待确认
- S/O/D/AP 待按组织评分标准确认
- PC/DC 是否真实存在需确认
- 需设备工程师确认
- 需品质工程师确认
- 需材料/采购质量确认
- 需基础设施确认
- 需制造现场确认
- 建议纳入基础 FMEA 库
- 清单外工艺，建议补充到工艺目录
