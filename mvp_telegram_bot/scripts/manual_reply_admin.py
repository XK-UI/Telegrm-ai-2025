#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人工回复管理工具
用于管理员查看和处理待回复的问题
"""

import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from bot.manual_reply_manager import ManualReplyManager, ReplyStatus
from bot.config import Config

def show_pending_requests(manager: ManualReplyManager):
    """显示待处理的请求"""
    pending_requests = manager.get_pending_requests()
    
    if not pending_requests:
        print("没有待处理的人工回复请求")
        return
    
    print(f"\n=== 待处理请求 ({len(pending_requests)}个) ===")
    for i, request in enumerate(pending_requests, 1):
        created_time = datetime.fromisoformat(request['created_at']).strftime('%Y-%m-%d %H:%M')
        print(f"\n{i}. 请求ID: {request['id'][:8]}...")
        print(f"   用户ID: {request['user_id']}")
        print(f"   创建时间: {created_time}")
        print(f"   用户问题: {request['user_message'][:100]}...")
        print(f"   相似度分数: {request['similarity_score']:.3f}")

def show_statistics(manager: ManualReplyManager):
    """显示统计信息"""
    stats = manager.get_statistics()
    
    print("\n=== 人工回复统计 ===")
    print(f"总请求数: {stats['total_requests']}")
    print(f"待处理: {stats['pending']}")
    print(f"处理中: {stats['in_progress']}")
    print(f"已完成: {stats['completed']}")
    print(f"已取消: {stats['cancelled']}")
    print(f"平均响应时间: {stats['avg_response_time_hours']:.2f} 小时")

def show_request_details(manager: ManualReplyManager, request_id: str):
    """显示请求详情"""
    request = manager.get_request_by_id(request_id)
    
    if not request:
        print(f"未找到请求ID: {request_id}")
        return
    
    print(f"\n=== 请求详情 ===")
    print(f"请求ID: {request['id']}")
    print(f"用户ID: {request['user_id']}")
    print(f"状态: {request['status']}")
    print(f"创建时间: {request['created_at']}")
    print(f"更新时间: {request['updated_at']}")
    print(f"分配给: {request['assigned_to'] or '未分配'}")
    print(f"相似度分数: {request['similarity_score']:.3f}")
    print(f"\n用户问题:\n{request['user_message']}")
    
    if request['manual_reply']:
        print(f"\n人工回复:\n{request['manual_reply']}")
        print(f"回复时间: {request['reply_sent_at']}")
    
    if request['notes']:
        print(f"\n备注 ({len(request['notes'])}条):")
        for note in request['notes']:
            note_time = datetime.fromisoformat(note['created_at']).strftime('%Y-%m-%d %H:%M')
            print(f"  [{note_time}] {note['author']}: {note['content']}")

def assign_request(manager: ManualReplyManager, request_id: str, assigned_to: str):
    """分配请求"""
    if manager.assign_request(request_id, assigned_to):
        print(f"请求 {request_id[:8]}... 已分配给 {assigned_to}")
    else:
        print(f"分配失败，请检查请求ID和状态")

def add_reply(manager: ManualReplyManager, request_id: str, reply: str, replied_by: str):
    """添加回复"""
    if manager.add_reply(request_id, reply, replied_by):
        print(f"回复已添加到请求 {request_id[:8]}...")
    else:
        print(f"添加回复失败，请检查请求ID和状态")

def add_note(manager: ManualReplyManager, request_id: str, note: str, author: str):
    """添加备注"""
    if manager.add_note(request_id, note, author):
        print(f"备注已添加到请求 {request_id[:8]}...")
    else:
        print(f"添加备注失败，请检查请求ID")

def cancel_request(manager: ManualReplyManager, request_id: str, reason: str):
    """取消请求"""
    if manager.cancel_request(request_id, reason):
        print(f"请求 {request_id[:8]}... 已取消")
    else:
        print(f"取消失败，请检查请求ID和状态")

def cleanup_old_requests(manager: ManualReplyManager, days: int):
    """清理旧请求"""
    cleaned_count = manager.cleanup_old_requests(days)
    print(f"已清理 {cleaned_count} 个超过 {days} 天的旧请求")

def interactive_mode(manager: ManualReplyManager):
    """交互模式"""
    print("\n=== 人工回复管理工具 ===")
    print("输入 'help' 查看可用命令")
    
    while True:
        try:
            command = input("\n> ").strip().split()
            
            if not command:
                continue
            
            cmd = command[0].lower()
            
            if cmd == 'help':
                print("""
可用命令:
  list                    - 显示待处理请求
  stats                   - 显示统计信息
  show <request_id>       - 显示请求详情
  assign <request_id> <person> - 分配请求
  reply <request_id> <reply> - 添加回复
  note <request_id> <note> - 添加备注
  cancel <request_id> <reason> - 取消请求
  cleanup <days>          - 清理旧请求
  quit                    - 退出
""")
            
            elif cmd == 'list':
                show_pending_requests(manager)
            
            elif cmd == 'stats':
                show_statistics(manager)
            
            elif cmd == 'show' and len(command) >= 2:
                show_request_details(manager, command[1])
            
            elif cmd == 'assign' and len(command) >= 3:
                assign_request(manager, command[1], command[2])
            
            elif cmd == 'reply' and len(command) >= 3:
                reply_text = ' '.join(command[2:])
                replied_by = input("回复人员姓名: ").strip() or "admin"
                add_reply(manager, command[1], reply_text, replied_by)
            
            elif cmd == 'note' and len(command) >= 3:
                note_text = ' '.join(command[2:])
                author = input("备注作者: ").strip() or "admin"
                add_note(manager, command[1], note_text, author)
            
            elif cmd == 'cancel' and len(command) >= 3:
                reason = ' '.join(command[2:])
                cancel_request(manager, command[1], reason)
            
            elif cmd == 'cleanup' and len(command) >= 2:
                try:
                    days = int(command[1])
                    cleanup_old_requests(manager, days)
                except ValueError:
                    print("请输入有效的天数")
            
            elif cmd == 'quit':
                print("再见！")
                break
            
            else:
                print("未知命令，输入 'help' 查看可用命令")
        
        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"错误: {e}")

if __name__ == "__main__":
    try:
        # 初始化管理器
        manual_replies_file = Config.PROJECT_ROOT / 'knowledge/data/manual_replies.json'
        manager = ManualReplyManager(manual_replies_file)
        
        # 检查命令行参数
        if len(sys.argv) > 1:
            cmd = sys.argv[1].lower()
            
            if cmd == 'list':
                show_pending_requests(manager)
            elif cmd == 'stats':
                show_statistics(manager)
            elif cmd == 'cleanup' and len(sys.argv) > 2:
                days = int(sys.argv[2])
                cleanup_old_requests(manager, days)
            else:
                print(f"未知命令: {cmd}")
                print("可用命令: list, stats, cleanup <days>")
        else:
            # 进入交互模式
            interactive_mode(manager)
    
    except Exception as e:
        print(f"程序出错: {e}")
        import traceback
        traceback.print_exc()