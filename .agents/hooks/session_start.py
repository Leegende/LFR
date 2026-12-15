#!/usr/bin/env python3
"""
Antigravity SessionStart hook for LFR.
Injects a concise workspace status note (dirty file count + error.log availability)
so the agent respects parallel user edits and uses LFR skills/tools right away.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ERROR_LOG = pathlib.Path(r"C:\Users\leegende\Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log")


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.stdout.flush()


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}

    ws_paths = payload.get("workspacePaths") or []
    cwd = payload.get("cwd") or (ws_paths[0] if ws_paths else str(pathlib.Path(__file__).resolve().parents[2]))

    dirty_count = 0
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        dirty_count = sum(1 for ln in res.stdout.splitlines() if ln.strip())
    except Exception:
        pass

    log_note = "error.log N/A"
    try:
        if ERROR_LOG.exists():
            line_count = sum(1 for _ in ERROR_LOG.open("r", encoding="utf-8", errors="replace"))
            log_note = f"error.log={line_count} lines"
    except Exception:
        pass

    msg = (
        f"LFR Session Context: {dirty_count} uncommitted file(s) in repo (parallel user edits — never stage/reset untouched files) | "
        f"{log_note}. Load domain skill in .agents/skills/ before editing and use .agents/scripts/lfr_quick_check.py for fast checks/lookups."
    )
    emit({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]})
    return 0


if __name__ == "__main__":
    sys.exit(main())
