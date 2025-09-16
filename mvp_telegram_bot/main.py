#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram AI客服机器人 - MVP版本
主启动文件
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot.config import Config
from bot.telegram_bot import TelegramAIBot

def check_environment():
    """检查环境配置"""
    print("🔍 检查环境配置...")
    
    # 检查必需的环境变量
    required_vars = [
        'TELEGRAM_BOT_TOKEN',
        'LLM_API_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ 缺少必需的环境变量: {', '.join(missing_vars)}")
        print("\n📋 请按以下步骤配置:")
        print("1. 复制 .env.example 为 .env")
        print("2. 编辑 .env 文件，填入正确的配置")
        print("3. 重新运行程序")
        return False
    
    # 检查数据目录
    data_dir = Config.KNOWLEDGE_FILE.parent
    if not data_dir.exists():
        print(f"📁 创建数据目录: {data_dir}")
        data_dir.mkdir(parents=True, exist_ok=True)
    
    # 检查知识库文件
    if not Config.KNOWLEDGE_FILE.exists():
        print(f"📄 创建知识库文件: {Config.KNOWLEDGE_FILE}")
        Config.KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        # 创建示例知识库
        import json
        example_kb = {
            "documents": [
                {
                    "id": "welcome",
                    "title": "欢迎信息",
                    "content": "欢迎使用AI客服机器人！我可以帮助您解答问题。如需人工客服，请发送 /human",
                    "keywords": ["欢迎", "介绍", "帮助"]
                },
                {
                    "id": "contact",
                    "title": "联系方式",
                    "content": "如需更多帮助，请联系我们的客服团队。工作时间：周一至周五 9:00-18:00",
                    "keywords": ["联系", "客服", "工作时间"]
                }
            ]
        }
        
        with open(Config.KNOWLEDGE_FILE, 'w', encoding='utf-8') as f:
            json.dump(example_kb, f, ensure_ascii=False, indent=2)
    
    # 检查对话记录文件
    if not Config.CONVERSATIONS_FILE.exists():
        print(f"📄 创建对话记录文件: {Config.CONVERSATIONS_FILE}")
        Config.CONVERSATIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        import json
        with open(Config.CONVERSATIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump({"conversations": []}, f, ensure_ascii=False, indent=2)
    
    print("✅ 环境配置检查完成")
    return True

def main():
    """主函数"""
    print("🤖 Telegram AI客服机器人 - MVP版本")
    print("=" * 50)
    
    # 检查环境
    if not check_environment():
        sys.exit(1)
    
    try:
        # 创建机器人实例
        bot = TelegramAIBot()
        
        # 检查连接
        print("🔗 检查API连接...")
        
        if not bot._check_connections():
            print("❌ API连接失败，请检查配置")
            sys.exit(1)
        
        print("✅ API连接正常")
        
        # 显示机器人信息
        stats = bot.get_bot_stats()
        print(f"\n📊 机器人状态:")
        print(f"   知识库文档: {stats['knowledge_base_documents']} 个")
        print(f"   对话记录: {stats['total_conversations']} 个")
        print(f"   消息总数: {stats['total_messages']} 条")
        print(f"   平均相似度: {stats['average_similarity']}")
        print(f"   环境模式: {Config.ENVIRONMENT}")
        
        # 启动机器人
        print(f"\n🚀 启动机器人 (模式: {Config.BOT_MODE})...")
        
        if Config.BOT_MODE == 'webhook':
            bot.run_webhook(Config.WEBHOOK_URL, Config.WEBHOOK_PORT)
        else:
            bot.run_polling()
    
    except KeyboardInterrupt:
        print("\n⏹️ 收到停止信号")
    
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        print("\n👋 机器人已停止")

if __name__ == "__main__":
    # 设置事件循环策略 (Windows兼容)
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    # 运行主程序
    main()