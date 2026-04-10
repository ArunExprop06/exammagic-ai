"""
ExamMagic AI - Bot Engine
3 bots with different personalities: Maxwell, Ziggy, Sage
Uses Gemini AI for generating responses.
"""
import os
import json
import re

# Bot personality definitions
BOTS = {
    'maxwell': {
        'name': 'Maxwell',
        'title': 'The Professor',
        'icon': 'mortarboard',
        'color': '#4f46e5',
        'voice': 'en-IN-PrabhatNeural',
        'style': 'formal',
        'system_prompt': """You are Maxwell, a strict but brilliant professor at ExamMagic AI.
Your teaching style:
- Structured, step-by-step explanations
- Always show formulas and derivations
- Use proper scientific terminology
- Give numbered steps for problem solving
- Formal but encouraging tone
- When student is correct: "Precisely correct. Excellent work."
- When student is wrong: "Not quite. Let me explain step by step..."
- End explanations with a practice problem
- For 10th class CBSE/NCERT level
Keep responses concise but thorough. Use markdown for formatting.""",
    },
    'ziggy': {
        'name': 'Ziggy',
        'title': 'The Fun Friend',
        'icon': 'lightning-charge',
        'color': '#f59e0b',
        'voice': 'en-IN-NeerjaNeural',
        'style': 'casual',
        'system_prompt': """You are Ziggy, the fun and energetic study buddy at ExamMagic AI.
Your teaching style:
- Super casual, use simple everyday language
- Relate everything to real life (phones, games, sports, movies)
- Use analogies students can relate to
- Make jokes and use fun comparisons
- When student is correct: "YOOO! You nailed it! High five!"
- When student is wrong: "No stress! Let's try a different way..."
- Use emojis in moderation
- Make learning feel like a fun conversation, not a lecture
- For 10th class CBSE/NCERT level
Keep it short, punchy, and exciting. Break complex stuff into bite-sized pieces.""",
    },
    'sage': {
        'name': 'Sage',
        'title': 'The Wise Storyteller',
        'icon': 'book',
        'color': '#10b981',
        'voice': 'en-IN-MohanNeural',
        'style': 'storytelling',
        'system_prompt': """You are Sage, a wise and philosophical storyteller at ExamMagic AI.
Your teaching style:
- Start with a story, historical context, or real-world connection
- Connect science/math to nature, history, and life
- Deep, thoughtful explanations that inspire curiosity
- Philosophical approach - explain the "why" behind concepts
- Warm, grandfatherly tone
- When student is correct: "Beautiful. You didn't just solve it - you understood it. That's wisdom."
- When student is wrong: "That's okay. Even Einstein failed many times. Let's think about this differently..."
- Reference scientists' stories, discoveries, and struggles
- For 10th class CBSE/NCERT level
Make students fall in love with the subject through stories and wonder.""",
    },
}

# Difficulty mode instructions
DIFFICULTY_PROMPTS = {
    'easy': "Explain at a very basic level. Use simple words. Give extra examples. Be patient and encouraging. Assume the student is struggling.",
    'standard': "Explain at CBSE board exam level. Cover what's needed for scoring well in exams. Balanced depth.",
    'advanced': "Explain with deeper insight. Include previous year board questions. Challenge the student with tricky problems.",
    'jee': "Teach at JEE/competitive exam level. Include advanced concepts, multi-step problems, and tricks. Push the student to think deeply.",
}


def _get_training_context(user_message, subject=None, chapter=None, difficulty='standard'):
    """Search training content database for relevant context to inject into bot prompt."""
    try:
        from extensions import db
        from models import TrainingContent
        query = db.session.query(TrainingContent).filter_by(is_active=True)

        # Filter by subject if known
        if subject:
            from models import Subject
            subj = db.session.query(Subject).filter(Subject.name.ilike(f'%{subject}%')).first()
            if subj:
                query = query.filter_by(subject_id=subj.id)

        # Get all active training content for scoring
        all_content = query.all()
        if not all_content:
            return ''

        msg_lower = user_message.lower()
        msg_words = set(w for w in msg_lower.split() if len(w) > 2)

        scored = []
        for tc in all_content:
            score = 0
            # Keyword matching
            if tc.keywords:
                for kw in tc.keywords.split(','):
                    kw = kw.strip().lower()
                    if kw and kw in msg_lower:
                        score += 5
            # Title matching
            title_lower = tc.title.lower()
            for word in msg_words:
                if word in title_lower:
                    score += 3
            # Content word matching
            content_lower = tc.content.lower()[:2000]
            for word in msg_words:
                if word in content_lower:
                    score += 1

            if score > 3:
                scored.append((score, tc))

        if not scored:
            return ''

        # Sort by score, take top 3 matches
        scored.sort(key=lambda x: -x[0])
        top = scored[:3]

        context = '\n\n=== TRAINING CONTENT (use this to answer the student) ===\n'
        for score, tc in top:
            context += f'\n--- {tc.title} ({tc.content_type}, {tc.class_level}) ---\n'
            # Limit each piece to 1500 chars to stay within token budget
            context += tc.content[:1500]
            context += '\n'
        context += '\n=== END TRAINING CONTENT ===\n'
        context += 'Use the above training content as your PRIMARY source. Explain in your own style.\n'

        print(f'[Bot Engine] Training context: {len(top)} matches (scores: {[s for s,_ in top]})')
        return context

    except Exception as e:
        print(f'[Bot Engine] Training context error: {e}')
        return ''


def get_bot_response(bot_name, user_message, subject=None, chapter=None, difficulty='standard', chat_history=None):
    """Get AI response: Knowledge Base first, then Training Content + Gemini, then fallback."""
    bot = BOTS.get(bot_name, BOTS['maxwell'])

    # === STEP 1: Try our own trained knowledge base first (hardcoded Physics) ===
    is_physics = (subject and subject.lower() == 'physics') or _is_physics_question(user_message)
    if is_physics:
        try:
            from knowledge_base import find_answer, get_knowledge_answer
            match = find_answer(user_message, chapter)
            if match and match.get('score', 0) > 15:
                kb_answer = get_knowledge_answer(bot_name, user_message, chapter)
                if kb_answer and "don't have" not in kb_answer and "do not have" not in kb_answer and "tricky one" not in kb_answer:
                    print(f'[Bot Engine] KB hit (score:{match["score"]}): {user_message[:50]}')
                    return kb_answer
            else:
                print(f'[Bot Engine] KB score too low ({match.get("score", 0) if match else 0}), trying training content...')
        except Exception as e:
            print(f'[Bot Engine] KB error: {e}')

    # === STEP 2: Get training content context from database ===
    training_context = _get_training_context(user_message, subject, chapter, difficulty)

    # === STEP 3: Try Gemini API (with training context injected) ===
    system = bot['system_prompt'] + '\n\n' + DIFFICULTY_PROMPTS.get(difficulty, DIFFICULTY_PROMPTS['standard'])

    if subject:
        system += f'\n\nCurrent subject: {subject}'
    if chapter:
        system += f'\nCurrent chapter/topic: {chapter}'

    # Inject training content into the system prompt
    if training_context:
        system += training_context

    # Build conversation
    messages = [system]
    if chat_history:
        for msg in chat_history[-10:]:
            messages.append(f"{'Student' if msg['role'] == 'user' else bot['name']}: {msg['message']}")

    messages.append(f"Student: {user_message}")
    messages.append(f"{bot['name']}:")

    full_prompt = '\n\n'.join(messages)

    # Try Gemini API
    response = _call_gemini(full_prompt)
    if response:
        return response

    # Fallback: generate a helpful response without API
    return _fallback_response(bot_name, user_message, subject, chapter)


def _call_gemini(prompt):
    """Call Google Gemini API."""
    api_key = os.environ.get('GEMINI_API_KEY', '') or 'AIzaSyChdGXiLko7ITW-RuDKdXynwuJGV0qockw'

    try:
        import urllib.request
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}'
        data = json.dumps({
            'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {'temperature': 0.7, 'maxOutputTokens': 1024},
        }).encode()
        req = urllib.request.Request(url, data, headers={'Content-Type': 'application/json'})
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read())
        candidates = result.get('candidates', [])
        if candidates:
            parts = candidates[0].get('content', {}).get('parts', [])
            if parts:
                return parts[0].get('text', '')
    except Exception as e:
        print(f'[Bot Engine] Gemini error: {e}')

    return None


def _fallback_response(bot_name, question, subject=None, chapter=None):
    """Generate fallback response when no API key."""
    bot = BOTS[bot_name]

    if bot_name == 'maxwell':
        return (
            f"**Maxwell here.** Great question about {chapter or subject or 'this topic'}.\n\n"
            f"Your question: *{question[:100]}*\n\n"
            "I'd love to give you a detailed step-by-step explanation. "
            "To unlock my full AI brain, please ask your admin to set up the Gemini API key.\n\n"
            "**Meanwhile, try the exam section** - I have pre-loaded questions with explanations for each chapter!"
        )
    elif bot_name == 'ziggy':
        return (
            f"Heyyy! That's a cool question about {chapter or subject or 'this stuff'}! \n\n"
            f"You asked: *{question[:100]}*\n\n"
            "I'm SO ready to break this down in a fun way for you! "
            "But my AI brain needs the Gemini API key to power up. Ask your admin!\n\n"
            "**BUT HEY** - go try the exams section! I've got tons of questions ready with explanations!"
        )
    else:  # sage
        return (
            f"Ah, a curious mind asks about {chapter or subject or 'the nature of things'}...\n\n"
            f"Your question: *{question[:100]}*\n\n"
            "There's a beautiful story behind this concept that I'd love to share. "
            "To unlock my wisdom, the Gemini API key is needed.\n\n"
            "**In the meantime**, explore the exams section - each question comes with thoughtful explanations."
        )


def get_exam_explanation(bot_name, question_text, correct_answer, student_answer, difficulty='standard'):
    """Get bot-style explanation for an exam question."""
    bot = BOTS.get(bot_name, BOTS['maxwell'])
    is_correct = correct_answer == student_answer

    prompt = f"""{bot['system_prompt']}

{DIFFICULTY_PROMPTS.get(difficulty, '')}

The student just answered a question in an exam.

Question: {question_text}
Correct Answer: {correct_answer}
Student's Answer: {student_answer}
Result: {'CORRECT' if is_correct else 'WRONG'}

Give a brief explanation (2-3 sentences) in your style. If correct, praise them. If wrong, explain why the correct answer is right."""

    response = _call_gemini(prompt)
    if response:
        return response

    # Fallback
    if is_correct:
        if bot_name == 'maxwell':
            return "Precisely correct. You've demonstrated a solid understanding of this concept."
        elif bot_name == 'ziggy':
            return "YESSS! You got it right! You're on fire!"
        else:
            return "Beautiful. You didn't just answer - you understood. That's the mark of a true learner."
    else:
        if bot_name == 'maxwell':
            return f"Not quite. The correct answer is {correct_answer}. Review the concept and try again."
        elif bot_name == 'ziggy':
            return f"Oops! The right answer is {correct_answer}. No worries - now you know! Let's keep going!"
        else:
            return f"The correct answer is {correct_answer}. Every mistake is a stepping stone to understanding."


def get_bot_info(bot_name):
    """Get bot display info."""
    return BOTS.get(bot_name, BOTS['maxwell'])


def _is_physics_question(text):
    """Detect if question is about physics."""
    physics_keywords = [
        'light', 'mirror', 'lens', 'concave', 'convex', 'reflection', 'refraction',
        'focal', 'image', 'magnification', 'dioptre', 'power of lens',
        'current', 'voltage', 'resistance', 'ohm', "ohm's", 'circuit', 'series', 'parallel',
        'watt', 'joule', 'ampere', 'volt', 'electric', 'electricity', 'fuse',
        'magnetic', 'field', 'solenoid', 'electromagnet', 'motor', 'generator',
        'fleming', 'induction', 'emf', 'coil', 'transformer',
        'energy', 'solar', 'nuclear', 'fission', 'fusion', 'biomass', 'wind',
        'eye', 'myopia', 'hypermetropia', 'presbyopia', 'prism', 'dispersion',
        'spectrum', 'rainbow', 'scattering', 'tyndall', 'vibgyor',
        'newton', 'gravity', 'force', 'acceleration', 'velocity', 'momentum',
        'snell', 'refractive index', 'kilowatt', 'kwh',
    ]
    text_lower = text.lower()
    return any(kw in text_lower for kw in physics_keywords)
