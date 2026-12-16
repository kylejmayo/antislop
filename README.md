# antislop

**Stop AI coding assistants from adding fake GitHub URLs, dead links, and hallucinated skills to your repositories.**

`antislop` combines AI agent instructions (`SKILL.md` / `AGENTS.md`) with a zero-dependency Python verifier and GitHub Action to catch AI hallucinations before they ship.

## One-Line Install

Run this command in the root folder of any project to add `antislop`:

```bash
curl -fsSL https://raw.githubusercontent.com/kylejmayo/antislop/main/install.sh | bash
```

## Manual Setup (30 Seconds)

Copy these files into your project repository:
1. `SKILL.md` & `AGENTS.md` (Teaches Claude Code, Cursor, and Copilot to verify links first)
2. `scripts/verify.py` (Zero-dependency Python script that checks GitHub URLs via the GitHub API)
3. `.github/workflows/antislop.yml` (Blocks Pull Requests containing `404` or fake GitHub links)

## Run Manually

```bash
python3 scripts/verify.py
```

*(Optional)* Export a `GITHUB_TOKEN` to avoid GitHub API rate limits on large repos:
```bash
export GITHUB_TOKEN=your_token_here
python3 scripts/verify.py
```
