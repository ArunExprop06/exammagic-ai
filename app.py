"""
ExamMagic AI - 3 Wizards. 1 Mission. Your Success.
AI-powered exam preparation with 3 bot personalities.
"""
import os
import sys
from flask import Flask
from extensions import db, login_manager


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'exammagic-secret-2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exammagic.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # Import models after db init to avoid circular import
    import models

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.User, int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.bot import bot_bp
    from routes.exam import exam_bp
    from routes.group import group_bp
    from routes.admin import admin_bp
    from routes.certificate import cert_bp
    from routes.public import public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(bot_bp)
    app.register_blueprint(exam_bp)
    app.register_blueprint(group_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(cert_bp)

    with app.app_context():
        db.create_all()
        seed_data()

    return app


def seed_data():
    from models import User, Subject, Chapter, Question, BadgeTemplate  # noqa: safe inside app context
    from werkzeug.security import generate_password_hash

    # Admin user
    if not db.session.query(User).filter_by(email='admin@exammagic.com').first():
        admin = User(
            name='Admin',
            email='admin@exammagic.com',
            password=generate_password_hash('admin123'),
            role='admin',
        )
        db.session.add(admin)

    # Demo student
    if not db.session.query(User).filter_by(email='student@example.com').first():
        student = User(
            name='Rahul Kumar',
            email='student@example.com',
            password=generate_password_hash('student123'),
            role='student',
            class_level='10th',
        )
        db.session.add(student)

    # Subjects & Chapters for 10th class
    subjects_data = {
        'Physics': [
            ('Light - Reflection and Refraction', 'Mirrors, lenses, image formation, ray diagrams'),
            ('Electricity', 'Current, voltage, resistance, Ohm\'s law, circuits'),
            ('Magnetic Effects of Electric Current', 'Magnetic field, electromagnets, motors'),
            ('Sources of Energy', 'Conventional, non-conventional energy sources'),
            ('Human Eye and Colourful World', 'Eye defects, prism, scattering of light'),
        ],
        'Chemistry': [
            ('Chemical Reactions and Equations', 'Types of reactions, balancing equations'),
            ('Acids, Bases and Salts', 'pH scale, indicators, neutralization'),
            ('Metals and Non-Metals', 'Properties, reactivity series, extraction'),
            ('Carbon and its Compounds', 'Organic chemistry basics, hydrocarbons'),
            ('Periodic Classification of Elements', 'Modern periodic table, trends'),
        ],
        'Mathematics': [
            ('Real Numbers', 'Euclid\'s division, HCF, LCM, irrational numbers'),
            ('Polynomials', 'Zeroes, division algorithm, factorization'),
            ('Pair of Linear Equations', 'Graphical and algebraic methods'),
            ('Quadratic Equations', 'Factorization, formula, nature of roots'),
            ('Arithmetic Progressions', 'nth term, sum of n terms'),
            ('Triangles', 'Similarity, Pythagoras theorem'),
            ('Coordinate Geometry', 'Distance formula, section formula'),
            ('Trigonometry', 'Ratios, identities, heights and distances'),
            ('Circles', 'Tangent, number of tangents from a point'),
            ('Statistics', 'Mean, median, mode of grouped data'),
        ],
        'Biology': [
            ('Life Processes', 'Nutrition, respiration, transportation, excretion'),
            ('Control and Coordination', 'Nervous system, hormones, plant movement'),
            ('How Do Organisms Reproduce', 'Asexual, sexual reproduction'),
            ('Heredity and Evolution', 'Mendel\'s laws, evolution, speciation'),
            ('Our Environment', 'Ecosystem, food chains, ozone depletion'),
        ],
    }

    for subject_name, chapters in subjects_data.items():
        existing = db.session.query(Subject).filter_by(name=subject_name, class_level='10th').first()
        if not existing:
            subject = Subject(name=subject_name, class_level='10th')
            db.session.add(subject)
            db.session.flush()

            for ch_name, ch_desc in chapters:
                chapter = Chapter(
                    name=ch_name,
                    description=ch_desc,
                    subject_id=subject.id,
                    order=chapters.index((ch_name, ch_desc)) + 1,
                )
                db.session.add(chapter)

    # Sample questions for Physics - Light chapter
    physics = db.session.query(Subject).filter_by(name='Physics', class_level='10th').first()
    if physics:
        light_ch = db.session.query(Chapter).filter_by(subject_id=physics.id, name='Light - Reflection and Refraction').first()
        if light_ch and db.session.query(Question).filter_by(chapter_id=light_ch.id).count() == 0:
            questions = [
                {
                    'text': 'The image formed by a concave mirror is observed to be virtual, erect and larger than the object. Where should the object be placed?',
                    'option_a': 'Between the principal focus and the centre of curvature',
                    'option_b': 'At the centre of curvature',
                    'option_c': 'Between the pole and the principal focus',
                    'option_d': 'Beyond the centre of curvature',
                    'correct': 'C',
                    'difficulty': 'standard',
                    'explanation': 'When object is between pole and focus of concave mirror, the image is virtual, erect and magnified.',
                },
                {
                    'text': 'A ray of light travelling in air enters obliquely into water. Does the light ray bend towards or away from the normal?',
                    'option_a': 'Away from the normal',
                    'option_b': 'Towards the normal',
                    'option_c': 'Does not bend',
                    'option_d': 'Bends parallel to the surface',
                    'correct': 'B',
                    'difficulty': 'easy',
                    'explanation': 'When light goes from rarer (air) to denser (water) medium, it bends towards the normal.',
                },
                {
                    'text': 'The refractive index of diamond is 2.42. What is the meaning of this statement?',
                    'option_a': 'Speed of light in diamond is 2.42 times speed in vacuum',
                    'option_b': 'Speed of light in vacuum is 2.42 times speed in diamond',
                    'option_c': 'Diamond is 2.42 times denser than water',
                    'option_d': 'Light bends 2.42 degrees in diamond',
                    'correct': 'B',
                    'difficulty': 'standard',
                    'explanation': 'Refractive index = Speed of light in vacuum / Speed of light in medium. So light travels 2.42 times slower in diamond than in vacuum.',
                },
                {
                    'text': 'An object is placed at a distance of 10 cm from a convex mirror of focal length 15 cm. Find the position of the image.',
                    'option_a': '6 cm behind the mirror',
                    'option_b': '6 cm in front of the mirror',
                    'option_c': '30 cm behind the mirror',
                    'option_d': '30 cm in front of the mirror',
                    'correct': 'A',
                    'difficulty': 'advanced',
                    'explanation': 'Using mirror formula: 1/v + 1/u = 1/f. Here u=-10, f=+15. 1/v = 1/15 - 1/(-10) = 1/15 + 1/10 = 5/30 = 1/6. v = +6 cm (behind mirror).',
                },
                {
                    'text': 'Which of the following lenses would you prefer to use while reading small letters found in a dictionary?',
                    'option_a': 'A concave lens of focal length 50 cm',
                    'option_b': 'A convex lens of focal length 50 cm',
                    'option_c': 'A convex lens of focal length 5 cm',
                    'option_d': 'A concave lens of focal length 5 cm',
                    'correct': 'C',
                    'difficulty': 'easy',
                    'explanation': 'A convex lens with small focal length gives higher magnification, making it ideal as a magnifying glass for reading small letters.',
                },
                {
                    'text': 'The power of a lens is -2.0 D. What type of lens is it and what is its focal length?',
                    'option_a': 'Convex lens, f = 50 cm',
                    'option_b': 'Concave lens, f = -50 cm',
                    'option_c': 'Convex lens, f = -50 cm',
                    'option_d': 'Concave lens, f = 50 cm',
                    'correct': 'B',
                    'difficulty': 'standard',
                    'explanation': 'Negative power means concave (diverging) lens. P = 1/f, so f = 1/(-2) = -0.5 m = -50 cm.',
                },
                {
                    'text': 'A concave lens of focal length 15 cm forms an image 10 cm from the lens. How far is the object from the lens?',
                    'option_a': '30 cm',
                    'option_b': '25 cm',
                    'option_c': '20 cm',
                    'option_d': '6 cm',
                    'correct': 'A',
                    'difficulty': 'jee',
                    'explanation': 'Using lens formula: 1/v - 1/u = 1/f. Here v=-10, f=-15. 1/u = 1/v - 1/f = 1/(-10) - 1/(-15) = -1/10 + 1/15 = -1/30. u = -30 cm.',
                },
                {
                    'text': 'Define 1 dioptre of power of a lens.',
                    'option_a': 'Power of a lens of focal length 1 cm',
                    'option_b': 'Power of a lens of focal length 10 cm',
                    'option_c': 'Power of a lens of focal length 1 m',
                    'option_d': 'Power of a lens of focal length 100 m',
                    'correct': 'C',
                    'difficulty': 'easy',
                    'explanation': '1 dioptre is the power of a lens whose focal length is 1 metre. P = 1/f (in metres).',
                },
            ]

            for q in questions:
                db.session.add(Question(chapter_id=light_ch.id, **q))

    # Badge templates
    badges = [
        ('Welcome', 'Joined ExamMagic AI', 'welcome.png', 0),
        ('First Answer', 'Answered your first question correctly', 'first_answer.png', 10),
        ('On Fire', '5 correct answers in a row', 'on_fire.png', 50),
        ('Unstoppable', '10 correct answers in a row', 'unstoppable.png', 100),
        ('Scholar', 'Score 90%+ in an exam', 'scholar.png', 200),
        ('Perfect Score', 'Score 100% in an exam', 'perfect.png', 500),
        ('Dedicated', '7-day study streak', 'dedicated.png', 150),
        ('Legend', '30-day study streak', 'legend.png', 1000),
        ('Ambassador', 'Invite 5 friends', 'ambassador.png', 300),
        ('Champion', 'Beat a friend in quiz battle', 'champion.png', 100),
        ('Chapter Master', 'Complete all questions in a chapter', 'chapter_master.png', 200),
        ('Subject Master', 'Score 80%+ across all chapters', 'subject_master.png', 500),
    ]

    for name, desc, icon, xp in badges:
        if not db.session.query(BadgeTemplate).filter_by(name=name).first():
            db.session.add(BadgeTemplate(name=name, description=desc, icon=icon, xp_reward=xp))

    db.session.commit()
    print('[ExamMagic] Seed data loaded.')


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8500, debug=True)
