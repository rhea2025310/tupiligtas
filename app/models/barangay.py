from ..extensions import db

class Barangay(db.Model):
    """Barangay model for Tupi municipality"""
    
    __tablename__ = 'barangays'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    type = db.Column(db.Enum('urban', 'rural'), nullable=False, index=True)
    zone = db.Column(db.Enum('northern', 'western', 'central', 'eastern', 'southern'), nullable=False, index=True)
    population = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # Relationships
    puroks = db.relationship('Purok', backref='barangay', lazy='dynamic', cascade='all, delete-orphan')
    # reports relationship will be added after updating the reports table
    
    def __repr__(self):
        return f'<Barangay {self.name}>'
    
    def to_dict(self):
        """Convert barangay to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'zone': self.zone,
            'population': self.population,
            'purok_count': self.puroks.count()
        }
    
    @staticmethod
    def get_all():
        """Get all barangays ordered by name"""
        return Barangay.query.order_by(Barangay.name).all()
    
    @staticmethod
    def get_by_id(barangay_id):
        """Get barangay by ID"""
        return Barangay.query.get(barangay_id)
    
    @staticmethod
    def get_by_name(name):
        """Get barangay by name"""
        return Barangay.query.filter_by(name=name).first()

class Purok(db.Model):
    """Purok/Sitio/Street model for barangays"""
    
    __tablename__ = 'puroks'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    barangay_id = db.Column(db.Integer, db.ForeignKey('barangays.id'), nullable=False, index=True)
    type = db.Column(db.Enum('purok', 'sitio', 'street'), default='purok', nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # Relationships
    # reports relationship will be added after updating the reports table
    
    __table_args__ = (db.UniqueConstraint('barangay_id', 'name', name='unique_purok'),)
    
    def __repr__(self):
        return f'<Purok {self.name} ({self.barangay.name})>'
    
    def to_dict(self):
        """Convert purok to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'barangay_id': self.barangay_id,
            'barangay_name': self.barangay.name,
            'type': self.type
        }
    
    @staticmethod
    def get_by_barangay(barangay_id):
        """Get all puroks for a specific barangay"""
        return Purok.query.filter_by(barangay_id=barangay_id).order_by(Purok.type, Purok.name).all()
    
    @staticmethod
    def get_by_id(purok_id):
        """Get purok by ID"""
        return Purok.query.get(purok_id)
    
    @staticmethod
    def get_streets_only(barangay_id=None):
        """Get only street type puroks"""
        query = Purok.query.filter_by(type='street')
        if barangay_id:
            query = query.filter_by(barangay_id=barangay_id)
        return query.order_by(Purok.name).all()
