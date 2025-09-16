#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据迁移脚本
从现有系统迁移数据到MVP版本
"""

import os
import sys
import json
import sqlite3
from pathlib import Path
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from knowledge.kb_manager import KnowledgeBaseManager
from bot.config import Config

def migrate_from_sqlite(sqlite_path: str, output_json: str = None):
    """从SQLite数据库迁移知识库数据"""
    if not Path(sqlite_path).exists():
        print(f"❌ SQLite文件不存在: {sqlite_path}")
        return False
    
    if not output_json:
        output_json = str(Config.KNOWLEDGE_FILE)
    
    try:
        conn = sqlite3.connect(sqlite_path)
        cursor = conn.cursor()
        
        # 查询所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"📋 发现数据表: {[table[0] for table in tables]}")
        
        documents = []
        
        # 尝试从常见的表结构中提取数据
        possible_queries = [
            "SELECT id, title, content, keywords FROM documents",
            "SELECT id, name as title, content, tags as keywords FROM knowledge_base",
            "SELECT id, question as title, answer as content, '' as keywords FROM qa_pairs",
            "SELECT rowid as id, title, content, '' as keywords FROM documents"
        ]
        
        for query in possible_queries:
            try:
                cursor.execute(query)
                rows = cursor.fetchall()
                
                if rows:
                    print(f"✅ 使用查询: {query}")
                    print(f"📊 找到 {len(rows)} 条记录")
                    
                    for row in rows:
                        doc_id, title, content, keywords = row
                        
                        # 处理关键词
                        if keywords:
                            if isinstance(keywords, str):
                                keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]
                            else:
                                keyword_list = []
                        else:
                            keyword_list = []
                        
                        document = {
                            "id": f"migrated_{doc_id}",
                            "title": title or "未命名文档",
                            "content": content or "",
                            "keywords": keyword_list,
                            "created_at": datetime.now().isoformat(),
                            "migrated_from": "sqlite",
                            "original_id": str(doc_id)
                        }
                        
                        documents.append(document)
                    
                    break
                    
            except sqlite3.Error as e:
                continue
        
        conn.close()
        
        if not documents:
            print("⚠️ 未找到可迁移的数据")
            return False
        
        # 保存到JSON文件
        output_data = {"documents": documents}
        
        output_path = Path(output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 成功迁移 {len(documents)} 个文档到 {output_json}")
        return True
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        return False

def migrate_from_json_files(source_dir: str, output_json: str = None):
    """从多个JSON文件迁移数据"""
    source_path = Path(source_dir)
    if not source_path.exists():
        print(f"❌ 源目录不存在: {source_dir}")
        return False
    
    if not output_json:
        output_json = str(Config.KNOWLEDGE_FILE)
    
    documents = []
    
    try:
        json_files = list(source_path.glob('*.json'))
        print(f"📁 发现 {len(json_files)} 个JSON文件")
        
        for json_file in json_files:
            print(f"📄 处理文件: {json_file.name}")
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 尝试不同的数据结构
            if isinstance(data, list):
                # 直接是文档列表
                for item in data:
                    if isinstance(item, dict) and 'content' in item:
                        documents.append(normalize_document(item, json_file.stem))
            
            elif isinstance(data, dict):
                if 'documents' in data:
                    # 标准格式
                    for doc in data['documents']:
                        documents.append(normalize_document(doc, json_file.stem))
                
                elif 'data' in data:
                    # 其他格式
                    for item in data['data']:
                        if isinstance(item, dict):
                            documents.append(normalize_document(item, json_file.stem))
                
                else:
                    # 单个文档
                    if 'content' in data:
                        documents.append(normalize_document(data, json_file.stem))
        
        if not documents:
            print("⚠️ 未找到可迁移的文档")
            return False
        
        # 保存合并后的数据
        output_data = {"documents": documents}
        
        output_path = Path(output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 成功迁移 {len(documents)} 个文档到 {output_json}")
        return True
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        return False

def normalize_document(doc_data: dict, source: str) -> dict:
    """标准化文档格式"""
    # 生成ID
    doc_id = doc_data.get('id') or doc_data.get('_id') or f"migrated_{hash(str(doc_data))}"
    
    # 获取标题
    title = (
        doc_data.get('title') or 
        doc_data.get('name') or 
        doc_data.get('question') or 
        doc_data.get('subject') or 
        "未命名文档"
    )
    
    # 获取内容
    content = (
        doc_data.get('content') or 
        doc_data.get('text') or 
        doc_data.get('answer') or 
        doc_data.get('description') or 
        ""
    )
    
    # 获取关键词
    keywords = doc_data.get('keywords') or doc_data.get('tags') or []
    if isinstance(keywords, str):
        keywords = [kw.strip() for kw in keywords.split(',') if kw.strip()]
    
    return {
        "id": str(doc_id),
        "title": str(title),
        "content": str(content),
        "keywords": list(keywords),
        "created_at": datetime.now().isoformat(),
        "migrated_from": source,
        "original_data": doc_data
    }

def migrate_conversations(source_file: str, output_json: str = None):
    """迁移对话记录"""
    if not Path(source_file).exists():
        print(f"❌ 源文件不存在: {source_file}")
        return False
    
    if not output_json:
        output_json = str(Config.CONVERSATIONS_FILE)
    
    try:
        with open(source_file, 'r', encoding='utf-8') as f:
            source_data = json.load(f)
        
        conversations = []
        
        # 处理不同的数据格式
        if isinstance(source_data, list):
            for item in source_data:
                if isinstance(item, dict):
                    conversations.append(normalize_conversation(item))
        
        elif isinstance(source_data, dict):
            if 'conversations' in source_data:
                for conv in source_data['conversations']:
                    conversations.append(normalize_conversation(conv))
            else:
                conversations.append(normalize_conversation(source_data))
        
        output_data = {"conversations": conversations}
        
        output_path = Path(output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 成功迁移 {len(conversations)} 个对话记录")
        return True
        
    except Exception as e:
        print(f"❌ 迁移对话记录失败: {e}")
        return False

def normalize_conversation(conv_data: dict) -> dict:
    """标准化对话格式"""
    return {
        "id": conv_data.get('id', f"migrated_{hash(str(conv_data))}"),
        "user_id": str(conv_data.get('user_id', 'unknown')),
        "created_at": conv_data.get('created_at', datetime.now().isoformat()),
        "messages": conv_data.get('messages', []),
        "migrated_from": "legacy_system"
    }

def backup_existing_data():
    """备份现有数据"""
    backup_dir = project_root / "backup" / datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    files_to_backup = [
        Config.KNOWLEDGE_FILE,
        Config.CONVERSATIONS_FILE
    ]
    
    backed_up = 0
    
    for file_path in files_to_backup:
        if file_path.exists():
            backup_file = backup_dir / file_path.name
            backup_file.write_bytes(file_path.read_bytes())
            backed_up += 1
            print(f"📦 备份: {file_path} -> {backup_file}")
    
    if backed_up > 0:
        print(f"✅ 已备份 {backed_up} 个文件到 {backup_dir}")
    else:
        print("ℹ️ 没有需要备份的文件")
    
    return backup_dir

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="数据迁移工具")
    parser.add_argument('command', choices=['sqlite', 'json', 'conversations', 'backup'],
                       help='迁移类型')
    parser.add_argument('--source', required=True, help='源文件或目录路径')
    parser.add_argument('--output', help='输出文件路径')
    parser.add_argument('--backup', action='store_true', help='迁移前备份现有数据')
    
    args = parser.parse_args()
    
    print("🔄 数据迁移工具")
    print("=" * 50)
    
    # 备份现有数据
    if args.backup:
        backup_existing_data()
    
    success = False
    
    if args.command == 'sqlite':
        success = migrate_from_sqlite(args.source, args.output)
    
    elif args.command == 'json':
        success = migrate_from_json_files(args.source, args.output)
    
    elif args.command == 'conversations':
        success = migrate_conversations(args.source, args.output)
    
    elif args.command == 'backup':
        backup_existing_data()
        success = True
    
    if success:
        print("\n🎉 迁移完成！")
        print("\n📋 后续步骤:")
        print("1. 检查迁移后的数据文件")
        print("2. 运行 python scripts/start.py status 检查系统状态")
        print("3. 启动机器人测试功能")
    else:
        print("\n❌ 迁移失败")
        sys.exit(1)

if __name__ == "__main__":
    main()