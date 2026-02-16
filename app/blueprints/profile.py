"""社員プロフィール Blueprint — 閲覧・編集・一覧"""
import base64
import pickle
import logging
from flask import Blueprint, render_template, request, redirect, url_for, session

from db import query_db, execute_db

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')
logger = logging.getLogger(__name__)


@profile_bp.route('/')
def list_profiles():
    """社員一覧"""
    users = query_db("SELECT id, username, full_name, department, role FROM users ORDER BY id")
    return render_template('profile/list.html', users=users)


@profile_bp.route('/<int:user_id>')
def view(user_id):
    """社員プロフィール表示"""
    # VULN: A01-IDOR - IDを変えるだけで他人のプロフィール閲覧可能（認可チェックなし）
    # Blackbox: Burp Intruder でID総当たり（/profile/1 〜 /profile/N）
    # Whitebox: See solutions/A01_broken_access_control.md#idor-profile
    user = query_db("SELECT * FROM users WHERE id = %s", (user_id,), one=True)
    if not user:
        return render_template('errors/404.html'), 404

    # preferences を復元
    preferences = {}
    if user.get('preferences'):
        try:
            # VULN: A08 - pickle デシリアライゼーション（RCE可能）
            # Blackbox: preferences Cookie/フィールドをBase64デコード → pickleペイロード注入
            # Whitebox: See solutions/A08_data_integrity_failures.md#pickle-deserialization
            preferences = pickle.loads(base64.b64decode(user['preferences']))
        except Exception:
            preferences = {}

    return render_template('profile/view.html', profile_user=user, preferences=preferences)


@profile_bp.route('/<int:user_id>/edit', methods=['GET', 'POST'])
def edit(user_id):
    """プロフィール編集"""
    # VULN: A01-IDOR - 他人のプロフィールも編集可能
    # Blackbox: /profile/1/edit に直接アクセスして管理者情報を書き換え
    # Whitebox: See solutions/A01_broken_access_control.md#idor-profile-edit
    user = query_db("SELECT * FROM users WHERE id = %s", (user_id,), one=True)
    if not user:
        return render_template('errors/404.html'), 404

    if request.method == 'POST':
        full_name = request.form.get('full_name', '')
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')
        department = request.form.get('department', '')

        # preferences を pickle でシリアライズ
        prefs = {
            'theme': request.form.get('theme', 'light'),
            'language': request.form.get('language', 'ja'),
            'notifications': request.form.get('notifications', 'on'),
        }
        prefs_serialized = base64.b64encode(pickle.dumps(prefs)).decode()

        execute_db(
            "UPDATE users SET full_name=%s, email=%s, phone=%s, department=%s, preferences=%s WHERE id=%s",
            (full_name, email, phone, department, prefs_serialized, user_id)
        )
        return redirect(url_for('profile.view', user_id=user_id))

    preferences = {}
    if user.get('preferences'):
        try:
            preferences = pickle.loads(base64.b64decode(user['preferences']))
        except Exception:
            preferences = {}

    return render_template('profile/edit.html', profile_user=user, preferences=preferences)
