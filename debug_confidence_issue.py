import asyncio
import json
from pathlib import Path
from telegram_ai_support.app.core.ai.response import get_response_generator, ResponseContext
from telegram_ai_support.app.core.knowledge.manager import get_knowledge_manager

async def debug_confidence_issue():
    """调试置信度问题：为什么置信度显示为1.0但返回no_answer响应"""
    print("===== 开始调试置信度问题 =====")
    
    # 初始化知识库管理器
    knowledge_manager = get_knowledge_manager()
    print(f"已加载知识库管理器，条目数: {len(knowledge_manager.entries)}")
    
    # 初始化响应生成器（使用与生产相同的配置）
    response_config = {
        'confidence_threshold': 0.15  # 与telegram.py中设置的一致
    }
    response_generator = get_response_generator(response_config)
    response_generator.set_knowledge_service(knowledge_manager)
    print(f"已加载响应生成器，置信度阈值: {response_generator.confidence_threshold}")
    
    # 测试查询 - 用户提到的查询
    test_queries = [
        "游戏大小大约是多少？需要多少硬盘空间？"
    ]
    
    for query in test_queries:
        print(f"\n\n===== 测试查询: '{query}' =====")
        
        # 1. 直接测试知识库搜索
        print("\n1. 直接测试知识库搜索:")
        search_results = await knowledge_manager.search(query, limit=5)
        print(f"搜索结果数量: {len(search_results)}")
        
        for i, result in enumerate(search_results):
            print(f"  结果 {i+1}:")
            print(f"    问题: {result.entry.question}")
            print(f"    答案: {result.entry.answer}")
            print(f"    分数: {result.score}")
            print(f"    匹配类型: {result.match_type}")
            print(f"    匹配关键词: {result.matched_keywords}")
            print(f"    条目置信度: {result.entry.confidence}")
    
        # 2. 使用响应生成器测试完整流程
        print("\n2. 测试完整响应生成流程:")
        context = ResponseContext(
            user_id="test_user",
            chat_id="test_chat",
            username="test_username"
        )
        
        # 跟踪内部流程
        print("  - 准备生成响应")
        response = await response_generator.generate_response(query, context)
        
        # 输出详细信息
        print(f"  - 上下文置信度分数: {context.confidence_score}")
        print(f"  - 知识库结果数量: {len(context.knowledge_results)}")
        print(f"  - 响应类型: {response.get('type')}")
        print(f"  - 响应内容: {response.get('content')}")
        print(f"  - 响应元数据: {response.get('metadata')}")
        print(f"  - 响应操作: {response.get('actions')}")
    
    print("\n\n===== 调试完成 =====")

if __name__ == "__main__":
    asyncio.run(debug_confidence_issue())