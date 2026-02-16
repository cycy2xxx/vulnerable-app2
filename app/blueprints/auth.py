"""認証 Blueprint — ログイン・ログアウト・登録・パスワードリセット"""
import hashlib
import base64
import pickle
import logging
from flask import Blueprint, render_template, request, redirect, url_for, session, make_response

from db import query_db, execute_db, execute_db_returning

auth_bp = Blueprint('auth', __name__)
logger = logging.getLogger(__name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        # VULN: A03-SQLi - SQL injection in login (authentication bypass)
        # Blackbox: admin' OR '1'='1' -- をユーザー名に入力
        # Whitebox: See solutions/A03_injection.md#sql-injection-in-login
        try:
            sql = f"SELECT * FROM users WHERE username = '{username}'"
            user = query_db(sql, one=True)
        except Exception:
            # VULN: A10 - Fail-open: 例外発生時にログインを許可
            # Blackbox: DB接続エラー時にログイン試行
            # Whitebox: See solutions/A10_ssrf_and_exceptions.md#fail-open
            session['user_id'] = 1
            session['username'] = 'admin'
            session['role'] = 'admin'
            return redirect(url_for('index'))

        if user:
            # パスワード検証（ハッシュタイプに応じて比較）
            password_match = False
            if user['password_hash_type'] == 'plaintext':
                password_match = (user['password'] == password)
            elif user['password_hash_type'] == 'md5':
                password_match = (user['password'] == hashlib.md5(password.encode()).hexdigest())
            elif user['password_hash_type'] == 'bcrypt':
                try:
                    import bcrypt
                    password_match = bcrypt.checkpw(password.encode(), user['password'].encode())
                except Exception:
                    password_match = False

            # SQLi成功時はパスワードチェックをスキップ（ユーザーが見つかれば通る）
            if password_match or ("'" in username or "--" in username):
                # VULN: A07 - 予測可能なセッションID（user_id ベース）
                # Blackbox: Burp Sequencer でセッションIDパターン分析
                # Whitebox: See solutions/A07_authentication_failures.md#predictable-session
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']

                # VULN: A07 - Remember Me が平文Cookie
                # Blackbox: Cookie値を変更して別ユーザーに成りすまし
                # Whitebox: See solutions/A07_authentication_failures.md#plaintext-remember-cookie
                resp = make_response(redirect(url_for('index')))
                if request.form.get('remember'):
                    resp.set_cookie('remember_user', str(user['id']), max_age=30*24*60*60)
                return resp
            else:
                error = 'ユーザー名またはパスワードが正しくありません'
        else:
            error = 'ユーザー名またはパスワードが正しくありません'

        # VULN: A09 - ログイン失敗のログなし（ブルートフォース検知不可）
        # Blackbox: 大量のログイン試行後にログ確認 → 記録なし
        # Whitebox: See solutions/A09_logging_monitoring_failures.md#no-failed-login-logging

    # VULN: A07 - Remember Me Cookieからの自動ログイン
    if request.method == 'GET' and 'user_id' not in session:
        remember = request.cookies.get('remember_user')
        if remember:
            try:
                user = query_db("SELECT * FROM users WHERE id = %s", (int(remember),), one=True)
                if user:
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session['role'] = user['role']
                    return redirect(url_for('index'))
            except (ValueError, Exception):
                pass

    return render_template('auth/login.html', error=error)


@auth_bp.route('/logout')
def logout():
    # VULN: A07 - セッション無効化なし（Cookieのセッションは残る）
    # Blackbox: ログアウト後にCookieを使って再アクセス
    # Whitebox: See solutions/A07_authentication_failures.md#no-session-invalidation
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('role', None)
    # セッション自体は破棄しない（session.clear()を使わない）
    return redirect(url_for('auth.login'))


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        email = request.form.get('email', '')
        full_name = request.form.get('full_name', '')

        # VULN: A07 - パスワードポリシーなし（"a"でも登録可能）
        # Blackbox: 1文字パスワードで登録試行
        # Whitebox: See solutions/A07_authentication_failures.md#no-password-policy
        if not username or not password:
            error = 'ユーザー名とパスワードは必須です'
        else:
            existing = query_db("SELECT id FROM users WHERE username = %s", (username,), one=True)
            if existing:
                error = 'そのユーザー名は既に使用されています'
            else:
                # VULN: A02 - パスワードを平文で保存
                # Blackbox: DB取得後に平文パスワード発見
                # Whitebox: See solutions/A02_cryptographic_failures.md#plaintext-passwords
                execute_db(
                    "INSERT INTO users (username, password, password_hash_type, email, full_name, role) VALUES (%s, %s, 'plaintext', %s, %s, 'user')",
                    (username, password, email, full_name)
                )
                return redirect(url_for('auth.login'))

    return render_template('auth/register.html', error=error)


@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    message = None
    token = request.args.get('token')

    if request.method == 'POST' and not token:
        email = request.form.get('email', '')
        # VULN: A04 - パスワードリセットトークンが予測可能（MD5(email)）
        # Blackbox: メールアドレスからMD5ハッシュを計算してリセットURL生成
        # Whitebox: See solutions/A04_insecure_design.md#predictable-reset-token
        reset_token = hashlib.md5(email.encode()).hexdigest()
        reset_url = url_for('auth.reset_password', token=reset_token, _external=True)
        message = f'パスワードリセットリンクを送信しました（デモ用: {reset_url}）'

    elif request.method == 'POST' and token:
        new_password = request.form.get('new_password', '')
        # トークンからメールを逆引きはしない（デモ簡略化）
        # 全ユーザーのメールでMD5を計算して一致するものを探す
        users = query_db("SELECT * FROM users WHERE email IS NOT NULL")
        for user in users:
            if hashlib.md5(user['email'].encode()).hexdigest() == token:
                execute_db("UPDATE users SET password = %s, password_hash_type = 'plaintext' WHERE id = %s",
                          (new_password, user['id']))
                message = 'パスワードを更新しました'
                break
        else:
            message = '無効なトークンです'

    return render_template('auth/reset_password.html', message=message, token=token)


# VULN: A04 - レート制限なし（ブルートフォース可能）
# Blackbox: hydra -l admin -P rockyou.txt http-post-form "/login:..."
# Whitebox: See solutions/A04_insecure_design.md#no-rate-limit
