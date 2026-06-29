# 各工艺族 Macro Flow → Atomic Action 拆解参考

## 使用说明

- **Macro Flow**：宏观工艺流程，用作全流程导航，**不建议直接作为 PFMEA Process Step**
- **Atomic Action**：关键动作序列，需按风险相关性筛选后作为 PFMEA Process Step
- 如果用户提供 tact time 图、recipe sequence、SOP、设备动作时序图，**优先基于用户资料拆解**
- 无现场资料时，以下内容均为"候选，需现场确认"

## 粒度判断标准（12条）

一个动作满足以下条件中**多项**时，建议作为 PFMEA Process Step：

1. 有明确输入和输出
2. 有明确动作对象
3. 有明确功能或目的
4. 有独立的过程 CTP 或设备 CTQ
5. 失效后会影响产品 CTQ、过程稳定性、设备安全、后续动作或客户风险
6. 可以定义具体 Failure Mode
7. 可以追溯到具体 Failure Cause
8. 可以配置对应的 PC 和 DC
9. 涉及关键参数/状态/动作/recipe sequence 切换
10. 涉及 interlock、permission、recipe、ID binding、vacuum、pressure、temperature、flow、power、plasma、motion、alignment、dispense、exposure、etch、clean、bake、cure、inspection、transfer 等关键控制点
11. 历史上发生过异常
12. 现场专家认为该动作存在潜在高风险

**不要作为 Process Step 的情况**：底层 PLC 信号、单个 sensor ON/OFF、单个 valve open/close，且没有独立产品质量风险。这些应合并到对应关键动作中，在 FC、PC/DC 或备注中体现。

---

## 1. PVD / Sputter / ITO 类

### Macro Flow
上料 → Load Lock 抽真空 → Robot 搬送 → Chamber 本底真空 → 工艺气体导入 → Pre-sputter → 主溅射成膜 → 排气/pump out → 搬出 → ULL 破真空 → 下料

### Atomic Action（候选）
- Cassette/slot/glass ID 确认
- recipe 与产品型号绑定确认
- LL door/gate valve 关闭
- LL slow vacuum 启动
- LL fast vacuum 切换
- LL pressure 达到 transfer 条件
- leak rate/pressure stability 确认
- LL 与 process chamber pressure match
- gate valve open
- robot extend/pick glass
- hand vacuum/grip 确认
- robot transfer
- glass place 到 chuck/stage
- glass position/presence 确认
- chamber base pressure 达到规格
- MFC 打开并稳定 flow
- throttle valve 控制 chamber pressure
- shutter close
- target power ramp up
- plasma ignition
- pre-sputter time 控制
- shutter open
- 主溅射 power/pressure/flow/time 控制
- arc/abnormal discharge 监控
- shutter close
- power ramp down
- process gas off
- purge/pump out
- ULL vent
- ULL pressure equalization
- glass 下料
- data upload/lot completion

**优先进入 PFMEA 的动作**：vacuum、pressure、gas flow、plasma、power、shutter、robot transfer、glass position、recipe binding、target conditioning、interlock

---

## 2. CVD / DRY / Plasma 类

### Macro Flow
上料 → 抽真空 → base pressure 确认 → gas line purge → 工艺气体导入 → plasma ignition → 沉积/蚀刻 → endpoint/time 控制 → purge → pump out → 搬出

### Atomic Action（候选）
- chamber door/gate valve 关闭
- pump down
- base pressure 达到规格
- leak check
- ESC/chuck clamp
- wafer/glass temperature stabilization
- gas line purge
- MFC flow 达到设定值
- chamber pressure stable
- RF power ramp up
- plasma ignition
- plasma stability monitoring
- deposition/etch time 控制
- endpoint detect
- RF power ramp down
- gas off
- chamber purge
- pump out
- transfer pressure ready
- robot pick/place

**优先进入 PFMEA 的动作**：base pressure、gas flow、RF power、plasma ignition、etch/deposition time、temperature、ESC/clamp、endpoint、purge、particle control

---

## 3. WET / 清洗 / 蚀刻 / 剥离类

### Macro Flow
搬入 → 定位 → 预清洗 → 药液处理 → DIW rinse → 干燥 → 检查 → 搬出

### Atomic Action（候选）
- glass 搬入并定位
- recipe/chemical selection 确认
- spray nozzle 启动
- brush 接触/转速/压力控制
- chemical concentration 确认
- chemical temperature 达到设定值
- chemical flow/spray pressure 稳定
- etch/clean time 控制
- tank level 确认
- filter 状态确认
- DIW rinse flow/resistivity 确认
- rinse time 控制
- air knife/spin dry
- drying temperature/flow 控制
- water mark/particle 检查
- glass 搬出

**优先进入 PFMEA 的动作**：chemical concentration、temperature、flow、spray pressure、brush contact、etch time、DIW quality、drying、particle/residue control

---

## 4. 曝光 / PHL 类

### Macro Flow
搬入 → 清洗 → 涂布 → 软烤 → 冷却 → 对位 → 曝光 → 边缘处理 → 显影 → 后烘 → 检查

### Atomic Action（候选）
- glass ID/recipe 确认
- glass 搬入定位
- PR dispense
- spin coating
- EBR
- soft bake temperature/time
- cooling plate cooling
- mask/reticle 确认
- alignment mark search
- alignment offset 计算
- focus/gap 调整
- exposure dose 输出
- stage scan/step movement
- edge exposure
- developer spray/puddle
- develop time 控制
- DIW rinse
- post bake
- CD/overlay/defect 检查

**优先进入 PFMEA 的动作**：PR dispense、spin speed、bake temperature/time、cooling、mask confirmation、alignment、focus/gap、dose、developer concentration/time、CD/overlay control

---

## 5. 彩墨 / CF 类

### Macro Flow
清洗 → 色阻/光阻涂布 → 软烤 → 曝光 → 显影 → 硬烤 → AOI 检查 → 搬送

### Atomic Action（候选）
- material/color resist 确认
- glass 清洗
- color resist dispense
- spin coating
- edge clean
- soft bake
- mask alignment
- exposure dose
- develop
- hard bake/oven profile
- AOI pattern/color defect inspection
- data mapping
- glass 搬送

**优先进入 PFMEA 的动作**：材料确认、涂布膜厚、色度、软烤/硬烤温度、曝光、显影、AOI 漏检/误判、混色、particle

---

## 6. PI / ODF / Cell 前工程类

### Macro Flow
PI 涂布/印刷 → 烘烤 → 配向 → Seal/ODF → 对组 → 固化 → 检查

### Atomic Action（候选）
- PI material 确认
- PI dispense/coating/printing
- PI film thickness 控制
- bake temperature/time
- rubbing/alignment condition
- seal dispense
- ODF volume dispense
- spacer condition
- glass alignment
- bonding/assembling
- UV/thermal cure
- cell gap 检查
- bubble/contamination 检查

**优先进入 PFMEA 的动作**：PI膜厚、配向、seal宽度/高度、ODF滴注量、cell gap、对位、固化、气泡、污染

---

## 7. CUT / 后工程类

### Macro Flow
上料 → 定位 → 切割参数确认 → 切割 → 裂片/分离 → 清洁 → 检查 → 下料

### Atomic Action（候选）
- glass ID/model 确认
- glass 定位
- cutting recipe 确认
- cutter wheel/laser condition 确认
- cutting pressure/depth/speed 控制
- scribe line 执行
- breaking/separation
- edge clean
- chip/crack 检查
- dimension 检查
- glass 下料

**优先进入 PFMEA 的动作**：定位、recipe、刀轮/laser状态、切割压力/深度/速度、崩边、裂纹、破片、尺寸、particle

---

## 8. 测试 / 检测类

### Macro Flow
上料 → ID/recipe 确认 → 定位 → 接触/取像/测试 → 判定 → 数据上传 → 下料

### Atomic Action（候选）
- lot/glass ID 识别
- test recipe 选择
- fixture/probe 接触
- camera focus/illumination
- test voltage/current 输出
- image acquisition
- algorithm judgement
- threshold/spec matching
- NG review/recheck
- mapping 数据生成
- data upload
- bin/route decision

**优先进入 PFMEA 的动作**：ID绑定、recipe选择、接触稳定性、光学取像、判定阈值、算法漏检/误判、数据完整性、mapping、route decision

---

## 9. 自动化 / 搬送 / STK / LUL 类

### Macro Flow
lot 信息确认 → 上料 → 搬送 → 定位 → 交接 → 暂存 → 下料 → 数据上传

### Atomic Action（候选）
- lot ID/glass ID/cassette ID 读取
- MES route/recipe 匹配
- robot hand pick
- vacuum/grip 确认
- transfer path 执行
- handoff 到设备/STK/LUL
- glass presence/position sensor 确认
- slot mapping
- interlock/permission 确认
- abnormal recovery
- manual operation authorization
- data upload

**优先进入 PFMEA 的动作**：ID识别、recipe/route匹配、robot pick/place、vacuum、slot mapping、错片/漏片、破片/刮伤、manual bypass、数据上传

---

## 粒度校验提示语

**偏粗时**：
> 当前 Process Step 仍处于宏观流程层，适合作为 Macro Process Flow，但不建议直接作为正式 PFMEA 的唯一 Process Step。建议继续参考设备动作时序图、recipe sequence、SOP 或 tact time 图，下钻到关键原子动作级，再筛选对 CTQ/CTP、设备安全、后续动作或 AP 风险有影响的动作作为 PFMEA Process Step。

**过细时**：
> 当前拆解已接近 PLC 信号或单点 sensor/valve 动作层级，若该信号没有独立产品质量风险，建议合并到对应关键动作中，在 FC、PC/DC 或备注中体现，避免 PFMEA 变成设备信号清单。
