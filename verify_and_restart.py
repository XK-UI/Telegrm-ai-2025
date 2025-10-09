#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证知识库文件复制结果并重启服务
"""

import os
import sys
import time
from pathlib import Path
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def verify_and_restart():
    """验证知识库文件复制结果并重启服务"""
    logger.info("开始验证知识库文件复制结果...")
    
    # 检查目标路径的知识库文件是否存在
    target_kb_path = Path('data') / 'unified_knowledge_base.json'
    if not target_kb_path.exists():
        logger.error(f"知识库文件复制失败: {target_kb_path} 不存在")
        return
    
    # 检查文件大小
    file_size = os.path.getsize(target_kb_path)
    logger.info(f"知识库文件已成功复制到 {target_kb_path}，文件大小: {file_size} 字节")
    
    # 重启服务
    logger.info("\n现在需要重启Telegram机器人服务来使更改生效")
    logger.info("请按照以下步骤操作：")
    logger.info("1. 停止当前运行的Telegram机器人服务")
    logger.info("2. 重新启动Telegram机器人服务")
    logger.info("\n重启后，服务将能够访问正确的知识库文件，")
    logger.info("游戏大小相关的查询应该能够得到正确的响应。")

if __name__ == "__main__":
    verify_and_restart()