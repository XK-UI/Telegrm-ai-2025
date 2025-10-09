#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试置信度计算和澄清响应生成逻辑
"""
import asyncio
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from telegram_ai_support.app.core.ai.response import ResponseGenerator, ResponseContext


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


async def debug_confidence_and_clarification():
    """调试置信度计算和澄清响应生成"""
    print("=== 开始调试置信度计算和澄清响应生成 ===" )
    
    # 初始化ResponseGenerator
    config = {'confidence_threshold': 0.1}
    response_generator = ResponseGenerator(config=config)
    
    # 测试不同情况下的置信度计算
    print("\n1. 测试置信度计算逻辑:")
    
    # 测试1: 无结果
    no_results = []
    confidence1 = response_generator._calculate_confidence(no_results)
    print(f"   - 无结果: 置信度 = {confidence1}")
    
    # 测试2: 有结果但分数为0
    zero_score_results = [create_knowledge_dict("测试问题", "测试答案", score=0.0)]
    confidence2 = response_generator._calculate_confidence(zero_score_results)
    print(f"   - 分数为0但有答案: 置信度 = {confidence2}")
    
    # 测试3: 高分数结果
    high_score_results = [create_knowledge_dict("测试问题", "测试答案", score=0.9)]
    confidence3 = response_generator._calculate_confidence(high_score_results)
    print(f"   - 高分数结果: 置信度 = {confidence3}")
    
    # 测试4: 混合分数结果
    mixed_results = [
        create_knowledge_dict("问题1", "答案1", score=0.3),
        create_knowledge_dict("问题2", "答案2", score=0.7),
        create_knowledge_dict("问题3", "答案3", score=0.5)
    ]
    confidence4 = response_generator._calculate_confidence(mixed_results)
    print(f"   - 混合分数结果: 置信度 = {confidence4}")
    
    # 测试5: 文件类型结果
    file_results = [create_knowledge_dict("关于游戏存档系统的内容", "", score=0.0)]
    confidence5 = response_generator._calculate_confidence(file_results)
    print(f"   - 文件类型结果: 置信度 = {confidence5}")
    
    # 测试不同情况下的澄清响应生成
    print("\n2. 测试澄清响应生成逻辑:")
    
    # 测试A: 低置信度查询，带有文件类型知识库结果
    query_a = "这个文件讲了什么"
    context_a = ResponseContext(
        query=query_a,
        user_id="test_user_a",
        chat_id="test_chat_a",
        confidence_score=0.0,
        knowledge_results=[create_knowledge_dict("关于游戏存档系统的内容", "", score=0.0)]
    )
    response_a = response_generator._generate_clarification_response(query_a, context_a)
    print(f"   - 低置信度(0.0)文件查询: 响应包含'？' = {'？' in response_a['content']}")
    print(f"     响应内容: {response_a['content']}")
    
    # 测试B: 中等置信度查询
    query_b = "如何解决进度丢失"
    context_b = ResponseContext(
        query=query_b,
        user_id="test_user_b",
        chat_id="test_chat_b",
        confidence_score=0.4,  # 中等置信度
        knowledge_results=[create_knowledge_dict("游戏存档问题", "详见文件内容", score=0.4)]
    )
    response_b = response_generator._generate_clarification_response(query_b, context_b)
    print(f"   - 中等置信度(0.4)查询: 响应包含'？' = {'？' in response_b['content']}")
    print(f"     响应内容: {response_b['content']}")
    
    # 测试C: 直接测试响应生成流程
    print("\n3. 测试完整响应生成流程:")
    
    # 测试C1: 高置信度查询 (应该返回正常答案)
    query_c1 = "如何保存游戏进度"
    context_c1 = ResponseContext(
        query=query_c1,
        user_id="test_user_c1",
        chat_id="test_chat_c1",
        knowledge_results=[
            create_knowledge_dict(
                "如何保存游戏进度",
                "您可以按ESC键打开菜单，然后选择'保存游戏'选项进行保存。游戏会自动保存您的进度。",
                score=0.9  # 高分数
            )
        ]
    )
    # 手动设置置信度为高值
    context_c1.confidence_score = 0.9
    response_c1 = await response_generator.generate_response(query_c1, context_c1)
    print(f"   - 高置信度(0.9)查询: 响应内容 = {response_c1['content'][:100]}...")
    print(f"     响应来源: {response_c1['metadata'].get('source', 'unknown')}")
    
    # 测试C2: 低置信度查询 (应该返回澄清响应)
    query_c2 = "如何解决进度丢失"
    context_c2 = ResponseContext(
        query=query_c2,
        user_id="test_user_c2",
        chat_id="test_chat_c2",
        knowledge_results=[
            create_knowledge_dict(
                "游戏存档问题",
                "详见文件内容",
                score=0.0  # 低分数
            )
        ]
    )
    # 手动设置置信度为低值
    context_c2.confidence_score = 0.0
    response_c2 = await response_generator.generate_response(query_c2, context_c2)
    print(f"   - 低置信度(0.0)查询: 响应内容 = {response_c2['content'][:100]}...")
    print(f"     响应来源: {response_c2['metadata'].get('source', 'unknown')}")
    
    print("\n=== 调试完成 ===")


if __name__ == "__main__":
    # 运行调试
    asyncio.run(debug_confidence_and_clarification())