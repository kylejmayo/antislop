# antislop

**Stop AI coding assistants from adding fake GitHub URLs, hallucinated packages, and broken skills to your repositories.**

`antislop` combines AI agent instructions (`SKILL.md` / `AGENTS.md`) with a zero-dependency Python verifier and GitHub Action to catch AI hallucinations before they ship.

## What It Catches
* **Fake GitHub Repositories:** Verifies every `https://github.com<owner>/<repo>` link via the GitHub API to block `404` hallucinations.
* **Hallucinated Packages ("Slopsquatting"):** Checks `requirements.txt` against PyPI and `package.json` against npm so AI can't sneak in non-existent dependencies.
* **Broken AI Skills:** Validates that referenced `SKILL.md` paths actually exist in your repository or on GitHub.

## One-Line Install

Run this command in the root folder of any project to add `antislop`:

```bash
curl -fsSL https://githubusercontent.com | bash
```

## Manual Setup (30 Seconds)

Copy these files into your project repository:
1. `SKILL.md` & `AGENTS.md` (Teaches Claude Code, Cursor, and Copilot to verify links and packages first)
2. `scripts/verify.py` (Zero-dependency Python script that checks GitHub, PyPI, npm, and skills)
3. `.github/workflows/antislop.yml` (Blocks Pull Requests containing `404` links or fake packages)

## Run Manually

```bash
python3 scripts/verify.py
```

*(Optional)* Export a `GITHUB_TOKEN` to avoid GitHub API rate limits on large repos:
```bash
export GITHUB_TOKEN=your_token_here
python3 scripts/verify.py
```
