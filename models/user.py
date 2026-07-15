from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    insurance_provider = db.Column(db.String(100), nullable=True)
    policy_number = db.Column(db.String(50), nullable=True)
    avatar_path = db.Column(db.String(255), nullable=True, default='default-avatar.png')
    role = db.Column(db.String(20), nullable=False, default='user')  # 'user' or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    chat_histories = db.relationship('ChatHistory', backref='user', lazy=True, cascade="all, delete-orphan")
    claim_requests = db.relationship('ClaimRequest', backref='user', lazy=True, cascade="all, delete-orphan")
    uploaded_documents = db.relationship('UploadedDocument', backref='user', lazy=True, cascade="all, delete-orphan")
    feedbacks = db.relationship('Feedback', backref='user', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "insurance_provider": self.insurance_provider,
            "policy_number": self.policy_number,
            "avatar_path": self.avatar_path,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
