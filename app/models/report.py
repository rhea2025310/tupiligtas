from datetime import datetime
import secrets

from ..extensions import db

# Incident Categories (AI Classification)
CATEGORIES = ["Flood", "Accident", "Fire", "Medical", "Crime", "Other"]
DEPARTMENTS = ["MDRRMO", "PNP", "BFP", "Health Office", "Engineering"]

# Status Types
STATUSES = ["Pending", "In Progress", "Resolved", "Escalated"]
PRIORITIES = ["Low", "Medium", "High", "Urgent"]

def generate_tracking_id() -> str:
    """Generate unique tracking ID in format TUPI-YYYYMMDD-XXXX"""
    import datetime
    date_str = datetime.datetime.now().strftime("%Y%m%d")
    random_str = secrets.token_hex(2).upper()
    return f"TUPI-{date_str}-{random_str}"

class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(20), unique=True, nullable=False, default=generate_tracking_id)
    description = db.Column(db.Text, nullable=False)
    
    # AI Classification
    category = db.Column(db.Enum(*CATEGORIES), nullable=False)
    department = db.Column(db.Enum(*DEPARTMENTS), nullable=False)
    ai_confidence = db.Column(db.Float, nullable=True)  # AI confidence score
    
    # Location
    barangay = db.Column(db.String(120), nullable=False)
    street = db.Column(db.String(255), nullable=True)
    latitude = db.Column(db.Numeric(10, 7), nullable=False)
    longitude = db.Column(db.Numeric(10, 7), nullable=False)
    
    # Status and Priority
    status = db.Column(db.Enum(*STATUSES), nullable=False, default="Pending")
    priority = db.Column(db.Enum(*PRIORITIES), nullable=False, default="Medium")
    
    # Resolution Management
    expected_resolution_time = db.Column(db.DateTime, nullable=True)  # When it should be resolved
    actual_resolution_time = db.Column(db.DateTime, nullable=True)  # When it was actually resolved
    
    # Media
    image_path = db.Column(db.String(255), nullable=True)
    
    # User and Timestamps
    citizen_email = db.Column(db.String(120), nullable=False)  # Reporter email
    citizen_name = db.Column(db.String(100), nullable=True)   # Reporter name
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Feedback System
    satisfaction_rating = db.Column(db.Integer, nullable=True)  # 1-5 star rating
    satisfaction_comment = db.Column(db.Text, nullable=True)    # Feedback comment
    feedback_submitted_at = db.Column(db.DateTime, nullable=True)  # When feedback was submitted
    
    # Relationships
    messages = db.relationship('Message', backref='report', lazy=True, cascade='all, delete-orphan')
    escalation_logs = db.relationship('EscalationLog', backref='report', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self) -> str:
        return f"<Report {self.tracking_id}>"
    
    def is_overdue(self) -> bool:
        """Check if report is overdue for resolution"""
        if self.status == "Resolved":
            return False
        if not self.expected_resolution_time:
            return False
        return datetime.utcnow() > self.expected_resolution_time
    
    def get_color(self) -> str:
        """Get marker color based on status"""
        colors = {
            "Pending": "gray",
            "In Progress": "blue", 
            "Resolved": "green",
            "Escalated": "red"
        }
        return colors.get(self.status, "gray")
    
    def has_feedback(self) -> bool:
        """Check if report has feedback"""
        return self.satisfaction_rating is not None
    
    def can_receive_feedback(self) -> bool:
        """Check if report can receive feedback (resolved and no feedback yet)"""
        return self.status == "Resolved" and not self.has_feedback()
    
    def submit_feedback(self, rating: int, comment: str = None) -> None:
        """Submit feedback for the report"""
        if not self.can_receive_feedback():
            raise ValueError("Report cannot receive feedback")
        if not 1 <= rating <= 5:
            raise ValueError("Rating must be between 1 and 5")
        
        self.satisfaction_rating = rating
        self.satisfaction_comment = comment
        self.feedback_submitted_at = datetime.utcnow()
