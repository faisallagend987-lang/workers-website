# reset_database.py
import os
import sys
import sqlite3

def reset_database():
    print("🧹 Resetting database...")
    
    # Delete database files
    db_files = [
        'database.db',
        'instance/database.db',
        'backend/database.db'
    ]
    
    deleted = False
    for db_file in db_files:
        if os.path.exists(db_file):
            os.remove(db_file)
            print(f"✅ Deleted: {db_file}")
            deleted = True
    
    if not deleted:
        print("ℹ️  No database files found")
    
    # Also delete any migration folders
    import shutil
    if os.path.exists('migrations'):
        shutil.rmtree('migrations')
        print("✅ Deleted migrations folder")
    
    print("\n✅ Database reset complete!")
    print("Now run: python app.py")

if __name__ == '__main__':
    reset_database()