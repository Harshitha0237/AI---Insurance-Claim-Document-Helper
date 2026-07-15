import io
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, session, make_response
from database.db import db
from models.user import User
from models.history import ChatHistory, Feedback
from models.claim import UploadedDocument
from services.groq_service import GroqService
from services.prompt_builder import PromptBuilder
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

chatbot_bp = Blueprint('chatbot', __name__)

@chatbot_bp.route('/chatbot')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    
    # Simple search or filter by language
    query_param = request.args.get('search', '')
    lang_param = request.args.get('lang', '')
    
    chat_query = ChatHistory.query.filter_by(user_id=user_id)
    if query_param:
        chat_query = chat_query.filter(ChatHistory.question.like(f"%{query_param}%") | ChatHistory.answer.like(f"%{query_param}%"))
    if lang_param:
        chat_query = chat_query.filter_by(language=lang_param)
        
    histories = chat_query.order_by(ChatHistory.timestamp.asc()).all()
    
    # Retrieve recent uploaded documents to inject context if needed
    docs = UploadedDocument.query.filter_by(user_id=user_id).order_by(UploadedDocument.uploaded_at.desc()).limit(3).all()
    
    return render_template(
        'chatbot.html',
        page='chatbot',
        user=user,
        histories=histories,
        docs=docs,
        search_query=query_param,
        lang_filter=lang_param
    )

@chatbot_bp.route('/chatbot/send', methods=['POST'])
def send_message():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    user_id = session['user_id']
    user = db.session.get(User, user_id)
    
    data = request.json or {}
    message = data.get('message', '').strip()
    language = data.get('language', 'en')  # 'en', 'hi', 'te'
    doc_id = data.get('inject_doc_id')
    
    if not message:
        return jsonify({"error": "Message is empty"}), 400
        
    # Context gathering
    doc_context = None
    if doc_id:
        doc = UploadedDocument.query.filter_by(id=doc_id, user_id=user_id).first()
        if doc:
            doc_context = f"Document Filename: {doc.filename}\nExtracted Content Summary:\n{doc.analysis_summary}"
            
    # Load past chat histories for memory injection
    past_chats = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.timestamp.desc()).limit(5).all()
    past_turns = []
    # Reverse to keep chronological
    for chat in reversed(past_chats):
        past_turns.append({"role": "user", "content": chat.question})
        past_turns.append({"role": "assistant", "content": chat.answer})
        
    user_profile = {
        "name": user.name,
        "insurance_provider": user.insurance_provider,
        "policy_number": user.policy_number
    }
    
    # Adjust System Instructions if multi-language is selected
    # This guides the model to answer in the user's preferred language.
    lang_instruction = ""
    if language == 'hi':
        lang_instruction = "\nIMPORTANT: Please reply exclusively in Hindi (using Devanagari script). Keep language clear and readable."
    elif language == 'te':
        lang_instruction = "\nIMPORTANT: Please reply exclusively in Telugu (using Telugu script). Keep language clear and readable."
        
    messages = PromptBuilder.build_messages(
        conversation_history=past_turns,
        new_message=message + lang_instruction,
        document_context=doc_context,
        user_profile=user_profile
    )
    
    # Query Groq
    ai_response = GroqService.query(messages)
    
    # Persist in DB
    chat_log = ChatHistory(
        user_id=user_id,
        question=message,
        answer=ai_response,
        language=language
    )
    
    try:
        db.session.add(chat_log)
        db.session.commit()
        return jsonify({
            "id": chat_log.id,
            "question": chat_log.question,
            "answer": chat_log.answer,
            "timestamp": chat_log.timestamp.isoformat()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@chatbot_bp.route('/chatbot/clear', methods=['POST'])
def clear_history():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    try:
        ChatHistory.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        flash('Chat history cleared successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error clearing chat history.', 'danger')
        
    return redirect(url_for('chatbot.index'))

@chatbot_bp.route('/chatbot/delete/<int:chat_id>', methods=['POST'])
def delete_chat(chat_id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    user_id = session['user_id']
    chat = ChatHistory.query.filter_by(id=chat_id, user_id=user_id).first()
    
    if not chat:
        return jsonify({"error": "Chat not found"}), 444
        
    try:
        db.session.delete(chat)
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@chatbot_bp.route('/chatbot/feedback', methods=['POST'])
def submit_feedback():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    user_id = session['user_id']
    data = request.json or {}
    chat_id = data.get('chat_id')
    rating = data.get('rating')
    comment = data.get('comment', '')
    
    if not rating or not (1 <= int(rating) <= 5):
        return jsonify({"error": "Invalid rating"}), 400
        
    new_feedback = Feedback(
        user_id=user_id,
        chat_history_id=chat_id,
        rating=int(rating),
        comment=comment
    )
    
    try:
        db.session.add(new_feedback)
        db.session.commit()
        return jsonify({"success": True, "message": "Thank you for your feedback!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@chatbot_bp.route('/chatbot/export-pdf')
def export_pdf():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    chats = ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.timestamp.asc()).all()
    
    if not chats:
        flash("No chat logs found to export.", "warning")
        return redirect(url_for('chatbot.index'))
        
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name='DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=colors.HexColor('#0d6efd'),
        spaceAfter=15
    )
    
    header_style = ParagraphStyle(
        name='HeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.HexColor('#4b5563'),
        spaceAfter=20
    )
    
    user_msg_style = ParagraphStyle(
        name='UserMsg',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=colors.HexColor('#111827'),
        spaceBefore=10,
        spaceAfter=4
    )
    
    ai_msg_style = ParagraphStyle(
        name='AIMsg',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#374151'),
        spaceBefore=4,
        spaceAfter=14
    )
    
    story = []
    story.append(Paragraph("ClaimBuddy - Chat Transcript Report", title_style))
    story.append(Paragraph(f"Generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", header_style))
    story.append(Spacer(1, 10))
    
    for chat in chats:
        q_text = f"<b>You ({chat.timestamp.strftime('%H:%M')}):</b> {chat.question}"
        formatted_answer = chat.answer.replace('\n', '<br/>')
        a_text = f"<b>ClaimBuddy:</b> {formatted_answer}"
        story.append(Paragraph(q_text, user_msg_style))
        story.append(Paragraph(a_text, ai_msg_style))
        story.append(Spacer(1, 5))
        
    doc.build(story)
    pdf_data = buffer.getvalue()
    buffer.close()
    
    response = make_response(pdf_data)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=claimbuddy_chat_transcript.pdf'
    return response
