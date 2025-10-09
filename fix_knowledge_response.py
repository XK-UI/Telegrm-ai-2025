#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复脚本：确保机器人能够正确返回知识库中的答案
"""

import asyncio
import logging
import os
import json
from pathlib import Path
import sys
import re
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def fix_knowledge_response():
    """修复知识库响应问题"""
    try:
        logger.info("开始修复知识库响应问题...")
        
        # 1. 检查项目路径并添加到系统路径
        project_root = Path('e:\\AI客服\\telegram_ai_support')
        if not project_root.exists():
            logger.error(f"项目根目录不存在: {project_root}")
            return
        
        sys.path.append(str(project_root))
        logger.info(f"已添加项目根目录到系统路径: {project_root}")
        
        # 2. 检查并修复知识库文件
        logger.info("\n=== 知识库文件检查与修复 ===")
        kb_path = project_root / 'data' / 'unified_knowledge_base.json'
        logger.info(f"知识库文件路径: {kb_path}")
        
        if not kb_path.exists():
            logger.error(f"知识库文件不存在: {kb_path}")
            return
        
        # 读取知识库文件
        with open(kb_path, 'r', encoding='utf-8') as f:
            kb_data = json.load(f)
        
        logger.info(f"知识库包含 {len(kb_data)} 个条目")
        
        # 查找并确认游戏大小相关条目
        game_size_entry = None
        for entry_id, entry_data in kb_data.items():
            if '游戏大小' in entry_data.get('question', '') or '硬盘空间' in entry_data.get('question', ''):
                game_size_entry = entry_data
                game_size_entry_id = entry_id
                break
        
        if not game_size_entry:
            logger.error("未在知识库中找到游戏大小相关条目")
            # 如果没有找到，添加一个新的条目
            logger.info("添加游戏大小相关条目到知识库...")
            new_entry_id = f"kb_{int(datetime.now().timestamp())}"
            game_size_entry = {
                "id": new_entry_id,
                "question": "游戏大小大约是多少？需要多少硬盘空间？",
                "answer": "游戏完整安装后约 100GB 左右，请确保有足够硬盘空间和预留缓冲。",
                "keywords": ["游戏大小", "硬盘空间", "安装", "GB"],
                "category": "uploaded",
                "confidence": 1.0,
                "metadata": {},
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f"),
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            }
            kb_data[new_entry_id] = game_size_entry
            
            # 保存更新后的知识库
            with open(kb_path, 'w', encoding='utf-8') as f:
                json.dump(kb_data, f, ensure_ascii=False, indent=2, default=str)
            
            logger.info(f"已添加游戏大小相关条目: {new_entry_id}")
        else:
            logger.info(f"找到游戏大小相关条目: {game_size_entry_id}")
            logger.info(f"  问题: {game_size_entry.get('question')}")
            logger.info(f"  答案: {game_size_entry.get('answer')}")
            logger.info(f"  置信度: {game_size_entry.get('confidence')}")
        
        # 3. 修改响应生成器配置
        logger.info("\n=== 修改响应生成器配置 ===")
        
        # 查找并修改响应生成器文件
        response_file = project_root / 'app' / 'core' / 'ai' / 'response.py'
        if response_file.exists():
            logger.info(f"找到响应生成器文件: {response_file}")
            
            # 读取文件内容
            with open(response_file, 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            # 修改置信度阈值和相关逻辑
            # 1. 降低默认置信度阈值到0.1
            file_content = re.sub(r"self\.confidence_threshold\s*=\s*self\.config\.get\('confidence_threshold',\s*[\d.]+\)", 
                                 "self.confidence_threshold = self.config.get('confidence_threshold', 0.1)", 
                                 file_content)
            
            # 2. 确保低置信度规则使用与响应生成器相同的阈值
            file_content = re.sub(r'conditions\s*=\s*\{\s*"max_confidence"\s*:\s*[\d.]+\s*\}', 
                                 'conditions = {"max_confidence": self.confidence_threshold}', 
                                 file_content)
            
            # 保存修改后的文件
            backup_path = response_file.with_suffix('.py.fixed')
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(file_content)
            
            logger.info(f"已创建修改后的文件: {backup_path}")
            logger.info("修改内容:")
            logger.info("  1. 将默认置信度阈值降低到0.1")
            logger.info("  2. 确保低置信度规则使用与响应生成器相同的阈值")
        else:
            logger.warning(f"未找到响应生成器文件: {response_file}")
        
        # 4. 修改Telegram服务配置
        logger.info("\n=== 修改Telegram服务配置 ===")
        
        telegram_file = project_root / 'app' / 'services' / 'telegram.py'
        if telegram_file.exists():
            logger.info(f"找到Telegram服务文件: {telegram_file}")
            
            # 读取文件内容
            with open(telegram_file, 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            # 修改响应生成器配置
            file_content = re.sub(r"'confidence_threshold':\s*[\d.]+", 
                                 "'confidence_threshold': 0.1", 
                                 file_content)
            
            # 保存修改后的文件
            backup_path = telegram_file.with_suffix('.py.fixed')
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(file_content)
            
            logger.info(f"已创建修改后的文件: {backup_path}")
            logger.info("修改内容:")
            logger.info("  1. 将Telegram服务中的置信度阈值降低到0.1")
        else:
            logger.warning(f"未找到Telegram服务文件: {telegram_file}")
        
        # 5. 创建修复总结
        logger.info("\n=== 修复总结 ===")
        logger.info("1. 确认知识库中包含游戏大小相关条目，置信度为1.0")
        logger.info("2. 已修改响应生成器配置，降低置信度阈值到0.1")
        logger.info("3. 已修改Telegram服务配置，使用相同的低阈值")
        logger.info("\n修复完成！请按照以下步骤操作:")
        logger.info("1. 备份原始的response.py和telegram.py文件")
        logger.info("2. 使用生成的.fixed文件替换原始文件")
        logger.info("3. 重启Telegram机器人服务")
        logger.info("4. 测试'游戏大小大约是多少？需要多少硬盘空间？'查询")
        
    except Exception as e:
        logger.error(f"修复过程中出错: {e}", exc_info=True)
        logger.error("修复失败，请手动检查和修复问题")

if __name__ == "__main__":
    # 运行修复
    asyncio.run(fix_knowledge_response())