"""検索 Blueprint — 掲示板・ユーザー検索"""
import logging
from flask import Blueprint, render_template, request

from db import query_db

search_bp = Blueprint('search', __name__, url_prefix='/search')
logger = logging.getLogger(__name__)


@search_bp.route('/')
def search():
    """検索機能"""
    q = request.args.get('q', '')
    category = request.args.get('category', '')
    results = []
    error = None

    if q:
        # VULN: A03-SQLi - SQL injection via f-string formatting
        # Blackbox: sqlmap -u "http://target/search?q=test" --dbs
        # Whitebox: See solutions/A03_injection.md#sql-injection-in-search
        try:
            if category:
                sql = f"SELECT p.*, u.username, u.full_name FROM posts p JOIN users u ON p.author_id = u.id WHERE (p.title LIKE '%{q}%' OR p.content LIKE '%{q}%') AND p.category = '{category}' ORDER BY p.created_at DESC"
            else:
                sql = f"SELECT p.*, u.username, u.full_name FROM posts p JOIN users u ON p.author_id = u.id WHERE p.title LIKE '%{q}%' OR p.content LIKE '%{q}%' ORDER BY p.created_at DESC"
            results = query_db(sql)
        except Exception as e:
            # VULN: A10 - SQLエラーメッセージを画面に表示
            # Blackbox: 不正なSQL入力でエラーメッセージ確認
            # Whitebox: See solutions/A10_ssrf_and_exceptions.md#sql-error-exposure
            error = str(e)

    # VULN: A03-XSS - Reflected XSS（検索クエリがエスケープされずに表示される）
    # Blackbox: /search?q=<script>alert(1)</script>
    # Whitebox: See solutions/A03_injection.md#reflected-xss-in-search
    return render_template('search/results.html', query=q, results=results, error=error, category=category)
