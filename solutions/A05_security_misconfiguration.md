# A05: Security Misconfiguration（セキュリティ設定の不備）

## 概要
- **OWASP参照**: https://owasp.org/Top10/A05_2021-Security_Misconfiguration/
- **CWE**: CWE-16 (Configuration), CWE-200 (Information Exposure), CWE-548 (Directory Listing)
- **リスクレベル**: High

## 脆弱性の場所

### 1. デバッグモード有効
- **ファイル**: `config.py`, `app.py` — `DEBUG=True`

### 2. SECRET_KEY ハードコード
- **ファイル**: `config.py` — `super-secret-key-123`

### 3. デフォルト管理者認証情報
- **ファイル**: `db/init.sql` — admin/admin123

### 4. .git ディレクトリ露出
- **ファイル**: `Dockerfile`, `app.py`

### 5. ディレクトリリスティング
- **ファイル**: `app.py` — `custom_static()`

### 6. セキュリティヘッダ欠如 / バージョン情報露出
- **ファイル**: `app.py` — `add_header()`

### 7. 設定情報画面
- **ファイル**: `blueprints/admin.py` — `config()`

## ブラックボックステスト

```bash
# デバッグモード確認
curl "http://target:5000/profile/abc"  # Werkzeugデバッガ起動

# .git 露出
curl http://target:5000/.git/config

# ディレクトリリスティング
curl http://target:5000/static/css/
curl http://target:5000/static/js/

# セキュリティヘッダ確認
curl -I http://target:5000/

# nikto スキャン
nikto -h http://target:5000

# gobuster
gobuster dir -u http://target:5000 -w /usr/share/wordlists/dirb/common.txt
```

## 修正済みコード

```python
# 環境変数から読み込み
SECRET_KEY = os.environ.get('SECRET_KEY', os.urandom(32).hex())
DEBUG = False

# セキュリティヘッダ
@app.after_request
def add_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    del response.headers['Server']
    return response
```

## セキュリティ原則
- **本番環境ではデバッグモードを無効にする**
- **SECRET_KEYは環境変数で管理する**
- **デフォルト認証情報は必ず変更する**
- **.gitディレクトリはDockerイメージに含めない**
- **セキュリティヘッダを適切に設定する**
