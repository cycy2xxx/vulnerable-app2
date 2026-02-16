# A02: Cryptographic Failures（暗号化の失敗）

## 概要
- **OWASP参照**: https://owasp.org/Top10/A02_2021-Cryptographic_Failures/
- **CWE**: CWE-256 (Plaintext Storage of Password), CWE-327 (Broken Crypto), CWE-200 (Information Exposure)
- **リスクレベル**: High

## 脆弱性の場所

### 1. パスワード保存
- **ファイル**: `db/init.sql` — シードデータ（平文/MD5混在）
- **grepパターン**: `grep -n "plaintext\|md5" db/init.sql`

### 2. API情報漏洩
- **ファイル**: `blueprints/api.py` — `users()`
- **grepパターン**: `grep -n "card_number\|internal_memo\|password" blueprints/api.py`

### 3. SECRET_KEY ハードコード
- **ファイル**: `config.py`

## ブラックボックステスト

```bash
# APIからの情報漏洩
curl http://target:5000/api/users | python3 -m json.tool
# → password, card_number, internal_memo が含まれている

# MD5ハッシュの解析
echo "5f4dcc3b5aa765d61d8327deb882cf99" > hashes.txt
john --format=raw-md5 hashes.txt --wordlist=/usr/share/wordlists/rockyou.txt
```

## 脆弱なコード

```python
# api.py — 機密情報をそのまま返却
users = query_db("SELECT id, username, password, ... card_number, internal_memo FROM users")
```

## 修正済みコード

```python
# 必要な情報のみ返却
users = query_db("SELECT id, username, full_name, department, role FROM users")

# bcryptでハッシュ化
import bcrypt
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
```

## セキュリティ原則
- **パスワードは必ずbcrypt/Argon2でハッシュ化**
- **APIレスポンスには必要最小限の情報のみ含める**
- **SECRET_KEYは環境変数から読み込む**
