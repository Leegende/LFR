#!/usr/bin/env python3
"""
LFR Focus Tree Grid & Reference Validator
Parses any HOI4 national_focus file, resolves relative_position_id chains,
checks for cycles, missing refs, duplicate IDs, missing prerequisite/mutually_exclusive targets,
and coordinate collisions (|x1 - x2| < 2 on the same y row).
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import re
import sys
from typing import Dict, List, Optional, Tuple


def strip_comments(text: str) -> str:
    out: List[str] = []
    in_str = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_str:
            if ch == "\\" and i + 1 < n:
                out.append(text[i : i + 2])
                i += 2
                continue
            if ch == '"':
                in_str = False
            out.append(ch)
        else:
            if ch == "#":
                while i < n and text[i] != "\n":
                    i += 1
                continue
            if ch == '"':
                in_str = True
            out.append(ch)
        i += 1
    return "".join(out)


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


def validate_focus_file(path: pathlib.Path, min_dx: int = 2) -> int:
    raw = path.read_text(encoding="utf-8", errors="replace")
    clean = strip_comments(raw)
    raw_focuses = extract_focuses(clean)

    errors: List[str] = []
    warnings: List[str] = []

    focus_data: Dict[str, dict] = {}
    id_re = re.compile(r"(?:^|\s)id\s*=\s*([A-Za-z0-9_.:@-]+)")
    x_re = re.compile(r"(?:^|\s)x\s*=\s*(-?\d+)")
    y_re = re.compile(r"(?:^|\s)y\s*=\s*(-?\d+)")
    rel_re = re.compile(r"(?:^|\s)relative_position_id\s*=\s*([A-Za-z0-9_.:@-]+)")
    focus_ref_re = re.compile(r"\bfocus\s*=\s*([A-Za-z0-9_.:@-]+)")

    for _, body in raw_focuses:
        # Only inspect top-level fields of the focus block (exclude nested completion_reward etc. for x/y/id)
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

    # Resolve relative_position_id chains
    resolved: Dict[str, Tuple[int, int]] = {}
    visiting: set[str] = set()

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
            errors.append(f"Focus '{fid}' references missing relative_position_id '{rel}'")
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

    # Check prerequisite & mutually_exclusive targets (internal or shared warning)
    for fid, info in focus_data.items():
        for ref in info["prereqs"]:
            if ref not in focus_data:
                warnings.append(f"Focus '{fid}' prerequisite '{ref}' not in this file")
        for ref in info["mutex"]:
            if ref not in focus_data:
                warnings.append(f"Focus '{fid}' mutually_exclusive '{ref}' not in this file")

    # Check grid collisions on same y row
    by_row: Dict[int, List[Tuple[int, str]]] = collections.defaultdict(list)
    for fid, (ax, ay) in resolved.items():
        by_row[ay].append((ax, fid))

    collisions: List[str] = []
    for y, items in sorted(by_row.items()):
        items.sort()
        for idx in range(len(items) - 1):
            x1, f1 = items[idx]
            x2, f2 = items[idx + 1]
            if abs(x2 - x1) < min_dx:
                collisions.append(f"y={y}: '{f1}' (x={x1}) overlaps '{f2}' (x={x2}), dx={x2 - x1}")

    errors.extend(collisions)

    xs = [pos[0] for pos in resolved.values()] or [0]
    ys = [pos[1] for pos in resolved.values()] or [0]
    print(f"Focus Grid Check: {path.name}")
    print(f"Focuses: {len(focus_data)} | Resolved: {len(resolved)} | Bounds: x={min(xs)}..{max(xs)}, y={min(ys)}..{max(ys)}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors[:30]:
        print(f"[ERROR] {e}")
    for w in warnings[:15]:
        print(f"[WARN]  {w}")
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate HOI4 national_focus grid coordinates and references.")
    ap.add_argument("file", help="Path to national_focus .txt file")
    ap.add_argument("--min-dx", type=int, default=2, help="Minimum horizontal spacing on the same y row (default 2)")
    args = ap.parse_args()
    p = pathlib.Path(args.file)
    if not p.exists():
        print(f"File not found: {p}")
        return 1
    return validate_focus_file(p, args.min_dx)


if __name__ == "__main__":
    sys.exit(main())
