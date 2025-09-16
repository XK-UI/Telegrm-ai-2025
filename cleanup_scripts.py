import os
import shutil
from pathlib import Path

def find_startup_scripts():
    """查找所有启动脚本"""
    startup_scripts = []
    
    # 定义要搜索的目录
    search_dirs = [
        "telegram_ai_support/scripts",
        "telegram_ai_support",
        "mvp_telegram_bot/scripts"
    ]
    
    # 定义启动脚本的模式
    startup_patterns = [
        "start*.bat", "start*.py", "run*.bat", "run*.py", "deploy*.bat", 
        "quick*.bat", "*start*.py", "*start*.bat"
    ]
    
    for search_dir in search_dirs:
        if os.path.exists(search_dir):
            dir_path = Path(search_dir)
            for pattern in startup_patterns:
                for file_path in dir_path.glob(pattern):
                    if file_path.is_file():
                        startup_scripts.append(str(file_path))
    
    return startup_scripts

def analyze_scripts(scripts):
    """分析脚本内容和用途"""
    script_analysis = {}
    
    for script_path in scripts:
        try:
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 分析脚本类型和用途
            analysis = {
                'path': script_path,
                'size': os.path.getsize(script_path),
                'lines': len(content.splitlines()),
                'type': 'unknown',
                'purpose': 'unknown',
                'keep': True,  # 默认保留
                'reason': ''
            }
            
            # 判断脚本类型
            if script_path.endswith('.bat'):
                analysis['type'] = 'batch'
            elif script_path.endswith('.py'):
                analysis['type'] = 'python'
            
            # 分析用途
            content_lower = content.lower()
            
            if 'python' in content_lower and ('app.py' in content_lower or 'bot.py' in content_lower):
                analysis['purpose'] = 'bot_launcher'
            elif 'flask' in content_lower or 'app.py' in content_lower:
                analysis['purpose'] = 'web_server'
            elif 'test' in content_lower:
                analysis['purpose'] = 'testing'
            elif 'debug' in content_lower:
                analysis['purpose'] = 'debugging'
            elif 'deploy' in content_lower:
                analysis['purpose'] = 'deployment'
            elif len(content.strip()) < 50:
                analysis['purpose'] = 'simple_wrapper'
                analysis['keep'] = False
                analysis['reason'] = '内容过于简单，可能是重复脚本'
            
            script_analysis[script_path] = analysis
            
        except Exception as e:
            print(f"分析脚本 {script_path} 时出错: {e}")
    
    return script_analysis

def recommend_cleanup(analysis):
    """推荐清理方案"""
    recommendations = {
        'keep': [],
        'remove': [],
        'merge': []
    }
    
    # 按用途分组
    by_purpose = {}
    for script_path, info in analysis.items():
        purpose = info['purpose']
        if purpose not in by_purpose:
            by_purpose[purpose] = []
        by_purpose[purpose].append((script_path, info))
    
    # 生成建议
    for purpose, scripts in by_purpose.items():
        if len(scripts) == 1:
            # 单个脚本，检查是否需要保留
            script_path, info = scripts[0]
            if info['keep']:
                recommendations['keep'].append(script_path)
            else:
                recommendations['remove'].append(script_path)
        
        elif len(scripts) > 1:
            # 多个同类脚本，建议合并或删除重复
            if purpose == 'simple_wrapper':
                # 简单包装脚本，只保留一个最新的
                scripts.sort(key=lambda x: os.path.getmtime(x[0]), reverse=True)
                recommendations['keep'].append(scripts[0][0])
                for script_path, _ in scripts[1:]:
                    recommendations['remove'].append(script_path)
            
            elif purpose == 'bot_launcher':
                # 机器人启动脚本，建议合并
                recommendations['merge'].extend([s[0] for s, _ in scripts])
            
            else:
                # 其他情况，保留最新的
                scripts.sort(key=lambda x: os.path.getmtime(x[0]), reverse=True)
                recommendations['keep'].append(scripts[0][0])
                for script_path, _ in scripts[1:]:
                    recommendations['remove'].append(script_path)
    
    return recommendations

def create_unified_launcher():
    """创建统一的启动脚本"""
    launcher_content = '''@echo off
chcp 65001 > nul
echo ====================================
echo     AI客服系统统一启动器
echo ====================================
echo.
echo 请选择要启动的服务:
echo 1. 简化版Telegram机器人 (推荐)
echo 2. Web管理后台
echo 3. 知识库迁移工具
echo 4. 退出
echo.
set /p choice=请输入选择 (1-4): 

if "%choice%"=="1" (
    echo 启动简化版Telegram机器人...
    python simple_telegram_bot.py
) else if "%choice%"=="2" (
    echo 启动Web管理后台...
    cd telegram_ai_support\scripts
    python app.py
) else if "%choice%"=="3" (
    echo 运行知识库迁移工具...
    python migrate_knowledge_base.py
    pause
) else if "%choice%"=="4" (
    echo 退出...
    exit
) else (
    echo 无效选择，请重新运行脚本
    pause
)
'''
    
    with open('start_ai_service.bat', 'w', encoding='utf-8') as f:
        f.write(launcher_content)
    
    print("已创建统一启动脚本: start_ai_service.bat")

def backup_scripts(scripts_to_remove):
    """备份要删除的脚本"""
    backup_dir = "script_backup"
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    for script_path in scripts_to_remove:
        try:
            filename = os.path.basename(script_path)
            backup_path = os.path.join(backup_dir, filename)
            
            # 如果备份文件已存在，添加数字后缀
            counter = 1
            while os.path.exists(backup_path):
                name, ext = os.path.splitext(filename)
                backup_path = os.path.join(backup_dir, f"{name}_{counter}{ext}")
                counter += 1
            
            shutil.copy2(script_path, backup_path)
            print(f"已备份: {script_path} -> {backup_path}")
            
        except Exception as e:
            print(f"备份脚本 {script_path} 时出错: {e}")

def cleanup_startup_scripts():
    """清理启动脚本"""
    print("正在扫描启动脚本...")
    
    # 查找所有启动脚本
    scripts = find_startup_scripts()
    print(f"找到 {len(scripts)} 个启动脚本")
    
    if not scripts:
        print("没有找到启动脚本")
        return
    
    # 分析脚本
    print("\n正在分析脚本...")
    analysis = analyze_scripts(scripts)
    
    # 显示分析结果
    print("\n=== 脚本分析结果 ===")
    for script_path, info in analysis.items():
        print(f"\n文件: {script_path}")
        print(f"  类型: {info['type']}")
        print(f"  用途: {info['purpose']}")
        print(f"  大小: {info['size']} 字节")
        print(f"  行数: {info['lines']}")
        if not info['keep']:
            print(f"  建议: 删除 ({info['reason']})")
    
    # 生成清理建议
    recommendations = recommend_cleanup(analysis)
    
    print("\n=== 清理建议 ===")
    print(f"保留脚本 ({len(recommendations['keep'])} 个):")
    for script in recommendations['keep']:
        print(f"  ✓ {script}")
    
    print(f"\n删除脚本 ({len(recommendations['remove'])} 个):")
    for script in recommendations['remove']:
        print(f"  ✗ {script}")
    
    if recommendations['merge']:
        print(f"\n建议合并 ({len(recommendations['merge'])} 个):")
        for script in recommendations['merge']:
            print(f"  ≈ {script}")
    
    # 询问是否执行清理
    print("\n是否执行清理操作？")
    choice = input("输入 'yes' 确认，其他任意键取消: ").lower().strip()
    
    if choice == 'yes':
        # 备份要删除的脚本
        if recommendations['remove']:
            print("\n正在备份脚本...")
            backup_scripts(recommendations['remove'])
        
        # 删除脚本
        print("\n正在删除脚本...")
        for script_path in recommendations['remove']:
            try:
                os.remove(script_path)
                print(f"已删除: {script_path}")
            except Exception as e:
                print(f"删除 {script_path} 时出错: {e}")
        
        # 创建统一启动脚本
        print("\n正在创建统一启动脚本...")
        create_unified_launcher()
        
        print("\n清理完成！")
        print("\n建议使用新的统一启动脚本: start_ai_service.bat")
    
    else:
        print("清理操作已取消")

if __name__ == "__main__":
    cleanup_startup_scripts()