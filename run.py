#!/usr/bin/env python3
"""
Ligtas Tupi Community Issue Monitoring System
Main entry point for the Flask application
"""

import os
from app import create_app

# Create the app instance
app = create_app()

if __name__ == '__main__':
    # Development configuration
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    print("🚀 Starting Ligtas Tupi Community Issue Monitoring System")
    print(f"📍 Running in {'Development' if debug_mode else 'Production'} mode")
    print("🌐 Access the application at: http://127.0.0.1:5000")
    print("👤 Admin Panel: http://127.0.0.1:5000/admin")
    print("📊 API Endpoint: http://127.0.0.1:5000/api/reports")
    print("\n" + "="*60)
    print("🔑 Admin Login: username: admin, password: tupi_admin_2024")
    print("="*60)
    
    # Run the Flask application
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=debug_mode,
        use_reloader=debug_mode
    )
