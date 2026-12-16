#!/usr/bin/env python3
"""Konzept-Würfel: erzwingt Variation statt Durchschnitt.

  python roll.py POL                       # 3 deutlich verschiedene Konzept-Würfe
  python roll.py POL --n 5 --seed 7
  python roll.py POL --lock architektur=sanduhr --lock wahl=kaskade
  python roll.py --history                 # was wurde schon gebaut
  python roll.py --record POL:sanduhr,kontingent,oel,matrix,takt,orte,reaktiv --note "Polen v1"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import random
import secrets
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ASSETS = pathlib.Path(__file__).resolve().parents[1] / "assets"
DICE = ASSETS / "dice.json"
LEDGER = ASSETS / "ledger.json"

AXES = ["architektur", "mechanik", "achse", "wahl", "rhythmus", "stil", "twist"]
DISTINCT = ["architektur", "mechanik", "achse", "wahl", "twist"]  # je Wurf-Set paarweise verschieden


def load_json(p: pathlib.Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def weight(option, traits, history_tag, history_recent, rng, wildcard):
    w = float(option.get("gewicht", 1.0))
    if not wildcard:
        if set(option.get("nie", [])) & traits:
            return 0.0
        fit = set(option.get("passt", []))
        if fit:
            w *= 2.2 if fit & traits else 0.35
    oid = option["id"]
    if oid in history_tag:
        w *= 0.05  # fürs selbe Land fast nie wiederholen
    if oid in history_recent:
        w *= 0.3   # kürzlich woanders benutzt
    return w


def pick(options, traits, history_tag, history_recent, banned, rng, wildcard):
    pool = [o for o in options if o["id"] not in banned] or options
    ws = [weight(o, traits, history_tag, history_recent, rng, wildcard) for o in pool]
    if not sum(ws):
        ws = [1.0] * len(pool)
    return rng.choices(pool, weights=ws, k=1)[0]


def history_sets(ledger, tag):
    per_axis_tag = {a: set() for a in AXES}
    per_axis_recent = {a: set() for a in AXES}
    for entry in ledger:
        if entry.get("tag") == tag:
            for a in AXES:
                if entry.get(a):
                    per_axis_tag[a].add(entry[a])
    for entry in ledger[-4:]:
        for a in AXES:
            if entry.get(a):
                per_axis_recent[a].add(entry[a])
    return per_axis_tag, per_axis_recent


def roll(tag, n, seed, locks):
    dice = load_json(DICE, {})
    ledger = load_json(LEDGER, [])
    land = dice["laender"].get(tag, {"rolle": "klein", "merkmale": []})
    traits = set(land["merkmale"]) | {land["rolle"]}
    htag, hrec = history_sets(ledger, tag)
    rng = random.Random(seed)
    used = {a: set() for a in AXES}
    concepts = []
    for i in range(n):
        # ein Konzept pro Set ignoriert Länder-Passung: gegen den Durchschnitt
        wildcard = (i == n - 1 and n >= 3)
        c = {"nr": "ABCDEFGH"[i], "wildcard": wildcard}
        for axis in AXES:
            if axis in locks:
                match = [o for o in dice[axis] if o["id"] == locks[axis]]
                if not match:
                    sys.exit(f"--lock {axis}={locks[axis]} unbekannt. Möglich: {[o['id'] for o in dice[axis]]}")
                c[axis] = match[0]
                continue
            banned = used[axis] if axis in DISTINCT else set()
            c[axis] = pick(dice[axis], traits, htag[axis], hrec[axis], banned, rng, wildcard)
            used[axis].add(c[axis]["id"])
        cons_pool = list(dice["einschraenkung"])
        rng.shuffle(cons_pool)
        c["einschraenkung"] = cons_pool[:2]
        lo, hi = dice["groesse"][land["rolle"]]
        c["fokusse"] = rng.randrange(lo, hi + 1, 2)
        c["ueberraschungen"] = rng.randint(3, 5)
        c["mutex_weichen"] = rng.randint(2, 7) if land["rolle"] != "mikro" else rng.randint(1, 3)
        if any(e["id"] == "wenig_mutex" for e in c["einschraenkung"]):
            c["mutex_weichen"] = min(c["mutex_weichen"], 3)
        c["wurzeln"] = rng.choice([1, 1, 2, 3, 4, 5]) if c["architektur"]["id"] not in ("sanduhr", "tiefenachse", "faecher", "trichter", "triptychon") else 1
        concepts.append(c)
    return land, concepts


def show(tag, seed, land, concepts):
    print(f"# Würfelwurf {tag} · Rolle {land['rolle']} · Seed {seed}")
    print(f"Merkmale: {', '.join(land['merkmale'])}\n")
    for c in concepts:
        print(f"## Konzept {c['nr']}{' (Wildcard: ignoriert Länder-Passung)' if c['wildcard'] else ''}")
        for axis in AXES:
            o = c[axis]
            print(f"- {axis:11} {o['id']:14} **{o['name']}** — {o['kurz']}")
        for e in c["einschraenkung"]:
            print(f"- pflicht     {e['id']:14} {e['kurz']}")
        print(f"- umfang      ≈{c['fokusse']} Fokusse · {c['wurzeln']} Wurzel(n) · ~{c['mutex_weichen']} Weichen · {c['ueberraschungen']} Überraschungen")
        key = ",".join(c[a]["id"] for a in AXES)
        print(f"- record      python roll.py --record {tag}:{key}\n")


def record(spec: str, note: str):
    try:
        tag, rest = spec.split(":", 1)
        ids = rest.split(",")
        assert len(ids) == len(AXES)
    except (ValueError, AssertionError):
        sys.exit(f"Format: TAG:{','.join(AXES)}")
    ledger = load_json(LEDGER, [])
    entry = {"tag": tag.upper(), "datum": dt.date.today().isoformat(), "note": note}
    entry.update(dict(zip(AXES, ids)))
    ledger.append(entry)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(ledger, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Eingetragen: {entry}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tag", nargs="?")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--lock", action="append", default=[], help="achse=id")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--record", help="TAG:architektur,mechanik,achse,wahl,rhythmus,stil,twist")
    ap.add_argument("--note", default="")
    args = ap.parse_args()
    if args.history:
        for e in load_json(LEDGER, []):
            print(" · ".join(f"{k}={v}" for k, v in e.items() if v))
        return
    if args.record:
        record(args.record, args.note)
        return
    if not args.tag:
        ap.error("TAG fehlt (z.B. POL)")
    locks = dict(x.split("=", 1) for x in args.lock)
    seed = args.seed if args.seed is not None else secrets.randbelow(10**6)
    tag = args.tag.upper()
    land, concepts = roll(tag, args.n, seed, locks)
    show(tag, seed, land, concepts)


if __name__ == "__main__":
    main()
