"""Exam and quiz routes"""
import datetime
import random
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from extensions import db
from models import Subject, Chapter, Question, ExamResult, UserBadge, BadgeTemplate, DailyActivity
from bot_engine import get_exam_explanation, BOTS

exam_bp = Blueprint('exam', __name__)


@exam_bp.route('/exam')
@login_required
def index():
    subjects = db.session.query(Subject).filter_by(class_level=current_user.class_level).all()
    return render_template('exam/index.html', subjects=subjects)


@exam_bp.route('/exam/start', methods=['POST'])
@login_required
def start_exam():
    subject_id = request.form.get('subject_id', type=int)
    chapter_id = request.form.get('chapter_id', type=int)
    difficulty = request.form.get('difficulty', current_user.difficulty_mode)
    num_questions = request.form.get('num_questions', 10, type=int)
    exam_type = request.form.get('exam_type', 'chapter_test')

    # Build query
    query = db.session.query(Question)
    if chapter_id:
        query = query.filter_by(chapter_id=chapter_id)
    elif subject_id:
        query = query.join(Chapter).filter(Chapter.subject_id == subject_id)

    # Filter by difficulty
    if difficulty in ('easy', 'standard', 'advanced', 'jee'):
        if difficulty == 'easy':
            query = query.filter(Question.difficulty.in_(['easy', 'standard']))
        elif difficulty == 'jee':
            query = query.filter(Question.difficulty.in_(['advanced', 'jee']))
        else:
            query = query.filter(Question.difficulty == difficulty)

    questions = query.all()
    if not questions:
        # Get all questions for the subject if filtered returns empty
        query = db.session.query(Question)
        if chapter_id:
            query = query.filter_by(chapter_id=chapter_id)
        elif subject_id:
            query = query.join(Chapter).filter(Chapter.subject_id == subject_id)
        questions = query.all()

    if not questions:
        return redirect(url_for('exam.index'))

    # Shuffle and limit
    random.shuffle(questions)
    questions = questions[:num_questions]

    # Convert to JSON-serializable dicts for template tojson filter
    questions_json = [
        {
            'id': q.id,
            'text': q.text,
            'option_a': q.option_a,
            'option_b': q.option_b,
            'option_c': q.option_c,
            'option_d': q.option_d,
        }
        for q in questions
    ]

    # Store question IDs in session-like approach via template
    subject = db.session.get(Subject, subject_id) if subject_id else None
    chapter = db.session.get(Chapter, chapter_id) if chapter_id else None

    bot_name = current_user.preferred_bot or 'maxwell'

    return render_template('exam/take.html',
                           questions=questions_json,
                           subject=subject,
                           chapter=chapter,
                           difficulty=difficulty,
                           exam_type=exam_type,
                           bot_name=bot_name,
                           bot=BOTS.get(bot_name, BOTS['maxwell']))


@exam_bp.route('/exam/submit', methods=['POST'])
@login_required
def submit_exam():
    data = request.json
    answers = data.get('answers', {})  # {question_id: 'A'/'B'/'C'/'D'}
    time_taken = data.get('time_taken', 0)
    subject_id = data.get('subject_id')
    chapter_id = data.get('chapter_id')
    difficulty = data.get('difficulty', 'standard')
    exam_type = data.get('exam_type', 'chapter_test')
    bot_name = data.get('bot', current_user.preferred_bot or 'maxwell')

    total = len(answers)
    correct = 0
    wrong = 0
    results = []

    for qid_str, student_answer in answers.items():
        qid = int(qid_str)
        question = db.session.get(Question, qid)
        if not question:
            continue

        is_correct = question.correct == student_answer
        if is_correct:
            correct += 1
        else:
            wrong += 1

        # Get bot explanation
        explanation = question.explanation or ''
        bot_explanation = get_exam_explanation(
            bot_name, question.text,
            question.correct, student_answer,
            difficulty
        )

        results.append({
            'question_id': qid,
            'question': question.text,
            'options': {
                'A': question.option_a,
                'B': question.option_b,
                'C': question.option_c,
                'D': question.option_d,
            },
            'correct_answer': question.correct,
            'student_answer': student_answer,
            'is_correct': is_correct,
            'explanation': explanation,
            'bot_explanation': bot_explanation,
        })

    skipped = total - correct - wrong
    score = round(correct / total * 100, 1) if total > 0 else 0

    # Calculate XP
    xp = correct * 10
    if score >= 90:
        xp += 50
    if score == 100:
        xp += 100

    # Save result
    exam_result = ExamResult(
        user_id=current_user.id,
        chapter_id=chapter_id,
        subject_id=subject_id,
        exam_type=exam_type,
        total_questions=total,
        correct=correct,
        wrong=wrong,
        skipped=skipped,
        score=score,
        time_taken=time_taken,
        difficulty=difficulty,
        xp_earned=xp,
        bot_used=bot_name,
    )
    db.session.add(exam_result)

    # Update user stats
    current_user.total_questions += total
    current_user.correct_answers += correct
    current_user.total_exams += 1
    current_user.xp += xp

    # Update daily activity
    today = datetime.date.today()
    activity = db.session.query(DailyActivity).filter_by(user_id=current_user.id, date=today).first()
    if not activity:
        activity = DailyActivity(user_id=current_user.id, date=today)
        db.session.add(activity)
    activity.exams_taken += 1
    activity.questions_attempted += total
    activity.correct_answers += correct
    activity.xp_earned += xp

    # Check badges
    badges_earned = _check_badges(current_user, score, correct)

    db.session.commit()

    # Bot celebration message
    if score == 100:
        if bot_name == 'ziggy':
            celebration = "PERFECT SCORE!!! You're ABSOLUTELY CRUSHING IT! I'm doing a victory dance right now!"
        elif bot_name == 'sage':
            celebration = "A perfect score. In the words of Aristotle - 'The roots of education are bitter, but the fruit is sweet.' You've tasted that sweetness today."
        else:
            celebration = "Perfect score achieved. Your preparation is exemplary. You are exam-ready."
    elif score >= 90:
        if bot_name == 'ziggy':
            celebration = f"WOW {score}%! SO CLOSE to perfect! You're a BEAST!"
        elif bot_name == 'sage':
            celebration = f"Remarkable - {score}%. Your understanding runs deep. A few more steps and perfection awaits."
        else:
            celebration = f"Excellent performance - {score}%. Strong fundamentals demonstrated."
    elif score >= 70:
        if bot_name == 'ziggy':
            celebration = f"{score}% - Not bad at all! Let's work on those tricky ones together!"
        elif bot_name == 'sage':
            celebration = f"{score}% - A good foundation. Remember, the master has failed more times than the beginner has tried."
        else:
            celebration = f"{score}% - Satisfactory. Review the incorrect answers and practice more."
    else:
        if bot_name == 'ziggy':
            celebration = f"{score}% - Hey, everyone starts somewhere! Let's go through the wrong ones and you'll nail it next time!"
        elif bot_name == 'sage':
            celebration = f"{score}% - Don't be disheartened. Edison made 1000 unsuccessful attempts before inventing the light bulb. Each wrong answer teaches you something."
        else:
            celebration = f"{score}% - Needs improvement. I recommend reviewing the chapter thoroughly before attempting again."

    return jsonify({
        'score': score,
        'correct': correct,
        'wrong': wrong,
        'total': total,
        'skipped': skipped,
        'xp_earned': xp,
        'time_taken': time_taken,
        'results': results,
        'celebration': celebration,
        'badges_earned': badges_earned,
        'new_level': current_user.level_name,
        'total_xp': current_user.xp,
    })


def _check_badges(user, score, correct_streak=0):
    """Check and award badges."""
    earned = []

    badge_checks = []
    if score >= 90:
        badge_checks.append('Scholar')
    if score == 100:
        badge_checks.append('Perfect Score')
    if user.streak_days >= 7:
        badge_checks.append('Dedicated')
    if user.streak_days >= 30:
        badge_checks.append('Legend')

    for badge_name in badge_checks:
        badge = db.session.query(BadgeTemplate).filter_by(name=badge_name).first()
        if badge:
            existing = db.session.query(UserBadge).filter_by(user_id=user.id, badge_id=badge.id).first()
            if not existing:
                db.session.add(UserBadge(user_id=user.id, badge_id=badge.id))
                user.xp += badge.xp_reward
                earned.append({'name': badge.name, 'description': badge.description, 'xp': badge.xp_reward})

    return earned


@exam_bp.route('/exam/history')
@login_required
def history():
    results = db.session.query(ExamResult).filter_by(user_id=current_user.id)\
        .order_by(ExamResult.created_at.desc()).limit(50).all()
    return render_template('exam/history.html', results=results)
