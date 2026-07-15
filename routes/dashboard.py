import random
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import db
from models.user import User
from models.claim import ClaimRequest, UploadedDocument
from models.history import ChatHistory

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    
    # Retrieve user specific metrics
    claims = ClaimRequest.query.filter_by(user_id=user_id).order_by(ClaimRequest.created_at.desc()).all()
    documents = UploadedDocument.query.filter_by(user_id=user_id).order_by(UploadedDocument.uploaded_at.desc()).all()
    chats = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.timestamp.desc()).limit(5).all()
    
    # Generate analytics metrics
    total_claims = len(claims)
    approved_claims = sum(1 for c in claims if c.status == 'Approved')
    pending_claims = sum(1 for c in claims if c.status == 'Pending')
    rejected_claims = sum(1 for c in claims if c.status == 'Rejected')
    
    # Simple distribution dictionary
    claim_types = {}
    for c in claims:
        claim_types[c.claim_type] = claim_types.get(c.claim_type, 0) + 1
        
    return render_template(
        'dashboard.html',
        page='dashboard',
        user=user,
        claims=claims,
        documents=documents,
        chats=chats,
        metrics={
            "total_claims": total_claims,
            "approved": approved_claims,
            "pending": pending_claims,
            "rejected": rejected_claims,
            "total_docs": len(documents)
        },
        claim_types=claim_types
    )

@dashboard_bp.route('/dashboard/create-claim', methods=['POST'])
def create_claim():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    claim_type = request.form.get('claim_type')
    amount = float(request.form.get('amount', 0.0))
    description = request.form.get('description', '')
    
    if not claim_type:
        flash('Claim Type is required.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    # Generate random claim ID
    claim_id = f"CLM-{random.randint(100000, 999999)}"
    
    # Set expected completion to 14 days from now
    expected_completion = datetime.utcnow() + timedelta(days=14)
    
    new_claim = ClaimRequest(
        claim_id=claim_id,
        user_id=user_id,
        claim_type=claim_type,
        amount=amount,
        description=description,
        status='Pending',
        expected_completion=expected_completion
    )
    
    try:
        db.session.add(new_claim)
        db.session.commit()
        flash(f'Claim Request {claim_id} initialized successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error creating claim: {str(e)}', 'danger')
        
    return redirect(url_for('dashboard.index'))
