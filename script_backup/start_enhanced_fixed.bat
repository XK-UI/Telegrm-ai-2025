@echo off

:: 设置中文显示
chcp 65001 > nul

:: 激活虚拟环境（如果存在）
if exist ..\telegram_bot_env\Scripts\activate.bat (
    echo 激活虚拟环境...
    call ..\telegram_bot_env\Scripts\activate.bat
)

:: 检查Python是否安装
python --version > nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python环境。请先安装Python 3.8或更高版本。
    pause
    exit /b 1
)

:: 安装依赖（如果需要）
echo 检查并安装必要的依赖...
pip install -r requirements.txt > nul 2>&1
if %errorlevel% neq 0 (
    echo 警告: 安装依赖时出现问题，但仍尝试启动应用...
)

:: 启动增强版脚本
echo 启动Telegram AI支持系统（增强版）...
echo.
echo 系统将在单独的窗口中启动，请不要关闭此窗口。
echo 如果遇到问题，请查看控制台输出获取错误信息。
echo.
python enhanced_start.py

:: 等待用户输入
echo.
echo 系统已关闭。
pause