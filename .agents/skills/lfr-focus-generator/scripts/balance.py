"""Durchlauf-Simulation: was bekommt ein Spieler in EINER Partie aus einem Baum?

Mutex-Weichen werden zufällig entschieden, dann wird alles abgeschlossen, was erreichbar ist.
Mittelwert über mehrere Zufallsläufe ergibt die Balance-Kennzahlen.
"""

from __future__ import annotations

import collections
import random
import statistics

from effects import amounts, effects
from hoi4parse import get


def state_amounts(reward, depth=0):
    """Gebäude/Slots inklusive Scopes wie 64 = { add_building_construction = {...} }."""
    return amounts(effects(reward))


def exile_only(f) -> bool:
    """Fokusse, die nur nach der Kapitulation gehen, zählen nicht zur normalen Partie."""
    av = f.one("available")
    return isinstance(av, list) and get(av, "has_capitulated") == "yes"


def playthrough(focuses: dict, rng: random.Random):
    done: set = set()
    excluded: set = {fid for fid, f in focuses.items() if exile_only(f)}
    order = []
    ids = list(focuses)
    while True:
        avail = []
        for fid in ids:
            if fid in done or fid in excluded:
                continue
            f = focuses[fid]
            if f.one("allow_branch") is not None and rng.random() < 0.5:
                pass
            if all(any(p in done for p in grp if p in focuses) or not any(p in focuses for p in grp) for grp in f.prereqs):
                avail.append(fid)
        if not avail:
            break
        pick = rng.choice(avail)
        done.add(pick)
        order.append(pick)
        f = focuses[pick]
        for m in f.mutex:
            if m in focuses:
                excluded.add(m)
        for o in focuses.values():
            if pick in o.mutex:
                excluded.add(o.id)
    return order


KEYS = ["build:industrial_complex", "build:arms_factory", "build:dockyard", "build:infrastructure",
        "add_extra_state_shared_building_slots", "add_research_slot", "add_political_power", "add_stability",
        "add_war_support", "add_manpower", "army_experience", "navy_experience", "air_experience",
        "add_command_power", "tech_bonus"]


def run_totals(focuses: dict, days_per_cost: int, seed: int = 0):
    rng = random.Random(seed)
    order = playthrough(focuses, rng)
    tot = collections.Counter()
    for fid in order:
        eff = effects(focuses[fid].reward)
        am = amounts(eff)
        for k, v in am.items():
            if k == "tech_bonus":
                tot["tech_bonus"] += 1
            elif k in KEYS:
                tot[k] += v
    tot["focuses"] = len(order)
    tot["days"] = sum(focuses[i].cost * days_per_cost for i in order)
    return tot


def average_run(focuses: dict, days_per_cost: int, runs: int = 40):
    res = [run_totals(focuses, days_per_cost, s) for s in range(runs)]
    keys = set().union(*res)
    return {k: statistics.mean(r.get(k, 0) for r in res) for k in keys}


def per_year(run: dict) -> dict:
    """Skaliert auf 365 Fokustage, damit kurze und lange Bäume vergleichbar sind."""
    d = run.get("days") or 1
    return {k: (v if k in ("days", "focuses") else v * 365 / d) for k, v in run.items()}


SHORT = {"build:industrial_complex": "Zivil", "build:arms_factory": "Waffen", "build:dockyard": "Werft",
         "build:infrastructure": "Infra", "add_extra_state_shared_building_slots": "Slots", "add_research_slot": "Forsch",
         "add_political_power": "PP", "add_stability": "Stab", "add_war_support": "WS", "add_manpower": "MP",
         "army_experience": "ArmyXP", "navy_experience": "NavyXP", "air_experience": "AirXP", "add_command_power": "CP",
         "tech_bonus": "TechB"}


def fmt_run(run: dict) -> str:
    parts = [f"Fokusse {run.get('focuses', 0):.0f} in {run.get('days', 0):.0f} d"]
    for k in KEYS:
        v = run.get(k, 0)
        if not v:
            continue
        if k in ("add_stability", "add_war_support"):
            parts.append(f"{SHORT[k]} {v:+.0%}")
        elif k == "add_manpower":
            parts.append(f"{SHORT[k]} {v / 1000:.0f}k")
        else:
            parts.append(f"{SHORT[k]} {v:.0f}")
    return " · ".join(parts)
