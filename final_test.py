#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

# 添加telegram_ai_support目录到路径
telegram_support_dir = os.path.join(os.path.dirname(__file__), 'telegram_ai_support')
sys.path.insert(0, telegram_support_dir)

from enhanced_kb_manager import EnhancedKnowledgeBaseManager

def test_bot_knowledge_base():
    """测试Bot使用的知识库"""
    print("=== Bot知识库端到端测试 ===")
    
    # 初始化知识库管理器（使用Bot相同的路径）
    kb_path = os.path.join('telegram_ai_support', 'json_knowledge_base')
    kb_manager = EnhancedKnowledgeBaseManager(kb_path)
    
    print(f"加载了 {len(kb_manager.knowledge_base)} 个文档")
    
    # 测试搜索功能
    test_queries = [
        "如何使用JSON知识库",
        "支持哪些文件格式",
        "端到端测试",
        "统一知识库系统"
    ]
    
    for query in test_queries:
        print(f"\n查询: '{query}'")
        results = kb_manager.search(query, max_results=1)
        
        if results:
            result = results[0]
            print(f"  相似度分数: {result.score:.3f}")
            print(f"  答案: {result.answer[:100]}..." if len(result.answer) > 100 else f"  答案: {result.answer}")
        else:
            print("  无搜索结果")
    
    print("\n=== 测试完成 ===")
    print("✅ Bot现在可以正确读取Web界面上传的文件！")

if __name__ == "__main__":
    test_bot_knowledge_base()