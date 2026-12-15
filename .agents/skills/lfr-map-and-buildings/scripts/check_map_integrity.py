#!/usr/bin/env python3
"""
LFR Map, Coastal, Rivers & Buildings Integrity Checker
Uses PIL + numpy for vectorized validation of 4096x3072 map assets.
  --quick : Checks BMP modes/dimensions, 8-bit rivers palette, definition.csv syntax, no *_fixed files.
  --full  : Also verifies 4-neighbor coastal flags in definition.csv and building pixel coordinates
            against provinces.bmp, heightmap.bmp (>= 95 for land), and history/states/*.txt.
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import re
import sys
from typing import Dict, List, Optional, Set, Tuple

import numpy as np
from PIL import Image

MOD_ROOT = pathlib.Path(__file__).resolve().parents[4]
MAP_DIR = MOD_ROOT / "map"
STATES_DIR = MOD_ROOT / "history/states"
FORBIDDEN_STEM_RE = re.compile(r"(?:_fixed|_backup|_new)$", re.I)


def load_definitions() -> Tuple[Dict[int, dict], Dict[int, int], List[str]]:
    defs: Dict[int, dict] = {}
    rgb_to_pid: Dict[int, int] = {}
    errors: List[str] = []
    def_path = MAP_DIR / "definition.csv"
    if not def_path.exists():
        return defs, rgb_to_pid, ["map/definition.csv missing"]

    for line_no, raw in enumerate(def_path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        s = raw.strip()
        if not s:
            continue
        parts = s.split(";")
        if len(parts) < 8:
            errors.append(f"definition.csv line {line_no}: expected >= 8 columns, got {len(parts)}")
            continue
        try:
            pid = int(parts[0])
            r, g, b = int(parts[1]), int(parts[2]), int(parts[3])
        except ValueError:
            errors.append(f"definition.csv line {line_no}: invalid integer id/rgb")
            continue
        ptype = parts[4].strip()
        coastal_s = parts[5].strip().lower()
        if ptype not in ("land", "sea", "lake"):
            errors.append(f"definition.csv line {line_no}: unknown type '{ptype}'")
        if coastal_s not in ("true", "false"):
            errors.append(f"definition.csv line {line_no}: invalid coastal '{coastal_s}'")
        packed = (r << 16) | (g << 8) | b
        if pid != 0:
            if packed in rgb_to_pid:
                errors.append(f"definition.csv line {line_no}: duplicate RGB ({r},{g},{b}) with pid {rgb_to_pid[packed]} and {pid}")
            rgb_to_pid[packed] = pid
        defs[pid] = {
            "type": ptype,
            "coastal": coastal_s == "true",
            "terrain": parts[6].strip(),
            "continent": parts[7].strip(),
        }
    return defs, rgb_to_pid, errors


def check_bmp_headers_and_copies() -> Tuple[List[str], Tuple[int, int]]:
    errors: List[str] = []
    for folder in (MAP_DIR, STATES_DIR):
        if folder.exists():
            for p in folder.rglob("*"):
                if p.is_file() and FORBIDDEN_STEM_RE.search(p.stem):
                    errors.append(f"Forbidden leftover copy file: {p.relative_to(MOD_ROOT).as_posix()}")

    prov_path = MAP_DIR / "provinces.bmp"
    if not prov_path.exists():
        return errors + ["map/provinces.bmp missing"], (0, 0)

    with Image.open(prov_path) as im:
        prov_size = im.size
        if im.mode != "RGB":
            errors.append(f"map/provinces.bmp must be RGB, found {im.mode}")

    for name, expected_mode in [("rivers.bmp", "P"), ("terrain.bmp", "P"), ("heightmap.bmp", "L")]:
        p = MAP_DIR / name
        if not p.exists():
            errors.append(f"map/{name} missing")
            continue
        with Image.open(p) as im:
            if im.mode != expected_mode:
                errors.append(f"map/{name} must have mode '{expected_mode}' (8-bit), found '{im.mode}'")
            if im.size != prov_size:
                errors.append(f"map/{name} size {im.size} != provinces.bmp size {prov_size}")

    return errors, prov_size


def load_province_states() -> Tuple[Dict[int, int], Set[int], List[str]]:
    prov_to_state: Dict[int, int] = {}
    impassable_states: Set[int] = set()
    errors: List[str] = []
    id_re = re.compile(r"\bid\s*=\s*(\d+)")
    provs_re = re.compile(r"provinces\s*=\s*\{([^}]*)\}", re.S)
    for sf in sorted(STATES_DIR.glob("*.txt")):
        txt = sf.read_text(encoding="utf-8", errors="replace")
        m_id = id_re.search(txt)
        m_pr = provs_re.search(txt)
        if not m_id or not m_pr:
            continue
        sid = int(m_id.group(1))
        if re.search(r"\bimpassable\s*=\s*yes\b", txt):
            impassable_states.add(sid)
        for tok in m_pr.group(1).split():
            if tok.isdigit():
                pid = int(tok)
                if pid in prov_to_state and prov_to_state[pid] != sid:
                    errors.append(f"Province {pid} assigned to both state {prov_to_state[pid]} and {sid}")
                prov_to_state[pid] = sid
    return prov_to_state, impassable_states, errors


def run_full_checks(
    defs: Dict[int, dict],
    rgb_to_pid: Dict[int, int],
    prov_size: Tuple[int, int],
    state_filter: Optional[Set[int]],
) -> List[str]:
    errors: List[str] = []
    w, h = prov_size
    if w == 0 or h == 0:
        return errors

    prov_img = np.asarray(Image.open(MAP_DIR / "provinces.bmp").convert("RGB"), dtype=np.int32)
    packed = (prov_img[:, :, 0] << 16) | (prov_img[:, :, 1] << 8) | prov_img[:, :, 2]

    max_pid = max(defs.keys(), default=0)
    # Build fast RGB -> pid LUT using unique packed values present in image
    uniq_colors, inv = np.unique(packed, return_inverse=True)
    lut = np.zeros(len(uniq_colors), dtype=np.int32)
    unknown_colors = 0
    for idx, col in enumerate(uniq_colors):
        pid = rgb_to_pid.get(int(col), -1)
        if pid == -1 and col != 0:
            unknown_colors += 1
        lut[idx] = pid
    if unknown_colors:
        errors.append(f"provinces.bmp contains {unknown_colors} RGB color(s) missing from definition.csv")

    pid_grid = lut[inv].reshape((h, w))
    height_grid = np.asarray(Image.open(MAP_DIR / "heightmap.bmp"), dtype=np.uint8)

    # Type array: 0=unknown, 1=land, 2=sea, 3=lake
    type_lut = np.zeros(max_pid + 2, dtype=np.uint8)
    for pid, info in defs.items():
        t = info["type"]
        type_lut[pid] = 1 if t == "land" else (2 if t == "sea" else 3)

    safe_pid = np.where(pid_grid >= 0, pid_grid, max_pid + 1)
    type_grid = type_lut[safe_pid]

    # 4-neighbor land<->sea coastal detection
    is_land = type_grid == 1
    is_sea = type_grid == 2

    land_adj_sea = np.zeros((h, w), dtype=bool)
    land_adj_sea[1:, :] |= is_land[1:, :] & is_sea[:-1, :]
    land_adj_sea[:-1, :] |= is_land[:-1, :] & is_sea[1:, :]
    land_adj_sea[:, 1:] |= is_land[:, 1:] & is_sea[:, :-1]
    land_adj_sea[:, :-1] |= is_land[:, :-1] & is_sea[:, 1:]

    sea_adj_land = np.zeros((h, w), dtype=bool)
    sea_adj_land[1:, :] |= is_sea[1:, :] & is_land[:-1, :]
    sea_adj_land[:-1, :] |= is_sea[:-1, :] & is_land[1:, :]
    sea_adj_land[:, 1:] |= is_sea[:, 1:] & is_land[:, :-1]
    sea_adj_land[:, :-1] |= is_sea[:, :-1] & is_land[:, 1:]

    true_coastal_pids = set(np.unique(pid_grid[land_adj_sea | sea_adj_land]).tolist())
    coastal_mismatch = 0
    sample_mismatch: List[int] = []
    for pid, info in defs.items():
        if pid == 0 or info["type"] == "lake":
            continue
        expected = pid in true_coastal_pids
        if info["coastal"] != expected:
            coastal_mismatch += 1
            if len(sample_mismatch) < 10:
                sample_mismatch.append(pid)
    if coastal_mismatch:
        errors.append(f"definition.csv coastal flag mismatch on {coastal_mismatch} province(s) (sample: {sample_mismatch})")

    prov_to_state, _, st_errs = load_province_states()
    errors.extend(st_errs)

    bpath = MAP_DIR / "buildings.txt"
    if not bpath.exists():
        return errors + ["map/buildings.txt missing"]

    port_water_errs: List[str] = []
    bldg_water_errs: List[str] = []
    bldg_state_errs: List[str] = []
    float_errs: List[str] = []
    col7_errs: List[str] = []
    coastal_ports_seen: Set[int] = set()
    coastal_bunkers_seen: Set[int] = set()
    coastal_floats_seen: Set[int] = set()

    for ln_no, raw in enumerate(bpath.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        s = raw.strip()
        if not s:
            continue
        parts = s.split(";")
        if len(parts) < 7:
            continue
        try:
            sid = int(parts[0])
            btype = parts[1].strip()
            fx = float(parts[2])
            fz = float(parts[4])
            col7 = int(parts[6])
        except ValueError:
            continue
        if state_filter is not None and sid not in state_filter:
            continue

        px = int(fx)
        py = h - 1 - int(fz)
        if not (0 <= px < w and 0 <= py < h):
            bldg_state_errs.append(f"line {ln_no} ({btype}, state {sid}): out of map bounds ({px},{py})")
            continue

        pid = int(pid_grid[py, px])
        pinfo = defs.get(pid)
        ptype = pinfo["type"] if pinfo else "unknown"
        hval = int(height_grid[py, px])

        if btype in ("naval_base_spawn", "coastal_bunker"):
            if ptype != "land" or hval < 95:
                port_water_errs.append(f"line {ln_no} ({btype}, state {sid}, pid {pid}): NOT on coastal land+height>=95 (type={ptype}, h={hval})")
            if btype == "naval_base_spawn":
                coastal_ports_seen.add(pid)
                c7 = defs.get(col7)
                if not c7 or c7["type"] != "sea":
                    col7_errs.append(f"line {ln_no} (naval_base_spawn, pid {pid}): col7={col7} is not sea")
            else:
                coastal_bunkers_seen.add(pid)
            if prov_to_state.get(pid) != sid:
                bldg_state_errs.append(f"line {ln_no} ({btype}, pid {pid}): state col={sid} != province state={prov_to_state.get(pid)}")

        elif btype == "floating_harbor":
            if ptype != "sea":
                float_errs.append(f"line {ln_no} (floating_harbor, state {sid}, pid {pid}): NOT on sea pixel (type={ptype})")
            c7 = defs.get(col7)
            if not c7 or c7["type"] != "land":
                float_errs.append(f"line {ln_no} (floating_harbor): col7={col7} is not land province")
            else:
                coastal_floats_seen.add(col7)
                if prov_to_state.get(col7) != sid:
                    bldg_state_errs.append(f"line {ln_no} (floating_harbor, land_pid {col7}): state col={sid} != land state={prov_to_state.get(col7)}")

        else:
            if ptype != "land" or hval < 95:
                bldg_water_errs.append(f"line {ln_no} ({btype}, state {sid}, pid {pid}): placed on non-land/low pixel (type={ptype}, h={hval})")
            if prov_to_state.get(pid) != sid:
                bldg_state_errs.append(f"line {ln_no} ({btype}, pid {pid}): state col={sid} != province state={prov_to_state.get(pid)}")

    if port_water_errs:
        errors.append(f"naval_base_spawn/coastal_bunker water/height errors ({len(port_water_errs)}): {port_water_errs[:5]}")
    if col7_errs:
        errors.append(f"naval_base_spawn col7 sea errors ({len(col7_errs)}): {col7_errs[:5]}")
    if float_errs:
        errors.append(f"floating_harbor placement errors ({len(float_errs)}): {float_errs[:5]}")
    if bldg_water_errs:
        errors.append(f"Land building water/height errors ({len(bldg_water_errs)}): {bldg_water_errs[:5]}")
    if bldg_state_errs:
        errors.append(f"Building state mismatch errors ({len(bldg_state_errs)}): {bldg_state_errs[:5]}")

    if state_filter is None:
        coastal_land_pids = {
            pid for pid, info in defs.items()
            if pid != 0 and info["type"] == "land" and info["coastal"] and pid in prov_to_state
        }
        miss_port = sorted(coastal_land_pids - coastal_ports_seen)
        miss_bunk = sorted(coastal_land_pids - coastal_bunkers_seen)
        miss_float = sorted(coastal_land_pids - coastal_floats_seen)
        if miss_port:
            errors.append(f"Coastal land provinces missing naval_base_spawn ({len(miss_port)}): {miss_port[:10]}")
        if miss_bunk:
            errors.append(f"Coastal land provinces missing coastal_bunker ({len(miss_bunk)}): {miss_bunk[:10]}")
        if miss_float:
            errors.append(f"Coastal land provinces missing floating_harbor ({len(miss_float)}): {miss_float[:10]}")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate LFR map BMPs, definition.csv, and buildings.txt.")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--quick", action="store_true", help="Fast check: BMP modes/sizes, definition.csv syntax, leftover copies")
    group.add_argument("--full", action="store_true", help="Full pixel-level coastal + buildings.txt verification")
    ap.add_argument("--states", nargs="+", type=int, help="Optional state IDs to filter buildings.txt checks in --full mode")
    args = ap.parse_args()

    errors, prov_size = check_bmp_headers_and_copies()
    defs, rgb_to_pid, def_errs = load_definitions()
    errors.extend(def_errs)

    if args.full and prov_size != (0, 0):
        state_filter = set(args.states) if args.states else None
        errors.extend(run_full_checks(defs, rgb_to_pid, prov_size, state_filter))

    mode = "FULL" if args.full else "QUICK"
    print(f"LFR Map Integrity ({mode}): provinces={len(defs)} | size={prov_size[0]}x{prov_size[1]} | Errors: {len(errors)}")
    for e in errors:
        print(f"[ERROR] {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
