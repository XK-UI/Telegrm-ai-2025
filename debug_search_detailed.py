import requests
import json

def test_api_search_simple():
    """简单的API搜索测试"""
    base_url = "http://localhost:8001"
    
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
            response = requests.post(
                f"{base_url}/api/v1/knowledge/search",
                json={
                    "query": query,
                    "limit": 5,
                    "threshold": 0.1
                },
                timeout=10
            )
            
            print(f"HTTP状态码: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"响应数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
                except json.JSONDecodeError as e:
                    print(f"JSON解析错误: {e}")
                    print(f"原始响应: {response.text}")
            else:
                print(f"HTTP错误: {response.status_code}")
                print(f"响应内容: {response.text}")
                    
        except Exception as e:
            print(f"请求失败: {e}")

if __name__ == "__main__":
    test_api_search_simple()