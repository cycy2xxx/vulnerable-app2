"""データベース初期化・リセットスクリプト"""
import os
import psycopg2
from config import DATABASE_URL


def reset_database():
    """init.sqlを読み込んでDBを再初期化する"""
    sql_path = os.path.join(os.path.dirname(__file__), '..', 'db', 'init.sql')
    # Docker内では/docker-entrypoint-initdb.d/にマウントされるが、
    # リセット時はapp内のinit.sqlを使う（volumeマウントで利用可能）
    # フォールバック: 同ディレクトリのinit.sqlコピー
    if not os.path.exists(sql_path):
        sql_path = '/docker-entrypoint-initdb.d/init.sql'

    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = True
    cur = conn.cursor()

    with open(sql_path, 'r', encoding='utf-8') as f:
        sql = f.read()
        cur.execute(sql)

    cur.close()
    conn.close()
    print("[seed] データベースをリセットしました")


if __name__ == '__main__':
    reset_database()
