#!/usr/bin/env python3
"""
Antigravity PostToolUse fast syntax & BOM linter for LFR.
Runs in < 30 ms on edit_file / write_file targets and fails open on errors.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
from typing import List, Optional

CLAUSEWITZ_EXTS = {".txt", ".gui", ".gfx", ".asset", ".sfx"}


def check_braces(text: str) -> Optional[str]:
    depth = 0
    line = 1
    in_str = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\n":
            line += 1
        if in_str:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if ch == "#":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == '"':
            in_str = True
            i += 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return f"Extra closing '}}' at line {line}"
        i += 1
    if in_str:
        return "Unclosed string literal '\"'"
    if depth != 0:
        return f"Unbalanced braces (depth={depth})"
    return None


def strip_comments(text: str) -> str:
    out: List[str] = []
    for ln in text.splitlines():
        idx = ln.find("#")
        out.append(ln[:idx] if idx >= 0 else ln)
    return "\n".join(out)


def lint_file(path: pathlib.Path) -> List[str]:
    problems: List[str] = []
    ext = path.suffix.lower()
    posix_low = path.as_posix().lower()

    if ext in CLAUSEWITZ_EXTS:
        txt = path.read_text(encoding="utf-8", errors="replace")
        berr = check_braces(txt)
        if berr:
            problems.append(berr)
        if "/common/technologies/" in posix_low and ext == ".txt":
            clean = strip_comments(txt)
            for pat, hint in [
                (r"\burban\s*=\s*\{", "Invalid terrain 'urban' (use town/metropolis/urban_terrain)"),
                (r"\binfantry\s*=\s*\{", "Invalid subunit 'infantry' (use infantry_battalion/category_infantry)"),
                (r"\bmotorized\s*=\s*\{", "Invalid subunit 'motorized' (use motorised)"),
            ]:
                if re.search(pat, clean):
                    problems.append(hint)

    elif ext == ".yml" and "/localisation/" in posix_low:
        raw = path.read_bytes()
        if not raw.startswith(b"\xef\xbb\xbf"):
            problems.append("Missing UTF-8 BOM (save as utf-8-sig)")
        txt = raw.decode("utf-8-sig", errors="replace")
        lines = txt.splitlines()
        header = ""
        for ln in lines:
            s = ln.strip()
            if s and not s.startswith("#"):
                header = s
                break
        if not re.match(r"^l_(?:english|german|french|spanish|polish|russian|braz_por|japanese|simp_chinese):\s*$", header):
            problems.append(f"Missing/invalid language header (found {header!r})")
        kv_re = re.compile(r'^\s*([A-Za-z0-9_.:@-]+):(?:\d*)\s+"(.*)"\s*(?:#.*)?$')
        seen_keys: dict[str, int] = {}
        for idx, ln in enumerate(lines, 1):
            s = ln.strip()
            if not s or s.startswith("#") or s == header:
                continue
            m = kv_re.match(ln)
            if not m:
                if ":" in s:
                    problems.append(f"Line {idx}: malformed loc entry '{s[:60]}'")
                continue
            key, val = m.group(1), m.group(2)
            if key in seen_keys:
                problems.append(f"Line {idx}: duplicate loc key '{key}' (first at {seen_keys[key]})")
            else:
                seen_keys[key] = idx
            j = 0
            while j < len(val):
                if val[j] == "\\":
                    j += 2
                    continue
                if val[j] == '"':
                    problems.append(f"Line {idx}: unescaped '\"' in key '{key}'")
                    break
                j += 1

    elif ext == ".json":
        try:
            json.loads(path.read_text(encoding="utf-8", errors="replace"))
        except Exception as exc:
            problems.append(f"Invalid JSON: {exc}")

    return problems


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.stdout.flush()


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        emit({})
        return 0

    if payload.get("error"):
        emit({})
        return 0

    args = (payload.get("toolCall") or {}).get("args") or {}
    raw_path = args.get("Path")
    if not raw_path:
        emit({})
        return 0

    p = pathlib.Path(str(raw_path))
    if not p.is_file():
        emit({})
        return 0

    try:
        problems = lint_file(p)
    except Exception:
        emit({})
        return 0

    if not problems:
        emit({})
        return 0

    bullet_list = "\n".join(f"- {prob}" for prob in problems)
    emit({
        "overwriteResult": f"Edit applied, BUT LFR Post-Edit Lint flagged {p.name}:\n{bullet_list}\nFix before proceeding."
    })
    return 0


if __name__ == "__main__":
    sys.exit(main())
