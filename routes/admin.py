"""Admin dashboard routes"""
import os
import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import (User, Subject, Chapter, Question, ExamResult, StudyGroup,
                    Certificate, DailyActivity, TrainingContent, TrainingFile)

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/admin')
@login_required
@admin_required
def index():
    stats = {
        'total_students': db.session.query(User).filter_by(role='student').count(),
        'total_questions': db.session.query(Question).count(),
        'total_exams': db.session.query(ExamResult).count(),
        'total_groups': db.session.query(StudyGroup).count(),
        'total_certificates': db.session.query(Certificate).count(),
        'subjects': db.session.query(Subject).count(),
    }

    # Subscription breakdown
    stats['free_users'] = db.session.query(User).filter_by(role='student', subscription='free').count()
    stats['silver_users'] = db.session.query(User).filter_by(role='student', subscription='silver').count()
    stats['gold_users'] = db.session.query(User).filter_by(role='student', subscription='gold').count()
    stats['diamond_users'] = db.session.query(User).filter_by(role='student', subscription='diamond').count()

    # Recent students
    recent_students = db.session.query(User).filter_by(role='student')\
        .order_by(User.created_at.desc()).limit(10).all()

    # Recent exams
    recent_exams = db.session.query(ExamResult)\
        .order_by(ExamResult.created_at.desc()).limit(10).all()

    # Top students
    top_students = db.session.query(User).filter_by(role='student')\
        .order_by(User.xp.desc()).limit(10).all()

    # Today's activity
    today = datetime.date.today()
    today_activity = db.session.query(DailyActivity).filter_by(date=today).all()
    stats['today_questions'] = sum(a.questions_attempted for a in today_activity)
    stats['today_exams'] = sum(a.exams_taken for a in today_activity)
    stats['today_active'] = len(set(a.user_id for a in today_activity))

    return render_template('admin/index.html',
                           stats=stats,
                           recent_students=recent_students,
                           recent_exams=recent_exams,
                           top_students=top_students)


@admin_bp.route('/admin/questions')
@login_required
@admin_required
def questions():
    subjects = db.session.query(Subject).all()
    subject_id = request.args.get('subject_id', type=int)
    chapter_id = request.args.get('chapter_id', type=int)

    query = db.session.query(Question)
    if chapter_id:
        query = query.filter_by(chapter_id=chapter_id)
    elif subject_id:
        query = query.join(Chapter).filter(Chapter.subject_id == subject_id)

    questions_list = query.order_by(Question.id.desc()).all()

    return render_template('admin/questions.html',
                           subjects=subjects,
                           questions=questions_list,
                           selected_subject=subject_id,
                           selected_chapter=chapter_id)


@admin_bp.route('/admin/questions/add', methods=['POST'])
@login_required
@admin_required
def add_question():
    q = Question(
        chapter_id=request.form.get('chapter_id', type=int),
        text=request.form.get('text', ''),
        option_a=request.form.get('option_a', ''),
        option_b=request.form.get('option_b', ''),
        option_c=request.form.get('option_c', ''),
        option_d=request.form.get('option_d', ''),
        correct=request.form.get('correct', 'A'),
        difficulty=request.form.get('difficulty', 'standard'),
        explanation=request.form.get('explanation', ''),
    )
    db.session.add(q)
    db.session.commit()
    flash('Question added!', 'success')
    return redirect(url_for('admin.questions'))


@admin_bp.route('/admin/students')
@login_required
@admin_required
def students():
    students_list = db.session.query(User).filter_by(role='student')\
        .order_by(User.xp.desc()).all()
    return render_template('admin/students.html', students=students_list)


# ─── BOT TRAINING PANEL ───────────────────────────────────

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'training')


@admin_bp.route('/admin/training')
@login_required
@admin_required
def training():
    subjects = db.session.query(Subject).all()
    subject_id = request.args.get('subject_id', type=int)
    chapter_id = request.args.get('chapter_id', type=int)
    content_type = request.args.get('content_type', '')
    class_level = request.args.get('class_level', '')

    # Query training content
    query = db.session.query(TrainingContent)
    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    if chapter_id:
        query = query.filter_by(chapter_id=chapter_id)
    if content_type:
        query = query.filter_by(content_type=content_type)
    if class_level:
        query = query.filter_by(class_level=class_level)
    contents = query.order_by(TrainingContent.id.desc()).all()

    # Query training files
    file_query = db.session.query(TrainingFile)
    if subject_id:
        file_query = file_query.filter_by(subject_id=subject_id)
    files = file_query.order_by(TrainingFile.id.desc()).all()

    # Stats
    stats = {
        'total_content': db.session.query(TrainingContent).filter_by(is_active=True).count(),
        'total_files': db.session.query(TrainingFile).count(),
        'notes': db.session.query(TrainingContent).filter_by(content_type='notes', is_active=True).count(),
        'formulas': db.session.query(TrainingContent).filter_by(content_type='formula', is_active=True).count(),
        'concepts': db.session.query(TrainingContent).filter_by(content_type='concept', is_active=True).count(),
        'pyqs': db.session.query(TrainingContent).filter_by(content_type='pyq', is_active=True).count(),
    }

    return render_template('admin/training.html',
                           subjects=subjects, contents=contents, files=files, stats=stats,
                           selected_subject=subject_id, selected_chapter=chapter_id,
                           selected_type=content_type, selected_level=class_level)


@admin_bp.route('/admin/training/add', methods=['POST'])
@login_required
@admin_required
def add_training():
    tc = TrainingContent(
        subject_id=request.form.get('subject_id', type=int),
        chapter_id=request.form.get('chapter_id', type=int) or None,
        title=request.form.get('title', '').strip(),
        content_type=request.form.get('content_type', 'notes'),
        content=request.form.get('content', '').strip(),
        class_level=request.form.get('class_level', '10th'),
        difficulty=request.form.get('difficulty', 'standard'),
        keywords=request.form.get('keywords', '').strip(),
    )
    db.session.add(tc)
    db.session.commit()
    flash(f'Training content "{tc.title}" added!', 'success')
    return redirect(url_for('admin.training'))


@admin_bp.route('/admin/training/edit/<int:content_id>', methods=['POST'])
@login_required
@admin_required
def edit_training(content_id):
    tc = db.session.get(TrainingContent, content_id)
    if not tc:
        flash('Content not found', 'danger')
        return redirect(url_for('admin.training'))

    tc.title = request.form.get('title', tc.title).strip()
    tc.content = request.form.get('content', tc.content).strip()
    tc.content_type = request.form.get('content_type', tc.content_type)
    tc.class_level = request.form.get('class_level', tc.class_level)
    tc.difficulty = request.form.get('difficulty', tc.difficulty)
    tc.keywords = request.form.get('keywords', tc.keywords or '').strip()
    tc.subject_id = request.form.get('subject_id', type=int) or tc.subject_id
    tc.chapter_id = request.form.get('chapter_id', type=int) or tc.chapter_id
    db.session.commit()
    flash('Content updated!', 'success')
    return redirect(url_for('admin.training'))


@admin_bp.route('/admin/training/delete/<int:content_id>', methods=['POST'])
@login_required
@admin_required
def delete_training(content_id):
    tc = db.session.get(TrainingContent, content_id)
    if tc:
        db.session.delete(tc)
        db.session.commit()
        flash('Content deleted', 'info')
    return redirect(url_for('admin.training'))


@admin_bp.route('/admin/training/toggle/<int:content_id>', methods=['POST'])
@login_required
@admin_required
def toggle_training(content_id):
    tc = db.session.get(TrainingContent, content_id)
    if tc:
        tc.is_active = not tc.is_active
        db.session.commit()
    return jsonify({'active': tc.is_active if tc else False})


@admin_bp.route('/admin/training/upload', methods=['POST'])
@login_required
@admin_required
def upload_training_file():
    file = request.files.get('file')
    subject_id = request.form.get('subject_id', type=int)
    chapter_id = request.form.get('chapter_id', type=int) or None
    class_level = request.form.get('class_level', '10th')

    if not file or not subject_id:
        flash('File and subject required', 'danger')
        return redirect(url_for('admin.training'))

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    original = file.filename
    filename = secure_filename(f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{original}")
    filepath = os.path.join(UPLOAD_DIR, filename)
    file.save(filepath)

    # Extract text from PDF
    extracted = ''
    if original.lower().endswith('.pdf'):
        extracted = _extract_pdf_text(filepath)
    elif original.lower().endswith('.txt'):
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                extracted = f.read()
        except:
            pass

    tf = TrainingFile(
        subject_id=subject_id,
        chapter_id=chapter_id,
        filename=filename,
        original_name=original,
        file_size=os.path.getsize(filepath),
        extracted_text=extracted[:50000] if extracted else None,
        status='processed' if extracted else 'uploaded',
        class_level=class_level,
    )
    db.session.add(tf)
    db.session.commit()

    if extracted:
        flash(f'File uploaded & text extracted ({len(extracted)} chars)!', 'success')
    else:
        flash('File uploaded! Text extraction not available for this format.', 'info')
    return redirect(url_for('admin.training'))


@admin_bp.route('/admin/training/delete-file/<int:file_id>', methods=['POST'])
@login_required
@admin_required
def delete_training_file(file_id):
    tf = db.session.get(TrainingFile, file_id)
    if tf:
        filepath = os.path.join(UPLOAD_DIR, tf.filename)
        if os.path.exists(filepath):
            os.remove(filepath)
        db.session.delete(tf)
        db.session.commit()
        flash('File deleted', 'info')
    return redirect(url_for('admin.training'))


@admin_bp.route('/admin/training/test-bot', methods=['POST'])
@login_required
@admin_required
def test_bot():
    """Test a bot with training content context."""
    from bot_engine import get_bot_response
    data = request.json
    bot_name = data.get('bot', 'maxwell')
    question = data.get('question', '')
    subject = data.get('subject', '')
    chapter = data.get('chapter', '')
    difficulty = data.get('difficulty', 'standard')

    response = get_bot_response(bot_name, question, subject=subject, chapter=chapter, difficulty=difficulty)
    return jsonify({'response': response, 'bot': bot_name})


@admin_bp.route('/admin/training/bulk-add', methods=['POST'])
@login_required
@admin_required
def bulk_add_training():
    """Bulk add training content from a file's extracted text — split by sections."""
    file_id = request.form.get('file_id', type=int)
    subject_id = request.form.get('subject_id', type=int)
    chapter_id = request.form.get('chapter_id', type=int) or None
    class_level = request.form.get('class_level', '10th')

    tf = db.session.get(TrainingFile, file_id)
    if not tf or not tf.extracted_text:
        flash('No extracted text in this file', 'danger')
        return redirect(url_for('admin.training'))

    # Clean and split text into sections
    text = _clean_extracted_text(tf.extracted_text)
    sections = [s.strip() for s in text.split('\n\n') if s.strip() and len(s.strip()) > 50]

    added = 0
    for section in sections[:100]:  # Max 100 sections
        # Use first line as title
        lines = section.split('\n')
        title = lines[0][:300].strip()

        # Skip junk sections
        if len(title) < 10 or 'download' in title.lower() or 'http' in title.lower():
            continue

        content = section

        # Auto-generate keywords from content
        keywords = _auto_keywords(content)

        tc = TrainingContent(
            subject_id=subject_id,
            chapter_id=chapter_id,
            title=title,
            content_type='notes',
            content=content,
            class_level=class_level,
            difficulty='standard',
            keywords=keywords,
        )
        db.session.add(tc)
        added += 1

    db.session.commit()
    flash(f'{added} sections added from file!', 'success')
    return redirect(url_for('admin.training'))


def _extract_pdf_text(filepath):
    """Extract text from PDF file. Tries pypdf first, then OCR for image-based PDFs."""
    text = ''

    # Step 1: Try pypdf (fast, works for text-based PDFs)
    try:
        from pypdf import PdfReader
        reader = PdfReader(filepath)
        for page in reader.pages:
            page_text = page.extract_text() or ''
            text += page_text + '\n\n'
    except ImportError:
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(filepath)
            for page in reader.pages:
                text += (page.extract_text() or '') + '\n\n'
        except ImportError:
            pass
    except Exception as e:
        print(f'PDF text extraction error: {e}')

    # Clean: remove watermarks and junk lines
    text = _clean_extracted_text(text)

    # Step 2: If text is too short, PDF is likely image-based — try OCR
    if len(text.strip()) < 100:
        print('[PDF] Text too short, trying OCR...')
        ocr_text = _ocr_pdf(filepath)
        if ocr_text and len(ocr_text) > len(text):
            text = ocr_text

    return text.strip()


def _auto_keywords(text):
    """Auto-extract keywords from content for bot matching."""
    # Science/math terms that are good keywords
    important_terms = [
        'force', 'gravity', 'newton', 'acceleration', 'velocity', 'momentum', 'mass', 'weight',
        'friction', 'pressure', 'work', 'energy', 'power', 'kinetic', 'potential',
        'light', 'mirror', 'lens', 'concave', 'convex', 'reflection', 'refraction', 'focal',
        'image', 'magnification', 'dioptre', 'prism', 'dispersion', 'spectrum',
        'current', 'voltage', 'resistance', 'ohm', 'circuit', 'series', 'parallel',
        'watt', 'joule', 'ampere', 'electric', 'electricity', 'fuse',
        'magnetic', 'solenoid', 'electromagnet', 'motor', 'generator', 'induction',
        'eye', 'myopia', 'hypermetropia', 'presbyopia', 'retina', 'cornea',
        'atom', 'molecule', 'element', 'compound', 'mixture', 'reaction',
        'acid', 'base', 'salt', 'pH', 'indicator', 'neutralization',
        'metal', 'non-metal', 'oxide', 'corrosion', 'alloy',
        'carbon', 'organic', 'hydrocarbon', 'polymer', 'ethanol',
        'periodic', 'atomic number', 'valency', 'electron',
        'cell', 'tissue', 'organ', 'photosynthesis', 'respiration', 'digestion',
        'hormone', 'neuron', 'brain', 'reflex',
        'reproduction', 'DNA', 'gene', 'heredity', 'evolution',
        'ecosystem', 'food chain', 'biodiversity', 'ozone',
        'equation', 'polynomial', 'quadratic', 'linear', 'arithmetic', 'progression',
        'triangle', 'circle', 'area', 'volume', 'surface',
        'trigonometry', 'sine', 'cosine', 'tangent', 'probability', 'statistics', 'mean', 'median',
        'coordinate', 'geometry', 'slope', 'distance',
        'formula', 'theorem', 'proof', 'derivation',
    ]
    text_lower = text.lower()
    found = [term for term in important_terms if term in text_lower]
    return ', '.join(found[:15])  # Max 15 keywords


def _clean_extracted_text(text):
    """Remove watermarks, junk lines, and clean up extracted PDF text."""
    if not text:
        return ''

    lines = text.split('\n')
    clean_lines = []
    seen = set()

    for line in lines:
        stripped = line.strip()
        # Skip empty lines
        if not stripped:
            if clean_lines and clean_lines[-1] != '':
                clean_lines.append('')
            continue
        # Skip watermarks and junk
        lower = stripped.lower()
        if any(junk in lower for junk in [
            'downloaded from', 'studiestoday', 'www.', 'http', '.com', '.org',
            'all rights reserved', 'copyright', 'page ', 'chapter -',
            'visit us at', 'for more', 'click here',
        ]):
            continue
        # Skip very short lines (page numbers etc)
        if len(stripped) < 5:
            continue
        # Skip duplicates
        if stripped in seen:
            continue
        seen.add(stripped)
        clean_lines.append(stripped)

    return '\n'.join(clean_lines).strip()


def _ocr_pdf(filepath):
    """OCR image-based PDF using Gemini Vision API."""
    try:
        import json
        import base64
        import urllib.request

        api_key = 'AIzaSyChdGXiLko7ITW-RuDKdXynwuJGV0qockw'

        # Convert PDF pages to images, then OCR via Gemini
        # First try: send PDF directly to Gemini (it supports PDFs)
        with open(filepath, 'rb') as f:
            pdf_bytes = f.read()

        # Gemini supports PDF as inline_data
        b64_data = base64.b64encode(pdf_bytes).decode('utf-8')

        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}'
        payload = {
            'contents': [{
                'parts': [
                    {'inline_data': {'mime_type': 'application/pdf', 'data': b64_data}},
                    {'text': 'Extract ALL the text content from this PDF. Include all formulas, definitions, examples, and explanations. Format it clearly with proper headings and paragraphs. Do not add any commentary - just extract the text as-is.'}
                ]
            }],
            'generationConfig': {'temperature': 0.1, 'maxOutputTokens': 8192},
        }

        data = json.dumps(payload).encode()
        req = urllib.request.Request(url, data, headers={'Content-Type': 'application/json'})
        resp = urllib.request.urlopen(req, timeout=60)
        result = json.loads(resp.read())

        candidates = result.get('candidates', [])
        if candidates:
            parts = candidates[0].get('content', {}).get('parts', [])
            if parts:
                extracted = parts[0].get('text', '')
                print(f'[PDF OCR] Gemini extracted {len(extracted)} chars')
                return extracted

    except Exception as e:
        print(f'[PDF OCR] Gemini OCR error: {e}')

    return ''
