#!/usr/bin/env python3
"""Referenz-Studium für Fokusbäume (BFFU, FFU, OAK, Horstorical, Vanilla, LFR).

  python study.py inventory                 # alle Bäume aller Mods (Kurzmetriken)
  python study.py tree bffu GER             # Digest eines Baums (Wurzeln, Weichen, Mechaniken)
  python study.py tree oak ENG --rows 4     # mehr Reihen mit Namen
  python study.py country GER               # Vergleich aller Mods für ein Land inkl. Länder-Content
  python study.py stats                     # aggregierte Kennzahlen (Kosten, Effekte, Beträge)
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from effects import amounts, category, effects, focus_category
from hoi4parse import (MODS, VANILLA, get, getall, load_loc, load_trees, parse_file, strip_loc,
                       trees_for_tag, values, walk)

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_CACHE: dict = {}


def mod_trees(key):
    if key not in _CACHE:
        _CACHE[key] = load_trees(MODS[key]["root"])
    return _CACHE[key]


_LOC: dict = {}


def mod_loc(key):
    if key not in _LOC:
        base = dict(load_loc(VANILLA)) if key != "vanilla" else {}
        base.update(load_loc(MODS[key]["root"]))
        _LOC[key] = base
    return _LOC[key]


def name_of(key, fid, focus=None):
    loc = mod_loc(key)
    k = fid
    if focus is not None:
        t = get(focus.block, "text")
        if isinstance(t, str):
            k = t
    v = loc.get(k) or loc.get(fid)
    if not v:
        return fid
    m = re.fullmatch(r"\$([A-Za-z0-9_.]+)\$", v)
    if m:
        v = loc.get(m.group(1), v)
    return strip_loc(v) or fid


def metrics(tree, key):
    fs = tree.focuses
    if not fs:
        return None
    days = MODS[key]["focus_days"]
    xs = [f.pos[0] for f in fs.values()]
    ys = [f.pos[1] for f in fs.values()]
    roots = [f for f in fs.values() if not f.prereqs]
    mpairs = {tuple(sorted((f.id, m))) for f in fs.values() for m in f.mutex if m in fs}
    or_pre = sum(1 for f in fs.values() for g in f.prereqs if len(g) > 1)
    and_pre = sum(1 for f in fs.values() if len(f.prereqs) > 1)
    has = lambda k: sum(1 for f in fs.values() if get(f.block, k) is not None)
    durations = [round(f.cost * days) for f in fs.values()]
    return {
        "n": len(fs), "roots": len(roots), "w": max(xs) - min(xs) + 1, "h": max(ys) - min(ys) + 1,
        "mutex": len(mpairs), "or": or_pre, "and": and_pre, "bypass": has("bypass"), "avail": has("available"),
        "allow": has("allow_branch"), "dyn": has("dynamic"), "offset": has("offset"),
        "filters": has("search_filters"), "texticon": has("text_icon"), "warns": has("will_lead_to_war_with"),
        "med_days": statistics.median(durations), "sum_days": sum(durations),
        "rel": sum(1 for f in fs.values() if f.rel) / len(fs),
    }


# ---------------------------------------------------------------- Befehle
def cmd_inventory(args):
    for key in (args.mods or ["bffu", "ffu", "oak", "horst", "vanilla", "lfr"]):
        trees = [t for t in mod_trees(key) if t.focuses and len(t.focuses) >= args.min]
        print(f"\n## {MODS[key]['name']} ({key}): {len(trees)} Bäume >= {args.min} Fokusse")
        print(f"{'tags':<14}{'n':>5}{'w':>5}{'h':>4}{'roots':>6}{'mx':>4}{'or':>4}{'and':>4}{'byp':>4}{'dyn':>4}{'off':>4}{'med_d':>6}{'sum_d':>7}  id")
        for t in sorted(trees, key=lambda t: (-len(t.focuses))):
            m = metrics(t, key)
            tags = ",".join(sorted(t.tags))[:13] or "-"
            print(f"{tags:<14}{m['n']:>5}{m['w']:>5}{m['h']:>4}{m['roots']:>6}{m['mutex']:>4}{m['or']:>4}{m['and']:>4}"
                  f"{m['bypass']:>4}{m['dyn']:>4}{m['offset']:>4}{m['med_days']:>6.0f}{m['sum_days']:>7.0f}  {t.id}")


def mutex_groups(tree):
    fs = tree.focuses
    adj = collections.defaultdict(set)
    for f in fs.values():
        for m in f.mutex:
            if m in fs:
                adj[f.id].add(m)
                adj[m].add(f.id)
    seen, groups = set(), []
    for n in sorted(adj, key=lambda i: (fs[i].pos[1], fs[i].pos[0])):
        if n in seen:
            continue
        stack, comp = [n], []
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            comp.append(u)
            stack += list(adj[u])
        comp.sort(key=lambda i: fs[i].pos[0])
        groups.append(comp)
    return groups


def descendants(tree, root_id):
    children = collections.defaultdict(set)
    for f in tree.focuses.values():
        for p in f.parents:
            children[p].add(f.id)
    seen, todo = set(), [root_id]
    while todo:
        u = todo.pop()
        for c in children[u]:
            if c not in seen:
                seen.add(c)
                todo.append(c)
    return seen


def cat_mix(tree, ids):
    c = collections.Counter(focus_category(effects(tree.focuses[i].reward)) for i in ids)
    tot = sum(c.values()) or 1
    return " ".join(f"{k[:4]}{v * 100 // tot}%" for k, v in c.most_common(4))


def mechanic_counts(tree):
    c = collections.Counter()
    buildings = collections.Counter()
    for f in tree.focuses.values():
        eff = effects(f.reward)
        for name, val in eff:
            c[name] += 1
            if name == "add_building_construction" and isinstance(val, list):
                buildings[str(get(val, "type", "?"))] += 1
        av = get(f.block, "available")
        if isinstance(av, list) and any(k == "always" and v == "no" for k, _, v, _ in av):
            c["(available always=no)"] += 1
    return c, buildings


def cmd_tree(args, key=None, tag=None, quiet_header=False):
    key = key or args.mod
    tag = (tag or args.tag).upper()
    trees = trees_for_tag(mod_trees(key), tag)
    if not trees:
        print(f"[{key}] kein Baum für {tag}")
        return
    shown = trees[: getattr(args, "max_trees", 3)]
    for t in shown:
        m = metrics(t, key)
        if not m or (m["n"] < 3 and len(trees) > 1):
            continue
        print(f"\n### {MODS[key]['name']} {tag} · {t.id} ({pathlib.Path(t.file).name})")
        print(f"{m['n']} Fokusse · {m['roots']} Wurzeln · {m['w']}x{m['h']} Raster · mutex {m['mutex']} · OR-Gates {m['or']} · AND-Gates {m['and']}"
              f" · bypass {m['bypass']} · dynamic {m['dyn']} · offset {m['offset']} · allow_branch {m['allow']} · text_icon {m['texticon']}"
              f" · Median {m['med_days']:.0f} d · Summe {m['sum_days']:.0f} d · relative {m['rel']:.0%}")
        inl = [v for k, _, v, _ in t.block if k == "inlay_window"]
        if inl:
            print("Inlay-Fenster:", ", ".join(str(get(v, "id")) for v in inl if isinstance(v, list)))
        c, b = mechanic_counts(t)
        print("Effekte:", ", ".join(f"{k} {v}" for k, v in c.most_common(args.top)))
        if b:
            print("Gebäude:", ", ".join(f"{k} {v}" for k, v in b.most_common(10)))
        roots = sorted((f for f in t.focuses.values() if not f.prereqs), key=lambda f: (f.pos[0], f.pos[1]))
        print("Wurzeln (x,y · Nachfahren · Mix):")
        for f in roots[:14]:
            d = descendants(t, f.id)
            print(f"  ({f.pos[0]},{f.pos[1]}) {name_of(key, f.id, f)} · {len(d)} · {cat_mix(t, d | {f.id})}")
        groups = mutex_groups(t)
        if groups:
            print(f"Weichen ({len(groups)}):")
            for g in sorted(groups, key=lambda g: -len(descendants(t, g[0])))[: args.forks]:
                parts = []
                for i in g[:5]:
                    f = t.focuses[i]
                    parts.append(f"{name_of(key, i, f)} [{len(descendants(t, i))}]")
                print(f"  y={t.focuses[g[0]].pos[1]}: " + " | ".join(parts))
        miny = min(f.pos[1] for f in t.focuses.values())
        if args.rows:
            print(f"Oberste {args.rows} Reihen:")
            for row in range(miny, miny + args.rows):
                names = [name_of(key, f.id, f) for f in sorted(t.focuses.values(), key=lambda f: f.pos[0]) if f.pos[1] == row]
                if names:
                    print(f"  y{row}: " + " · ".join(names)[: args.width])
        # tiefste/integrierende Fokusse = Capstones
        caps = [f for f in t.focuses.values() if len(f.prereqs) >= 2 or len(f.parents) >= 3]
        caps.sort(key=lambda f: -f.pos[1])
        if caps:
            print("Konvergenz-Fokusse:", " · ".join(name_of(key, f.id, f) for f in caps[: args.caps]))
        leaves = [f for f in t.focuses.values() if not any(f.id in o.parents for o in t.focuses.values())]
        leaves.sort(key=lambda f: -f.pos[1])
        print("Endpunkte (tiefste):", " · ".join(name_of(key, f.id, f) for f in leaves[:10]))


# ---------------------------------------------------------------- Länder-Content
def tag_filter_files(root, sub, tag, patterns):
    d = root / sub
    if not d.is_dir():
        return []
    out = []
    for f in d.rglob("*.txt"):
        low = f.stem.lower()
        if any(p in low for p in patterns):
            out.append(f)
    return out


COUNTRY_WORDS = {
    "GER": ["ger", "germany"], "ENG": ["eng", "britain", "uk", "british"], "SOV": ["sov", "soviet"], "FRA": ["fra", "france", "french"],
    "ITA": ["ita", "italy"], "SPR": ["spr", "spain", "spanish"], "SPD": ["spd", "republic_spain", "republican"], "POL": ["pol", "poland"],
    "ROM": ["rom", "romania"], "HUN": ["hun", "hungary"], "YUG": ["yug", "yugoslavia"], "BUL": ["bul", "bulgaria"],
    "GRE": ["gre", "greece"], "SWE": ["swe", "sweden"], "FIN": ["fin", "finland"], "IRE": ["ire", "ireland"],
    "CAN": ["can", "canada"], "UAC": ["uac", "arab", "egypt", "saudi"], "DMZ": ["dmz"],
}


def file_matches(stem, tag):
    words = COUNTRY_WORDS.get(tag, [tag.lower()])
    parts = re.split(r"[^a-z]+", stem.lower())
    return any(w in parts for w in words)


def country_content(key, tag):
    """Zählt Events, Decisions, Ideas, BoP, Dynamic Modifiers, Inlays, GUIs, die zum Tag gehören."""
    root = MODS[key]["root"]
    res = collections.Counter()
    cats = collections.Counter()
    # Events
    ev_dir = root / "events"
    if ev_dir.is_dir():
        for f in ev_dir.glob("*.txt"):
            if file_matches(f.stem, tag):
                for k, _, v, _ in parse_file(str(f)):
                    if k in ("country_event", "news_event") and isinstance(v, list):
                        res["events"] += 1
    # Decisions (Kategorien)
    dec_dir = root / "common" / "decisions"
    if dec_dir.is_dir():
        for f in dec_dir.glob("*.txt"):
            if not file_matches(f.stem, tag):
                continue
            for cat, _, v, _ in parse_file(str(f)):
                if cat is None or not isinstance(v, list):
                    continue
                for name, _, d, _ in v:
                    if isinstance(d, list):
                        res["decisions"] += 1
                        cats[cat] += 1
                        if get(d, "days_mission_timeout") is not None:
                            res["missionen"] += 1
                        if get(d, "days_remove") is not None or get(d, "days_re_enable") is not None:
                            res["zeit_decisions"] += 1
                        if get(d, "target_trigger") is not None or get(d, "targets") is not None or get(d, "state_target") is not None:
                            res["zielwahl_decisions"] += 1
    for sub, label in (("common/ideas", "ideas_dateien"), ("common/bop", "bop"), ("common/dynamic_modifiers", "dynmod"),
                       ("common/focus_inlay_windows", "inlays"), ("common/scripted_guis", "scripted_gui"),
                       ("common/military_industrial_organization/organizations", "mio"), ("common/special_projects/projects", "special_projects"),
                       ("common/characters", "charaktere")):
        d = root / sub
        if not d.is_dir():
            continue
        for f in d.rglob("*.txt"):
            if file_matches(f.stem, tag):
                data = parse_file(str(f))
                if label == "bop":
                    res[label] += sum(1 for k, _, v, _ in data if isinstance(v, list))
                elif label == "dynmod":
                    res[label] += sum(1 for k, _, v, _ in data if isinstance(v, list))
                elif label == "ideas_dateien":
                    for k, _, v, _ in data:
                        if k == "ideas" and isinstance(v, list):
                            for _, _, slot, _ in v:
                                if isinstance(slot, list):
                                    res["ideas"] += sum(1 for _, _, x, _ in slot if isinstance(x, list))
                elif label == "charaktere":
                    for k, _, v, _ in data:
                        if k == "characters" and isinstance(v, list):
                            res[label] += sum(1 for _, _, x, _ in v if isinstance(x, list))
                elif label == "mio":
                    res[label] += sum(1 for k, _, v, _ in data if isinstance(v, list))
                elif label == "special_projects":
                    res[label] += sum(1 for k, _, v, _ in data if isinstance(v, list))
                else:
                    res[label] += 1
    return res, cats


def cmd_country(args):
    tag = args.tag.upper()
    print(f"# Länder-Studie {tag}")
    for key in (args.mods or ["bffu", "ffu", "oak", "horst", "lfr"]):
        trees = trees_for_tag(mod_trees(key), tag)
        res, cats = country_content(key, tag)
        if not trees and not res:
            print(f"\n## {MODS[key]['name']}: kein Content für {tag}")
            continue
        print(f"\n## {MODS[key]['name']}")
        print("Content:", ", ".join(f"{k} {v}" for k, v in sorted(res.items())) or "-")
        if cats:
            print("Decision-Kategorien:", ", ".join(f"{k}({v})" for k, v in cats.most_common(14)))
        cmd_tree(args, key=key, tag=tag)


# ---------------------------------------------------------------- Statistik
def cmd_stats(args):
    keys = args.mods or ["bffu", "ffu", "oak", "horst", "vanilla"]
    for key in keys:
        days = MODS[key]["focus_days"]
        trees = [t for t in mod_trees(key) if len(t.focuses) >= 40]
        if not trees:
            continue
        fs = [f for t in trees for f in t.focuses.values()]
        ms = [metrics(t, key) for t in trees]
        med = lambda k: statistics.median(m[k] for m in ms)
        print(f"\n## {MODS[key]['name']}: {len(trees)} Bäume (>=40 Fokusse), {len(fs)} Fokusse")
        print(f"Median je Baum: n={med('n'):.0f} · Breite={med('w'):.0f} · Höhe={med('h'):.0f} · Wurzeln={med('roots'):.0f} · mutex={med('mutex'):.0f}"
              f" · OR={med('or'):.0f} · AND={med('and'):.0f} · bypass={med('bypass'):.0f} · Summe={med('sum_days'):.0f} d")
        print(f"Je 100 Fokusse: mutex={sum(m['mutex'] for m in ms) * 100 / len(fs):.1f} · OR={sum(m['or'] for m in ms) * 100 / len(fs):.1f}"
              f" · bypass={sum(m['bypass'] for m in ms) * 100 / len(fs):.1f} · available={sum(m['avail'] for m in ms) * 100 / len(fs):.1f}")
        dur = collections.Counter(round(f.cost * days) for f in fs)
        print("Dauer (Tage: Anteil):", ", ".join(f"{d}:{v * 100 / len(fs):.0f}%" for d, v in sorted(dur.items()) if v * 100 / len(fs) >= 2))
        nrew = [len([e for e in effects(f.reward) if e[0] not in ("custom_effect_tooltip",)]) for f in fs]
        print(f"Effekte je Fokus: Median {statistics.median(nrew):.0f} · leer {sum(1 for n in nrew if n == 0) * 100 / len(fs):.0f}% · >=4: {sum(1 for n in nrew if n >= 4) * 100 / len(fs):.0f}%")
        cats = collections.Counter(focus_category(effects(f.reward)) for f in fs)
        print("Fokus-Kategorien:", ", ".join(f"{k} {v * 100 / len(fs):.0f}%" for k, v in cats.most_common()))
        eff = collections.Counter(n for f in fs for n, _ in effects(f.reward))
        print("Effekte je 100 Fokusse:", ", ".join(f"{k} {v * 100 / len(fs):.1f}" for k, v in eff.most_common(34)))
        amt = collections.defaultdict(list)
        for f in fs:
            for k, v in amounts(effects(f.reward)).items():
                amt[k].append(v)
        def fmt(k):
            a = amt.get(k)
            if not a or len(a) < 3:
                return None
            q = statistics.quantiles(a, n=4) if len(a) > 3 else [min(a), statistics.median(a), max(a)]
            return f"{k}: {q[0]:g}/{q[1]:g}/{q[2]:g} (n={len(a)})"
        keys_ = ["add_political_power", "add_stability", "add_war_support", "add_manpower", "army_experience", "navy_experience",
                 "air_experience", "add_command_power", "tech_bonus", "tech_ahead", "tech_uses", "build:industrial_complex",
                 "build:arms_factory", "build:dockyard", "build:infrastructure", "build:air_base", "build:bunker", "build:coastal_bunker",
                 "build:anti_air_building", "build:synthetic_refinery", "add_extra_state_shared_building_slots", "add_research_slot"]
        print("Beträge (Q1/Median/Q3):", " | ".join(x for x in (fmt(k) for k in keys_) if x))


def cmd_original(args):
    """Fokusse eines Mods, die es in Vanilla nicht gibt = dessen eigene Handschrift."""
    vanilla_ids = {fid for t in mod_trees("vanilla") for fid in t.focuses}
    tag = args.tag.upper()
    for key in (args.mods or ["bffu", "ffu", "oak", "horst"]):
        trees = trees_for_tag(mod_trees(key), tag)
        if not trees:
            print(f"\n## {MODS[key]['name']}: kein Baum für {tag}")
            continue
        t = trees[0]
        new = [f for f in t.focuses.values() if f.id not in vanilla_ids]
        print(f"\n## {MODS[key]['name']} {tag}: {len(new)}/{len(t.focuses)} Fokusse nicht in Vanilla ({t.id})")
        if not new:
            continue
        new.sort(key=lambda f: (f.pos[1], f.pos[0]))
        names = [f"{name_of(key, f.id, f)}({round(f.cost * MODS[key]['focus_days'])}d)" for f in new]
        print("  " + " · ".join(names)[: args.width])


def cmd_focus(args):
    """Einen Fokus im Quelltext ansehen (gekürzt), für Technik-Studium."""
    trees = mod_trees(args.mod)
    wanted = args.focus_id
    for t in trees:
        f = t.focuses.get(wanted)
        if not f:
            continue
        src = pathlib.Path(f.file).read_text(encoding="utf-8-sig", errors="replace").splitlines()
        start = f.line - 1
        depth, out = 0, []
        for line in src[start:]:
            out.append(line.rstrip())
            depth += line.split("#")[0].count("{") - line.split("#")[0].count("}")
            if depth <= 0 and "{" in "".join(out):
                break
        print(f"### {args.mod} {wanted} ({pathlib.Path(f.file).name}:{f.line}) · {name_of(args.mod, wanted, f)}")
        print("\n".join(out[: args.lines]))
        return
    print("nicht gefunden")


def cmd_states(args):
    """LFR-States eines Landes: IDs, Städte, Gebäude, Ressourcen — für Belohnungen auf der Karte."""
    root = MODS["lfr"]["root"]
    loc = mod_loc("lfr")
    tag = args.tag.upper()
    rows = []
    for f in sorted((root / "history" / "states").glob("*.txt")):
        for k, _, v, _ in parse_file(str(f)):
            if k != "state":
                continue
            hist = get(v, "history", [])
            if get(hist, "owner") != tag and (args.core is False or tag not in getall(hist, "add_core_of")):
                continue
            sid = get(v, "id")
            vps = []
            for vp in getall(hist, "victory_points"):
                nums = [x for _, _, x, _ in vp if isinstance(x, str)]
                if len(nums) == 2:
                    vps.append((float(nums[1]), loc.get(f"VICTORY_POINTS_{nums[0]}", "")))
            city = ", ".join(n for _, n in sorted(vps, reverse=True)[:3] if n)
            b = get(hist, "buildings", [])
            res = {rk: int(float(rv)) for rk, _, rv, _ in get(v, "resources", []) or []}
            civ, mil, infra = (int(float(get(b, x, 0))) for x in ("industrial_complex", "arms_factory", "infrastructure"))
            man = int(float(get(v, "manpower", 0)))
            name = loc.get(f"STATE_{sid}", "")
            flag = " IMPASSABLE" if get(v, "impassable") == "yes" else ""
            owner = "" if get(hist, "owner") == tag else f" (Besitzer {get(hist, 'owner')})"
            rows.append((-(civ + mil) - man / 1e7, f"{sid:>5}  {name:28.28} {city:40.40} zivil {civ:2} waffen {mil:2} infra {infra} mp {man/1e6:4.1f}M {res or ''}{flag}{owner}"))
    print(f"# States von {tag}: {len(rows)}" + (" (inkl. Kerngebiete)" if args.core else ""))
    for _, line in sorted(rows)[: args.limit]:
        print(line)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inventory")
    p.add_argument("--mods", nargs="*")
    p.add_argument("--min", type=int, default=30)
    for name in ("tree", "country"):
        p = sub.add_parser(name)
        if name == "tree":
            p.add_argument("mod", choices=list(MODS))
        p.add_argument("tag")
        p.add_argument("--rows", type=int, default=3)
        p.add_argument("--forks", type=int, default=10)
        p.add_argument("--top", type=int, default=16)
        p.add_argument("--caps", type=int, default=8)
        p.add_argument("--width", type=int, default=420)
        p.add_argument("--max-trees", type=int, default=2)
        if name == "country":
            p.add_argument("--mods", nargs="*")
    p = sub.add_parser("stats")
    p.add_argument("--mods", nargs="*")
    p = sub.add_parser("original")
    p.add_argument("tag")
    p.add_argument("--mods", nargs="*")
    p.add_argument("--width", type=int, default=2500)
    p = sub.add_parser("focus")
    p.add_argument("mod", choices=list(MODS))
    p.add_argument("focus_id")
    p.add_argument("--lines", type=int, default=90)
    p = sub.add_parser("states")
    p.add_argument("tag")
    p.add_argument("--core", action="store_true", help="auch Kerngebiete, die man nicht besitzt")
    p.add_argument("--limit", type=int, default=60)
    args = ap.parse_args()
    {"inventory": cmd_inventory, "tree": cmd_tree, "country": cmd_country, "stats": cmd_stats,
     "original": cmd_original, "focus": cmd_focus, "states": cmd_states}[args.cmd](args)


if __name__ == "__main__":
    main()
