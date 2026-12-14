#!/usr/bin/env python3
"""Vérifie que les fichiers de configuration sont en UTF-8 sans octets NUL.

Un fichier écrit en UTF-16 (par exemple avec `echo ... >> fichier` dans PowerShell)
fait échouer pip avec « Invalid requirement: 't\\x00e\\x00s\\x00t\\x00' ». Ce script le détecte avant l'installation.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = ["requirements*.txt", "pytest.ini", "*.toml", "*.json", "*.yml", "*.yaml", "*.md", "*.env.example"]
SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "__pycache__", "data", ".next", "artifacts", "cache"}


def iter_files():
    for pattern in PATTERNS:
        for path in ROOT.rglob(pattern):
            if not SKIP_DIRS.intersection(path.parts):
                yield path


def check(path: Path) -> str | None:
    raw = path.read_bytes()
    if b"\x00" in raw:
        return "octets NUL (fichier UTF-16 probable)"
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return f"pas en UTF-8 ({exc.reason})"
    return None


def main() -> int:
    errors = []
    for path in sorted(set(iter_files())):
        problem = check(path)
        if problem:
            errors.append(f"{path.relative_to(ROOT)} : {problem}")
    if errors:
        print("Fichiers à corriger (enregistrer en UTF-8 sans BOM) :")
        print("\n".join(errors))
        return 1
    print("Encodage OK : tous les fichiers texte sont en UTF-8.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
