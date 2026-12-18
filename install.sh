#!/usr/bin/env bash
set -e

echo "Installing antislop into $(pwd)..."

mkdir -p scripts .github/workflows

curl -fsSL "https://raw.githubusercontent.com/kylejmayo/antislop/main/SKILL.md" -o SKILL.md
curl -fsSL "https://raw.githubusercontent.com/kylejmayo/antislop/main/AGENTS.md" -o AGENTS.md
curl -fsSL "https://raw.githubusercontent.com/kylejmayo/antislop/main/scripts/verify.py" -o scripts/verify.py
curl -fsSL "https://raw.githubusercontent.com/kylejmayo/antislop/main/.github/workflows/antislop.yml" -o .github/workflows/antislop.yml

chmod +x scripts/verify.py

echo "antislop installed!"
echo "   - SKILL.md & AGENTS.md added"
echo "   - scripts/verify.py added"
echo "   - .github/workflows/antislop.yml added"
echo ""
echo "Run 'python3 scripts/verify.py' anytime to verify your links."
