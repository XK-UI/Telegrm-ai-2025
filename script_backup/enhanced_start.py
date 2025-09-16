import os
import sys
import logging
import asyncio
import time
from telegram.error import NetworkError

# 配置日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 设置环境变量，确保中文显示正常
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 处理Windows特定的事件循环问题
def setup_event_loop():
    if sys.platform == 'win32':
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            logger.info("已设置Windows Selector事件循环策略")
        except Exception as e:
            logger.warning(f"设置Windows事件循环策略时出错: {str(e)}")
    return asyncio.new_event_loop()

# 重试装饰器
def retry_on_network_error(max_retries=3, delay=5):
    def decorator(func):
        async def wrapper(*args, **kwargs):
            retries = 0
            while retries < max_retries:
                try:
                    return await func(*args, **kwargs)
                except NetworkError as e:
                    retries += 1
                    logger.error(f"网络错误: {str(e)}. 第 {retries}/{max_retries} 次重试...")
                    if retries >= max_retries:
                        logger.error(f"达到最大重试次数，操作失败")
                        raise
                    await asyncio.sleep(delay)
                except Exception as e:
                    logger.error(f"执行{func.__name__}时出错: {str(e)}")
                    raise
        return wrapper
    return decorator

# 检查系统依赖
def check_dependencies():
    try:
        # 检查必要的依赖
        import numpy
        import sklearn
        import jieba
        import pdfplumber
        import docx
        import telegram
        import flask
        import sqlalchemy
        
        logger.info("所有必要的依赖已安装")
        return True
    except ImportError as e:
        missing_module = str(e).split()[-1].strip("'")
        logger.error(f"缺少依赖: {missing_module}")
        print(f"错误: 缺少必要的Python模块 '{missing_module}'")
        print(f"请运行: pip install {missing_module}")
        return False

# 启动应用主函数
async def start_application():
    """启动主应用程序，包含错误处理和恢复机制"""
    try:
        # 先检查依赖
        if not check_dependencies():
            sys.exit(1)
        
        # 导入应用模块
        from app import app as flask_app
        
        # 启动Flask应用的异步包装函数
        def run_flask():
            try:
                print('启动Telegram AI支持系统...')
                print('访问地址: http://localhost:8888/')
                
                # 使用合适的参数启动Flask
                flask_app.run(
                    debug=True,
                    host='0.0.0.0', 
                    port=8888, 
                    threaded=False,  # 禁用线程以避免事件循环问题
                    use_reloader=False  # 禁用自动重载以避免多次初始化
                )
            except Exception as e:
                logger.error(f"Flask应用启动失败: {str(e)}")
                print(f"Flask应用启动失败: {str(e)}")
                # 尝试使用备用端口
                try:
                    print('尝试使用备用端口启动...')
                    flask_app.run(
                        debug=True,
                        host='0.0.0.0', 
                        port=8000, 
                        threaded=False,
                        use_reloader=False
                    )
                except Exception as e2:
                    logger.error(f"备用端口启动也失败: {str(e2)}")
                    print(f"备用端口启动也失败: {str(e2)}")
        
        # 在单独的线程中运行Flask应用
        import threading
        flask_thread = threading.Thread(target=run_flask)
        flask_thread.daemon = True
        flask_thread.start()
        
        # 等待Flask应用启动
        await asyncio.sleep(3)
        
        # 启动Telegram机器人
        from telegram_bot import TelegramAIBot
        
        # 初始化机器人
        try:
            telegram_bot = TelegramAIBot(flask_app)
            
            # 使用单独的函数来启动机器人并处理错误
            @retry_on_network_error(max_retries=5, delay=10)
            async def start_bot():
                if hasattr(telegram_bot, 'start_bot'):
                    # 注意：原来的start_bot是同步函数，这里需要适配
                    import threading
                    bot_thread = threading.Thread(target=telegram_bot.start_bot)
                    bot_thread.daemon = True
                    bot_thread.start()
                    logger.info("Telegram机器人已在单独线程中启动")
                    return True
                return False
            
            # 启动机器人
            await start_bot()
            
            # 保持应用运行
            print("\n系统已成功启动！\n")
            print("=== 系统状态 ===")
            print("✅ Flask Web界面: http://localhost:8888/")
            print("✅ 无需登录即可使用所有功能")
            print("✅ Telegram机器人服务已启动")
            print("⚠️ 注意: 首次使用请先上传知识库文件")
            print("=============\n")
            
            while True:
                await asyncio.sleep(60)  # 每分钟检查一次
                # 可以在这里添加健康检查逻辑
                
        except Exception as e:
            logger.error(f"Telegram机器人启动失败: {str(e)}")
            print(f"Telegram机器人启动失败: {str(e)}")
            print("Web界面仍然可以使用")
            
            # 保持Web界面运行
            while True:
                await asyncio.sleep(60)
        
    except Exception as e:
        logger.error(f"应用程序启动失败: {str(e)}")
        print(f"应用程序启动失败: {str(e)}")
        # 等待用户输入，便于查看错误
        input("按Enter键退出...")
        sys.exit(1)

# 主入口
if __name__ == '__main__':
    print("=== Telegram AI支持系统 ==")
    print("正在初始化...")
    
    # 设置事件循环
    loop = setup_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        # 运行主应用
        loop.run_until_complete(start_application())
    except KeyboardInterrupt:
        print("\n收到终止信号，正在关闭应用...")
    finally:
        # 确保事件循环正确关闭
        try:
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.close()
        except Exception as e:
            print(f"关闭事件循环时出错: {str(e)}")
    
    print("应用已关闭")