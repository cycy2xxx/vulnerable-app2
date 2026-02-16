# A06: Vulnerable and Outdated Components（脆弱なコンポーネント）

## 概要
- **OWASP参照**: https://owasp.org/Top10/A06_2021-Vulnerable_and_Outdated_Components/
- **CWE**: CWE-1104 (Use of Unmaintained Third-Party Components)
- **リスクレベル**: Medium

## 脆弱性の場所

### フロントエンド
- **ファイル**: `static/js/jquery-2.1.4.min.js`
- jQuery 2.1.4 には複数のXSS脆弱性（CVE-2015-9251, CVE-2019-11358, CVE-2020-11022）

### バックエンド
- **ファイル**: `requirements.txt`
- 古いバージョンのライブラリを明示的に指定

## ブラックボックステスト

```bash
# Retire.js でフロントエンドスキャン
retire --js --jspath /path/to/static/js/

# pip-audit でバックエンド検査
pip-audit -r requirements.txt

# Burp Suite Passive Scan でも検出可能
# Nessus / OpenVAS でリモートスキャン
```

## 修正済みコード

```html
<!-- 最新バージョンに更新 -->
<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
```

```text
# requirements.txt — 最新安定版
Flask>=3.0
Werkzeug>=3.0
```

## セキュリティ原則
- **依存関係の定期的な更新**
- **pip-audit / npm audit をCI/CDに組み込む**
- **使用していないライブラリは削除する**
- **セキュリティアドバイザリを定期的に確認する**
