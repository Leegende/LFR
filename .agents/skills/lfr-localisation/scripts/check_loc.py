#!/usr/bin/env python3
"""
LFR Localisation Validator
Checks .yml files (or directories) for UTF-8 BOM, valid language header,
duplicate keys, unescaped inner quotes, and optional EN <-> DE key parity.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from typing import Dict, List, Set, Tuple

MOD_ROOT = pathlib.Path(__file__).resolve().parents[4]
KV_RE = re.compile(r'^\s*([A-Za-z0-9_.:@-]+):(?:\d*)\s+"(.*)"\s*(?:#.*)?$')
HEADER_RE = re.compile(r"^l_(?:english|german|french|spanish|polish|russian|braz_por|japanese|simp_chinese):\s*$")


def inspect_yml(path: pathlib.Path, fix_bom: bool = False) -> Tuple[Set[str], List[str]]:
    errors: List[str] = []
    keys: Set[str] = set()
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    if not has_bom:
        if fix_bom:
            path.write_bytes(b"\xef\xbb\xbf" + raw)
        else:
            errors.append("Missing UTF-8 BOM")

    text = raw.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    header = ""
    for ln in lines:
        s = ln.strip()
        if s and not s.startswith("#"):
            header = s
            break
    if not HEADER_RE.match(header):
        errors.append(f"Invalid/missing header ({header!r})")

    seen: Dict[str, int] = {}
    for idx, ln in enumerate(lines, 1):
        s = ln.strip()
        if not s or s.startswith("#") or s == header:
            continue
        m = KV_RE.match(ln)
        if not m:
            if ":" in s:
                errors.append(f"Line {idx}: malformed entry '{s[:60]}'")
            continue
        k, v = m.group(1), m.group(2)
        if k in seen:
            errors.append(f"Line {idx}: duplicate key '{k}' (first at {seen[k]})")
        else:
            seen[k] = idx
            keys.add(k)
        j = 0
        while j < len(v):
            if v[j] == "\\":
                j += 2
                continue
            if v[j] == '"':
                errors.append(f"Line {idx}: unescaped '\"' in key '{k}'")
                break
            j += 1
    return keys, errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate LFR localisation .yml files.")
    ap.add_argument("target", nargs="?", default="localisation", help="File or directory (default: localisation)")
    ap.add_argument("--fix-bom", action="store_true", help="Prepend UTF-8 BOM if missing")
    ap.add_argument("--require-de", action="store_true", help="Fail if localisation/german is missing or lags behind l_english")
    args = ap.parse_args()

    tpath = pathlib.Path(args.target)
    if not tpath.is_absolute():
        tpath = MOD_ROOT / tpath
    if not tpath.exists():
        print(f"Target not found: {tpath}")
        return 1

    files = [tpath] if tpath.is_file() else sorted(tpath.rglob("*.yml"))
    all_errors: List[str] = []
    warnings: List[str] = []
    en_keys: Set[str] = set()
    de_keys: Set[str] = set()

    for f in files:
        keys, errs = inspect_yml(f, fix_bom=args.fix_bom)
        rel = f.relative_to(MOD_ROOT).as_posix() if f.is_relative_to(MOD_ROOT) else str(f)
        for e in errs:
            all_errors.append(f"{rel}: {e}")
        if "/english/" in f.as_posix().lower() or f.name.endswith("_l_english.yml"):
            en_keys |= keys
        elif "/german/" in f.as_posix().lower() or f.name.endswith("_l_german.yml"):
            de_keys |= keys

    de_dir = MOD_ROOT / "localisation/german"
    if tpath.is_dir() and not de_dir.exists():
        msg = "localisation/german directory does not exist yet"
        if args.require_de:
            all_errors.append(msg)
        else:
            warnings.append(msg)
    elif en_keys and de_keys:
        missing_de = sorted(en_keys - de_keys)
        if missing_de:
            msg = f"l_german missing {len(missing_de)} key(s) present in l_english (sample: {missing_de[:8]})"
            if args.require_de:
                all_errors.append(msg)
            else:
                warnings.append(msg)

    print(f"LFR Localisation Check: files={len(files)} | en_keys={len(en_keys)} | de_keys={len(de_keys)} | Errors={len(all_errors)} | Warnings={len(warnings)}")
    for e in all_errors[:30]:
        print(f"[ERROR] {e}")
    for w in warnings[:15]:
        print(f"[WARN]  {w}")
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
