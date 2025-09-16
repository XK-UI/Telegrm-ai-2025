import sys
import os
sys.path.append('E:\\AI客服\\telegram_ai_support')

from scripts.app import app
from src.kb_processor import KBProcessor
from src.models import KBChunk
from src.config import Config

with app.app_context():
    # 创建KBProcessor实例
    kb = KBProcessor()
    
    # 测试查询
    query = "中国共产党在中国的地位"
    print(f"查询: {query}")
    print(f"当前阈值配置: LOW={Config.SIMILARITY_THRESHOLD_LOW}, HIGH={Config.SIMILARITY_THRESHOLD_HIGH}")
    print()
    
    # 检查数据库中的知识库内容
    chunks = KBChunk.query.all()
    print(f"数据库中共有 {len(chunks)} 个知识块")
    
    if chunks:
        print("\n知识库内容预览:")
        for i, chunk in enumerate(chunks[:5]):
            print(f"{i+1}. {chunk.text_content[:100]}...")
    
    # 执行搜索
    matches = kb.find_top_matches(query, top_n=3)
    
    print(f"\n搜索结果 (共{len(matches)}个):")
    if matches:
        for i, match in enumerate(matches):
            similarity = match.get('similarity', 0)
            content = match.get('text', match.get('content', ''))
            print(f"{i+1}. 相似度: {similarity:.4f}")
            print(f"   内容: {content[:150]}...")
            print(f"   是否超过阈值: LOW({similarity >= Config.SIMILARITY_THRESHOLD_LOW}), HIGH({similarity >= Config.SIMILARITY_THRESHOLD_HIGH})")
            print()
    else:
        print("未找到匹配结果")
        
    # 测试其他相关查询
    test_queries = [
        "中国共产党",
        "执政党",
        "党的地位",
        "中国政治"
    ]
    
    print("\n其他相关查询测试:")
    for test_query in test_queries:
        test_matches = kb.find_top_matches(test_query, top_n=1)
        if test_matches:
            best_match = test_matches[0]
            print(f"'{test_query}' -> 相似度: {best_match.get('similarity', 0):.4f}")
        else:
            print(f"'{test_query}' -> 无匹配")