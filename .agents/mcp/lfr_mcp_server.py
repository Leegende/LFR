#!/usr/bin/env python3
"""
LFR HOI4 Local MCP Server (Stdio)
Exposes LFR validators, RAM-cached sprite/vocab lookups, error.log triage,
multi-mod ripgrep search, DDS header inspection, and headless cwtools validation.

IMPORTANT: Stdio MCP owns sys.stdout for JSON-RPC frames. Never print() to
real sys.stdout; all helper stdout is captured via redirect_stdout().
"""

from __future__ import annotations

import collections
import contextlib
import io
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
from typing import Dict, List, Optional, Set, Tuple

try:
    from mcp.server import MCPServer as _MCPServer
except ImportError:  # mcp 1.x fallback
    from mcp.server.fastmcp import FastMCP as _MCPServer

MOD_ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS_DIR = MOD_ROOT / ".agents/scripts"
FOCUS_SCRIPT_DIR = MOD_ROOT / ".agents/skills/lfr-focus-and-country/scripts"
LOC_SCRIPT_DIR = MOD_ROOT / ".agents/skills/lfr-localisation/scripts"
MAP_SCRIPT_DIR = MOD_ROOT / ".agents/skills/lfr-map-and-buildings/scripts"

for _p in (SCRIPTS_DIR, FOCUS_SCRIPT_DIR, LOC_SCRIPT_DIR, MAP_SCRIPT_DIR):
    _sp = str(_p)
    if _sp not in sys.path:
        sys.path.insert(0, _sp)

import lfr_quick_check as _qc  # noqa: E402
import lfr_audit_all_tags as _audit  # noqa: E402
import check_focus_grid as _fg  # noqa: E402
import check_loc as _loc  # noqa: E402

VANILLA_ROOT = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")
LFR_TOOLS_DIR = pathlib.Path.home() / ".lfr-tools"
CWTOOLS_CLI = LFR_TOOLS_DIR / "bin/cwtools_cli.exe"
CWTOOLS_RULES = (
    LFR_TOOLS_DIR / "cwtools-hoi4-config/Config"
    if (LFR_TOOLS_DIR / "cwtools-hoi4-config/Config").is_dir()
    else LFR_TOOLS_DIR / "cwtools-hoi4-config"
)

SOURCE_MAP: Dict[str, pathlib.Path] = {
    "lfr": MOD_ROOT,
    "vanilla": VANILLA_ROOT,
    "bffu": pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\3765324616"),
    "twm": pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\3819328016"),
    "tfb": pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\2559317737"),
    "tfb_ita": pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\3703391598"),
    "mio": pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\3851402598"),
    "bffu_dev": pathlib.Path(r"E:\Paradox Interactive\Hearts of Iron IV\mod\BFFU-DEV"),
    "ffu": pathlib.Path(r"E:\Paradox Interactive\Hearts of Iron IV\mod\Florian-Friends-United-FFU"),
    "micro": pathlib.Path(r"E:\Paradox Interactive\Hearts of Iron IV\mod\Leegende-Micro-Mod"),
}

mcp = _MCPServer("lfr-hoi4")

_SPRITE_CACHE: Optional[Dict[str, str]] = None
_VOCAB_CACHE: Optional[Tuple[Set[str], Set[str], Set[str], Set[str], Set[str]]] = None


def _get_sprites() -> Dict[str, str]:
    global _SPRITE_CACHE
    if _SPRITE_CACHE is None:
        _SPRITE_CACHE = _qc.load_sprite_index()
    return _SPRITE_CACHE


def _get_vocab() -> Tuple[Set[str], Set[str], Set[str], Set[str], Set[str]]:
    global _VOCAB_CACHE
    if _VOCAB_CACHE is None:
        _VOCAB_CACHE = _qc.collect_vocab()
    return _VOCAB_CACHE


def _resolve_mod_path(raw_path: str) -> pathlib.Path:
    p = pathlib.Path(raw_path)
    return p if p.is_absolute() else (MOD_ROOT / p)


def _capture(fn, *args, **kwargs) -> Tuple[object, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = fn(*args, **kwargs)
    return res, buf.getvalue().strip()


@mcp.tool()
def lfr_quick_check(
    files: Optional[List[str]] = None,
    changed: bool = False,
    prefix: Optional[str] = None,
    check_sprites: bool = False,
) -> str:
    """Lint LFR script/GUI/GFX/loc files for brace balance, UTF-8 BOM, forbidden vanilla keys, and optional sprite existence."""
    targets: List[pathlib.Path] = []
    if files:
        targets.extend(_resolve_mod_path(f) for f in files)
    if changed or not files:
        targets.extend(_qc.get_changed_files(prefix))

    seen: Set[pathlib.Path] = set()
    uniq = [x for x in targets if not (x in seen or seen.add(x))]
    if not uniq:
        return "No matching files to check."

    if check_sprites:
        sprite_idx = _get_sprites()
        sprite_ref_re = re.compile(r'\b(?:icon|quadTextureSprite|spriteType)\s*=\s*"?(GFX_[A-Za-z0-9_.:-]+)"?')
        _, out = _capture(_qc.check_files_mode, uniq, False)
        extra_errs: List[str] = []
        for p in uniq:
            if p.is_file() and p.suffix.lower() in {".txt", ".gui"}:
                clean = _qc.strip_comments_and_strings(p.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
                missing = sorted({m.group(1) for m in sprite_ref_re.finditer(clean) if m.group(1) not in sprite_idx})
                if missing:
                    rel = p.relative_to(MOD_ROOT).as_posix() if p.is_relative_to(MOD_ROOT) else str(p)
                    extra_errs.append(f"[ERROR] {rel}: Unknown sprite(s): {missing[:10]}")
        return "\n".join([out] + extra_errs) if extra_errs else out

    _, out = _capture(_qc.check_files_mode, uniq, False)
    return out


@mcp.tool()
def lfr_find_sprite(query: str, limit: int = 25) -> str:
    """Search cached LFR + Vanilla interface/*.gfx sprite names (case-insensitive substring)."""
    sprites = _get_sprites()
    q_low = query.lower()
    exact = [(k, v) for k, v in sprites.items() if k.lower() == q_low]
    matches = [(k, v) for k, v in sorted(sprites.items()) if q_low in k.lower()]
    ordered = exact + [m for m in matches if m not in exact]
    lines = [f"Indexed {len(sprites)} sprites (cached) | Matches for '{query}': {len(matches)}"]
    for k, v in ordered[:limit]:
        lines.append(f"  {k}  [{v}]")
    return "\n".join(lines)


@mcp.tool()
def lfr_check_vocab(term: str) -> str:
    """Verify whether a subunit, unit category, terrain, equipment, or modifier exists in cached LFR + Vanilla definitions."""
    subunits, categories, terrains, equipments, modifiers = _get_vocab()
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
        return f"FOUND '{term}': {', '.join(hits)}"

    low = term.lower()
    pool = subunits | categories | terrains | equipments | modifiers
    suggestions = sorted(x for x in pool if low in x.lower())[:15]
    return f"NOT FOUND '{term}'. Suggestions ({len(suggestions)}): {suggestions}"


@mcp.tool()
def lfr_error_log(regex_filter: Optional[str] = None, top: int = 20) -> str:
    """Summarize and deduplicate HOI4 error.log with bgfx transient vertex buffer tile calculation."""
    _, out = _capture(_qc.error_log_mode, regex_filter, top)
    return out


@mcp.tool()
def lfr_check_focus_grid(file_path: str, min_dx: int = 2) -> str:
    """Validate relative_position_id chains, missing references, duplicate IDs, and x/y overlaps in a national_focus file."""
    p = _resolve_mod_path(file_path)
    if not p.is_file():
        return f"File not found: {p}"
    _, out = _capture(_fg.validate_focus_file, p, min_dx)
    return out


@mcp.tool()
def lfr_check_localisation(target: str = "localisation", require_de: bool = False) -> str:
    """Validate HOI4 .yml localisation files for UTF-8 BOM, headers, duplicate keys, unescaped quotes, and EN/DE parity."""
    tpath = _resolve_mod_path(target)
    if not tpath.exists():
        return f"Target not found: {tpath}"

    files = [tpath] if tpath.is_file() else sorted(tpath.rglob("*.yml"))
    all_errors: List[str] = []
    warnings: List[str] = []
    en_keys: Set[str] = set()
    de_keys: Set[str] = set()

    for f in files:
        keys, errs = _loc.inspect_yml(f, fix_bom=False)
        rel = f.relative_to(MOD_ROOT).as_posix() if f.is_relative_to(MOD_ROOT) else str(f)
        for e in errs:
            all_errors.append(f"{rel}: {e}")
        p_low = f.as_posix().lower()
        if "/english/" in p_low or f.name.endswith("_l_english.yml"):
            en_keys |= keys
        elif "/german/" in p_low or f.name.endswith("_l_german.yml"):
            de_keys |= keys

    de_dir = MOD_ROOT / "localisation/german"
    if tpath.is_dir() and not de_dir.exists():
        msg = "localisation/german directory does not exist yet"
        (all_errors if require_de else warnings).append(msg)
    elif en_keys and de_keys:
        missing_de = sorted(en_keys - de_keys)
        if missing_de:
            msg = f"l_german missing {len(missing_de)} key(s) present in l_english (sample: {missing_de[:8]})"
            (all_errors if require_de else warnings).append(msg)

    lines = [
        f"LFR Localisation Check: files={len(files)} | en_keys={len(en_keys)} | "
        f"de_keys={len(de_keys)} | Errors={len(all_errors)} | Warnings={len(warnings)}"
    ]
    lines.extend(f"[ERROR] {e}" for e in all_errors[:30])
    lines.extend(f"[WARN]  {w}" for w in warnings[:15])
    return "\n".join(lines)


@mcp.tool()
def lfr_check_map_integrity(full: bool = False, states: Optional[List[int]] = None) -> str:
    """Validate LFR map BMPs, definition.csv, and optionally coastal flags + buildings.txt coordinates (full=True)."""
    import check_map_integrity as _map  # lazy import so server starts fast

    errors, prov_size = _map.check_bmp_headers_and_copies()
    defs, rgb_to_pid, def_errs = _map.load_definitions()
    errors.extend(def_errs)

    if full and prov_size != (0, 0):
        state_filter = set(states) if states else None
        errors.extend(_map.run_full_checks(defs, rgb_to_pid, prov_size, state_filter))

    mode = "FULL" if full else "QUICK"
    lines = [f"LFR Map Integrity ({mode}): provinces={len(defs)} | size={prov_size[0]}x{prov_size[1]} | Errors: {len(errors)}"]
    lines.extend(f"[ERROR] {e}" for e in errors[:30])
    return "\n".join(lines)


@mcp.tool()
def lfr_audit_all_tags(tags: Optional[List[str]] = None) -> str:
    """Audit all 18 LFR nations (or a subset via tags) for syntax, focus grids, loc BOM, forbidden keys, and coverage."""
    res = _audit.run_audit(tags=tags, ci=True)
    return _audit.format_report(res)


@mcp.tool()
def lfr_search_reference(
    query: str,
    source: str = "lfr",
    glob: Optional[str] = None,
    max_matches: int = 30,
) -> str:
    """Fast regex/text search across LFR, Vanilla, or reference mods (bffu, twm, tfb, tfb_ita, mio, bffu_dev, ffu, micro)."""
    key = source.lower()
    if key not in SOURCE_MAP:
        return f"Unknown source '{source}'. Valid sources: {', '.join(SOURCE_MAP.keys())}"
    root = SOURCE_MAP[key]
    if not root.exists():
        return f"Source path does not exist on this machine: {root}"

    rg_bin = shutil.which("rg")
    if rg_bin:
        cmd = [rg_bin, "--no-heading", "--line-number", "--color", "never", "--max-count", "5"]
        if glob:
            cmd.extend(["--glob", glob])
        cmd.extend(["-e", query, str(root)])
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
        if not lines:
            return f"No matches for {query!r} in {key} ({root})."
        rel_lines = []
        root_prefix = str(root).rstrip("\\/") + os.sep
        for ln in lines[:max_matches]:
            if ln.startswith(root_prefix):
                ln = ln[len(root_prefix):]
            rel_lines.append(ln.replace("\\", "/"))
        suffix = f"\n... ({len(lines)} total lines, truncated to {max_matches})" if len(lines) > max_matches else ""
        return f"Matches in {key} ({min(len(lines), max_matches)}/{len(lines)}):\n" + "\n".join(rel_lines) + suffix

    # Fallback pure-Python search
    pat = re.compile(query)
    hits: List[str] = []
    for p in root.rglob(glob or "*"):
        if not p.is_file() or p.suffix.lower() not in {".txt", ".gui", ".gfx", ".yml", ".csv", ".asset", ".sfx"}:
            continue
        try:
            for idx, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if pat.search(ln):
                    hits.append(f"{p.relative_to(root).as_posix()}:{idx}:{ln[:160]}")
                    if len(hits) >= max_matches:
                        return f"Matches in {key} (capped at {max_matches}):\n" + "\n".join(hits)
        except OSError:
            continue
    return "\n".join(hits) if hits else f"No matches for {query!r} in {key}."


@mcp.tool()
def lfr_check_dds(file_path: str) -> str:
    """Inspect a .dds texture header (dimensions, mipmaps, FourCC/DXGI format, and file size) without launching external tools."""
    p = _resolve_mod_path(file_path)
    if not p.is_file():
        return f"File not found: {p}"
    size = p.stat().st_size
    if size < 128:
        return f"{p.name}: Invalid DDS (size {size} < 128 bytes)"
    data = p.read_bytes()[:148]
    if data[:4] != b"DDS ":
        return f"{p.name}: Invalid magic {data[:4]!r} (expected b'DDS ')"
    hdr_size, _flags, height, width, _pitch, _depth, mipmaps = struct.unpack_from("<7I", data, 4)
    pf_flags, fourcc_raw, rgb_bits = struct.unpack_from("<I4sI", data, 80)
    fourcc = fourcc_raw.decode("ascii", errors="replace").rstrip("\x00")
    dxgi = ""
    if fourcc == "DX10" and len(data) >= 148:
        dxgi_fmt = struct.unpack_from("<I", data, 128)[0]
        dxgi = f" | dxgiFormat={dxgi_fmt}"
    pow2 = (width & (width - 1) == 0) and (height & (height - 1) == 0)
    return (
        f"{p.name}: {width}x{height} (pow2={pow2}) | mipmaps={mipmaps} | "
        f"fourCC={fourcc or 'UNCOMPRESSED'} | pfFlags=0x{pf_flags:x} | bpp={rgb_bits}{dxgi} | "
        f"hdrSize={hdr_size} | bytes={size}"
    )


@mcp.tool()
def lfr_run_cwtools(max_errors: int = 50, file_path: Optional[str] = None) -> str:
    """Run headless cwtools_cli.exe semantic validation against LFR + Vanilla HOI4 using cwtools-hoi4-config."""
    if not CWTOOLS_CLI.is_file():
        return f"cwtools_cli.exe not found at {CWTOOLS_CLI}."
    if not CWTOOLS_RULES.exists():
        return f"cwtools-hoi4-config not found at {CWTOOLS_RULES}."

    cmd = [
        str(CWTOOLS_CLI),
        "validate",
        "--no-color",
        "-g", "hoi4",
        "-d", str(MOD_ROOT),
        "-r", str(CWTOOLS_RULES),
        "--case-sensitive-files", "false",
        "--min-severity", "error",
        "--fail-on", "none",
    ]
    if VANILLA_ROOT.exists():
        cmd.extend(["--vanilla", str(VANILLA_ROOT)])
    if file_path:
        cmd.extend(["--file", file_path])

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False)
    lines = [ln for ln in (proc.stdout + "\n" + proc.stderr).splitlines() if ln.strip()]
    if len(lines) > max_errors:
        return "\n".join(lines[:max_errors] + [f"... truncated ({len(lines)} total lines)"])
    return "\n".join(lines) if lines else f"cwtools_cli exited with {proc.returncode} (no output)."


@mcp.tool()
def lfr_refresh_cache() -> str:
    """Invalidate and reload RAM-cached sprite and vocabulary indices."""
    global _SPRITE_CACHE, _VOCAB_CACHE
    _SPRITE_CACHE = _qc.load_sprite_index()
    _VOCAB_CACHE = _qc.collect_vocab()
    subunits, categories, terrains, equipments, modifiers = _VOCAB_CACHE
    return (
        f"Refreshed caches: sprites={len(_SPRITE_CACHE)} | subunits={len(subunits)} | "
        f"categories={len(categories)} | terrains={len(terrains)} | equipments={len(equipments)} | modifiers={len(modifiers)}"
    )


if __name__ == "__main__":
    mcp.run()
