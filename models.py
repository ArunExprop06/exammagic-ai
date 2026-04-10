"""ExamMagic AI - Database Models"""
import datetime
import uuid
from extensions import db
from flask_login import UserMixin


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='student')  # admin, student, parent
    class_level = db.Column(db.String(20), default='10th')  # 10th, 11th, 12th, JEE, NEET
    avatar = db.Column(db.String(50), default='default')
    preferred_bot = db.Column(db.String(20), default='maxwell')  # maxwell, ziggy, sage
    difficulty_mode = db.Column(db.String(20), default='standard')  # easy, standard, advanced, jee
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.String(20), default='Beginner')
    streak_days = db.Column(db.Integer, default=0)
    last_study_date = db.Column(db.Date)
    total_questions = db.Column(db.Integer, default=0)
    correct_answers = db.Column(db.Integer, default=0)
    total_exams = db.Column(db.Integer, default=0)
    subscription = db.Column(db.String(20), default='free')  # free, silver, gold, diamond
    subscription_end = db.Column(db.DateTime)
    invite_code = db.Column(db.String(20), unique=True)
    invited_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    parent_email = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    badges = db.relationship('UserBadge', backref='user', lazy=True)
    exam_results = db.relationship('ExamResult', backref='user', lazy=True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.invite_code:
            self.invite_code = uuid.uuid4().hex[:8].upper()

    @property
    def accuracy(self):
        if self.total_questions == 0:
            return 0
        return round(self.correct_answers / self.total_questions * 100, 1)

    @property
    def level_name(self):
        if self.xp >= 50000: return 'Legend'
        if self.xp >= 15000: return 'Grandmaster'
        if self.xp >= 5000: return 'Master'
        if self.xp >= 1500: return 'Expert'
        if self.xp >= 500: return 'Scholar'
        if self.xp >= 100: return 'Learner'
        return 'Beginner'

    @property
    def xp_for_next_level(self):
        levels = [0, 100, 500, 1500, 5000, 15000, 50000]
        for threshold in levels:
            if self.xp < threshold:
                return threshold
        return 50000

    @property
    def is_premium(self):
        return self.subscription in ('silver', 'gold', 'diamond')


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    class_level = db.Column(db.String(20), default='10th')
    icon = db.Column(db.String(50), default='book')
    color = db.Column(db.String(20), default='#4f46e5')
    chapters = db.relationship('Chapter', backref='subject', lazy=True, order_by='Chapter.order')


class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    order = db.Column(db.Integer, default=1)
    questions = db.relationship('Question', backref='chapter', lazy=True)


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=False)
    option_d = db.Column(db.String(500), nullable=False)
    correct = db.Column(db.String(1), nullable=False)  # A, B, C, D
    difficulty = db.Column(db.String(20), default='standard')  # easy, standard, advanced, jee
    explanation = db.Column(db.Text)
    image_url = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)


class ExamResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))
    exam_type = db.Column(db.String(30), default='chapter_test')  # chapter_test, mock, quiz_battle, boss_battle
    total_questions = db.Column(db.Integer, default=0)
    correct = db.Column(db.Integer, default=0)
    wrong = db.Column(db.Integer, default=0)
    skipped = db.Column(db.Integer, default=0)
    score = db.Column(db.Float, default=0)
    time_taken = db.Column(db.Integer, default=0)  # seconds
    difficulty = db.Column(db.String(20), default='standard')
    xp_earned = db.Column(db.Integer, default=0)
    bot_used = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    chapter = db.relationship('Chapter', backref='results')
    subject_rel = db.relationship('Subject', backref='results')


class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bot = db.Column(db.String(20), nullable=False)  # maxwell, ziggy, sage
    role = db.Column(db.String(10), nullable=False)  # user, bot
    message = db.Column(db.Text, nullable=False)
    subject = db.Column(db.String(50))
    chapter = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    user = db.relationship('User', backref='messages')


class BadgeTemplate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    icon = db.Column(db.String(100))
    xp_reward = db.Column(db.Integer, default=0)


class UserBadge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badge_template.id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    badge = db.relationship('BadgeTemplate')


class StudyGroup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(10), unique=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))
    max_members = db.Column(db.Integer, default=10)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    owner = db.relationship('User', backref='owned_groups')
    subject = db.relationship('Subject')
    members = db.relationship('GroupMember', backref='group', lazy=True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.code:
            self.code = uuid.uuid4().hex[:6].upper()


class GroupMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('study_group.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    user = db.relationship('User', backref='group_memberships')


class Certificate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    cert_type = db.Column(db.String(30))  # chapter, subject, mock_topper, monthly_champion, course
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    score = db.Column(db.Float)
    qr_code = db.Column(db.String(50))  # verification code
    file_path = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    user = db.relationship('User', backref='certificates')

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.qr_code:
            self.qr_code = 'EM-' + uuid.uuid4().hex[:10].upper()


class TrainingContent(db.Model):
    """Training content for bots — notes, syllabus, concepts per subject/chapter."""
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'))
    title = db.Column(db.String(300), nullable=False)
    content_type = db.Column(db.String(30), default='notes')  # notes, syllabus, formula, concept, tip, pyq
    content = db.Column(db.Text, nullable=False)
    class_level = db.Column(db.String(20), default='10th')  # 10th, 11th, 12th, JEE, NEET
    difficulty = db.Column(db.String(20), default='standard')
    keywords = db.Column(db.Text)  # comma-separated keywords for matching
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    subject = db.relationship('Subject', backref='training_contents')
    chapter = db.relationship('Chapter', backref='training_contents')


class TrainingFile(db.Model):
    """Uploaded files (PDFs, docs) for bot training."""
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'))
    filename = db.Column(db.String(300), nullable=False)
    original_name = db.Column(db.String(300))
    file_size = db.Column(db.Integer, default=0)
    extracted_text = db.Column(db.Text)  # Extracted text from PDF/doc for bot use
    status = db.Column(db.String(20), default='uploaded')  # uploaded, processed, failed
    class_level = db.Column(db.String(20), default='10th')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    subject = db.relationship('Subject', backref='training_files')
    chapter = db.relationship('Chapter', backref='training_files')


class DailyActivity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.date.today)
    questions_attempted = db.Column(db.Integer, default=0)
    correct_answers = db.Column(db.Integer, default=0)
    time_spent = db.Column(db.Integer, default=0)  # minutes
    xp_earned = db.Column(db.Integer, default=0)
    exams_taken = db.Column(db.Integer, default=0)

    user = db.relationship('User', backref='activities')
