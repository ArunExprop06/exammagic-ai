"""Dashboard routes"""
import datetime
from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_required, current_user
from extensions import db
from models import User, Subject, ExamResult, UserBadge, DailyActivity, StudyGroup, GroupMember

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def index():
    if current_user.role == 'admin':
        return redirect(url_for('admin.index'))

    subjects = db.session.query(Subject).filter_by(class_level=current_user.class_level).all()

    # Recent exams
    recent_exams = db.session.query(ExamResult).filter_by(user_id=current_user.id)\
        .order_by(ExamResult.created_at.desc()).limit(5).all()

    # Badges
    badges = db.session.query(UserBadge).filter_by(user_id=current_user.id).all()

    # Study streak check
    today = datetime.date.today()
    if current_user.last_study_date:
        if current_user.last_study_date == today - datetime.timedelta(days=1):
            pass  # Streak continues
        elif current_user.last_study_date != today:
            current_user.streak_days = 0
            db.session.commit()

    # My groups
    my_groups = db.session.query(StudyGroup).join(GroupMember)\
        .filter(GroupMember.user_id == current_user.id).all()
    owned_groups = db.session.query(StudyGroup).filter_by(owner_id=current_user.id).all()
    all_groups = list(set(my_groups + owned_groups))

    # Leaderboard (top 10)
    leaderboard = db.session.query(User).filter_by(role='student', class_level=current_user.class_level)\
        .order_by(User.xp.desc()).limit(10).all()

    # Invited friends count
    invited_count = db.session.query(User).filter_by(invited_by=current_user.id).count()

    return render_template('dashboard/index.html',
                           subjects=subjects,
                           recent_exams=recent_exams,
                           badges=badges,
                           groups=all_groups,
                           leaderboard=leaderboard,
                           invited_count=invited_count)


@dashboard_bp.route('/profile')
@login_required
def profile():
    badges = db.session.query(UserBadge).filter_by(user_id=current_user.id).all()
    exams = db.session.query(ExamResult).filter_by(user_id=current_user.id)\
        .order_by(ExamResult.created_at.desc()).limit(20).all()
    certs = current_user.certificates

    # Subject-wise performance
    subjects = db.session.query(Subject).filter_by(class_level=current_user.class_level).all()
    subject_stats = []
    for s in subjects:
        results = db.session.query(ExamResult).filter_by(user_id=current_user.id, subject_id=s.id).all()
        if results:
            avg_score = sum(r.score for r in results) / len(results)
            subject_stats.append({'name': s.name, 'avg_score': round(avg_score, 1), 'exams': len(results)})

    return render_template('dashboard/profile.html',
                           badges=badges, exams=exams, certs=certs,
                           subject_stats=subject_stats)


@dashboard_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        current_user.preferred_bot = request.form.get('preferred_bot', 'maxwell')
        current_user.difficulty_mode = request.form.get('difficulty_mode', 'standard')
        current_user.class_level = request.form.get('class_level', '10th')
        current_user.name = request.form.get('name', current_user.name)
        db.session.commit()
        return redirect(url_for('dashboard.index'))

    return render_template('dashboard/settings.html')


@dashboard_bp.route('/leaderboard')
@login_required
def leaderboard():
    students = db.session.query(User).filter_by(role='student', class_level=current_user.class_level)\
        .order_by(User.xp.desc()).limit(50).all()
    return render_template('dashboard/leaderboard.html', students=students)
