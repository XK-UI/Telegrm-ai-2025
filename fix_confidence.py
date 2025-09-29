#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import shutil
from datetime import datetime

def fix_confidence_values():
    """为知识库条目添加默认的confidence值"""
    kb_file = 'telegram_ai_support/data/unified_knowledge_base.json'
    backup_file = f'telegram_ai_support/data/unified_knowledge_base_backup_{int(datetime.now().timestamp())}.json'
    
    try:
        # 备份原文件
        shutil.copy2(kb_file, backup_file)
        print(f"✅ 已备份原文件到: {backup_file}")
        
        # 读取知识库
        with open(kb_file, 'r', encoding='utf-8') as f:
            kb = json.load(f)
        
        if isinstance(kb, dict):
            entries = kb.get('knowledge_entries', [])
        else:
            entries = kb
            
        print(f"处理 {len(entries)} 个条目...")
        
        # 为每个条目添加confidence值
        updated_count = 0
        for entry in entries:
            if isinstance(entry, dict):
                if 'confidence' not in entry or entry.get('confidence') is None:
                    entry['confidence'] = 1.0  # 设置默认confidence为1.0
                    updated_count += 1
        
        # 保存修复后的文件
        with open(kb_file, 'w', encoding='utf-8') as f:
            json.dump(kb, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 已为 {updated_count} 个条目添加confidence值")
        print(f"✅ 知识库文件已更新: {kb_file}")
        
        # 验证修复结果
        print("\n验证修复结果:")
        with open(kb_file, 'r', encoding='utf-8') as f:
            kb_fixed = json.load(f)
        
        if isinstance(kb_fixed, dict):
            entries_fixed = kb_fixed.get('knowledge_entries', [])
        else:
            entries_fixed = kb_fixed
            
        confidence_values = []
        for entry in entries_fixed[:5]:  # 检查前5个条目
            if isinstance(entry, dict):
                conf = entry.get('confidence', 'N/A')
                title = entry.get('title', entry.get('question', '无标题'))
                print(f"- {title}: confidence = {conf}")
                if isinstance(conf, (int, float)):
                    confidence_values.append(conf)
        
        if confidence_values:
            print(f"\n✅ 修复成功！平均confidence值: {sum(confidence_values)/len(confidence_values):.3f}")
        else:
            print("\n❌ 修复可能失败，请检查文件")
            
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        # 如果出错，尝试恢复备份
        try:
            shutil.copy2(backup_file, kb_file)
            print(f"已恢复备份文件")
        except:
            pass

if __name__ == "__main__":
    fix_confidence_values()