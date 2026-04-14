from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
# from flask_wtf.csrf import CSRFProtect  # Temporarily disabled
import os

from .extensions import db, login_manager
from .routes import citizen, admin, api, location

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'tupi-secret-key-2024')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/tupi_lgu'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate = Migrate(app, db)
    # csrf = CSRFProtect(app)  # Temporarily disabled
    
    # Register blueprints
    app.register_blueprint(citizen.bp, url_prefix='/')
    app.register_blueprint(admin.bp, url_prefix='/admin')
    app.register_blueprint(api.bp, url_prefix='/api')
    app.register_blueprint(location.bp)
    
    # Login manager setup
    @login_manager.user_loader
    def load_user(user_id):
        from .models.user import User
        return User.query.get(int(user_id))
    
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    return app
