#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JSON知识库处理器
将上传的文件直接转换为JSON格式，保留完整的原始信息
不进行向量化处理，保持数据结构简单直观
"""

import os
import json
import uuid
from datetime import datetime
from docx import Document
import pdfplumber
from typing import Dict, List, Any, Optional
import hashlib

class JSONKnowledgeBaseProcessor:
    """JSON格式知识库处理器"""
    
    def __init__(self, output_dir: str = "json_knowledge_base"):
        """
        初始化JSON知识库处理器
        
        Args:
            output_dir: JSON文件输出目录
        """
        self.output_dir = output_dir
        self.ensure_output_directory()
    
    def ensure_output_directory(self):
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_document_id(self, filename: str, content: str) -> str:
        """生成文档唯一ID"""
        # 使用文件名和内容的哈希值生成唯一ID
        content_hash = hashlib.md5(f"{filename}{content}".encode('utf-8')).hexdigest()[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"doc_{timestamp}_{content_hash}"
    
    def parse_file_content(self, file_path: str) -> str:
        """解析文件内容"""
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        try:
            if ext == '.txt':
                return self._parse_txt(file_path)
            elif ext == '.docx':
                return self._parse_docx(file_path)
            elif ext == '.pdf':
                return self._parse_pdf(file_path)
            else:
                raise ValueError(f"不支持的文件类型: {ext}")
        except Exception as e:
            raise Exception(f"解析文件 {file_path} 时出错: {str(e)}")
    
    def _parse_txt(self, file_path: str) -> str:
        """解析TXT文件"""
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        # 如果所有编码都失败，使用utf-8并忽略错误
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
    
    def _parse_docx(self, file_path: str) -> str:
        """解析DOCX文件"""
        doc = Document(file_path)
        full_text = []
        
        # 提取段落文本
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text)
        
        # 提取表格文本
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    full_text.append(' | '.join(row_text))
        
        return '\n'.join(full_text)
    
    def _parse_pdf(self, file_path: str) -> str:
        """解析PDF文件"""
        full_text = []
        
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text and text.strip():
                    # 添加页码信息
                    full_text.append(f"[第{page_num}页]\n{text}")
        
        return '\n\n'.join(full_text)
    
    def extract_metadata(self, file_path: str, original_filename: str) -> Dict[str, Any]:
        """提取文件元数据"""
        file_stats = os.stat(file_path)
        _, ext = os.path.splitext(original_filename)
        
        return {
            "original_filename": original_filename,
            "file_extension": ext.lower(),
            "file_size_bytes": file_stats.st_size,
            "file_size_readable": self._format_file_size(file_stats.st_size),
            "upload_timestamp": datetime.now().isoformat(),
            "upload_date": datetime.now().strftime("%Y-%m-%d"),
            "upload_time": datetime.now().strftime("%H:%M:%S"),
            "file_modified_time": datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
            "processing_version": "1.0",
            "processor": "JSONKnowledgeBaseProcessor"
        }
    
    def _format_file_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
    
    def create_json_document(self, file_path: str, original_filename: str, 
                           category: str = "general", tags: List[str] = None) -> Dict[str, Any]:
        """创建JSON格式的文档"""
        # 解析文件内容
        content = self.parse_file_content(file_path)
        
        # 提取元数据
        metadata = self.extract_metadata(file_path, original_filename)
        
        # 生成文档ID
        doc_id = self.generate_document_id(original_filename, content)
        
        # 创建JSON文档结构
        json_document = {
            "document_id": doc_id,
            "metadata": metadata,
            "content": {
                "raw_text": content,
                "text_length": len(content),
                "line_count": len(content.split('\n')),
                "word_count": len(content.split()),
                "character_count": len(content.replace(' ', '').replace('\n', ''))
            },
            "classification": {
                "category": category,
                "tags": tags or [],
                "language": self._detect_language(content),
                "content_type": self._detect_content_type(content)
            },
            "processing_info": {
                "processed_at": datetime.now().isoformat(),
                "processing_method": "direct_json_conversion",
                "vectorization": False,
                "chunking": False,
                "original_format_preserved": True
            },
            "search_fields": {
                "filename_keywords": self._extract_filename_keywords(original_filename),
                "content_preview": content[:200] + "..." if len(content) > 200 else content,
                "first_lines": content.split('\n')[:5] if content else []
            }
        }
        
        return json_document
    
    def _detect_language(self, content: str) -> str:
        """简单的语言检测"""
        chinese_chars = len([c for c in content if '\u4e00' <= c <= '\u9fff'])
        english_chars = len([c for c in content if c.isalpha() and ord(c) < 128])
        
        if chinese_chars > english_chars:
            return "chinese"
        elif english_chars > 0:
            return "english"
        else:
            return "unknown"
    
    def _detect_content_type(self, content: str) -> str:
        """检测内容类型"""
        content_lower = content.lower()
        
        if any(keyword in content_lower for keyword in ['问:', '答:', 'q:', 'a:', 'faq', '常见问题']):
            return "faq"
        elif any(keyword in content_lower for keyword in ['步骤', '操作', '流程', '教程', 'tutorial']):
            return "tutorial"
        elif any(keyword in content_lower for keyword in ['政策', '规定', '制度', 'policy']):
            return "policy"
        elif any(keyword in content_lower for keyword in ['产品', '功能', '特性', 'product']):
            return "product_info"
        else:
            return "general"
    
    def _extract_filename_keywords(self, filename: str) -> List[str]:
        """从文件名提取关键词"""
        # 移除扩展名
        name_without_ext = os.path.splitext(filename)[0]
        
        # 分割关键词
        keywords = []
        
        # 按常见分隔符分割
        for separator in ['_', '-', ' ', '.', '（', '）', '(', ')']:
            name_without_ext = name_without_ext.replace(separator, '|')
        
        parts = [part.strip() for part in name_without_ext.split('|') if part.strip()]
        keywords.extend(parts)
        
        return list(set(keywords))  # 去重
    
    def save_json_document(self, json_document: Dict[str, Any], 
                          custom_filename: str = None) -> str:
        """保存JSON文档到文件"""
        if custom_filename:
            filename = custom_filename
        else:
            doc_id = json_document['document_id']
            filename = f"{doc_id}.json"
        
        file_path = os.path.join(self.output_dir, filename)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(json_document, f, ensure_ascii=False, indent=2)
        
        return file_path
    
    def process_uploaded_file(self, file_path: str, original_filename: str, 
                            category: str = "general", tags: List[str] = None,
                            save_to_file: bool = True) -> Dict[str, Any]:
        """处理上传的文件并转换为JSON格式"""
        try:
            # 创建JSON文档
            json_document = self.create_json_document(
                file_path, original_filename, category, tags
            )
            
            # 保存到文件（如果需要）
            if save_to_file:
                saved_path = self.save_json_document(json_document)
                json_document['saved_path'] = saved_path
            
            return {
                "success": True,
                "document": json_document,
                "message": f"文件 {original_filename} 已成功转换为JSON格式"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"处理文件 {original_filename} 时出错: {str(e)}"
            }
    
    def batch_process_files(self, file_list: List[Dict[str, str]], 
                          default_category: str = "general") -> Dict[str, Any]:
        """批量处理文件"""
        results = {
            "success_count": 0,
            "error_count": 0,
            "processed_files": [],
            "errors": []
        }
        
        for file_info in file_list:
            file_path = file_info['file_path']
            original_filename = file_info['original_filename']
            category = file_info.get('category', default_category)
            tags = file_info.get('tags', [])
            
            result = self.process_uploaded_file(
                file_path, original_filename, category, tags
            )
            
            if result['success']:
                results['success_count'] += 1
                results['processed_files'].append({
                    'filename': original_filename,
                    'document_id': result['document']['document_id'],
                    'saved_path': result['document'].get('saved_path')
                })
            else:
                results['error_count'] += 1
                results['errors'].append({
                    'filename': original_filename,
                    'error': result['error']
                })
        
        return results
    
    def get_document_summary(self, json_document: Dict[str, Any]) -> Dict[str, Any]:
        """获取文档摘要信息"""
        return {
            "document_id": json_document['document_id'],
            "filename": json_document['metadata']['original_filename'],
            "file_size": json_document['metadata']['file_size_readable'],
            "upload_date": json_document['metadata']['upload_date'],
            "category": json_document['classification']['category'],
            "content_type": json_document['classification']['content_type'],
            "text_length": json_document['content']['text_length'],
            "language": json_document['classification']['language']
        }


def test_json_processor():
    """测试JSON处理器"""
    processor = JSONKnowledgeBaseProcessor()
    
    # 创建测试文件
    test_content = """这是一个测试文档。
    
问：如何使用JSON知识库？
答：直接上传文件，系统会自动转换为JSON格式，保留完整的原始信息。

问：支持哪些文件格式？
答：支持TXT、DOCX和PDF格式的文件。

特点：
1. 保留原始格式
2. 不进行向量化处理
3. 包含完整元数据
4. 支持批量处理
"""
    
    test_file_path = "test_document.txt"
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    try:
        # 处理测试文件
        result = processor.process_uploaded_file(
            test_file_path, 
            "测试文档.txt", 
            category="test", 
            tags=["测试", "示例"]
        )
        
        if result['success']:
            print("✅ JSON处理器测试成功")
            print(f"文档ID: {result['document']['document_id']}")
            print(f"文件大小: {result['document']['metadata']['file_size_readable']}")
            print(f"内容类型: {result['document']['classification']['content_type']}")
            print(f"语言: {result['document']['classification']['language']}")
            
            # 显示摘要
            summary = processor.get_document_summary(result['document'])
            print("\n文档摘要:")
            for key, value in summary.items():
                print(f"  {key}: {value}")
        else:
            print(f"❌ 测试失败: {result['error']}")
    
    finally:
        # 清理测试文件
        if os.path.exists(test_file_path):
            os.remove(test_file_path)


if __name__ == "__main__":
    test_json_processor()