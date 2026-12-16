#!/usr/bin/env bash
set -e

REPO_RAW="https://githubusercontent.com"

echo "Installing antislop into $(pwd)..."

mkdir -p scripts .github/workflows

curl -fsSL "$REPO_RAW/SKILL.md" -o SKILL.md
curl -fsSL "$REPO_RAW/AGENTS.md" -o AGENTS.md
curl -fsSL "$REPO_RAW/scripts/verify.py" -o scripts/verify.py
curl -fsSL "$REPO_RAW/.github/workflows/antislop.yml" -o .github/workflows/antislop.yml

chmod +x scripts/verify.py

echo "antislop installed!"
echo "   - SKILL.md & AGENTS.md added"
echo "   - scripts/verify.py added"
echo "   - .github/workflows/antislop.yml added"
echo ""
echo "Run 'python3 scripts/verify.py' anytime to verify your links."
