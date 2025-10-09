#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试脚本：测试游戏大小问题的知识库搜索和响应生成流程
"""

import asyncio
import logging
from pathlib import Path
import sys

sys.path.append('e:\\AI客服\\telegram_ai_support')

# 导入核心模块
from app.core.knowledge.manager import UnifiedKnowledgeManager, JSONKnowledgeBase
from app.core.ai.response import ResponseGenerator, ResponseContext

# 配置日志
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def debug_game_size_search():
    """调试游戏大小问题的搜索流程"""
    try:
        # 1. 初始化知识库管理器
        kb_path = Path('e:\\AI客服\\telegram_ai_support\\data\\unified_knowledge_base.json')
        json_kb = JSONKnowledgeBase(kb_path)
        knowledge_manager = UnifiedKnowledgeManager(json_kb)
        
        logger.info(f"知识库已加载，共包含 {len(json_kb.entries)} 个条目")
        
        # 2. 准备测试查询
        test_query = "游戏大小大约是多少？需要多少硬盘空间？"
        logger.info(f"测试查询: {test_query}")
        
        # 3. 直接测试知识库搜索
        logger.info("\n=== 直接测试知识库搜索 ===")
        search_results = await knowledge_manager.intelligent_search(test_query, limit=3)
        
        if not search_results:
            logger.warning("知识库搜索未找到结果")
        else:
            logger.info(f"找到 {len(search_results)} 个搜索结果:")
            for i, result in enumerate(search_results, 1):
                logger.info(f"\n结果 {i}:")
                logger.info(f"  ID: {result.entry.id}")
                logger.info(f"  问题: {result.entry.question}")
                logger.info(f"  答案: {result.entry.answer}")
                logger.info(f"  置信度: {result.entry.confidence}")
                logger.info(f"  搜索分数: {result.score}")
                logger.info(f"  匹配类型: {result.match_type}")
                logger.info(f"  匹配关键词: {result.matched_keywords}")
        
        # 4. 测试响应生成器
        logger.info("\n=== 测试响应生成器 ===")
        response_config = {'confidence_threshold': 0.15}
        response_generator = ResponseGenerator(response_config)
        response_generator.set_knowledge_service(knowledge_manager)
        
        # 创建响应上下文
        context = ResponseContext(
            user_id="test_user",
            chat_id="test_chat",
            username="test_username"
        )
        
        # 生成响应
        response = await response_generator.generate_response(test_query, context)
        
        logger.info(f"\n响应生成结果:")
        logger.info(f"  内容: {response.get('content')}")
        logger.info(f"  类型: {response.get('type')}")
        logger.info(f"  元数据: {response.get('metadata')}")
        logger.info(f"  上下文置信度: {context.confidence_score}")
        logger.info(f"  知识库结果数量: {len(context.knowledge_results)}")
        
        # 如果有知识库结果，详细输出
        if context.knowledge_results:
            logger.info("\n上下文知识库结果:")
            for i, result in enumerate(context.knowledge_results, 1):
                if hasattr(result, 'entry'):
                    logger.info(f"  结果 {i}: 分数={result.score}, 问题={result.entry.question}")
                else:
                    logger.info(f"  结果 {i}: {result}")
        
    except Exception as e:
        logger.error(f"调试过程中出错: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(debug_game_size_search())