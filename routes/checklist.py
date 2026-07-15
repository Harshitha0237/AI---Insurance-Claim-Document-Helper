from flask import Blueprint, render_template, redirect, url_for, flash, session, make_response
from database.db import db
from models.user import User
from services.checklist_service import ChecklistService

checklist_bp = Blueprint('checklist', __name__)

@checklist_bp.route('/checklist')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    
    # Retrieve all checklists to render lists dynamically in the view
    checklists = {}
    for key in ChecklistService.CHECKLIST_TEMPLATES.keys():
        checklists[key] = ChecklistService.get_checklist(key)
        
    return render_template(
        'checklist.html',
        page='checklist',
        user=user,
        checklists=checklists
    )

@checklist_bp.route('/checklist/download/<category>')
def download_checklist(category):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    if category not in ChecklistService.CHECKLIST_TEMPLATES:
        flash('Invalid checklist category requested.', 'danger')
        return redirect(url_for('checklist.index'))
        
    try:
        pdf_data = ChecklistService.generate_pdf(category)
        
        response = make_response(pdf_data)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename={category}_document_checklist.pdf'
        return response
    except Exception as e:
        flash(f'Error generating checklist PDF: {str(e)}', 'danger')
        return redirect(url_for('checklist.index'))
