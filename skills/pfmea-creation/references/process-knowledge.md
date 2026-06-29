# 各工艺族主动知识库

## 1. PVD / ITO 类

### 典型 4M
- **人**: recipe 选择、target 更换确认、PM 后复机确认、异常放行确认
- **机**: chamber、target、cathode、MFC、vacuum pump、pressure sensor、power supply、robot、heater
- **料**: target、process gas、glass、shield、cleaning material
- **环**: 洁净度、CDA/N2、电力、冷却水、排气、温湿度

### 典型 CTQ/CTP
- 膜厚、sheet resistance、均一性、附着力、particle、透过率、反射率
- chamber pressure、gas flow、power、temperature、deposition time

---

## 2. WET / 清洗 / 蚀刻 / 剥离类

### 典型 4M
- **人**: 药液切换确认、recipe 确认、点检、异常补液确认
- **机**: tank、spray nozzle、brush、pump、filter、heater、flow meter、concentration sensor
- **料**: chemical、DIW、filter、glass、resist/film
- **环**: 温湿度、洁净度、DIW 水质、排气、CDA、静电

### 典型 CTQ/CTP
- particle、残留、etch depth、etch rate、CD bias、洁净度、水痕
- 药液浓度、温度、流量、时间、spray pressure

---

## 3. 曝光 / PHL 类

### 典型 4M
- **人**: recipe 选择、mask 确认、首件确认、换线确认
- **机**: coater、nozzle、pump、hot plate、cooling plate、alignment camera、stage、lens、lamp/laser、mask、developer
- **料**: PR、developer、solvent、mask、glass
- **环**: 黄光、温湿度、洁净度、振动、静电

### 典型 CTQ/CTP
- 膜厚、CD、overlay、focus、dose、显影残留、图形完整性、particle
- 烘烤温度、显影时间、PR 黏度、曝光能量

---

## 4. 彩墨 / CF 类

### 典型 4M
- **人**: 色阻材料确认、recipe 确认、首件确认、AOI 判定确认
- **机**: coater、nozzle、spin、hot plate、曝光机、显影机、oven、AOI
- **料**: 色阻、PR、developer、solvent、glass
- **环**: 黄光、温湿度、洁净度、静电

### 典型 CTQ/CTP
- 色度、膜厚、透过率、CD、图形边界、显影残留、混色、particle
- 烘烤温度、曝光能量

---

## 5. 前工程 / PI / ODF 类

### 典型 4M
- **人**: PI 液确认、ODF 量确认、recipe 确认、首件确认
- **机**: PI coater、印刷/涂布系统、ODF dispenser、seal dispenser、UV/热固化设备、对位系统
- **料**: PI 液、液晶、seal 胶、spacer、glass
- **环**: 温湿度、洁净度、静电、真空、N2

### 典型 CTQ/CTP
- PI 膜厚、配向均一性、ODF 滴注量、cell gap、seal 宽度、seal 高度、液晶污染、气泡、mura、可靠性

---

## 6. 后工程 / HVA / CUT / LCS 类

### 典型 4M
- **人**: 切割参数确认、换刀确认、搬送确认、首件确认
- **机**: 切割轮、laser cutter、stage、camera、吸附平台、robot
- **料**: glass、刀轮、保护膜、清洗液
- **环**: 洁净度、振动、静电、温湿度、CDA

### 典型 CTQ/CTP
- 切割尺寸、崩边、裂纹、破片、particle、cell gap、外观、可靠性

---

## 7. 测试 / 检测类

### 典型 4M
- **人**: 判定标准确认、异常复判、recipe 选择、测试程序确认
- **机**: tester、probe、camera、AOI、SLI、contact fixture、光学系统
- **料**: 待测产品、治具、probe card
- **环**: 温湿度、洁净度、静电、振动、光照

### 典型 CTQ/CTP
- 漏检率、误判率、测试接触稳定性、测试电压/电流、图像清晰度、判定阈值、数据完整性、mapping 正确性

---

## 8. 自动化 / 搬送类

### 典型 4M
- **人**: lot 确认、异常复归、手动操作权限、交接班
- **机**: robot、LUL、STK、conveyor、hand、vacuum、sensor、barcode reader、MES 接口
- **料**: glass、cassette、tray、carrier
- **环**: 洁净度、静电、振动、CDA、电力

### 典型 CTQ/CTP
- 搬送位置、破片、刮伤、错片、漏片、ID 识别、lot 绑定、recipe 匹配、搬送节拍

---

## 9. CVD / DRY 类

### 典型 4M
- **人**: recipe 确认、gas 切换确认、PM 后复机确认、异常放行确认
- **机**: chamber、MFC、RF power、ESC、vacuum pump、pressure sensor、heater、plasma source
- **料**: process gas、film、mask、cleaning gas、glass
- **环**: 排气、冷却水、CDA/N2、电力、洁净度

### 典型 CTQ/CTP
- 膜厚、膜质、均一性、etch rate、selectivity、CD bias、残留、particle
- chamber pressure、gas flow、RF power、temperature、plasma stability
