import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

class ConversationState(Enum):
    """对话状态枚举"""
    ACTIVE = "active"  # AI正常服务
    PENDING_HANDOVER = "pending_handover"  # 等待人工接入
    HUMAN_SERVICE = "human_service"  # 人工服务中
    TIMEOUT = "timeout"  # 转接超时
    COMPLETED = "completed"  # 对话结束

class HandoverReason(Enum):
    """转接原因枚举"""
    NO_MATCH_CONSECUTIVE = "no_match_consecutive"  # 连续无匹配
    USER_REQUEST = "user_request"  # 用户主动请求
    SENSITIVE_TOPIC = "sensitive_topic"  # 敏感话题
    SYSTEM_ERROR = "system_error"  # 系统错误

@dataclass
class ConversationContext:
    """对话上下文"""
    user_id: str
    chat_id: str
    state: ConversationState
    consecutive_no_match: int = 0
    last_activity: float = 0
    handover_reason: Optional[HandoverReason] = None
    handover_timestamp: Optional[float] = None
    message_history: List[Dict] = None
    human_agent_id: Optional[str] = None
    agent_dialog_history: List[Dict] = None
    
    def __post_init__(self):
        if self.message_history is None:
            self.message_history = []
        if self.agent_dialog_history is None:
            self.agent_dialog_history = []
        if self.last_activity == 0:
            self.last_activity = time.time()

class ConversationStateManager:
    """对话状态管理器"""
    
    def __init__(self, data_file: str = "conversation_states.json"):
        self.data_file = data_file
        self.conversations: Dict[str, ConversationContext] = {}
        self.sensitive_keywords = [
            "投诉", "退款", "赔偿", "维权", "法律", "起诉", "举报",
            "不满意", "差评", "客服经理", "主管", "负责人", "领导", 
            "垃圾", "烂", "坑", "骗子", "欺诈", "黑心", "无良", 
            "恶心", "愤怒", "气愤", "太差了", "很烂", "完全不行"
        ]  # 移除了"问题"、"故障"、"错误"、"失误"等正常技术词汇
        self.handover_requests = [
            "转人工", "人工客服", "真人客服", "客服", "人工服务",
            "转接", "转人", "找人工", "要人工", "manual service"
        ]
        self.load_states()
    
    def load_states(self):
        """加载对话状态"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for chat_id, state_data in data.items():
                    # 转换枚举值
                    state_data['state'] = ConversationState(state_data['state'])
                    if state_data.get('handover_reason'):
                        state_data['handover_reason'] = HandoverReason(state_data['handover_reason'])
                    self.conversations[chat_id] = ConversationContext(**state_data)
        except (FileNotFoundError, json.JSONDecodeError):
            self.conversations = {}
    
    def save_states(self):
        """保存对话状态"""
        data = {}
        for chat_id, context in self.conversations.items():
            context_dict = asdict(context)
            # 转换枚举为字符串
            context_dict['state'] = context.state.value
            if context.handover_reason:
                context_dict['handover_reason'] = context.handover_reason.value
            data[chat_id] = context_dict
        
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_or_create_context(self, user_id: str, chat_id: str) -> ConversationContext:
        """获取或创建对话上下文"""
        if chat_id not in self.conversations:
            self.conversations[chat_id] = ConversationContext(
                user_id=user_id,
                chat_id=chat_id,
                state=ConversationState.ACTIVE
            )
        return self.conversations[chat_id]
    
    def add_message(self, chat_id: str, message: Dict):
        """添加消息到历史记录"""
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.message_history.append({
                'timestamp': time.time(),
                'content': message.get('text', ''),
                'message_id': message.get('message_id'),
                'from_user': message.get('from', {}).get('username', 'unknown')
            })
            context.last_activity = time.time()
            # 保持最近50条消息
            if len(context.message_history) > 50:
                context.message_history = context.message_history[-50:]
            self.save_states()
            
    def add_agent_dialog_message(self, chat_id: str, sender_type: str, content: str):
        """添加人工客服对话消息
        
        Args:
            chat_id: 对话ID
            sender_type: 发送者类型，'user'或'agent'
            content: 消息内容
        """
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.agent_dialog_history.append({
                'timestamp': time.time(),
                'sender_type': sender_type,
                'content': content
            })
            context.last_activity = time.time()
            self.save_states()
            
    def get_agent_dialog_history(self, chat_id: str) -> List[Dict]:
        """获取人工客服对话历史
        
        Args:
            chat_id: 对话ID
            
        Returns:
            List[Dict]: 对话历史列表
        """
        if chat_id in self.conversations:
            return self.conversations[chat_id].agent_dialog_history
        return []
    
    def check_handover_request(self, message_text: str) -> bool:
        """检查是否为转人工请求"""
        message_lower = message_text.lower()
        return any(keyword in message_lower for keyword in self.handover_requests)
    
    def check_sensitive_topic(self, message_text: str) -> bool:
        """检查是否涉及敏感话题"""
        return any(keyword in message_text for keyword in self.sensitive_keywords)
    
    def record_no_match(self, chat_id: str) -> bool:
        """记录无匹配回答，返回是否需要转人工"""
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.consecutive_no_match += 1
            context.last_activity = time.time()
            
            # 连续3次无匹配触发转人工
            if context.consecutive_no_match >= 3:
                return True
        return False
    
    def reset_no_match_count(self, chat_id: str):
        """重置无匹配计数（找到匹配答案时调用）"""
        if chat_id in self.conversations:
            self.conversations[chat_id].consecutive_no_match = 0
            self.save_states()
    
    def trigger_handover(self, chat_id: str, reason: HandoverReason) -> Dict:
        """触发人工转接"""
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.state = ConversationState.PENDING_HANDOVER
            context.handover_reason = reason
            context.handover_timestamp = time.time()
            self.save_states()
            
            # 生成转接工单
            ticket = self.generate_handover_ticket(context)
            return ticket
        return {}
    
    def generate_handover_ticket(self, context: ConversationContext) -> Dict:
        """生成转接工单"""
        ticket_id = f"TICKET_{int(time.time())}_{context.chat_id}"
        
        return {
            'ticket_id': ticket_id,
            'user_id': context.user_id,
            'chat_id': context.chat_id,
            'reason': context.handover_reason.value if context.handover_reason else 'unknown',
            'timestamp': context.handover_timestamp,
            'consecutive_no_match': context.consecutive_no_match,
            'message_history': context.message_history[-10:],  # 最近10条消息
            'priority': self._calculate_priority(context),
            'status': 'pending'
        }
    
    def _calculate_priority(self, context: ConversationContext) -> str:
        """计算工单优先级"""
        if context.handover_reason == HandoverReason.SENSITIVE_TOPIC:
            return 'high'
        elif context.handover_reason == HandoverReason.USER_REQUEST:
            return 'medium'
        elif context.consecutive_no_match >= 5:
            return 'high'
        return 'normal'
    
    def set_human_service(self, chat_id: str, agent_id: str):
        """设置人工服务状态"""
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.state = ConversationState.HUMAN_SERVICE
            context.human_agent_id = agent_id
            self.save_states()
    
    def set_timeout(self, chat_id: str):
        """设置转接超时状态"""
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.state = ConversationState.TIMEOUT
            self.save_states()
    
    def resume_ai_service(self, chat_id: str):
        """恢复AI服务"""
        if chat_id in self.conversations:
            context = self.conversations[chat_id]
            context.state = ConversationState.ACTIVE
            context.consecutive_no_match = 0
            context.handover_reason = None
            context.handover_timestamp = None
            context.human_agent_id = None
            self.save_states()
    
    def get_conversation_state(self, chat_id: str) -> ConversationState:
        """获取对话状态"""
        if chat_id in self.conversations:
            return self.conversations[chat_id].state
        return ConversationState.ACTIVE
    
    def is_ai_active(self, chat_id: str) -> bool:
        """检查AI是否处于活跃状态"""
        return self.get_conversation_state(chat_id) == ConversationState.ACTIVE
    
    def check_timeout(self, timeout_seconds: int = 30) -> List[str]:
        """检查转接超时的对话"""
        timeout_chats = []
        current_time = time.time()
        
        for chat_id, context in self.conversations.items():
            if (context.state == ConversationState.PENDING_HANDOVER and 
                context.handover_timestamp and 
                current_time - context.handover_timestamp > timeout_seconds):
                timeout_chats.append(chat_id)
        
        return timeout_chats
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        stats = {
            'total_conversations': len(self.conversations),
            'active': 0,
            'pending_handover': 0,
            'human_service': 0,
            'timeout': 0,
            'completed': 0
        }
        
        for context in self.conversations.values():
            if context.state == ConversationState.ACTIVE:
                stats['active'] += 1
            elif context.state == ConversationState.PENDING_HANDOVER:
                stats['pending_handover'] += 1
            elif context.state == ConversationState.HUMAN_SERVICE:
                stats['human_service'] += 1
            elif context.state == ConversationState.TIMEOUT:
                stats['timeout'] += 1
            elif context.state == ConversationState.COMPLETED:
                stats['completed'] += 1
        
        return stats

# 测试函数
def test_conversation_manager():
    """测试对话状态管理器"""
    manager = ConversationStateManager("test_conversation_states.json")
    
    # 测试创建对话上下文
    context = manager.get_or_create_context("user123", "chat456")
    print(f"创建对话上下文: {context.chat_id}, 状态: {context.state.value}")
    
    # 测试添加消息
    test_message = {
        'text': '你好，我想咨询一下产品问题',
        'message_id': 1,
        'from': {'username': 'testuser'}
    }
    manager.add_message("chat456", test_message)
    
    # 测试转人工请求检测
    handover_requests = ["我要转人工", "找客服", "转接人工客服"]
    for request in handover_requests:
        result = manager.check_handover_request(request)
        print(f"转人工请求检测 '{request}': {result}")
    
    # 测试敏感话题检测
    sensitive_messages = ["我要投诉你们", "要求退款", "这是什么垃圾服务"]
    for msg in sensitive_messages:
        result = manager.check_sensitive_topic(msg)
        print(f"敏感话题检测 '{msg}': {result}")
    
    # 测试连续无匹配
    for i in range(4):
        need_handover = manager.record_no_match("chat456")
        print(f"第{i+1}次无匹配，需要转人工: {need_handover}")
        if need_handover:
            ticket = manager.trigger_handover("chat456", HandoverReason.NO_MATCH_CONSECUTIVE)
            print(f"生成转接工单: {ticket['ticket_id']}")
            break
    
    # 测试统计信息
    stats = manager.get_statistics()
    print(f"统计信息: {stats}")
    
    print("\n对话状态管理器测试完成！")

# 全局实例
_conversation_state_manager = None

def get_conversation_state_manager(data_file: str = "conversation_states.json") -> ConversationStateManager:
    """获取对话状态管理器实例
    
    Args:
        data_file: 数据文件路径
        
    Returns:
        ConversationStateManager: 对话状态管理器实例
    """
    global _conversation_state_manager
    if _conversation_state_manager is None:
        _conversation_state_manager = ConversationStateManager(data_file)
    return _conversation_state_manager

if __name__ == "__main__":
    test_conversation_manager()