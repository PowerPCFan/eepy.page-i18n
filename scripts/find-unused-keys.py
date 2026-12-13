#!/usr/bin/env python3

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LOCALES_DIR = REPO_ROOT / "locales"
DEFAULT_SEARCH_DIRS = [
    REPO_ROOT.parent / "eepy.page-frontend" / "src",
    REPO_ROOT.parent / "eepy.page-backend" / "src",
]
EXTENSIONS = {".svelte", ".ts", ".mts", ".js", ".mjs", ".tsx", ".jsx", ".py", ".html", ".php"}
IGNORED_DIRS = {"node_modules", ".git", "dist", "build", ".svelte-kit", ".venv", "venv", "__pycache__"}
TOKEN_RE = re.compile(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+")


def collect_keys(data: dict, prefix: str) -> set[str]:
    keys: set[str] = set()
    for k, v in data.items():
        path = f"{prefix}.{k}"
        if isinstance(v, str):
            keys.add(path)
        elif isinstance(v, dict):
            keys.update(collect_keys(v, path))
    return keys


search_dirs = [Path(arg).resolve() for arg in sys.argv[1:]] or DEFAULT_SEARCH_DIRS

all_keys: set[str] = set()
for locale_dir in sorted(LOCALES_DIR.iterdir()):
    if not locale_dir.is_dir() or locale_dir.name.startswith("."):
        continue
    for json_file in sorted(locale_dir.glob("*.json")):
        data = json.loads(json_file.read_text(encoding="utf-8"))
        all_keys.update(collect_keys(data, json_file.stem))

used_tokens: set[str] = set()
for base in search_dirs:
    if not base.exists():
        continue
    for path in base.rglob("*"):
        if path.is_file() and path.suffix in EXTENSIONS and not any(p in IGNORED_DIRS for p in path.parts):
            text = path.read_text(encoding="utf-8", errors="ignore")
            used_tokens.update(TOKEN_RE.findall(text))

unused = sorted(all_keys - used_tokens)

print("\n\nUnused keys:")

for key in unused:
    print(f"- {key}")

print(f"\nFound {len(unused)} unused keys out of {len(all_keys)} total.")
