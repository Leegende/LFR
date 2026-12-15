#!/usr/bin/env python3
"""
LFR HOI4 Validator (Stage 1 Static Check + Stage 2 error.log Audit).
Validates GER Overhaul, Total-War Infantry Tech Tree, OKW/Inner-Circle GUIs,
sprites, modifiers, subunits, terrains, coordinates, and EN/DE localisation
against the local Vanilla HOI4 installation and LFR mod files.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import struct
import subprocess
import sys
from typing import Dict, List, Optional, Set, Tuple

MOD_ROOT = pathlib.Path(__file__).resolve().parent.parent
VANILLA_ROOT = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")
ERROR_LOG = pathlib.Path(r"C:\Users\leegende\Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log")

TARGET_FILES_BRACES = [
    "common/national_focus/LFR_focus_GER.txt",
    "common/technologies/LFR_tech_infantry.txt",
    "common/bop/LFR_GER_bop.txt",
    "common/decisions/LFR_decisions_GER.txt",
    "common/decisions/categories/LFR_decision_categories_GER.txt",
    "common/dynamic_modifiers/0_dynamic_modifiers.txt",
    "common/ideas/LFR_ideas_GER.txt",
    "common/characters/LFR_GER.txt",
    "common/military_industrial_organization/organizations/LFR_GER_organization.txt",
    "common/scripted_effects/LFR_scripted_effects_GER.txt",
    "common/scripted_triggers/LFR_scripted_triggers_GER.txt",
    "common/scripted_guis/LFR_GER_okw_scripted_gui.txt",
    "common/on_actions/LFR_on_actions.txt",
    "events/LFR_events_GER.txt",
    "history/countries/GER.txt",
    "interface/LFR_GER_okw_scripted_gui.gui",
    "interface/LFR_GER_inner_circle_scripted_gui.gui",
    "interface/nationalfocusview.gui",
    "interface/countrytechtreeview.gui",
    "interface/LFR_GER_okw_scripted_gui.gfx",
    "interface/LFR_GER_inner_circle.gfx",
]

REQUIRED_INF_TECHS = [
    "infantry_weapon_1_equipment_technology",
    "infantry_weapon_2_equipment_technology",
    "special_forces_equipment_technology",
    "night_vision_1_technology",
    "night_vision_2_technology",
    "winter_equipment_technology",
    "shaped_charge_technology",
]

REQUIRED_GER_FOCUSES = [
    "GER_totaler_krieg",
    "GER_molotov_ribbentrop_pact",
]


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
                return f"{path.relative_to(MOD_ROOT)}: unexpected '}}' at line {line}"
        i += 1
    if depth != 0:
        return f"{path.relative_to(MOD_ROOT)}: unclosed '{{' (remaining depth {depth})"
    return None


def parse_top_blocks(text: str) -> List[Tuple[str, str]]:
    """Parse key = { ... } top-level blocks from text (preserving raw text inside)."""
    blocks: List[Tuple[str, str]] = []
    n = len(text)
    i = 0
    while i < n:
        # skip whitespace & comments
        while i < n and text[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        if text[i] == "#":
            while i < n and text[i] != "\n":
                i += 1
            continue
        m = re.match(r"([A-Za-z0-9_.:@-]+)\s*=\s*\{", text[i:])
        if m:
            key = m.group(1)
            start = i + m.end()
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
                    if c == "#":
                        while j < n and text[j] != "\n":
                            j += 1
                        continue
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
            # skip line/token
            while i < n and text[i] != "\n":
                i += 1
    return blocks


def load_sprites() -> Tuple[Set[str], List[str]]:
    sprites: Set[str] = set()
    tex_errors: List[str] = []
    mod_iface = MOD_ROOT / "interface"
    van_iface = VANILLA_ROOT / "interface"
    strict_overridden = {"goals.gfx", "goals_shine.gfx", "decisions.gfx"}
    gfx_files: List[pathlib.Path] = []
    if van_iface.exists():
        for gf in van_iface.rglob("*.gfx"):
            if gf.relative_to(van_iface).as_posix().lower() in strict_overridden and (mod_iface / gf.name).exists():
                continue  # focus & decision files are strictly replaced by LFR interface/*.gfx
            gfx_files.append(gf)
    gfx_files.extend(mod_iface.rglob("*.gfx"))

    name_pat = re.compile(r'\bname\s*=\s*"?([A-Za-z0-9_.:-]+)"?', re.I)
    tex_pat = re.compile(r'\btexturefile\s*=\s*"([^"]+)"', re.I)

    for gf in gfx_files:
        txt = gf.read_text(encoding="utf-8", errors="replace")
        clean_gfx = strip_comments_and_strings(txt, keep_strings=True)
        is_mod_ger_inf = gf.parent == (MOD_ROOT / "interface") and any(
            k in gf.name.lower() for k in ("ger", "inf_support", "okw", "inner")
        )
        for topk, topbody in parse_top_blocks(clean_gfx):
            if topk.lower() != "spritetypes":
                continue
            for sk, body in parse_top_blocks(topbody):
                if sk.lower() not in ("spritetype", "corneredtilespritetype", "maskedshieldtype", "progressbartype", "textspritetype", "frameanimatedspritetype"):
                    continue
                nm = name_pat.search(body)
                if nm:
                    sprites.add(nm.group(1))
                if is_mod_ger_inf:
                    tm = tex_pat.search(body)
                    if tm:
                        rel = tm.group(1).lstrip("/\\")
                        if not (MOD_ROOT / rel).exists() and not (VANILLA_ROOT / rel).exists():
                            tex_errors.append(f"{gf.relative_to(MOD_ROOT)}: missing texturefile '{rel}' for sprite '{nm.group(1) if nm else '?'}'")
    return sprites, tex_errors


def load_valid_lfr_vocab() -> Tuple[Set[str], Set[str], Set[str], Set[str]]:
    """Return (subunits, unit_categories, terrains, equipments)."""
    subunits: Set[str] = set()
    for uf in (MOD_ROOT / "common/units").glob("*.txt"):
        txt = strip_comments_and_strings(uf.read_text(encoding="utf-8", errors="replace"))
        for _, body in parse_top_blocks(txt):
            for sk, _ in parse_top_blocks(body):
                subunits.add(sk)

    categories: Set[str] = set()
    for cf in (MOD_ROOT / "common/unit_tags").glob("*.txt"):
        categories.update(re.findall(r"\b(category_[A-Za-z0-9_]+)\b", cf.read_text(encoding="utf-8", errors="replace")))

    terrains: Set[str] = {"amphibious", "river", "fort", "night"}
    tf = MOD_ROOT / "common/terrain/00_terrain.txt"
    if tf.exists():
        txt = strip_comments_and_strings(tf.read_text(encoding="utf-8", errors="replace"))
        for k, body in parse_top_blocks(txt):
            if k == "categories":
                for tk, _ in parse_top_blocks(body):
                    terrains.add(tk)

    equipments: Set[str] = set()
    for ef in (MOD_ROOT / "common/units/equipment").rglob("*.txt"):
        txt = strip_comments_and_strings(ef.read_text(encoding="utf-8", errors="replace"))
        for k, body in parse_top_blocks(txt):
            if k == "equipments":
                for ek, _ in parse_top_blocks(body):
                    equipments.add(ek)

    # Buildings (for production_speed_<building>_factor modifiers)
    for bf in (MOD_ROOT / "common/buildings").glob("*.txt"):
        txt = strip_comments_and_strings(bf.read_text(encoding="utf-8", errors="replace"))
        for k, body in parse_top_blocks(txt):
            if k == "buildings":
                for bk, _ in parse_top_blocks(body):
                    subunits.add(f"__BLDG__{bk}")  # tagged temporarily, unpacked below

    return subunits, categories, terrains, equipments


def load_vanilla_modifiers(subunits: Set[str], categories: Set[str], terrains: Set[str]) -> Tuple[Set[str], Set[str], Set[str]]:
    """Extract valid country modifiers, tech-root modifiers, and subunit stat modifiers."""
    country_mods: Set[str] = set()
    tech_root_mods: Set[str] = set()
    subunit_mods: Set[str] = set()

    # Unpack custom LFR buildings into production_speed_<bldg>_factor
    for s in list(subunits):
        if s.startswith("__BLDG__"):
            bname = s[len("__BLDG__"):]
            country_mods.add(f"production_speed_{bname}_factor")
            subunits.remove(s)

    # Load explicit modifier definitions from Vanilla and LFR
    for root in [VANILLA_ROOT, MOD_ROOT]:
        md_dir = root / "common/modifier_definitions"
        if md_dir.exists():
            for f in md_dir.glob("*.txt"):
                txt = strip_comments_and_strings(f.read_text(encoding="utf-8", errors="replace"))
                for k, _ in parse_top_blocks(txt):
                    country_mods.add(k)
        for sm in [root / "common/modifiers/00_static_modifiers.txt", root / "common/static_modifiers.txt"]:
            if sm.exists():
                txt = strip_comments_and_strings(sm.read_text(encoding="utf-8", errors="replace"))
                for _, body in parse_top_blocks(txt):
                    for mk in re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*[-0-9.]", body, re.M):
                        country_mods.add(mk)

    # Extract modifiers used in Vanilla technologies, ideas, dynamic_modifiers, country_leader
    tech_non_mod_keys = {
        "xp_research_type", "xp_boost_cost", "xp_research_bonus", "research_cost", "start_year",
        "force_use_small_tech_layout", "show_equipment_icon", "doctrine_name", "is_special_project_tech",
        "show_effect_as_desc", "allow_branch", "allow", "ai_will_do", "folder", "path", "categories",
        "xor", "dependencies", "enable_equipments", "enable_subunits", "enable_tactic",
        "enable_equipment_modules", "enable_building", "on_research_complete", "on_research_complete_limit",
        "sub_technologies", "special_project_specialization", "doctrine",
    }
    if (VANILLA_ROOT / "common/technologies").exists():
        for tf in (VANILLA_ROOT / "common/technologies").glob("*.txt"):
            txt = strip_comments_and_strings(tf.read_text(encoding="utf-8", errors="replace"))
            for k, body in parse_top_blocks(txt):
                if k != "technologies":
                    continue
                for _, tbody in parse_top_blocks(body):
                    root_only = []
                    d = 0
                    for ch in tbody:
                        if ch == "{":
                            d += 1
                        elif ch == "}":
                            d -= 1
                        elif d == 0:
                            root_only.append(ch)
                    root_str = "".join(root_only)
                    for mk in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=[ \t]*[-0-9.a-zA-Z_]+", root_str, re.M):
                        if mk not in tech_non_mod_keys:
                            country_mods.add(mk)
                            tech_root_mods.add(mk)
                    for subk, subbody in parse_top_blocks(tbody):
                        if subk not in tech_non_mod_keys:
                            for smk in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=[ \t]*[-0-9.]+", subbody, re.M):
                                subunit_mods.add(smk)
                            for tk, tbody2 in parse_top_blocks(subbody):
                                for tmk in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=[ \t]*[-0-9.]+", tbody2, re.M):
                                    subunit_mods.add(tmk)

    # Extract from Vanilla ideas, modifiers, country_leader, dynamic_modifiers, bop, characters, unit_leader, doctrines
    for folder in ["common/ideas", "common/modifiers", "common/country_leader", "common/dynamic_modifiers", "common/bop", "common/characters", "common/unit_leader", "common/doctrines"]:
        vdir = VANILLA_ROOT / folder
        if not vdir.exists():
            continue
        for f in vdir.rglob("*.txt"):
            txt = strip_comments_and_strings(f.read_text(encoding="utf-8", errors="replace"))
            for mk in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=[ \t]*[-0-9.]", txt, re.M):
                if mk not in {"factor", "days", "cost", "removal_cost", "level", "min", "max", "default", "cost_factor", "skill", "attack_skill", "defense_skill", "planning_skill", "logistics_skill", "legacy_id", "x", "y"}:
                    country_mods.add(mk)

    # Known valid unit stat modifiers from LFR unit definitions too
    for uf in (MOD_ROOT / "common/units").glob("*.txt"):
        txt = strip_comments_and_strings(uf.read_text(encoding="utf-8", errors="replace"))
        for mk in re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*[-0-9.]", txt, re.M):
            subunit_mods.add(mk)
    subunit_mods.update({"attack", "defence", "defense", "movement", "max_organisation", "default_morale", "breakthrough", "soft_attack", "hard_attack", "maximum_speed", "supply_consumption", "need", "battalion_mult", "entrenchment", "recon", "suppression_factor", "suppression"})
    # Common dynamic modifier keys in Vanilla 1.20
    for f in (VANILLA_ROOT / "common/dynamic_modifiers").rglob("*.txt"):
        txt = strip_comments_and_strings(f.read_text(encoding="utf-8", errors="replace"))
        for mk in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=", txt, re.M):
            if mk not in {"enable", "icon", "remove_trigger", "attacker_modifier"}:
                country_mods.add(mk)
    # Common targeted modifiers valid in HOI4 country scope
    country_mods.update({"army_attack_against", "army_defence_against", "army_breakthrough_against"})
    return country_mods, tech_root_mods, subunit_mods


def validate_infantry_tech(
    sprites: Set[str],
    subunits: Set[str],
    categories: Set[str],
    terrains: Set[str],
    equipments: Set[str],
    country_mods: Set[str],
    subunit_mods: Set[str],
) -> Tuple[List[str], List[str], Set[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    tech_ids: Set[str] = set()

    inf_path = MOD_ROOT / "common/technologies/LFR_tech_infantry.txt"
    gui_path = MOD_ROOT / "interface/countrytechtreeview.gui"
    if not inf_path.exists():
        return [f"Missing {inf_path}"], warnings, tech_ids

    raw = inf_path.read_text(encoding="utf-8", errors="replace")
    clean = strip_comments_and_strings(raw)
    tech_vars: Dict[str, int] = {
        m.group(1): int(m.group(2))
        for m in re.finditer(r"(@[A-Za-z0-9_]+)\s*=\s*(-?\d+)", clean)
    }
    top = parse_top_blocks(clean)
    tech_entries: Dict[str, dict] = {}

    non_mod_tech_keys = {
        "xp_research_type", "xp_boost_cost", "xp_research_bonus", "research_cost", "start_year",
        "force_use_small_tech_layout", "show_equipment_icon", "doctrine_name", "is_special_project_tech",
        "show_effect_as_desc", "allow_branch", "allow", "ai_will_do", "folder", "path", "categories",
        "xor", "dependencies", "enable_equipments", "enable_subunits", "enable_tactic",
        "enable_equipment_modules", "enable_building", "on_research_complete", "on_research_complete_limit",
        "sub_technologies", "special_project_specialization", "doctrine",
    }

    for k, body in top:
        if k != "technologies":
            continue
        for tid, tbody in parse_top_blocks(body):
            if tid in tech_ids:
                errors.append(f"LFR_tech_infantry.txt: duplicate tech id '{tid}'")
            tech_ids.add(tid)

            # Parse start_year, research_cost, small layout, folder position, paths
            sy_m = re.search(r"\bstart_year\s*=\s*(\d+)", tbody)
            rc_m = re.search(r"\bresearch_cost\s*=\s*([0-9.]+)", tbody)
            small = bool(re.search(r"\bforce_use_small_tech_layout\s*=\s*yes\b", tbody))
            sy = int(sy_m.group(1)) if sy_m else None
            rc = float(rc_m.group(1)) if rc_m else None
            if sy is None or not (1936 <= sy <= 1945):
                errors.append(f"Tech '{tid}': invalid/missing start_year={sy}")
            if rc is None or rc <= 0 or rc > 3.5:
                warnings.append(f"Tech '{tid}': unusual research_cost={rc}")

            folders: List[Tuple[str, int, int]] = []
            paths: List[str] = []
            xors: List[str] = []
            has_effect = False

            # Check subblocks
            for sk, sbody in parse_top_blocks(tbody):
                if sk == "folder":
                    nm = re.search(r"\bname\s*=\s*([A-Za-z0-9_]+)", sbody)
                    pm = re.search(r"\bposition\s*=\s*\{\s*x\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s+y\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s*\}", sbody)
                    if nm and pm:
                        x_tok, y_tok = pm.group(1), pm.group(2)
                        if (x_tok.startswith("@") and x_tok not in tech_vars) or (y_tok.startswith("@") and y_tok not in tech_vars):
                            errors.append(f"Tech '{tid}': unresolved folder position variable ({x_tok}, {y_tok})")
                        else:
                            fx = tech_vars[x_tok] if x_tok in tech_vars else int(x_tok)
                            fy = tech_vars[y_tok] if y_tok in tech_vars else int(y_tok)
                            folders.append((nm.group(1), fx, fy))
                elif sk == "path":
                    lm = re.search(r"\bleads_to_tech\s*=\s*([A-Za-z0-9_]+)", sbody)
                    if lm:
                        paths.append(lm.group(1))
                elif sk == "xor":
                    xors.extend(re.findall(r"\b([A-Za-z0-9_]+)\b", sbody))
                elif sk == "enable_equipments":
                    has_effect = True
                    for eq in re.findall(r"\b([A-Za-z0-9_]+)\b", sbody):
                        if eq not in equipments:
                            errors.append(f"Tech '{tid}': unknown equipment '{eq}' in enable_equipments")
                elif sk == "enable_subunits":
                    has_effect = True
                    for su in re.findall(r"\b([A-Za-z0-9_]+)\b", sbody):
                        if su not in subunits:
                            errors.append(f"Tech '{tid}': unknown subunit '{su}' in enable_subunits")
                elif sk in ("allow", "allow_branch", "ai_will_do", "categories", "dependencies", "on_research_complete", "on_research_complete_limit", "sub_technologies", "enable_equipment_modules"):
                    if sk == "enable_equipment_modules":
                        has_effect = True
                elif sk in subunits or sk in categories:
                    # Subunit / category modifier block
                    scalar_mods = re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*([-0-9.]+)", sbody, re.M)
                    sub_blocks = parse_top_blocks(sbody)
                    if not scalar_mods and not sub_blocks:
                        errors.append(f"Tech '{tid}': empty subunit/category block '{sk}'")
                    for mk, _ in scalar_mods:
                        if mk not in subunit_mods and mk not in country_mods:
                            errors.append(f"Tech '{tid}': unknown modifier '{mk}' inside '{sk}'")
                    for tk, tb in sub_blocks:
                        if tk == "battalion_mult":
                            continue
                        if tk not in terrains:
                            errors.append(f"Tech '{tid}': invalid terrain key '{tk}' inside '{sk}' (must exist in LFR 00_terrain.txt or amphibious/river)")
                        t_mods = re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*([-0-9.]+)", tb, re.M)
                        if not t_mods:
                            errors.append(f"Tech '{tid}': empty terrain block '{tk}' inside '{sk}'")
                        for tmk, _ in t_mods:
                            if tmk not in subunit_mods and tmk not in {"attack", "defence", "movement"}:
                                errors.append(f"Tech '{tid}': unknown terrain modifier '{tmk}' inside '{sk}.{tk}'")
                    has_effect = True
                else:
                    # Could be invalid subunit name like 'infantry' or 'motorized' or 'urban'
                    errors.append(f"Tech '{tid}': invalid/unrecognized block '{sk}' (not an LFR subunit/category)")

            # Top-level scalar modifiers inside tech body (depth 0 of tbody)
            # Strip inner {...} to inspect only tech-root scalars
            root_only = []
            d = 0
            for ch in tbody:
                if ch == "{":
                    d += 1
                elif ch == "}":
                    d -= 1
                elif d == 0:
                    root_only.append(ch)
            root_str = "".join(root_only)
            for mk, _ in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=[ \t]*([-0-9.a-zA-Z_]+)", root_str, re.M):
                if mk not in non_mod_tech_keys:
                    if mk not in country_mods:
                        errors.append(f"Tech '{tid}': unknown tech-root modifier '{mk}'")
                    has_effect = True

            if not has_effect:
                errors.append(f"Tech '{tid}': has no functional effect (empty tooltip risk)")

            # Check sprite convention GFX_<tid>_medium or show_equipment_icon
            expected_sprite = f"GFX_{tid}_medium"
            if expected_sprite not in sprites and not re.search(r"show_equipment_icon\s*=\s*yes", tbody):
                warnings.append(f"Tech '{tid}': sprite '{expected_sprite}' not found in .gfx")

            tech_entries[tid] = {
                "start_year": sy,
                "small": small,
                "folders": folders,
                "paths": paths,
                "xors": xors,
            }

    for req in REQUIRED_INF_TECHS:
        if req not in tech_ids:
            errors.append(f"LFR_tech_infantry.txt: missing externally referenced tech '{req}'")

    # Check path monotonicity and references
    parents: Dict[str, List[str]] = {t: [] for t in tech_ids}
    for tid, info in tech_entries.items():
        for dst in info["paths"]:
            if dst not in tech_entries:
                errors.append(f"Tech '{tid}': path leads_to_tech='{dst}' does not exist in LFR_tech_infantry.txt")
            else:
                parents[dst].append(tid)
                sy1, sy2 = info["start_year"], tech_entries[dst]["start_year"]
                if sy1 and sy2 and sy2 < sy1:
                    errors.append(f"Tech '{tid}' ({sy1}) leads to '{dst}' ({sy2}) with earlier start_year")
        for xid in info["xors"]:
            if xid not in tech_entries:
                errors.append(f"Tech '{tid}': xor references missing tech '{xid}'")

    # GUI Coordinate & Overlap Check against countrytechtreeview.gui
    if gui_path.exists():
        gtxt = gui_path.read_text(encoding="utf-8", errors="replace")
        # Extract @ constants
        consts: Dict[str, int] = {}
        for cm in re.finditer(r"^\s*(@[A-Za-z0-9_]+)\s*=\s*(-?\d+)", gtxt, re.M):
            consts[cm.group(1)] = int(cm.group(2))

        def resolve_val(v: str) -> int:
            v = v.strip()
            if v in consts:
                return consts[v]
            return int(v)

        # Find infantry_folder containerWindowType
        inf_gui_m = re.search(r'containerWindowType\s*=\s*\{\s*name\s*=\s*"infantry_folder"', gtxt)
        if not inf_gui_m:
            errors.append("countrytechtreeview.gui: missing 'infantry_folder' containerWindowType")
        else:
            start = inf_gui_m.start()
            # extract balanced block
            depth = 0
            j = gtxt.find("{", start)
            while j < len(gtxt):
                if gtxt[j] == "{":
                    depth += 1
                elif gtxt[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            inf_gui_body = gtxt[start : j + 1]

            # Parse gridboxtypes in infantry_folder
            gridboxes: Dict[str, Tuple[int, int, int, int, str]] = {}
            for gm in re.finditer(r"gridboxtype\s*=\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", inf_gui_body, re.S):
                gb = gm.group(1)
                nm = re.search(r'name\s*=\s*"([^"]+)"', gb)
                pm = re.search(r"position\s*=\s*\{\s*x\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s+y\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s*\}", gb)
                sm = re.search(r"slotsize\s*=\s*\{\s*width\s*=\s*(\d+)\s+height\s*=\s*(\d+)\s*\}", gb)
                fm = re.search(r'format\s*=\s*"([^"]+)"', gb)
                if nm and pm and sm:
                    gx, gy = resolve_val(pm.group(1)), resolve_val(pm.group(2))
                    sw, sh = int(sm.group(1)), int(sm.group(2))
                    fmt = fm.group(1) if fm else "UP"
                    gridboxes[nm.group(1)] = (gx, gy, sw, sh, fmt)

            # Parse year labels
            year_boxes: List[Tuple[str, int, int, int, int]] = []
            for ym in re.finditer(r"instantTextBoxType\s*=\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", inf_gui_body, re.S):
                yb = ym.group(1)
                nm = re.search(r'name\s*=\s*"(year_\d+)"', yb)
                pm = re.search(r"position\s*=\s*\{\s*x\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s+y\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s*\}", yb)
                wm = re.search(r"maxWidth\s*=\s*(\d+)", yb)
                hm = re.search(r"maxHeight\s*=\s*(\d+)", yb)
                if nm and pm:
                    yx, yy = resolve_val(pm.group(1)), resolve_val(pm.group(2))
                    yw = int(wm.group(1)) if wm else 80
                    yh = int(hm.group(1)) if hm else 28
                    year_boxes.append((nm.group(1), yx, yy, yx + yw, yy + yh))

            # Identify tree roots for each tech in infantry_folder
            # In HOI4, each tree root (a tech with no parents in the folder) has gridbox "<root>_tree",
            # and all reachable techs use that gridbox origin; OR HOI4 uses the root tech's gridbox!
            # Let's map each tech to its root(s) in infantry_folder.
            roots = [t for t, info in tech_entries.items() if not parents[t] and any(f[0] == "infantry_folder" for f in info["folders"])]
            tech_to_root: Dict[str, str] = {}
            for r in roots:
                stack = [r]
                while stack:
                    cur = stack.pop()
                    if cur not in tech_to_root:
                        tech_to_root[cur] = r
                        stack.extend(tech_entries[cur]["paths"])

            # Verify every root has a gridbox in countrytechtreeview.gui
            for r in roots:
                if f"{r}_tree" not in gridboxes:
                    errors.append(f"countrytechtreeview.gui (infantry_folder): missing gridboxtype '{r}_tree' for root tech '{r}'")

            # Compute pixel bounding boxes for every tech
            # Note: In HOI4 gridboxtype with slotsize=(1,1) or (70,70), check how position=(x,y) maps!
            # Wait: check whether slotsize=(1,1) vs (70,70) is used in countrytechtreeview.gui!
            boxes: List[Tuple[str, int, int, int, int]] = []
            for tid, info in tech_entries.items():
                inf_f = [f for f in info["folders"] if f[0] == "infantry_folder"]
                if not inf_f:
                    continue
                _, fx, fy = inf_f[0]
                rt = tech_to_root.get(tid, tid)
                gb = gridboxes.get(f"{rt}_tree")
                if not gb:
                    continue
                gx, gy, sw, sh, _ = gb
                # HOI4 gridbox places item at (gx + fx * sw, gy + fy * sh) when slotsize=(1,1) -> pixel coords!
                # When slotsize=(70,70) (vanilla grid), check which convention is active.
                px = gx + fx * sw
                py = gy + fy * sh
                if info["small"]:
                    # techtree_infantry_folder_small_item: size 72x72, pos 0,0
                    x1, y1, x2, y2 = px, py, px + 72, py + 72
                else:
                    # techtree_infantry_folder_item: size 183x84, pos -56,-7
                    x1, y1, x2, y2 = px - 56, py - 7, px - 56 + 183, py - 7 + 84
                boxes.append((tid, x1, y1, x2, y2))

            # Check overlaps between tech boxes
            for idx in range(len(boxes)):
                t1, x1a, y1a, x2a, y2a = boxes[idx]
                if x1a < 0 or y1a < 0:
                    errors.append(f"Tech '{t1}' out of negative canvas bounds: ({x1a}, {y1a})")
                for yname, yx1, yy1, yx2, yy2 in year_boxes:
                    if x1a < yx2 and x2a > yx1 and y1a < yy2 and y2a > yy1:
                        errors.append(f"Tech '{t1}' box ({x1a},{y1a})-({x2a},{y2a}) overlaps year label '{yname}' ({yx1},{yy1})-({yx2},{yy2})")
                for jdx in range(idx + 1, len(boxes)):
                    t2, x1b, y1b, x2b, y2b = boxes[jdx]
                    if x1a < x2b and x2a > x1b and y1a < y2b and y2a > y1b:
                        errors.append(f"Tech overlap: '{t1}' ({x1a},{y1a})-({x2a},{y2a}) vs '{t2}' ({x1b},{y1b})-({x2b},{y2b})")

    return errors, warnings, tech_ids


def validate_ger_focuses(sprites: Set[str]) -> Tuple[List[str], List[str], Set[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    focus_ids: Set[str] = set()

    f_path = MOD_ROOT / "common/national_focus/LFR_focus_GER.txt"
    if not f_path.exists():
        return [f"Missing {f_path}"], warnings, focus_ids

    raw = f_path.read_text(encoding="utf-8", errors="replace")
    clean = strip_comments_and_strings(raw, keep_strings=True)

    focus_data: Dict[str, dict] = {}
    for k, body in parse_top_blocks(clean):
        if k != "focus_tree":
            continue
        for fk, fbody in parse_top_blocks(body):
            if fk != "focus":
                continue
            idm = re.search(r"^\s*id\s*=\s*([A-Za-z0-9_]+)", fbody, re.M)
            if not idm:
                continue
            fid = idm.group(1)
            if fid in focus_ids:
                errors.append(f"LFR_focus_GER.txt: duplicate focus id '{fid}'")
            focus_ids.add(fid)

            xm = re.search(r"^\s*x\s*=\s*(-?\d+(?:\.\d+)?)", fbody, re.M)
            ym = re.search(r"^\s*y\s*=\s*(-?\d+(?:\.\d+)?)", fbody, re.M)
            relm = re.search(r"^\s*relative_position_id\s*=\s*([A-Za-z0-9_]+)", fbody, re.M)
            icm = re.search(r"^\s*icon\s*=\s*([A-Za-z0-9_]+)", fbody, re.M)

            if icm:
                sp = icm.group(1)
                if sp not in sprites:
                    errors.append(f"Focus '{fid}': missing sprite '{sp}'")
                elif f"{sp}_shine" not in sprites:
                    errors.append(f"Focus '{fid}': missing shine sprite '{sp}_shine'")

            prereqs: List[str] = []
            for pm in re.finditer(r"prerequisite\s*=\s*\{([^{}]*)\}", fbody, re.S):
                prereqs.extend(re.findall(r"focus\s*=\s*([A-Za-z0-9_]+)", pm.group(1)))

            muts: List[str] = []
            for mm in re.finditer(r"mutually_exclusive\s*=\s*\{([^{}]*)\}", fbody, re.S):
                muts.extend(re.findall(r"focus\s*=\s*([A-Za-z0-9_]+)", mm.group(1)))

            focus_data[fid] = {
                "x": float(xm.group(1)) if xm else 0.0,
                "y": float(ym.group(1)) if ym else 0.0,
                "rel": relm.group(1) if relm else None,
                "prereqs": prereqs,
                "muts": muts,
            }

    # Resolve absolute coordinates
    abs_pos: Dict[str, Tuple[float, float]] = {}
    visiting: Set[str] = set()

    def resolve(fid: str) -> Tuple[float, float]:
        if fid in abs_pos:
            return abs_pos[fid]
        if fid in visiting:
            errors.append(f"LFR_focus_GER.txt: cycle in relative_position_id at '{fid}'")
            return (0.0, 0.0)
        visiting.add(fid)
        d = focus_data[fid]
        rx, ry = 0.0, 0.0
        if d["rel"]:
            if d["rel"] not in focus_data:
                errors.append(f"Focus '{fid}': relative_position_id '{d['rel']}' does not exist")
            else:
                rx, ry = resolve(d["rel"])
        visiting.remove(fid)
        abs_pos[fid] = (rx + d["x"], ry + d["y"])
        return abs_pos[fid]

    for fid, d in focus_data.items():
        resolve(fid)
        for p in d["prereqs"]:
            if p not in focus_data:
                errors.append(f"Focus '{fid}': prerequisite '{p}' does not exist")
        for m in d["muts"]:
            if m not in focus_data:
                errors.append(f"Focus '{fid}': mutually_exclusive '{m}' does not exist")

    # Check overlaps
    fids = list(abs_pos.keys())
    for i in range(len(fids)):
        f1 = fids[i]
        x1, y1 = abs_pos[f1]
        for j in range(i + 1, len(fids)):
            f2 = fids[j]
            x2, y2 = abs_pos[f2]
            if abs(y1 - y2) < 0.9 and abs(x1 - x2) < 1.9:
                errors.append(f"Focus overlap: '{f1}' ({x1:g}, {y1:g}) vs '{f2}' ({x2:g}, {y2:g})")

    for req in REQUIRED_GER_FOCUSES:
        if req not in focus_ids:
            errors.append(f"LFR_focus_GER.txt: missing externally referenced focus '{req}'")

    # Check on_actions and GER script files for references to GER focuses
    ref_files = [
        "common/on_actions/LFR_on_actions.txt",
        "common/decisions/LFR_decisions_GER.txt",
        "common/decisions/categories/LFR_decision_categories_GER.txt",
        "common/scripted_triggers/LFR_scripted_triggers_GER.txt",
        "common/scripted_effects/LFR_scripted_effects_GER.txt",
        "common/characters/LFR_GER.txt",
        "common/ideas/LFR_ideas_GER.txt",
        "common/special_projects/projects/LFR_GER_projects.txt",
        "common/raids/LFR_GER_raids.txt",
        "events/LFR_events_GER.txt",
    ]
    for rel in ref_files:
        rp = MOD_ROOT / rel
        if rp.exists():
            rtxt = strip_comments_and_strings(rp.read_text(encoding="utf-8", errors="replace"))
            for ref in sorted(set(re.findall(r"\b(?:has_completed_focus|focus)\s*=\s*(GER_[A-Za-z0-9_]+)", rtxt))):
                if ref not in focus_ids:
                    errors.append(f"{rel}: references missing GER focus '{ref}'")

    return errors, warnings, focus_ids


def validate_gui_bounds() -> List[str]:
    errors: List[str] = []

    def check_gui_file(rel_path: str) -> None:
        p = MOD_ROOT / rel_path
        if not p.exists():
            errors.append(f"Missing GUI file: {rel_path}")
            return
        txt = strip_comments_and_strings(p.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
        consts: Dict[str, int] = {}
        for cm in re.finditer(r"^\s*(@[A-Za-z0-9_]+)\s*=\s*(-?\d+)", txt, re.M):
            consts[cm.group(1)] = int(cm.group(2))

        def rval(s: str) -> int:
            s = s.strip()
            return consts[s] if s in consts else int(s)

        def walk_container(body: str, cname: str, cw: int, ch: int, seen_global: Set[str]) -> None:
            for wtype in ("containerWindowType", "iconType", "buttonType", "instantTextBoxType"):
                for wk, wbody in parse_top_blocks(body):
                    if wk != wtype:
                        continue
                    nm = re.search(r'\bname\s*=\s*"([^"]+)"', wbody)
                    wname = nm.group(1) if nm else "?"
                    if wname != "background" and wname in seen_global:
                        errors.append(f"{rel_path} ({cname}): duplicate widget name '{wname}'")
                    seen_global.add(wname)

                    pm = re.search(r"position\s*=\s*\{\s*x\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s+y\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s*\}", wbody)
                    sm = re.search(r"size\s*=\s*\{\s*width\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s+height\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s*\}", wbody)
                    om = re.search(r"\borientation\s*=\s*([A-Za-z0-9_]+)", wbody)
                    orient = om.group(1).lower() if om else "upper_left"

                    if wk == "containerWindowType":
                        subw = rval(sm.group(1)) if sm else cw
                        subh = rval(sm.group(2)) if sm else ch
                        if pm and cw > 0 and ch > 0:
                            px, py = rval(pm.group(1)), rval(pm.group(2))
                            ax = (cw // 2 + px) if "center" in orient else px
                            ay = (ch if "lower" in orient else 0) + py
                            if ax < 0 or ay < 0 or ax + subw > cw + 2 or ay + subh > ch + 2:
                                errors.append(
                                    f"{rel_path} ({cname} -> {wname}): container bounds ({ax},{ay})-({ax+subw},{ay+subh}) exceed parent {cw}x{ch}"
                                )
                        walk_container(wbody, wname, subw, subh, seen_global)

        for k, body in parse_top_blocks(txt):
            if k == "guiTypes":
                for wk, wbody in parse_top_blocks(body):
                    if wk == "containerWindowType":
                        nm = re.search(r'\bname\s*=\s*"([^"]+)"', wbody)
                        sm = re.search(r"size\s*=\s*\{\s*width\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s+height\s*=\s*(-?\d+|@[A-Za-z0-9_]+)\s*\}", wbody)
                        cw = rval(sm.group(1)) if sm else 0
                        ch = rval(sm.group(2)) if sm else 0
                        walk_container(wbody, nm.group(1) if nm else "root", cw, ch, set())

    check_gui_file("interface/LFR_GER_okw_scripted_gui.gui")
    check_gui_file("interface/LFR_GER_inner_circle_scripted_gui.gui")

    # Specific DDS bounds check for OKW scripted GUI
    okw_gui = MOD_ROOT / "interface/LFR_GER_okw_scripted_gui.gui"
    if okw_gui.exists():
        txt = okw_gui.read_text(encoding="utf-8", errors="replace")
        clean_okw = strip_comments_and_strings(txt, keep_strings=True)
        if re.search(r"\bclipping\s*=\s*yes\b", clean_okw):
            errors.append("LFR_GER_okw_scripted_gui.gui: 'clipping = yes' breaks decision_grid rendering in HOI4")
        sm = re.search(r"size\s*=\s*\{\s*width\s*=\s*(100%|\d+)\s+height\s*=\s*(\d+)\s*\}", clean_okw)
        if sm:
            cw = 502 if sm.group(1) == "100%" else int(sm.group(1))
            ch = int(sm.group(2))
            # Check buttons against container size using placeholder DDS 58x86
            btn_boxes: List[Tuple[str, float, float, float, float]] = []
            for _, bbody in parse_top_blocks(clean_okw):
                for wk, wbody in parse_top_blocks(bbody):
                    if wk == "containerWindowType":
                        for btype, ibody in parse_top_blocks(wbody):
                            if btype == "buttonType":
                                nm = re.search(r'name\s*=\s*"([^"]+)"', ibody)
                                pm = re.search(r"position\s*=\s*\{\s*x\s*=\s*(-?\d+)\s+y\s*=\s*(-?\d+)\s*\}", ibody)
                                scm = re.search(r"\bscale\s*=\s*([0-9.]+)", ibody)
                                if scm and nm:
                                    errors.append(f"LFR_GER_okw_scripted_gui.gui: buttonType '{nm.group(1)}' must not use 'scale ='")
                                if nm and pm:
                                    bx, by = int(pm.group(1)), int(pm.group(2))
                                    sc = float(scm.group(1)) if scm else 1.0
                                    bw, bh = 58 * sc, 86 * sc
                                    if bx < 0 or by < 0 or bx + bw > cw or by + bh > ch:
                                        errors.append(f"LFR_GER_okw_scripted_gui.gui: button '{nm.group(1)}' ({bx},{by} +{bw:.1f}x{bh:.1f}) exceeds {cw}x{ch}")
                                    btn_boxes.append((nm.group(1), bx, by, bx + bw, by + bh))
            for i in range(len(btn_boxes)):
                n1, x1a, y1a, x2a, y2a = btn_boxes[i]
                for j in range(i + 1, len(btn_boxes)):
                    n2, x1b, y1b, x2b, y2b = btn_boxes[j]
                    if x1a < x2b and x2a > x1b and y1a < y2b and y2a > y1b:
                        errors.append(f"LFR_GER_okw_scripted_gui.gui: button overlap '{n1}' vs '{n2}'")

    # Specific bounds & offset check for nationalfocusview.gui
    nf_gui = MOD_ROOT / "interface/nationalfocusview.gui"
    if nf_gui.exists():
        nf_txt = strip_comments_and_strings(nf_gui.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
        for k, body in parse_top_blocks(nf_txt):
            if k != "guiTypes":
                continue
            for wk, wbody in parse_top_blocks(body):
                if wk != "containerWindowType":
                    continue
                wnm = re.search(r'\bname\s*=\s*"([^"]+)"', wbody)
                if not wnm or wnm.group(1) not in ("national_focus_detail_view", "coninuous_focus_detail_view"):
                    continue
                wname = wnm.group(1)
                wsize = re.search(r"\bsize\s*=\s*\{\s*width\s*=\s*(\d+)\s+height\s*=\s*(\d+)\s*\}", wbody)
                if not wsize:
                    errors.append(f"nationalfocusview.gui ({wname}): missing container size")
                    continue
                ww, wh = int(wsize.group(1)), int(wsize.group(2))
                found_desc = False
                found_reward = False
                for ek, ebody in parse_top_blocks(wbody):
                    if ek != "instantTextboxType":
                        continue
                    enm = re.search(r'\bname\s*=\s*"([^"]+)"', ebody)
                    if not enm:
                        continue
                    ename = enm.group(1)
                    if ename == "desc":
                        found_desc = True
                        pm = re.search(r"position\s*=\s*\{\s*x\s*=\s*(-?\d+)\s+y\s*=\s*(-?\d+)\s*\}", ebody)
                        if not pm or int(pm.group(1)) > -1000 or int(pm.group(2)) > -1000:
                            errors.append(f"nationalfocusview.gui ({wname}): 'desc' must be offset off-screen (x <= -1000, y <= -1000)")
                    elif ename == "reward":
                        found_reward = True
                        pm = re.search(r"position\s*=\s*\{\s*x\s*=\s*(-?\d+)\s+y\s*=\s*(-?\d+)\s*\}", ebody)
                        mw = re.search(r"\bmaxWidth\s*=\s*(\d+)", ebody)
                        mh = re.search(r"\bmaxHeight\s*=\s*(\d+)", ebody)
                        if pm and mw and mh:
                            rx, ry = int(pm.group(1)), int(pm.group(2))
                            rw, rh = int(mw.group(1)), int(mh.group(1))
                            if rx < 0 or ry < 0 or rx + rw > ww or ry + rh > wh:
                                errors.append(
                                    f"nationalfocusview.gui ({wname}): 'reward' ({rx},{ry} +{rw}x{rh}) exceeds {ww}x{wh}"
                                )
                if not found_desc:
                    errors.append(f"nationalfocusview.gui ({wname}): missing 'desc' element")
                if not found_reward:
                    errors.append(f"nationalfocusview.gui ({wname}): missing 'reward' element")
    return errors


def validate_ger_systems_and_sprites(
    sprites: Set[str], country_mods: Set[str], equipments: Set[str]
) -> Tuple[List[str], Set[str], Set[str], Set[str], Set[str], Set[str], Set[str]]:
    errors: List[str] = []
    decision_ids: Set[str] = set()
    category_ids: Set[str] = set()
    idea_ids: Set[str] = set()
    dyn_mod_ids: Set[str] = set()
    bop_keys: Set[str] = set()
    event_loc_keys: Set[str] = set()

    # Check equipment stockpiles across GER focuses, decisions, events
    for rel in [
        "common/national_focus/LFR_focus_GER.txt",
        "common/decisions/LFR_decisions_GER.txt",
        "events/LFR_events_GER.txt",
    ]:
        ep = MOD_ROOT / rel
        if ep.exists():
            etxt = strip_comments_and_strings(ep.read_text(encoding="utf-8", errors="replace"))
            for eq in re.findall(r"add_equipment_to_stockpile\s*=\s*\{[^}]*\btype\s*=\s*([A-Za-z0-9_]+)", etxt, re.S):
                if eq not in equipments:
                    errors.append(f"{rel}: unknown equipment '{eq}' in add_equipment_to_stockpile")

    # Check opinion_modifiers and dynamic modifier variable references in LFR_focus_GER.txt
    dm_file = MOD_ROOT / "common/dynamic_modifiers/0_dynamic_modifiers.txt"
    foc_file = MOD_ROOT / "common/national_focus/LFR_focus_GER.txt"
    valid_ops: Set[str] = set()
    op_dir = MOD_ROOT / "common/opinion_modifiers"
    if op_dir.exists():
        for of in op_dir.glob("*.txt"):
            otxt = strip_comments_and_strings(of.read_text(encoding="utf-8", errors="replace"))
            for _, obody in parse_top_blocks(otxt):
                for ok, _ in parse_top_blocks(obody):
                    valid_ops.add(ok)
    if foc_file.exists():
        ftxt = strip_comments_and_strings(foc_file.read_text(encoding="utf-8", errors="replace"))
        for om in sorted(set(re.findall(r"add_opinion_modifier\s*=\s*\{[^}]*\bmodifier\s*=\s*([A-Za-z0-9_]+)", ftxt, re.S))):
            if om not in valid_ops:
                errors.append(f"LFR_focus_GER.txt: unknown opinion modifier '{om}'")
    # Map every GER dynamic modifier variable -> expected <modifier>_tt key and verify all 5 GER script files
    dm_var_to_tt: Dict[str, str] = {}
    if dm_file.exists():
        dm_raw = strip_comments_and_strings(dm_file.read_text(encoding="utf-8", errors="replace"))
        for dk, db in parse_top_blocks(dm_raw):
            if dk.startswith("GER_"):
                for mod_name, var_name in re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*(GER_[A-Za-z0-9_]+)\s*$", db, re.M):
                    if var_name.startswith("GER_"):
                        dm_var_to_tt[var_name] = f"{mod_name}_tt"

    dm_script_files = [
        "common/national_focus/LFR_focus_GER.txt",
        "common/decisions/LFR_decisions_GER.txt",
        "events/LFR_events_GER.txt",
        "common/scripted_guis/LFR_GER_okw_scripted_gui.txt",
        "common/scripted_effects/LFR_scripted_effects_GER.txt",
    ]
    used_dm_tt_keys: Set[str] = set()
    for rel in dm_script_files:
        sp_path = MOD_ROOT / rel
        if not sp_path.exists():
            continue
        stxt = strip_comments_and_strings(sp_path.read_text(encoding="utf-8", errors="replace"))
        missing_tt_vars: List[str] = []
        for bm in re.finditer(r"add_to_variable\s*=\s*\{([^{}]*)\}", stxt, re.S):
            body = bm.group(1)
            vm = re.search(r"\b(GER_(?:wehrmacht|mefo_bills|luftwaffe|barb|failed_reform)[A-Za-z0-9_]*)\b", body)
            if not vm:
                continue
            vname = vm.group(1)
            if vname in {"GER_mefo_bills_tier", "GER_french_reparations_level"}:
                continue
            if vname not in dm_var_to_tt:
                errors.append(f"{rel}: unknown dynamic modifier variable '{vname}'")
                continue
            ttm = re.search(r"\btooltip\s*=\s*([A-Za-z0-9_]+)", body)
            if not ttm:
                missing_tt_vars.append(vname)
            else:
                used_dm_tt_keys.add(ttm.group(1))
        if missing_tt_vars:
            errors.append(
                f"{rel}: {len(missing_tt_vars)} add_to_variable call(s) on GER dynamic modifier vars missing 'tooltip = <mod>_tt' (sample: {missing_tt_vars[:6]})"
            )

    # Verify add_tech_bonus categories in LFR_focus_GER.txt against LFR technology_tags
    valid_tech_cats: Set[str] = set()
    ttag_dir = MOD_ROOT / "common/technology_tags"
    if ttag_dir.exists():
        for tf in ttag_dir.glob("*.txt"):
            ttxt = strip_comments_and_strings(tf.read_text(encoding="utf-8", errors="replace"))
            for tk, tb in parse_top_blocks(ttxt):
                if tk == "technology_categories":
                    valid_tech_cats.update(re.findall(r"\b([A-Za-z0-9_]+)\b", tb))
    if foc_file.exists() and valid_tech_cats:
        ftxt = strip_comments_and_strings(foc_file.read_text(encoding="utf-8", errors="replace"))
        for tb in re.findall(r"add_tech_bonus\s*=\s*\{([^}]*)\}", ftxt, re.S):
            for cat in re.findall(r"\bcategory\s*=\s*([A-Za-z0-9_]+)", tb):
                if cat not in valid_tech_cats:
                    errors.append(f"LFR_focus_GER.txt: unknown add_tech_bonus category '{cat}'")

    # Verify equipment_bonus types in LFR_ideas_GER.txt against script_enums.txt
    valid_eq_bonus_types: Set[str] = set()
    se_path = MOD_ROOT / "common/script_enums.txt"
    if se_path.exists():
        setxt = strip_comments_and_strings(se_path.read_text(encoding="utf-8", errors="replace"))
        for sek, seb in parse_top_blocks(setxt):
            if sek == "script_enum_equipment_bonus_type":
                valid_eq_bonus_types.update(re.findall(r"\b([A-Za-z0-9_]+)\b", seb))

    # Check sprites across GER files
    sprite_check_files = [
        "common/decisions/LFR_decisions_GER.txt",
        "common/decisions/categories/LFR_decision_categories_GER.txt",
        "common/ideas/LFR_ideas_GER.txt",
        "common/characters/LFR_GER.txt",
        "common/bop/LFR_GER_bop.txt",
        "events/LFR_events_GER.txt",
        "interface/LFR_GER_okw_scripted_gui.gui",
        "interface/LFR_GER_inner_circle_scripted_gui.gui",
        "interface/nationalfocusview.gui",
    ]
    for rel in sprite_check_files:
        p = MOD_ROOT / rel
        if not p.exists():
            continue
        txt = strip_comments_and_strings(p.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
        for m in re.finditer(r'\b(?:icon|quadTextureSprite|spriteType|picture|large|small)\s*=\s*"?(GFX_[A-Za-z0-9_-]+)"?', txt):
            sp = m.group(1)
            if sp not in sprites:
                errors.append(f"{rel}: missing sprite '{sp}'")

    # Decisions & Categories
    cat_p = MOD_ROOT / "common/decisions/categories/LFR_decision_categories_GER.txt"
    if cat_p.exists():
        txt = strip_comments_and_strings(cat_p.read_text(encoding="utf-8", errors="replace"))
        for k, _ in parse_top_blocks(txt):
            category_ids.add(k)

    dec_p = MOD_ROOT / "common/decisions/LFR_decisions_GER.txt"
    if dec_p.exists():
        txt = strip_comments_and_strings(dec_p.read_text(encoding="utf-8", errors="replace"))
        for _, cbody in parse_top_blocks(txt):
            for dk, _ in parse_top_blocks(cbody):
                decision_ids.add(dk)

    # Ideas
    idea_p = MOD_ROOT / "common/ideas/LFR_ideas_GER.txt"
    if idea_p.exists():
        txt = strip_comments_and_strings(idea_p.read_text(encoding="utf-8", errors="replace"))
        for k, body in parse_top_blocks(txt):
            if k == "ideas":
                for _, ibody in parse_top_blocks(body):
                    for ik, ib in parse_top_blocks(ibody):
                        idea_ids.add(ik)
                        for mk, mb in parse_top_blocks(ib):
                            if mk == "modifier":
                                for mname in re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*[-0-9.]", mb, re.M):
                                    if mname not in country_mods:
                                        errors.append(f"LFR_ideas_GER.txt ({ik}): unknown modifier '{mname}'")
                            elif mk == "equipment_bonus" and valid_eq_bonus_types:
                                for ebk, _ in parse_top_blocks(mb):
                                    if ebk not in valid_eq_bonus_types:
                                        errors.append(f"LFR_ideas_GER.txt ({ik}): invalid equipment_bonus type '{ebk}'")

    # Dynamic Modifiers (GER blocks only)
    dm_p = MOD_ROOT / "common/dynamic_modifiers/0_dynamic_modifiers.txt"
    if dm_p.exists():
        txt = strip_comments_and_strings(dm_p.read_text(encoding="utf-8", errors="replace"))
        for dk, db in parse_top_blocks(txt):
            if dk.startswith("GER_"):
                dyn_mod_ids.add(dk)
                root_only = []
                d = 0
                for ch in db:
                    if ch == "{":
                        d += 1
                    elif ch == "}":
                        d -= 1
                    elif d == 0:
                        root_only.append(ch)
                root_db = "".join(root_only)
                for mname in re.findall(r"^[ \t]*([a-z][a-z0-9_]+)[ \t]*=[ \t]*(?:[-0-9.]+|[A-Za-z0-9_]+)", root_db, re.M):
                    if mname not in {"enable", "icon", "remove_trigger", "attacker_modifier"} and mname not in country_mods:
                        errors.append(f"0_dynamic_modifiers.txt ({dk}): unknown modifier '{mname}'")

    # BoP
    bop_p = MOD_ROOT / "common/bop/LFR_GER_bop.txt"
    if bop_p.exists():
        txt = strip_comments_and_strings(bop_p.read_text(encoding="utf-8", errors="replace"))
        for bk, bb in parse_top_blocks(txt):
            bop_keys.add(bk)
            for sk, sb in parse_top_blocks(bb):
                if sk == "side":
                    idm = re.search(r"\bid\s*=\s*([A-Za-z0-9_]+)", sb)
                    if idm:
                        bop_keys.add(idm.group(1))
                    for rk, rb in parse_top_blocks(sb):
                        if rk == "range":
                            rid = re.search(r"\bid\s*=\s*([A-Za-z0-9_]+)", rb)
                            if rid:
                                bop_keys.add(rid.group(1))
                            for mk, mb in parse_top_blocks(rb):
                                if mk == "modifier":
                                    for mname in re.findall(r"^\s*([a-z][a-z0-9_]+)\s*=\s*[-0-9.]", mb, re.M):
                                        if mname not in country_mods:
                                            errors.append(f"LFR_GER_bop.txt ({rid.group(1) if rid else '?'}): unknown modifier '{mname}'")

    # Events
    ev_p = MOD_ROOT / "events/LFR_events_GER.txt"
    if ev_p.exists():
        txt = strip_comments_and_strings(ev_p.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
        for ek, eb in parse_top_blocks(txt):
            if ek in ("country_event", "news_event"):
                for fld in ("title", "desc"):
                    fm = re.search(rf"^\s*{fld}\s*=\s*([A-Za-z0-9_.]+)", eb, re.M)
                    if fm:
                        event_loc_keys.add(fm.group(1))
                for ok, ob in parse_top_blocks(eb):
                    if ok == "option":
                        nm = re.search(r"^\s*name\s*=\s*([A-Za-z0-9_.]+)", ob, re.M)
                        if nm:
                            event_loc_keys.add(nm.group(1))

    return errors, decision_ids, category_ids, idea_ids, dyn_mod_ids, bop_keys, event_loc_keys | used_dm_tt_keys


def load_loc_keys(lang: str, base_dir: pathlib.Path = MOD_ROOT) -> Tuple[Set[str], List[str]]:
    keys: Set[str] = set()
    errs: List[str] = []
    ldir = base_dir / "localisation" / lang
    if not ldir.exists():
        return keys, [f"Missing localisation/{lang} directory"]
    expected_hdr = f"l_{lang}:"
    for yml in ldir.rglob("*.yml"):
        raw = yml.read_bytes()
        is_managed = base_dir == MOD_ROOT and any(k in yml.name.lower() for k in ("ger", "tech_inf_support", "decisions"))
        if is_managed and not raw.startswith(b"\xef\xbb\xbf"):
            errs.append(f"{yml.relative_to(MOD_ROOT)}: missing UTF-8 BOM")
        text = raw.decode("utf-8-sig", errors="replace")
        lines = text.splitlines()
        if is_managed and (not lines or lines[0].strip() != expected_hdr):
            errs.append(f"{yml.relative_to(MOD_ROOT)}: first line must be '{expected_hdr}'")
        for line in lines[1:]:
            m = re.match(r"^\s*([A-Za-z0-9_.:@-]+):\d*\s+\"", line)
            if m:
                keys.add(m.group(1))
    return keys, errs


def validate_localisation(
    tech_ids: Set[str],
    focus_ids: Set[str],
    decision_ids: Set[str],
    category_ids: Set[str],
    idea_ids: Set[str],
    dyn_mod_ids: Set[str],
    bop_keys: Set[str],
    event_loc_keys: Set[str],
) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    en_keys, en_errs = load_loc_keys("english")
    has_german_dir = (MOD_ROOT / "localisation/german").exists()
    de_keys, de_errs = load_loc_keys("german") if has_german_dir else (set(), [])
    van_en_keys: Set[str] = set()
    van_de_keys: Set[str] = set()
    if (VANILLA_ROOT / "localisation/english").exists():
        van_en_keys, _ = load_loc_keys("english", VANILLA_ROOT)
    if (VANILLA_ROOT / "localisation/german").exists():
        van_de_keys, _ = load_loc_keys("german", VANILLA_ROOT)
    errors.extend(en_errs)
    if has_german_dir:
        errors.extend(de_errs)
    else:
        warnings.append("localisation/german directory absent; skipping l_german check")

    ger_ov_en = MOD_ROOT / "localisation/english/LFR_GER_overhaul_l_english.yml"
    if ger_ov_en.exists() and van_en_keys:
        ov_keys = set(
            re.findall(
                r"^\s*([A-Za-z0-9_.:@-]+):\d*\s+\"",
                ger_ov_en.read_text(encoding="utf-8-sig", errors="replace"),
                re.M,
            )
        )
        collisions = sorted(ov_keys & van_en_keys)
        if collisions:
            errors.append(
                f"LFR_GER_overhaul_l_english.yml collides with {len(collisions)} Vanilla loc key(s) (move to replace/): {collisions[:10]}"
            )

    all_en = en_keys | van_en_keys
    all_de = de_keys | van_de_keys

    required_keys: Set[str] = set()
    for tid in tech_ids:
        required_keys.add(tid)
    for fid in focus_ids:
        required_keys.add(fid)
    required_keys.update(decision_ids)
    required_keys.update(category_ids)
    required_keys.update(idea_ids)
    required_keys.update(dyn_mod_ids)
    required_keys.update(bop_keys)
    required_keys.update(event_loc_keys)

    # Also check custom_effect_tooltip and pdx_tooltip keys used in GER files
    for rel in [
        "common/national_focus/LFR_focus_GER.txt",
        "common/decisions/LFR_decisions_GER.txt",
        "interface/LFR_GER_okw_scripted_gui.gui",
    ]:
        p = MOD_ROOT / rel
        if p.exists():
            t = strip_comments_and_strings(p.read_text(encoding="utf-8", errors="replace"), keep_strings=True)
            required_keys.update(re.findall(r"\b(?:custom_effect_tooltip|pdx_tooltip)\s*=\s*(GER_[A-Za-z0-9_]+)", t))

    missing_en = sorted(k for k in required_keys if k not in all_en)
    if missing_en:
        errors.append(f"l_english missing {len(missing_en)} keys (sample: {missing_en[:12]})")
    if has_german_dir:
        missing_de = sorted(k for k in required_keys if k not in all_de)
        if missing_de:
            errors.append(f"l_german missing {len(missing_de)} keys (sample: {missing_de[:12]})")
    return errors, warnings


def check_git_no_new_gfx() -> List[str]:
    errs: List[str] = []
    try:
        res = subprocess.run(["git", "status", "--short"], cwd=MOD_ROOT, capture_output=True, text=True, check=False)
        for line in res.stdout.splitlines():
            status = line[:2]
            path = line[3:].strip()
            if path.lower().endswith((".dds", ".png", ".tga")) and ("?" in status or "A" in status):
                errs.append(f"Forbidden new graphic file in git status: {path}")
    except Exception as exc:
        errs.append(f"Could not inspect git status: {exc}")
    return errs


def audit_error_log() -> Tuple[List[str], List[str]]:
    ger_inf_lines: List[str] = []
    other_lines: List[str] = []
    if not ERROR_LOG.exists():
        return ger_inf_lines, ["error.log not found"]
    ger_inf_re = re.compile(
        r"GER|LFR_focus_GER|LFR_tech_infantry|infantry|okw|inner_circle|street_fighting|LFR_events_GER|LFR_decisions_GER|LFR_GER_bop|LFR_ideas_GER",
        re.I,
    )
    for line in ERROR_LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        if ger_inf_re.search(line):
            ger_inf_lines.append(line)
        else:
            other_lines.append(line)
    return ger_inf_lines, other_lines


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate LFR GER Overhaul & Total-War Infantry Mod files.")
    parser.add_argument("--check-log", action="store_true", help="Also audit HOI4 error.log for GER/Infantry/GUI issues.")
    parser.add_argument("--strict-warnings", action="store_true", help="Treat warnings as non-zero exit failures.")
    args = parser.parse_args()

    all_errors: List[str] = []
    all_warnings: List[str] = []

    # 1. Braces
    for rel in TARGET_FILES_BRACES:
        p = MOD_ROOT / rel
        if p.exists():
            err = check_braces(p)
            if err:
                all_errors.append(err)

    # 2. Sprites & Graphics
    sprites, tex_errs = load_sprites()
    all_errors.extend(tex_errs)
    all_errors.extend(check_git_no_new_gfx())

    # 3. Vocab & Modifiers
    subunits, categories, terrains, equipments = load_valid_lfr_vocab()
    country_mods, tech_root_mods, subunit_mods = load_vanilla_modifiers(subunits, categories, terrains)

    # 4. Infantry Tech Tree
    # Note: suppression_factor is subunit-only in HOI4 technologies (causes error.log Unknown modifier at tech root)
    valid_tech_root_mods = (country_mods | tech_root_mods) - {"suppression_factor"}
    inf_errs, inf_warns, tech_ids = validate_infantry_tech(
        sprites, subunits, categories, terrains, equipments, valid_tech_root_mods, subunit_mods
    )
    all_errors.extend(inf_errs)
    all_warnings.extend(inf_warns)

    # 5. GER Focus Tree
    foc_errs, foc_warns, focus_ids = validate_ger_focuses(sprites)
    all_errors.extend(foc_errs)
    all_warnings.extend(foc_warns)

    # 6. GUI Bounds
    all_errors.extend(validate_gui_bounds())

    # 7. GER Systems & Sprites
    sys_errs, dec_ids, cat_ids, idea_ids, dm_ids, bop_keys, ev_keys = validate_ger_systems_and_sprites(
        sprites, country_mods, equipments
    )
    all_errors.extend(sys_errs)

    # 8. Localisation (EN + optional DE)
    loc_errs, loc_warns = validate_localisation(tech_ids, focus_ids, dec_ids, cat_ids, idea_ids, dm_ids, bop_keys, ev_keys)
    all_errors.extend(loc_errs)
    all_warnings.extend(loc_warns)

    print(f"=== LFR HOI4 VALIDATION REPORT ===")
    print(f"Sprites indexed: {len(sprites)} | Country modifiers: {len(country_mods)} | Subunit modifiers: {len(subunit_mods)}")
    print(f"Infantry techs: {len(tech_ids)} | GER focuses: {len(focus_ids)} | Decisions: {len(dec_ids)} | Ideas: {len(idea_ids)}")
    print(f"Errors: {len(all_errors)} | Warnings: {len(all_warnings)}")

    for e in all_errors:
        print(f"[ERROR] {e}")
    for w in all_warnings:
        print(f"[WARN]  {w}")

    if args.check_log:
        ger_log, other_log = audit_error_log()
        print(f"\n=== error.log AUDIT ({ERROR_LOG}) ===")
        print(f"GER/Infantry/OKW-related lines: {len(ger_log)} | Other/Pre-existing lines: {len(other_log)}")
        for l in ger_log[:25]:
            print(f"[LOG-GER] {l}")

    if all_errors or (args.strict_warnings and all_warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
