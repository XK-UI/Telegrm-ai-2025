import json
import os
from typing import List, Dict, Optional, Tuple
from difflib import SequenceMatcher
import re
from datetime import datetime
from pathlib import Path

class EnhancedKnowledgeBaseManager:
    """增强的知识库管理器 - 支持JSON格式知识库和人工转接"""
    
    def __init__(self, kb_directories = None):
        if kb_directories is None:
            # 只使用一个主知识库目录，文件上传组件直接保存到这里
            kb_directories = [
                "json_knowledge_base"
            ]
        elif isinstance(kb_directories, str):
            # 如果传入的是字符串，转换为列表
            kb_directories = [kb_directories]
        self.kb_directories = kb_directories
        print(f"构造函数中，准备加载知识库，目录: {self.kb_directories}")
        self.knowledge_base = self._load_all_knowledge_bases()
        print(f"构造函数完成，加载了 {len(self.knowledge_base)} 个文档")
        
        # 配置参数 - 使用更低的阈值提高匹配率
        self.similarity_threshold = 0.15  # 知识库匹配阈值（降低以提高匹配率）
        self.handover_threshold = 0.1     # 人工转接阈值（降低以减少转人工）
        
    def _load_all_knowledge_bases(self) -> List[Dict]:
        """加载所有知识库文件"""
        print(f"开始加载知识库，目录列表: {self.kb_directories}")
        all_documents = []
        
        for kb_dir in self.kb_directories:
            # 处理相对路径和绝对路径
            if Path(kb_dir).is_absolute():
                kb_path = Path(kb_dir)
            else:
                # 相对于当前工作目录或enhanced_kb_manager.py所在目录的路径
                current_dir = Path.cwd()
                kb_path_from_cwd = current_dir / kb_dir
                
                # 如果当前工作目录下存在，使用当前工作目录
                if kb_path_from_cwd.exists():
                    kb_path = kb_path_from_cwd
                else:
                    # 否则使用enhanced_kb_manager.py所在目录
                    script_dir = Path(__file__).parent
                    kb_path = script_dir / kb_dir
            
            print(f"检查知识库目录: {kb_path}")
            print(f"目录存在: {kb_path.exists()}")
            if kb_path.exists():
                for json_file in kb_path.glob("*.json"):
                    print(f"找到JSON文件: {json_file.name}")
                    try:
                        with open(json_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        print(f"正在处理文件: {json_file.name}")
                        print(f"文件结构键: {list(data.keys())}")
                        
                        documents_added = 0
                        
                        # 处理不同格式的JSON文件
                        if 'documents' in data:
                            # 新格式：包含多个文档
                            print(f"处理新格式，包含 {len(data['documents'])} 个文档")
                            for doc in data['documents']:
                                doc['source_file'] = str(json_file)
                                all_documents.append(doc)
                                documents_added += 1
                        elif 'content' in data and 'raw_text' in data['content']:
                            # 复杂格式：包含元数据的文档
                            print("处理复杂格式 (content.raw_text)")
                            doc = {
                                'id': data.get('document_id', str(json_file.name)),
                                'content': data['content']['raw_text'],
                                'source_file': str(json_file),
                                'metadata': data.get('metadata', {}),
                                'tags': data.get('classification', {}).get('tags', [])
                            }
                            all_documents.append(doc)
                            documents_added += 1
                        elif 'content' in data:
                            # 检查content是字符串还是字典
                            if isinstance(data['content'], str):
                                # 字符串格式的content，可能包含问答对
                                content = data['content']
                                if '问：' in content and '答：' in content:
                                    # 解析问答对格式
                                    print("处理问答对格式")
                                    parts = content.split('问：')
                                    for part in parts[1:]:  # 跳过第一个空部分
                                        if '答：' in part:
                                            q_and_a = part.split('答：', 1)
                                            if len(q_and_a) == 2:
                                                question = q_and_a[0].strip()
                                                # 取到下一个问题前或内容结束
                                                answer_part = q_and_a[1]
                                                next_q_pos = answer_part.find('\n\n问：')
                                                if next_q_pos != -1:
                                                    answer = answer_part[:next_q_pos].strip()
                                                else:
                                                    answer = answer_part.strip()
                                                
                                                doc = {
                                                    'id': f"{data.get('id', str(json_file.name))}_{len(all_documents)}",
                                                    'title': f"{data.get('title', '知识库')}: {question}",
                                                    'question': question,
                                                    'content': answer,
                                                    'source_file': str(json_file),
                                                    'metadata': data.get('metadata', {}),
                                                    'category': data.get('category', ''),
                                                    'tags': data.get('tags', [])
                                                }
                                                all_documents.append(doc)
                                                documents_added += 1
                                else:
                                    # 普通字符串content
                                    print("处理普通字符串格式")
                                    doc = {
                                        'id': data.get('id', str(json_file.name)),
                                        'title': data.get('title', ''),
                                        'content': data['content'],
                                        'source_file': str(json_file),
                                        'metadata': data.get('metadata', {})
                                    }
                                    all_documents.append(doc)
                                    documents_added += 1
                            elif isinstance(data['content'], dict) and 'raw_text' in data['content']:
                                # 字典格式的content，包含raw_text
                                print("处理字典格式 (raw_text)")
                                doc = {
                                    'id': data.get('document_id', str(json_file.name)),
                                    'title': data.get('metadata', {}).get('original_filename', '上传文档'),
                                    'content': data['content']['raw_text'],
                                    'source_file': str(json_file),
                                    'metadata': data.get('metadata', {}),
                                    'tags': data.get('classification', {}).get('tags', [])
                                }
                                all_documents.append(doc)
                                documents_added += 1
                        elif 'entries' in data:
                            # 传统知识库格式
                            print(f"处理传统知识库格式，包含 {len(data['entries'])} 个条目")
                            for entry in data['entries']:
                                doc = {
                                    'id': entry.get('id', str(json_file.name)),
                                    'title': entry.get('title', ''),
                                    'content': entry.get('answer', entry.get('content', '')),
                                    'source_file': str(json_file),
                                    'category': entry.get('category', '')
                                }
                                all_documents.append(doc)
                                documents_added += 1
                        else:
                            print(f"未识别的文件格式，键: {list(data.keys())}")
                        
                        print(f"从 {json_file.name} 添加了 {documents_added} 个文档")
                            
                    except Exception as e:
                        print(f"加载知识库文件失败 {json_file}: {e}")
                        
        print(f"已加载 {len(all_documents)} 个知识库文档")
        return all_documents
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的相似度"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def _extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        import jieba
        
        # 使用jieba分词
        words = list(jieba.cut(text))
        
        # 中文停用词
        stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', 
            '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', 
            '看', '好', '自己', '这', '那', '什么', '怎么', '为什么', '如何', '能否',
            '可以', '应该', '需要', '问', '答', '请问', '中国', '国家'
        }
        
        # 过滤停用词和短词
        keywords = [word.strip() for word in words if len(word.strip()) > 1 and word.strip() not in stop_words]
        return keywords
    
    def _keyword_match_score(self, query_keywords: List[str], doc_content: str) -> float:
        """计算关键词匹配分数"""
        if not query_keywords:
            return 0.0
            
        doc_content_lower = doc_content.lower()
        matches = 0
        
        for keyword in query_keywords:
            if keyword.lower() in doc_content_lower:
                matches += 1
                
        return matches / len(query_keywords)
    
    def _semantic_match_score(self, query: str, content: str) -> float:
        """计算语义匹配分数"""
        # 定义语义相关词汇映射
        semantic_mappings = {
            '地位': ['执政党', '领导', '核心', '主导', '统治', '权力'],
            '作用': ['职责', '功能', '任务', '使命'],
            '职能': ['职责', '功能', '任务', '作用'],
            '权力': ['领导', '统治', '管理', '控制'],
            '领导': ['指导', '带领', '统领', '主导']
        }
        
        query_lower = query.lower()
        content_lower = content.lower()
        
        # 直接匹配
        if query_lower in content_lower:
            return 1.0
            
        # 语义匹配
        for key_word, related_words in semantic_mappings.items():
            if key_word in query_lower:
                for related in related_words:
                    if related in content_lower:
                        return 0.8  # 语义匹配给较高分数
        
        return 0.0
    
    def search_knowledge_base(self, query: str) -> Tuple[Optional[Dict], float, str]:
        """搜索知识库并返回最佳匹配
        
        Returns:
            Tuple[Optional[Dict], float, str]: (匹配文档, 相似度分数, 状态)
            状态: 'found' - 找到匹配, 'low_confidence' - 低置信度, 'not_found' - 未找到
        """
        if not query.strip():
            return None, 0.0, 'not_found'
            
        query = query.strip()
        query_keywords = self._extract_keywords(query)
        best_match = None
        best_score = 0.0
        
        for doc in self.knowledge_base:
            content = doc.get('content', '')
            if not content:
                continue
                
            # 计算多种相似度
            text_similarity = self._calculate_text_similarity(query, content)
            keyword_score = self._keyword_match_score(query_keywords, content)
            semantic_score = self._semantic_match_score(query, content)
            
            # 综合评分 - 优先考虑语义匹配
            combined_score = max(text_similarity, keyword_score * 0.8, semantic_score)
            
            if combined_score > best_score:
                best_score = combined_score
                best_match = doc
        
        # 判断匹配状态
        if best_score >= self.similarity_threshold:
            return best_match, best_score, 'found'
        elif best_score >= self.handover_threshold:
            return best_match, best_score, 'low_confidence'
        else:
            return None, best_score, 'not_found'
    
    def extract_answer_from_content(self, content: str, query: str) -> str:
        """从文档内容中提取相关答案"""
        lines = content.split('\n')
        
        # 查找问答对
        for i, line in enumerate(lines):
            if line.strip().startswith('问：') or line.strip().startswith('Q：'):
                question = line.strip()
                # 检查问题是否相关
                if self._calculate_text_similarity(query, question) > 0.3:
                    # 查找对应答案
                    for j in range(i + 1, min(i + 5, len(lines))):
                        if lines[j].strip().startswith('答：') or lines[j].strip().startswith('A：'):
                            return lines[j].strip()
        
        # 如果没有找到问答对，返回内容摘要
        content_lines = [line.strip() for line in lines if line.strip()]
        if content_lines:
            # 返回前几行作为摘要
            summary_lines = content_lines[:3]
            return '\n'.join(summary_lines)
        
        return content[:200] + '...' if len(content) > 200 else content
    
    def _humanize_response(self, content: str, query: str, score: float) -> str:
        """将知识库内容转换为更拟人化的回复"""
        # 移除技术性标记
        content = content.replace('问：', '').replace('答：', '').replace('Q：', '').replace('A：', '')
        content = content.strip()
        
        # 根据查询类型添加个性化开头
        greeting_phrases = [
            "根据我了解的情况，",
            "让我来为您解答，",
            "关于您的问题，",
            "我来帮您解释一下，",
            "据我所知，"
        ]
        
        # 根据匹配度选择不同的开头
        if score >= 0.9:
            greeting = greeting_phrases[0]  # 最确定的回答
        elif score >= 0.7:
            greeting = greeting_phrases[1]  # 比较确定
        else:
            greeting = greeting_phrases[2]  # 一般确定
            
        # 添加结尾语
        ending_phrases = [
            "\n\n希望这个回答对您有帮助！如果还有其他问题，请随时告诉我。😊",
            "\n\n如果您还有其他疑问，我很乐意继续为您解答。",
            "\n\n还有什么其他问题需要我帮助您的吗？"
        ]
        
        import random
        ending = random.choice(ending_phrases)
        
        return f"{greeting}{content}{ending}"
    
    def generate_response(self, query: str) -> Tuple[str, str]:
        """生成回复
        
        Returns:
            Tuple[str, str]: (回复内容, 回复类型)
            回复类型: 'knowledge' - 基于知识库, 'handover' - 转接人工, 'fallback' - 兜底回复
        """
        match_doc, score, status = self.search_knowledge_base(query)
        
        if status == 'found':
            # 找到匹配的知识库内容，生成拟人化回复
            raw_answer = self.extract_answer_from_content(match_doc['content'], query)
            humanized_response = self._humanize_response(raw_answer, query, score)
            return humanized_response, 'knowledge'
            
        elif status == 'low_confidence':
            # 低置信度，提供部分信息并建议优化查询
            raw_answer = self.extract_answer_from_content(match_doc['content'], query) if match_doc else '暂无相关信息'
            response = f"""我找到了一些可能相关的信息：

{raw_answer}

💡 为了给您更精准的帮助，您可以：
• 提供更多具体细节
• 换个角度描述问题
• 或输入 /human 获取专业客服支持

我正在不断学习，感谢您的耐心！"""
            return response, 'knowledge'
            
        else:
            # 未找到匹配内容，提供建议和引导
            response = """我目前还没有找到与您问题完全匹配的信息。

🤔 让我们换个思路试试：
• 您可以尝试用更简单的词汇重新描述
• 或者告诉我更多背景信息
• 也可以分步骤提问，我来逐一解答

如果问题比较复杂，输入 /human 我可以为您转接专业客服。

我会努力学习，争取下次能更好地帮助您！"""
            return response, 'fallback'
    
    def reload_knowledge_base(self):
        """重新加载知识库"""
        print("正在重新加载知识库...")
        self.knowledge_base = self._load_all_knowledge_bases()
        print(f"知识库重新加载完成，共加载 {len(self.knowledge_base)} 个文档")
        return len(self.knowledge_base)
    
    def get_statistics(self) -> Dict:
        """获取知识库统计信息"""
        return {
            'total_documents': len(self.knowledge_base),
            'kb_directories': self.kb_directories,
            'similarity_threshold': self.similarity_threshold,
            'handover_threshold': self.handover_threshold
        }

# 测试函数
def test_enhanced_kb():
    """测试增强知识库管理器"""
    print("=== 测试增强知识库管理器 ===")
    
    kb_manager = EnhancedKnowledgeBaseManager()
    stats = kb_manager.get_statistics()
    print(f"知识库统计: {stats}")
    
    # 测试查询
    test_queries = [
        "如何使用JSON知识库？",
        "支持哪些文件格式？",
        "什么是人工智能？",  # 不在知识库中
        "你好"
    ]
    
    for query in test_queries:
        print(f"\n查询: '{query}'")
        response, response_type = kb_manager.generate_response(query)
        print(f"回复类型: {response_type}")
        print(f"回复内容: {response[:100]}...")

if __name__ == "__main__":
    test_enhanced_kb()