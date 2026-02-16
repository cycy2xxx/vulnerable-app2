"""管理画面 Blueprint — ユーザー管理・システム設定・DB初期化"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, session

from db import query_db, execute_db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
logger = logging.getLogger(__name__)


# VULN: A01 - 管理画面に認可チェックなし（URLを知っていれば誰でもアクセス可能）
# Blackbox: gobuster でパス発見 → 一般ユーザーや未認証でも /admin/ にアクセス可能
# Whitebox: See solutions/A01_broken_access_control.md#missing-admin-authorization

@admin_bp.route('/')
def dashboard():
    """管理者ダッシュボード"""
    user_count = query_db("SELECT COUNT(*) as count FROM users", one=True)['count']
    post_count = query_db("SELECT COUNT(*) as count FROM posts", one=True)['count']
    file_count = query_db("SELECT COUNT(*) as count FROM files", one=True)['count']

    recent_users = query_db("SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC LIMIT 5")

    return render_template('admin/dashboard.html',
                         user_count=user_count,
                         post_count=post_count,
                         file_count=file_count,
                         recent_users=recent_users)


@admin_bp.route('/users')
def users():
    """ユーザー一覧"""
    all_users = query_db("SELECT id, username, email, full_name, department, role, created_at FROM users ORDER BY id")
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    """ユーザー削除"""
    # VULN: A09 - 管理操作の監査証跡なし
    # Blackbox: ユーザー削除後にログ確認 → 記録なし
    # Whitebox: See solutions/A09_logging_monitoring_failures.md#no-audit-trail
    execute_db("DELETE FROM comments WHERE author_id = %s", (user_id,))
    execute_db("DELETE FROM posts WHERE author_id = %s", (user_id,))
    execute_db("DELETE FROM files WHERE uploaded_by = %s", (user_id,))
    execute_db("DELETE FROM users WHERE id = %s", (user_id,))
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/role', methods=['POST'])
def change_role(user_id):
    """ユーザー権限変更"""
    new_role = request.form.get('role', 'user')
    # VULN: A09 - 権限変更の監査証跡なし
    execute_db("UPDATE users SET role = %s WHERE id = %s", (new_role, user_id))
    return redirect(url_for('admin.users'))


@admin_bp.route('/config')
def config():
    """システム設定表示"""
    # VULN: A05 - 設定情報を画面に表示（SECRET_KEY等）
    # Blackbox: /admin/config にアクセスして設定情報取得
    # Whitebox: See solutions/A05_security_misconfiguration.md#config-exposure
    import config as app_config
    config_items = {
        'SECRET_KEY': app_config.SECRET_KEY,
        'DEBUG': app_config.DEBUG,
        'DATABASE_URL': app_config.DATABASE_URL,
    }
    return render_template('admin/config.html', config=config_items)


@admin_bp.route('/reset-db', methods=['POST'])
def reset_db():
    """データベースリセット"""
    from seed import reset_database
    reset_database()
    session.clear()
    return redirect(url_for('admin.dashboard'))
