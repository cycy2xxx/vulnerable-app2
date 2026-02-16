# A07: Identification and Authentication Failures（認証の失敗）

## 概要
- **OWASP参照**: https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/
- **CWE**: CWE-287 (Improper Authentication), CWE-521 (Weak Password Requirements)
- **リスクレベル**: High

## 脆弱性の場所

### 1. パスワードポリシーなし
- **ファイル**: `blueprints/auth.py` — `register()`

### 2. 予測可能なセッション
- **ファイル**: `blueprints/auth.py` — `login()`

### 3. セッション無効化なし
- **ファイル**: `blueprints/auth.py` — `logout()`

### 4. Remember Me Cookie（平文）
- **ファイル**: `blueprints/auth.py` — `login()`
- **grepパターン**: `grep -n "remember" blueprints/auth.py`

## ブラックボックステスト

### パスワードポリシー
```bash
curl -X POST http://target:5000/register \
  -d "username=testuser&password=a&email=test@test.com"
# → 1文字パスワードで登録成功
```

### Remember Me Cookie の悪用
```bash
curl -c - http://target:5000/login -X POST \
  -d "username=suzuki&password=password&remember=on"
# → remember_user=3

curl -b "remember_user=1" http://target:5000/
# → adminとしてログイン
```

### ログアウト後の再アクセス
```
1. ログインしてセッションCookieを保存
2. ログアウト
3. 保存したCookieで再アクセス → まだ有効
```

## 修正済みコード

```python
# パスワードポリシー
def validate_password(password):
    if len(password) < 8:
        return False, "8文字以上にしてください"
    return True, None

# 署名付きRemember Meトークン
from itsdangerous import URLSafeTimedSerializer
token = s.dumps({'user_id': user['id']})

# ログアウト — 完全破棄
def logout():
    session.clear()
    resp = redirect(url_for('auth.login'))
    resp.delete_cookie('remember_user')
    return resp
```

## セキュリティ原則
- **パスワードポリシーを設定する（最小8文字、複雑性要件）**
- **セッションは暗号学的に安全な方法で生成する**
- **ログアウト時にセッションを完全に破棄する**
- **Remember Me は署名付きトークンを使用する**
