#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os

def check_knowledge_base():
    """检查知识库内容"""
    kb_path = "telegram_ai_support/data/unified_knowledge_base.json"
    
    if not os.path.exists(kb_path):
        print(f"❌ 知识库文件不存在: {kb_path}")
        return
    
    try:
        with open(kb_path, 'r', encoding='utf-8') as f:
            kb = json.load(f)
        
        print(f"✅ 知识库类型: {type(kb)}")
        
        if isinstance(kb, dict):
            print(f"知识库键: {list(kb.keys())[:10]}")
            
            # 如果是字典，可能有不同的结构
            if 'knowledge_entries' in kb:
                entries = kb['knowledge_entries']
                print(f"条目数: {len(entries)}")
            elif 'entries' in kb:
                entries = kb['entries']
                print(f"条目数: {len(entries)}")
            elif 'knowledge' in kb:
                entries = kb['knowledge']
                print(f"条目数: {len(entries)}")
            else:
                # 直接使用字典的值
                entries = list(kb.values())
                print(f"条目数: {len(entries)}")
                
        elif isinstance(kb, list):
            entries = kb
            print(f"条目数: {len(entries)}")
        else:
            print(f"未知的知识库格式: {type(kb)}")
            return
            
        print("\n前5个条目:")
        
        for i in range(min(5, len(entries))):
            try:
                item = entries[i]
                if isinstance(item, dict):
                    title = item.get('title', item.get('question', '无标题'))
                    content = item.get('content', item.get('answer', ''))
                else:
                    title = str(item)[:50]
                    content = str(item)
                    
                print(f"{i+1}. 标题: {title}")
                print(f"   内容预览: {content[:100]}...")
                print("-" * 30)
            except Exception as e:
                print(f"处理第{i+1}个条目时出错: {e}")
            
        # 搜索包含"完整流程"的条目
        print("\n搜索包含'完整流程'的条目:")
        matching_items = []
        
        for item in entries:
            if isinstance(item, dict):
                title = item.get('title', item.get('question', ''))
                content = item.get('content', item.get('answer', ''))
                if '完整流程' in str(title) or '完整流程' in str(content):
                    matching_items.append(item)
            elif isinstance(item, list):
                # 如果是列表，遍历其中的项目
                for subitem in item:
                    if isinstance(subitem, dict):
                        title = subitem.get('title', subitem.get('question', ''))
                        content = subitem.get('content', subitem.get('answer', ''))
                        if '完整流程' in str(title) or '完整流程' in str(content):
                            matching_items.append(subitem)
                            
        print(f"找到 {len(matching_items)} 个匹配条目")
        
        for item in matching_items[:3]:
            if isinstance(item, dict):
                title = item.get('title', item.get('question', '无标题'))
                content = item.get('content', item.get('answer', ''))
                print(f"- 标题: {title}")
                print(f"  内容: {content[:200]}...")
                print()
            
    except Exception as e:
        print(f"❌ 读取知识库失败: {e}")

if __name__ == "__main__":
    check_knowledge_base()