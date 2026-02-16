# A10: Server-Side Request Forgery + 例外処理の不備

## 概要
- **OWASP参照**: https://owasp.org/Top10/A10_2021-Server-Side_Request_Forgery_(SSRF)/
- **CWE**: CWE-918 (SSRF), CWE-209 (Error Message Exposure), CWE-636 (Fail-Open)
- **リスクレベル**: High

## 脆弱性の場所

### 1. SSRF — URLプレビュー
- **ファイル**: `blueprints/tools.py` — `url_preview()`
- **grepパターン**: `grep -n "requests.get" blueprints/tools.py`

### 2. Fail-Open 認証
- **ファイル**: `blueprints/auth.py` — `login()` の except ブロック

### 3. SQLエラーメッセージ露出
- **ファイル**: `blueprints/search.py`

### 4. エラーハンドラでの内部パス露出
- **ファイル**: `app.py` — `internal_error()`

## ブラックボックステスト

### SSRF
```bash
# 内部サービスへのアクセス
curl -X POST http://target:5000/tools/preview -d "url=http://localhost:5000/api/users"
curl -X POST http://target:5000/tools/preview -d "url=http://db:5432/"
curl -X POST http://target:5000/tools/preview -d "url=http://169.254.169.254/latest/meta-data/"

# 内部ネットワークスキャン
for port in 22 80 443 3306 5432 6379 8080; do
  curl -X POST http://target:5000/tools/preview -d "url=http://localhost:$port/"
done
```

### エラーメッセージ
```bash
curl "http://target:5000/search?q='"
# → SQLエラーメッセージが画面に表示される
```

## 修正済みコード

```python
# SSRF対策 — URL検証
from urllib.parse import urlparse
import ipaddress

def is_safe_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        return False
    try:
        ip = ipaddress.ip_address(parsed.hostname)
        if ip.is_private or ip.is_loopback:
            return False
    except ValueError:
        pass
    return True

# Fail-Open修正 — 例外時はアクセス拒否
except Exception:
    error = 'システムエラーが発生しました'
    return render_template('auth/login.html', error=error)

# エラーメッセージ — 詳細を隠す
except Exception:
    error = '検索中にエラーが発生しました'
```

## セキュリティ原則
- **ユーザー入力URLは許可リスト方式で検証する**
- **内部ネットワークへのアクセスを禁止する**
- **例外処理は Fail-Closed で実装する**
- **エラーメッセージにシステム内部情報を含めない**
