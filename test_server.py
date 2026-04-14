#!/usr/bin/env python3
"""
Minimal Flask App for Quick Testing
"""

from flask import Flask, render_template, request, jsonify
import os

# Create minimal Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'test-secret-key'

@app.route('/')
def index():
    return """
    <h1>🚀 Ligtas Tupi System is Working!</h1>
    <p>Flask server is running successfully.</p>
    <h3>Next Steps:</h3>
    <ol>
        <li>Install MySQL: pip install pymysql</li>
        <li>Create database: mysql -u root -p -e "CREATE DATABASE tupi_lgu;"</li>
        <li>Import schema: mysql -u root -p tupi_lgu < schema.sql</li>
        <li>Install SQLAlchemy: pip install flask-sqlalchemy</li>
    </ol>
    <a href="/test">Test Database Connection</a>
    """

@app.route('/test')
def test_db():
    try:
        import pymysql
        conn = pymysql.connect(host='localhost', user='root', password='', database='tupi_lgu')
        conn.close()
        return "✅ Database connection successful!"
    except Exception as e:
        return f"❌ Database error: {e}"

if __name__ == '__main__':
    print("🚀 Starting minimal Flask test server...")
    print("🌐 Access at: http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)
