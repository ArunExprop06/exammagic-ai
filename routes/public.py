from flask import Blueprint, render_template, request, jsonify, session
from flask_login import current_user

public_bp = Blueprint('public', __name__)


@public_bp.route('/')
def landing():
    if current_user.is_authenticated:
        from flask import redirect, url_for
        return redirect(url_for('dashboard.index'))
    return render_template('public/landing.html')


@public_bp.route('/try-chat')
def try_chat():
    """Try chatting with bots - 2 free messages before login required."""
    bot = request.args.get('bot', 'maxwell')
    return render_template('public/try_chat.html', bot=bot)


@public_bp.route('/api/try-chat', methods=['POST'])
def try_chat_api():
    """Handle trial chat messages. Track count in session."""
    # Track messages in session
    if 'trial_messages' not in session:
        session['trial_messages'] = 0

    session['trial_messages'] += 1

    if session['trial_messages'] > 2:
        return jsonify({
            'status': 'login_required',
            'message': 'You have used your 2 free messages! Login to continue learning with Maxwell, Ziggy & Sage.',
        })

    data = request.json or {}
    message = data.get('message', '').strip()
    bot = data.get('bot', 'maxwell')

    if not message:
        return jsonify({'status': 'error', 'message': 'Please type a question'})

    # Group discussion mode
    if bot == 'group':
        try:
            from bot_engine import get_bot_response
            responses = {}
            for b in ['maxwell', 'ziggy', 'sage']:
                try:
                    responses[b] = get_bot_response(b, message, subject='Physics', chapter='General')
                except:
                    responses[b] = get_group_fallback(b, message)
            return jsonify({
                'status': 'group',
                'responses': responses,
                'remaining': max(0, 2 - session['trial_messages']),
            })
        except:
            responses = {b: get_group_fallback(b, message) for b in ['maxwell', 'ziggy', 'sage']}
            return jsonify({
                'status': 'group',
                'responses': responses,
                'remaining': max(0, 2 - session['trial_messages']),
            })

    # Single bot mode
    try:
        from bot_engine import get_bot_response
        response = get_bot_response(bot, message, subject='Physics', chapter='General')
        return jsonify({
            'status': 'ok',
            'response': response,
            'remaining': max(0, 2 - session['trial_messages']),
        })
    except Exception as e:
        return jsonify({
            'status': 'ok',
            'response': get_single_fallback(bot, message),
            'remaining': max(0, 2 - session['trial_messages']),
        })


def get_group_fallback(bot, question):
    """Smart fallback responses per bot personality for group discussion."""
    q = question.lower()
    if bot == 'maxwell':
        return f"Let me analyze this systematically. '{question}' — This is an important concept. The key principle here involves understanding the fundamental relationship between the variables. I would recommend solving this step by step: First, identify what is given. Second, determine what we need to find. Third, apply the relevant formula. Login for my complete step-by-step solution!"
    elif bot == 'ziggy':
        return f"Ohhh interesting question! 🔥 So basically '{question}' — think of it like this: imagine your phone battery! Just like how your battery drains faster when you use more apps, this concept works similarly. It's all about energy flow, bro! Want the full fun explanation? Login and let's gooo! 🚀"
    else:
        return f"Ah, a seeker of knowledge asks about '{question}'. You know, when Newton first discovered this, he was sitting under an apple tree... The beauty of this concept lies not just in the formula, but in understanding WHY nature works this way. Ancient scholars would say — true learning comes from curiosity. Login to hear the full story! 🌿"


def get_single_fallback(bot, question):
    """Smart fallback for single bot mode."""
    if bot == 'maxwell':
        return f"Excellent question! Let me break this down for you:\n\n📝 **Key Concept:** This relates to a fundamental principle in the syllabus.\n\n**Step 1:** Identify the given information\n**Step 2:** Apply the relevant formula\n**Step 3:** Calculate and verify\n\nLogin for my complete solution with formulas and diagrams! 📊"
    elif bot == 'ziggy':
        return f"YOOO! Great doubt! 🔥\n\nOk so imagine this — it's like your favourite video game. You need power-ups (formulas) to defeat the boss (exam)!\n\nThe trick is super simple once you get it. Think of it like ordering food — input goes in, magic happens, output comes out! 🍕\n\nLogin and I'll explain with MORE fun examples! Let's gooo! 🚀"
    else:
        return f"Greetings, young scholar. 🌿\n\nYour question reminds me of a story... When great scientists first explored this concept, they were driven by the same curiosity you have now.\n\nThe answer lies in understanding not just WHAT happens, but WHY nature designed it this way. Every formula has a story behind it.\n\nLogin and I shall share the full wisdom with you. 📖✨"
