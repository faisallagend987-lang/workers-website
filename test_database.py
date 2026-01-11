# test_database.py - Database Testing Script
from app import app, db, Worker, AdminUser
from datetime import datetime

with app.app_context():
    print("=== DATABASE TESTING ===")
    
    # 1. Check if tables exist
    print("1. Checking tables...")
    print(f"   Workers table exists: {'workers' in [table.name for table in db.metadata.tables.values()]}")
    print(f"   AdminUsers table exists: {'admin_users' in [table.name for table in db.metadata.tables.values()]}")
    print(f"   Payments table exists: {'payments' in [table.name for table in db.metadata.tables.values()]}")
    
    # 2. Count records
    print("\n2. Counting records...")
    worker_count = Worker.query.count()
    admin_count = AdminUser.query.count()
    print(f"   Total workers: {worker_count}")
    print(f"   Total admin users: {admin_count}")
    
    # 3. Add sample worker (if none exist)
    if worker_count == 0:
        print("\n3. Adding sample workers...")
        sample_workers = [
            Worker(name="Rajesh Kumar", skill="Plumber", area="Kothrud", phone="9876543210"),
            Worker(name="Sanjay Patil", skill="Electrician", area="Hinjewadi", phone="8765432109"),
            Worker(name="Vikram Singh", skill="Painter", area="Wakad", phone="7654321098")
        ]
        for worker in sample_workers:
            db.session.add(worker)
        db.session.commit()
        print(f"   Added {len(sample_workers)} sample workers")
    
    # 4. Display workers
    print("\n4. Listing workers...")
    workers = Worker.query.all()
    for worker in workers:
        print(f"   - {worker.name} ({worker.skill}) - {worker.area}")
    
    # 5. Display admin users
    print("\n5. Listing admin users...")
    admins = AdminUser.query.all()
    for admin in admins:
        print(f"   - {admin.username}")
    
    print("\n=== DATABASE TEST COMPLETE ===")