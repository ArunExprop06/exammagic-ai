"""Authentication routes"""
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db
from models import User, UserBadge, BadgeTemplate

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = db.session.query(User).filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
        flash('Invalid email or password', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        class_level = request.form.get('class_level', '10th')
        invite_code = request.form.get('invite_code', '').strip().upper()

        if db.session.query(User).filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return render_template('auth/register.html')

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            class_level=class_level,
        )

        # Handle invite code
        if invite_code:
            inviter = db.session.query(User).filter_by(invite_code=invite_code).first()
            if inviter:
                user.invited_by = inviter.id
                # Reward inviter with XP
                inviter.xp += 50
                # Check ambassador badge
                invite_count = db.session.query(User).filter_by(invited_by=inviter.id).count()
                if invite_count >= 4:  # This will be the 5th
                    badge = db.session.query(BadgeTemplate).filter_by(name='Ambassador').first()
                    if badge and not db.session.query(UserBadge).filter_by(user_id=inviter.id, badge_id=badge.id).first():
                        db.session.add(UserBadge(user_id=inviter.id, badge_id=badge.id))
                        inviter.xp += badge.xp_reward

        db.session.add(user)
        db.session.flush()

        # Welcome badge
        welcome_badge = db.session.query(BadgeTemplate).filter_by(name='Welcome').first()
        if welcome_badge:
            db.session.add(UserBadge(user_id=user.id, badge_id=welcome_badge.id))

        db.session.commit()
        login_user(user)
        flash(f'Welcome to ExamMagic AI, {name}! Choose your wizard to start.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
