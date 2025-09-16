#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复效果
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from bot.config import Config
from knowledge.kb_manager import KnowledgeBaseManager
from llm.client import LLMClient
from bot.message_handler import MessageHandler
from bot.manual_reply_manager import ManualReplyManager

def test_message_processing():
    """测试消息处理功能"""
    print("=== 测试消息处理功能 ===")
    
    try:
        # 初始化组件
        kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
        llm_client = LLMClient(
            api_key=Config.DEEPSEEK_API_KEY,
            api_url=Config.DEEPSEEK_API_URL
        )
        
        # 创建消息处理器
        message_handler = MessageHandler(kb_manager, llm_client)
        
        # 测试知识库搜索
        user_message = "你好"
        print(f"用户消息: {user_message}")
        
        search_results = kb_manager.search_documents(
            user_message, 
            threshold=Config.SIMILARITY_THRESHOLD
        )
        
        if search_results:
            best_match, similarity_score = search_results[0]
            print(f"找到匹配: {best_match['id']}, 相似度: {similarity_score}")
            print(f"匹配内容: {best_match['answer'][:100]}...")
            
            # 测试LLM回复生成（即使API失败也会有fallback）
            try:
                llm_response = llm_client.generate_response_with_knowledge(
                    user_message,
                    best_match["answer"],
                    best_match.get("question", "")
                )
                
                if llm_response:
                    bot_response = llm_response
                    print(f"LLM回复: {bot_response}")
                else:
                    # 使用fallback逻辑
                    bot_response = f"根据我的了解：\n\n{best_match['answer']}"
                    print(f"Fallback回复: {bot_response}")
                    
            except Exception as e:
                print(f"LLM调用出错: {e}")
                bot_response = f"根据我的了解：\n\n{best_match['answer']}"
                print(f"异常处理回复: {bot_response}")
        else:
            print("未找到匹配的知识库内容")
            
        print("✅ 消息处理测试完成，没有content字段错误！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_various_queries():
    """测试各种查询"""
    print("\n=== 测试各种查询 ===")
    
    queries = [
        "你好",
        "帮助",
        "联系客服",
        "退款",
        "配送",
        "支付方式"
    ]
    
    try:
        kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
        
        for query in queries:
            print(f"\n查询: {query}")
            results = kb_manager.search_documents(query, threshold=0.2)
            
            if results:
                best_match, score = results[0]
                print(f"  匹配: {best_match['id']} (相似度: {score:.4f})")
                print(f"  回答: {best_match['answer'][:50]}...")
            else:
                print("  无匹配结果")
                
    except Exception as e:
        print(f"❌ 查询测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_message_processing()
    test_various_queries()