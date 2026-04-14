#!/usr/bin/env python3
"""
Test the complete login flow
"""

import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models.user import User
from flask_login import login_user

app = create_app()

with app.app_context():
    try:
        print("🔍 Testing complete login flow...")
        
        # Get admin user
        admin_user = User.get_by_username('admin')
        if not admin_user:
            print("❌ Admin user not found")
            exit(1)
        
        # Test password
        if not admin_user.check_password('admin123'):
            print("❌ Admin password incorrect")
            exit(1)
        
        # Test login
        if login_user(admin_user):
            print("✅ Login successful!")
            print(f"   User: {admin_user.username}")
            print(f"   Role: {admin_user.role}")
            print(f"   Email: {admin_user.email}")
        else:
            print("❌ Login failed")
            
        print("\n🚀 Ready to start server!")
        print("   URL: http://localhost:5000/admin")
        print("   Username: admin")
        print("   Password: admin123")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
