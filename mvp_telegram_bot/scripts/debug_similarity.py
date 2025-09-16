#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
相似度计算调试脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge.kb_manager import KnowledgeBaseManager
from knowledge.text_matcher import TextMatcher
from bot.config import Config

def debug_similarity():
    """调试相似度计算"""
    print("=== 相似度计算调试 ===")
    
    # 初始化文本匹配器
    matcher = TextMatcher()
    
    # 测试查询
    test_queries = [
        "你好",
        "帮助", 
        "联系客服",
        "产品介绍",
        "退款"
    ]
    
    # 知识库中的实际内容
    kb_texts = [
        "如何联系客服？",
        "产品保修政策是什么？",
        "如何退换货？",
        "支付方式有哪些？",
        "配送服务说明"
    ]
    
    print(f"当前阈值: {Config.SIMILARITY_THRESHOLD}")
    print()
    
    for query in test_queries:
        print(f"查询: '{query}'")
        print("与知识库文档的相似度:")
        
        max_similarity = 0
        best_match = None
        
        for kb_text in kb_texts:
            similarity = matcher.calculate_similarity(query, kb_text)
            print(f"  '{kb_text}': {similarity:.4f}")
            
            if similarity > max_similarity:
                max_similarity = similarity
                best_match = kb_text
        
        print(f"  最高相似度: {max_similarity:.4f}")
        print(f"  是否超过阈值({Config.SIMILARITY_THRESHOLD}): {'是' if max_similarity >= Config.SIMILARITY_THRESHOLD else '否'}")
        if best_match:
            print(f"  最佳匹配: '{best_match}'")
        print()

def debug_tokenization():
    """调试分词过程"""
    print("=== 分词调试 ===")
    
    matcher = TextMatcher()
    
    test_texts = [
        "你好",
        "帮助", 
        "联系客服",
        "如何联系客服？"
    ]
    
    for text in test_texts:
        tokens = matcher.tokenize(text)
        print(f"'{text}' -> {tokens}")
    print()

def test_actual_kb():
    """测试实际知识库"""
    print("=== 实际知识库测试 ===")
    
    kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
    docs = kb_manager.get_all_documents()
    
    print(f"知识库文档数量: {len(docs)}")
    print("文档内容:")
    
    for i, doc in enumerate(docs, 1):
        question = doc.get('question', doc.get('title', 'N/A'))
        keywords = doc.get('keywords', [])
        print(f"  {i}. 问题: {question}")
        print(f"     关键词: {keywords}")
    print()
    
    # 测试具体查询
    test_queries = ["联系客服", "帮助", "你好"]
    
    for query in test_queries:
        print(f"查询 '{query}':")
        results = kb_manager.search_documents(query, threshold=0.1)  # 使用很低的阈值
        
        if results:
            for doc, score in results:
                question = doc.get('question', doc.get('title', 'N/A'))
                print(f"  [{score:.4f}] {question}")
        else:
            print("  无匹配结果")
        print()

if __name__ == "__main__":
    try:
        debug_tokenization()
        debug_similarity()
        test_actual_kb()
        print("调试完成!")
    except Exception as e:
        print(f"调试出错: {e}")
        import traceback
        traceback.print_exc()