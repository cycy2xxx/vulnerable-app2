FROM python:3.11-slim

# VULN: A05 - コンテナ内に.gitディレクトリを含める（情報漏洩）
# Blackbox: curl http://target/.git/config
# Whitebox: See solutions/A05_security_misconfiguration.md#git-exposure

RUN apt-get update && apt-get install -y \
    iputils-ping \
    net-tools \
    curl \
    dnsutils \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# entrypoint で .git を起動時に作成（volume mount 対策）
RUN chmod +x /app/entrypoint.sh

EXPOSE 5000

# VULN: A05 - debug=True でWerkzeugデバッガ露出
CMD ["/app/entrypoint.sh"]
