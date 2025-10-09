#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动知识库管理界面服务
"""

import os
import sys
import subprocess

if __name__ == '__main__':
    # 检查json_upload_handler.py文件是否存在
    if not os.path.exists('json_upload_handler.py'):
        print("错误: 找不到json_upload_handler.py文件")
        sys.exit(1)
    
    # 检查json_kb_processor.py文件是否存在
    if not os.path.exists('json_kb_processor.py'):
        print("错误: 找不到json_kb_processor.py文件")
        sys.exit(1)
    
    # 启动知识库管理界面服务
    print("正在启动知识库管理界面服务...")
    print("请稍候，服务启动后可访问 http://localhost:5000/kb_management_json")
    
    try:
        # 直接运行json_upload_handler.py
        subprocess.run([sys.executable, 'json_upload_handler.py'])
    except KeyboardInterrupt:
        print("服务已停止")
    except Exception as e:
        print(f"服务启动失败: {str(e)}")