#!/usr/bin/env python3
"""
Script to create default users with proper password hashes
Run this after creating the users table
"""

from werkzeug.security import generate_password_hash
import mysql.connector

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="tupi_lgu"
)

cursor = db.cursor()

# Create password hashes
admin_password = generate_password_hash("admin123")
staff_password = generate_password_hash("staff123")

# Update admin user password
update_admin = """
UPDATE users 
SET password_hash = %s 
WHERE username = 'admin'
"""

# Update staff user password  
update_staff = """
UPDATE users 
SET password_hash = %s 
WHERE username = 'staff1'
"""

try:
    cursor.execute(update_admin, (admin_password,))
    cursor.execute(update_staff, (staff_password,))
    db.commit()
    
    print("✅ Default users created successfully!")
    print("📋 Login Credentials:")
    print("   Admin: username='admin', password='admin123'")
    print("   Staff: username='staff1', password='staff123'")
    
except Exception as e:
    print(f"❌ Error: {e}")
    db.rollback()
finally:
    cursor.close()
    db.close()
