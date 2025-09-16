#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的Flask应用，专门用于测试JSON知识库功能
"""

import os
import sys
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
import tempfile
import json

# 导入JSON知识库处理器
sys.path.append(os.path.dirname(__file__))
from json_kb_processor import JSONKnowledgeBaseProcessor

# 创建Flask应用
app = Flask(__name__, 
           template_folder='telegram_ai_support/templates',
           static_folder='telegram_ai_support/static')

# 配置应用
app.config['SECRET_KEY'] = 'test-json-kb-secret-key'
app.config['UPLOAD_FOLDER'] = 'uploads'

# 初始化JSON知识库处理器
json_kb_processor = JSONKnowledgeBaseProcessor()

# 模拟用户认证状态
class MockUser:
    def __init__(self):
        self.is_authenticated = True
        self.username = 'test_user'

@app.context_processor
def inject_user():
    return dict(current_user=MockUser())















# JSON知识库API路由
@app.route('/api/json_kb/list', methods=['GET'])
def api_json_kb_list():
    """获取JSON知识库文件列表API"""
    try:
        documents = json_kb_processor.get_documents_list()
        return jsonify({
            'success': True,
            'documents': documents,
            'total': len(documents)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/json_kb/download/<document_id>', methods=['GET'])
def api_json_kb_download(document_id):
    """下载JSON知识库文档API"""
    try:
        document = json_kb_processor.get_document(document_id)
        if not document:
            return jsonify({
                'success': False,
                'error': '文档不存在'
            }), 404
        
        # 创建临时JSON文件
        temp_dir = tempfile.gettempdir()
        json_filename = f"{document['metadata']['filename']}.json"
        json_filepath = os.path.join(temp_dir, json_filename)
        
        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(document, f, ensure_ascii=False, indent=2)
        
        return send_file(
            json_filepath,
            as_attachment=True,
            download_name=json_filename,
            mimetype='application/json'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/json_kb/delete/<document_id>', methods=['DELETE'])
def api_json_kb_delete(document_id):
    """删除JSON知识库文档API"""
    try:
        success = json_kb_processor.delete_document(document_id)
        if success:
            return jsonify({
                'success': True,
                'message': '文档已成功删除'
            })
        else:
            return jsonify({
                'success': False,
                'error': '文档不存在或删除失败'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/json_kb/stats', methods=['GET'])
def api_json_kb_stats():
    """获取JSON知识库统计信息API"""
    try:
        documents = json_kb_processor.get_documents_list()
        
        # 统计信息
        total_files = len(documents)
        total_size = sum(doc.get('file_size', 0) for doc in documents)
        
        # 按分类统计
        categories = {}
        languages = {}
        content_types = {}
        
        for doc in documents:
            # 分类统计
            category = doc.get('category', 'unknown')
            categories[category] = categories.get(category, 0) + 1
            
            # 语言统计
            language = doc.get('language', 'unknown')
            languages[language] = languages.get(language, 0) + 1
            
            # 内容类型统计
            content_type = doc.get('content_type', 'unknown')
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        return jsonify({
            'success': True,
            'stats': {
                'total_files': total_files,
                'total_size': total_size,
                'categories': categories,
                'languages': languages,
                'content_types': content_types
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print('启动JSON知识库测试服务器...')
    print('服务器已启动，但所有页面已被删除')
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f'应用程序启动失败: {str(e)}')
        print('尝试使用备用端口启动...')
        try:
            app.run(debug=True, host='0.0.0.0', port=5001)
        except Exception as e2:
            print(f'备用端口启动也失败: {str(e2)}')
            print('请检查您的Python环境和端口配置')