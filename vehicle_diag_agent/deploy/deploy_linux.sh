#!/bin/bash
# Linux开发板部署脚本
# 使用方法: bash deploy.sh

set -e

echo "========================================"
echo "车辆诊断代理 - Linux开发板部署"
echo "========================================"

# 配置变量
APP_DIR="$HOME/vehicle_diag_agent"
VENV_DIR="$APP_DIR/venv"
LOG_DIR="/var/log/vehicle_diag_agent"

# 步骤1: 检查系统
echo ""
echo "[1/8] 检查系统环境..."
if [ -f /etc/os-release ]; then
    . /etc/os-release
    echo "系统: $NAME $VERSION"
else
    echo "警告: 无法检测系统版本"
fi

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $PYTHON_VERSION"

if [[ ! "$PYTHON_VERSION" =~ ^3\.8 ]]; then
    echo "错误: 需要Python 3.8.x"
    exit 1
fi

# 步骤2: 安装系统依赖
echo ""
echo "[2/8] 安装系统依赖..."
sudo apt-get update
sudo apt-get install -y \
    python3-pip \
    python3-venv \
    can-utils \
    iproute2 \
    net-tools

# 步骤3: 配置CAN接口
echo ""
echo "[3/8] 配置CAN接口..."

# 加载CAN内核模块
sudo modprobe can
sudo modprobe can_raw

# 检查CAN接口是否存在
if ip link show can0 2>/dev/null; then
    echo "CAN接口 can0 已存在"
else
    echo "配置CAN接口 can0..."
    sudo ip link set can0 type can bitrate 500000 restart-ms 100
    sudo ip link set up can0
fi

# 显示CAN接口状态
ip link show can0

# 步骤4: 创建应用目录
echo ""
echo "[4/8] 创建应用目录..."
mkdir -p "$APP_DIR"
mkdir -p "$LOG_DIR"
sudo chown "$USER:$USER" "$LOG_DIR"

# 步骤5: 创建虚拟环境
echo ""
echo "[5/8] 创建Python虚拟环境..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

# 步骤6: 安装Python依赖
echo ""
echo "[6/8] 安装Python依赖..."
if [ -f "$APP_DIR/requirements.txt" ]; then
    pip install --upgrade pip
    pip install -r "$APP_DIR/requirements.txt"
else
    echo "警告: requirements.txt 不存在，跳过依赖安装"
fi

# 步骤7: 配置应用
echo ""
echo "[7/8] 配置应用..."
if [ -f "$APP_DIR/config/device.yaml.template" ]; then
    if [ ! -f "$APP_DIR/config/device.yaml" ]; then
        cp "$APP_DIR/config/device.yaml.template" "$APP_DIR/config/device.yaml"
        echo "已创建配置文件: config/device.yaml"
        echo "请编辑配置文件后重新运行"
    else
        echo "配置文件已存在: config/device.yaml"
    fi
fi

# 步骤8: 创建systemd服务
echo ""
echo "[8/8] 创建systemd服务..."
cat << EOF | sudo tee /etc/systemd/system/vehicle-diag.service
[Unit]
Description=Vehicle Diagnostic Agent
After=network.target can.target
Wants=can.target

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$APP_DIR
Environment="PATH=$VENV_DIR/bin"
ExecStart=$VENV_DIR/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable vehicle-diag

echo ""
echo "========================================"
echo "部署完成!"
echo "========================================"
echo ""
echo "下一步操作:"
echo "1. 编辑配置文件: vim $APP_DIR/config/device.yaml"
echo "2. 启动服务: sudo systemctl start vehicle-diag"
echo "3. 查看状态: sudo systemctl status vehicle-diag"
echo "4. 查看日志: sudo journalctl -u vehicle-diag -f"
echo ""
echo "CAN接口状态:"
ip -details link show can0
