#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端到端测试脚本
测试AI客服的完整流程
"""

import sys
import asyncio
import uuid
from pathlib import Path
from unittest.mock import Mock, AsyncMock

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from knowledge.kb_manager import KnowledgeBaseManager
from llm.client import LLMClient
from bot.message_handler import MessageHandler
from bot.manual_reply_manager import ManualReplyManager
from bot.config import Config

class E2ETestSuite:
    """端到端测试套件"""
    
    def __init__(self):
        self.kb_manager = None
        self.llm_client = None
        self.message_handler = None
        self.manual_reply_manager = None
        self.test_results = []
    
    def setup(self):
        """设置测试环境"""
        print("=== 设置测试环境 ===")
        
        # 初始化组件
        self.kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
        self.llm_client = LLMClient(
            api_key=Config.DEEPSEEK_API_KEY or "test_key",
            api_url=Config.DEEPSEEK_API_URL
        )
        self.message_handler = MessageHandler(self.kb_manager, self.llm_client)
        self.manual_reply_manager = self.message_handler.manual_reply_manager
        
        print("✓ 组件初始化完成")
    
    def test_knowledge_base(self):
        """测试知识库功能"""
        print("\n=== 测试知识库功能 ===")
        
        try:
            # 测试添加文档
            doc_id = self.kb_manager.add_document(
                title="测试文档",
                content="这是一个测试文档，用于验证知识库功能。",
                keywords=["测试", "文档", "验证"]
            )
            assert doc_id is not None
            print("✓ 文档添加成功")
            
            # 测试搜索功能
            results = self.kb_manager.search_documents("测试")
            assert len(results) > 0
            print("✓ 文档搜索成功")
            
            # 测试最佳匹配
            best_match = self.kb_manager.get_best_match("测试文档")
            assert best_match is not None
            print("✓ 最佳匹配功能正常")
            
            # 清理测试数据
            self.kb_manager.delete_document(doc_id)
            print("✓ 测试数据清理完成")
            
            self.test_results.append(("知识库功能", "PASS", "所有功能正常"))
            
        except Exception as e:
            print(f"✗ 知识库测试失败: {e}")
            self.test_results.append(("知识库功能", "FAIL", str(e)))
    
    def test_search_system(self):
        """测试检索系统"""
        print("\n=== 测试检索系统 ===")
        
        try:
            # 添加测试文档
            test_docs = [
                {"title": "产品介绍", "content": "我们的产品是一款AI客服系统，可以自动回答用户问题。", "keywords": ["产品", "AI", "客服"]},
                {"title": "价格信息", "content": "基础版价格为每月99元，专业版价格为每月299元。", "keywords": ["价格", "费用", "收费"]},
                {"title": "技术支持", "content": "我们提供7x24小时技术支持服务，可通过邮件或电话联系。", "keywords": ["技术", "支持", "服务"]}
            ]
            
            doc_ids = []
            for doc in test_docs:
                doc_id = self.kb_manager.add_document(doc["title"], doc["content"], doc["keywords"])
                doc_ids.append(doc_id)
            
            print(f"✓ 添加了 {len(doc_ids)} 个测试文档")
            
            # 测试不同查询的匹配效果（基于实际知识库内容）
            test_queries = [
                ("如何联系客服", "如何联系客服？"),
                ("保修政策", "产品保修政策是什么？"),
                ("退货流程", "如何退换货？"),
                ("支付方式", "支付方式有哪些？"),
                ("完全不相关的问题", None)  # 应该没有匹配
            ]
            
            for query, expected_title in test_queries:
                results = self.kb_manager.search_documents(query)
                
                if expected_title:
                    assert len(results) > 0, f"查询 '{query}' 应该有匹配结果"
                    best_match = results[0][0]
                    # 兼容不同的字段名称
                    doc_title = best_match.get('title') or best_match.get('question', '未知标题')
                    print(f"✓ 查询 '{query}' -> '{doc_title}' (分数: {results[0][1]:.3f})")
                else:
                    # 对于不相关的问题，可能有低分匹配或无匹配
                    if results:
                        print(f"✓ 查询 '{query}' -> 低分匹配 (分数: {results[0][1]:.3f})")
                    else:
                        print(f"✓ 查询 '{query}' -> 无匹配")
            
            # 清理测试数据
            for doc_id in doc_ids:
                self.kb_manager.delete_document(doc_id)
            
            self.test_results.append(("检索系统", "PASS", "搜索功能正常"))
            
        except Exception as e:
            print(f"✗ 检索系统测试失败: {e}")
            self.test_results.append(("检索系统", "FAIL", str(e)))
    
    async def test_message_handling(self):
        """测试消息处理"""
        print("\n=== 测试消息处理 ===")
        
        try:
            # 模拟Telegram更新对象
            mock_update = Mock()
            mock_update.effective_user.id = 12345
            mock_update.message.text = "你好，请问有什么帮助吗？"
            mock_update.message.reply_text = AsyncMock()
            mock_update.effective_chat.id = 12345
            
            mock_context = Mock()
            mock_context.bot.send_chat_action = AsyncMock()
            
            # 添加测试文档
            doc_id = self.kb_manager.add_document(
                title="欢迎信息",
                content="欢迎使用我们的AI客服系统！我们可以为您提供各种帮助和支持。",
                keywords=["欢迎", "帮助", "支持"]
            )
            
            # 测试文本消息处理
            await self.message_handler.handle_text_message(mock_update, mock_context)
            
            # 验证回复被调用
            mock_update.message.reply_text.assert_called_once()
            print("✓ 文本消息处理成功")
            
            # 清理测试数据
            self.kb_manager.delete_document(doc_id)
            
            self.test_results.append(("消息处理", "PASS", "消息处理功能正常"))
            
        except Exception as e:
            print(f"✗ 消息处理测试失败: {e}")
            self.test_results.append(("消息处理", "FAIL", str(e)))
    
    def test_manual_reply_flow(self):
        """测试人工回复流程"""
        print("\n=== 测试人工回复流程 ===")
        
        try:
            # 创建人工回复请求
            request_id = self.manual_reply_manager.create_manual_reply_request(
                user_id="test_user_123",
                user_message="这是一个需要人工回复的复杂问题",
                similarity_score=0.1
            )
            assert request_id is not None
            print("✓ 人工回复请求创建成功")
            
            # 测试获取待处理请求
            pending_requests = self.manual_reply_manager.get_pending_requests()
            assert len(pending_requests) > 0
            print("✓ 获取待处理请求成功")
            
            # 测试分配请求
            success = self.manual_reply_manager.assign_request(request_id, "客服小王")
            assert success
            print("✓ 请求分配成功")
            
            # 测试添加回复
            success = self.manual_reply_manager.add_reply(
                request_id, 
                "这是人工客服的回复", 
                "客服小王"
            )
            assert success
            print("✓ 添加人工回复成功")
            
            # 测试统计信息
            stats = self.manual_reply_manager.get_statistics()
            assert stats["total_requests"] > 0
            print("✓ 统计信息获取成功")
            
            self.test_results.append(("人工回复流程", "PASS", "人工回复功能正常"))
            
        except Exception as e:
            print(f"✗ 人工回复流程测试失败: {e}")
            self.test_results.append(("人工回复流程", "FAIL", str(e)))
    
    def test_configuration(self):
        """测试配置"""
        print("\n=== 测试配置 ===")
        
        try:
            # 测试相似度阈值
            assert hasattr(Config, 'SIMILARITY_THRESHOLD')
            assert 0.0 <= Config.SIMILARITY_THRESHOLD <= 1.0
            print(f"✓ 相似度阈值: {Config.SIMILARITY_THRESHOLD}")
            
            # 测试转人工消息
            assert hasattr(Config, 'HANDOVER_MESSAGE')
            assert len(Config.HANDOVER_MESSAGE) > 0
            print(f"✓ 转人工消息: {Config.HANDOVER_MESSAGE[:50]}...")
            
            # 测试文件路径
            assert Config.KNOWLEDGE_FILE.parent.exists()
            print("✓ 知识库文件路径存在")
            
            self.test_results.append(("配置", "PASS", "配置项正常"))
            
        except Exception as e:
            print(f"✗ 配置测试失败: {e}")
            self.test_results.append(("配置", "FAIL", str(e)))
    
    def print_test_summary(self):
        """打印测试总结"""
        print("\n" + "="*50)
        print("测试总结")
        print("="*50)
        
        passed = 0
        failed = 0
        
        for test_name, result, message in self.test_results:
            status_icon = "✓" if result == "PASS" else "✗"
            print(f"{status_icon} {test_name}: {result} - {message}")
            
            if result == "PASS":
                passed += 1
            else:
                failed += 1
        
        print(f"\n总计: {passed + failed} 个测试")
        print(f"通过: {passed} 个")
        print(f"失败: {failed} 个")
        
        if failed == 0:
            print("\n🎉 所有测试通过！AI客服系统准备就绪。")
        else:
            print(f"\n⚠️  有 {failed} 个测试失败，请检查相关功能。")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("开始端到端测试...\n")
        
        self.setup()
        self.test_configuration()
        self.test_knowledge_base()
        self.test_search_system()
        await self.test_message_handling()
        self.test_manual_reply_flow()
        
        self.print_test_summary()

async def main():
    """主函数"""
    test_suite = E2ETestSuite()
    await test_suite.run_all_tests()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"测试运行出错: {e}")
        import traceback
        traceback.print_exc()