#!/usr/bin/env python3
"""
LFR All-18-Tags Audit & CI Validator
Validates all 18 LFR nations and shared mod directories on Windows or Linux CI:
  1. Forbidden leftover filenames (*_fixed, *_backup, *_new)
  2. Brace & string balance in Clausewitz scripts (.txt/.gui/.gfx/.asset/.sfx)
  3. Forbidden vanilla keys (urban, infantry, motorized) in tech/unit files
  4. Focus tree grid & reference checks across common/national_focus/*.txt
     plus cross-file duplicate focus ID detection
  5. Localisation UTF-8 BOM, header, syntax, and duplicate-key checks
  6. 18-Tag completeness summary (history, focus, events, ideas, decisions, characters)
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import subprocess
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

MOD_ROOT = pathlib.Path(__file__).resolve().parents[2]

LFR_TAGS: Tuple[str, ...] = (
    "BUL", "CAN", "DMZ", "ENG", "FIN", "FRA", "GER", "GRE", "HUN",
    "IRE", "ITA", "POL", "ROM", "SOV", "SPR", "SWE", "UAC", "YUG",
)

CLAUSEWITZ_EXTS = {".txt", ".gui", ".gfx", ".asset", ".sfx"}
SCRIPT_DIRS = ("common", "events", "interface", "history/countries")
MOD_FOLDERS = ("common", "events", "history", "interface", "localisation", "map", "gfx")
FORBIDDEN_STEM_RE = re.compile(r"(?:_fixed|_backup|_new)$", re.I)

KV_RE = re.compile(r'^\s*([A-Za-z0-9_.:@-]+):(?:\d*)\s+"(.*)"\s*(?:#.*)?$')
HEADER_RE = re.compile(
    r"^l_(?:english|german|french|spanish|polish|russian|braz_por|japanese|simp_chinese):\s*$"
)


def strip_comments_and_strings(text: str, keep_strings: bool = False) -> str:
    out: List[str] = []
    i = 0
    n = len(text)
    in_str = False
    while i < n:
        ch = text[i]
        if in_str:
            if ch == "\\" and i + 1 < n:
                if keep_strings:
                    out.append(text[i : i + 2])
                i += 2
                continue
            if ch == '"':
                in_str = False
                if keep_strings:
                    out.append(ch)
            elif keep_strings:
                out.append(ch)
            i += 1
        else:
            if ch == "#":
                while i < n and text[i] != "\n":
                    i += 1
                continue
            if ch == '"':
                in_str = True
                out.append(ch if keep_strings else '"')
                i += 1
                continue
            out.append(ch)
            i += 1
    return "".join(out)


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
        return f"Unbalanced braces (remaining depth={depth})"
    return None


def check_loc_file(path: pathlib.Path) -> Tuple[Set[str], List[str]]:
    errs: List[str] = []
    keys: Set[str] = set()
    raw = path.read_bytes()
    if not raw.startswith(b"\xef\xbb\xbf"):
        errs.append("Missing UTF-8 BOM")
    text = raw.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    header = ""
    for ln in lines:
        s = ln.strip()
        if s and not s.startswith("#"):
            header = s
            break
    if not HEADER_RE.match(header):
        errs.append(f"Invalid/missing header ({header!r})")

    seen: Dict[str, int] = {}
    for idx, ln in enumerate(lines, 1):
        s = ln.strip()
        if not s or s.startswith("#") or s == header:
            continue
        m = KV_RE.match(ln)
        if not m:
            if ":" in s:
                errs.append(f"Line {idx}: malformed entry '{s[:60]}'")
            continue
        k, v = m.group(1), m.group(2)
        if k in seen:
            errs.append(f"Line {idx}: duplicate key '{k}' (first at {seen[k]})")
        else:
            seen[k] = idx
            keys.add(k)
        j = 0
        while j < len(v):
            if v[j] == "\\":
                j += 2
                continue
            if v[j] == '"':
                errs.append(f"Line {idx}: unescaped '\"' in key '{k}'")
                break
            j += 1
    return keys, errs


def parse_blocks(text: str) -> List[Tuple[str, str]]:
    blocks: List[Tuple[str, str]] = []
    i = 0
    n = len(text)
    key_re = re.compile(r"([A-Za-z0-9_.:@-]+)\s*=\s*\{")
    while i < n:
        while i < n and text[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        m = key_re.match(text, i)
        if m:
            key = m.group(1)
            start = m.end()
            depth = 1
            j = start
            in_str = False
            while j < n and depth > 0:
                c = text[j]
                if in_str:
                    if c == "\\" and j + 1 < n:
                        j += 2
                        continue
                    if c == '"':
                        in_str = False
                else:
                    if c == '"':
                        in_str = True
                    elif c == "{":
                        depth += 1
                    elif c == "}":
                        depth -= 1
                j += 1
            blocks.append((key, text[start : j - 1]))
            i = j
        else:
            nl = text.find("\n", i)
            i = n if nl == -1 else nl + 1
    return blocks


def extract_focuses(clean_text: str) -> List[Tuple[str, str]]:
    focuses: List[Tuple[str, str]] = []
    for k, body in parse_blocks(clean_text):
        if k == "focus_tree":
            for fk, fbody in parse_blocks(body):
                if fk == "focus":
                    focuses.append((fk, fbody))
        elif k in ("focus", "shared_focus"):
            focuses.append((k, body))
    return focuses


def inspect_focus_file(path: pathlib.Path, min_dx: int = 2) -> Tuple[List[str], List[str], List[str]]:
    """Return (focus_ids, errors, warnings) for one national_focus file."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    clean = strip_comments_and_strings(raw, keep_strings=True)
    raw_focuses = extract_focuses(clean)
    if not raw_focuses:
        return [], [], []

    errors: List[str] = []
    warnings: List[str] = []
    focus_data: Dict[str, dict] = {}
    id_re = re.compile(r"(?:^|\s)id\s*=\s*([A-Za-z0-9_.:@-]+)")
    x_re = re.compile(r"(?:^|\s)x\s*=\s*(-?\d+)")
    y_re = re.compile(r"(?:^|\s)y\s*=\s*(-?\d+)")
    rel_re = re.compile(r"(?:^|\s)relative_position_id\s*=\s*([A-Za-z0-9_.:@-]+)")
    focus_ref_re = re.compile(r"\bfocus\s*=\s*([A-Za-z0-9_.:@-]+)")

    for _, body in raw_focuses:
        top_scalars: List[str] = []
        depth = 0
        in_str = False
        for ch in body:
            if in_str:
                if ch == '"':
                    in_str = False
                if depth == 0:
                    top_scalars.append(ch)
                continue
            if ch == '"':
                in_str = True
                if depth == 0:
                    top_scalars.append(ch)
                continue
            if ch == "{":
                depth += 1
                continue
            if ch == "}":
                depth -= 1
                continue
            if depth == 0:
                top_scalars.append(ch)
        top_text = "".join(top_scalars)

        m_id = id_re.search(top_text)
        if not m_id:
            errors.append("Focus block missing 'id'")
            continue
        fid = m_id.group(1)
        if fid in focus_data:
            errors.append(f"Duplicate focus id '{fid}'")
            continue

        mx = x_re.search(top_text)
        my = y_re.search(top_text)
        mrel = rel_re.search(top_text)
        if not mx or not my:
            errors.append(f"Focus '{fid}' missing x or y coordinate")
            continue

        prereqs: List[str] = []
        mutex: List[str] = []
        for bk, bbody in parse_blocks(body):
            if bk == "prerequisite":
                prereqs.extend(focus_ref_re.findall(bbody))
            elif bk == "mutually_exclusive":
                mutex.extend(focus_ref_re.findall(bbody))

        focus_data[fid] = {
            "x": int(mx.group(1)),
            "y": int(my.group(1)),
            "rel": mrel.group(1) if mrel else None,
            "prereqs": prereqs,
            "mutex": mutex,
        }

    resolved: Dict[str, Tuple[int, int]] = {}
    visiting: Set[str] = set()

    def resolve(fid: str) -> Optional[Tuple[int, int]]:
        if fid in resolved:
            return resolved[fid]
        if fid in visiting:
            errors.append(f"Cycle in relative_position_id involving '{fid}'")
            return None
        info = focus_data[fid]
        rel = info["rel"]
        if not rel:
            resolved[fid] = (info["x"], info["y"])
            return resolved[fid]
        if rel not in focus_data:
            warnings.append(f"Focus '{fid}' references external/missing relative_position_id '{rel}'")
            return None
        visiting.add(fid)
        parent_pos = resolve(rel)
        visiting.remove(fid)
        if parent_pos is None:
            return None
        resolved[fid] = (parent_pos[0] + info["x"], parent_pos[1] + info["y"])
        return resolved[fid]

    for fid in focus_data:
        resolve(fid)

    for fid, info in focus_data.items():
        for ref in info["prereqs"]:
            if ref not in focus_data:
                warnings.append(f"Focus '{fid}' prerequisite '{ref}' not in this file")
        for ref in info["mutex"]:
            if ref not in focus_data:
                warnings.append(f"Focus '{fid}' mutually_exclusive '{ref}' not in this file")

    by_row: Dict[int, List[Tuple[int, str]]] = collections.defaultdict(list)
    for fid, (ax, ay) in resolved.items():
        by_row[ay].append((ax, fid))

    for y, items in sorted(by_row.items()):
        items.sort()
        for idx in range(len(items) - 1):
            x1, f1 = items[idx]
            x2, f2 = items[idx + 1]
            if abs(x2 - x1) < min_dx:
                errors.append(f"y={y}: '{f1}' (x={x1}) overlaps '{f2}' (x={x2}), dx={x2 - x1}")

    return list(focus_data.keys()), errors, warnings


def get_changed_since(base_ref: str) -> Optional[Set[str]]:
    """Return relative posix paths changed between base_ref and HEAD, or None if unavailable."""
    for cmd in (
        ["git", "diff", "--name-only", "--diff-filter=ACM", f"{base_ref}...HEAD"],
        ["git", "diff", "--name-only", "--diff-filter=ACM", base_ref, "HEAD"],
    ):
        res = subprocess.run(cmd, cwd=MOD_ROOT, capture_output=True, text=True, check=False)
        if res.returncode == 0:
            return {ln.strip().replace("\\", "/") for ln in res.stdout.splitlines() if ln.strip()}
    return None


def collect_tag_summary(tags: Tuple[str, ...]) -> Dict[str, Dict[str, int]]:
    summary: Dict[str, Dict[str, int]] = {}
    search_dirs = {
        "history": MOD_ROOT / "history/countries",
        "focus": MOD_ROOT / "common/national_focus",
        "events": MOD_ROOT / "events",
        "ideas": MOD_ROOT / "common/ideas",
        "decisions": MOD_ROOT / "common/decisions",
        "characters": MOD_ROOT / "common/characters",
    }
    for tag in tags:
        tag_pat = re.compile(rf"(?:^|[^A-Z0-9]){re.escape(tag)}(?:[^A-Z0-9]|$)")
        row: Dict[str, int] = {}
        for col, folder in search_dirs.items():
            if not folder.exists():
                row[col] = 0
                continue
            cnt = 0
            for p in folder.rglob("*.txt"):
                if tag_pat.search(p.stem.upper()):
                    cnt += 1
            row[col] = cnt
        summary[tag] = row
    return summary


def run_audit(
    tags: Optional[List[str]] = None,
    changed_only: Optional[str] = None,
    ci: bool = False,
    min_dx: int = 2,
) -> Dict[str, Any]:
    del ci  # reserved for future local-only vs CI branching; current checks are all cross-platform
    selected_tags = tuple(t.upper() for t in tags) if tags else LFR_TAGS
    changed_set: Optional[Set[str]] = get_changed_since(changed_only) if changed_only else None

    def should_check(rel_posix: str) -> bool:
        if changed_set is not None and rel_posix not in changed_set:
            return False
        if tags:
            upper_name = pathlib.Path(rel_posix).name.upper()
            return any(re.search(rf"(?:^|[^A-Z0-9]){re.escape(t)}(?:[^A-Z0-9]|$)", upper_name) for t in selected_tags)
        return True

    errors: List[str] = []
    warnings: List[str] = []
    files_checked = 0

    # 1. Forbidden copy filenames (*_fixed/_backup/_new)
    for folder_name in MOD_FOLDERS:
        folder = MOD_ROOT / folder_name
        if not folder.exists():
            continue
        for p in folder.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(MOD_ROOT).as_posix()
            if not should_check(rel):
                continue
            if FORBIDDEN_STEM_RE.search(p.stem) and rel != "gfx/interface/division_designer_popup_bg_new.dds":
                errors.append(f"{rel}: Forbidden copy filename (*_fixed/*_backup/*_new)")

    # 2 & 3. Brace balance + forbidden vanilla tech/unit keys
    for folder_name in SCRIPT_DIRS:
        folder = MOD_ROOT / folder_name
        if not folder.exists():
            continue
        for p in sorted(folder.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in CLAUSEWITZ_EXTS:
                continue
            rel = p.relative_to(MOD_ROOT).as_posix()
            if not should_check(rel):
                continue
            files_checked += 1
            txt = p.read_text(encoding="utf-8", errors="replace")
            berr = check_braces(txt)
            if berr:
                errors.append(f"{rel}: {berr}")
            if rel.startswith(("common/technologies/", "common/units/")) and p.suffix.lower() == ".txt":
                clean = strip_comments_and_strings(txt)
                for bad, hint in (
                    (r"\burban\s*=\s*\{", "Use town / metropolis / urban_terrain instead of 'urban'"),
                    (r"\binfantry\s*=\s*\{", "Use infantry_battalion / category_infantry instead of 'infantry'"),
                    (r"\bmotorized\s*=\s*\{", "Use motorised instead of 'motorized'"),
                ):
                    if re.search(bad, clean):
                        errors.append(f"{rel}: Forbidden vanilla key ({hint})")

    # 4. Focus grid + cross-file duplicate focus IDs
    focus_dir = MOD_ROOT / "common/national_focus"
    global_focus_ids: Dict[str, str] = {}
    focus_files_checked = 0
    if focus_dir.exists():
        for fp in sorted(focus_dir.glob("*.txt")):
            rel = fp.relative_to(MOD_ROOT).as_posix()
            fids, ferrs, fwarns = inspect_focus_file(fp, min_dx=min_dx)
            for fid in fids:
                if fid in global_focus_ids and should_check(rel):
                    errors.append(f"{rel}: Duplicate global focus id '{fid}' (also in {global_focus_ids[fid]})")
                else:
                    global_focus_ids[fid] = rel
            if should_check(rel):
                if fids:
                    focus_files_checked += 1
                for e in ferrs:
                    errors.append(f"{rel}: {e}")
                for w in fwarns:
                    warnings.append(f"{rel}: {w}")

    # 5. Localisation BOM + header + syntax + duplicate keys
    loc_dir = MOD_ROOT / "localisation"
    loc_files_checked = 0
    if loc_dir.exists():
        for lp in sorted(loc_dir.rglob("*.yml")):
            rel = lp.relative_to(MOD_ROOT).as_posix()
            if not should_check(rel):
                continue
            loc_files_checked += 1
            _, lerrs = check_loc_file(lp)
            for e in lerrs:
                errors.append(f"{rel}: {e}")

    tag_summary = collect_tag_summary(selected_tags)

    return {
        "tags": list(selected_tags),
        "changed_only": changed_only,
        "changed_files_count": len(changed_set) if changed_set is not None else None,
        "scripts_checked": files_checked,
        "focus_files_checked": focus_files_checked,
        "loc_files_checked": loc_files_checked,
        "global_focus_ids": len(global_focus_ids),
        "errors": errors,
        "warnings": warnings,
        "tag_summary": tag_summary,
    }


def format_report(result: Dict[str, Any]) -> str:
    lines: List[str] = []
    scope = f"changed-only={result['changed_only']} ({result['changed_files_count']} files)" if result["changed_only"] else "full-repo"
    lines.append(
        f"LFR All-Tags Audit ({scope}): scripts={result['scripts_checked']} | "
        f"focus_trees={result['focus_files_checked']} ({result['global_focus_ids']} IDs) | "
        f"loc_files={result['loc_files_checked']} | "
        f"Errors={len(result['errors'])} | Warnings={len(result['warnings'])}"
    )
    lines.append("Tag coverage (hist/focus/events/ideas/decisions/chars):")
    parts = []
    for tag, counts in result["tag_summary"].items():
        parts.append(
            f"{tag}:{counts['history']}/{counts['focus']}/{counts['events']}/{counts['ideas']}/{counts['decisions']}/{counts['characters']}"
        )
    lines.append("  " + " | ".join(parts))

    for e in result["errors"][:50]:
        lines.append(f"[ERROR] {e}")
    if len(result["errors"]) > 50:
        lines.append(f"... and {len(result['errors']) - 50} more error(s)")
    for w in result["warnings"][:20]:
        lines.append(f"[WARN]  {w}")
    if len(result["warnings"]) > 20:
        lines.append(f"... and {len(result['warnings']) - 20} more warning(s)")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit all 18 LFR nations and shared mod files.")
    ap.add_argument("--tags", nargs="+", help="Optional tag filter (e.g. GER SOV ENG)")
    ap.add_argument("--changed-only", help="Git base ref to audit only files changed since ref")
    ap.add_argument("--ci", action="store_true", help="CI-safe mode (no local Windows HOI4 path dependency)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if any error is found")
    ap.add_argument("--min-dx", type=int, default=2, help="Minimum horizontal focus spacing (default 2)")
    ap.add_argument("--json", action="store_true", help="Emit JSON report")
    args = ap.parse_args()

    result = run_audit(tags=args.tags, changed_only=args.changed_only, ci=args.ci, min_dx=args.min_dx)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_report(result))

    if (args.strict or args.changed_only) and result["errors"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
