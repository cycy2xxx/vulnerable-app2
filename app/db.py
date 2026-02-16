import psycopg2
import psycopg2.extras
from config import DATABASE_URL


def get_db():
    """データベース接続を取得（raw SQL用 — ORMは意図的に不使用）"""
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False
    return conn


def query_db(sql, params=None, one=False):
    """SELECT クエリ実行ヘルパー"""
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, params)
        results = cur.fetchall()
        cur.close()
        conn.close()
        if one:
            return results[0] if results else None
        return results
    except Exception as e:
        conn.close()
        raise e


def execute_db(sql, params=None):
    """INSERT/UPDATE/DELETE 実行ヘルパー"""
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        lastrowid = cur.description  # PostgreSQL doesn't have lastrowid the same way
        cur.close()
        conn.close()
    except Exception as e:
        conn.rollback()
        conn.close()
        raise e


def execute_db_returning(sql, params=None):
    """INSERT ... RETURNING 実行ヘルパー"""
    conn = get_db()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, params)
        result = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        return result
    except Exception as e:
        conn.rollback()
        conn.close()
        raise e
