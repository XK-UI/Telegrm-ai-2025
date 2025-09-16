#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库管理器
基于JSON文件的文档存储和检索
"""

import json
import logging
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from knowledge.text_matcher import TextMatcher
from bot.config import Config

class KnowledgeBaseManager:
    """知识库管理器"""
    
    def __init__(self, knowledge_file: Path):
        self.knowledge_file = Path(knowledge_file)
        self.text_matcher = TextMatcher()
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """确保知识库文件存在"""
        if not self.knowledge_file.exists():
            self.knowledge_file.parent.mkdir(parents=True, exist_ok=True)
            self._save_data({"documents": []})
    
    def _load_data(self) -> Dict:
        """加载知识库数据"""
        try:
            with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"documents": []}
    
    def _save_data(self, data: Dict):
        """保存知识库数据"""
        with open(self.knowledge_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_document(self, title: str, content: str, keywords: List[str] = None) -> str:
        """添加文档到知识库"""
        data = self._load_data()
        
        doc_id = str(uuid.uuid4())
        document = {
            "id": doc_id,
            "title": title,
            "content": content,
            "keywords": keywords or [],
            "created_at": datetime.now().isoformat()
        }
        
        data["documents"].append(document)
        self._save_data(data)
        
        return doc_id
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """根据ID获取文档"""
        data = self._load_data()
        for doc in data["documents"]:
            if doc["id"] == doc_id:
                return doc
        return None
    
    def update_document(self, doc_id: str, title: str = None, content: str = None, keywords: List[str] = None) -> bool:
        """更新文档"""
        data = self._load_data()
        
        for doc in data["documents"]:
            if doc["id"] == doc_id:
                if title is not None:
                    doc["title"] = title
                if content is not None:
                    doc["content"] = content
                if keywords is not None:
                    doc["keywords"] = keywords
                doc["updated_at"] = datetime.now().isoformat()
                
                self._save_data(data)
                return True
        
        return False
    
    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        data = self._load_data()
        original_count = len(data["documents"])
        
        data["documents"] = [doc for doc in data["documents"] if doc["id"] != doc_id]
        
        if len(data["documents"]) < original_count:
            self._save_data(data)
            return True
        
        return False
    
    def search_documents(self, query: str, threshold: float = None) -> List[Tuple[Dict, float]]:
        """搜索相关文档"""
        if threshold is None:
            threshold = Config.SIMILARITY_THRESHOLD
        data = self._load_data()
        results = []
        
        for doc in data["documents"]:
            # 兼容不同的字段名称
            title = doc.get("title") or doc.get("question", "")
            content = doc.get("content") or doc.get("answer", "")
            
            # 计算与标题的相似度
            title_similarity = self.text_matcher.calculate_similarity(query, title)
            
            # 计算与内容的相似度
            content_similarity = self.text_matcher.calculate_similarity(query, content)
            
            # 计算与关键词的相似度
            keyword_similarity = 0.0
            if doc["keywords"]:
                keyword_text = " ".join(doc["keywords"])
                keyword_similarity = self.text_matcher.calculate_similarity(query, keyword_text)
            
            # 综合相似度（标题权重更高）
            overall_similarity = max(
                title_similarity * 1.2,  # 标题权重
                content_similarity,
                keyword_similarity * 1.1  # 关键词权重
            )
            
            if overall_similarity >= threshold:
                results.append((doc, overall_similarity))
        
        # 按相似度降序排序
        results.sort(key=lambda x: x[1], reverse=True)
        return results
    
    def get_best_match(self, query: str, threshold: float = None) -> Optional[Tuple[Dict, float]]:
        """获取最佳匹配文档"""
        if threshold is None:
            threshold = Config.SIMILARITY_THRESHOLD
        results = self.search_documents(query, threshold)
        return results[0] if results else None
    
    def get_all_documents(self) -> List[Dict]:
        """获取所有文档"""
        data = self._load_data()
        return data["documents"]
    
    def get_document_count(self) -> int:
        """获取文档总数"""
        data = self._load_data()
        return len(data["documents"])
    
    def import_documents(self, documents: List[Dict]) -> int:
        """批量导入文档"""
        data = self._load_data()
        imported_count = 0
        
        for doc_data in documents:
            if "title" in doc_data and "content" in doc_data:
                doc_id = str(uuid.uuid4())
                document = {
                    "id": doc_id,
                    "title": doc_data["title"],
                    "content": doc_data["content"],
                    "keywords": doc_data.get("keywords", []),
                    "created_at": datetime.now().isoformat()
                }
                data["documents"].append(document)
                imported_count += 1
        
        if imported_count > 0:
            self._save_data(data)
        
        return imported_count
    
    def export_documents(self) -> List[Dict]:
        """导出所有文档"""
        return self.get_all_documents()
    
    def clear_all_documents(self) -> int:
        """清空所有文档"""
        data = self._load_data()
        count = len(data["documents"])
        data["documents"] = []
        self._save_data(data)
        return count