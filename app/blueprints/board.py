"""掲示板 Blueprint — 投稿一覧・投稿詳細・コメント"""
import logging
from flask import Blueprint, render_template, request, redirect, url_for, session
from markupsafe import Markup

from db import query_db, execute_db, execute_db_returning

board_bp = Blueprint('board', __name__, url_prefix='/board')
logger = logging.getLogger(__name__)


@board_bp.route('/')
def list_posts():
    """投稿一覧"""
    posts = query_db("""
        SELECT p.*, u.username, u.full_name
        FROM posts p
        JOIN users u ON p.author_id = u.id
        ORDER BY p.created_at DESC
    """)
    return render_template('board/list.html', posts=posts)


@board_bp.route('/post/<int:post_id>')
def detail(post_id):
    """投稿詳細 + コメント"""
    post = query_db("""
        SELECT p.*, u.username, u.full_name
        FROM posts p
        JOIN users u ON p.author_id = u.id
        WHERE p.id = %s
    """, (post_id,), one=True)

    if not post:
        return render_template('errors/404.html'), 404

    comments = query_db("""
        SELECT c.*, u.username, u.full_name
        FROM comments c
        JOIN users u ON c.author_id = u.id
        WHERE c.post_id = %s
        ORDER BY c.created_at ASC
    """, (post_id,))

    # VULN: A03-XSS - Stored XSS（コメント内容がエスケープされずに表示される）
    # テンプレート側で | safe フィルタを使用
    # Blackbox: <script>alert(document.cookie)</script> をコメントに投稿
    # Whitebox: See solutions/A03_injection.md#stored-xss-in-board

    return render_template('board/detail.html', post=post, comments=comments)


@board_bp.route('/post/new', methods=['GET', 'POST'])
def new_post():
    """新規投稿"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        # VULN: A04/A08 - CSRFトークンなし（外部サイトから投稿を作成可能）
        # Blackbox: 外部HTMLからPOSTリクエストを送信して投稿作成
        # Whitebox: See solutions/A04_insecure_design.md#no-csrf-protection
        title = request.form.get('title', '')
        content = request.form.get('content', '')
        category = request.form.get('category', '一般')

        execute_db(
            "INSERT INTO posts (title, content, author_id, category) VALUES (%s, %s, %s, %s)",
            (title, content, session['user_id'], category)
        )
        return redirect(url_for('board.list_posts'))

    return render_template('board/new_post.html')


@board_bp.route('/post/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    """コメント追加"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    # VULN: A04/A08 - CSRFトークンなし
    content = request.form.get('content', '')
    if content:
        execute_db(
            "INSERT INTO comments (post_id, content, author_id) VALUES (%s, %s, %s)",
            (post_id, content, session['user_id'])
        )

    return redirect(url_for('board.detail', post_id=post_id))


@board_bp.route('/post/<int:post_id>/delete', methods=['POST'])
def delete_post(post_id):
    """投稿削除"""
    # VULN: A01 - 自分以外の投稿も削除可能（認可チェックなし）
    execute_db("DELETE FROM comments WHERE post_id = %s", (post_id,))
    execute_db("DELETE FROM posts WHERE id = %s", (post_id,))
    return redirect(url_for('board.list_posts'))
