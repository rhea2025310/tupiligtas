#!/usr/bin/env python3
"""
Test script to verify users are working
"""

import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models.user import User

app = create_app()

with app.app_context():
    try:
        print("🔍 Testing user setup...")
        
        # Test admin user
        admin_user = User.get_by_username('admin')
        if admin_user:
            print(f"✅ Admin user found: {admin_user.username}")
            print(f"   Email: {admin_user.email}")
            print(f"   Role: {admin_user.role}")
            print(f"   Active: {admin_user.is_active}")
            
            # Test password
            if admin_user.check_password('admin123'):
                print("✅ Admin password verification: PASSED")
            else:
                print("❌ Admin password verification: FAILED")
        else:
            print("❌ Admin user NOT found")
        
        # Test staff user
        staff_user = User.get_by_username('staff1')
        if staff_user:
            print(f"✅ Staff user found: {staff_user.username}")
            print(f"   Email: {staff_user.email}")
            print(f"   Role: {staff_user.role}")
            
            # Test password
            if staff_user.check_password('staff123'):
                print("✅ Staff password verification: PASSED")
            else:
                print("❌ Staff password verification: FAILED")
        else:
            print("❌ Staff user NOT found")
        
        # List all users
        all_users = User.query.all()
        print(f"\n📊 Total users in database: {len(all_users)}")
        for user in all_users:
            print(f"   - {user.username} ({user.role})")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
