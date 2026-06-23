# Vehicle Diagnostic Agent

车辆远程诊断系统Linux端代理程序，部署在车载诊断设备上，负责与Web服务器和车辆ECU通信。

## 功能特性

- **服务器通信**：通过TCP/TLS与Web服务器通信，接收诊断指令并上报结果
- **CAN总线通信**：通过SocketCAN与车辆ECU通信，支持ISO 14229 UDS协议
- **车载以太网通信**：支持DoIP协议（ISO 13400），用于高速数据传输
- **诊断服务**：读取/写入数据、读取/清除DTC、安全访问等
- **软件刷写**：支持ECU软件刷写，包括擦除、传输、校验等完整流程
- **状态监控**：实时监控设备状态、硬件状态、任务状态
- **告警上报**：检测异常情况并及时上报

## 技术栈

- Python 3.8.10
- python-can 4.6.1（CAN通信）
- udsoncan 1.26.0（UDS协议）
- doipclient 1.2.1（DoIP协议）
- Pydantic 2.0+（数据验证）
- asyncio（异步框架）

## 项目结构

```
vehicle_diag_agent/
├── src/
│   ├── communication/      # 服务器通信模块
│   ├── vehicle/            # 车辆通信模块（CAN/DoIP）
│   ├── task/               # 任务执行引擎
│   ├── state/              # 状态管理模块
│   ├── logging/            # 日志审计模块
│   └── config/             # 配置管理模块
├── tests/                  # 单元测试
├── config/                 # 配置文件目录
├── logs/                   # 日志目录
├── requirements.txt        # 依赖清单
└── main.py                 # 主程序入口
```

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 快速启动（虚拟CAN测试）

无需真实硬件，使用虚拟CAN接口测试：

```bash
cd vehicle_diag_agent
python start.py
```

输出示例：
```
======================================================================
       车辆诊断代理 - 快速启动测试
======================================================================

📋 配置信息:
   • 接口类型: virtual
   • 通道: test_channel
   • 请求ID: 0x7E0
   • 响应ID: 0x7E8

🔧 初始化步骤:
   [1/3] 创建CAN连接... ✓
   [2/3] 打开CAN总线... ✓
   [3/3] 建立ISO-TP连接... ✓

======================================================================
       ✅ 启动成功!
======================================================================
```

### 3. 配置SocketCAN（Linux生产环境）

```bash
# 加载CAN接口
sudo modprobe can
sudo modprobe can_raw

# 配置CAN接口（示例：can0，500kbps）
sudo ip link set can0 type can bitrate 500000
sudo ip link set up can0

# 验证接口
ip link show can0
```

### 4. 配置文件

复制配置模板并修改：

```bash
cp config/device.yaml.template config/device.yaml
```

编辑`config/device.yaml`，配置服务器地址、CAN接口、DoIP等参数。

## 使用

### 启动程序（生产环境）

```bash
python main.py
```

### 运行测试

```bash
# 运行所有测试
pytest tests/

# 运行测试并生成覆盖率报告
pytest --cov=src tests/
```

## 配置说明

### 服务器配置

```yaml
server:
  url: "192.168.1.100"
  port: 8080
  device_id: "device_001"
  tls_enabled: true
  cert_file: "./certs/client.crt"
  key_file: "./certs/client.key"
```

### CAN配置

```yaml
can:
  interface: "can0"
  bitrate: 500000
  request_id: 0x7E0
  response_id: 0x7E8
```

### DoIP配置

```yaml
doip:
  ip_address: "192.168.1.100"
  port: 13400
  protocol_version: 2
  source_address: 0x0E00
  target_address: 0x00E0
```

## 开发

### 代码风格

```bash
# 格式化代码
black src/ tests/

# 检查代码风格
flake8 src/ tests/

# 类型检查
mypy src/
```

## 文档

- [需求规格文档](../.opencode/specs/vehicle_diag/spec.md)
- [设计文档](../.opencode/specs/vehicle_diag/design.md)
- [任务清单](../.opencode/specs/vehicle_diag/tasks.md)

## 许可证

MIT License
