"""REST API Blueprint — ユーザー情報・投稿データ"""
import logging
from flask import Blueprint, jsonify, request, session

from db import query_db

api_bp = Blueprint('api', __name__, url_prefix='/api')
logger = logging.getLogger(__name__)


@api_bp.route('/users')
def users():
    """ユーザー一覧 API"""
    # VULN: A02 - APIレスポンスにクレカ番号・内部メモ等の機密情報を含む
    # Blackbox: /api/users にアクセスしてレスポンス内容確認
    # Whitebox: See solutions/A02_cryptographic_failures.md#api-data-exposure

    # VULN: A05 - CORS設定なし（ブラウザ側は制限されるが、curl等で自由にアクセス可能）
    # VULN: A01 - 認証なしでアクセス可能
    users = query_db("""
        SELECT id, username, password, password_hash_type, email, full_name,
               department, role, phone, card_number, internal_memo, created_at
        FROM users ORDER BY id
    """)

    # VULN: A09 - APIアクセスのログ記録が不十分
    # Blackbox: 大量のAPIリクエスト後にログ確認
    # Whitebox: See solutions/A09_logging_monitoring_failures.md#no-api-audit
    response = jsonify({
        'status': 'success',
        'count': len(users),
        'users': [dict(u) for u in users]
    })

    # VULN: A05 - 過度に許可的なCORS
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response


@api_bp.route('/users/<int:user_id>')
def user_detail(user_id):
    """ユーザー詳細 API"""
    # VULN: A01/A02 - 認証なしで個人情報取得可能
    user = query_db("SELECT * FROM users WHERE id = %s", (user_id,), one=True)
    if not user:
        return jsonify({'status': 'error', 'message': 'User not found'}), 404

    response = jsonify({
        'status': 'success',
        'user': dict(user)
    })
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response


@api_bp.route('/posts')
def posts():
    """投稿一覧 API"""
    posts = query_db("""
        SELECT p.*, u.username, u.full_name
        FROM posts p
        JOIN users u ON p.author_id = u.id
        ORDER BY p.created_at DESC
    """)
    return jsonify({
        'status': 'success',
        'count': len(posts),
        'posts': [dict(p) for p in posts]
    })


@api_bp.route('/posts/<int:post_id>')
def post_detail(post_id):
    """投稿詳細 API"""
    post = query_db("""
        SELECT p.*, u.username, u.full_name
        FROM posts p
        JOIN users u ON p.author_id = u.id
        WHERE p.id = %s
    """, (post_id,), one=True)

    if not post:
        return jsonify({'status': 'error', 'message': 'Post not found'}), 404

    comments = query_db("""
        SELECT c.*, u.username, u.full_name
        FROM comments c
        JOIN users u ON c.author_id = u.id
        WHERE c.post_id = %s
        ORDER BY c.created_at ASC
    """, (post_id,))

    return jsonify({
        'status': 'success',
        'post': dict(post),
        'comments': [dict(c) for c in comments]
    })
