#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人工介入系统测试脚本
测试AI客服的人工介入触发条件和流程
"""

import sys
import os
import time
import json
from datetime import datetime

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from conversation_state_manager import ConversationStateManager, ConversationState, HandoverReason
from enhanced_kb_manager import EnhancedKnowledgeBaseManager

class HandoverSystemTester:
    """人工介入系统测试器"""
    
    def __init__(self):
        self.conversation_manager = ConversationStateManager("test_handover_states.json")
        self.kb_manager = EnhancedKnowledgeBaseManager()
        self.test_results = []
    
    def log_test(self, test_name, result, details=""):
        """记录测试结果"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        test_record = {
            'timestamp': timestamp,
            'test_name': test_name,
            'result': 'PASS' if result else 'FAIL',
            'details': details
        }
        self.test_results.append(test_record)
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
    
    def test_handover_request_detection(self):
        """测试转人工请求检测"""
        print("\n=== 测试转人工请求检测 ===")
        
        test_cases = [
            ("转人工", True),
            ("我要转人工", True),
            ("人工客服", True),
            ("找客服", True),
            ("转接人工客服", True),
            ("manual service", True),
            ("普通问题咨询", False),
            ("产品介绍", False)
        ]
        
        for message, expected in test_cases:
            result = self.conversation_manager.check_handover_request(message)
            self.log_test(
                f"转人工检测: '{message}'",
                result == expected,
                f"期望: {expected}, 实际: {result}"
            )
    
    def test_sensitive_topic_detection(self):
        """测试敏感话题检测"""
        print("\n=== 测试敏感话题检测 ===")
        
        test_cases = [
            ("我要投诉你们的服务", True),
            ("要求退款", True),
            ("这是什么垃圾产品", True),
            ("我要找你们领导", True),
            ("产品使用方法", False),
            ("价格咨询", False)
        ]
        
        for message, expected in test_cases:
            result = self.conversation_manager.check_sensitive_topic(message)
            self.log_test(
                f"敏感话题检测: '{message}'",
                result == expected,
                f"期望: {expected}, 实际: {result}"
            )
    
    def test_consecutive_no_match(self):
        """测试连续无匹配触发"""
        print("\n=== 测试连续无匹配触发 ===")
        
        chat_id = "test_chat_consecutive"
        user_id = "test_user_consecutive"
        
        # 创建对话上下文
        context = self.conversation_manager.get_or_create_context(user_id, chat_id)
        
        # 测试前3次不应该触发转人工
        for i in range(3):
            need_handover = self.conversation_manager.record_no_match(chat_id)
            expected = (i == 2)  # 第3次（索引2）应该触发
            self.log_test(
                f"第{i+1}次无匹配",
                need_handover == expected,
                f"期望触发: {expected}, 实际触发: {need_handover}"
            )
            
            if need_handover:
                ticket = self.conversation_manager.trigger_handover(chat_id, HandoverReason.NO_MATCH_CONSECUTIVE)
                self.log_test(
                    "生成转接工单",
                    'ticket_id' in ticket,
                    f"工单ID: {ticket.get('ticket_id', 'N/A')}"
                )
                break
    
    def test_conversation_state_management(self):
        """测试对话状态管理"""
        print("\n=== 测试对话状态管理 ===")
        
        chat_id = "test_chat_state"
        user_id = "test_user_state"
        
        # 创建对话上下文
        context = self.conversation_manager.get_or_create_context(user_id, chat_id)
        
        # 测试初始状态
        initial_state = self.conversation_manager.get_conversation_state(chat_id)
        self.log_test(
            "初始状态检查",
            initial_state == ConversationState.ACTIVE,
            f"状态: {initial_state.value}"
        )
        
        # 测试AI活跃状态
        is_active = self.conversation_manager.is_ai_active(chat_id)
        self.log_test(
            "AI活跃状态检查",
            is_active == True,
            f"AI活跃: {is_active}"
        )
        
        # 触发转人工
        ticket = self.conversation_manager.trigger_handover(chat_id, HandoverReason.USER_REQUEST)
        pending_state = self.conversation_manager.get_conversation_state(chat_id)
        self.log_test(
            "转人工状态检查",
            pending_state == ConversationState.PENDING_HANDOVER,
            f"状态: {pending_state.value}"
        )
        
        # 设置人工服务
        self.conversation_manager.set_human_service(chat_id, "agent_001")
        human_state = self.conversation_manager.get_conversation_state(chat_id)
        self.log_test(
            "人工服务状态检查",
            human_state == ConversationState.HUMAN_SERVICE,
            f"状态: {human_state.value}"
        )
        
        # 恢复AI服务
        self.conversation_manager.resume_ai_service(chat_id)
        resumed_state = self.conversation_manager.get_conversation_state(chat_id)
        self.log_test(
            "恢复AI服务状态检查",
            resumed_state == ConversationState.ACTIVE,
            f"状态: {resumed_state.value}"
        )
    
    def test_timeout_handling(self):
        """测试超时处理"""
        print("\n=== 测试超时处理 ===")
        
        chat_id = "test_chat_timeout"
        user_id = "test_user_timeout"
        
        # 创建对话并触发转人工
        context = self.conversation_manager.get_or_create_context(user_id, chat_id)
        ticket = self.conversation_manager.trigger_handover(chat_id, HandoverReason.USER_REQUEST)
        
        # 模拟时间流逝（修改时间戳）
        context.handover_timestamp = time.time() - 35  # 35秒前
        self.conversation_manager.save_states()
        
        # 检查超时
        timeout_chats = self.conversation_manager.check_timeout(30)
        self.log_test(
            "超时检测",
            chat_id in timeout_chats,
            f"超时对话: {timeout_chats}"
        )
        
        # 设置超时状态
        if timeout_chats:
            self.conversation_manager.set_timeout(chat_id)
            timeout_state = self.conversation_manager.get_conversation_state(chat_id)
            self.log_test(
                "超时状态设置",
                timeout_state == ConversationState.TIMEOUT,
                f"状态: {timeout_state.value}"
            )
    
    def test_message_history(self):
        """测试消息历史记录"""
        print("\n=== 测试消息历史记录 ===")
        
        chat_id = "test_chat_history"
        user_id = "test_user_history"
        
        # 创建对话上下文
        context = self.conversation_manager.get_or_create_context(user_id, chat_id)
        
        # 添加测试消息
        test_messages = [
            {"text": "你好", "message_id": 1, "from": {"username": "testuser"}},
            {"text": "产品价格是多少？", "message_id": 2, "from": {"username": "testuser"}},
            {"text": "我要投诉", "message_id": 3, "from": {"username": "testuser"}}
        ]
        
        for msg in test_messages:
            self.conversation_manager.add_message(chat_id, msg)
        
        # 检查消息历史
        updated_context = self.conversation_manager.conversations[chat_id]
        self.log_test(
            "消息历史记录",
            len(updated_context.message_history) == 3,
            f"消息数量: {len(updated_context.message_history)}"
        )
        
        # 生成工单并检查历史记录
        ticket = self.conversation_manager.trigger_handover(chat_id, HandoverReason.SENSITIVE_TOPIC)
        self.log_test(
            "工单包含消息历史",
            len(ticket.get('message_history', [])) > 0,
            f"工单消息数: {len(ticket.get('message_history', []))}"
        )
    
    def test_statistics(self):
        """测试统计功能"""
        print("\n=== 测试统计功能 ===")
        
        stats = self.conversation_manager.get_statistics()
        self.log_test(
            "统计信息获取",
            'total_conversations' in stats,
            f"统计信息: {stats}"
        )
    
    def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始人工介入系统测试")
        print("=" * 50)
        
        # 运行各项测试
        self.test_handover_request_detection()
        self.test_sensitive_topic_detection()
        self.test_consecutive_no_match()
        self.test_conversation_state_management()
        self.test_timeout_handling()
        self.test_message_history()
        self.test_statistics()
        
        # 生成测试报告
        self.generate_test_report()
    
    def generate_test_report(self):
        """生成测试报告"""
        print("\n" + "=" * 50)
        print("📊 测试报告")
        print("=" * 50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['result'] == 'PASS')
        failed_tests = total_tests - passed_tests
        
        print(f"总测试数: {total_tests}")
        print(f"通过: {passed_tests} ✅")
        print(f"失败: {failed_tests} ❌")
        print(f"通过率: {(passed_tests/total_tests*100):.1f}%")
        
        if failed_tests > 0:
            print("\n失败的测试:")
            for result in self.test_results:
                if result['result'] == 'FAIL':
                    print(f"  ❌ {result['test_name']}: {result['details']}")
        
        # 保存详细报告
        report_file = f"handover_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                'summary': {
                    'total_tests': total_tests,
                    'passed_tests': passed_tests,
                    'failed_tests': failed_tests,
                    'pass_rate': passed_tests/total_tests*100
                },
                'test_results': self.test_results
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n详细报告已保存到: {report_file}")
        
        # 清理测试文件
        try:
            os.remove("test_handover_states.json")
            print("测试文件已清理")
        except:
            pass
        
        print("\n🎉 测试完成！")

def main():
    """主函数"""
    tester = HandoverSystemTester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()