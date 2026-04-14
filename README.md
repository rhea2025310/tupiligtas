# Ligtas Tupi Community Issue Monitoring System

A comprehensive web-based GIS platform for community issue reporting and management in Tupi, South Cotabato, Philippines.

## 🚀 Features

### For Citizens
- **Interactive Map Reporting**: Pin exact locations on Leaflet.js map
- **AI-Powered Classification**: Automatic categorization into Flood, Accident, Fire, Medical, Crime, Other
- **Smart Department Assignment**: Auto-assignment to MDRRMO, PNP, BFP, Health Office, Engineering
- **Real-Time Tracking**: Track reports via unique Tracking ID (TUPI-YYYYMMDD-XXXX format)
- **Two-Way Communication**: Message system between citizens and admin
- **Mobile Responsive**: Works on all devices

### For Administrators
- **Comprehensive Dashboard**: Real-time statistics and analytics
- **Interactive Map View**: Visual representation of all incidents
- **Report Management**: Update statuses, set resolution timeframes
- **Automatic Escalation**: System auto-escalates overdue reports
- **Category Analytics**: Visual charts of incident distribution
- **Priority Management**: Urgent, High, Medium, Low priority levels

## 🛠️ Technology Stack

- **Backend**: Python 3.11+, Flask 2.3.3
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Maps**: Leaflet.js with OpenStreetMap
- **Database**: MySQL 8.0
- **AI Classification**: Python NLP with keyword matching
- **Real-time Updates**: AJAX/Fetch API

## 📋 Prerequisites

1. **Python 3.11+** installed
2. **MySQL 8.0+** running
3. **XAMPP** (recommended for Windows)
4. **Git** for version control

## 🚀 Quick Setup

### Step 1: Clone/Download the Project
```bash
# If using Git
git clone <repository-url>
cd tupi-lgu

# Or download and extract to C:\xampp\htdocs\TUPI
```

### Step 2: Install Python Dependencies
```bash
cd C:\xampp\htdocs\TUPI
python -m pip install -r requirements.txt
```

### Step 3: Setup MySQL Database
```bash
# Start MySQL in XAMPP Control Panel
# Open MySQL command line
mysql -u root -p

# Create database
CREATE DATABASE tupi_lgu;
exit;

# Import schema
mysql -u root -p tupi_lgu < schema.sql
```

### Step 4: Start the Application
```bash
python run.py
```

### Step 5: Access the System
- **Public Portal**: http://localhost:5000
- **Admin Panel**: http://localhost:5000/admin
- **API Endpoint**: http://localhost:5000/api/reports

## 🔑 Default Login Credentials

### Admin Access
- **Username**: `admin`
- **Password**: `tupi_admin_2024`

### Test Data
The system comes pre-loaded with sample reports for testing:
- TUPI-20240322-A1B2: Flooding in Poblacion
- TUPI-20240322-C3D4: Fire incident downtown
- TUPI-20240322-E5F6: Medical emergency at school
- TUPI-20240322-G7H8: Traffic accident on highway
- TUPI-20240322-I9J0: Suspicious activity near market

## 📁 Project Structure

```
TUPI/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── extensions.py           # Database and login setup
│   ├── models/                 # Database models
│   │   ├── report.py          # Report model
│   │   ├── message.py         # Message & Escalation models
│   │   └── __init__.py
│   ├── routes/                 # Flask routes
│   │   ├── citizen.py         # Citizen-facing routes
│   │   ├── admin.py           # Admin routes
│   │   ├── api.py             # API endpoints
│   │   └── __init__.py
│   ├── ai/                     # AI classification
│   │   └── classifier.py       # NLP classifier
│   └── templates/              # HTML templates
│       ├── citizen/           # Citizen pages
│       │   ├── index.html      # Landing page with map
│       │   └── track.html      # Tracking page
│       └── admin/             # Admin pages
│           ├── login.html      # Admin login
│           └── dashboard.html  # Admin dashboard
├── uploads/                    # File upload directory
├── schema.sql                  # Database schema
├── requirements.txt            # Python dependencies
├── run.py                     # Application entry point
└── README.md                  # This file
```

## 🎯 Core Features Explained

### AI Classification System
The system uses keyword-based NLP to classify incidents:

**Categories & Departments:**
- **Flood** → MDRRMO (Disaster Risk Reduction Management Office)
- **Accident** → PNP (Philippine National Police)
- **Fire** → BFP (Bureau of Fire Protection)
- **Medical** → Health Office
- **Crime** → PNP
- **Other** → Engineering

**Priority Detection:**
- **Urgent**: emergency, immediate, critical, life-threatening, fire, explosion
- **High**: serious, severe, major, flooding, theft, robbery
- **Medium**: Standard issues
- **Low**: Non-urgent infrastructure issues

### Tracking ID Format
`TUPI-YYYYMMDD-XXXX`
- TUPI: System identifier
- YYYYMMDD: Date of submission
- XXXX: Random 4-character alphanumeric

### Escalation Logic
- Each report has an expected resolution time based on category and priority
- If current time > expected resolution time AND status != Resolved
- System automatically escalates to "Escalated" status
- Escalation is logged for audit trail

### Communication System
- Two-way messaging between citizens and admin
- Messages are stored per report with timestamps
- Citizens can send messages from tracking page
- Admin can reply from admin dashboard

## 🔧 Configuration

### Database Configuration
Edit `app/__init__.py` to change database settings:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://username:password@localhost/tupi_lgu'
```

### File Upload Settings
```python
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
```

### Admin Credentials
Change in `app/routes/admin.py`:
```python
ADMIN_CREDENTIALS = {
    'username': 'your_username',
    'password': 'your_secure_password'
}
```

## 🌍 Geographic Coverage

The system is centered on Tupi, South Cotabato:
- **Latitude**: 6.5041
- **Longitude**: 124.8466
- **Default Zoom**: 13

**Barangays Supported:**
- Poblacion, Kablon, Miasong, Tanan, Bato, Linan, Polonuling

## 📊 API Endpoints

### GET /api/reports
Returns all reports with optional status filtering:
```bash
curl http://localhost:5000/api/reports
curl http://localhost:5000/api/reports?status=Pending
```

### POST /report
Submit a new report:
```bash
curl -X POST http://localhost:5000/report \
  -F "description=Major flooding incident" \
  -F "latitude=6.5041" \
  -F "longitude=124.8466" \
  -F "barangay=Poblacion" \
  -F "citizen_name=Juan Santos" \
  -F "citizen_email=juan@email.com"
```

## 🔒 Security Considerations

### Input Validation
- All inputs are validated and sanitized
- SQL injection prevention using parameterized queries
- File upload restrictions (image only, max 16MB)

### Authentication
- Simple cookie-based admin authentication
- Session timeout: 1 hour
- CSRF protection enabled

### Data Protection
- Password hashing with Werkzeug
- Secure file upload handling
- SQL injection prevention

## 🚀 Deployment

### Development
```bash
python run.py
```

### Production (Recommended)
```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 127.0.0.1:5000 "app:create_app()"
```

### Environment Variables
```bash
export FLASK_ENV=production
export SECRET_KEY=your-production-secret-key
export SQLALCHEMY_DATABASE_URI=mysql+pymysql://user:pass@host/db
```

## 🐛 Troubleshooting

### Common Issues

**MySQL Connection Error**
```bash
# Check if MySQL is running
net start mysql

# Check credentials
mysql -u root -p
```

**Import Error**
```bash
# Install missing dependencies
pip install -r requirements.txt
```

**Port Already in Use**
```bash
# Kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Debug Mode
Enable debug mode for detailed error messages:
```bash
set FLASK_DEBUG=True
python run.py
```

## 📈 Performance Optimization

### Database Indexes
- Optimized indexes on frequently queried columns
- Composite indexes for complex queries

### Caching
- Static file caching
- Database query optimization

### File Management
- Regular cleanup of old uploaded images
- File size limitations

## 🔄 Maintenance

### Regular Tasks
1. **Database Backup**: Weekly MySQL dumps
2. **Log Review**: Check application logs monthly
3. **File Cleanup**: Remove old uploads quarterly
4. **Security Updates**: Update dependencies monthly

### Backup Script
```bash
# Database backup
mysqldump -u root -p tupi_lgu > backup_$(date +%Y%m%d).sql

# File backup
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz uploads/
```

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review error logs in MySQL and Flask
3. Test with sample data first
4. Verify all prerequisites are met

## 📄 License

This project is for the municipal government of Tupi, South Cotabato, Philippines.

---

**System Version**: 1.0.0  
**Last Updated**: March 2024  
**Developer**: Full-Stack Development Team
