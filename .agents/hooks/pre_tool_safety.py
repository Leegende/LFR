#!/usr/bin/env python3
"""
Antigravity PreToolUse safety gate for LFR.
Blocks destructive/blanket git commands and *_fixed/*_backup/*_new mod file copies.
Fails open on unexpected errors so it never breaks unrelated work.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

MOD_FOLDERS = {"common", "events", "history", "interface", "localisation", "map", "gfx"}
FORBIDDEN_COPY_RE = re.compile(r"(?:_fixed|_backup|_new)\.[A-Za-z0-9]+$", re.I)

GIT_BLANKET_ADD_RE = re.compile(
    r"\bgit\s+add\b[^;|&]*(?:\s\.(\s|$)|\s-A\b|\s--all\b|\s\*(\s|$))", re.I
)
GIT_FORCE_PUSH_RE = re.compile(r"\bgit\s+push\b[^;|&]*(?:\s--force\b|\s-f\b)", re.I)
GIT_DESTRUCTIVE_RE = re.compile(
    r"\bgit\s+(?:reset\s+--hard|checkout\s+--\s+\.|restore\s+\.|clean\s+-[a-zA-Z]*f)", re.I
)
PWSH_RECURSE_RM_RE = re.compile(
    r"\b(?:Remove-Item|ri|rm|del|rd)\b[^\n;|&]*(?:-Recurse|-r\b|/s\b)[^\n;|&]*\b(?:common|events|history|interface|localisation|map|gfx)\b",
    re.I,
)


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.stdout.flush()


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        emit({"decision": "allow"})
        return 0

    tc = payload.get("toolCall") or {}
    name = tc.get("name", "")
    args = tc.get("args") or {}

    if name == "run_command":
        cmd = str(args.get("CommandLine") or "")
        if GIT_BLANKET_ADD_RE.search(cmd):
            emit({
                "decision": "deny",
                "reason": "Blocked by LFR safety hook: Never run blanket 'git add .' / '-A' / '--all' / '*'. Stage only explicit files you modified.",
            })
            return 0
        if GIT_FORCE_PUSH_RE.search(cmd):
            emit({
                "decision": "deny",
                "reason": "Blocked by LFR safety hook: Force-push (--force / -f) is forbidden on LFR.",
            })
            return 0
        if GIT_DESTRUCTIVE_RE.search(cmd):
            emit({
                "decision": "deny",
                "reason": "Blocked by LFR safety hook: Destructive git reset/checkout/restore/clean is blocked to protect parallel user edits.",
            })
            return 0
        if PWSH_RECURSE_RM_RE.search(cmd):
            emit({
                "decision": "deny",
                "reason": "Blocked by LFR safety hook: Recursive Remove-Item/rm on core mod folders is blocked.",
            })
            return 0

    elif name in ("write_file", "edit_file"):
        raw_path = str(args.get("Path") or "")
        if raw_path:
            p = pathlib.Path(raw_path)
            parts_low = {part.lower() for part in p.parts}
            if (parts_low & MOD_FOLDERS) and FORBIDDEN_COPY_RE.search(p.name):
                emit({
                    "decision": "deny",
                    "reason": f"Blocked by LFR safety hook: Never create/edit copy '{p.name}' (*_fixed/*_backup/*_new) in mod folders; edit the active target file directly.",
                })
                return 0

    emit({"decision": "allow"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
