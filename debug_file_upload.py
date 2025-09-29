#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试文件上传问题
"""

import os
import requests
from werkzeug.utils import secure_filename

def test_file_upload():
    """测试文件上传功能"""
    
    # 测试文件路径
    test_file = "完整流程测试文件.md"
    
    if not os.path.exists(test_file):
        print(f"测试文件不存在: {test_file}")
        return
    
    print(f"原始文件名: {test_file}")
    print(f"安全文件名: {secure_filename(test_file)}")
    
    # 获取文件扩展名
    ext = os.path.splitext(test_file)[1].lower()
    print(f"文件扩展名: '{ext}'")
    
    # 检查是否支持
    supported_exts = ['.txt', '.docx', '.pdf', '.json', '.md']
    is_supported = ext in supported_exts
    print(f"是否支持: {is_supported}")
    
    # 测试上传
    url = 'http://localhost:5000/upload_kb_json'
    
    try:
        with open(test_file, 'rb') as f:
            files = {'files': (test_file, f, 'text/markdown')}
            data = {
                'category': '测试分类',
                'tags': '调试测试'
            }
            
            print(f"\n开始上传文件: {test_file}")
            response = requests.post(url, files=files, data=data)
            
            print(f"响应状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            
    except Exception as e:
        print(f"上传失败: {e}")

if __name__ == '__main__':
    test_file_upload()