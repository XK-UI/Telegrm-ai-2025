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
            if ext in ['.txt', '.md']:
                return self._parse_txt(file_path)
            elif ext == '.docx':
                return self._parse_docx(file_path)
            elif ext == '.pdf':
                return self._parse_pdf(file_path)
            elif ext == '.json':
                return self._parse_json(file_path)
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
    
    def _parse_json(self, file_path: str) -> str:
        """解析JSON文件"""
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    json_data = json.load(f)
                    # 将JSON数据转换为格式化的字符串
                    return json.dumps(json_data, ensure_ascii=False, indent=2)
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
        
        # 如果JSON解析失败，尝试作为普通文本读取
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        except Exception as e:
            raise Exception(f"无法读取JSON文件: {str(e)}")
    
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
        
        # 检测内容类型
        content_type = self._detect_content_type(content)
        
        # 创建内容部分
        content_section = {
            "raw_text": content,
            "text_length": len(content),
            "line_count": len(content.split('\n')),
            "word_count": len(content.split()),
            "character_count": len(content.replace(' ', '').replace('\n', ''))
        }
        
        # 提取FAQ条目（如果是FAQ类型）
        entries = []
        if content_type == "faq":
            entries = self.extract_faq_entries(content)
            content_section["entries"] = entries
            content_section["entries_count"] = len(entries)
        else:
            # 对于非FAQ类型，我们可以尝试简单地按行或段落分割为条目
            # 这里我们假设每行或每段是一个条目
            raw_entries = []
            current_paragraph = ""
            
            for line in content.split('\n'):
                line = line.strip()
                if line:
                    current_paragraph += line + '\n'
                elif current_paragraph:
                    raw_entries.append(current_paragraph.strip())
                    current_paragraph = ""
            
            # 保存最后一个段落
            if current_paragraph:
                raw_entries.append(current_paragraph.strip())
            
            # 将段落转换为条目
            for idx, paragraph in enumerate(raw_entries[:50]):  # 限制最多50个条目
                entries.append({
                    'entry_id': str(uuid.uuid4())[:8],
                    'content': paragraph,
                    'review_status': '未审核'
                })
            
            content_section["entries"] = entries
            content_section["entries_count"] = len(entries)
        
        # 创建JSON文档结构
        json_document = {
            "document_id": doc_id,
            "metadata": metadata,
            "content": content_section,
            "classification": {
                "category": category,
                "tags": tags or [],
                "language": self._detect_language(content),
                "content_type": content_type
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
            },
            "entries_count": len(entries)  # 在根级别也保存条目数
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
    
    def extract_faq_entries(self, content: str) -> List[Dict[str, Any]]:
        """从FAQ类型文档中提取问答对条目"""
        entries = []
        lines = content.split('\n')
        
        current_question = ""
        current_answer = ""
        collecting_answer = False
        
        # 尝试识别问答对格式
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # 检查是否是问题行
            if line.startswith('问:') or line.startswith('Q:') or line.lower().startswith('q:'):
                # 如果已经有收集的问答对，先保存
                if current_question and current_answer:
                    entries.append({
                        'entry_id': str(uuid.uuid4())[:8],
                        'question': current_question,
                        'answer': current_answer.strip(),
                        'review_status': '未审核'
                    })
                    current_answer = ""
                
                # 开始新的问答对
                current_question = line[2:].strip()
                collecting_answer = True
            elif line.startswith('答:') or line.startswith('A:') or line.lower().startswith('a:'):
                # 如果直接以答:开头，说明前面的问题可能没有正确识别
                if not current_question:
                    current_question = "未识别问题"
                current_answer += line[2:].strip() + '\n'
                collecting_answer = True
            elif collecting_answer:
                # 收集答案的后续行
                current_answer += line + '\n'
        
        # 保存最后一个问答对
        if current_question and current_answer:
            entries.append({
                'entry_id': str(uuid.uuid4())[:8],
                'question': current_question,
                'answer': current_answer.strip(),
                'review_status': '未审核'
            })
        
        return entries
    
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
        """获取文档摘要信息，兼容新旧格式"""
        # 兼容新旧格式的文档ID
        doc_id = json_document.get('document_id') or json_document.get('id', 'unknown')
        
        # 兼容新旧格式的元数据
        if 'metadata' in json_document:
            # 新格式
            metadata = json_document['metadata']
            filename = metadata.get('original_filename', 'unknown')
            file_size = metadata.get('file_size_readable', 'unknown')
            upload_date = metadata.get('upload_date', 'unknown')
        else:
            # 旧格式
            filename = json_document.get('filename', 'unknown')
            file_size = 'unknown'
            upload_date = json_document.get('created_at', 'unknown')
        
        # 兼容新旧格式的分类信息
        if 'classification' in json_document:
            # 新格式
            classification = json_document['classification']
            category = classification.get('category', 'unknown')
            content_type = classification.get('content_type', 'unknown')
            language = classification.get('language', 'unknown')
        else:
            # 旧格式
            category = json_document.get('category', 'unknown')
            content_type = 'document'
            language = 'unknown'
        
        # 兼容新旧格式的内容信息
        if 'content' in json_document and isinstance(json_document['content'], dict):
            # 新格式
            content = json_document['content']
            text_length = content.get('text_length', 0)
        else:
            # 旧格式
            content_text = json_document.get('content', '')
            if isinstance(content_text, str):
                text_length = len(content_text)
            else:
                text_length = 0
        
        # 获取条目的数量 - 尝试从不同的字段中获取
        entries_count = 0
        if 'entries_count' in json_document:
            entries_count = json_document['entries_count']
        elif 'content' in json_document and isinstance(json_document['content'], dict):
            if 'entries_count' in json_document['content']:
                entries_count = json_document['content']['entries_count']
            # 如果没有明确的条目数，可以基于文本行数估算
            elif 'line_count' in json_document['content']:
                entries_count = max(1, json_document['content']['line_count'] // 10)  # 每10行估算为一个条目
        
        # 获取摘要内容
        summary = ""
        if 'content' in json_document and isinstance(json_document['content'], dict):
            if 'content_preview' in json_document['content']:
                summary = json_document['content']['content_preview']
            elif 'raw_text' in json_document['content']:
                summary = json_document['content']['raw_text'][:200] + "..." if len(json_document['content']['raw_text']) > 200 else json_document['content']['raw_text']
        elif 'content' in json_document and isinstance(json_document['content'], str):
            summary = json_document['content'][:200] + "..." if len(json_document['content']) > 200 else json_document['content']
        
        # 检查审核状态
        review_status = "未审核"
        if 'review_status' in json_document:
            review_status = json_document['review_status']
        elif 'content' in json_document and isinstance(json_document['content'], dict):
            if 'review_status' in json_document['content']:
                review_status = json_document['content']['review_status']
        
        return {
            "document_id": doc_id,
            "filename": filename,
            "original_filename": filename,  # 确保original_filename存在
            "file_size": file_size,
            "upload_date": upload_date,
            "category": category,
            "content_type": content_type,
            "text_length": text_length,
            "language": language,
            "entries_count": entries_count,  # 添加entries_count属性
            "summary": summary,  # 添加summary属性
            "review_status": review_status  # 添加审核状态
        }
    
    def process_file(self, file_path: str, category: str = "general", tags: List[str] = None) -> Dict[str, Any]:
        """处理文件的简化接口，兼容app.py的调用"""
        original_filename = os.path.basename(file_path)
        return self.process_uploaded_file(file_path, original_filename, category, tags)
    
    def get_documents_list(self) -> List[Dict[str, Any]]:
        """获取所有文档列表"""
        documents = []
        
        if not os.path.exists(self.output_dir):
            return documents
        
        for json_file in os.listdir(self.output_dir):
            if json_file.endswith('.json'):
                file_path = os.path.join(self.output_dir, json_file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        doc = json.load(f)
                    documents.append(self.get_document_summary(doc))
                except Exception as e:
                    print(f"读取文档 {json_file} 失败: {e}")
        
        return documents
    
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """根据文档ID获取完整文档，兼容新旧格式"""
        if not os.path.exists(self.output_dir):
            return None
        
        for json_file in os.listdir(self.output_dir):
            if json_file.endswith('.json'):
                file_path = os.path.join(self.output_dir, json_file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        doc = json.load(f)
                    # 兼容新旧格式的文档ID
                    doc_id = doc.get('document_id') or doc.get('id')
                    if doc_id == document_id:
                        return doc
                except Exception as e:
                    print(f"读取文档 {json_file} 失败: {e}")
        
        return None
    
    def delete_document(self, document_id: str) -> bool:
        """删除指定文档，兼容新旧格式"""
        if not os.path.exists(self.output_dir):
            return False
        
        for json_file in os.listdir(self.output_dir):
            if json_file.endswith('.json'):
                file_path = os.path.join(self.output_dir, json_file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        doc = json.load(f)
                    # 兼容新旧格式的文档ID
                    doc_id = doc.get('document_id') or doc.get('id')
                    if doc_id == document_id:
                        os.remove(file_path)
                        return True
                except Exception as e:
                    print(f"处理文档 {json_file} 失败: {e}")
        
        return False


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