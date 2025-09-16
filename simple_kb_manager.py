import json
import os
from typing import List, Dict, Optional, Tuple
from difflib import SequenceMatcher
import re
from datetime import datetime

class SimpleKnowledgeBaseManager:
    """简化的知识库管理器 - 不使用向量存储"""
    
    def __init__(self, kb_file_path: str = "knowledge.json"):
        self.kb_file_path = kb_file_path
        self.knowledge_base = self._load_knowledge_base()
        
    def _load_knowledge_base(self) -> Dict:
        """加载知识库文件"""
        if os.path.exists(self.kb_file_path):
            try:
                with open(self.kb_file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载知识库失败: {e}")
                return {"documents": []}
        else:
            return {"documents": []}
    
    def _save_knowledge_base(self):
        """保存知识库到文件"""
        try:
            with open(self.kb_file_path, 'w', encoding='utf-8') as f:
                json.dump(self.knowledge_base, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存知识库失败: {e}")
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的相似度"""
        # 使用SequenceMatcher计算相似度
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def _extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        # 简单的关键词提取：去除标点符号，分词
        text = re.sub(r'[^\w\s]', '', text)
        words = text.split()
        # 过滤掉常见的停用词
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        keywords = [word for word in words if len(word) > 1 and word not in stop_words]
        return keywords
    
    def _keyword_match_score(self, query_keywords: List[str], doc_keywords: List[str]) -> float:
        """计算关键词匹配分数"""
        if not query_keywords or not doc_keywords:
            return 0.0
        
        matches = 0
        for query_kw in query_keywords:
            for doc_kw in doc_keywords:
                if query_kw in doc_kw or doc_kw in query_kw:
                    matches += 1
                    break
        
        return matches / len(query_keywords)
    
    def search(self, query: str, threshold: float = 0.3, max_results: int = 5) -> List[Dict]:
        """搜索知识库"""
        if not query.strip():
            return []
        
        query = query.strip().lower()
        query_keywords = self._extract_keywords(query)
        results = []
        
        for doc in self.knowledge_base.get("documents", []):
            question = doc.get("question", "").lower()
            answer = doc.get("answer", "").lower()
            keywords = doc.get("keywords", [])
            
            # 计算多种相似度分数
            question_similarity = self._calculate_text_similarity(query, question)
            answer_similarity = self._calculate_text_similarity(query, answer) * 0.5  # 答案匹配权重较低
            keyword_score = self._keyword_match_score(query_keywords, keywords) * 0.8
            
            # 综合分数
            total_score = max(question_similarity, keyword_score) + answer_similarity
            
            if total_score >= threshold:
                result = doc.copy()
                result["similarity_score"] = total_score
                result["match_details"] = {
                    "question_similarity": question_similarity,
                    "keyword_score": keyword_score,
                    "answer_similarity": answer_similarity
                }
                results.append(result)
        
        # 按相似度排序
        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return results[:max_results]
    
    def add_document(self, question: str, answer: str, keywords: List[str] = None, category: str = "通用") -> str:
        """添加新文档"""
        if keywords is None:
            keywords = self._extract_keywords(question + " " + answer)
        
        # 生成ID
        doc_id = f"doc_{len(self.knowledge_base['documents']) + 1:03d}"
        
        new_doc = {
            "id": doc_id,
            "question": question,
            "answer": answer,
            "keywords": keywords,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self.knowledge_base["documents"].append(new_doc)
        self._save_knowledge_base()
        return doc_id
    
    def update_document(self, doc_id: str, question: str = None, answer: str = None, keywords: List[str] = None, category: str = None) -> bool:
        """更新文档"""
        for doc in self.knowledge_base["documents"]:
            if doc["id"] == doc_id:
                if question is not None:
                    doc["question"] = question
                if answer is not None:
                    doc["answer"] = answer
                if keywords is not None:
                    doc["keywords"] = keywords
                if category is not None:
                    doc["category"] = category
                doc["updated_at"] = datetime.now().isoformat()
                self._save_knowledge_base()
                return True
        return False
    
    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        original_count = len(self.knowledge_base["documents"])
        self.knowledge_base["documents"] = [doc for doc in self.knowledge_base["documents"] if doc["id"] != doc_id]
        
        if len(self.knowledge_base["documents"]) < original_count:
            self._save_knowledge_base()
            return True
        return False
    
    def get_all_documents(self) -> List[Dict]:
        """获取所有文档"""
        return self.knowledge_base.get("documents", [])
    
    def get_document_by_id(self, doc_id: str) -> Optional[Dict]:
        """根据ID获取文档"""
        for doc in self.knowledge_base["documents"]:
            if doc["id"] == doc_id:
                return doc
        return None
    
    def get_statistics(self) -> Dict:
        """获取知识库统计信息"""
        docs = self.knowledge_base.get("documents", [])
        categories = {}
        
        for doc in docs:
            category = doc.get("category", "未分类")
            categories[category] = categories.get(category, 0) + 1
        
        return {
            "total_documents": len(docs),
            "categories": categories,
            "last_updated": max([doc.get("updated_at", "") for doc in docs], default="")
        }

# 测试函数
def test_simple_kb():
    """测试简化知识库管理器"""
    kb = SimpleKnowledgeBaseManager("test_knowledge.json")
    
    # 添加测试数据
    kb.add_document(
        question="如何联系客服？",
        answer="您可以通过电话400-123-4567或邮箱support@company.com联系我们",
        keywords=["客服", "联系", "电话", "邮箱"],
        category="客服服务"
    )
    
    # 搜索测试
    results = kb.search("客服电话")
    print("搜索结果:")
    for result in results:
        print(f"问题: {result['question']}")
        print(f"答案: {result['answer']}")
        print(f"相似度: {result['similarity_score']:.3f}")
        print("---")
    
    # 统计信息
    stats = kb.get_statistics()
    print(f"统计信息: {stats}")

if __name__ == "__main__":
    test_simple_kb()