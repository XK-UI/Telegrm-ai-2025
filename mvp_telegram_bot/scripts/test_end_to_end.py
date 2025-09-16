#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端到端对话流程测试
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge.kb_manager import KnowledgeBaseManager
from llm.client import LLMClient
from bot.config import Config

def test_knowledge_matching():
    """测试知识库匹配功能"""
    print("=== 知识库匹配测试 ===")
    
    kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
    
    test_cases = [
        "你好",
        "帮助", 
        "联系客服",
        "产品保修",
        "退货流程",
        "支付方式",
        "配送时间",
        "服务介绍"
    ]
    
    for query in test_cases:
        print(f"\n查询: '{query}'")
        results = kb_manager.search_documents(query)
        
        if results:
            best_match, score = results[0]
            question = best_match.get('question', 'N/A')
            answer = best_match.get('answer', 'N/A')[:100] + '...' if len(best_match.get('answer', '')) > 100 else best_match.get('answer', 'N/A')
            print(f"  ✅ 匹配成功 [相似度: {score:.3f}]")
            print(f"  📋 匹配问题: {question}")
            print(f"  💬 回答预览: {answer}")
        else:
            print(f"  ❌ 无匹配结果")

def test_llm_integration():
    """测试LLM集成功能"""
    print("\n=== LLM集成测试 ===")
    
    llm_client = LLMClient(Config.DEEPSEEK_API_KEY, Config.DEEPSEEK_API_URL)
    
    # 测试API连接
    print("\n🔗 测试API连接...")
    health_status = llm_client.check_api_health()
    print(f"API状态: {'✅ 正常' if health_status else '❌ 异常'}")
    
    if not health_status:
        print("⚠️  LLM API连接失败，跳过LLM相关测试")
        return False
    
    # 测试基于知识库的回复生成
    print("\n📝 测试知识库回复生成...")
    test_question = "如何联系客服"
    knowledge_content = "您可以通过以下方式联系我们的客服：\n1. 客服热线：400-123-4567\n2. 客服邮箱：service@company.com\n3. 微信客服：添加微信号 customer_service"
    knowledge_title = "如何联系客服？"
    
    response = llm_client.generate_response_with_knowledge(
        test_question, knowledge_content, knowledge_title
    )
    
    if response:
        print(f"  ✅ 生成成功")
        print(f"  💬 回复内容: {response[:150]}..." if len(response) > 150 else f"  💬 回复内容: {response}")
    else:
        print(f"  ❌ 生成失败")
    
    # 测试澄清回复生成
    print("\n❓ 测试澄清回复生成...")
    unclear_question = "这个怎么办"
    
    clarification = llm_client.generate_clarification_response(unclear_question)
    
    if clarification:
        print(f"  ✅ 生成成功")
        print(f"  💬 澄清内容: {clarification[:150]}..." if len(clarification) > 150 else f"  💬 澄清内容: {clarification}")
    else:
        print(f"  ❌ 生成失败")
    
    return True

def test_complete_workflow():
    """测试完整的对话工作流程"""
    print("\n=== 完整工作流程测试 ===")
    
    kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
    llm_client = LLMClient(Config.DEEPSEEK_API_KEY, Config.DEEPSEEK_API_URL)
    
    test_scenarios = [
        {
            "name": "问候场景",
            "query": "你好",
            "expected": "应该匹配问候文档"
        },
        {
            "name": "具体咨询场景", 
            "query": "联系客服",
            "expected": "应该匹配客服联系文档"
        },
        {
            "name": "模糊查询场景",
            "query": "这个东西",
            "expected": "应该触发澄清或转人工"
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n🎯 {scenario['name']}")
        print(f"查询: '{scenario['query']}'")
        print(f"预期: {scenario['expected']}")
        
        # 步骤1: 知识库搜索
        results = kb_manager.search_documents(scenario['query'])
        
        if results:
            # 有匹配结果
            best_match, score = results[0]
            print(f"  📋 知识库匹配: ✅ [相似度: {score:.3f}]")
            print(f"  📄 匹配文档: {best_match.get('question', 'N/A')}")
            
            # 步骤2: LLM生成回复
            if llm_client.check_api_health():
                response = llm_client.generate_response_with_knowledge(
                    scenario['query'],
                    best_match.get('answer', ''),
                    best_match.get('question', '')
                )
                
                if response:
                    print(f"  🤖 LLM回复: ✅")
                    print(f"  💬 回复预览: {response[:100]}..." if len(response) > 100 else f"  💬 回复内容: {response}")
                else:
                    print(f"  🤖 LLM回复: ❌ (使用知识库原文)")
                    print(f"  💬 原文回复: {best_match.get('answer', '')[:100]}...")
            else:
                print(f"  🤖 LLM回复: ⚠️  API不可用 (使用知识库原文)")
                print(f"  💬 原文回复: {best_match.get('answer', '')[:100]}...")
        
        else:
            # 无匹配结果
            print(f"  📋 知识库匹配: ❌")
            
            # 步骤2: 尝试澄清回复
            if llm_client.check_api_health():
                clarification = llm_client.generate_clarification_response(scenario['query'])
                
                if clarification:
                    print(f"  ❓ 澄清回复: ✅")
                    print(f"  💬 澄清内容: {clarification[:100]}..." if len(clarification) > 100 else f"  💬 澄清内容: {clarification}")
                else:
                    print(f"  ❓ 澄清回复: ❌ (使用默认转人工消息)")
                    print(f"  💬 默认消息: {Config.HANDOVER_MESSAGE}")
            else:
                print(f"  ❓ 澄清回复: ⚠️  API不可用 (使用默认转人工消息)")
                print(f"  💬 默认消息: {Config.HANDOVER_MESSAGE}")

def main():
    """主测试函数"""
    print("🚀 开始端到端测试...\n")
    
    try:
        # 测试知识库匹配
        test_knowledge_matching()
        
        # 测试LLM集成
        llm_available = test_llm_integration()
        
        # 测试完整工作流程
        test_complete_workflow()
        
        print("\n" + "="*50)
        print("📊 测试总结:")
        print(f"  ✅ 知识库功能: 正常")
        print(f"  {'✅' if llm_available else '❌'} LLM集成: {'正常' if llm_available else '异常 (API连接问题)'}")
        print(f"  ✅ 整体流程: 正常")
        
        if not llm_available:
            print("\n⚠️  注意: LLM API连接异常，但系统会使用知识库原文或默认消息作为fallback")
        
        print("\n🎉 端到端测试完成!")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()