import json
import os
import sqlite3
from datetime import datetime
from simple_kb_manager import SimpleKnowledgeBaseManager

def migrate_mvp_knowledge():
    """迁移mvp_telegram_bot项目的知识库数据"""
    mvp_kb_path = "mvp_telegram_bot/data/knowledge.json"
    
    if not os.path.exists(mvp_kb_path):
        print(f"MVP知识库文件不存在: {mvp_kb_path}")
        return []
    
    try:
        with open(mvp_kb_path, 'r', encoding='utf-8') as f:
            mvp_data = json.load(f)
        
        documents = []
        for doc in mvp_data.get("documents", []):
            documents.append({
                "id": doc.get("id", ""),
                "question": doc.get("question", ""),
                "answer": doc.get("answer", ""),
                "keywords": doc.get("keywords", []),
                "category": doc.get("category", "通用"),
                "source": "mvp_telegram_bot",
                "created_at": doc.get("created_at", datetime.now().isoformat()),
                "updated_at": doc.get("updated_at", datetime.now().isoformat())
            })
        
        print(f"从MVP项目迁移了 {len(documents)} 个文档")
        return documents
        
    except Exception as e:
        print(f"迁移MVP知识库时出错: {e}")
        return []

def migrate_telegram_ai_knowledge():
    """迁移telegram_ai_support项目的知识库数据"""
    txt_kb_path = "telegram_ai_support/scripts/knowledge_base.txt"
    
    if not os.path.exists(txt_kb_path):
        print(f"Telegram AI知识库文件不存在: {txt_kb_path}")
        return []
    
    try:
        with open(txt_kb_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        documents = []
        
        # 解析Q&A格式的内容
        lines = content.split('\n')
        current_question = None
        current_answer = None
        doc_id = 1
        
        for line in lines:
            line = line.strip()
            if line.startswith('Q') and ':' in line:
                # 保存上一个Q&A
                if current_question and current_answer:
                    documents.append({
                        "id": f"telegram_ai_{doc_id:03d}",
                        "question": current_question,
                        "answer": current_answer,
                        "keywords": extract_keywords_from_text(current_question + " " + current_answer),
                        "category": "技术支持",
                        "source": "telegram_ai_support",
                        "created_at": datetime.now().isoformat(),
                        "updated_at": datetime.now().isoformat()
                    })
                    doc_id += 1
                
                # 开始新的问题
                current_question = line.split(':', 1)[1].strip()
                current_answer = None
                
            elif line.startswith('A') and ':' in line and current_question:
                current_answer = line.split(':', 1)[1].strip()
        
        # 保存最后一个Q&A
        if current_question and current_answer:
            documents.append({
                "id": f"telegram_ai_{doc_id:03d}",
                "question": current_question,
                "answer": current_answer,
                "keywords": extract_keywords_from_text(current_question + " " + current_answer),
                "category": "技术支持",
                "source": "telegram_ai_support",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            })
        
        print(f"从Telegram AI项目迁移了 {len(documents)} 个文档")
        return documents
        
    except Exception as e:
        print(f"迁移Telegram AI知识库时出错: {e}")
        return []

def extract_keywords_from_text(text):
    """从文本中提取关键词"""
    import re
    
    # 去除标点符号，分词
    text = re.sub(r'[^\w\s]', '', text)
    words = text.split()
    
    # 过滤停用词
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
    keywords = [word for word in words if len(word) > 1 and word not in stop_words]
    
    # 去重并限制数量
    return list(set(keywords))[:10]

def remove_duplicates(documents):
    """去除重复文档"""
    seen_questions = set()
    unique_docs = []
    
    for doc in documents:
        question_key = doc['question'].lower().strip()
        if question_key not in seen_questions:
            seen_questions.add(question_key)
            unique_docs.append(doc)
        else:
            print(f"发现重复问题，已跳过: {doc['question'][:50]}...")
    
    return unique_docs

def create_unified_knowledge_base():
    """创建统一的知识库"""
    print("开始迁移知识库数据...")
    
    # 收集所有文档
    all_documents = []
    
    # 迁移MVP项目数据
    mvp_docs = migrate_mvp_knowledge()
    all_documents.extend(mvp_docs)
    
    # 迁移Telegram AI项目数据
    telegram_docs = migrate_telegram_ai_knowledge()
    all_documents.extend(telegram_docs)
    
    # 去除重复
    unique_documents = remove_duplicates(all_documents)
    
    print(f"\n迁移总结:")
    print(f"- 总文档数: {len(all_documents)}")
    print(f"- 去重后文档数: {len(unique_documents)}")
    print(f"- 重复文档数: {len(all_documents) - len(unique_documents)}")
    
    # 创建统一的知识库文件
    unified_kb = {
        "metadata": {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "description": "统一的AI客服知识库 - 无向量存储版本",
            "total_documents": len(unique_documents)
        },
        "documents": unique_documents
    }
    
    # 保存到文件
    output_file = "unified_knowledge_base.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(unified_kb, f, ensure_ascii=False, indent=2)
    
    print(f"\n统一知识库已保存到: {output_file}")
    
    # 测试新知识库
    print("\n测试新知识库...")
    kb_manager = SimpleKnowledgeBaseManager(output_file)
    
    # 测试搜索
    test_queries = ["客服", "保修", "退货", "支付", "配送", "系统启动"]
    
    for query in test_queries:
        results = kb_manager.search(query, threshold=0.2, max_results=2)
        if results:
            print(f"\n查询 '{query}' 的结果:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['question']} (相似度: {result['similarity_score']:.3f})")
        else:
            print(f"\n查询 '{query}' 无结果")
    
    # 显示统计信息
    stats = kb_manager.get_statistics()
    print(f"\n知识库统计:")
    print(f"- 总文档数: {stats['total_documents']}")
    print(f"- 分类分布: {stats['categories']}")
    
    return output_file

if __name__ == "__main__":
    create_unified_knowledge_base()