#!/usr/bin/env python3
"""
LFR Quick Check & Lookup Utility
Fast token-saving CLI for:
  1. --files / --changed : Brace balance, UTF-8 BOM + loc syntax, forbidden keys/filenames, optional sprite check
  2. --error-log          : Deduplicated, frequency-sorted error.log summary + bgfx tile calculation
  3. --find-sprite        : Search LFR, Vanilla & DLC sprite names (REPLACED = not loaded in LFR)
  4. --check-mod          : Verify subunit, category, terrain, equipment, or modifier against LFR + Vanilla
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import posixpath
import re
import subprocess
import sys
from typing import Dict, Iterable, List, Optional, Set, Tuple

MOD_ROOT = pathlib.Path(__file__).resolve().parents[2]
VANILLA_ROOT = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")
ERROR_LOG = pathlib.Path(r"C:\Users\leegende\Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log")

CLAUSEWITZ_EXTS = {".txt", ".gui", ".gfx", ".asset", ".sfx"}
FORBIDDEN_STEM_RE = re.compile(r"(?:_fixed|_backup|_new)$", re.I)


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


def check_braces(path: pathlib.Path) -> Optional[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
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


def check_loc_file(path: pathlib.Path) -> List[str]:
    errs: List[str] = []
    raw = path.read_bytes()
    if not raw.startswith(b"\xef\xbb\xbf"):
        errs.append("Missing UTF-8 BOM (\\xef\\xbb\\xbf)")
    text = raw.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    header = ""
    for ln in lines:
        s = ln.strip()
        if s and not s.startswith("#"):
            header = s
            break
    if not re.match(r"^l_(?:english|german|french|spanish|polish|russian|braz_por|japanese|simp_chinese):\s*$", header):
        errs.append(f"Invalid or missing language header (found: {header!r})")

    seen_keys: Dict[str, int] = {}
    kv_re = re.compile(r'^\s*([A-Za-z0-9_.:@-]+):(?:\d*)\s+"(.*)"\s*(?:#.*)?$')
    for idx, ln in enumerate(lines, 1):
        s = ln.strip()
        if not s or s.startswith("#") or s == header:
            continue
        m = kv_re.match(ln)
        if not m:
            if ":" in s:
                errs.append(f"Malformed loc line {idx}: {s[:70]}")
            continue
        key, val = m.group(1), m.group(2)
        if key in seen_keys:
            errs.append(f"Duplicate loc key '{key}' (lines {seen_keys[key]} and {idx})")
        else:
            seen_keys[key] = idx
        # Check unescaped double quotes inside value
        j = 0
        while j < len(val):
            if val[j] == "\\":
                j += 2
                continue
            if val[j] == '"':
                errs.append(f"Unescaped '\"' in key '{key}' at line {idx}")
                break
            j += 1
    return errs


def load_sprite_sources() -> Tuple[Dict[str, str], Dict[str, str]]:
    """(loaded, replaced): sprite name -> source file, the way the game loads them with LFR.

    A mod file with the same relative path, or a replace_path in descriptor.mod, hides the
    vanilla/DLC file: sprites defined only there do not exist in game.
    """
    mod_iface = MOD_ROOT / "interface"
    mod_files = {f.relative_to(mod_iface).as_posix().lower(): f for f in mod_iface.rglob("*.gfx")}
    descriptor = MOD_ROOT / "descriptor.mod"
    replace_paths = set()
    if descriptor.exists():
        text = descriptor.read_text(encoding="utf-8-sig", errors="replace")
        replace_paths = {p.strip("/").lower() for p in re.findall(r'^\s*replace_path\s*=\s*"([^"]+)"', text, re.M)}

    # Later entries win the label: DLC < base game (incl. integrated DLCs) < LFR
    roots = [("DLC", r) for r in sorted(VANILLA_ROOT.glob("dlc/*/interface"))]
    roots += [("Vanilla", r) for r in [VANILLA_ROOT / "interface", *sorted(VANILLA_ROOT.glob("integrated_dlc/*/interface"))]]
    sources: List[Tuple[str, pathlib.Path, bool]] = []
    for kind, root in roots:
        for gf in sorted(root.rglob("*.gfx")):
            rel = gf.relative_to(root).as_posix()
            hidden = rel.lower() in mod_files or posixpath.dirname(f"interface/{rel.lower()}") in replace_paths
            label = f"DLC:{root.parent.name}/{rel}" if kind == "DLC" else f"{kind}:{rel}"
            sources.append((label, gf, hidden))
    sources += [(f"LFR:{gf.relative_to(mod_iface).as_posix()}", gf, False) for gf in sorted(mod_files.values())]

    loaded: Dict[str, str] = {}
    replaced: Dict[str, str] = {}
    name_pat = re.compile(r'\bname\s*=\s*"([^"]+)"|\bname\s*=\s*([A-Za-z0-9_.:-]+)', re.I)
    for label, gf, hidden in sources:
        txt = strip_comments_and_strings(gf.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
        for m in name_pat.finditer(txt):
            (replaced if hidden else loaded)[m.group(1) or m.group(2)] = label
    return loaded, {name: src for name, src in replaced.items() if name not in loaded}


def load_sprite_index(with_replaced: bool = False) -> Dict[str, str]:
    """Sprite name -> 'LFR:…', 'Vanilla:…' or 'DLC:…'; with_replaced adds 'REPLACED:…' (not loaded in LFR)."""
    loaded, replaced = load_sprite_sources()
    if with_replaced:
        return {**{name: f"REPLACED:{src}" for name, src in replaced.items()}, **loaded}
    return loaded


SPRITE_REF_RE = re.compile(r'\b(?:icon|quadTextureSprite|spriteType|picture|large|small)\s*=\s*"?(GFX_[^\s"{}#]+)')
# Folders where the script may name a sprite without its prefix
IMPLICIT_SPRITES = (
    ("common/ideas/", "picture", "GFX_idea_"),
    ("common/decisions/categories/", "icon", "GFX_decision_category_"),
    ("common/decisions/", "icon", "GFX_decision_"),
)


def sprite_refs(rel: str, text: str) -> Set[str]:
    """All sprite names a script or GUI file asks for (text without comments)."""
    refs = set(SPRITE_REF_RE.findall(text))
    for block in re.findall(r"\bicon\s*=\s*\{([^{}]*)\}", text):
        refs.update(re.findall(r"GFX_[A-Za-z0-9_.-]+", block))
    for folder, key, prefix in IMPLICIT_SPRITES:
        if rel.startswith(folder):
            values = re.findall(rf'\b{key}\s*=\s*"?([A-Za-z0-9_.-]+)', text)
            refs.update(prefix + v for v in values if not v.startswith("GFX_"))
            break
    return {r for r in refs if "[" not in r and "$" not in r}  # skip dynamic names


def check_sprite_refs(rel: str, path: pathlib.Path, sprites: Dict[str, str]) -> Tuple[List[str], List[str]]:
    """(errors, warnings) for one file; sprites = load_sprite_index(with_replaced=True)."""
    clean = strip_comments_and_strings(path.read_text(encoding="utf-8-sig", errors="replace"), keep_strings=True)
    refs = sorted(sprite_refs(rel, clean))

    def short(names: List[str]) -> str:
        return f"{names[:10]}" + (f" (+{len(names) - 10} more)" if len(names) > 10 else "")

    unknown = [n for n in refs if n not in sprites]
    vanilla = VANILLA_ROOT / rel
    if unknown and vanilla.is_file():  # vanilla's own copy asks for them too: engine-side or dead names
        text = vanilla.read_text(encoding="utf-8-sig", errors="replace")
        inherited = sprite_refs(rel, strip_comments_and_strings(text, keep_strings=True))
        unknown = [n for n in unknown if n not in inherited]
    replaced = [n for n in refs if sprites.get(n, "").startswith("REPLACED:")]
    dlc = [n for n in refs if sprites.get(n, "").startswith("DLC:")]
    errors = [f"{rel}: Unknown sprite(s): {short(unknown)}"] if unknown else []
    if replaced:
        errors.append(f"{rel}: Sprite(s) only in a vanilla file LFR replaces (blank in game), "
                      f"declare them in interface/: {short(replaced)}")
    warnings = [f"{rel}: Sprite(s) that only exist with a DLC: {short(dlc)}"] if dlc else []
    return errors, warnings


def check_files_mode(paths: List[pathlib.Path], check_sprites: bool, sprites: Optional[Dict[str, str]] = None) -> int:
    errors: List[str] = []
    warnings: List[str] = []
    if check_sprites and sprites is None:
        sprites = load_sprite_index(with_replaced=True)

    checked = 0
    for p in paths:
        if not p.exists() or p.is_dir():
            continue
        checked += 1
        try:
            rel = p.relative_to(MOD_ROOT).as_posix()
        except ValueError:
            rel = str(p)

        if FORBIDDEN_STEM_RE.search(p.stem) and rel.split("/")[0] in {
            "common", "events", "history", "interface", "localisation", "map", "gfx"
        }:
            errors.append(f"{rel}: Forbidden copy filename (*_fixed/*_backup/*_new)")

        ext = p.suffix.lower()
        if ext in CLAUSEWITZ_EXTS:
            berr = check_braces(p)
            if berr:
                errors.append(f"{rel}: {berr}")

        if rel.startswith("localisation/") and ext == ".yml":
            for lerr in check_loc_file(p):
                errors.append(f"{rel}: {lerr}")

        if rel.startswith(("common/technologies/", "common/units/")) and ext == ".txt":
            clean = strip_comments_and_strings(p.read_text(encoding="utf-8", errors="replace"))
            for bad, hint in [
                (r"\burban\s*=\s*\{", "Use town / metropolis / urban_terrain instead of 'urban'"),
                (r"\binfantry\s*=\s*\{", "Use infantry_battalion / category_infantry instead of 'infantry'"),
                (r"\bmotorized\s*=\s*\{", "Use motorised instead of 'motorized'"),
            ]:
                if re.search(bad, clean):
                    errors.append(f"{rel}: Forbidden vanilla key ({hint})")

        if check_sprites and ext in {".txt", ".gui"}:
            sprite_errors, sprite_warnings = check_sprite_refs(rel, p, sprites)
            errors += sprite_errors
            warnings += sprite_warnings

    print(f"Checked {checked} file(s) | Errors: {len(errors)}" + (f" | Warnings: {len(warnings)}" if warnings else ""))
    for e in errors:
        print(f"[ERROR] {e}")
    for w in warnings:
        print(f"[WARN] {w}")
    return 1 if errors else 0


def get_changed_files(prefix: Optional[str]) -> List[pathlib.Path]:
    res = subprocess.run(["git", "status", "--porcelain"], cwd=MOD_ROOT, capture_output=True, text=True, check=False)
    out: List[pathlib.Path] = []
    for line in res.stdout.splitlines():
        if len(line) < 4:
            continue
        status = line[:2]
        if "D" in status:
            continue
        rel = line[3:].strip().strip('"')
        if " -> " in rel:
            rel = rel.split(" -> ", 1)[1].strip('"')
        if prefix and not rel.startswith(prefix):
            continue
        p = MOD_ROOT / rel
        if p.is_file():
            out.append(p)
    return out


def error_log_mode(regex_filter: Optional[str], top_n: int) -> int:
    if not ERROR_LOG.exists():
        print(f"error.log not found at {ERROR_LOG}")
        return 1
    lines = ERROR_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    pat = re.compile(regex_filter, re.I) if regex_filter else None
    ts_re = re.compile(r"^\[\d{2}:\d{2}:\d{2}\](?:\[[^\]]+\])?:\s*")
    bgfx_re = re.compile(r"bgfx transient vertex buffer exhausted\s*\((\d+)\s+vertices", re.I)

    counts: collections.Counter[str] = collections.Counter()
    bgfx_hits: List[int] = []
    matched = 0
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if pat and not pat.search(s):
            continue
        matched += 1
        bm = bgfx_re.search(s)
        if bm:
            bgfx_hits.append(int(bm.group(1)))
        norm = ts_re.sub("", s)
        counts[norm] += 1

    print(f"error.log: total={len(lines)} lines | matched={matched} | unique_groups={len(counts)}")
    if bgfx_hits:
        mx = max(bgfx_hits)
        print(f"[BGFX-ALERT] max_vertices={mx} -> {mx // 6} tiles (check corneredTileSpriteType borderSize/center)")
    for msg, cnt in counts.most_common(top_n):
        print(f"({cnt}x) {msg[:180]}")
    return 0


def find_sprite_mode(query: str, limit: int) -> int:
    sprites = load_sprite_index(with_replaced=True)
    q_low = query.lower()
    exact = [(k, v) for k, v in sprites.items() if k.lower() == q_low]
    matches = [(k, v) for k, v in sorted(sprites.items()) if q_low in k.lower()]
    print(f"Indexed {len(sprites)} sprites | Matches for '{query}': {len(matches)}")
    for k, v in (exact + [m for m in matches if m not in exact])[:limit]:
        print(f"  {k}  [{v}]")
    return 0 if matches else 1


def collect_vocab() -> Tuple[Set[str], Set[str], Set[str], Set[str], Set[str]]:
    subunits: Set[str] = set()
    for uf in (MOD_ROOT / "common/units").glob("*.txt"):
        txt = strip_comments_and_strings(uf.read_text(encoding="utf-8", errors="replace"))
        subunits.update(re.findall(r"^\t([A-Za-z0-9_]+)\s*=\s*\{", txt, re.M))

    categories: Set[str] = set()
    for cf in (MOD_ROOT / "common/unit_tags").glob("*.txt"):
        categories.update(re.findall(r"\b(category_[A-Za-z0-9_]+)\b", cf.read_text(encoding="utf-8", errors="replace")))

    terrains: Set[str] = {"amphibious", "river", "fort", "night"}
    tf = MOD_ROOT / "common/terrain/00_terrain.txt"
    if tf.exists():
        txt = strip_comments_and_strings(tf.read_text(encoding="utf-8", errors="replace"))
        terrains.update(re.findall(r"^\t([A-Za-z0-9_]+)\s*=\s*\{", txt, re.M))

    equipments: Set[str] = set()
    for ef in (MOD_ROOT / "common/units/equipment").rglob("*.txt"):
        txt = strip_comments_and_strings(ef.read_text(encoding="utf-8", errors="replace"))
        equipments.update(re.findall(r"^\t([A-Za-z0-9_]+)\s*=\s*\{", txt, re.M))

    modifiers: Set[str] = set()
    for root in (MOD_ROOT, VANILLA_ROOT):
        for sub in ("common/modifier_definitions", "common/modifiers", "common/technologies", "common/ideas"):
            d = root / sub
            if not d.exists():
                continue
            for p in d.glob("*.txt"):
                txt = strip_comments_and_strings(p.read_text(encoding="utf-8", errors="replace"))
                modifiers.update(re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*[-0-9.]", txt, re.M))
    # Custom LFR building modifiers
    for bf in (MOD_ROOT / "common/buildings").glob("*.txt"):
        txt = strip_comments_and_strings(bf.read_text(encoding="utf-8", errors="replace"))
        for b in re.findall(r"^\t([a-z][a-z0-9_]+)\s*=\s*\{", txt, re.M):
            modifiers.add(f"production_speed_{b}_factor")
    return subunits, categories, terrains, equipments, modifiers


def check_mod_mode(term: str) -> int:
    subunits, categories, terrains, equipments, modifiers = collect_vocab()
    hits = []
    if term in subunits:
        hits.append("LFR Subunit")
    if term in categories:
        hits.append("LFR Unit Category")
    if term in terrains:
        hits.append("LFR Terrain")
    if term in equipments:
        hits.append("LFR Equipment")
    if term in modifiers:
        hits.append("Verified Modifier")

    if hits:
        print(f"FOUND '{term}': {', '.join(hits)}")
        return 0

    low = term.lower()
    pool = subunits | categories | terrains | equipments | modifiers
    suggestions = sorted(x for x in pool if low in x.lower())[:15]
    print(f"NOT FOUND '{term}'. Suggestions ({len(suggestions)}): {suggestions}")
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="LFR Quick Check & Lookup Utility")
    ap.add_argument("--files", nargs="+", help="One or more file paths to lint")
    ap.add_argument("--changed", action="store_true", help="Lint git-modified/untracked files")
    ap.add_argument("--prefix", help="Optional path prefix filter for --changed (e.g. common/national_focus/)")
    ap.add_argument("--sprites", action="store_true", help="Also verify that used GFX sprites are loaded in game (--files/--changed)")
    ap.add_argument("--error-log", action="store_true", help="Summarize HOI4 error.log grouped by message")
    ap.add_argument("--filter", help="Regex filter for --error-log")
    ap.add_argument("--top", type=int, default=20, help="Top N grouped errors to print (default 20)")
    ap.add_argument("--find-sprite", help="Search sprite names in LFR + Vanilla interface/*.gfx")
    ap.add_argument("--limit", type=int, default=25, help="Max sprite matches to print")
    ap.add_argument("--check-mod", help="Verify subunit, category, terrain, equipment, or modifier name")
    args = ap.parse_args()

    if args.files or args.changed:
        targets: List[pathlib.Path] = []
        if args.files:
            for f in args.files:
                p = pathlib.Path(f)
                targets.append(p if p.is_absolute() else (MOD_ROOT / p))
        if args.changed:
            targets.extend(get_changed_files(args.prefix))
        # deduplicate preserving order
        seen: Set[pathlib.Path] = set()
        uniq = [x for x in targets if not (x in seen or seen.add(x))]
        return check_files_mode(uniq, args.sprites)
    if args.error_log:
        return error_log_mode(args.filter, args.top)
    if args.find_sprite:
        return find_sprite_mode(args.find_sprite, args.limit)
    if args.check_mod:
        return check_mod_mode(args.check_mod)

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
