import os
import logging
from flask import Flask, render_template, session, redirect, url_for, send_from_directory, request
from config import SECRET_KEY, DEBUG, DATABASE_URL

# VULN: A09 - パスワードを含むリクエストが平文でログに記録される
# Blackbox: ログファイル閲覧で発見
# Whitebox: See solutions/A09_logging_monitoring_failures.md
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s %(message)s',
    filename='/tmp/vulncorp.log'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = SECRET_KEY

# VULN: A05 - セキュリティヘッダなし（CSP, X-Frame-Options等）
# Blackbox: Burp Suite / nikto でレスポンスヘッダ確認
# Whitebox: See solutions/A05_security_misconfiguration.md#missing-security-headers

# VULN: A05 - サーバーバージョン情報をレスポンスヘッダに露出
@app.after_request
def add_header(response):
    response.headers['X-Powered-By'] = 'Flask/3.0.0'
    response.headers['Server'] = 'VulnCorp-Server/1.0 (Python/3.11)'
    return response


# VULN: A09 - 全リクエストをログ記録（パスワード含むPOSTデータも平文で）
@app.before_request
def log_request():
    logger.info(f"[REQUEST] {request.method} {request.path} - Params: {dict(request.form)} - IP: {request.remote_addr}")


# VULN: A05 - ディレクトリリスティング（staticファイル）
# Blackbox: gobuster / nikto で発見
# Whitebox: See solutions/A05_security_misconfiguration.md#directory-listing
@app.route('/static/<path:filename>')
def custom_static(filename):
    """静的ファイルの配信（ディレクトリリスティング付き）"""
    static_dir = os.path.join(app.root_path, 'static')
    full_path = os.path.join(static_dir, filename)
    if os.path.isdir(full_path):
        files = os.listdir(full_path)
        return render_template('errors/directory_listing.html', path=filename, files=files)
    return send_from_directory(static_dir, filename)


# VULN: A05 - .gitディレクトリへのアクセスを許可
# Blackbox: curl http://target/.git/config
# Whitebox: See solutions/A05_security_misconfiguration.md#git-exposure
@app.route('/.git/<path:filename>')
def git_files(filename):
    git_dir = os.path.join(app.root_path, '.git')
    return send_from_directory(git_dir, filename)


# Blueprint登録
from blueprints.auth import auth_bp
from blueprints.admin import admin_bp
from blueprints.profile import profile_bp
from blueprints.board import board_bp
from blueprints.files import files_bp
from blueprints.search import search_bp
from blueprints.tools import tools_bp
from blueprints.api import api_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(board_bp)
app.register_blueprint(files_bp)
app.register_blueprint(search_bp)
app.register_blueprint(tools_bp)
app.register_blueprint(api_bp)


@app.route('/')
def index():
    user = None
    if 'user_id' in session:
        from db import query_db
        user = query_db("SELECT * FROM users WHERE id = %s", (session['user_id'],), one=True)
    return render_template('index.html', user=user)


@app.route('/reset-db')
def reset_db():
    """データベースリセット"""
    from seed import reset_database
    reset_database()
    session.clear()
    return redirect(url_for('index'))


# VULN: A05/A10 - エラーハンドラで内部パス・スタックトレース露出
# Blackbox: 不正入力でエラー誘発 → スタックトレース確認
# Whitebox: See solutions/A05_security_misconfiguration.md#stack-trace-exposure
@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    # VULN: A10 - 内部エラー情報を露出
    return render_template('errors/500.html', error=str(e), path=request.path), 500


if __name__ == '__main__':
    # VULN: A05 - debug=True（Werkzeugデバッガ露出・コード実行可能）
    # Blackbox: エラーを発生させてデバッガUI確認
    # Whitebox: See solutions/A05_security_misconfiguration.md#debug-mode
    app.run(host='0.0.0.0', port=5000, debug=DEBUG)
