@echo off
chcp 65001 > nul
echo ====================================
echo     AI客服系统统一启动器
echo ====================================
echo.
echo 请选择要启动的服务:
echo 1. 简化版Telegram机器人 (推荐)
echo 2. Web管理后台
echo 3. 知识库迁移工具
echo 4. 退出
echo.
set /p choice=请输入选择 (1-4): 

if "%choice%"=="1" (
    echo 启动简化版Telegram机器人...
    python simple_telegram_bot.py
) else if "%choice%"=="2" (
    echo 启动Web管理后台...
    cd telegram_ai_support\scripts
    python app.py
) else if "%choice%"=="3" (
    echo 运行知识库迁移工具...
    python migrate_knowledge_base.py
    pause
) else if "%choice%"=="4" (
    echo 退出...
    exit
) else (
    echo 无效选择，请重新运行脚本
    pause
)
