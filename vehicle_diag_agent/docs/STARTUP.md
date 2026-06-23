# 车辆诊断代理 - 启动指南

## 快速开始（无需硬件）

### 1. 安装依赖

```bash
cd vehicle_diag_agent
pip install -r requirements.txt
```

### 2. 运行快速启动测试

```bash
python start.py
```

这将使用虚拟CAN接口测试系统，无需真实硬件。

### 3. 运行单元测试

```bash
python -m pytest tests/ -v
```

## 生产环境部署（Linux + SocketCAN）

### 1. 配置SocketCAN接口

```bash
# 加载CAN内核模块
sudo modprobe can
sudo modprobe can_raw

# 配置CAN接口（can0，500kbps）
sudo ip link set can0 type can bitrate 500000
sudo ip link set up can0

# 验证接口状态
ip link show can0
```

### 2. 修改配置文件

```bash
cp config/device.yaml.template config/device.yaml
```

编辑 `config/device.yaml`：

```yaml
can:
  interface: "socketcan"
  channel: "can0"          # 实际CAN接口名
  bitrate: 500000
  request_id: 0x7E0
  response_id: 0x7E8
```

### 3. 启动代理程序

```bash
python main.py
```

## 配置说明

### CAN配置

| 参数 | 说明 | 示例 |
|------|------|------|
| interface | 接口类型 | `socketcan` / `virtual` |
| channel | 通道名称 | `can0` / `vcan0` |
| bitrate | 波特率 | `500000` (500kbps) |
| request_id | 请求CAN ID | `0x7E0` |
| response_id | 响应CAN ID | `0x7E8` |

### DoIP配置

| 参数 | 说明 | 示例 |
|------|------|------|
| ip_address | ECU IP地址 | `192.168.1.100` |
| port | DoIP端口 | `13400` |
| source_address | 客户端逻辑地址 | `0x0E00` |
| target_address | ECU逻辑地址 | `0x00E0` |

### 服务器配置

| 参数 | 说明 | 示例 |
|------|------|------|
| url | 服务器地址 | `192.168.1.100` |
| port | 服务器端口 | `8080` |
| device_id | 设备唯一标识 | `device_001` |
| tls_enabled | 启用TLS加密 | `true` |

## 诊断功能

### 支持的UDS服务

- ✅ 诊断会话控制 (0x10)
- ✅ 安全访问 (0x27)
- ✅ 通信控制 (0x28)
- ✅ 测试器在线 (0x3E)
- ✅ 通过标识符读数据 (0x22)
- ✅ 通过标识符写数据 (0x2E)
- ✅ 例程控制 (0x31)
- ✅ 请求下载 (0x34)
- ✅ 请求上传 (0x36)
- ✅ 数据传输 (0x36)
- ✅ 读取DTC (0x19)
- ✅ 清除DTC (0x14)

### 典型诊断流程

```
1. 建立连接 (CAN/DoIP)
2. 切换会话 (Default -> Extended)
3. 安全访问 (如需要)
4. 执行诊断服务
5. 读取结果
6. 断开连接
```

## 日志查看

```bash
# 查看运行日志
tail -f logs/vehicle_diag_agent.log

# 查看审计日志
tail -f logs/audit/audit.log
```

## 故障排查

### CAN接口无法打开

```bash
# 检查接口是否存在
ip link show can0

# 检查权限
sudo chmod 666 /dev/net/tun
```

### UDS通信超时

- 检查CAN ID配置是否正确
- 检查ECU是否在线
- 检查波特率是否匹配

### 安全访问失败

- 检查安全算法是否正确
- 检查种子-密钥参数

## 开发测试

### 运行示例代码

```bash
# 虚拟CAN测试
python examples/test_virtual_can.py

# 完整演示
python examples/start_demo.py
```

### 编写新测试

在 `tests/` 目录下创建测试文件：

```python
import pytest
from src.vehicle.can_connection import CANConnection

def test_can_connection():
    conn = CANConnection(interface='test', bustype='virtual')
    conn.open_bus()
    assert conn._bus is not None
    conn.close()
```
