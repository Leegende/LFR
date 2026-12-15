#!/usr/bin/env python3
"""
Sync QoL UI Plus+ scripted localisation & effects with LFR's focus trees and technologies.

Generates:
  - common/scripted_localisation/LFR_qol_ui_focus_loc.txt
  - common/scripted_localisation/LFR_qol_ui_research_loc.txt
  - common/scripted_effects/LFR_qol_ui_effects.txt
"""

from __future__ import annotations

import glob
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def strip_comment(line: str) -> str:
    in_quotes = False
    for idx, ch in enumerate(line):
        if ch == '"':
            in_quotes = not in_quotes
        elif ch == '#' and not in_quotes:
            return line[:idx]
    return line


def parse_focus_trees(nf_dir: Path) -> list[tuple[str, list[str]]]:
    trees: dict[str, list[str]] = {}
    tree_order: list[str] = []

    for path in sorted(nf_dir.glob("*.txt")):
        if path.name == "00_titlebar_styles.txt":
            continue
        lines = path.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
        in_tree = False
        tree_depth = 0
        current_tree_id: str | None = None
        in_focus = False
        focus_depth = 0
        current_focus_id: str | None = None

        for raw in lines:
            code = strip_comment(raw)
            if not code.strip():
                continue

            if not in_tree:
                if re.match(r"^\s*focus_tree\s*=\s*\{", code):
                    in_tree = True
                    tree_depth = code.count("{") - code.count("}")
                    current_tree_id = None
                    in_focus = False
                    focus_depth = 0
                    current_focus_id = None
                elif re.match(r"^\s*shared_focus\s*=\s*\{", code):
                    raise RuntimeError(
                        f"Unexpected top-level shared_focus outside focus_tree in {path.name}"
                    )
                continue

            if in_focus:
                if focus_depth == 1:
                    m_fid = re.match(r'^\s*id\s*=\s*"?([A-Za-z0-9_]+)"?', code)
                    if m_fid:
                        current_focus_id = m_fid.group(1)
                delta = code.count("{") - code.count("}")
                focus_depth += delta
                tree_depth += delta
                if focus_depth <= 0:
                    if current_focus_id and current_tree_id:
                        lst = trees[current_tree_id]
                        if current_focus_id not in lst:
                            lst.append(current_focus_id)
                    in_focus = False
                    current_focus_id = None
                if tree_depth <= 0:
                    in_tree = False
                    current_tree_id = None
                continue

            if tree_depth == 1:
                m_tid = re.match(r'^\s*id\s*=\s*"?([A-Za-z0-9_]+)"?', code)
                if m_tid and current_tree_id is None:
                    current_tree_id = m_tid.group(1)
                    if current_tree_id not in trees:
                        trees[current_tree_id] = []
                        tree_order.append(current_tree_id)
                elif re.match(r"^\s*(?:focus|shared_focus)\s*=\s*\{", code):
                    in_focus = True
                    delta = code.count("{") - code.count("}")
                    focus_depth = delta
                    tree_depth += delta
                    current_focus_id = None
                    if focus_depth <= 0:
                        in_focus = False
                    continue

            tree_depth += code.count("{") - code.count("}")
            if tree_depth <= 0:
                in_tree = False
                current_tree_id = None

    return [(tid, trees[tid]) for tid in tree_order]


def parse_folder_gates(tech_tags_path: Path) -> dict[str, tuple[str, list[str]]]:
    """Parse technology_folders availability gates from common/technology_tags/00_technology.txt.

    Returns mapping folder_name -> ("only", [TAG]) or ("exclude", [TAG, ...]) or ("shared", []).
    """
    gates: dict[str, tuple[str, list[str]]] = {}
    if not tech_tags_path.exists():
        return gates

    lines = tech_tags_path.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
    in_folders = False
    depth = 0
    cur_folder: str | None = None
    cur_body: list[str] = []

    for raw in lines:
        code = strip_comment(raw)
        if not code.strip():
            continue

        if not in_folders:
            if re.search(r"\btechnology_folders\s*=\s*\{", code):
                in_folders = True
                depth = code.count("{") - code.count("}")
            continue

        if depth == 1 and cur_folder is None:
            m = re.match(r"^\s*([A-Za-z0-9_]+)\s*=\s*\{", code)
            if m:
                cur_folder = m.group(1)
                cur_body = [code]
        elif cur_folder is not None:
            cur_body.append(code)

        depth += code.count("{") - code.count("}")

        if depth == 1 and cur_folder is not None:
            body_str = "\n".join(cur_body)
            avail_m = re.search(r"\bavailable\s*=\s*\{([\s\S]*)\}", body_str)
            if not avail_m:
                gates[cur_folder] = ("shared", [])
            else:
                avail = avail_m.group(1)
                not_tags = re.findall(r"NOT\s*=\s*\{\s*original_tag\s*=\s*([A-Z0-9_]+)\s*\}", avail)
                all_tags = re.findall(r"\boriginal_tag\s*=\s*([A-Z0-9_]+)", avail)
                if not_tags and len(not_tags) == len(all_tags):
                    gates[cur_folder] = ("exclude", not_tags)
                elif len(all_tags) == 1 and not not_tags:
                    gates[cur_folder] = ("only", all_tags)
                else:
                    gates[cur_folder] = ("shared", [])
            cur_folder = None
            cur_body = []

        if depth <= 0:
            in_folders = False
            cur_folder = None
            cur_body = []

    return gates


def parse_researchable_techs(tech_dir: Path) -> list[tuple[str, str]]:
    """Return list of (tech_id, folder_name) for all player-researchable technologies."""
    techs: list[tuple[str, str]] = []
    seen: set[str] = set()
    skip_keys = {"allow", "allow_branch"}

    for path in sorted(tech_dir.glob("*.txt")):
        lines = path.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
        in_techs = False
        depth = 0
        cur_name: str | None = None
        cur_body: list[str] = []

        for raw in lines:
            code = strip_comment(raw)
            if not code.strip():
                continue

            if not in_techs:
                if re.search(r"\btechnologies\s*=\s*\{", code):
                    in_techs = True
                    depth = code.count("{") - code.count("}")
                    cur_name = None
                    cur_body = []
                continue

            if depth == 1 and cur_name is None:
                m = re.match(r"^\s*([A-Za-z0-9_]+)\s*=\s*\{", code)
                if m:
                    cur_name = m.group(1)
                    cur_body = [code]
            elif cur_name is not None:
                cur_body.append(code)

            depth += code.count("{") - code.count("}")

            if depth == 1 and cur_name is not None:
                body_str = "\n".join(cur_body)
                if (
                    cur_name not in skip_keys
                    and not cur_name.startswith("@")
                    and "research_cost" in body_str
                    and not re.search(r"\ballow\s*=\s*\{\s*always\s*=\s*no\s*\}", body_str)
                ):
                    if cur_name not in seen:
                        seen.add(cur_name)
                        fm = re.search(r"\bfolder\s*=\s*\{[^}]*\bname\s*=\s*([A-Za-z0-9_]+)", body_str)
                        folder = fm.group(1) if fm else "shared"
                        techs.append((cur_name, folder))
                cur_name = None
                cur_body = []

            if depth <= 0:
                in_techs = False
                cur_name = None
                cur_body = []

    return techs


def generate_focus_loc(trees: list[tuple[str, list[str]]]) -> str:
    out: list[str] = [
        "# Auto-generated by tools/sync_qol_ui.py — do not edit manually.",
        "",
        "defined_text = {",
        "\tname = LFR_QoL_GetFocusName",
    ]
    for tree_id, focuses in trees:
        if not focuses:
            continue
        out.extend(
            [
                "\ttext = {",
                "\t\ttrigger = {",
                f"\t\t\thas_focus_tree = {tree_id}",
                "\t\t}",
                f"\t\tlocalization_key = LFR_QOL_FOCUS_DISPATCH_{tree_id}",
                "\t}",
            ]
        )
    out.extend(
        [
            "\ttext = {",
            "\t\tlocalization_key = LFR_QOL_NO_FOCUS",
            "\t}",
            "}",
        ]
    )

    for tree_id, focuses in trees:
        if not focuses:
            continue
        out.extend(
            [
                "",
                "defined_text = {",
                f"\tname = LFR_QoL_GetFocusName_{tree_id}",
            ]
        )
        for fid in focuses:
            out.extend(
                [
                    "\ttext = {",
                    "\t\ttrigger = {",
                    f"\t\t\tNOT = {{ has_completed_focus = {fid} }}",
                    f"\t\t\tfocus_progress = {{ focus = {fid} progress > 0 }}",
                    "\t\t}",
                    f"\t\tlocalization_key = {fid}",
                    "\t}",
                ]
            )
        out.extend(
            [
                "\ttext = {",
                "\t\tlocalization_key = LFR_QOL_NO_FOCUS",
                "\t}",
                "}",
            ]
        )

    out.append("")
    return "\n".join(out)


def generate_research_loc(
    techs: list[tuple[str, str]],
    folder_gates: dict[str, tuple[str, list[str]]],
) -> str:
    # Group techs into shared folders (checked first with early-exit), per-tag folders, and exclude-gated folders.
    shared_order = [
        "industry_folder",
        "infantry_folder",
        "artillery_folder",
        "support_folder",
        "logistics_folder",
    ]
    shared_by_folder: dict[str, list[str]] = {}
    by_only_tag: dict[str, list[str]] = {}
    by_exclude: dict[tuple[str, ...], list[str]] = {}

    for tid, folder in techs:
        kind, tags = folder_gates.get(folder, ("shared", []))
        if kind == "only" and len(tags) == 1:
            by_only_tag.setdefault(tags[0], []).append(tid)
        elif kind == "exclude" and tags:
            by_exclude.setdefault(tuple(tags), []).append(tid)
        else:
            shared_by_folder.setdefault(folder, []).append(tid)

    ordered_shared = [f for f in shared_order if f in shared_by_folder] + [
        f for f in sorted(shared_by_folder) if f not in shared_order
    ]

    out: list[str] = [
        "# Auto-generated by tools/sync_qol_ui.py — do not edit manually.",
        "",
        "defined_text = {",
        "\tname = LFR_QoL_GetResearchFree",
        "\ttext = {",
        "\t\ttrigger = {",
        "\t\t\tset_temp_variable = { lfr_qol_res_free = amount_research_slots }",
    ]

    for folder in ordered_shared:
        out.append(f"\t\t\t# {folder}")
        for tid in shared_by_folder[folder]:
            out.append(
                f"\t\t\tOR = {{ AND = {{ is_researching_technology = {tid} subtract_from_temp_variable = {{ lfr_qol_res_free = 1 }} }} always = yes }}"
            )
        out.append("\t\t\tcheck_variable = { lfr_qol_res_free > 0 }")

    for tag in sorted(by_only_tag):
        out.extend(
            [
                f"\t\t\t# Tag-gated technologies: {tag}",
                "\t\t\tOR = {",
                f"\t\t\t\tNOT = {{ original_tag = {tag} }}",
                "\t\t\t\tAND = {",
            ]
        )
        for tid in by_only_tag[tag]:
            out.append(
                f"\t\t\t\t\tOR = {{ AND = {{ is_researching_technology = {tid} subtract_from_temp_variable = {{ lfr_qol_res_free = 1 }} }} always = yes }}"
            )
        out.extend(
            [
                "\t\t\t\t\tcheck_variable = { lfr_qol_res_free > 0 }",
                "\t\t\t\t}",
                "\t\t\t}",
            ]
        )

    for excl_tags in sorted(by_exclude):
        out.extend(
            [
                f"\t\t\t# Generic technologies (excluded: {', '.join(excl_tags)})",
                "\t\t\tOR = {",
            ]
        )
        for tag in excl_tags:
            out.append(f"\t\t\t\toriginal_tag = {tag}")
        out.append("\t\t\t\tAND = {")
        for tid in by_exclude[excl_tags]:
            out.append(
                f"\t\t\t\t\tOR = {{ AND = {{ is_researching_technology = {tid} subtract_from_temp_variable = {{ lfr_qol_res_free = 1 }} }} always = yes }}"
            )
        out.extend(
            [
                "\t\t\t\t\tcheck_variable = { lfr_qol_res_free > 0 }",
                "\t\t\t\t}",
                "\t\t\t}",
            ]
        )

    out.extend(
        [
            "\t\t\tcheck_variable = { lfr_qol_res_free > 0 }",
            "\t\t}",
            "\t\tlocalization_key = LFR_QOL_RESEARCH_FREE_WARN",
            "\t}",
            "\ttext = {",
            "\t\tlocalization_key = LFR_QOL_RESEARCH_FREE_NONE",
            "\t}",
            "}",
            "",
        ]
    )
    return "\n".join(out)


def generate_effects(trees: list[tuple[str, list[str]]]) -> str:
    thresholds = [f"{i / 100:.2f}" for i in range(5, 100, 5)]
    out: list[str] = [
        "# Auto-generated by tools/sync_qol_ui.py — do not edit manually.",
        "",
        "LFR_qol_update_focus_progress = {",
        "\tset_variable = { lfr_qol_focus_progress = 0 }",
    ]
    first = True
    for tree_id, focuses in trees:
        if not focuses:
            continue
        kw = "if" if first else "else_if"
        first = False
        out.extend(
            [
                f"\t{kw} = {{",
                f"\t\tlimit = {{ has_focus_tree = {tree_id} }}",
                f"\t\tLFR_qol_update_focus_progress_{tree_id} = yes",
                "\t}",
            ]
        )
    out.append("}")

    for tree_id, focuses in trees:
        if not focuses:
            continue
        out.extend(["", f"LFR_qol_update_focus_progress_{tree_id} = {{"])
        first_f = True
        for fid in focuses:
            kw = "if" if first_f else "else_if"
            first_f = False
            out.extend(
                [
                    f"\t{kw} = {{",
                    "\t\tlimit = {",
                    f"\t\t\tNOT = {{ has_completed_focus = {fid} }}",
                    f"\t\t\tfocus_progress = {{ focus = {fid} progress > 0 }}",
                    "\t\t}",
                    "\t\tset_variable = { lfr_qol_focus_progress = 3 }",
                ]
            )
            for th in thresholds:
                out.append(
                    f"\t\tif = {{ limit = {{ focus_progress = {{ focus = {fid} progress > {th} }} }} add_to_variable = {{ lfr_qol_focus_progress = 5 }} }}"
                )
            out.append("\t}")
        out.append("}")

    out.append("")
    return "\n".join(out)


def main() -> None:
    import sys

    only_research = "--only-research" in sys.argv[1:]
    folder_gates = parse_folder_gates(ROOT / "common" / "technology_tags" / "00_technology.txt")
    techs = parse_researchable_techs(ROOT / "common" / "technologies")

    research_loc_path = ROOT / "common" / "scripted_localisation" / "LFR_qol_ui_research_loc.txt"
    research_loc_path.write_text(generate_research_loc(techs, folder_gates), encoding="utf-8")

    if only_research:
        print(f"Synced {len(techs)} researchable techs to {research_loc_path.name}.")
        return

    trees = parse_focus_trees(ROOT / "common" / "national_focus")
    focus_loc_path = ROOT / "common" / "scripted_localisation" / "LFR_qol_ui_focus_loc.txt"
    effects_path = ROOT / "common" / "scripted_effects" / "LFR_qol_ui_effects.txt"

    focus_loc_path.write_text(generate_focus_loc(trees), encoding="utf-8")
    effects_path.write_text(generate_effects(trees), encoding="utf-8")

    total_focuses = sum(len(f) for _, f in trees)
    print(f"Synced {len(trees)} focus trees ({total_focuses} focuses) and {len(techs)} researchable techs.")
    for tid, f in trees:
        print(f"  - {tid}: {len(f)} focuses")


if __name__ == "__main__":
    main()
