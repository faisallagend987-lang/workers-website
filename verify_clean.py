# verify_clean.py
import sqlite3
import os

print("="*50)
print("DATABASE VERIFICATION")
print("="*50)

# Check file exists
if not os.path.exists('database.db'):
    print("❌ database.db file not found!")
    print("👉 Run: python app.py (then Ctrl+C after 5 sec)")
    exit()

# Connect and check
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Count workers
cursor.execute("SELECT COUNT(*) FROM workers")
worker_count = cursor.fetchone()[0]

# Count admins
cursor.execute("SELECT COUNT(*) FROM admin_users")
admin_count = cursor.fetchone()[0]

conn.close()

print(f"\n📊 RESULTS:")
print(f"Workers in database: {worker_count}")
print(f"Admin users in database: {admin_count}")

if worker_count == 0:
    print("\n✅ SUCCESS! Database is clean.")
    print("👉 Next: Create admin panel to add real workers")
else:
    print(f"\n❌ FAILED! Still have {worker_count} demo workers.")
    print("👉 Check app.py file and delete lines 55-62")

print("\n" + "="*50)