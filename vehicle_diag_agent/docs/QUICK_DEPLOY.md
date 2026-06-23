# 快速部署指南

## 硬件准备

### 本地电脑 (Windows)
- Windows 10/11
- Python 3.8+
- 网络连接

### Linux开发板
- 树莓派4 / BeagleBone / NXP i.MX / x86工控机
- Python 3.8+
- CAN接口 (SocketCAN)
- 以太网接口

## 快速部署步骤

### 本地电脑 (5分钟)

```powershell
# 1. 进入项目目录
cd vehicle_diag_agent

# 2. 运行部署脚本
deploy\deploy_windows.bat

# 3. 测试本地运行
python start.py
```

### Linux开发板 (10分钟)

#### 方式A: 自动部署

```bash
# 1. 传输代码到开发板
scp -r vehicle_diag_agent user@192.168.1.100:~/

# 2. SSH登录
ssh user@192.168.1.100

# 3. 运行部署脚本
cd vehicle_diag_agent
bash deploy/deploy_linux.sh

# 4. 编辑配置
vim config/device.yaml

# 5. 启动服务
sudo systemctl start vehicle-diag
```

#### 方式B: 手动部署

```bash
# 1. 安装依赖
sudo apt-get update
sudo apt-get install -y python3-pip can-utils

# 2. 配置CAN
sudo modprobe can can_raw
sudo ip link set can0 type can bitrate 500000
sudo ip link set up can0

# 3. 安装Python包
cd vehicle_diag_agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. 配置并启动
cp config/device.yaml.template config/device.yaml
vim config/device.yaml
python main.py
```

## 配置要点

### 本地电脑配置 (config/device.yaml)

```yaml
server:
  url: "localhost"  # 本地测试
  port: 8080

can:
  interface: "virtual"  # 虚拟CAN测试
  channel: "test_channel"
```

### Linux开发板配置 (config/device.yaml)

```yaml
server:
  url: "192.168.1.10"  # 本地电脑IP
  port: 5000

can:
  interface: "socketcan"  # 物理CAN
  channel: "can0"
  bitrate: 500000
```

## 验证部署

### 本地电脑验证

```powershell
# 运行测试
python start.py

# 预期输出:
# ✅ 虚拟CAN连接测试成功!
#    - 接口类型: virtual
#    - 通道: test_channel
```

### Linux开发板验证

```bash
# 检查服务状态
sudo systemctl status vehicle-diag

# 检查CAN接口
ip link show can0

# 测试CAN通信
cansend can0 7E0#2201
candump can0

# 查看日志
tail -f /var/log/vehicle_diag_agent/vehicle_diag_agent.log
```

## 网络配置

### 简单网络拓扑

```
本地电脑 (192.168.1.10)
    │
    │ 以太网
    │
Linux开发板 (192.168.1.100)
    │
    │ CAN总线
    │
车辆OBDII
```

### IP地址配置

**本地电脑 (Windows):**
```powershell
# 设置静态IP
netsh interface ip set address "以太网" static 192.168.1.10 255.255.255.0 192.168.1.1
```

**Linux开发板:**
```bash
# 设置静态IP
sudo ip addr add 192.168.1.100/24 dev eth0
```

## 测试诊断功能

### 从本地电脑发送任务

```python
# test_remote.py
import requests

# 发送诊断任务
response = requests.post(
    'http://192.168.1.100:8080/task',
    json={
        "task_type": "diagnose",
        "target_ecu": {"name": "EngineECU", "can_id": "0x7e0"},
        "service_id": "0x22",
        "parameters": ["0xF187"],
        "timeout": 5
    }
)

print(response.json())
```

## 故障排查

### CAN接口问题

```bash
# 检查内核模块
lsmod | grep can

# 重新加载
sudo modprobe -r can can_raw
sudo modprobe can can_raw

# 检查权限
ls -l /dev/net/tun
sudo chmod 666 /dev/net/tun
```

### 网络连接问题

```bash
# 测试连接
ping 192.168.1.100

# 检查端口
netstat -tuln | grep 8080

# 检查防火墙
sudo ufw status
sudo ufw allow 8080
```

### 服务问题

```bash
# 查看服务状态
sudo systemctl status vehicle-diag

# 查看详细日志
sudo journalctl -u vehicle-diag -n 100

# 重启服务
sudo systemctl restart vehicle-diag
```

## 下一步

1. ✅ 完成部署和测试
2. 🔧 连接真实车辆
3. 📊 实现诊断功能
4. 🚀 部署到生产环境

## 获取帮助

- 查看详细文档: `docs/HARDWARE_DEPLOYMENT.md`
- 查看诊断任务: `docs/DIAGNOSTIC_TASKS.md`
- 查看生产指南: `docs/PRODUCTION_GUIDE.md`
