from datetime import datetime

from ..extensions import db

class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id'), nullable=False)
    sender_type = db.Column(db.Enum('citizen', 'admin'), nullable=False)
    sender_name = db.Column(db.String(100), nullable=False)
    sender_email = db.Column(db.String(120), nullable=True)
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self) -> str:
        return f"<Message Report {self.report_id} from {self.sender_type}>"

class EscalationLog(db.Model):
    __tablename__ = "escalation_logs"

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id'), nullable=False)
    escalated_by = db.Column(db.String(100), nullable=False)  # Admin name
    reason = db.Column(db.Text, nullable=False)
    escalated_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self) -> str:
        return f"<EscalationLog Report {self.report_id}>"
