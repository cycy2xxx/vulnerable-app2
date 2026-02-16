"""ファイル共有 Blueprint — ファイル一覧・アップロード・ダウンロード"""
import os
import logging
from flask import Blueprint, render_template, request, redirect, url_for, session, send_file, abort

from db import query_db, execute_db, execute_db_returning

files_bp = Blueprint('files', __name__, url_prefix='/files')
logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')


@files_bp.route('/')
def list_files():
    """ファイル一覧"""
    files = query_db("""
        SELECT f.*, u.username, u.full_name
        FROM files f
        JOIN users u ON f.uploaded_by = u.id
        ORDER BY f.created_at DESC
    """)
    return render_template('files/list.html', files=files)


@files_bp.route('/download')
def download():
    """ファイルダウンロード"""
    file_id = request.args.get('id')
    filepath = request.args.get('path')

    if filepath:
        # VULN: A03-PathTraversal - パス検証なしでファイル読み取り
        # Blackbox: /files/download?path=../../../etc/passwd
        # Whitebox: See solutions/A03_injection.md#directory-traversal
        full_path = os.path.join(DATA_DIR, filepath)
        if os.path.exists(full_path):
            return send_file(full_path, as_attachment=True)
        abort(404)

    if file_id:
        # VULN: A01 - 他ユーザーのファイルをIDで取得可能（認可チェックなし）
        # Blackbox: Burp Repeater で file_id を変更
        # Whitebox: See solutions/A01_broken_access_control.md#file-download-idor
        file_record = query_db("SELECT * FROM files WHERE id = %s", (file_id,), one=True)
        if file_record:
            full_path = os.path.join(os.path.dirname(DATA_DIR), file_record['filepath'])
            if os.path.exists(full_path):
                return send_file(full_path, as_attachment=True,
                               download_name=file_record['filename'])
        abort(404)

    abort(400)


@files_bp.route('/upload', methods=['GET', 'POST'])
def upload():
    """ファイルアップロード"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        file = request.files.get('file')
        description = request.form.get('description', '')
        department = request.form.get('department', '')
        is_confidential = request.form.get('is_confidential') == 'on'

        if file and file.filename:
            # ファイルを保存（ファイル名サニタイズなし — 意図的）
            filepath = os.path.join(DATA_DIR, file.filename)
            file.save(filepath)

            execute_db(
                "INSERT INTO files (filename, filepath, description, uploaded_by, department, is_confidential) VALUES (%s, %s, %s, %s, %s, %s)",
                (file.filename, f'data/{file.filename}', description, session['user_id'], department, is_confidential)
            )
            return redirect(url_for('files.list_files'))

    return render_template('files/upload.html')
