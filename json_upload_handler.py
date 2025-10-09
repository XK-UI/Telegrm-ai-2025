#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JSON知识库上传处理器
为现有Flask应用添加JSON格式文件上传功能
保持现有Web界面不变，添加新的处理逻辑
"""

import os
import sys
import logging
import uuid
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
from typing import Dict, List, Any

# 导入JSON处理器
from json_kb_processor import JSONKnowledgeBaseProcessor

# 导入文件名处理工具
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'telegram_ai_support', 'src'))
try:
    from filename_utils import safe_filename, is_supported_file_type
except ImportError:
    # 如果导入失败，使用备用函数
    def safe_filename(filename):
        return secure_filename(filename) or 'unnamed_file'
    def is_supported_file_type(filename):
        import os
        ext = os.path.splitext(filename)[1].lower()
        return ext in ['.txt', '.docx', '.pdf', '.json', '.md']

class JSONUploadHandler:
    """JSON格式文件上传处理器"""
    
    def __init__(self, app: Flask = None, upload_folder: str = "uploads", 
                 json_output_folder: str = "json_knowledge_base"):
        """
        初始化上传处理器
        
        Args:
            app: Flask应用实例
            upload_folder: 临时文件上传目录
            json_output_folder: JSON文件输出目录
        """
        self.app = app
        self.upload_folder = upload_folder
        self.json_output_folder = json_output_folder
        self.processor = JSONKnowledgeBaseProcessor(json_output_folder)
        
        # 确保目录存在
        self.ensure_directories()
        
        # 配置日志
        self.setup_logging()
        
        if app:
            self.init_app(app)
    
    def ensure_directories(self):
        """确保必要的目录存在"""
        for directory in [self.upload_folder, self.json_output_folder]:
            if not os.path.exists(directory):
                os.makedirs(directory)
                print(f"创建目录: {directory}")
    
    def setup_logging(self):
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def init_app(self, app: Flask):
        """初始化Flask应用"""
        self.app = app
        self.register_routes()
    
    def register_routes(self):
        """注册Flask路由"""
        
        @self.app.route('/upload_kb_json', methods=['POST'])
        def upload_kb_json():
            """处理JSON格式知识库文件上传"""
            return self.handle_json_upload()
        
        @self.app.route('/kb_management_json')
        def kb_management_json():
            """JSON知识库管理页面"""
            return self.render_json_management_page()
        
        @self.app.route('/api/json_kb/list')
        def api_json_kb_list():
            """获取JSON知识库文件列表API"""
            return self.get_json_kb_list()
        
        @self.app.route('/api/json_kb/download/<document_id>')
        def api_json_kb_download(document_id):
            """下载JSON知识库文件API"""
            return self.download_json_document(document_id)
        
        @self.app.route('/api/json_kb/delete/<document_id>', methods=['DELETE'])
        def api_json_kb_delete(document_id):
            """删除JSON知识库文件API"""
            return self.delete_json_document(document_id)
    
    def handle_json_upload(self):
        """处理JSON格式文件上传"""
        try:
            # 获取上传的文件列表
            files = request.files.getlist('files')
            
            if not files or all(f.filename == '' for f in files):
                return jsonify({
                    'success': False,
                    'message': '请选择至少一个文件'
                }), 400
            
            # 获取分类和标签（如果有）
            category = request.form.get('category', 'general')
            tags_str = request.form.get('tags', '')
            tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else []
            
            uploaded_files = []
            failed_files = []
            
            # 处理每个上传的文件
            for file in files:
                if file and file.filename != '':
                    result = self.process_single_file(file, category, tags)
                    
                    if result['success']:
                        uploaded_files.append(result)
                    else:
                        failed_files.append(result)
            
            # 记录日志
            if uploaded_files:
                self.logger.info(f"成功上传 {len(uploaded_files)} 个文件")
            
            if failed_files:
                self.logger.error(f"处理失败 {len(failed_files)} 个文件")
            
            # 返回JSON响应
            return jsonify({
                'success': len(uploaded_files) > 0,
                'message': f'成功处理 {len(uploaded_files)} 个文件' + (f'，失败 {len(failed_files)} 个文件' if failed_files else ''),
                'successful_count': len(uploaded_files),
                'failed_count': len(failed_files),
                'uploaded_files': uploaded_files,
                'failed_files': failed_files
            })
            
        except Exception as e:
            self.logger.error(f"上传处理错误: {str(e)}", exc_info=True)
            return jsonify({
                'success': False,
                'message': f'上传过程中出现错误: {str(e)}'
            }), 500
    
    def process_single_file(self, file, category: str, tags: List[str]) -> Dict[str, Any]:
        """处理单个上传文件"""
        try:
            original_filename = file.filename
            
            # 验证文件类型（使用原始文件名）
            if not is_supported_file_type(original_filename):
                return {
                    'success': False,
                    'filename': original_filename,
                    'error': '不支持的文件类型，仅支持 .txt, .docx, .pdf, .json, .md'
                }
            
            # 处理文件名：保留扩展名，处理文件名部分
            name_part, ext_part = os.path.splitext(original_filename)
            safe_name_part = secure_filename(name_part) or 'unnamed_file'
            filename = safe_name_part + ext_part
            
            # 生成临时文件路径
            temp_filename = f"{uuid.uuid4()}_{filename}"
            temp_file_path = os.path.join(self.upload_folder, temp_filename)
            
            # 保存临时文件
            file.save(temp_file_path)
            
            try:
                # 使用JSON处理器处理文件
                result = self.processor.process_uploaded_file(
                    temp_file_path, filename, category, tags, save_to_file=True
                )
                
                if result['success']:
                    return {
                        'success': True,
                        'filename': filename,
                        'document_id': result['document']['document_id'],
                        'json_path': result['document'].get('saved_path'),
                        'file_size': result['document']['metadata']['file_size_readable'],
                        'content_type': result['document']['classification']['content_type']
                    }
                else:
                    return {
                        'success': False,
                        'filename': filename,
                        'error': result['error']
                    }
            
            finally:
                # 清理临时文件
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
        
        except Exception as e:
            return {
                'success': False,
                'filename': file.filename,
                'error': str(e)
            }
    
    def render_json_management_page(self):
        """渲染JSON知识库管理页面"""
        try:
            # 获取JSON文件列表
            json_files = self.get_json_files_info()
            
            return render_template('json_kb_management.html', 
                                 json_files=json_files,
                                 total_files=len(json_files))
        
        except Exception as e:
            self.logger.error(f"渲染管理页面错误: {str(e)}")
            flash(f'加载页面时出错: {str(e)}', 'error')
            return redirect(url_for('index'))
    
    def get_json_files_info(self) -> List[Dict[str, Any]]:
        """获取JSON文件信息列表"""
        json_files = []
        
        if not os.path.exists(self.json_output_folder):
            return json_files
        
        for filename in os.listdir(self.json_output_folder):
            if filename.endswith('.json'):
                file_path = os.path.join(self.json_output_folder, filename)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        document = json.load(f)
                    
                    # 获取文档摘要
                    summary = self.processor.get_document_summary(document)
                    summary['json_filename'] = filename
                    summary['json_file_path'] = file_path
                    
                    json_files.append(summary)
                
                except Exception as e:
                    self.logger.error(f"读取JSON文件 {filename} 错误: {str(e)}")
        
        # 按上传时间排序
        json_files.sort(key=lambda x: x.get('upload_date', ''), reverse=True)
        
        return json_files
    
    def get_json_kb_list(self):
        """获取JSON知识库文件列表API"""
        try:
            json_files = self.get_json_files_info()
            
            return jsonify({
                'success': True,
                'total': len(json_files),
                'files': json_files
            })
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    def download_json_document(self, document_id: str):
        """下载JSON文档"""
        try:
            # 查找对应的JSON文件
            json_file_path = None
            
            for filename in os.listdir(self.json_output_folder):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.json_output_folder, filename)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            document = json.load(f)
                        
                        if document.get('document_id') == document_id:
                            json_file_path = file_path
                            break
                    
                    except Exception:
                        continue
            
            if json_file_path and os.path.exists(json_file_path):
                return send_file(json_file_path, as_attachment=True)
            else:
                return jsonify({'error': '文件不存在'}), 404
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    def delete_json_document(self, document_id: str):
        """删除JSON文档"""
        try:
            # 查找并删除对应的JSON文件
            deleted = False
            
            for filename in os.listdir(self.json_output_folder):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.json_output_folder, filename)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            document = json.load(f)
                        
                        if document.get('document_id') == document_id:
                            os.remove(file_path)
                            deleted = True
                            self.logger.info(f"删除JSON文档: {document_id}")
                            break
                        
                    except Exception:
                        continue
            
            if deleted:
                return jsonify({'success': True, 'message': '文档已删除'})
            else:
                return jsonify({'success': False, 'error': '文档不存在'}), 404
        
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
            
    def update_entry_review_status(self, document_id: str, entry_id: str, status: str) -> Dict[str, Any]:
        """更新知识条目的审核状态"""
        try:
            # 获取完整文档
            document = self.processor.get_document(document_id)
            
            if not document:
                logging.warning(f"未找到文档: {document_id}")
                return {
                    "success": False,
                    "error": "未找到指定文档"
                }
            
            # 查找并更新指定条目
            if "content" in document and "entries" in document["content"]:
                entry_found = False
                for entry in document["content"]["entries"]:
                    if entry.get("entry_id") == entry_id:
                        entry["review_status"] = status
                        entry_found = True
                        break
                
                if not entry_found:
                    logging.warning(f"未找到条目: {entry_id} 在文档: {document_id}")
                    return {
                        "success": False,
                        "error": "未找到指定条目"
                    }
                
                # 保存更新后的文档
                filename = f"{document_id}.json"
                self.processor.save_json_document(document, filename)
                
                # 记录更新日志
                logging.info(f"条目审核状态已更新: 文档ID={document_id}, 条目ID={entry_id}, 状态={status}")
                return {
                    "success": True,
                    "message": "条目审核状态已成功更新"
                }
            else:
                logging.warning(f"文档中没有条目: {document_id}")
                return {
                    "success": False,
                    "error": "文档中没有可审核的条目"
                }
        except Exception as e:
            # 记录异常日志
            logging.error(f"更新条目审核状态时出错: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def update_review_status(self, document_id: str, new_status: str):
        """更新文档的审核状态"""
        try:
            # 查找并更新对应的JSON文件
            updated = False
            
            for filename in os.listdir(self.json_output_folder):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.json_output_folder, filename)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            document = json.load(f)
                        
                        if document.get('document_id') == document_id:
                            # 更新审核状态
                            document['review_status'] = new_status
                            
                            # 写回文件
                            with open(file_path, 'w', encoding='utf-8') as f:
                                json.dump(document, f, ensure_ascii=False, indent=2)
                            
                            updated = True
                            self.logger.info(f"更新文档审核状态: {document_id} -> {new_status}")
                            break
                        
                    except Exception as e:
                        self.logger.error(f"更新文档审核状态错误: {str(e)}")
                        continue
            
            if updated:
                return jsonify({'success': True, 'message': '审核状态已更新', 'review_status': new_status})
            else:
                return jsonify({'success': False, 'error': '文档不存在'}), 404
        
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        try:
            json_files = self.get_json_files_info()
            
            # 统计信息
            stats = {
                'total_documents': len(json_files),
                'categories': {},
                'content_types': {},
                'languages': {},
                'total_size': 0,
                'latest_upload': None
            }
            
            for file_info in json_files:
                # 分类统计
                category = file_info.get('category', 'unknown')
                stats['categories'][category] = stats['categories'].get(category, 0) + 1
                
                # 内容类型统计
                content_type = file_info.get('content_type', 'unknown')
                stats['content_types'][content_type] = stats['content_types'].get(content_type, 0) + 1
                
                # 语言统计
                language = file_info.get('language', 'unknown')
                stats['languages'][language] = stats['languages'].get(language, 0) + 1
                
                # 最新上传时间
                upload_date = file_info.get('upload_date')
                if upload_date and (not stats['latest_upload'] or upload_date > stats['latest_upload']):
                    stats['latest_upload'] = upload_date
            
            return stats
        
        except Exception as e:
            self.logger.error(f"获取统计信息错误: {str(e)}")
            return {}


def create_json_upload_app():
    """创建带有JSON上传功能的Flask应用"""
    app = Flask(__name__)
    app.secret_key = 'your-secret-key-here'  # 在生产环境中使用安全的密钥
    
    # 初始化JSON上传处理器
    json_handler = JSONUploadHandler(app)
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    # 注册更新审核状态的API端点
    @app.route('/api/json_kb/review/<document_id>', methods=['POST'])
    def update_review(document_id):
        try:
            data = request.get_json()
            new_status = data.get('review_status', '未审核')
            return json_handler.update_review_status(document_id, new_status)
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400
    
    # 注册更新知识条目的审核状态API端点
    @app.route('/api/json_kb/entry/review/<document_id>/<entry_id>', methods=['POST'])
    def update_entry_review(document_id, entry_id):
        try:
            data = request.get_json()
            new_status = data.get('status')
            if not new_status:
                return jsonify({'success': False, 'error': '缺少审核状态'}), 400
            result = json_handler.update_entry_review_status(document_id, entry_id, new_status)
            if result['success']:
                return jsonify(result)
            else:
                return jsonify(result), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    return app


if __name__ == '__main__':
    # 测试应用
    app = create_json_upload_app()
    print("JSON知识库上传系统已启动")
    print("访问 http://localhost:5000 查看系统")
    app.run(debug=True, port=5000)