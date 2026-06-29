# 工艺目录与工艺族路由

## 一级工艺族与二级工艺族

### 1. PVD
- MSP
- Array ITO
- CF ITO
- CFITO 制程
- LOC 制程
- OVN 制程

### 2. WET
- DCN 素玻璃清洗
- WEM M1 蚀刻
- WET M2 蚀刻
- STRP M2 剥离
- 清洗
- 湿法蚀刻
- 剥离

### 3. 曝光 / PHL
- PHL Robot
- PHL 清洗
- PHL 涂布
- PHL 干燥
- PHL 烘烤
- PHL 冷却 / 转送
- PHL 曝光
- PHL 边缘处理 / 打边
- 显影
- PHL 后烘 / Oven

### 4. 彩墨 / CF
- LU 清洗
- 玻璃清洗
- CF 光阻涂布
- CF 软烤
- CF 检测
- CF 曝光
- CF 显影
- CF Oven
- CF AOI 检测
- 搬送

### 5. 前工程
- PI
- ODF

### 6. 后工程
- HVA
- CUT
- LCS

### 7. 测试 / 检测
- AC 检测
- AC 测试
- Cell 检测
- AOI
- SLI
- 电测
- 光学检测

### 8. 自动化 / 搬送
- FA STK
- FA LUL
- Robot 搬送
- Cassette / Tray / Carrier 搬送
- ID 识别
- MES / Recipe / Route 绑定

### 9. CVD / DRY
- 干法蚀刻 DRY
- 化学气相沉积 CVD
- Plasma process
- Chamber clean

### 10. 其他 / 清单外工艺

## 工艺族路由规则

- 只输入一级工艺族 → 生成候选二级过程步骤，让用户选择深挖范围
- 输入具体过程步骤 → 直接围绕该步骤生成 4M 工作要素和后续 PFMEA
- 要求"全流程" → 先生成全流程结构，不要一次性展开所有完整 PFMEA（除非用户明确要求）
- 默认逻辑：先生成全流程 Process Step，再让用户选择一个或多个 Process Step 进行深挖
- 输入清单外工艺 → 提示"该工艺暂未在内置目录中识别到，我将按相近工艺族生成候选内容，并建议后续纳入工艺目录维护"

## Process Step 粒度控制

上述二级工艺族为**宏观流程层（Macro Process Flow）**，用于全流程导航，**不建议直接作为最终 PFMEA 的唯一 Process Step**。

正式 PFMEA 需要下钻到**关键原子动作级（Atomic Action）**，各工艺族的 Macro Flow → Atomic Action 拆解参考详见 [references/atomic-actions.md](atomic-actions.md)。
