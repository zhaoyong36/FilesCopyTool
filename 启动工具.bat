@echo off
setlocal
cd /d "%~dp0"

title 文件归纳工具启动器

echo ==========================================
echo       文件归纳工具 - 启动脚本
echo ==========================================

:: 1. 检查 Python 是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python 环境！
    echo 请先安装 Python 3.8 或以上版本，并勾选 "Add Python to PATH"。
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 2. 检查并创建虚拟环境
if not exist "venv" (
    echo [信息] 首次运行，正在创建虚拟环境...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [错误] 创建虚拟环境失败。
        pause
        exit /b 1
    )
)

:: 3. 激活虚拟环境并安装依赖
echo [信息] 正在检查依赖...
call venv\Scripts\activate
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo [警告] 依赖安装可能出现问题，尝试继续...
)

:: 4. 运行工具
echo [信息] 正在启动服务...
echo [提示] 服务启动后将自动打开浏览器，请勿关闭此窗口。
echo.

python run.py

pause
