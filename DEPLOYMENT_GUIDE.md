# TUPI System Deployment Guide

## Overview
This guide covers deployment options for the TUPI incident reporting system built with Flask.

## Prerequisites
- Python 3.8+
- MySQL database
- Web server (Apache/Nginx)
- Domain name (optional)

## Deployment Options

### Option 1: Heroku (Recommended for Beginners)
**Pros:** Easy setup, free tier, automatic scaling
**Cons:** Limited database size, vendor lock-in

#### Steps:
1. **Install Heroku CLI**
```bash
npm install -g heroku
```

2. **Create Heroku App**
```bash
heroku create tupi-system
```

3. **Add PostgreSQL Add-on**
```bash
heroku addons:create heroku-postgresql:hobby-dev
```

4. **Update Database Configuration**
Create `config.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

5. **Create Procfile**
```
web: gunicorn app:app
```

6. **Add requirements.txt**
```
gunicorn==20.1.0
python-dotenv==0.19.2
psycopg2-binary==2.9.3
```

7. **Deploy**
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

### Option 2: PythonAnywhere (Budget-Friendly)
**Pros:** Affordable, easy setup, supports Flask
**Cons:** Limited resources, shared hosting

#### Steps:
1. **Sign up** at [pythonanywhere.com](https://pythonanywhere.com)

2. **Create Web App**
- Choose Flask framework
- Python 3.8+ version

3. **Upload Code**
```bash
# Using Git
git clone https://github.com/yourusername/tupi.git
cd tupi
```

4. **Configure Database**
- Create MySQL database
- Update connection string in `config.py`

5. **Install Dependencies**
```bash
pip install -r requirements.txt
```

6. **Configure WSGI**
```python
# /var/www/yourusername_pythonanywhere_com_wsgi.py
import sys
path = '/home/yourusername/myproject'
if path not in sys.path:
    sys.path.append(path)

from app import create_app
application = create_app()
```

### Option 3: DigitalOcean/AWS (Professional)
**Pros:** Full control, better performance, scalable
**Cons:** Requires technical knowledge, higher cost

#### Steps:
1. **Setup Server** (Ubuntu 20.04+)
2. **Install Dependencies**
```bash
sudo apt update
sudo apt install python3 python3-pip mysql-server nginx
```

3. **Configure Database**
```bash
mysql -u root -p
CREATE DATABASE tupi;
CREATE USER 'tupi'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON tupi.* TO 'tupi'@'localhost';
FLUSH PRIVILEGES;
```

4. **Setup Application**
```bash
git clone https://github.com/yourusername/tupi.git
cd tupi
pip3 install -r requirements.txt
```

5. **Configure Gunicorn**
```bash
gunicorn --bind 0.0.0.0:8000 app:app
```

6. **Setup Nginx**
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Environment Configuration

### Production Settings
Create `.env` file:
```env
SECRET_KEY=your-super-secret-key-here
DATABASE_URL=mysql://username:password@localhost/tupi
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### Security Considerations
1. **HTTPS Setup**
```bash
# Using Let's Encrypt
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

2. **Firewall Configuration**
```bash
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

3. **Database Security**
```sql
-- Restrict database access
CREATE USER 'tupi_web'@'%' IDENTIFIED BY 'strong_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON tupi.* TO 'tupi_web'@'%';
```

## Deployment Checklist

### Pre-Deployment
- [ ] Test application locally
- [ ] Set production environment variables
- [ ] Configure database
- [ ] Set up error logging
- [ ] Test email functionality

### Post-Deployment
- [ ] Verify all pages load correctly
- [ ] Test report submission
- [ ] Check admin dashboard
- [ ] Test email notifications
- [ ] Monitor error logs
- [ ] Set up backups

## Monitoring and Maintenance

### Log Monitoring
```python
# Add to app/__init__.py
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/tupi.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### Database Backups
```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
mysqldump -u root -p tupi > /backups/tupi_$DATE.sql
find /backups -name "tupi_*.sql" -mtime +7 -delete
```

### Performance Optimization
1. **Enable Gzip compression**
2. **Use CDN for static files**
3. **Implement caching**
4. **Optimize database queries**

## Troubleshooting

### Common Issues
1. **500 Internal Server Error**
   - Check application logs
   - Verify database connection
   - Check environment variables

2. **Database Connection Failed**
   - Verify credentials
   - Check firewall settings
   - Test database connectivity

3. **Static Files Not Loading**
   - Check file permissions
   - Verify Nginx configuration
   - Clear browser cache

### Support Resources
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Heroku Dev Center](https://devcenter.heroku.com/)
- [DigitalOcean Tutorials](https://www.digitalocean.com/community/tutorials)

## Next Steps
1. Choose deployment option based on budget and technical requirements
2. Follow the specific steps for your chosen platform
3. Test thoroughly before going live
4. Set up monitoring and backups
5. Plan for scaling as user base grows
