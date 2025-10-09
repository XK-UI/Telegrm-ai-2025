#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查Telegram机器人服务实际使用的知识库文件状态
"""

import os
import json
import sys
from pathlib import Path
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_knowledge_base():
    """检查知识库文件状态"""
    logger.info("开始检查知识库文件状态...")
    
    # 获取当前工作目录
    current_dir = os.getcwd()
    logger.info(f"当前工作目录: {current_dir}")
    
    # 检查可能的知识库文件路径
    possible_paths = [
        # 从服务日志中的错误信息看，它在当前目录下寻找data/unified_knowledge_base.json
        Path('data') / 'unified_knowledge_base.json',
        # 项目中的实际知识库路径
        Path('telegram_ai_support') / 'data' / 'unified_knowledge_base.json'
    ]
    
    found_paths = []
    for path in possible_paths:
        abs_path = Path(current_dir) / path
        if abs_path.exists():
            logger.info(f"找到知识库文件: {abs_path}")
            found_paths.append(abs_path)
        else:
            logger.warning(f"未找到知识库文件: {abs_path}")
    
    if not found_paths:
        logger.error("未找到任何知识库文件！")
        return
    
    # 检查每个找到的知识库文件内容
    for kb_path in found_paths:
        logger.info(f"\n检查知识库文件内容: {kb_path}")
        
        try:
            with open(kb_path, 'r', encoding='utf-8') as f:
                kb_data = json.load(f)
            
            logger.info(f"知识库文件包含 {len(kb_data)} 个条目")
            
            # 搜索游戏大小相关条目
            game_size_entries = []
            for entry_id, entry_data in kb_data.items():
                question = entry_data.get('question', '')
                answer = entry_data.get('answer', '')
                if '游戏大小' in question or '硬盘空间' in question or '游戏大小' in answer or '硬盘空间' in answer:
                    game_size_entries.append((entry_id, entry_data))
            
            if game_size_entries:
                logger.info(f"找到 {len(game_size_entries)} 个游戏大小相关条目:")
                for entry_id, entry_data in game_size_entries:
                    logger.info(f"  ID: {entry_id}")
                    logger.info(f"  问题: {entry_data.get('question')}")
                    logger.info(f"  答案: {entry_data.get('answer')}")
                    logger.info(f"  置信度: {entry_data.get('confidence')}")
                    logger.info(f"  关键词: {entry_data.get('keywords')}")
            else:
                logger.warning("未找到游戏大小相关条目")
            
        except Exception as e:
            logger.error(f"读取知识库文件时出错: {e}")
    
    # 检查服务配置文件
    config_file = Path('telegram_ai_support') / 'app' / 'config.py'
    if config_file.exists():
        logger.info(f"\n检查配置文件: {config_file}")
        with open(config_file, 'r', encoding='utf-8') as f:
            config_content = f.read()
        
        # 查找知识库相关配置
        for line in config_content.split('\n'):
            if 'KNOWLEDGE_BASE' in line.upper() or 'KB_PATH' in line.upper() or 'knowledge' in line.lower():
                logger.info(f"  配置行: {line.strip()}")
    
    # 检查修复后的文件
    logger.info("\n检查修复后的文件状态:")
    
    response_file = Path('telegram_ai_support') / 'app' / 'core' / 'ai' / 'response.py'
    if response_file.exists():
        with open(response_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查置信度阈值设置
        if 'confidence_threshold' in content:
            logger.info(f"响应生成器文件中包含置信度阈值设置")
        else:
            logger.warning(f"响应生成器文件中未找到置信度阈值设置")
    
    # 提供修复建议
    logger.info("\n=== 修复建议 ===")
    logger.info("1. 如果服务在错误的路径查找知识库文件，可以创建符号链接或复制文件")
    logger.info("   mklink /D data telegram_ai_support\data")
    logger.info("2. 或者修改服务配置，指定正确的知识库文件路径")
    logger.info("3. 确保知识库文件中包含游戏大小相关条目")

if __name__ == "__main__":
    check_knowledge_base()