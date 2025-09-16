#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速启动脚本
"""

import sys
import subprocess
from pathlib import Path

def main():
    """快速启动"""
    project_root = Path(__file__).parent
    
    print("🚀 Telegram AI客服机器人 - 快速启动")
    print("=" * 40)
    
    # 检查是否有参数
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "setup":
            # 运行环境设置
            print("🔧 运行环境设置...")
            subprocess.run([sys.executable, str(project_root / "scripts" / "setup.py")])
            return
        
        elif command == "migrate":
            # 运行数据迁移
            print("🔄 运行数据迁移...")
            if len(sys.argv) < 4:
                print("用法: python run.py migrate <类型> <源路径>")
                print("类型: sqlite, json, conversations")
                return
            
            migrate_type = sys.argv[2]
            source_path = sys.argv[3]
            
            cmd = [sys.executable, str(project_root / "scripts" / "migrate.py"), 
                   migrate_type, "--source", source_path, "--backup"]
            subprocess.run(cmd)
            return
        
        elif command == "status":
            # 检查状态
            print("📊 检查系统状态...")
            subprocess.run([sys.executable, str(project_root / "scripts" / "start.py"), "status"])
            return
        
        elif command == "help":
            print_help()
            return
    
    # 默认启动机器人
    print("🤖 启动机器人...")
    subprocess.run([sys.executable, str(project_root / "main.py")])

def print_help():
    """显示帮助信息"""
    help_text = """
🤖 Telegram AI客服机器人 - MVP版本

用法:
  python run.py [命令]

命令:
  (无参数)     启动机器人
  setup        运行环境设置
  migrate      数据迁移
  status       检查系统状态
  help         显示此帮助

示例:
  python run.py                           # 启动机器人
  python run.py setup                     # 环境设置
  python run.py migrate sqlite old.db     # 从SQLite迁移
  python run.py migrate json ./data/      # 从JSON文件迁移
  python run.py status                    # 检查状态

更多信息请查看 README.md
"""
    print(help_text)

if __name__ == "__main__":
    main()