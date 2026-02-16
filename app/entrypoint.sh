#!/bin/bash
# VULN: A05 - コンテナ起動時に.gitディレクトリを再作成（volume mount対策）
if [ ! -d "/app/.git" ]; then
    cd /app
    git init
    git config user.email "dev@vulncorp.local"
    git config user.name "VulnCorp Dev"
    git add -A 2>/dev/null
    git commit -m "initial commit - internal deployment" 2>/dev/null
fi

exec python app.py
