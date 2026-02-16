# VulnCorp 設計ドキュメント

**作成日**: 2026-02-16
**バージョン**: 1.0

## コンセプト

VulnCorpは架空の企業「VulnCorp株式会社」の社内ポータルアプリケーションです。
OWASP Top 10 (2021) の全脆弱性を、業務上自然に存在する機能として実装しています。

### なぜ社内ポータルか

- IDOR（社員プロフィール）、権限昇格（管理画面）、情報漏洩（社員名簿API）がリアルに再現可能
- ファイル共有（ディレクトリトラバーサル）、掲示板（XSS/CSRF）、ネットワークツール（コマンドインジェクション）が業務機能として自然
- 企業のペネトレーションテストの模擬体験として最適

## アーキテクチャ

```
[Kali Linux (VirtualBox)] ←host-only network→ [Vagrant VM (Ubuntu 22.04)]
                                                     │
                                                     ├── Docker: web (Flask 3.0, port 5000)
                                                     └── Docker: db (PostgreSQL 16, internal)
```

### ネットワーク
- Vagrant: private_network (192.168.56.10) — host-onlyアダプタ
- Docker: カスタムブリッジネットワーク、webのみport 5000公開
- Flask: 0.0.0.0:5000 でlisten

### 技術スタック
- Backend: Flask 3.0 + Blueprints
- Database: PostgreSQL 16（raw SQL）
- Frontend: Bootstrap 5 + Jinja2 + jQuery 2.1.4
- 言語: 日本語

## 脆弱性一覧

全10カテゴリ、20以上の個別脆弱性を実装。
詳細は `solutions/` ディレクトリおよび `CLAUDE.md` を参照。

## ファイル構成

```
vulnerable-app2/
├── CLAUDE.md, README.md
├── Vagrantfile, docker-compose.yml, .gitignore
├── app/
│   ├── Dockerfile, requirements.txt, config.py
│   ├── app.py, db.py, seed.py
│   ├── blueprints/ (auth, admin, profile, board, files, search, tools, api)
│   ├── templates/ (base, index, auth/, admin/, profile/, board/, files/, search/, tools/, errors/)
│   ├── static/ (css/, js/jquery-2.1.4.min.js, img/)
│   └── data/ (サンプルファイル)
├── db/init.sql
├── solutions/ (A01〜A10)
└── docs/plans/
```
