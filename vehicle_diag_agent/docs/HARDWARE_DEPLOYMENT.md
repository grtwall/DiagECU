# 硬件部署方案 - 本地电脑 + Linux开发板

## 硬件架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        本地电脑 (Windows)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │ 开发环境  │  │ Web服务器 │  │  测试工具 │                     │
│  │ (IDE)    │  │ (Flask)  │  │ (CANoe) │                      │
│  └──────────┘  └──────────┘  └──────────┘                      │
└───────────────────────────┬─────────────────────────────────────┘
                            │ 以太网/WiFi
                            │ 192.168.1.x
┌───────────────────────────┴─────────────────────────────────────┐
│                    Linux开发板 (ARM/x86)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │诊断代理  │  │ CAN接口  │  │以太网接口│                      │
│  │(Python) │  │(SocketCAN)│  │ (DoIP)  │                      │
│  └──────────┘  └──────────┘  └──────────┘                      │
└───────────────────────────┬─────────────────────────────────────┘
                            │ CAN总线 / 车载以太网
┌───────────────────────────┴─────────────────────────────────────┐
│                        车辆 OBDII 接口                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │ EngineECU│  │   BCM    │  │   ABS    │                      │
│  └──────────┘  └──────────┘  └──────────┘                      │
└─────────────────────────────────────────────────────────────────┘
```

## 方案一：本地开发 + 远程部署

### 步骤1: 本地电脑配置（Windows）

#### 1.1 安装开发工具

```powershell
# 安装Python 3.8
# 下载: https://www.python.org/downloads/release/python-3810/

# 安装VSCode
# 下载: https://code.visualstudio.com/

# 安装Git
# 下载: https://git-scm.com/download/win

# 安装SSH客户端（Windows 10自带）
# 或使用PuTTY: https://www.putty.org/
```

#### 1.2 克隆项目

```powershell
# 克隆代码仓库
git clone <repository_url>
cd DiagECU/vehicle_diag_agent

# 安装Python依赖（用于本地测试）
pip install -r requirements.txt
```

#### 1.3 配置VSCode远程开发

```json
// .vscode/launch.json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: 当前文件",
            "type": "python",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal"
        },
        {
            "name": "Python: 远程调试",
            "type": "python",
            "request": "attach",
            "connect": {
                "host": "192.168.1.100",  # Linux开发板IP
                "port": 5678
            }
        }
    ]
}
```

#### 1.4 创建Web服务器（用于测试）

```python
# local_web_server.py - 简单的测试服务器
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

# Linux开发板地址
DEVICE_IP = "192.168.1.100"
DEVICE_PORT = 8080

@app.route('/api/v1/devices/<device_id>/tasks', methods=['POST'])
def create_task(device_id):
    """创建诊断任务"""
    task = request.json
    
    # 转发到Linux开发板
    response = requests.post(
        f'http://{DEVICE_IP}:{DEVICE_PORT}/task',
        json=task
    )
    
    return jsonify(response.json())

@app.route('/api/v1/devices/<device_id>/tasks/<task_id>', methods=['GET'])
def get_task_status(device_id, task_id):
    """查询任务状态"""
    response = requests.get(
        f'http://{DEVICE_IP}:{DEVICE_PORT}/task/{task_id}'
    )
    return jsonify(response.json())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

### 步骤2: Linux开发板配置

#### 2.1 系统准备

```bash
# SSH登录到Linux开发板
ssh user@192.168.1.100

# 更新系统
sudo apt-get update
sudo apt-get upgrade -y

# 安装基础工具
sudo apt-get install -y \
    python3.8 \
    python3-pip \
    python3-venv \
    git \
    can-utils \
    iproute2 \
    net-tools \
    vim
```

#### 2.2 配置CAN接口

```bash
# 加载CAN内核模块
sudo modprobe can
sudo modprobe can_raw
sudo modprobe vcan  # 虚拟CAN（用于测试）

# 配置物理CAN接口
sudo ip link set can0 type can bitrate 500000 restart-ms 100
sudo ip link set up can0

# 验证CAN接口
ip link show can0
# 输出: 2: can0: <NOARP,UP,LOWER_UP> ...

# 测试CAN收发
cansend can0 123#DEADBEEF
candump can0
```

#### 2.3 配置车载以太网（如果有）

```bash
# 配置以太网接口
sudo ip addr add 192.168.2.100/24 dev eth1
sudo ip link set eth1 up

# 验证连接
ping 192.168.2.1  # ECU的IP地址
```

#### 2.4 部署诊断代理

```bash
# 创建应用目录
mkdir -p ~/vehicle_diag_agent
cd ~/vehicle_diag_agent

# 方式A: 从本地电脑传输代码
# 在本地电脑执行:
scp -r vehicle_diag_agent/* user@192.168.1.100:~/vehicle_diag_agent/

# 方式B: 从Git克隆
git clone <repository_url>

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置应用
cp config/device.yaml.template config/device.yaml
vim config/device.yaml
```

#### 2.5 配置文件设置

```yaml
# config/device.yaml - Linux开发板配置
server:
  url: "192.168.1.10"  # 本地电脑IP（Web服务器）
  port: 5000
  device_id: "device_001"
  tls_enabled: false

can:
  interface: "socketcan"
  channel: "can0"
  bitrate: 500000
  request_id: 0x7E0
  response_id: 0x7E8
  timeout: 2.0

doip:
  enabled: true
  ip_address: "192.168.2.1"  # ECU IP
  port: 13400
  source_address: 0x0E00
  target_address: 0x00E0

logging:
  level: "INFO"
  log_dir: "/var/log/vehicle_diag_agent"
```

#### 2.6 创建系统服务

```bash
# 创建systemd服务
sudo vim /etc/systemd/system/vehicle-diag.service
```

```ini
[Unit]
Description=Vehicle Diagnostic Agent
After=network.target can.target
Wants=can.target

[Service]
Type=simple
User=pi
Group=pi
WorkingDirectory=/home/pi/vehicle_diag_agent
Environment="PATH=/home/pi/vehicle_diag_agent/venv/bin"
ExecStart=/home/pi/vehicle_diag_agent/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

```bash
# 启用并启动服务
sudo systemctl daemon-reload
sudo systemctl enable vehicle-diag
sudo systemctl start vehicle-diag

# 查看状态
sudo systemctl status vehicle-diag

# 查看日志
sudo journalctl -u vehicle-diag -f
```

### 步骤3: 网络配置

#### 3.1 本地电脑网络设置

```powershell
# 查看网络适配器
ipconfig /all

# 设置静态IP（如果需要）
netsh interface ip set address "以太网" static 192.168.1.10 255.255.255.0 192.168.1.1

# 测试连接
ping 192.168.1.100  # Linux开发板
```

#### 3.2 Linux开发板网络设置

```bash
# 查看网络接口
ip addr show

# 设置静态IP
sudo vim /etc/network/interfaces
```

```
# /etc/network/interfaces
auto eth0
iface eth0 inet static
    address 192.168.1.100
    netmask 255.255.255.0
    gateway 192.168.1.1
    dns-nameservers 8.8.8.8

# CAN接口
auto can0
iface can0 inet manual
    pre-up ip link set $IFACE type can bitrate 500000
    up ip link set $IFACE up
    down ip link set $IFACE down
```

```bash
# 重启网络
sudo systemctl restart networking
```

#### 3.3 防火墙配置

```bash
# Linux开发板
sudo ufw allow from 192.168.1.10 to any port 8080  # 允许Web服务器访问
sudo ufw enable

# 本地电脑 (Windows防火墙)
# 控制面板 -> Windows Defender防火墙 -> 高级设置
# 新建入站规则: 端口5000 (Web服务器)
```

### 步骤4: 开发工作流

#### 4.1 本地开发流程

```powershell
# 1. 在本地电脑编写代码
code vehicle_diag_agent/

# 2. 本地测试（使用虚拟CAN）
python start.py

# 3. 运行单元测试
python -m pytest tests/ -v

# 4. 代码同步到开发板
scp -r src/ user@192.168.1.100:~/vehicle_diag_agent/

# 或使用rsync
rsync -avz --delete src/ user@192.168.1.100:~/vehicle_diag_agent/src/
```

#### 4.2 远程调试

```bash
# 在Linux开发板启动调试模式
pip install debugpy
python -m debugpy --listen 0.0.0.0:5678 --wait-for-client main.py
```

```python
# 或在代码中启用调试
import debugpy
debugpy.listen(("0.0.0.0", 5678))
debugpy.wait_for_client()
```

#### 4.3 实时日志查看

```bash
# 方式1: SSH查看日志
ssh user@192.168.1.100
tail -f /var/log/vehicle_diag_agent/vehicle_diag_agent.log

# 方式2: 本地电脑远程查看
ssh user@192.168.1.100 "tail -f /var/log/vehicle_diag_agent/vehicle_diag_agent.log"

# 方式3: systemd日志
ssh user@192.168.1.100 "sudo journalctl -u vehicle-diag -f"
```

### 步骤5: 硬件连接

#### 5.1 CAN总线连接

```
Linux开发板           CAN收发器          车辆OBDII
┌──────────┐        ┌──────────┐       ┌──────────┐
│          │        │          │       │          │
│   CAN H ─┼────────┤ CAN H    ├───────┤ CAN H    │
│          │        │          │       │          │
│   CAN L ─┼────────┤ CAN L    ├───────┤ CAN L    │
│          │        │          │       │          │
│   GND   ─┼────────┤ GND      ├───────┤ GND      │
│          │        │          │       │          │
└──────────┘        └──────────┘       └──────────┘
```

**CAN收发器选择:**
- MCP2515 (SPI接口)
- PEAK PCAN-USB (USB接口)
- Vector VN1610 (USB接口)

#### 5.2 车载以太网连接

```
Linux开发板           以太网交换机        车辆网关
┌──────────┐        ┌──────────┐       ┌──────────┐
│          │        │          │       │          │
│  Eth0   ─┼────────┤ Port 1   │       │          │
│          │        │          ├───────┤ DoIP     │
│          │        │ Port 2   │       │          │
│          │        └──────────┘       └──────────┘
└──────────┘
```

### 步骤6: 测试验证

#### 6.1 CAN总线测试

```bash
# Linux开发板执行
# 发送测试帧
cansend can0 7E0#2201

# 监听响应
candump can0,7E8:FFF

# 使用cangen生成测试流量
cangen can0 -g 100 -I 7E0 -D 2201
```

#### 6.2 诊断功能测试

```python
# 本地电脑执行测试脚本
# test_remote_diagnosis.py

import requests
import time

DEVICE_IP = "192.168.1.100"
DEVICE_PORT = 8080

# 测试1: 读取VIN
response = requests.post(
    f'http://{DEVICE_IP}:{DEVICE_PORT}/task',
    json={
        "task_type": "diagnose",
        "target_ecu": {"name": "BCM", "can_id": "0x720"},
        "service_id": "0x22",
        "parameters": ["0xF187"],
        "timeout": 5
    }
)

task_id = response.json()['task_id']
print(f"任务ID: {task_id}")

# 等待结果
time.sleep(2)

result = requests.get(f'http://{DEVICE_IP}:{DEVICE_PORT}/task/{task_id}')
print(f"结果: {result.json()}")
```

#### 6.3 性能测试

```bash
# Linux开发板性能监控
top
htop
iotop

# CAN总线负载
canbusload can0@500000

# 网络流量
iftop
```

## 方案二：交叉编译部署（ARM开发板）

### 如果Linux开发板是ARM架构（如树莓派）

```bash
# 本地电脑 (x86_64)
# 使用QEMU模拟ARM环境测试

# 安装QEMU
sudo apt-get install qemu-user-static

# 使用Docker构建ARM镜像
docker buildx build --platform linux/arm/v7 -t vehicle-diag:arm .

# 传输到开发板
docker save vehicle-diag:arm | ssh user@192.168.1.100 docker load
```

## 方案三：容器化部署

### 使用Docker简化部署

```dockerfile
# Dockerfile
FROM python:3.8-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 配置CAN接口
RUN modprobe can can_raw

CMD ["python", "main.py"]
```

```bash
# 构建镜像
docker build -t vehicle-diag .

# 运行容器（需要特权模式访问CAN）
docker run -d \
    --name vehicle-diag \
    --privileged \
    --network host \
    -v /dev:/dev \
    -v $(pwd)/config:/app/config \
    -v $(pwd)/logs:/app/logs \
    vehicle-diag
```

## 常见问题解决

### 问题1: CAN接口无法打开

```bash
# 检查内核模块
lsmod | grep can

# 手动加载
sudo modprobe can
sudo modprobe can_raw

# 检查设备权限
ls -l /dev/net/tun
sudo chmod 666 /dev/net/tun
```

### 问题2: 网络连接失败

```bash
# 检查网络
ping 192.168.1.100
traceroute 192.168.1.100

# 检查防火墙
sudo ufw status

# 检查端口
netstat -tuln | grep 8080
```

### 问题3: 权限问题

```bash
# 添加用户到can组
sudo usermod -a -G can $USER

# 重新登录
logout
```

## 部署检查清单

### 本地电脑
- [ ] 安装Python 3.8+
- [ ] 安装VSCode
- [ ] 配置SSH密钥
- [ ] 测试网络连接
- [ ] 本地测试通过

### Linux开发板
- [ ] 系统更新
- [ ] 安装Python 3.8+
- [ ] 配置CAN接口
- [ ] 配置以太网接口
- [ ] 部署诊断代理
- [ ] 配置systemd服务
- [ ] 设置防火墙规则
- [ ] 测试CAN通信
- [ ] 测试诊断功能

### 硬件连接
- [ ] CAN总线连接正确
- [ ] CAN终端电阻配置
- [ ] 以太网连接正常
- [ ] 电源供应稳定
- [ ] 接地良好

### 功能验证
- [ ] CAN帧收发正常
- [ ] UDS诊断服务正常
- [ ] 任务执行成功
- [ ] 日志记录正常
- [ ] 告警功能正常
