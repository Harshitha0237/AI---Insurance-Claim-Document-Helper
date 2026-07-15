import os
import logging
from flask import Flask, render_template, session, redirect, url_for, flash, jsonify, request
from flask_cors import CORS
from config import Config
from database.db import db
from models.user import User
from models.history import ChatHistory, Feedback
from models.claim import ClaimRequest, UploadedDocument
from services.insurance_service import InsuranceService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import blueprints
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.chatbot import chatbot_bp
from routes.checklist import checklist_bp
from routes.upload import upload_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS and Session management
    CORS(app)
    
    # Initialize DB
    db.init_app(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(checklist_bp)
    app.register_blueprint(upload_bp)
    
    # Context Processor to make user globally available in templates
    @app.context_processor
    def inject_user():
        user = None
        if 'user_id' in session:
            user = db.session.get(User, session['user_id'])
        return dict(current_user=user)

    # Core Routes
    @app.route('/')
    def index():
        terms = InsuranceService.get_all_terms()
        return render_template('index.html', terms=terms)

    # Admin Panel Routes
    @app.route('/admin')
    def admin_dashboard():
        if 'user_id' not in session or session.get('user_role') != 'admin':
            flash("Admin access required.", "danger")
            return redirect(url_for('auth.login'))
            
        users = User.query.order_by(User.created_at.desc()).all()
        claims = ClaimRequest.query.order_by(ClaimRequest.created_at.desc()).all()
        chat_logs = ChatHistory.query.order_by(ChatHistory.timestamp.desc()).all()
        uploaded_docs = UploadedDocument.query.order_by(UploadedDocument.uploaded_at.desc()).all()
        feedbacks = Feedback.query.order_by(Feedback.timestamp.desc()).all()
        
        # Calculate stats
        user_count = len(users)
        claim_count = len(claims)
        chat_count = len(chat_logs)
        doc_count = len(uploaded_docs)
        
        # Calculate average feedback rating
        avg_rating = 0
        if feedbacks:
            avg_rating = round(sum(f.rating for f in feedbacks) / len(feedbacks), 1)
            
        return render_template(
            'admin.html',
            page='admin',
            users=users,
            claims=claims,
            chat_logs=chat_logs,
            uploaded_docs=uploaded_docs,
            feedbacks=feedbacks,
            stats={
                "users": user_count,
                "claims": claim_count,
                "chats": chat_count,
                "docs": doc_count,
                "avg_rating": avg_rating
            }
        )

    @app.route('/admin/delete-user/<int:user_id>', methods=['POST'])
    def admin_delete_user(user_id):
        if 'user_id' not in session or session.get('user_role') != 'admin':
            return jsonify({"error": "Unauthorized"}), 401
            
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({"error": "User not found"}), 444
            
        try:
            db.session.delete(user)
            db.session.commit()
            return jsonify({"success": True, "message": "User deleted successfully."})
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": str(e)}), 500

    @app.route('/admin/feedback-stats')
    def admin_feedback_stats():
        if 'user_id' not in session or session.get('user_role') != 'admin':
            return jsonify({"error": "Unauthorized"}), 401
            
        feedbacks = Feedback.query.all()
        counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for f in feedbacks:
            if f.rating in counts:
                counts[f.rating] += 1
        return jsonify(counts)

    # Contact form simulation
    @app.route('/contact-submit', methods=['POST'])
    def contact_submit():
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        logger.info(f"Contact form submission: Name={name}, Email={email}, Subject={subject}, Msg={message}")
        flash("Thank you for reaching out! Our claim compliance team will contact you shortly.", "success")
        return redirect(url_for('index'))

    # Custom Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('index.html', error_code=404, error_message="The page you are looking for does not exist."), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('index.html', error_code=500, error_message="An internal server error occurred on our systems. Our developers have been notified."), 500

    # Ensure Upload Dir Exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize database
    with app.app_context():
        db.create_all()
        logger.info("SQLite Database initialized successfully and tables verified.")

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
