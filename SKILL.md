---
name: antislop
description: Prevents AI assistants from adding hallucinated GitHub URLs, fake repositories, or unverified skills/dependencies to a project.
---

# Antislop Verification Skill

When adding external GitHub URLs, third-party skills, or repository references to any file (especially `README.md`, `SKILL.md`, `AGENTS.md`, or configuration files):

## Strict Rules
1. **Never Guess URLs:** Do not generate `https://github.com<owner>/<repo>` links from memory unless you have verified them.
2. **Verify Before Writing:** Before inserting any GitHub repository URL or recommending an external AI skill, run the verification script:
   ```bash
   python3 scripts/verify.py
   ```
3. **Ask When Uncertain:** If a URL fails verification or you do not have an exact verified link, stop and ask the user to provide the real URL rather than guessing.
4. **No Fake Skills:** Do not reference or import external `SKILL.md` files or MCP servers unless their source repository returns `200 OK`.
