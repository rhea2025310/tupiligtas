#!/usr/bin/env python3
"""
Simple script to update user passwords using Flask app context
"""

from werkzeug.security import generate_password_hash
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models.user import User

app = create_app()

with app.app_context():
    try:
        # Create/update admin user
        admin_user = User.get_by_username('admin')
        if admin_user:
            admin_user.set_password('admin123')
            print("✅ Admin password updated")
        else:
            admin_user = User.create_user(
                username='admin',
                email='admin@tupi.gov.ph',
                password='admin123',
                role='admin',
                full_name='System Administrator'
            )
            print("✅ Admin user created")
        
        # Create/update staff user
        staff_user = User.get_by_username('staff1')
        if staff_user:
            staff_user.set_password('staff123')
            print("✅ Staff password updated")
        else:
            staff_user = User.create_user(
                username='staff1',
                email='staff1@tupi.gov.ph',
                password='staff123',
                role='staff',
                full_name='Staff Member 1'
            )
            print("✅ Staff user created")
        
        print("\n📋 Login Credentials:")
        print("   Admin: username='admin', password='admin123'")
        print("   Staff: username='staff1', password='staff123'")
        
    except Exception as e:
        print(f"❌ Error: {e}")
