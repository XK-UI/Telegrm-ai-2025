#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Telegram机器人知识库检索功能
"""

import json
import os
from pathlib import Path

def test_knowledge_base_files():
    """测试知识库文件内容"""
    print("🔍 测试知识库文件...")
    
    # 检查主知识库
    main_kb_path = Path("json_knowledge_base")
    if main_kb_path.exists():
        print(f"✅ 主知识库目录存在: {main_kb_path}")
        kb_files = list(main_kb_path.glob("*.json"))
        print(f"📁 知识库文件数量: {len(kb_files)}")
        
        for kb_file in kb_files:
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"📄 {kb_file.name}: 格式正确")
                print(f"   - 文档ID: {data.get('document_id', 'N/A')}")
                print(f"   - 内容长度: {len(data.get('content', {}).get('raw_text', ''))} 字符")
                print(f"   - 分类: {data.get('classification', {}).get('category', 'N/A')}")
            except Exception as e:
                print(f"❌ {kb_file.name}: 读取失败 - {e}")
    else:
        print(f"❌ 主知识库目录不存在: {main_kb_path}")
    
    # 检查上传组件知识库
    upload_kb_path = Path("__pycache__/文件上传组件/knowledge_base")
    if upload_kb_path.exists():
        print(f"✅ 上传组件知识库存在: {upload_kb_path}")
        kb_files = list(upload_kb_path.glob("*.json"))
        print(f"📁 上传知识库文件数量: {len(kb_files)}")
        
        for kb_file in kb_files:
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"📄 {kb_file.name}: 格式正确")
                print(f"   - 文档ID: {data.get('id', 'N/A')}")
                print(f"   - 标题: {data.get('title', 'N/A')}")
                print(f"   - 内容长度: {len(data.get('content', ''))} 字符")
            except Exception as e:
                print(f"❌ {kb_file.name}: 读取失败 - {e}")
    else:
        print(f"❌ 上传组件知识库不存在: {upload_kb_path}")

def test_telegram_bot_status():
    """测试Telegram机器人状态"""
    print("\n🤖 测试Telegram机器人状态...")
    
    # 检查环境变量
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if bot_token:
        print(f"✅ Telegram Bot Token: {bot_token[:10]}...{bot_token[-10:]}")
    else:
        print("❌ Telegram Bot Token 未设置")
    
    # 检查API密钥
    api_key = os.getenv('MODELSCOPE_TOKEN') or os.getenv('DEEPSEEK_API_KEY')
    if api_key:
        print(f"✅ LLM API Key: {api_key[:10]}...{api_key[-10:]}")
    else:
        print("❌ LLM API Key 未设置")

def simulate_knowledge_search(query):
    """模拟知识库搜索"""
    print(f"\n🔍 模拟搜索: '{query}'")
    
    # 搜索主知识库
    main_kb_path = Path("json_knowledge_base")
    if main_kb_path.exists():
        kb_files = list(main_kb_path.glob("*.json"))
        for kb_file in kb_files:
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                content = data.get('content', {}).get('raw_text', '')
                if query.lower() in content.lower():
                    print(f"✅ 在 {kb_file.name} 中找到匹配")
                    print(f"   内容预览: {content[:100]}...")
                    return True
            except Exception as e:
                continue
    
    # 搜索上传知识库
    upload_kb_path = Path("__pycache__/文件上传组件/knowledge_base")
    if upload_kb_path.exists():
        kb_files = list(upload_kb_path.glob("*.json"))
        for kb_file in kb_files:
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                content = data.get('content', '')
                if query.lower() in content.lower():
                    print(f"✅ 在 {kb_file.name} 中找到匹配")
                    print(f"   内容预览: {content[:100]}...")
                    return True
            except Exception as e:
                continue
    
    print(f"❌ 未找到匹配内容")
    return False

def main():
    """主函数"""
    print("🧪 Telegram机器人知识库测试")
    print("=" * 50)
    
    # 测试知识库文件
    test_knowledge_base_files()
    
    # 测试机器人状态
    test_telegram_bot_status()
    
    # 模拟搜索测试
    test_queries = [
        "你好",
        "中国政治",
        "全国人大",
        "JSON知识库",
        "如何使用"
    ]
    
    print("\n🔍 知识库搜索测试:")
    for query in test_queries:
        simulate_knowledge_search(query)
    
    print("\n✅ 测试完成")
    print("\n💡 建议:")
    print("1. 确保Telegram机器人正在运行")
    print("2. 在Telegram中发送测试消息")
    print("3. 观察机器人是否能正确回复")
    print("4. 检查终端日志以了解处理过程")

if __name__ == '__main__':
    main()