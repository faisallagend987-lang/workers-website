import sqlite3

# Connect to database
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

try:
    # Check if payments table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='payments'")
    if cursor.fetchone():
        print("Payments table exists. Adding missing columns...")
        
        # Check which columns are missing
        cursor.execute("PRAGMA table_info(payments)")
        columns = [row[1] for row in cursor.fetchall()]
        print("Existing columns:", columns)
        
        # Add missing columns
        if 'razorpay_signature' not in columns:
            cursor.execute("ALTER TABLE payments ADD COLUMN razorpay_signature TEXT")
            print("Added razorpay_signature column")
            
        if 'razorpay_order_id' not in columns:
            cursor.execute("ALTER TABLE payments ADD COLUMN razorpay_order_id TEXT UNIQUE")
            print("Added razorpay_order_id column")
            
        if 'razorpay_payment_id' not in columns:
            cursor.execute("ALTER TABLE payments ADD COLUMN razorpay_payment_id TEXT")
            print("Added razorpay_payment_id column")
            
        if 'amount' not in columns:
            cursor.execute("ALTER TABLE payments ADD COLUMN amount INTEGER")
            print("Added amount column")
            
        if 'status' not in columns:
            cursor.execute("ALTER TABLE payments ADD COLUMN status TEXT DEFAULT 'created'")
            print("Added status column")
            
        if 'updated_at' not in columns:
            cursor.execute("ALTER TABLE payments ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            print("Added updated_at column")
        
    else:
        print("Payments table doesn't exist. It will be created when app runs.")
        
    conn.commit()
    print("✅ Database updated successfully!")
    
except Exception as e:
    print(f"❌ Error updating database: {e}")
    conn.rollback()
    
finally:
    conn.close()