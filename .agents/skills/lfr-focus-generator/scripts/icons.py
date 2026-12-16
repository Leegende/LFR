#!/usr/bin/env python3
"""Fokus-Icons suchen — bevorzugt ungenutzte, damit Bäume nicht gleich aussehen.

  python icons.py rail train railway              # Treffer für Stichworte
  python icons.py --country POL peasant           # zusätzlich Landes-Icons bevorzugen
  python icons.py --check GFX_goal_generic_x ...  # existieren diese Sprites?
"""

from __future__ import annotations

import argparse
import collections
import pathlib
import re
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from hoi4parse import MOD_ROOT, load_trees  # noqa: E402

sys.path.insert(0, str(MOD_ROOT / ".agents" / "scripts"))
from lfr_quick_check import load_sprite_index  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ICON_PREFIX = re.compile(r"^GFX_(goal|focus|event)_|_focus_|^GFX_[a-z]{3}_focus_|^GFX_[A-Z]{3}_", re.I)


def usage() -> collections.Counter:
    used = collections.Counter()
    for t in load_trees(MOD_ROOT):
        for f in t.focuses.values():
            icon = f.one("icon")
            if isinstance(icon, str):
                used[icon] += 1
    return used


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*")
    ap.add_argument("--country", help="Länder-Kürzel, dessen Icons bevorzugt werden")
    ap.add_argument("--check", nargs="+", help="Sprite-Namen prüfen")
    ap.add_argument("--limit", type=int, default=25)
    args = ap.parse_args()
    sprites = load_sprite_index()
    if args.check:
        for name in args.check:
            print(("OK   " if name in sprites else "FEHLT ") + name + (f"  [{sprites[name]}]" if name in sprites else ""))
        sys.exit(0 if all(n in sprites for n in args.check) else 1)
    if not args.words:
        ap.error("Stichworte angeben")
    used = usage()
    words = [w.lower() for w in args.words]
    tag = (args.country or "").lower()
    hits = []
    for name, src in sprites.items():
        if src.startswith("DLC:"):  # build.py deklariert nur Grundspiel-Grafiken
            continue
        low = name.lower()
        if not (low.startswith(("gfx_goal", "gfx_focus")) or "_focus_" in low) or low.endswith("_shine"):
            continue
        if any(x in low for x in ("filter", "profile_picture", "ongoing", "titlebar", "_bg", "idea")) or "profile_pictures" in src or "nationalfocusview" in src:
            continue
        if low.endswith(("_can_start", "_completed", "_current", "_unavailable")):
            continue
        score = sum(1 for w in words if w in low)
        if not score:
            continue
        if tag and (f"_{tag}_" in low or low.startswith(f"gfx_{tag}_")):
            score += 0.5
        hits.append((-score, used.get(name, 0), name, src.split(":")[0]))
    hits.sort()
    if not hits:
        print("Keine Treffer — andere (englische) Stichworte probieren, z.B. industry, army, railway, navy, air, treaty.")
    for neg, n, name, src in hits[: args.limit]:
        print(f"{name:60} benutzt {n}×  [{src}]")
    print(f"({len(hits)} Treffer)")


if __name__ == "__main__":
    main()
