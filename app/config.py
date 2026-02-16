import os

# VULN: A05 - SECRET_KEY がハードコード（セッション偽造可能）
# Blackbox: ソースコード取得後にキーを発見 → flask-unsign で偽造
# Whitebox: See solutions/A05_security_misconfiguration.md#hardcoded-secret-key
SECRET_KEY = 'super-secret-key-123'

# VULN: A05 - デバッグモード有効（Werkzeugコンソール露出）
DEBUG = True

DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://vulncorp:vulncorp_db_pass@localhost:5432/vulncorp')
