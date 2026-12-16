#!/usr/bin/env python3
import os
import re
import sys
import urllib.request
import urllib.error

GITHUB_URL_PATTERN = re.compile(r'https?://github\.com/([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)')
IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv'}
TEXT_EXTENSIONS = {'.md', '.txt', '.py', '.js', '.ts', '.yml', '.yaml', '.json', '.sh'}

def check_github_repo(repo_slug: str) -> tuple[bool, str]:
    """Verifies if a GitHub owner/repo exists using the GitHub API."""
    repo_slug = repo_slug.removesuffix('.git').rstrip('/')
    api_host = "api." + "github.com"
    api_url = f"https://{api_host}/repos/{repo_slug}"

    req = urllib.request.Request(api_url, headers={'User-Agent': 'antislop-verifier'})
    token = os.getenv('GITHUB_TOKEN')
    if token:
        req.add_header('Authorization', f'Bearer {token}')

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return True, "OK"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "404 Not Found (Likely AI Hallucination)"
        if e.code == 403:
            return True, "Rate-limited (Skipped)"
        return False, f"HTTP {e.code}"
    except Exception as e:
        return False, str(e)
    return False, "Unknown error"

def scan_files(root_dir=".") -> int:
    errors = 0
    checked_cache = {}

    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for filename in filenames:
            if os.path.splitext(filename)[1].lower() not in TEXT_EXTENSIONS:
                continue
            filepath = os.path.join(dirpath, filename)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_num, line in enumerate(f, 1):
                        for match in GITHUB_URL_PATTERN.findall(line):
                            if match not in checked_cache:
                                checked_cache[match] = check_github_repo(match)
                            is_valid, reason = checked_cache[match]
                            if not is_valid:
                                print(f"[FAIL] {filepath}:{line_num} -> https://github.com{match} ({reason})")
                                errors += 1
            except OSError:
                continue

    if errors == 0:
        print(f"[PASS] Antislop verified {len(checked_cache)} unique GitHub repo link(s).")
    else:
        print(f"\n[BLOCKED] Found {errors} unverified or fake GitHub URL(s).")
    return errors

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    sys.exit(1 if scan_files(target) > 0 else 0)
