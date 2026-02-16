# A09: Security Logging and Monitoring Failures（ログ・監視の失敗）

## 概要
- **OWASP参照**: https://owasp.org/Top10/A09_2021-Security_Logging_and_Monitoring_Failures/
- **CWE**: CWE-778 (Insufficient Logging), CWE-532 (Information Exposure Through Log Files)
- **リスクレベル**: Medium

## 脆弱性の場所

### 1. ログイン失敗のログなし
- **ファイル**: `blueprints/auth.py` — `login()`

### 2. 管理操作の監査証跡なし
- **ファイル**: `blueprints/admin.py` — `delete_user()`, `change_role()`

### 3. パスワードの平文ログ記録
- **ファイル**: `app.py` — `log_request()`
- **grepパターン**: `grep -n "request.form" app.py`

## ブラックボックステスト

```bash
# 大量のログイン失敗後にログ確認（CMDi経由）
for i in $(seq 1 100); do
  curl -s -X POST http://target:5000/login -d "username=admin&password=wrong$i" > /dev/null
done
curl -X POST http://target:5000/tools/ping -d "host=127.0.0.1; cat /tmp/vulncorp.log"
# → パスワードが平文で記録されている
```

## 修正済みコード

```python
# ログイン失敗を記録
logger.warning(f"[AUTH] Failed login for '{username}' from {request.remote_addr}")

# 管理操作の監査ログ
logger.info(f"[ADMIN] User {session['username']} deleted user ID {user_id}")

# パスワードをマスク
form_data = dict(request.form)
if 'password' in form_data:
    form_data['password'] = '***MASKED***'
```

## セキュリティ原則
- **認証イベントを必ずログに記録する**
- **管理操作には監査証跡を残す**
- **ログに機密情報を含めない**
- **異常検知のアラートを設定する**
