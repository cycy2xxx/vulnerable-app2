# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**VulnCorp** — 脆弱性学習用の社内ポータルアプリ（やられアプリ）。OWASP Top 10 の脆弱性を全て含む実践的なWebアプリケーション。Kali Linux からブラックボックス/ホワイトボックス両方の診断を学べる。**全ての脆弱性は意図的** — 明示的に依頼されない限り「修正」しないこと。

## Build and Run

```bash
# Docker Compose で起動
docker compose up --build -d
# → http://localhost:5000

# Vagrant で起動（Kali用）
vagrant up
# → http://192.168.56.10:5000

# 停止
docker compose down
```

## Test Accounts

| Username | Password | Hash Type | Role | Department |
|----------|----------|-----------|------|------------|
| admin | admin123 | plaintext | admin | IT部 |
| tanaka | tanaka2024 | md5 | manager | 営業部 |
| suzuki | password | plaintext | user | 人事部 |
| yamada | Yamada@2024! | bcrypt | user | 開発部 |
| sato | 123456 | plaintext | user | 経理部 |
| takahashi | letmein | md5 | user | 総務部 |
| watanabe | watanabe | plaintext | user | マーケティング部 |
| ito | qwerty | md5 | user | 開発部 |
| kobayashi | Kobayashi#1 | bcrypt | user | 法務部 |
| nakamura | test | plaintext | intern | IT部 |

DB初期化: 管理画面の「DB初期化」ボタン、または `/reset-db`

## Architecture

- **Framework**: Flask 3.0 + Blueprints（モジュラー構成）
- **Database**: PostgreSQL 16（別コンテナ、raw SQL — ORM不使用）
- **Frontend**: Bootstrap 5 + Jinja2 + jQuery 2.1.4（意図的に古いバージョン）
- **Language**: UI/ドキュメントは日本語
- **No test suite or linter configured**

### Key Files

- `app/app.py` — Flaskアプリファクトリ、Blueprint登録、エラーハンドラ
- `app/config.py` — 設定（SECRET_KEY hardcoded, DEBUG=True）
- `app/db.py` — PostgreSQL接続ヘルパー（raw SQL）
- `app/seed.py` — DB初期化/リセット機能
- `app/blueprints/` — 8つのBlueprint（機能別モジュール）
- `app/templates/` — Jinja2テンプレート（base.html + 機能別サブディレクトリ）
- `app/static/` — CSS, JS（jQuery 2.1.4）
- `app/data/` — サンプルファイル（ディレクトリトラバーサル用）
- `db/init.sql` — PostgreSQLスキーマ + シードデータ
- `solutions/` — 各脆弱性の解説（A01〜A10）

### Blueprints

| Blueprint | URL Prefix | File | Vulnerabilities |
|-----------|-----------|------|-----------------|
| auth | / | `blueprints/auth.py` | A03(SQLi), A04(予測可能トークン, レート制限なし), A07(弱い認証), A09(ログなし), A10(fail-open) |
| admin | /admin | `blueprints/admin.py` | A01(認可なし), A05(設定露出), A09(監査なし) |
| profile | /profile | `blueprints/profile.py` | A01(IDOR), A08(pickle RCE) |
| board | /board | `blueprints/board.py` | A03(Stored XSS), A04/A08(CSRF) |
| files | /files | `blueprints/files.py` | A01(IDOR), A03(Path Traversal) |
| search | /search | `blueprints/search.py` | A03(SQLi, Reflected XSS) |
| tools | /tools | `blueprints/tools.py` | A03(CMDi), A10(SSRF) |
| api | /api | `blueprints/api.py` | A02(情報漏洩), A05(CORS), A09(監査なし) |

### Source Code Comment Convention

```python
# VULN: A03-SQLi - SQL injection via string formatting
# Blackbox: sqlmap -u "http://target/search?q=test" --dbs
# Whitebox: See solutions/A03_injection.md#section
```

## Development Notes

- Docker volume mount (`./app:/app`) enables hot reload
- Dockerfile installs `iputils-ping`, `net-tools`, `curl`, `dnsutils`, `git` for exercises
- `.git` directory is intentionally created inside the container for A05
- `debug=True` is intentional for A05 (Werkzeug debugger exposure)
- jQuery 2.1.4 is intentional for A06 (known XSS vulnerabilities)
