#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
txt文件导入工具
支持单个或批量导入txt文件到知识库
"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Dict

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from knowledge.kb_manager import KnowledgeBaseManager
from bot.config import Config

class TxtImporter:
    """txt文件导入器"""
    
    def __init__(self):
        self.kb_manager = KnowledgeBaseManager(Config.KNOWLEDGE_FILE)
    
    def import_single_txt(self, file_path: Path, title: str = None, keywords: List[str] = None) -> bool:
        """导入单个txt文件"""
        try:
            if not file_path.exists() or file_path.suffix.lower() != '.txt':
                print(f"❌ 文件不存在或不是txt格式: {file_path}")
                return False
            
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                print(f"❌ 文件内容为空: {file_path}")
                return False
            
            # 使用文件名作为标题（如果未指定）
            if not title:
                title = file_path.stem
            
            # 添加到知识库
            doc_id = self.kb_manager.add_document(
                title=title,
                content=content,
                keywords=keywords or []
            )
            
            print(f"✅ 成功导入: {title} (ID: {doc_id})")
            return True
            
        except Exception as e:
            print(f"❌ 导入失败 {file_path}: {e}")
            return False
    
    def import_directory(self, dir_path: Path, recursive: bool = False) -> Dict[str, int]:
        """批量导入目录中的txt文件"""
        if not dir_path.exists() or not dir_path.is_dir():
            print(f"❌ 目录不存在: {dir_path}")
            return {"success": 0, "failed": 0}
        
        # 查找txt文件
        pattern = "**/*.txt" if recursive else "*.txt"
        txt_files = list(dir_path.glob(pattern))
        
        if not txt_files:
            print(f"❌ 目录中没有找到txt文件: {dir_path}")
            return {"success": 0, "failed": 0}
        
        print(f"📁 找到 {len(txt_files)} 个txt文件")
        
        success_count = 0
        failed_count = 0
        
        for txt_file in txt_files:
            # 使用相对路径作为标题的一部分
            relative_path = txt_file.relative_to(dir_path)
            title = str(relative_path.with_suffix('')).replace('\\', '/')
            
            if self.import_single_txt(txt_file, title=title):
                success_count += 1
            else:
                failed_count += 1
        
        return {"success": success_count, "failed": failed_count}
    
    def import_with_metadata(self, file_path: Path, metadata: Dict) -> bool:
        """使用元数据导入txt文件"""
        title = metadata.get('title')
        keywords = metadata.get('keywords', [])
        
        return self.import_single_txt(file_path, title=title, keywords=keywords)
    
    def preview_import(self, file_path: Path) -> Dict:
        """预览导入内容"""
        try:
            if not file_path.exists() or file_path.suffix.lower() != '.txt':
                return {"error": "文件不存在或不是txt格式"}
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            return {
                "filename": file_path.name,
                "title": file_path.stem,
                "content_length": len(content),
                "content_preview": content[:200] + "..." if len(content) > 200 else content,
                "lines": len(content.split('\n'))
            }
            
        except Exception as e:
            return {"error": str(e)}

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="txt文件导入工具")
    parser.add_argument('path', help='txt文件或目录路径')
    parser.add_argument('--title', help='文档标题（仅单文件导入时有效）')
    parser.add_argument('--keywords', help='关键词，用逗号分隔')
    parser.add_argument('--recursive', '-r', action='store_true', help='递归导入子目录')
    parser.add_argument('--preview', action='store_true', help='仅预览，不实际导入')
    
    args = parser.parse_args()
    
    # 初始化导入器
    importer = TxtImporter()
    
    # 解析路径
    path = Path(args.path)
    
    if not path.exists():
        print(f"❌ 路径不存在: {path}")
        return
    
    # 解析关键词
    keywords = []
    if args.keywords:
        keywords = [kw.strip() for kw in args.keywords.split(',') if kw.strip()]
    
    print("📚 txt文件导入工具")
    print("=" * 40)
    
    if path.is_file():
        # 单文件导入
        if args.preview:
            preview = importer.preview_import(path)
            if "error" in preview:
                print(f"❌ 预览失败: {preview['error']}")
            else:
                print(f"📄 文件名: {preview['filename']}")
                print(f"📝 标题: {preview['title']}")
                print(f"📊 内容长度: {preview['content_length']} 字符")
                print(f"📄 行数: {preview['lines']}")
                print(f"👀 内容预览:\n{preview['content_preview']}")
        else:
            success = importer.import_single_txt(path, title=args.title, keywords=keywords)
            if success:
                print("\n✅ 导入完成")
            else:
                print("\n❌ 导入失败")
    
    elif path.is_dir():
        # 目录批量导入
        if args.preview:
            pattern = "**/*.txt" if args.recursive else "*.txt"
            txt_files = list(path.glob(pattern))
            print(f"📁 找到 {len(txt_files)} 个txt文件:")
            for txt_file in txt_files[:10]:  # 只显示前10个
                print(f"  - {txt_file.name}")
            if len(txt_files) > 10:
                print(f"  ... 还有 {len(txt_files) - 10} 个文件")
        else:
            result = importer.import_directory(path, recursive=args.recursive)
            print(f"\n📊 导入结果:")
            print(f"✅ 成功: {result['success']} 个文件")
            print(f"❌ 失败: {result['failed']} 个文件")
    
    else:
        print(f"❌ 无效的路径类型: {path}")
    
    # 显示知识库统计
    doc_count = importer.kb_manager.get_document_count()
    print(f"\n📚 当前知识库文档总数: {doc_count}")

if __name__ == "__main__":
    main()