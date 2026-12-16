# Agent Grounding Rules (Antislop)

- **Zero Hallucinated Links:** Never write unverified `github.com` URLs, fake packages, or non-existent AI skills into code or documentation.
- **Mandatory Verification:** After editing files containing URLs or skill references, execute `python3 scripts/verify.py` to confirm all links resolve cleanly.
- **Fail Safe:** If `verify.py` reports a `404`, remove the link immediately and ask the user for the valid URL.
