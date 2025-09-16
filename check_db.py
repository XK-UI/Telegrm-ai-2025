import sqlite3

def check_database():
    conn = sqlite3.connect('telegram_ai_support/telegram_ai.db')
    cursor = conn.cursor()
    
    # 获取所有表名
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("数据库表:", [table[0] for table in tables])
    
    # 检查kb_files表结构
    cursor.execute("PRAGMA table_info(kb_files);")
    kb_files_info = cursor.fetchall()
    print("\nkb_files表结构:")
    for column in kb_files_info:
        print(f"  {column[1]} ({column[2]})")
    
    # 检查kb_chunks表结构
    cursor.execute("PRAGMA table_info(kb_chunks);")
    kb_chunks_info = cursor.fetchall()
    print("\nkb_chunks表结构:")
    for column in kb_chunks_info:
        print(f"  {column[1]} ({column[2]})")
    
    # 检查记录数
    cursor.execute("SELECT COUNT(*) FROM kb_chunks;")
    kb_chunks_count = cursor.fetchone()[0]
    print(f"\nkb_chunks表记录数: {kb_chunks_count}")
    
    cursor.execute("SELECT COUNT(*) FROM kb_files;")
    kb_files_count = cursor.fetchone()[0]
    print(f"kb_files表记录数: {kb_files_count}")
    
    conn.close()
    print("数据库检查完成")

if __name__ == '__main__':
    check_database()