#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境设置脚本
帮助用户快速配置开发环境
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path

project_root = Path(__file__).parent.parent

def create_env_file():
    """创建.env文件"""
    env_example = project_root / ".env.example"
    env_file = project_root / ".env"
    
    if env_file.exists():
        print("ℹ️ .env文件已存在")
        return True
    
    if not env_example.exists():
        print("❌ 未找到.env.example文件")
        return False
    
    try:
        shutil.copy(env_example, env_file)
        print("✅ 已创建.env文件")
        print("⚠️ 请编辑.env文件，填入必要的API密钥")
        return True
    except Exception as e:
        print(f"❌ 创建.env文件失败: {e}")
        return False

def create_sample_knowledge():
    """创建示例知识库"""
    knowledge_dir = project_root / "knowledge" / "data"
    knowledge_file = knowledge_dir / "knowledge.json"
    
    if knowledge_file.exists():
        print("ℹ️ 知识库文件已存在")
        return True
    
    # 创建示例知识库数据
    sample_data = {
        "documents": [
            {
                "id": "doc_001",
                "title": "欢迎使用AI客服系统",
                "content": "欢迎使用我们的AI智能客服系统！我可以帮助您解答各种问题，提供产品信息，解决技术问题。如果我无法解答您的问题，会为您转接人工客服。",
                "keywords": ["欢迎", "AI客服", "帮助", "问题", "人工客服"],
                "created_at": "2024-01-01T00:00:00Z"
            },
            {
                "id": "doc_002",
                "title": "如何使用机器人",
                "content": "使用我们的机器人非常简单：1. 直接发送您的问题；2. 我会智能匹配知识库内容；3. 如需人工协助，请输入 /human；4. 查看帮助请输入 /help。",
                "keywords": ["使用方法", "机器人", "问题", "帮助", "命令"],
                "created_at": "2024-01-01T00:00:00Z"
            },
            {
                "id": "doc_003",
                "title": "常见问题解答",
                "content": "Q: 机器人支持哪些语言？A: 主要支持中文，也可以处理简单的英文问题。Q: 如何获得更好的回答？A: 请尽量详细描述您的问题。Q: 机器人无法回答怎么办？A: 可以输入 /human 转接人工客服。",
                "keywords": ["常见问题", "FAQ", "语言支持", "中文", "英文"],
                "created_at": "2024-01-01T00:00:00Z"
            },
            {
                "id": "doc_004",
                "title": "技术支持",
                "content": "如果您遇到技术问题，请提供以下信息：1. 问题的详细描述；2. 出现问题的时间；3. 您使用的设备和系统；4. 错误信息截图（如有）。我们的技术团队会尽快为您解决问题。",
                "keywords": ["技术支持", "问题描述", "设备信息", "错误信息", "技术团队"],
                "created_at": "2024-01-01T00:00:00Z"
            },
            {
                "id": "doc_005",
                "title": "联系我们",
                "content": "您可以通过以下方式联系我们：1. 在此聊天中直接提问；2. 输入 /human 转接人工客服；3. 发送邮件至 support@example.com；4. 拨打客服热线 400-123-4567。我们的工作时间是周一至周五 9:00-18:00。",
                "keywords": ["联系方式", "人工客服", "邮件", "电话", "工作时间"],
                "created_at": "2024-01-01T00:00:00Z"
            }
        ]
    }
    
    try:
        knowledge_dir.mkdir(parents=True, exist_ok=True)
        with open(knowledge_file, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 已创建示例知识库，包含 {len(sample_data['documents'])} 个文档")
        return True
        
    except Exception as e:
        print(f"❌ 创建示例知识库失败: {e}")
        return False

def create_conversations_file():
    """创建对话记录文件"""
    conversations_dir = project_root / "knowledge" / "data"
    conversations_file = conversations_dir / "conversations.json"
    
    if conversations_file.exists():
        print("ℹ️ 对话记录文件已存在")
        return True
    
    try:
        conversations_dir.mkdir(parents=True, exist_ok=True)
        with open(conversations_file, 'w', encoding='utf-8') as f:
            json.dump({"conversations": []}, f, ensure_ascii=False, indent=2)
        
        print("✅ 已创建对话记录文件")
        return True
        
    except Exception as e:
        print(f"❌ 创建对话记录文件失败: {e}")
        return False

def create_log_directory():
    """创建日志目录"""
    log_dir = project_root / "logs"
    
    try:
        log_dir.mkdir(exist_ok=True)
        
        # 创建.gitkeep文件
        gitkeep = log_dir / ".gitkeep"
        gitkeep.touch()
        
        print("✅ 已创建日志目录")
        return True
        
    except Exception as e:
        print(f"❌ 创建日志目录失败: {e}")
        return False

def create_init_files():
    """创建__init__.py文件"""
    init_files = [
        project_root / "bot" / "__init__.py",
        project_root / "knowledge" / "__init__.py",
        project_root / "llm" / "__init__.py",
        project_root / "scripts" / "__init__.py"
    ]
    
    for init_file in init_files:
        try:
            init_file.parent.mkdir(parents=True, exist_ok=True)
            if not init_file.exists():
                init_file.write_text('# -*- coding: utf-8 -*-\n')
        except Exception as e:
            print(f"❌ 创建 {init_file} 失败: {e}")
            return False
    
    print("✅ 已创建Python包初始化文件")
    return True

def install_python_dependencies():
    """安装Python依赖"""
    requirements_file = project_root / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ 未找到requirements.txt文件")
        return False
    
    try:
        print("📦 安装Python依赖包...")
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ], check=True, cwd=project_root)
        
        print("✅ Python依赖包安装完成")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 安装Python依赖失败: {e}")
        return False

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python版本过低: {version.major}.{version.minor}")
        print("请使用Python 3.8或更高版本")
        return False
    
    print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
    return True

def show_next_steps():
    """显示后续步骤"""
    print("\n🎉 环境设置完成！")
    print("\n📋 后续步骤:")
    print("1. 编辑 .env 文件，填入必要的API密钥:")
    print("   - TELEGRAM_BOT_TOKEN: 从 @BotFather 获取")
    print("   - DEEPSEEK_API_KEY: 从 DeepSeek 官网获取")
    print("\n2. 启动机器人:")
    print("   python scripts/start.py start")
    print("\n3. 测试机器人:")
    print("   在Telegram中向您的机器人发送 /start")
    print("\n4. 管理知识库:")
    print("   编辑 knowledge/data/knowledge.json 文件")
    print("\n5. 查看日志:")
    print("   日志文件位于 logs/ 目录")
    print("\n📚 更多信息请查看 README.md 文件")

def main():
    """主函数"""
    print("🚀 Telegram AI客服系统环境设置")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        sys.exit(1)
    
    steps = [
        ("创建.env文件", create_env_file),
        ("创建Python包初始化文件", create_init_files),
        ("创建日志目录", create_log_directory),
        ("创建示例知识库", create_sample_knowledge),
        ("创建对话记录文件", create_conversations_file),
        ("安装Python依赖", install_python_dependencies)
    ]
    
    success_count = 0
    
    for step_name, step_func in steps:
        print(f"\n🔧 {step_name}...")
        if step_func():
            success_count += 1
        else:
            print(f"⚠️ {step_name} 失败，但可以继续")
    
    print(f"\n📊 完成 {success_count}/{len(steps)} 个设置步骤")
    
    if success_count >= len(steps) - 1:  # 允许一个步骤失败
        show_next_steps()
    else:
        print("❌ 设置过程中出现多个错误，请检查并重试")
        sys.exit(1)

if __name__ == "__main__":
    main()