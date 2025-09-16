#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人工回复流程管理器
管理未匹配问题记录和人工回复状态追踪
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from enum import Enum

class ReplyStatus(Enum):
    """回复状态枚举"""
    PENDING = "pending"          # 等待人工回复
    IN_PROGRESS = "in_progress"  # 人工处理中
    COMPLETED = "completed"      # 已完成回复
    CANCELLED = "cancelled"      # 已取消

class ManualReplyManager:
    """人工回复流程管理器"""
    
    def __init__(self, manual_replies_file: Path):
        self.manual_replies_file = Path(manual_replies_file)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """确保人工回复记录文件存在"""
        if not self.manual_replies_file.exists():
            self.manual_replies_file.parent.mkdir(parents=True, exist_ok=True)
            self._save_data({"manual_replies": []})
    
    def _load_data(self) -> Dict:
        """加载人工回复数据"""
        try:
            with open(self.manual_replies_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"manual_replies": []}
    
    def _save_data(self, data: Dict):
        """保存人工回复数据"""
        with open(self.manual_replies_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def create_manual_reply_request(self, user_id: str, user_message: str, 
                                  conversation_id: str = None, 
                                  similarity_score: float = 0.0) -> str:
        """创建人工回复请求"""
        data = self._load_data()
        
        request_id = str(uuid.uuid4())
        request = {
            "id": request_id,
            "user_id": user_id,
            "user_message": user_message,
            "conversation_id": conversation_id,
            "similarity_score": similarity_score,
            "status": ReplyStatus.PENDING.value,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "assigned_to": None,
            "manual_reply": None,
            "reply_sent_at": None,
            "notes": []
        }
        
        data["manual_replies"].append(request)
        self._save_data(data)
        
        return request_id
    
    def get_pending_requests(self) -> List[Dict]:
        """获取待处理的人工回复请求"""
        data = self._load_data()
        return [
            request for request in data["manual_replies"]
            if request["status"] == ReplyStatus.PENDING.value
        ]
    
    def get_request_by_id(self, request_id: str) -> Optional[Dict]:
        """根据ID获取人工回复请求"""
        data = self._load_data()
        for request in data["manual_replies"]:
            if request["id"] == request_id:
                return request
        return None
    
    def get_requests_by_user(self, user_id: str) -> List[Dict]:
        """获取用户的所有人工回复请求"""
        data = self._load_data()
        return [
            request for request in data["manual_replies"]
            if request["user_id"] == user_id
        ]
    
    def assign_request(self, request_id: str, assigned_to: str) -> bool:
        """分配人工回复请求给客服人员"""
        data = self._load_data()
        
        for request in data["manual_replies"]:
            if request["id"] == request_id:
                if request["status"] == ReplyStatus.PENDING.value:
                    request["status"] = ReplyStatus.IN_PROGRESS.value
                    request["assigned_to"] = assigned_to
                    request["updated_at"] = datetime.now().isoformat()
                    self._save_data(data)
                    return True
                break
        return False
    
    def add_reply(self, request_id: str, manual_reply: str, replied_by: str = None) -> bool:
        """添加人工回复"""
        data = self._load_data()
        
        for request in data["manual_replies"]:
            if request["id"] == request_id:
                if request["status"] in [ReplyStatus.PENDING.value, ReplyStatus.IN_PROGRESS.value]:
                    request["manual_reply"] = manual_reply
                    request["status"] = ReplyStatus.COMPLETED.value
                    request["reply_sent_at"] = datetime.now().isoformat()
                    request["updated_at"] = datetime.now().isoformat()
                    if replied_by:
                        request["assigned_to"] = replied_by
                    self._save_data(data)
                    return True
                break
        return False
    
    def add_note(self, request_id: str, note: str, author: str = "system") -> bool:
        """添加备注"""
        data = self._load_data()
        
        for request in data["manual_replies"]:
            if request["id"] == request_id:
                note_entry = {
                    "content": note,
                    "author": author,
                    "created_at": datetime.now().isoformat()
                }
                request["notes"].append(note_entry)
                request["updated_at"] = datetime.now().isoformat()
                self._save_data(data)
                return True
        return False
    
    def cancel_request(self, request_id: str, reason: str = None) -> bool:
        """取消人工回复请求"""
        data = self._load_data()
        
        for request in data["manual_replies"]:
            if request["id"] == request_id:
                if request["status"] in [ReplyStatus.PENDING.value, ReplyStatus.IN_PROGRESS.value]:
                    request["status"] = ReplyStatus.CANCELLED.value
                    request["updated_at"] = datetime.now().isoformat()
                    if reason:
                        self.add_note(request_id, f"取消原因: {reason}", "system")
                    self._save_data(data)
                    return True
                break
        return False
    
    def get_statistics(self) -> Dict:
        """获取人工回复统计信息"""
        data = self._load_data()
        requests = data["manual_replies"]
        
        stats = {
            "total_requests": len(requests),
            "pending": 0,
            "in_progress": 0,
            "completed": 0,
            "cancelled": 0,
            "avg_response_time_hours": 0.0
        }
        
        response_times = []
        
        for request in requests:
            status = request["status"]
            stats[status] = stats.get(status, 0) + 1
            
            # 计算响应时间
            if request["reply_sent_at"] and request["created_at"]:
                created = datetime.fromisoformat(request["created_at"])
                replied = datetime.fromisoformat(request["reply_sent_at"])
                response_time = (replied - created).total_seconds() / 3600  # 转换为小时
                response_times.append(response_time)
        
        if response_times:
            stats["avg_response_time_hours"] = sum(response_times) / len(response_times)
        
        return stats
    
    def cleanup_old_requests(self, days: int = 30) -> int:
        """清理旧的已完成请求"""
        data = self._load_data()
        cutoff_date = datetime.now().timestamp() - (days * 24 * 3600)
        
        original_count = len(data["manual_replies"])
        
        data["manual_replies"] = [
            request for request in data["manual_replies"]
            if not (
                request["status"] in [ReplyStatus.COMPLETED.value, ReplyStatus.CANCELLED.value] and
                datetime.fromisoformat(request["updated_at"]).timestamp() < cutoff_date
            )
        ]
        
        self._save_data(data)
        return original_count - len(data["manual_replies"])