"""Bot chat routes"""
import datetime
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Subject, Chapter, ChatMessage, DailyActivity
from bot_engine import get_bot_response, get_bot_info, BOTS

bot_bp = Blueprint('bot', __name__)


@bot_bp.route('/chat')
@bot_bp.route('/chat/<bot_name>')
@login_required
def chat(bot_name=None):
    bot_name = bot_name or current_user.preferred_bot or 'maxwell'
    if bot_name not in BOTS:
        bot_name = 'maxwell'

    bot = get_bot_info(bot_name)
    subjects = db.session.query(Subject).filter_by(class_level=current_user.class_level).all()

    # Get recent chat history with this bot
    history = db.session.query(ChatMessage).filter_by(
        user_id=current_user.id, bot=bot_name
    ).order_by(ChatMessage.created_at.desc()).limit(20).all()
    history.reverse()

    return render_template('bot/chat.html',
                           bot=bot, bot_name=bot_name,
                           all_bots=BOTS,
                           subjects=subjects,
                           history=history)


@bot_bp.route('/api/chat', methods=['POST'])
@login_required
def api_chat():
    data = request.json
    bot_name = data.get('bot', current_user.preferred_bot or 'maxwell')
    message = data.get('message', '').strip()
    subject = data.get('subject', '')
    chapter = data.get('chapter', '')

    if not message:
        return jsonify({'error': 'Empty message'}), 400

    # Check free tier limit
    if current_user.subscription == 'free':
        today = datetime.date.today()
        today_msgs = db.session.query(ChatMessage).filter(
            ChatMessage.user_id == current_user.id,
            ChatMessage.role == 'user',
            db.func.date(ChatMessage.created_at) == today
        ).count()
        if today_msgs >= 50:  # 50 free questions per day
            return jsonify({
                'reply': "You've reached your daily limit of 5 questions on the free plan. Upgrade to Silver for unlimited questions!",
                'limit_reached': True,
            })

    # Save user message
    db.session.add(ChatMessage(
        user_id=current_user.id, bot=bot_name,
        role='user', message=message,
        subject=subject, chapter=chapter,
    ))

    # Get chat history for context
    history = db.session.query(ChatMessage).filter_by(
        user_id=current_user.id, bot=bot_name
    ).order_by(ChatMessage.created_at.desc()).limit(10).all()
    history.reverse()
    chat_history = [{'role': m.role, 'message': m.message} for m in history]

    # Get bot response
    reply = get_bot_response(
        bot_name, message,
        subject=subject, chapter=chapter,
        difficulty=current_user.difficulty_mode,
        chat_history=chat_history,
    )

    # Save bot response
    db.session.add(ChatMessage(
        user_id=current_user.id, bot=bot_name,
        role='bot', message=reply,
        subject=subject, chapter=chapter,
    ))

    # Update stats
    current_user.total_questions += 1
    _update_daily_activity(current_user.id)
    _update_streak(current_user)

    db.session.commit()

    # Check if we can generate a diagram for this question
    diagram = None
    try:
        from physics_diagrams import get_diagram_for_question
        diagram = get_diagram_for_question(message)
        if diagram:
            print(f'[Bot] Diagram generated: {diagram}')
    except Exception as e:
        print(f'[Bot] Diagram error: {e}')

    return jsonify({'reply': reply, 'bot': bot_name, 'diagram': diagram})


@bot_bp.route('/api/group-chat', methods=['POST'])
@login_required
def api_group_chat():
    """Group discussion — all 3 bots respond to the same question."""
    data = request.json
    message = data.get('message', '').strip()
    subject = data.get('subject', '')
    chapter = data.get('chapter', '')

    if not message:
        return jsonify({'error': 'Empty message'}), 400

    # Save user message once
    db.session.add(ChatMessage(
        user_id=current_user.id, bot='group',
        role='user', message=message,
        subject=subject, chapter=chapter,
    ))

    # Get response from all 3 bots
    responses = []
    for bot_name in ['maxwell', 'ziggy', 'sage']:
        reply = get_bot_response(
            bot_name, message,
            subject=subject, chapter=chapter,
            difficulty=current_user.difficulty_mode,
        )
        responses.append({'bot': bot_name, 'reply': reply})

        # Save each bot's response
        db.session.add(ChatMessage(
            user_id=current_user.id, bot=bot_name,
            role='bot', message=reply,
            subject=subject, chapter=chapter,
        ))

    current_user.total_questions = (current_user.total_questions or 0) + 1
    _update_daily_activity(current_user.id)
    _update_streak(current_user)
    db.session.commit()

    return jsonify({'responses': responses})


@bot_bp.route('/api/chapters/<int:subject_id>')
@login_required
def get_chapters(subject_id):
    chapters = db.session.query(Chapter).filter_by(subject_id=subject_id).order_by(Chapter.order).all()
    return jsonify([{'id': c.id, 'name': c.name} for c in chapters])


def _update_daily_activity(user_id):
    today = datetime.date.today()
    activity = db.session.query(DailyActivity).filter_by(user_id=user_id, date=today).first()
    if not activity:
        activity = DailyActivity(user_id=user_id, date=today)
        db.session.add(activity)
    activity.questions_attempted = (activity.questions_attempted or 0) + 1


def _update_streak(user):
    today = datetime.date.today()
    if user.last_study_date != today:
        if user.last_study_date == today - datetime.timedelta(days=1):
            user.streak_days += 1
        elif user.last_study_date != today:
            user.streak_days = 1
        user.last_study_date = today
