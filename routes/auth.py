import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from database.db import db
from models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        provider = request.form.get('insurance_provider')
        policy_num = request.form.get('policy_number')
        
        if not name or not email or not password:
            flash('Name, email, and password are required.', 'danger')
            return redirect(url_for('auth.register'))
            
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please log in.', 'warning')
            return redirect(url_for('auth.login'))
            
        new_user = User(
            name=name,
            email=email,
            insurance_provider=provider,
            policy_number=policy_num
        )
        new_user.set_password(password)
        
        # Check if this is the first user; if so, make them an admin
        if User.query.count() == 0:
            new_user.role = 'admin'
            
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error registering user: {str(e)}', 'danger')
            return redirect(url_for('auth.register'))
            
    return render_template('login.html', page='register')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('auth.login'))
            
    return render_template('login.html', page='login')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        new_password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user:
            user.set_password(new_password)
            try:
                db.session.commit()
                flash('Password reset successful! Please log in.', 'success')
                return redirect(url_for('auth.login'))
            except Exception as e:
                db.session.rollback()
                flash('Error updating password.', 'danger')
        else:
            flash('Email address not found.', 'danger')
            
    return render_template('login.html', page='forgot')

@auth_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user = db.session.get(User, session['user_id'])
    
    if request.method == 'POST':
        user.name = request.form.get('name', user.name)
        user.insurance_provider = request.form.get('insurance_provider', user.insurance_provider)
        user.policy_number = request.form.get('policy_number', user.policy_number)
        
        # Handle avatar image upload
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename != '':
                filename = secure_filename(f"avatar_{user.id}_{file.filename}")
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(upload_path)
                user.avatar_path = filename
                
        try:
            db.session.commit()
            session['user_name'] = user.name
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
            
        return redirect(url_for('auth.profile'))
        
    return render_template('dashboard.html', page='profile', user=user)
