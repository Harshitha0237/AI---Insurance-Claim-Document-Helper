from datetime import datetime
from database.db import db

class ClaimRequest(db.Model):
    __tablename__ = 'claim_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    claim_type = db.Column(db.String(100), nullable=False)  # Cashless, Reimbursement, etc.
    amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(50), default='Pending')  # Pending, Approved, Rejected, Action Required
    description = db.Column(db.Text, nullable=True)
    expected_completion = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "claim_id": self.claim_id,
            "user_id": self.user_id,
            "claim_type": self.claim_type,
            "amount": self.amount,
            "status": self.status,
            "description": self.description,
            "expected_completion": self.expected_completion.isoformat() if self.expected_completion else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class UploadedDocument(db.Model):
    __tablename__ = 'uploaded_documents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(50), nullable=True)  # pdf, docx, png, jpg, etc.
    file_size = db.Column(db.Integer, nullable=True)  # in bytes
    extracted_text = db.Column(db.Text, nullable=True)
    analysis_summary = db.Column(db.Text, nullable=True)
    missing_documents = db.Column(db.Text, nullable=True)
    suggestions = db.Column(db.Text, nullable=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "filename": self.filename,
            "filepath": self.filepath,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "analysis_summary": self.analysis_summary,
            "missing_documents": self.missing_documents,
            "suggestions": self.suggestions,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None
        }
