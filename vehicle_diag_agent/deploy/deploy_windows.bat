@echo off
REM Windows本地电脑部署脚本
REM 使用方法: deploy_windows.bat

echo ========================================
echo 车辆诊断代理 - Windows本地电脑部署
echo ========================================

REM 步骤1: 检查Python
echo.
echo [1/5] 检查Python环境...
python --version 2>nul
if errorlevel 1 (
    echo 错误: 未安装Python
    echo 请从 https://www.python.org/downloads/ 下载安装
    pause
    exit /b 1
)

REM 步骤2: 创建虚拟环境
echo.
echo [2/5] 创建Python虚拟环境...
if not exist "venv" (
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 步骤3: 安装依赖
echo.
echo [3/5] 安装Python依赖...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM 步骤4: 配置应用
echo.
echo [4/5] 配置应用...
if not exist "config\device.yaml" (
    if exist "config\device.yaml.template" (
        copy config\device.yaml.template config\device.yaml
        echo 已创建配置文件: config\device.yaml
    )
)

REM 步骤5: 运行测试
echo.
echo [5/5] 运行测试...
python -m pytest tests/ -v

echo.
echo ========================================
echo 部署完成!
echo ========================================
echo.
echo 下一步操作:
echo 1. 编辑配置文件: notepad config\device.yaml
echo 2. 运行本地测试: python start.py
echo 3. 连接Linux开发板: ssh user@192.168.1.100
echo.
pause
