#!/usr/bin/env python3
"""
Fix user passwords with proper hashing
"""

import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models.user import User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    try:
        print("🔧 Fixing user passwords...")
        
        # Fix admin user password
        admin_user = User.get_by_username('admin')
        if admin_user:
            admin_user.password_hash = generate_password_hash('admin123')
            print("✅ Admin password fixed")
        else:
            print("❌ Admin user NOT found")
        
        # Fix staff user password
        staff_user = User.get_by_username('staff1')
        if staff_user:
            staff_user.password_hash = generate_password_hash('staff123')
            print("✅ Staff password fixed")
        else:
            print("❌ Staff user NOT found")
        
        # Save changes
        from app.extensions import db
        db.session.commit()
        print("💾 Passwords saved to database")
        
        # Test passwords again
        print("\n🧪 Testing passwords...")
        if admin_user.check_password('admin123'):
            print("✅ Admin password: WORKING")
        else:
            print("❌ Admin password: FAILED")
            
        if staff_user.check_password('staff123'):
            print("✅ Staff password: WORKING")
        else:
            print("❌ Staff password: FAILED")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
