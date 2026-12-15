#!/usr/bin/env python3
"""
Install the LFR Git pre-commit hook into .git/hooks/pre-commit.
The hook inspects ONLY staged files (git diff --cached --name-only --diff-filter=ACM)
so parallel unstaged edits in the working tree are never touched.
"""

from __future__ import annotations

import pathlib
import stat
import sys

MOD_ROOT = pathlib.Path(__file__).resolve().parents[2]

PRE_COMMIT_SCRIPT = """#!/usr/bin/env sh
# LFR staged-files-only pre-commit validator (installed by .agents/scripts/install_git_hooks.py)
set -e

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

STAGED=$(git diff --cached --name-only --diff-filter=ACM)
if [ -z "$STAGED" ]; then
  exit 0
fi

PYTHON_BIN="python"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python3"
fi

echo "$STAGED" | tr '\\n' '\\0' | xargs -0 "$PYTHON_BIN" .agents/scripts/lfr_quick_check.py --files
"""


def main() -> int:
    git_dir = MOD_ROOT / ".git"
    if not git_dir.is_dir():
        print(f".git directory not found at {git_dir}")
        return 1

    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    target = hooks_dir / "pre-commit"
    target.write_bytes(PRE_COMMIT_SCRIPT.replace("\r\n", "\n").encode("utf-8"))
    try:
        mode = target.stat().st_mode
        target.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    except OSError:
        pass
    print(f"Installed LFR staged-only pre-commit hook at {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
