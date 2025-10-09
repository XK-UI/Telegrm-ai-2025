#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

def check_confidence_values():
    """检查知识库条目的confidence值"""
    try:
        with open('telegram_ai_support/data/unified_knowledge_base.json', 'r', encoding='utf-8') as f:
            kb = json.load(f)
        
        print(f"知识库类型: {type(kb)}")
        
        # 根据check_kb_content.py的输出，知识库是一个字典，键为'product_001', 'faq_001'等
        if isinstance(kb, dict):
            entries = list(kb.values())
        else:
            entries = kb
            
        print(f"条目数: {len(entries)}")
        
        # 检查前10个条目的confidence值
        print("\n前10个条目的confidence值:")
        for i, entry in enumerate(entries[:10]):
            if isinstance(entry, dict):
                confidence = entry.get('confidence', '未设置')
                title = entry.get('title', entry.get('question', '无标题'))
                print(f"{i+1}. 标题: {title}")
                print(f"   Confidence: {confidence}")
                print()
        
        # 统计confidence值分布
        confidence_values = []
        for entry in entries:
            if isinstance(entry, dict):
                conf = entry.get('confidence')
                if conf is not None:
                    confidence_values.append(conf)
        
        if confidence_values:
            print(f"\nConfidence值统计:")
            print(f"最小值: {min(confidence_values)}")
            print(f"最大值: {max(confidence_values)}")
            print(f"平均值: {sum(confidence_values)/len(confidence_values):.3f}")
            print(f"有confidence值的条目数: {len(confidence_values)}")
        else:
            print("\n❌ 没有找到任何confidence值！")
            
    except Exception as e:
        print(f"❌ 检查失败: {e}")

if __name__ == "__main__":
    check_confidence_values()