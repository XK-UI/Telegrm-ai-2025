#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库同步脚本
将json_knowledge_base目录中的文档同步到AI客服系统的knowledge.json中
"""

import json
import os
from pathlib import Path
from datetime import datetime
import hashlib

def load_json_file(file_path):
    """加载JSON文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载文件失败 {file_path}: {e}")
        return None

def save_json_file(file_path, data):
    """保存JSON文件"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存文件失败 {file_path}: {e}")
        return False

def extract_content_preview(content, max_length=200):
    """提取内容预览"""
    if not content:
        return ""
    
    # 移除多余的空白字符
    content = ' '.join(content.split())
    
    if len(content) <= max_length:
        return content
    
    return content[:max_length] + "..."

def convert_uploaded_doc_to_kb_entry(doc_data, doc_id):
    """将上传的文档转换为知识库条目"""
    try:
        # 提取基本信息
        metadata = doc_data.get('metadata', {})
        content = doc_data.get('content', {})
        
        original_filename = metadata.get('original_filename', 'unknown')
        file_content = content.get('original_text', '')
        
        # 生成问题和答案
        question = f"关于{original_filename}的内容"
        answer = extract_content_preview(file_content, 500)
        
        # 提取关键词
        search_fields = doc_data.get('search_fields', {})
        keywords = search_fields.get('filename_keywords', [])
        
        # 创建知识库条目
        kb_entry = {
            "id": f"uploaded_{doc_id}",
            "category": "uploaded_documents",
            "title": original_filename,
            "question": question,
            "answer": answer,
            "keywords": keywords,
            "confidence": 0.8,
            "metadata": {
                "source": "file_upload",
                "original_filename": original_filename,
                "upload_time": metadata.get('upload_time'),
                "file_size": metadata.get('file_size'),
                "doc_id": doc_id
            }
        }
        
        return kb_entry
        
    except Exception as e:
        print(f"转换文档失败 {doc_id}: {e}")
        return None

def sync_knowledge_base():
    """同步知识库"""
    print("开始同步知识库...")
    
    # 路径配置
    json_kb_dir = Path("json_knowledge_base")
    ai_kb_file = Path("telegram_ai_support/data/knowledge.json")
    
    # 检查目录和文件是否存在
    if not json_kb_dir.exists():
        print(f"源目录不存在: {json_kb_dir}")
        return False
    
    if not ai_kb_file.exists():
        print(f"目标知识库文件不存在: {ai_kb_file}")
        return False
    
    # 加载AI客服系统的知识库
    ai_kb_data = load_json_file(ai_kb_file)
    if not ai_kb_data:
        return False
    
    # 确保有uploaded_documents分类
    if "uploaded_documents" not in ai_kb_data.get("categories", {}):
        ai_kb_data.setdefault("categories", {})["uploaded_documents"] = {
            "name": "上传文档",
            "description": "用户上传的文档内容",
            "keywords": ["上传", "文档", "文件", "内容"]
        }
    
    # 获取现有的上传文档条目ID
    existing_uploaded_ids = set()
    for entry in ai_kb_data.get("knowledge_entries", []):
        if entry.get("id", "").startswith("uploaded_"):
            existing_uploaded_ids.add(entry["id"])
    
    # 扫描json_knowledge_base目录中的文档
    new_entries = []
    processed_count = 0
    
    for json_file in json_kb_dir.glob("doc_*.json"):
        doc_data = load_json_file(json_file)
        if not doc_data:
            continue
        
        # 提取文档ID
        doc_id = json_file.stem  # 去掉.json扩展名
        kb_entry_id = f"uploaded_{doc_id}"
        
        # 检查是否已存在
        if kb_entry_id in existing_uploaded_ids:
            print(f"文档已存在，跳过: {doc_id}")
            continue
        
        # 转换为知识库条目
        kb_entry = convert_uploaded_doc_to_kb_entry(doc_data, doc_id)
        if kb_entry:
            new_entries.append(kb_entry)
            processed_count += 1
            print(f"处理文档: {doc_id}")
    
    # 添加新条目到知识库
    if new_entries:
        ai_kb_data.setdefault("knowledge_entries", []).extend(new_entries)
        
        # 更新元数据
        metadata = ai_kb_data.setdefault("metadata", {})
        metadata["total_entries"] = len(ai_kb_data["knowledge_entries"])
        metadata["last_sync"] = datetime.now().isoformat()
        
        # 保存更新后的知识库
        if save_json_file(ai_kb_file, ai_kb_data):
            print(f"同步完成！添加了 {len(new_entries)} 个新条目")
            return True
        else:
            print("保存知识库失败")
            return False
    else:
        print("没有新文档需要同步")
        return True

if __name__ == "__main__":
    success = sync_knowledge_base()
    if success:
        print("知识库同步成功！")
    else:
        print("知识库同步失败！")