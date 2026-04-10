"""Study group routes"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import StudyGroup, GroupMember, Subject, User
from bot_engine import BOTS

group_bp = Blueprint('group', __name__)


@group_bp.route('/groups')
@login_required
def index():
    my_groups = db.session.query(StudyGroup).join(GroupMember)\
        .filter(GroupMember.user_id == current_user.id).all()
    owned = db.session.query(StudyGroup).filter_by(owner_id=current_user.id).all()
    all_groups = list({g.id: g for g in my_groups + owned}.values())
    subjects = db.session.query(Subject).filter_by(class_level=current_user.class_level).all()
    return render_template('group/index.html', groups=all_groups, subjects=subjects)


@group_bp.route('/groups/create', methods=['POST'])
@login_required
def create():
    name = request.form.get('name', '').strip()
    subject_id = request.form.get('subject_id', type=int)

    if not name:
        flash('Group name required', 'danger')
        return redirect(url_for('group.index'))

    group = StudyGroup(name=name, owner_id=current_user.id, subject_id=subject_id)
    db.session.add(group)
    db.session.flush()

    # Add owner as member
    db.session.add(GroupMember(group_id=group.id, user_id=current_user.id))
    db.session.commit()

    flash(f'Group "{name}" created! Code: {group.code}', 'success')
    return redirect(url_for('group.view', group_id=group.id))


@group_bp.route('/groups/join', methods=['POST'])
@login_required
def join():
    code = request.form.get('code', '').strip().upper()
    group = db.session.query(StudyGroup).filter_by(code=code, is_active=True).first()

    if not group:
        flash('Invalid group code', 'danger')
        return redirect(url_for('group.index'))

    existing = db.session.query(GroupMember).filter_by(group_id=group.id, user_id=current_user.id).first()
    if existing:
        flash('Already in this group', 'info')
        return redirect(url_for('group.view', group_id=group.id))

    member_count = db.session.query(GroupMember).filter_by(group_id=group.id).count()
    if member_count >= group.max_members:
        flash('Group is full', 'danger')
        return redirect(url_for('group.index'))

    db.session.add(GroupMember(group_id=group.id, user_id=current_user.id))
    db.session.commit()

    flash(f'Joined group "{group.name}"!', 'success')
    return redirect(url_for('group.view', group_id=group.id))


@group_bp.route('/groups/<int:group_id>')
@login_required
def view(group_id):
    group = db.session.get(StudyGroup, group_id)
    if not group:
        return redirect(url_for('group.index'))

    # Check membership
    is_member = db.session.query(GroupMember).filter_by(
        group_id=group_id, user_id=current_user.id).first()
    is_owner = group.owner_id == current_user.id

    if not is_member and not is_owner:
        flash('You are not a member of this group', 'danger')
        return redirect(url_for('group.index'))

    members = db.session.query(GroupMember).filter_by(group_id=group_id).all()
    member_users = [db.session.get(User, m.user_id) for m in members]

    return render_template('group/view.html',
                           group=group,
                           members=member_users,
                           is_owner=is_owner,
                           bots=BOTS)
