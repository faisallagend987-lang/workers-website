# app.py - WITH ADMIN AUTHENTICATION & PAYMENT UNLOCK
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt
import os
import razorpay
import json

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'localworkers-pune-admin-secret-2026')

# Razorpay Configuration
# Get these from: https://dashboard.razorpay.com/app/keys
RAZORPAY_KEY_ID = ' rzp_live_S2SqXHXWV5o6TA'  # Replace with your test key
RAZORPAY_KEY_SECRET = ' rzp_live_S2SqXHXWV5o6TA'   # Replace with your secret key
razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
if 'RENDER' in os.environ:
    # Render PostgreSQL database
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL').replace("postgres://", "postgresql://", 1)
else:
    # Local SQLite
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
# Initialize database
db = SQLAlchemy(app)

# Database Models
class Worker(db.Model):
    __tablename__ = 'workers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    skill = db.Column(db.String(50), nullable=False)
    area = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    added_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Worker {self.name} - {self.skill}>'

class AdminUser(db.Model):
    __tablename__ = 'admin_users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('workers.id'), nullable=False)
    razorpay_order_id = db.Column(db.String(100), unique=True)
    razorpay_payment_id = db.Column(db.String(100))
    razorpay_signature = db.Column(db.String(200))
    amount = db.Column(db.Integer)  # Amount in paise
    status = db.Column(db.String(20), default='created')  # created, pending, success, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    worker = db.relationship('Worker', backref=db.backref('payments', lazy=True))

# Create database tables and setup admin user
def setup_database():
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            
            # Check and recreate payments table if needed
            try:
                # Try to query payments table
                test_payment = Payment.query.first()
            except Exception as e:
                print(f"⚠️  Payments table has issues: {str(e)[:100]}")
                print("Recreating payments table...")
                # Drop payments table
                try:
                    Payment.__table__.drop(db.engine)
                except:
                    pass
                # Recreate all tables
                db.create_all()
            
            # Create default admin user if not exists
            if not AdminUser.query.filter_by(username='admin').first():
                hashed_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
                admin = AdminUser(username='admin', password_hash=hashed_password.decode('utf-8'))
                db.session.add(admin)
                db.session.commit()
                print("✅ Admin user created: username='admin', password='admin123'")
            
            # Get counts
            worker_count = Worker.query.count()
            payment_count = Payment.query.count()
            print(f"📊 Database ready with {worker_count} workers and {payment_count} payments")
            
        except Exception as e:
            print(f"❌ Database setup error: {e}")
            # Try a fresh start
            try:
                db.drop_all()
                db.create_all()
                print("🔄 Fresh database created")
            except Exception as e2:
                print(f"❌ Critical error: {e2}")
setup_database()

# Helper function to check if user is logged in
def is_logged_in():
    return 'admin_logged_in' in session and session['admin_logged_in'] == True

# Login required decorator
def login_required(f):
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            flash('Please login to access admin panel', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Payment Helper Functions
def mask_phone_number(phone):
    """Mask phone number for display"""
    if not phone or len(phone) != 10:
        return phone
    return phone[:2] + '******' + phone[-4:]

def check_payment_status(worker_id):
    """Check if worker has successful payment"""
    payment = Payment.query.filter_by(
        worker_id=worker_id, 
        status='success'
    ).first()
    return payment is not None

# ========== PUBLIC ROUTES ==========

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/workers')
def workers():
    workers_list = Worker.query.filter_by(is_active=True).all()
    
    # Add payment status and masked phone numbers
    for worker in workers_list:
        worker.payment_done = check_payment_status(worker.id)
        if not worker.payment_done:
            worker.display_phone = mask_phone_number(worker.phone)
        else:
            worker.display_phone = worker.phone
    
    if workers_list:
        return render_template('workers.html', 
                             workers=workers_list,
                             razorpay_key_id=RAZORPAY_KEY_ID)
    else:
        return render_template('workers_clean.html')

@app.route('/policy')
def policy():
    return render_template('policy.html')

@app.route('/health')
def health():
    worker_count = Worker.query.count()
    admin_count = AdminUser.query.count()
    payment_count = Payment.query.count()
    return jsonify({
        'status': 'healthy',
        'workers': worker_count,
        'admins': admin_count,
        'payments': payment_count,
        'razorpay_configured': RAZORPAY_KEY_ID != 'rzp_test_YOUR_KEY_ID',
        'admin_panel': 'ready'
    })

# ========== PAYMENT API ROUTES ==========

@app.route('/api/create_order', methods=['POST'])
def create_order():
    """Create Razorpay order"""
    try:
        data = request.json
        worker_id = data.get('worker_id')
        
        if not worker_id:
            return jsonify({'success': False, 'error': 'Worker ID required'})
        
        # Check if worker exists
        worker = Worker.query.get(worker_id)
        if not worker:
            return jsonify({'success': False, 'error': 'Worker not found'})
        
        # Check if already paid
        if check_payment_status(worker_id):
            return jsonify({'success': False, 'error': 'Already unlocked'})
        
        # Amount in paise (₹99 = 9900 paise)
        amount = 9900
        
        # Create Razorpay order
        order_data = {
            'amount': amount,
            'currency': 'INR',
            'payment_capture': '1',  # Auto capture payment
            'notes': {
                'worker_id': worker_id,
                'worker_name': worker.name
            }
        }
        
        order = razorpay_client.order.create(data=order_data)
        
        # Save to database
        payment = Payment(
            worker_id=worker_id,
            razorpay_order_id=order['id'],
            amount=amount,
            status='created'
        )
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'order_id': order['id'],
            'amount': order['amount'],
            'currency': order['currency'],
            'key_id': RAZORPAY_KEY_ID
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/verify_payment', methods=['POST'])
def verify_payment():
    """Verify Razorpay payment signature"""
    try:
        data = request.json
        
        # Get parameters from frontend
        razorpay_payment_id = data.get('razorpay_payment_id')
        razorpay_order_id = data.get('razorpay_order_id')
        razorpay_signature = data.get('razorpay_signature')
        
        if not all([razorpay_payment_id, razorpay_order_id, razorpay_signature]):
            return jsonify({'success': False, 'error': 'Missing payment details'})
        
        # Verify signature
        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }
        
        razorpay_client.utility.verify_payment_signature(params_dict)
        
        # Update payment in database
        payment = Payment.query.filter_by(razorpay_order_id=razorpay_order_id).first()
        if payment:
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.status = 'success'
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Payment verified successfully',
                'worker_id': payment.worker_id,
                'phone': payment.worker.phone
            })
        else:
            return jsonify({'success': False, 'error': 'Order not found'})
            
    except razorpay.errors.SignatureVerificationError:
        return jsonify({'success': False, 'error': 'Invalid payment signature'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/check_payment/<int:worker_id>')
def check_payment(worker_id):
    """Check payment status for a worker"""
    payment_done = check_payment_status(worker_id)
    
    worker = Worker.query.get(worker_id)
    if not worker:
        return jsonify({'success': False, 'error': 'Worker not found'})
    
    phone = worker.phone if payment_done else mask_phone_number(worker.phone)
    
    return jsonify({
        'success': True,
        'payment_done': payment_done,
        'phone': phone,
        'needs_payment': not payment_done,
        'amount': 99 if not payment_done else 0
    })

# ========== ADMIN ROUTES ==========

@app.route('/admin')
def admin_login_page():
    # If already logged in, redirect to dashboard
    if is_logged_in():
        return redirect(url_for('admin_dashboard'))
    return render_template('admin/login.html')

@app.route('/admin/login', methods=['POST'])
def admin_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    
    if not username or not password:
        flash('Username and password are required', 'error')
        return redirect(url_for('admin_login_page'))
    
    # Find admin user
    admin = AdminUser.query.filter_by(username=username).first()
    
    if admin and admin.check_password(password):
        # Login successful
        session['admin_logged_in'] = True
        session['admin_username'] = username
        flash('Login successful!', 'success')
        return redirect(url_for('admin_dashboard'))
    else:
        flash('Invalid username or password', 'error')
        return redirect(url_for('admin_login_page'))

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('admin_login_page'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    worker_count = Worker.query.count()
    recent_workers = Worker.query.order_by(Worker.added_date.desc()).limit(5).all()
    payment_count = Payment.query.filter_by(status='success').count()
    total_revenue = db.session.query(db.func.sum(Payment.amount)).filter_by(status='success').scalar() or 0
    
    return render_template('admin/dashboard.html',
                         worker_count=worker_count,
                         recent_workers=recent_workers,
                         payment_count=payment_count,
                         total_revenue=total_revenue / 100,  # Convert paise to rupees
                         username=session.get('admin_username'))

# ========== WORKER MANAGEMENT ROUTES ==========

@app.route('/admin/add-worker', methods=['GET', 'POST'])
@login_required
def add_worker():
    if request.method == 'GET':
        # Show add worker form
        return render_template('admin/add_worker.html', 
                             username=session.get('admin_username'))
    
    # POST request - Add new worker
    try:
        name = request.form.get('name', '').strip()
        skill = request.form.get('skill', '').strip()
        area = request.form.get('area', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validate inputs
        if not all([name, skill, area, phone]):
            flash('All fields are required', 'error')
            return redirect(url_for('add_worker'))
        
        if len(phone) != 10 or not phone.isdigit():
            flash('Phone number must be 10 digits', 'error')
            return redirect(url_for('add_worker'))
        
        # Create new worker
        with app.app_context():
            new_worker = Worker(
                name=name,
                skill=skill,
                area=area,
                phone=phone,
                is_active=True
            )
            db.session.add(new_worker)
            db.session.commit()
            
            flash(f'Worker "{name}" added successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
            
    except Exception as e:
        flash(f'Error adding worker: {str(e)}', 'error')
        return redirect(url_for('add_worker'))

@app.route('/admin/workers')
@login_required
def view_workers():
    with app.app_context():
        workers_list = Worker.query.order_by(Worker.added_date.desc()).all()
    
    return render_template('admin/view_workers.html',
                         workers=workers_list,
                         username=session.get('admin_username'))
    
@app.route('/admin/worker/<int:worker_id>/edit')
@login_required
def edit_worker(worker_id):
    with app.app_context():
        worker = Worker.query.get_or_404(worker_id)
    
    return render_template('admin/edit_worker.html',
                         worker=worker,
                         username=session.get('admin_username'))

@app.route('/admin/worker/<int:worker_id>/update', methods=['POST'])
@login_required
def update_worker(worker_id):
    try:
        name = request.form.get('name', '').strip()
        skill = request.form.get('skill', '').strip()
        area = request.form.get('area', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validate inputs
        if not all([name, skill, area, phone]):
            flash('All fields are required', 'error')
            return redirect(url_for('edit_worker', worker_id=worker_id))
        
        if len(phone) != 10 or not phone.isdigit():
            flash('Phone number must be 10 digits', 'error')
            return redirect(url_for('edit_worker', worker_id=worker_id))
        
        with app.app_context():
            worker = Worker.query.get_or_404(worker_id)
            
            # Update worker details
            worker.name = name
            worker.skill = skill
            worker.area = area
            worker.phone = phone
            
            db.session.commit()
            
            flash(f'Worker "{name}" updated successfully!', 'success')
            return redirect(url_for('view_workers'))
            
    except Exception as e:
        flash(f'Error updating worker: {str(e)}', 'error')
        return redirect(url_for('edit_worker', worker_id=worker_id))

@app.route('/admin/worker/<int:worker_id>/delete')
@login_required
def delete_worker(worker_id):
    try:
        with app.app_context():
            worker = Worker.query.get_or_404(worker_id)
            worker_name = worker.name
            
            # Delete from database
            db.session.delete(worker)
            db.session.commit()
            
            flash(f'Worker "{worker_name}" deleted successfully!', 'success')
            return redirect(url_for('view_workers'))
            
    except Exception as e:
        flash(f'Error deleting worker: {str(e)}', 'error')
        return redirect(url_for('view_workers'))

@app.route('/admin/worker/<int:worker_id>/toggle')
@login_required
def toggle_worker(worker_id):
    try:
        with app.app_context():
            worker = Worker.query.get_or_404(worker_id)
            
            # Toggle active status
            worker.is_active = not worker.is_active
            status = "activated" if worker.is_active else "deactivated"
            
            db.session.commit()
            
            flash(f'Worker "{worker.name}" {status} successfully!', 'success')
            return redirect(url_for('view_workers'))
            
    except Exception as e:
        flash(f'Error updating worker status: {str(e)}', 'error')
        return redirect(url_for('view_workers'))

@app.route('/admin/payments')
@login_required
def view_payments():
    payments = Payment.query.order_by(Payment.created_at.desc()).all()
    
    # Add worker names to payments
    for payment in payments:
        payment.worker_name = payment.worker.name if payment.worker else "Unknown"
        payment.amount_rupees = payment.amount / 100 if payment.amount else 0
    
    return render_template('admin/payments.html',
                         payments=payments,
                         username=session.get('admin_username'))

# ========== MAIN ==========

if __name__ == '__main__':
    print("="*50)
    print("🌐 LocalWorkers Pune - WITH PAYMENT UNLOCK")
    print("="*50)
    
    with app.app_context():
        print(f"📊 Workers in database: {Worker.query.count()}")
        print(f"👑 Admin users: {AdminUser.query.count()}")
        print(f"💰 Successful payments: {Payment.query.filter_by(status='success').count()}")
    
    print()
    print("👉 Public Site: http://127.0.0.1:5000")
    print("👉 Admin Login: http://127.0.0.1:5000/admin")
    print("👉 Health Check: http://127.0.0.1:5000/health")
    
    # Razorpay configuration check
    if RAZORPAY_KEY_ID == 'rzp_test_YOUR_KEY_ID':
        print("⚠️  WARNING: Update RAZORPAY_KEY_ID in app.py")
    else:
        print(f"✅ Razorpay configured with key: {RAZORPAY_KEY_ID[:10]}...")
    
    print("="*50)
if __name__ == "__main__":
    app.run()
