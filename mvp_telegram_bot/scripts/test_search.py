#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检索系统测试脚本
用于验证知识库搜索功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from knowledge.kb_manager import KnowledgeBaseManager
from bot.config import Config

def test_search_system():
    """测试检索系统"""
    print("=== 检索系统测试 ===")
    print(f"当前相似度阈值: {Config.SIMILARITY_THRESHOLD}")
    
    # 初始化知识库管理器
    kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
    
    # 检查知识库文档数量
    doc_count = kb_manager.get_document_count()
    print(f"知识库文档数量: {doc_count}")
    
    if doc_count == 0:
        print("知识库为空，请先导入文档")
        return
    
    # 测试查询
    test_queries = [
        "你好",
        "帮助",
        "产品介绍",
        "价格",
        "联系方式",
        "退款政策"
    ]
    
    print("\n=== 搜索测试 ===")
    for query in test_queries:
        print(f"\n查询: '{query}'")
        
        # 搜索相关文档
        results = kb_manager.search_documents(query)
        
        if results:
            print(f"找到 {len(results)} 个相关文档:")
            for i, (doc, score) in enumerate(results[:3], 1):  # 只显示前3个结果
                print(f"  {i}. [{score:.3f}] {doc['question'][:50]}...")
        else:
            print("  未找到相关文档")
        
        # 获取最佳匹配
        best_match = kb_manager.get_best_match(query)
        if best_match:
            doc, score = best_match
            print(f"  最佳匹配: [{score:.3f}] {doc['question']}")
        else:
            print("  无最佳匹配")

def test_threshold_sensitivity():
    """测试不同阈值的敏感性"""
    print("\n=== 阈值敏感性测试 ===")
    
    kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
    test_query = "帮助"
    thresholds = [0.1, 0.2, 0.3, 0.4, 0.5]
    
    print(f"测试查询: '{test_query}'")
    
    for threshold in thresholds:
        results = kb_manager.search_documents(test_query, threshold)
        print(f"阈值 {threshold}: 找到 {len(results)} 个文档")
        
        if results:
            best_score = results[0][1]
            print(f"  最高分数: {best_score:.3f}")

if __name__ == "__main__":
    try:
        test_search_system()
        test_threshold_sensitivity()
        print("\n测试完成!")
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()