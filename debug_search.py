#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

def debug_search():
    """调试知识库搜索功能"""
    api_url = "http://localhost:8001/api/v1/knowledge/search"
    
    test_queries = [
        "系统启动需要哪些步骤？",
        "默认管理员账户",
        "知识库上传",
        "Telegram",
        "版本"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"测试查询: {query}")
        print(f"{'='*60}")
        
        try:
            payload = {"query": query}
            response = requests.post(api_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                print(f"状态: 成功")
                print(f"结果数量: {len(result.get('results', []))}")
                
                for i, item in enumerate(result.get('results', [])[:3]):
                    print(f"\n结果 {i+1}:")
                    print(f"  标题: {item.get('title', 'N/A')}")
                    print(f"  问题: {item.get('question', 'N/A')}")
                    print(f"  分数: {item.get('score', 'N/A')}")
                    print(f"  匹配类型: {item.get('match_type', 'N/A')}")
                    print(f"  置信度: {item.get('confidence', 'N/A')}")
                    answer = item.get('answer', 'N/A')
                    if len(answer) > 100:
                        answer = answer[:100] + "..."
                    print(f"  答案: {answer}")
                    
            else:
                print(f"状态: 失败 ({response.status_code})")
                print(f"错误: {response.text}")
                
        except Exception as e:
            print(f"请求失败: {e}")

if __name__ == "__main__":
    debug_search()