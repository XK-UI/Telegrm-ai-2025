#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一服务启动脚本
支持多种启动模式和配置管理
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from bot.config import Config
from bot.telegram_bot import TelegramAIBot

def check_environment():
    """检查环境配置"""
    print("🔍 检查环境配置...")
    
    # 检查.env文件
    env_file = project_root / ".env"
    if not env_file.exists():
        print("❌ 未找到.env文件")
        print("请复制.env.example为.env并填入必要的配置")
        return False
    
    try:
        # 验证配置
        Config.validate()
        print("✅ 配置验证通过")
        
        # 显示配置摘要
        summary = Config.get_summary()
        print("\n📋 配置摘要:")
        for key, value in summary.items():
            print(f"  {key}: {value}")
        
        return True
        
    except ValueError as e:
        print(f"❌ 配置错误: {e}")
        return False

def check_dependencies():
    """检查依赖包"""
    print("\n📦 检查依赖包...")
    
    # 包名映射：pip包名 -> 导入名
    package_mapping = {
        'requests': 'requests',
        'python-telegram-bot': 'telegram',
        'python-dotenv': 'dotenv',
        'loguru': 'loguru'
    }
    
    missing_packages = []
    
    for pip_name, import_name in package_mapping.items():
        try:
            __import__(import_name)
            print(f"  ✅ {pip_name}")
        except ImportError:
            print(f"  ❌ {pip_name}")
            missing_packages.append(pip_name)
    
    if missing_packages:
        print(f"\n❌ 缺少依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    print("✅ 所有依赖包已安装")
    return True

def setup_data_files():
    """设置数据文件"""
    print("\n📁 设置数据文件...")
    
    try:
        Config.ensure_directories()
        print("✅ 数据目录和文件已准备就绪")
        return True
    except Exception as e:
        print(f"❌ 设置数据文件失败: {e}")
        return False

def start_telegram_bot(mode='polling', webhook_url=None, port=8443):
    """启动Telegram机器人"""
    print(f"\n🚀 启动Telegram机器人 ({mode}模式)...")
    
    try:
        bot = TelegramAIBot()
        
        if mode == 'polling':
            print("📡 使用轮询模式启动...")
            print("按 Ctrl+C 停止机器人")
            return bot.run_polling()
        
        elif mode == 'webhook':
            if not webhook_url:
                print("❌ Webhook模式需要提供webhook_url")
                return False
            
            print(f"🌐 使用Webhook模式启动: {webhook_url}:{port}")
            return bot.run_webhook(webhook_url, port)
        
        else:
            print(f"❌ 不支持的启动模式: {mode}")
            return False
            
    except KeyboardInterrupt:
        print("\n👋 机器人已停止")
        return True
    except Exception as e:
        print(f"❌ 启动机器人失败: {e}")
        return False

def start_frontend(port=3000):
    """启动前端服务（如果存在）"""
    frontend_dir = project_root / "frontend"
    
    if not frontend_dir.exists():
        print("ℹ️ 未找到前端目录，跳过前端启动")
        return True
    
    package_json = frontend_dir / "package.json"
    if not package_json.exists():
        print("ℹ️ 前端未配置，跳过前端启动")
        return True
    
    print(f"\n🎨 启动前端服务 (端口 {port})...")
    
    try:
        # 检查是否安装了依赖
        node_modules = frontend_dir / "node_modules"
        if not node_modules.exists():
            print("📦 安装前端依赖...")
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
        
        # 启动开发服务器
        print("🚀 启动Next.js开发服务器...")
        process = subprocess.Popen(
            ["npm", "run", "dev", "--", "--port", str(port)],
            cwd=frontend_dir
        )
        
        print(f"✅ 前端服务已启动: http://localhost:{port}")
        return process
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 启动前端失败: {e}")
        return False
    except FileNotFoundError:
        print("❌ 未找到npm命令，请确保已安装Node.js")
        return False

def install_dependencies():
    """安装依赖"""
    print("📦 安装Python依赖...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      cwd=project_root, check=True)
        print("✅ Python依赖安装完成")
        
        # 如果存在前端，也安装前端依赖
        frontend_dir = project_root / "frontend"
        if frontend_dir.exists() and (frontend_dir / "package.json").exists():
            print("📦 安装前端依赖...")
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
            print("✅ 前端依赖安装完成")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 安装依赖失败: {e}")
        return False
    except FileNotFoundError as e:
        print(f"❌ 命令未找到: {e}")
        return False

def show_status():
    """显示服务状态"""
    print("📊 服务状态检查")
    print("=" * 50)
    
    # 环境检查
    env_ok = check_environment()
    deps_ok = check_dependencies()
    
    if env_ok and deps_ok:
        try:
            bot = TelegramAIBot()
            stats = bot.get_bot_stats()
            
            print("\n📈 机器人统计:")
            print(f"  总对话数: {stats['total_conversations']}")
            print(f"  总消息数: {stats['total_messages']}")
            print(f"  平均相似度: {stats['average_similarity']}")
            print(f"  知识库文档数: {stats['knowledge_base_documents']}")
            
        except Exception as e:
            print(f"❌ 获取状态失败: {e}")
    
    print("\n" + "=" * 50)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Telegram AI客服系统启动脚本")
    parser.add_argument('command', choices=['start', 'install', 'status', 'frontend'], 
                       help='执行的命令')
    parser.add_argument('--mode', choices=['polling', 'webhook'], default='polling',
                       help='机器人启动模式')
    parser.add_argument('--webhook-url', help='Webhook URL（webhook模式必需）')
    parser.add_argument('--port', type=int, default=8443, help='端口号')
    parser.add_argument('--frontend-port', type=int, default=3000, help='前端端口号')
    
    args = parser.parse_args()
    
    print("🤖 Telegram AI客服系统")
    print("=" * 50)
    
    if args.command == 'install':
        success = install_dependencies()
        sys.exit(0 if success else 1)
    
    elif args.command == 'status':
        show_status()
        sys.exit(0)
    
    elif args.command == 'frontend':
        if not check_environment():
            sys.exit(1)
        
        process = start_frontend(args.frontend_port)
        if process:
            try:
                process.wait()
            except KeyboardInterrupt:
                print("\n👋 前端服务已停止")
                process.terminate()
        sys.exit(0)
    
    elif args.command == 'start':
        # 检查环境
        if not check_environment():
            sys.exit(1)
        
        if not check_dependencies():
            sys.exit(1)
        
        if not setup_data_files():
            sys.exit(1)
        
        # 启动服务
        success = start_telegram_bot(
            mode=args.mode,
            webhook_url=args.webhook_url,
            port=args.port
        )
        
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()