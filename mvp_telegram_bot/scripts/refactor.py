#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重构脚本 - 将现有系统迁移到MVP版本
"""

import os
import sys
import json
import sqlite3
import shutil
import yaml
from pathlib import Path
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 延迟导入，避免配置错误
try:
    from knowledge.kb_manager import KnowledgeBaseManager
except ImportError:
    KnowledgeBaseManager = None

try:
    from bot.config import Config
except Exception:
    # 如果配置加载失败，使用默认路径
    class Config:
        DATA_DIR = project_root / "data"
        KNOWLEDGE_FILE = project_root / "data" / "knowledge.json"
        CONVERSATIONS_FILE = project_root / "data" / "conversations.json"

class SystemRefactor:
    """系统重构器"""
    
    def __init__(self, source_dir: str = None):
        self.source_dir = Path(source_dir) if source_dir else Path("e:/AI客服/telegram_ai_support")
        self.target_dir = project_root
        self.backup_dir = self.target_dir / "backup" / datetime.now().strftime("%Y%m%d_%H%M%S")
        
        print(f"🔄 系统重构器")
        print(f"   源目录: {self.source_dir}")
        print(f"   目标目录: {self.target_dir}")
        print(f"   备份目录: {self.backup_dir}")
    
    def backup_existing_data(self):
        """备份现有数据"""
        print("\n📦 备份现有数据...")
        
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # 备份MVP目录中的现有文件
        files_to_backup = [
            Config.KNOWLEDGE_FILE,
            Config.CONVERSATIONS_FILE,
            self.target_dir / ".env"
        ]
        
        backed_up = 0
        for file_path in files_to_backup:
            if file_path.exists():
                backup_file = self.backup_dir / file_path.name
                shutil.copy2(file_path, backup_file)
                backed_up += 1
                print(f"   ✅ {file_path.name}")
        
        print(f"📦 已备份 {backed_up} 个文件")
        return self.backup_dir
    
    def migrate_environment_config(self):
        """迁移环境配置"""
        print("\n🔧 迁移环境配置...")
        
        source_env = self.source_dir / ".env.example"
        target_env = self.target_dir / ".env"
        
        if source_env.exists():
            # 读取源配置
            with open(source_env, 'r', encoding='utf-8') as f:
                source_content = f.read()
            
            # 创建新的环境配置
            new_config = []
            new_config.append("# Telegram AI客服机器人 - MVP版本配置")
            new_config.append("# 从现有系统迁移")
            new_config.append("")
            
            # 提取Telegram配置
            for line in source_content.split('\n'):
                if 'TELEGRAM_BOT_TOKEN' in line:
                    new_config.append(line)
                elif 'SSL_VERIFY' in line:
                    new_config.append(line)
                elif 'REQUEST_TIMEOUT' in line:
                    new_config.append(line)
                elif 'CONNECT_TIMEOUT' in line:
                    new_config.append(line)
            
            # 添加LLM配置
            new_config.extend([
                "",
                "# LLM API配置",
                "LLM_API_KEY=your_deepseek_api_key_here",
                "LLM_BASE_URL=https://api.deepseek.com",
                "LLM_MODEL=deepseek-chat",
                "",
                "# Bot设置",
                "BOT_MODE=polling",
                "BOT_USERNAME=your_bot_username",
                "WEBHOOK_URL=https://your-domain.com/webhook",
                "WEBHOOK_PORT=8443",
                "",
                "# 日志配置",
                "LOG_LEVEL=INFO",
                "LOG_FILE=logs/bot.log",
                "",
                "# 数据存储",
                "DATA_DIR=data",
                "KNOWLEDGE_FILE=data/knowledge.json",
                "CONVERSATIONS_FILE=data/conversations.json"
            ])
            
            # 写入新配置
            with open(target_env, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new_config))
            
            print("   ✅ 环境配置已迁移")
        else:
            print("   ⚠️ 源环境配置不存在，使用默认配置")
    
    def migrate_knowledge_base(self):
        """迁移知识库数据"""
        print("\n📚 迁移知识库数据...")
        
        # 查找SQLite数据库
        db_files = list(self.source_dir.glob('*.db'))
        
        if not db_files:
            print("   ⚠️ 未找到SQLite数据库文件")
            return False
        
        db_file = db_files[0]  # 使用第一个找到的数据库
        print(f"   📄 使用数据库: {db_file.name}")
        
        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            
            # 查询所有表
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [table[0] for table in cursor.fetchall()]
            print(f"   📋 数据表: {tables}")
            
            documents = []
            
            # 尝试不同的查询策略
            queries_to_try = [
                ("documents", "SELECT id, title, content, keywords FROM documents"),
                ("knowledge_base", "SELECT id, title, content, tags as keywords FROM knowledge_base"),
                ("kb_documents", "SELECT id, title, content, keywords FROM kb_documents"),
                ("qa_pairs", "SELECT id, question as title, answer as content, '' as keywords FROM qa_pairs")
            ]
            
            for table_name, query in queries_to_try:
                if table_name in tables:
                    try:
                        cursor.execute(query)
                        rows = cursor.fetchall()
                        
                        if rows:
                            print(f"   ✅ 从表 {table_name} 提取 {len(rows)} 条记录")
                            
                            for row in rows:
                                doc_id, title, content, keywords = row
                                
                                # 处理关键词
                                if keywords:
                                    if isinstance(keywords, str):
                                        keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]
                                    else:
                                        keyword_list = []
                                else:
                                    keyword_list = []
                                
                                document = {
                                    "id": f"migrated_{doc_id}",
                                    "title": title or "未命名文档",
                                    "content": content or "",
                                    "keywords": keyword_list,
                                    "created_at": datetime.now().isoformat(),
                                    "migrated_from": "sqlite",
                                    "original_id": str(doc_id)
                                }
                                
                                documents.append(document)
                            
                            break
                    
                    except sqlite3.Error as e:
                        print(f"   ⚠️ 查询表 {table_name} 失败: {e}")
                        continue
            
            conn.close()
            
            if documents:
                # 保存到JSON文件
                output_data = {"documents": documents}
                
                Config.KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
                
                with open(Config.KNOWLEDGE_FILE, 'w', encoding='utf-8') as f:
                    json.dump(output_data, f, ensure_ascii=False, indent=2)
                
                print(f"   ✅ 成功迁移 {len(documents)} 个文档")
                return True
            else:
                print("   ⚠️ 未找到可迁移的知识库数据")
                return False
        
        except Exception as e:
            print(f"   ❌ 迁移知识库失败: {e}")
            return False
    
    def migrate_system_config(self):
        """迁移系统配置"""
        print("\n⚙️ 迁移系统配置...")
        
        config_file = self.source_dir / "config" / "system_config.yaml"
        
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    old_config = yaml.safe_load(f)
                
                # 创建新的配置文件
                new_config_file = self.target_dir / "config.json"
                
                # 转换配置格式
                new_config = {
                    "similarity_threshold": old_config.get('similarity_thresholds', {}).get('medium', 0.15),
                    "search_weights": old_config.get('search_weights', {
                        "vector": 0.7,
                        "keyword": 0.2,
                        "tfidf": 0.1
                    }),
                    "response_config": old_config.get('response_config', {
                        "max_context_length": 2000,
                        "temperature": 0.7,
                        "max_tokens": 500
                    }),
                    "migrated_from": "system_config.yaml",
                    "migration_date": datetime.now().isoformat()
                }
                
                with open(new_config_file, 'w', encoding='utf-8') as f:
                    json.dump(new_config, f, ensure_ascii=False, indent=2)
                
                print("   ✅ 系统配置已迁移")
                return True
            
            except Exception as e:
                print(f"   ❌ 迁移系统配置失败: {e}")
                return False
        else:
            print("   ⚠️ 未找到系统配置文件")
            return False
    
    def create_migration_summary(self):
        """创建迁移摘要"""
        print("\n📋 创建迁移摘要...")
        
        summary = {
            "migration_info": {
                "date": datetime.now().isoformat(),
                "source_dir": str(self.source_dir),
                "target_dir": str(self.target_dir),
                "backup_dir": str(self.backup_dir)
            },
            "migrated_components": {
                "environment_config": True,
                "knowledge_base": True,
                "system_config": True
            },
            "next_steps": [
                "检查 .env 文件中的配置",
                "验证知识库数据",
                "测试机器人功能",
                "配置LLM API密钥"
            ]
        }
        
        summary_file = self.target_dir / "migration_summary.json"
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        print(f"   ✅ 迁移摘要已保存: {summary_file}")
    
    def run_refactor(self):
        """执行完整重构"""
        print("🚀 开始系统重构...")
        print("=" * 50)
        
        try:
            # 1. 备份现有数据
            self.backup_existing_data()
            
            # 2. 迁移环境配置
            self.migrate_environment_config()
            
            # 3. 迁移知识库
            self.migrate_knowledge_base()
            
            # 4. 迁移系统配置
            self.migrate_system_config()
            
            # 5. 创建迁移摘要
            self.create_migration_summary()
            
            print("\n🎉 重构完成！")
            print("\n📋 后续步骤:")
            print("1. 编辑 .env 文件，配置LLM API密钥")
            print("2. 运行 python run.py status 检查系统状态")
            print("3. 运行 python run.py 启动机器人")
            print("4. 测试机器人功能")
            
            return True
        
        except Exception as e:
            print(f"\n❌ 重构失败: {e}")
            import traceback
            traceback.print_exc()
            return False

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="系统重构工具")
    parser.add_argument('--source', default="e:/AI客服/telegram_ai_support",
                       help='源系统目录路径')
    parser.add_argument('--backup', action='store_true',
                       help='仅备份现有数据')
    
    args = parser.parse_args()
    
    refactor = SystemRefactor(args.source)
    
    if args.backup:
        refactor.backup_existing_data()
    else:
        refactor.run_refactor()

if __name__ == "__main__":
    main()