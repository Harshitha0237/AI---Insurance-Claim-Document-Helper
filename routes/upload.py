import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, current_app
from werkzeug.utils import secure_filename
from database.db import db
from models.user import User
from models.claim import UploadedDocument
from services.pdf_service import PDFService

upload_bp = Blueprint('upload', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@upload_bp.route('/upload')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    documents = UploadedDocument.query.filter_by(user_id=user_id).order_by(UploadedDocument.uploaded_at.desc()).all()
    
    return render_template(
        'upload.html',
        page='upload',
        user=user,
        documents=documents
    )

@upload_bp.route('/upload/file', methods=['POST'])
def upload_file():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    
    if 'file' not in request.files:
        flash('No file part selected.', 'danger')
        return redirect(url_for('upload.index'))
        
    file = request.files['file']
    if file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('upload.index'))
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Create user upload subfolder
        user_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
        os.makedirs(user_folder, exist_ok=True)
        
        filepath = os.path.join(user_folder, filename)
        file.save(filepath)
        
        # Calculate file size
        file_size = os.path.getsize(filepath)
        file_type = filename.rsplit('.', 1)[1].lower()
        
        # Extract text and run audit
        extracted_text = PDFService.extract_text(filepath)
        analysis = PDFService.analyze_document_text(extracted_text, filename)
        
        # Create database record
        doc_record = UploadedDocument(
            user_id=user_id,
            filename=filename,
            filepath=filepath,
            file_type=file_type,
            file_size=file_size,
            extracted_text=extracted_text,
            analysis_summary=analysis.get("summary", ""),
            missing_documents=analysis.get("missing", ""),
            suggestions=analysis.get("suggestions", "")
        )
        
        try:
            db.session.add(doc_record)
            db.session.commit()
            flash(f'File "{filename}" uploaded and audited successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Database error saving upload: {str(e)}', 'danger')
    else:
        flash('Allowed file formats: PDF, DOCX, PNG, JPG, JPEG.', 'danger')
        
    return redirect(url_for('upload.index'))

@upload_bp.route('/upload/doc/<int:doc_id>')
def doc_details(doc_id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    user_id = session['user_id']
    doc = UploadedDocument.query.filter_by(id=doc_id, user_id=user_id).first()
    
    if not doc:
        return jsonify({"error": "Document not found"}), 444
        
    return jsonify(doc.to_dict())

@upload_bp.route('/upload/delete/<int:doc_id>', methods=['POST'])
def delete_file(doc_id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    user_id = session['user_id']
    doc = UploadedDocument.query.filter_by(id=doc_id, user_id=user_id).first()
    
    if not doc:
        return jsonify({"error": "Document not found"}), 444
        
    # Remove file from disk
    if os.path.exists(doc.filepath):
        try:
            os.remove(doc.filepath)
        except Exception as e:
            logger.error(f"Error removing file from disk: {e}")
            
    try:
        db.session.delete(doc)
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
