"""ネットワークツール Blueprint — Ping・URLプレビュー"""
import subprocess
import logging
import requests
from flask import Blueprint, render_template, request, session, redirect, url_for

tools_bp = Blueprint('tools', __name__, url_prefix='/tools')
logger = logging.getLogger(__name__)


@tools_bp.route('/')
def index():
    """ツール一覧"""
    return render_template('tools/index.html')


@tools_bp.route('/ping', methods=['GET', 'POST'])
def ping():
    """Pingツール"""
    output = None

    if request.method == 'POST':
        host = request.form.get('host', '')

        # VULN: A03-CMDi - OS Command injection via shell=True
        # Blackbox: host=127.0.0.1; cat /etc/passwd
        # Whitebox: See solutions/A03_injection.md#command-injection-in-ping
        cmd = f"ping -c 3 {host}"
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            output = result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            output = "タイムアウトしました"
        except Exception as e:
            output = f"エラー: {str(e)}"

    return render_template('tools/ping.html', output=output)


@tools_bp.route('/nslookup', methods=['GET', 'POST'])
def nslookup():
    """DNS Lookupツール"""
    output = None

    if request.method == 'POST':
        domain = request.form.get('domain', '')

        # VULN: A03-CMDi - OS Command injection
        # Blackbox: domain=example.com; id
        # Whitebox: See solutions/A03_injection.md#command-injection-in-nslookup
        cmd = f"nslookup {domain}"
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            output = result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            output = "タイムアウトしました"
        except Exception as e:
            output = f"エラー: {str(e)}"

    return render_template('tools/nslookup.html', output=output)


@tools_bp.route('/preview', methods=['GET', 'POST'])
def url_preview():
    """URLプレビュー"""
    preview = None
    error = None

    if request.method == 'POST':
        url = request.form.get('url', '')

        # VULN: A10-SSRF - 内部URLへのアクセスが可能（URL検証なし）
        # Blackbox: url=http://localhost:5432 / url=http://169.254.169.254/latest/meta-data/
        # Whitebox: See solutions/A10_ssrf_and_exceptions.md#ssrf-url-preview
        try:
            resp = requests.get(url, timeout=5, allow_redirects=True)
            preview = {
                'url': url,
                'status_code': resp.status_code,
                'headers': dict(resp.headers),
                'body': resp.text[:5000],
                'content_type': resp.headers.get('Content-Type', ''),
            }
        except requests.exceptions.ConnectionError as e:
            # VULN: A10 - エラーメッセージから内部ネットワーク情報が漏洩
            error = f"接続エラー: {str(e)}"
        except requests.exceptions.Timeout:
            error = "タイムアウトしました"
        except Exception as e:
            error = f"エラー: {str(e)}"

    return render_template('tools/preview.html', preview=preview, error=error)
