#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试content字段错误
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from bot.config import Config
from knowledge.kb_manager import KnowledgeBaseManager
from llm.client import LLMClient
from llm.prompts import PromptTemplates

def test_llm_response():
    """测试LLM响应处理"""
    print("=== 测试LLM响应处理 ===")
    
    try:
        # 初始化LLM客户端
        llm_client = LLMClient(
            api_key=Config.DEEPSEEK_API_KEY,
            api_url=Config.DEEPSEEK_API_URL
        )
        
        # 测试基本的提示词创建
        prompts = PromptTemplates()
        messages = prompts.create_knowledge_based_prompt(
            "你好",
            "欢迎使用我们的服务！我们提供专业的客服支持。",
            "问候语"
        )
        
        print(f"生成的消息: {messages}")
        
        # 测试API调用
        response = llm_client._make_request(messages)
        print(f"API响应: {response}")
        
    except Exception as e:
        print(f"LLM测试出错: {e}")
        import traceback
        traceback.print_exc()

def test_knowledge_search():
    """测试知识库搜索"""
    print("\n=== 测试知识库搜索 ===")
    
    try:
        kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
        
        # 测试搜索
        results = kb_manager.search_documents("你好", threshold=0.2)
        print(f"搜索结果: {results}")
        
        if results:
            best_match, score = results[0]
            print(f"最佳匹配: {best_match}")
            print(f"相似度: {score}")
            
            # 检查content字段
            if 'content' in best_match:
                print(f"Content字段存在: {best_match['content'][:100]}...")
            else:
                print("警告: Content字段不存在!")
                print(f"可用字段: {list(best_match.keys())}")
        
    except Exception as e:
        print(f"知识库测试出错: {e}")
        import traceback
        traceback.print_exc()

def test_complete_flow():
    """测试完整流程"""
    print("\n=== 测试完整流程 ===")
    
    try:
        # 初始化组件
        kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
        llm_client = LLMClient(
            api_key=Config.DEEPSEEK_API_KEY,
            api_url=Config.DEEPSEEK_API_URL
        )
        
        user_message = "你好"
        print(f"用户消息: {user_message}")
        
        # 1. 搜索知识库
        search_results = kb_manager.search_documents(
            user_message, 
            threshold=Config.SIMILARITY_THRESHOLD
        )
        
        if search_results:
            best_match, similarity_score = search_results[0]
            print(f"找到匹配: {best_match['id']}, 相似度: {similarity_score}")
            
            # 2. 生成LLM回复
            llm_response = llm_client.generate_response_with_knowledge(
                user_message,
                best_match["content"],
                best_match.get("title", "")
            )
            
            print(f"LLM回复: {llm_response}")
        else:
            print("未找到匹配的知识库内容")
            
            # 尝试生成澄清回复
            clarification_response = llm_client.generate_clarification_response(user_message)
            print(f"澄清回复: {clarification_response}")
        
    except Exception as e:
        print(f"完整流程测试出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_knowledge_search()
    test_llm_response()
    test_complete_flow()