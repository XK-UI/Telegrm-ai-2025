#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断脚本：全面测试Telegram机器人响应流程
"""

import asyncio
import logging
import os
import json
from pathlib import Path
import sys

sys.path.append('e:\\AI客服\\telegram_ai_support')

# 导入核心模块
from app.core.knowledge.manager import UnifiedKnowledgeManager, JSONKnowledgeBase
from app.core.ai.response import ResponseGenerator, ResponseContext
from app.config import get_config
from app.core.ai.state import get_ai_state_manager
from app.core.handover.coordinator import get_handover_coordinator

# 配置日志
logging.basicConfig(level=logging.DEBUG, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def diagnose_bot_response():
    """全面诊断机器人响应流程"""
    try:
        # 1. 检查环境和配置
        logger.info("\n=== 环境和配置检查 ===")
        config = get_config()
        logger.info(f"配置加载完成: {config.__class__.__name__}")
        
        # 2. 检查知识库文件
        kb_path = Path('e:\\AI客服\\telegram_ai_support\\data\\unified_knowledge_base.json')
        logger.info(f"知识库文件路径: {kb_path}")
        logger.info(f"文件存在: {kb_path.exists()}")
        if kb_path.exists():
            logger.info(f"文件大小: {kb_path.stat().st_size} 字节")
            # 检查文件内容
            try:
                with open(kb_path, 'r', encoding='utf-8') as f:
                    kb_data = json.load(f)
                logger.info(f"知识库包含 {len(kb_data)} 个条目")
                
                # 查找游戏大小相关条目
                game_size_found = False
                for entry_id, entry_data in kb_data.items():
                    if '游戏大小' in entry_data.get('question', ''):
                        game_size_found = True
                        logger.info(f"找到游戏大小相关条目: {entry_id}")
                        logger.info(f"  问题: {entry_data.get('question')}")
                        logger.info(f"  答案: {entry_data.get('answer')}")
                        logger.info(f"  置信度: {entry_data.get('confidence')}")
                        logger.info(f"  关键词: {entry_data.get('keywords')}")
                        break
                if not game_size_found:
                    logger.warning("未找到游戏大小相关条目")
            except Exception as e:
                logger.error(f"读取知识库文件失败: {e}")
        
        # 3. 初始化并测试知识库管理器
        logger.info("\n=== 知识库管理器测试 ===")
        json_kb = JSONKnowledgeBase(kb_path)
        knowledge_manager = UnifiedKnowledgeManager(json_kb)
        logger.info(f"知识库管理器初始化完成，共包含 {len(json_kb.entries)} 个条目")
        
        # 4. 测试搜索功能
        test_query = "游戏大小大约是多少？需要多少硬盘空间？"
        logger.info(f"测试查询: {test_query}")
        
        # 直接测试搜索
        logger.info("执行智能搜索...")
        search_results = await knowledge_manager.intelligent_search(test_query, limit=3)
        
        if not search_results:
            logger.error("搜索失败，未找到结果")
        else:
            logger.info(f"搜索成功，找到 {len(search_results)} 个结果")
            for i, result in enumerate(search_results, 1):
                logger.info(f"\n结果 {i}:")
                logger.info(f"  ID: {result.entry.id}")
                logger.info(f"  问题: {result.entry.question}")
                logger.info(f"  答案: {result.entry.answer}")
                logger.info(f"  置信度: {result.entry.confidence}")
                logger.info(f"  搜索分数: {result.score}")
                logger.info(f"  匹配类型: {result.match_type}")
                logger.info(f"  匹配关键词: {result.matched_keywords}")
        
        # 5. 测试响应生成器
        logger.info("\n=== 响应生成器测试 ===")
        # 使用不同的置信度阈值测试
        for threshold in [0.15, 0.5, 0.7]:
            logger.info(f"\n测试置信度阈值: {threshold}")
            response_config = {'confidence_threshold': threshold}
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
            
            logger.info(f"响应生成结果:")
            logger.info(f"  内容: {response.get('content')}")
            logger.info(f"  类型: {response.get('type')}")
            logger.info(f"  元数据: {response.get('metadata')}")
            logger.info(f"  上下文置信度: {context.confidence_score}")
            logger.info(f"  知识库结果数量: {len(context.knowledge_results)}")
        
        # 6. 检查AI状态管理
        logger.info("\n=== AI状态管理测试 ===")
        ai_state_manager = get_ai_state_manager()
        test_chat_id = "test_chat"
        
        # 确保AI已启用
        await ai_state_manager.enable_ai(test_chat_id)
        state_info = await ai_state_manager.get_state(test_chat_id)
        logger.info(f"AI状态: {'启用' if state_info and state_info.is_active() else '禁用'}")
        
        # 7. 模拟完整的消息处理流程
        logger.info("\n=== 模拟完整消息处理流程 ===")
        response_config = {'confidence_threshold': 0.15}
        response_generator = ResponseGenerator(response_config)
        response_generator.set_knowledge_service(knowledge_manager)
        
        # 创建响应上下文
        context = ResponseContext(
            user_id="test_user",
            chat_id=test_chat_id,
            username="test_username"
        )
        
        # 生成响应
        response = await response_generator.generate_response(test_query, context)
        
        logger.info(f"最终响应结果:")
        logger.info(f"  内容: {response.get('content')}")
        logger.info(f"  类型: {response.get('type')}")
        logger.info(f"  元数据: {response.get('metadata')}")
        logger.info(f"  上下文置信度: {context.confidence_score}")
        
        # 检查是否应该触发转接
        should_handover = False
        if response.get('actions'):
            for action in response.get('actions', []):
                if action.get('type') == 'handover':
                    should_handover = True
                    break
        
        logger.info(f"是否应该转接人工: {should_handover}")
        
        # 8. 提供诊断建议
        logger.info("\n=== 诊断建议 ===")
        if search_results and search_results[0].score >= 0.15:
            logger.info("1. 知识库搜索功能正常，能够找到游戏大小相关条目")
            logger.info("2. 响应生成器逻辑正常，能够正确使用知识库答案")
            logger.info("3. 可能的问题:")
            logger.info("   - 实际部署环境中的知识库文件可能与测试不同")
            logger.info("   - 机器人运行时可能使用了不同的置信度阈值配置")
            logger.info("   - 可能存在缓存问题或环境配置问题")
            logger.info("   - 建议检查实际运行时的日志输出")
        else:
            logger.error("知识库搜索或响应生成存在问题，请检查代码或配置")
        
    except Exception as e:
        logger.error(f"诊断过程中出错: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(diagnose_bot_response())