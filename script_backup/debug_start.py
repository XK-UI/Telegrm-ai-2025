#!/usr/bin/env python3
import sys
import os
import subprocess
import traceback

def check_environment():
    print("=== Telegram AI Support System Debug ===")
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    print(f"Working directory: {os.getcwd()}")
    
    # 检查requirements.txt中的包
    print("\n=== Checking Dependencies ===")
    requirements_file = "requirements.txt"
    if os.path.exists(requirements_file):
        with open(requirements_file, 'r') as f:
            packages = f.readlines()
        
        for package in packages:
            package = package.strip()
            if package and not package.startswith('#'):
                try:
                    __import__(package.split('==')[0])
                    print(f"✅ {package}")
                except ImportError:
                    print(f"❌ {package} - NOT FOUND")
    else:
        print("requirements.txt not found!")

def run_application():
    print("\n=== Starting Application ===")
    try:
        # 先运行init_db.py
        print("Initializing database...")
        result = subprocess.run([sys.executable, "init_db.py"], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Database init failed: {result.stderr}")
        else:
            print("✅ Database initialized")
        
        # 启动主应用
        print("Starting Flask application...")
        import app
        app.app.run(host='0.0.0.0', port=8888, debug=True)
        
    except Exception as e:
        print(f"Error starting application: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    check_environment()
    run_application()