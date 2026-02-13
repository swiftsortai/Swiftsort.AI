#!/usr/bin/env python3
"""
SwiftSort.AI Database Creation Script
Run this script to create and populate the swiftsort.db database
"""

import os
import sys
import random
from datetime import datetime, timedelta

# Add the current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_database():
    """Create and populate the database"""
    
    print("🚀 Creating SwiftSort.AI Database...")
    print("="*60)
    
    try:
        from flask import Flask
        from models import db, User, OTPRequest, LoginHistory, EmailTriageRule
        from werkzeug.security import generate_password_hash
    except ImportError:
        print("Installing required packages...")
        os.system('pip install flask flask-sqlalchemy flask-login werkzeug')
        from flask import Flask
        from models import db, User, OTPRequest, LoginHistory, EmailTriageRule
        from werkzeug.security import generate_password_hash
    
    # Create database directory
    db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database')
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print("✅ Created database directory")
    
    # Create Flask app
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(db_dir, 'swiftsort.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'database-creation-key'
    
    db.init_app(app)
    
    with app.app_context():
        # Drop existing tables (comment this out if you don't want to reset)
        db.drop_all()
        print("✅ Dropped existing tables")
        
        # Create all tables
        db.create_all()
        print("✅ Created database tables")
        
        # Create sample users
        sample_users = [
            {
                'email': 'admin@swiftsort.ai',
                'password': 'Admin@123',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_verified': True,
                'date_of_birth': datetime(1990, 1, 1).date(),
                'created_at': datetime.utcnow() - timedelta(days=30)
            },
            {
                'email': 'john.doe@example.com',
                'password': 'John@123456',
                'first_name': 'John',
                'last_name': 'Doe',
                'is_verified': True,
                'date_of_birth': datetime(1985, 5, 15).date(),
                'created_at': datetime.utcnow() - timedelta(days=15)
            },
            {
                'email': 'jane.smith@example.com',
                'password': 'Jane@123456',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'is_verified': True,
                'date_of_birth': datetime(1992, 8, 22).date(),
                'created_at': datetime.utcnow() - timedelta(days=7)
            },
            {
                'email': 'bob.wilson@example.com',
                'password': 'Bob@123456',
                'first_name': 'Bob',
                'last_name': 'Wilson',
                'is_verified': False,
                'date_of_birth': datetime(1988, 11, 30).date(),
                'created_at': datetime.utcnow() - timedelta(days=1)
            },
            {
                'email': 'alice.johnson@example.com',
                'password': 'Alice@123456',
                'first_name': 'Alice',
                'last_name': 'Johnson',
                'is_verified': True,
                'date_of_birth': datetime(1995, 3, 10).date(),
                'created_at': datetime.utcnow() - timedelta(days=5)
            }
        ]
        
        users = []
        for user_data in sample_users:
            user = User(
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                is_verified=user_data['is_verified'],
                date_of_birth=user_data['date_of_birth'],
                created_at=user_data['created_at']
            )
            user.set_password(user_data['password'])
            db.session.add(user)
            users.append(user)
        
        db.session.commit()
        print(f"✅ Created {len(users)} sample users")
        
        # Create OTP requests for unverified user
        unverified_user = User.query.filter_by(email='bob.wilson@example.com').first()
        if unverified_user:
            otp = OTPRequest(
                user_id=unverified_user.id,
                purpose='email_verification'
            )
            otp.otp_code = '123456'  # Default OTP for testing
            otp.expires_at = datetime.utcnow() + timedelta(minutes=10)
            db.session.add(otp)
            print(f"✅ Created OTP request for {unverified_user.email} (OTP: 123456)")
        
        # Create additional OTP requests for testing
        for user in User.query.filter_by(is_verified=True).limit(2).all():
            # Create valid OTP
            valid_otp = OTPRequest(user.id, 'password_reset')
            db.session.add(valid_otp)
            
            # Create expired OTP
            expired_otp = OTPRequest(user.id, 'email_verification')
            expired_otp.expires_at = datetime.utcnow() - timedelta(minutes=5)
            expired_otp.is_used = False
            db.session.add(expired_otp)
            
            # Create used OTP
            used_otp = OTPRequest(user.id, 'email_verification')
            used_otp.is_used = True
            db.session.add(used_otp)
        
        db.session.commit()
        
        # Create login history
        for user in User.query.all():
            for i in range(random.randint(5, 15)):
                login_time = datetime.utcnow() - timedelta(
                    days=random.randint(0, 14),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )
                
                ip_addresses = [
                    '192.168.1.100', '10.0.0.50', '172.16.0.25',
                    '203.0.113.1', '198.51.100.42', '203.0.113.78'
                ]
                
                user_agents = [
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                    'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15',
                    'Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36'
                ]
                
                login_history = LoginHistory(
                    user_id=user.id,
                    login_time=login_time,
                    ip_address=random.choice(ip_addresses),
                    user_agent=random.choice(user_agents),
                    success=random.random() > 0.1
                )
                db.session.add(login_history)
        
        db.session.commit()
        print(f"✅ Created login history records")
        
        # Create sample email triage rules
        sample_rules = [
            {
                'rule_name': 'Urgent Customer Support',
                'conditions': {
                    'subject_contains': ['urgent', 'critical', 'asap'],
                    'priority': 'high'
                },
                'action': 'prioritize',
                'action_value': 'high'
            },
            {
                'rule_name': 'Sales Leads',
                'conditions': {
                    'subject_contains': ['quote', 'pricing', 'demo', 'sales'],
                    'has_attachments': True
                },
                'action': 'route',
                'action_value': 'sales_team'
            },
            {
                'rule_name': 'Spam Filter',
                'conditions': {
                    'subject_contains': ['viagra', 'lottery', 'winner', 'prince'],
                    'from_domain': ['@spam.com', '@marketing.net']
                },
                'action': 'categorize',
                'action_value': 'spam'
            },
            {
                'rule_name': 'Newsletter',
                'conditions': {
                    'subject_contains': ['newsletter', 'weekly', 'digest'],
                    'from_domain': ['@medium.com', '@substack.com', '@mailchimp.com']
                },
                'action': 'categorize',
                'action_value': 'newsletter'
            },
            {
                'rule_name': 'System Alerts',
                'conditions': {
                    'subject_contains': ['alert', 'error', 'failed', 'down'],
                    'priority': 'critical'
                },
                'action': 'route',
                'action_value': 'it_team'
            }
        ]
        
        # Assign rules to verified users
        verified_users = User.query.filter_by(is_verified=True).all()
        for user in verified_users:
            for rule_data in sample_rules[:random.randint(2, 4)]:  # Each user gets 2-4 rules
                rule = EmailTriageRule(
                    user_id=user.id,
                    rule_name=rule_data['rule_name'],
                    conditions=rule_data['conditions'],
                    action=rule_data['action'],
                    action_value=rule_data['action_value'],
                    is_active=True,
                    created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
                )
                db.session.add(rule)
        
        db.session.commit()
        print(f"✅ Created sample email triage rules")
        
        # Print summary
        print("\n" + "="*60)
        print("✅ DATABASE CREATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"\n📁 Database location: {os.path.abspath(os.path.join(db_dir, 'swiftsort.db'))}")
        
        if os.path.exists(os.path.join(db_dir, 'swiftsort.db')):
            print(f"📊 Database size: {os.path.getsize(os.path.join(db_dir, 'swiftsort.db'))} bytes")
        
        print("\n📋 DATABASE SUMMARY:")
        print(f"   Users: {User.query.count()}")
        print(f"   Verified Users: {User.query.filter_by(is_verified=True).count()}")
        print(f"   Unverified Users: {User.query.filter_by(is_verified=False).count()}")
        print(f"   OTP Requests: {OTPRequest.query.count()}")
        print(f"   Login History: {LoginHistory.query.count()}")
        print(f"   Email Triage Rules: {EmailTriageRule.query.count()}")
        
        print("\n👤 SAMPLE USER CREDENTIALS:")
        for user in User.query.filter_by(is_verified=True).limit(3).all():
            print(f"   • {user.email} / {user.first_name}@123456")
        
        print("\n🔧 TEST ACCOUNT (Unverified):")
        unverified = User.query.filter_by(is_verified=False).first()
        if unverified:
            otp = OTPRequest.query.filter_by(user_id=unverified.id, is_used=False).first()
            otp_code = otp.otp_code if otp else '123456'
            print(f"   • {unverified.email} / {unverified.first_name}@123456")
            print(f"   • OTP Code: {otp_code}")
        
        print("\n⚙️ SAMPLE EMAIL TRIAGE RULES:")
        rules = EmailTriageRule.query.limit(3).all()
        for rule in rules:
            user = User.query.get(rule.user_id)
            print(f"   • {rule.rule_name} - {user.email}")
            print(f"     Action: {rule.action} → {rule.action_value}")
        
        print("\n🌐 API ENDPOINTS:")
        print("   • POST   /api/auth/signup     - Register new user")
        print("   • POST   /api/auth/login      - Login user")
        print("   • POST   /api/auth/verify-otp - Verify OTP")
        print("   • POST   /api/auth/resend-otp - Resend OTP")
        print("   • GET    /api/auth/me         - Get current user")
        print("   • POST   /api/auth/logout     - Logout user")
        print("   • POST   /api/auth/google     - Google OAuth")
        print("   • GET    /api/health          - Health check")
        print("   • GET    /api/stats           - System statistics")
        
        print("\n" + "="*60)
        print("Next steps:")
        print("1. Run your Flask application: python app.py")
        print("2. Access the application at: http://localhost:5000")
        print("3. Test login with sample credentials")
        print("4. Test OTP verification with: 123456")
        print("="*60)

if __name__ == '__main__':
    create_database()