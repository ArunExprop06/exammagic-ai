"""Certificate generation routes"""
import os
import datetime
from flask import Blueprint, render_template, send_file, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Certificate, ExamResult, Subject

cert_bp = Blueprint('certificate', __name__)

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), '..', 'uploads', 'certificates')
os.makedirs(UPLOAD_DIR, exist_ok=True)


@cert_bp.route('/certificates')
@login_required
def index():
    certs = db.session.query(Certificate).filter_by(user_id=current_user.id)\
        .order_by(Certificate.created_at.desc()).all()
    return render_template('certificates/index.html', certificates=certs)


@cert_bp.route('/certificates/generate/<int:exam_result_id>')
@login_required
def generate(exam_result_id):
    result = db.session.get(ExamResult, exam_result_id)
    if not result or result.user_id != current_user.id:
        return jsonify({'error': 'Not found'}), 404

    if result.score < 80:
        return jsonify({'error': 'Score must be 80%+ for certificate'}), 400

    # Check if already generated
    existing = db.session.query(Certificate).filter_by(
        user_id=current_user.id, cert_type='exam',
    ).filter(Certificate.description.contains(str(exam_result_id))).first()
    if existing:
        return jsonify({'message': 'Certificate already generated', 'id': existing.id})

    # Generate PDF certificate
    subject = db.session.get(Subject, result.subject_id)
    chapter = result.chapter

    title = f"Certificate of Excellence"
    if result.score == 100:
        title = "Certificate of Distinction - Perfect Score"

    description = f"Scored {result.score}% in {chapter.name if chapter else subject.name if subject else 'Exam'} (ID:{exam_result_id})"

    cert = Certificate(
        user_id=current_user.id,
        cert_type='exam',
        title=title,
        description=description,
        score=result.score,
    )
    db.session.add(cert)
    db.session.flush()

    # Generate PDF
    filepath = _generate_cert_pdf(cert, current_user, result, subject, chapter)
    cert.file_path = filepath
    db.session.commit()

    return jsonify({'message': 'Certificate generated!', 'id': cert.id})


@cert_bp.route('/certificates/download/<int:cert_id>')
@login_required
def download(cert_id):
    cert = db.session.get(Certificate, cert_id)
    if not cert or cert.user_id != current_user.id:
        return jsonify({'error': 'Not found'}), 404

    if cert.file_path and os.path.exists(cert.file_path):
        return send_file(cert.file_path, as_attachment=True,
                         download_name=f'ExamMagic_Certificate_{cert.qr_code}.pdf')

    return jsonify({'error': 'File not found'}), 404


@cert_bp.route('/certificates/verify/<code>')
def verify(code):
    cert = db.session.query(Certificate).filter_by(qr_code=code).first()
    if cert:
        user = db.session.get(User, cert.user_id)
        return render_template('certificates/verify.html', cert=cert, user=user)
    return render_template('certificates/verify.html', cert=None, user=None)


def _generate_cert_pdf(cert, user, exam_result, subject, chapter):
    """Generate a PDF certificate."""
    try:
        from fpdf import FPDF
    except ImportError:
        return None

    class CertPDF(FPDF):
        pass

    pdf = CertPDF('L', 'mm', 'A4')  # Landscape
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)

    # Border
    pdf.set_draw_color(79, 70, 229)
    pdf.set_line_width(2)
    pdf.rect(10, 10, 277, 190)
    pdf.set_line_width(0.5)
    pdf.rect(13, 13, 271, 184)

    # Header
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(79, 70, 229)
    pdf.set_y(30)
    pdf.cell(0, 15, 'ExamMagic AI', align='C', new_x='LMARGIN', new_y='NEXT')

    # Title
    pdf.set_font('Helvetica', 'B', 22)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 12, cert.title, align='C', new_x='LMARGIN', new_y='NEXT')

    pdf.ln(8)

    # Presented to
    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, 'This certificate is proudly presented to', align='C', new_x='LMARGIN', new_y='NEXT')

    pdf.ln(5)

    # Student name
    pdf.set_font('Helvetica', 'B', 26)
    pdf.set_text_color(79, 70, 229)
    safe_name = user.name.encode('latin-1', 'replace').decode('latin-1')
    pdf.cell(0, 14, safe_name, align='C', new_x='LMARGIN', new_y='NEXT')

    pdf.ln(5)

    # Achievement
    pdf.set_font('Helvetica', '', 13)
    pdf.set_text_color(60, 60, 60)
    topic = chapter.name if chapter else (subject.name if subject else 'General')
    safe_topic = topic.encode('latin-1', 'replace').decode('latin-1')
    pdf.cell(0, 7, f'For achieving a score of {exam_result.score}% in', align='C', new_x='LMARGIN', new_y='NEXT')
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 7, safe_topic, align='C', new_x='LMARGIN', new_y='NEXT')

    pdf.ln(3)
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f'Class: {user.class_level} | Difficulty: {exam_result.difficulty.title()}', align='C', new_x='LMARGIN', new_y='NEXT')
    pdf.cell(0, 6, f'Questions: {exam_result.total_questions} | Correct: {exam_result.correct} | XP Earned: {exam_result.xp_earned}', align='C', new_x='LMARGIN', new_y='NEXT')

    pdf.ln(8)

    # Date and verification
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(130, 130, 130)
    date_str = cert.created_at.strftime('%d %B %Y')
    pdf.cell(0, 5, f'Date: {date_str} | Verification Code: {cert.qr_code}', align='C', new_x='LMARGIN', new_y='NEXT')
    pdf.cell(0, 5, 'Verify at: exammagic.com/certificates/verify/' + cert.qr_code, align='C', new_x='LMARGIN', new_y='NEXT')

    # Save
    filename = f'cert_{cert.qr_code}.pdf'
    filepath = os.path.join(UPLOAD_DIR, filename)
    pdf.output(filepath)

    return filepath


# Need to import User for verify route
from models import User
