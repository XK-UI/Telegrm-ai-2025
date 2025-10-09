#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细调试响应生成流程
"""
import asyncio
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from telegram_ai_support.app.core.ai.response import ResponseGenerator, ResponseContext, ResponseRule


def create_knowledge_dict(question, answer="", score=0.5):
    """创建知识库结果字典"""
    return {
        'question': question,
        'answer': answer,
        'content': answer,  # 有些地方可能使用content字段
        'score': score,
        'entry': {
            'question': question,
            'answer': answer
        }
    }


async def debug_full_response_flow():
    """详细调试完整响应生成流程"""
    print("=== 开始详细调试响应生成流程 ===")
    
    # 初始化ResponseGenerator
    config = {'confidence_threshold': 0.1}
    response_generator = ResponseGenerator(config=config)
    
    # 查看配置的置信度阈值
    print(f"\n系统配置的置信度阈值: {response_generator.confidence_threshold}")
    
    # 查看规则配置
    print("\n系统规则配置:")
    for rule in response_generator.rules:
        print(f"  - 规则名: {rule.name}, 优先级: {rule.priority}, 条件: {rule.conditions}")
    
    # 准备测试数据 - 高置信度查询
    print("\n测试1: 高置信度查询 (0.9)")
    query_high = "如何保存游戏进度"
    knowledge_high = [
        create_knowledge_dict(
            "如何保存游戏进度",
            "您可以按ESC键打开菜单，然后选择'保存游戏'选项进行保存。游戏会自动保存您的进度。",
            score=0.9  # 高分数
        )
    ]
    
    # 模拟generate_response方法的关键步骤
    context_high = ResponseContext(
        query=query_high,
        user_id="test_user_high",
        chat_id="test_chat_high",
        knowledge_results=knowledge_high
    )
    
    # 1. 预处理查询
    processed_query = response_generator._preprocess_query(query_high)
    print(f"  预处理后的查询: {processed_query}")
    
    # 2. 计算置信度
    confidence = response_generator._calculate_confidence(knowledge_high)
    context_high.confidence_score = confidence
    print(f"  计算得到的置信度: {confidence}")
    
    # 3. 匹配规则
    matched_rules = response_generator._match_rules(context_high, processed_query)
    print(f"  匹配的规则数量: {len(matched_rules)}")
    for rule in matched_rules:
        print(f"  - 匹配的规则: {rule.name}, 条件: {rule.conditions}")
        # 检查低置信度规则是否匹配
        if rule.name == "low_confidence_rule":
            # 手动验证max_confidence条件
            max_conf = rule.conditions.get("max_confidence", 0.0)
            is_match = context_high.confidence_score <= max_conf
            print(f"    - 规则条件验证: 置信度({context_high.confidence_score}) <= max_confidence({max_conf}) = {is_match}")
    
    # 4. 生成响应
    if matched_rules:
        print("  使用规则生成响应...")
        response = await response_generator._generate_rule_based_response(processed_query, context_high, matched_rules)
    else:
        print("  使用AI/知识库生成响应...")
        response = await response_generator._generate_ai_response(processed_query, context_high)
    
    print(f"  最终响应类型: {response.get('type')}")
    print(f"  最终响应内容: {response.get('content')[:100]}...")
    print(f"  最终响应来源: {response.get('metadata', {}).get('source', 'unknown')}")
    
    # 准备测试数据 - 低置信度查询
    print("\n测试2: 低置信度查询 (0.0)")
    query_low = "如何解决进度丢失"
    knowledge_low = [
        create_knowledge_dict(
            "游戏存档问题",
            "详见文件内容",
            score=0.0  # 低分数
        )
    ]
    
    # 模拟generate_response方法的关键步骤
    context_low = ResponseContext(
        query=query_low,
        user_id="test_user_low",
        chat_id="test_chat_low",
        knowledge_results=knowledge_low
    )
    
    # 1. 预处理查询
    processed_query = response_generator._preprocess_query(query_low)
    print(f"  预处理后的查询: {processed_query}")
    
    # 2. 计算置信度
    confidence = response_generator._calculate_confidence(knowledge_low)
    context_low.confidence_score = confidence
    print(f"  计算得到的置信度: {confidence}")
    
    # 3. 匹配规则
    matched_rules = response_generator._match_rules(context_low, processed_query)
    print(f"  匹配的规则数量: {len(matched_rules)}")
    for rule in matched_rules:
        print(f"  - 匹配的规则: {rule.name}, 条件: {rule.conditions}")
    
    # 4. 生成响应
    if matched_rules:
        print("  使用规则生成响应...")
        response = await response_generator._generate_rule_based_response(processed_query, context_low, matched_rules)
    else:
        print("  使用AI/知识库生成响应...")
        response = await response_generator._generate_ai_response(processed_query, context_low)
    
    print(f"  最终响应类型: {response.get('type')}")
    print(f"  最终响应内容: {response.get('content')[:100]}...")
    print(f"  最终响应来源: {response.get('metadata', {}).get('source', 'unknown')}")
    
    print("\n=== 详细调试完成 ===")


if __name__ == "__main__":
    # 运行调试
    asyncio.run(debug_full_response_flow())