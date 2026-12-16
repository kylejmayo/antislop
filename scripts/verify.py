#!/usr/bin/env python3
import json
import os
import re
import sys
import urllib.error
import urllib.request

GITHUB_URL_PATTERN = re.compile(r'https?://github\.com/([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)')
LOCAL_SKILL_PATTERN = re.compile(r'(?<![\w/.-])([a-zA-Z0-9_./-]+/SKILL\.md)\b')
REQ_PKG_PATTERN = re.compile(r'^\s*([a-zA-Z0-9_.-]+)')

IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv'}
TEXT_EXTENSIONS = {'.md', '.txt', '.py', '.js', '.ts', '.yml', '.yaml', '.json', '.sh'}


def fetch_status(url: str, use_gh_token: bool = False) -> tuple[bool, str]:
    """Checks if a URL exists via HTTP GET."""
    req = urllib.request.Request(url, headers={'User-Agent': 'antislop-verifier'})
    if use_gh_token:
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
        if e.code in (403, 429):
            return True, "Rate-limited (Skipped)"
        return False, f"HTTP {e.code}"
    except Exception as e:
        return False, str(e)
    return False, "Unknown error"


def check_github_repo(repo_slug: str) -> tuple[bool, str]:
    repo_slug = repo_slug.removesuffix('.git').rstrip('/')
    host = "api." + "github.com"
    return fetch_status(f"https://{host}/repos/{repo_slug}", use_gh_token=True)


def check_pypi_pkg(pkg_name: str) -> tuple[bool, str]:
    host = "pypi." + "org"
    return fetch_status(f"https://{host}/pypi/{pkg_name}/json")


def check_npm_pkg(pkg_name: str) -> tuple[bool, str]:
    host = "registry." + "npmjs.org"
    encoded = pkg_name.replace('/', '%2f')
    return fetch_status(f"https://{host}/{encoded}")


def scan_files(root_dir: str = ".") -> int:
    errors = 0
    cache: dict[str, tuple[bool, str]] = {}

    def verify(key: str, checker, arg: str) -> tuple[bool, str]:
        if key not in cache:
            cache[key] = checker(arg)
        return cache[key]

    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            ext = os.path.splitext(filename)[1].lower()

            # 1. Check requirements.txt for fake PyPI packages
            if filename == "requirements.txt":
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        for line_num, line in enumerate(f, 1):
                            stripped = line.strip()
                            if not stripped or stripped.startswith(('#', '-')):
                                continue
                            match = REQ_PKG_PATTERN.match(stripped)
                            if match:
                                pkg = match.group(1)
                                ok, reason = verify(f"pypi:{pkg.lower()}", check_pypi_pkg, pkg)
                                if not ok:
                                    print(f"[FAIL] {filepath}:{line_num} -> PyPI package '{pkg}' ({reason})")
                                    errors += 1
                except OSError:
                    pass

            # 2. Check package.json for fake npm packages
            if filename == "package.json":
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    for section in ('dependencies', 'devDependencies', 'peerDependencies'):
                        deps = data.get(section, {})
                        if isinstance(deps, dict):
                            for pkg in deps:
                                ok, reason = verify(f"npm:{pkg}", check_npm_pkg, pkg)
                                if not ok:
                                    print(f"[FAIL] {filepath} ({section}) -> npm package '{pkg}' ({reason})")
                                    errors += 1
                except (OSError, json.JSONDecodeError):
                    pass

            # 3. Scan text files for fake GitHub URLs & missing local SKILL.md paths
            if ext not in TEXT_EXTENSIONS:
                continue

            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_num, line in enumerate(f, 1):
                        for slug in GITHUB_URL_PATTERN.findall(line):
                            ok, reason = verify(f"gh:{slug}", check_github_repo, slug)
                            if not ok:
                                gh_base = "https://" + "https://github.com"
                                print(f"[FAIL] {filepath}:{line_num} -> {gh_base}{slug} ({reason})")
                                errors += 1

                        # Skip full URLs (handled above); check relative local SKILL.md paths
                        if "http://" not in line and "https://" not in line:
                            for rel_skill in LOCAL_SKILL_PATTERN.findall(line):
                                clean_rel = rel_skill.lstrip('./')
                                target_path = os.path.join(root_dir, clean_rel)
                                if not os.path.isfile(target_path):
                                    print(f"[FAIL] {filepath}:{line_num} -> Missing local skill '{rel_skill}'")
                                    errors += 1
            except OSError:
                continue

    if errors == 0:
        print(f"[PASS] Antislop verified {len(cache)} external resource(s) (GitHub, PyPI, npm) & local skills.")
    else:
        print(f"\n[BLOCKED] Found {errors} unverified or hallucinated reference(s).")
    return errors


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    sys.exit(1 if scan_files(target) > 0 else 0)
