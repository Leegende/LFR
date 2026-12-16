#!/usr/bin/env python3
"""Jedem Fokus ein eigenes, passendes Icon zuweisen.

Liste: eine Zeile je Fokus 'id | stichworte'. Die Stichworte werden gegen Sprite-Namen UND gegen die
Titel aller Fokusse gesucht, die das Sprite irgendwo benutzen (Vanilla, LFR, Vorbild-Mods).
Nur Sprites, die LFR wirklich laden kann (Vanilla + Mod), jedes höchstens einmal.

  python iconpick.py liste.txt --country POL --out icons.json [--sheet bogen.jpg]
  python iconpick.py liste.txt --show id1,id2            # Kandidaten einzelner Fokusse
  python iconpick.py --cands "id=stichworte" "id2=..." --country POL --used 01_icons.focus --sheet kand.jpg
  python iconpick.py --apply kand.json id=3 id2=0 --into 01_icons.focus
  python iconpick.py --check 01_icons.focus              # Doppelte und optische Zwillinge
In der Liste: 'id | = GFX_xyz' setzt ein Sprite fest.

Die automatische Wahl ist nur ein Vorschlag: den Bogen IMMER ansehen. Fremde Flaggen, fremde Porträts,
Marine-Motive und Ideologie-Symbole mit --cands/--apply von Hand ersetzen.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hoi4parse import MODS, VANILLA, load_loc, load_trees, strip_loc  # noqa: E402
from shot import Art, load_font, sprite_index  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FORBIDDEN = re.compile(r"(swastika|nazi|_ss_|hitler|goebbels|himmler|holocaust|_ger_|_jap_|_hol_|_usa_|_chi_|_prc_|_ind_)", re.I)
STOP = {"the", "of", "a", "an", "and", "to", "for", "in", "on", "with", "gfx", "focus", "goal", "generic", "new"}


def words(text: str) -> list:
    return [w for w in re.split(r"[^a-zà-ž0-9]+", text.lower()) if len(w) > 2 and w not in STOP]


def picker_art() -> Art:
    """Ladbare Mod-Sprites plus alle Vanilla-Grafiken (der Builder deklariert benutzte Vanilla-Sprites selbst)."""
    art = Art([VANILLA, MODS["lfr"]["root"]])
    art.sprites = {**sprite_index([VANILLA]), **art.sprites}
    return art


def foreign_tags(country: str) -> set:
    tags = set()
    for f in (VANILLA / "common" / "country_tags").glob("*.txt"):
        tags |= {t.lower() for t in re.findall(r"(?m)^\s*([A-Z]{3})\s*=", f.read_text(encoding="utf-8-sig", errors="replace"))}
    return tags - {country.lower()}


def build_catalog(art: Art) -> dict:
    """sprite -> {name: Wörter, titles: Counter}"""
    cat = {}
    for name in art.sprites:
        low = name.lower()
        if not (low.startswith(("gfx_focus", "gfx_goal")) or "_focus_" in low):
            continue
        if low.endswith("_shine") or any(x in low for x in ("filter", "profile", "titlebar", "_bg", "progress", "ongoing", "window", "popup",
                                                             "_can_start", "_completed", "_current", "_unavailable", "highlight", "check")):
            continue
        cat[name] = {"name": set(words(name)), "titles": collections.Counter(), "used_lfr": 0}
    for key, info in MODS.items():
        root = info["root"]
        try:
            trees = load_trees(root)
        except Exception:
            continue
        loc = load_loc(root) if key != "vanilla" else load_loc(VANILLA)
        for t in trees:
            for f in t.focuses.values():
                icon = f.one("icon")
                if isinstance(icon, str) and icon in cat:
                    cat[icon]["titles"].update(set(words(strip_loc(loc.get(f.id, "")))))
                    if key == "lfr":
                        cat[icon]["used_lfr"] += 1
    return cat


def score(entry, name, keys, country, foreign=frozenset()):
    s = 0.0
    for i, k in enumerate(keys):
        weight = 1.0 if i < 3 else 0.6
        if k in entry["name"]:
            s += 4 * weight
        elif any(w.startswith(k) or k.startswith(w) for w in entry["name"] if len(w) > 3):
            s += 2 * weight
        t = entry["titles"].get(k, 0)
        if t:
            s += (2 + min(t, 4) * 0.25) * weight
    if not s:
        return 0.0
    low = name.lower()
    if country and (f"_{country}_" in low or low.startswith(f"gfx_{country}_")):
        s += 2.5
    if foreign & set(low.split("_")):  # Grafik eines anderen Landes: oft mit dessen Flagge oder Personen
        s -= 2.5
    if "goal_generic" in low:
        s -= 0.8
    s -= 0.4 * min(entry["used_lfr"], 3)
    return s


def pick(items, cat, country):
    used, result = set(), {}
    foreign = foreign_tags(country)
    for fid, spec in items:
        if spec.startswith("="):
            name = spec[1:].strip()
            result[fid] = (name, [])
            used.add(name)
    order = []
    for fid, spec in items:
        if spec.startswith("="):
            continue
        keys = words(spec)
        ranked = sorted(((score(e, n, keys, country, foreign), n) for n, e in cat.items() if not FORBIDDEN.search(n)), reverse=True)
        ranked = [(s, n) for s, n in ranked if s > 0][:12]
        order.append((ranked[0][0] if ranked else 0, fid, ranked))
    for _, fid, ranked in sorted(order, key=lambda x: -x[0]):
        choice = next((n for _, n in ranked if n not in used), None)
        if choice:
            used.add(choice)
        result[fid] = (choice, [n for _, n in ranked])
    return result


def sheet(result, art, out: pathlib.Path, cols: int = 12, cell=(104, 96)):
    from PIL import Image, ImageDraw
    ids = list(result)
    rows = (len(ids) + cols - 1) // cols
    img = Image.new("RGB", (cols * cell[0], rows * cell[1]), (30, 32, 36))
    d = ImageDraw.Draw(img)
    font = load_font(10)
    for i, fid in enumerate(ids):
        x, y = (i % cols) * cell[0], (i // cols) * cell[1]
        name = result[fid][0]
        pic = art.image(name) if name else None
        if pic:
            p = pic.copy()
            p.thumbnail((cell[0] - 10, cell[1] - 18))
            img.paste(p, (x + (cell[0] - p.width) // 2, y + 2), p)
        d.text((x + 4, y + cell[1] - 13), fid[:18], font=font, fill=(225, 220, 205))
    img.save(out, quality=85)


def lookalike(art, name):
    from PIL import Image
    pic = art.image(name)
    if pic is None:
        return None
    g = pic.convert("RGBA")
    g = Image.alpha_composite(Image.new("RGBA", g.size, (30, 30, 30, 255)), g).convert("L").resize((16, 16))
    px = list(g.get_flattened_data() if hasattr(g, "get_flattened_data") else g.getdata())
    avg = sum(px) / len(px)
    return tuple(int(v > avg) for v in px)


def read_icons(path: pathlib.Path) -> dict:
    """%icons-Datei ('id = GFX_x') oder JSON {id: sprite}."""
    text = path.read_text(encoding="utf-8")
    if text.lstrip().startswith("{"):
        return json.loads(text)
    return dict(re.findall(r"(?m)^(\w+)\s*=\s*(GFX_[\w\-]+)", text))


def candidates(wanted, art, cat, country, used: set, out: pathlib.Path, per_row: int = 10):
    """Eine Zeile je Fokus mit optisch verschiedenen Kandidaten; Namen nach <out>.json."""
    from PIL import Image, ImageDraw
    foreign, hashes, rows = foreign_tags(country), {}, {}
    taken = [h for h in (lookalike(art, n) for n in used) if h]
    for item in wanted:
        fid, _, spec = item.partition("=")
        keys = words(spec)
        ranked = sorted(((score(e, n, keys, country, foreign), n) for n, e in cat.items() if not FORBIDDEN.search(n)), reverse=True)
        picks, seen = [], []
        for sc, name in ranked:
            if sc <= 0 or len(picks) == per_row:
                break
            if name in used:
                continue
            h = hashes.setdefault(name, lookalike(art, name))
            if h and all(sum(a != b for a, b in zip(h, x)) > 14 for x in seen + taken):
                seen.append(h)
                picks.append(name)
        rows[fid] = picks
    img = Image.new("RGB", (90 + per_row * 118, 108 * len(rows)), (30, 32, 36))
    d = ImageDraw.Draw(img)
    font = load_font(10)
    for r, (fid, names) in enumerate(rows.items()):
        d.text((3, r * 108 + 40), fid[:15], font=font, fill=(255, 215, 110))
        for i, name in enumerate(names):
            x, pic = 90 + i * 118, art.image(name).copy()
            pic.thumbnail((96, 84))
            img.paste(pic, (x + (96 - pic.width) // 2, r * 108 + 4), pic)
            d.text((x + 2, r * 108 + 90), f"{i}", font=font, fill=(225, 220, 205))
        d.line([(0, r * 108 + 106), (img.width, r * 108 + 106)], fill=(70, 72, 76))
    img.save(out, quality=85)
    out.with_suffix(".json").write_text(json.dumps(rows, indent=0), encoding="utf-8")
    print(f"Kandidaten: {out} ({len(rows)} Zeilen), Namen: {out.with_suffix('.json')}")


def apply_choices(cands: pathlib.Path, choices, into: pathlib.Path):
    rows = json.loads(cands.read_text(encoding="utf-8"))
    text = into.read_text(encoding="utf-8")
    for item in choices:
        fid, _, val = item.partition("=")
        name = val if val.startswith("GFX_") else rows[fid][int(val)]
        text, n = re.subn(rf"(?m)^{re.escape(fid)}(\s*)=\s*GFX_[\w\-]+", rf"{fid}\1= {name}", text)
        if not n:
            text = text.rstrip("\n") + f"\n{fid} = {name}\n"
    into.write_text(text, encoding="utf-8", newline="\n")
    dupes = [n for n, c in collections.Counter(read_icons(into).values()).items() if c > 1]
    print(f"{len(choices)} Icons gesetzt; doppelt: {dupes or 'keine'}")


def check(into: pathlib.Path, art):
    """Doppelte Sprites und Bilder, die fast gleich aussehen (auch unter verschiedenen Namen)."""
    icons = read_icons(into)
    dupes = [n for n, c in collections.Counter(icons.values()).items() if c > 1]
    hs = {f: h for f, h in ((f, lookalike(art, n)) for f, n in icons.items()) if h}
    keys = list(hs)
    near = [f"{a}~{b}" for i, a in enumerate(keys) for b in keys[i + 1:] if sum(x != y for x, y in zip(hs[a], hs[b])) <= 8]
    print(f"{len(icons)} Icons · doppelte Namen: {dupes or 'keine'} · ohne Bild: {sorted(set(icons) - set(hs)) or 'keine'}")
    print(f"optisch fast gleich: {' '.join(near) or 'keine'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("list", type=pathlib.Path, nargs="?")
    ap.add_argument("--country", default="")
    ap.add_argument("--out", type=pathlib.Path)
    ap.add_argument("--sheet", type=pathlib.Path)
    ap.add_argument("--show", help="Kandidaten dieser IDs ausgeben")
    ap.add_argument("--cands", nargs="+", help="id=stichworte je Zeile des Kandidaten-Bogens")
    ap.add_argument("--used", type=pathlib.Path, help="bereits vergebene Icons (%%icons-Datei oder JSON)")
    ap.add_argument("--apply", nargs="+", metavar="JSON/ID=NR", help="kand.json, dann id=nummer …")
    ap.add_argument("--into", type=pathlib.Path, help="%%icons-Datei, die --apply ändert")
    ap.add_argument("--check", type=pathlib.Path, help="%%icons-Datei auf Doppelte und Zwillinge prüfen")
    args, extra = ap.parse_known_args()
    if args.check:
        check(args.check, picker_art())
        return
    if args.apply:
        apply_choices(pathlib.Path(args.apply[0]), args.apply[1:] + extra, args.into)
        return
    if args.cands:
        art = picker_art()
        used = set(read_icons(args.used).values()) if args.used else set()
        candidates(args.cands, art, build_catalog(art), args.country.lower(), used, args.sheet)
        return
    items = []
    for line in args.list.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            fid, _, spec = line.partition("|")
            items.append((fid.strip(), spec.strip()))
    art = picker_art()
    cat = build_catalog(art)
    result = pick(items, cat, args.country.lower())
    missing = [f for f, (n, _) in result.items() if not n]
    print(f"{len(items)} Fokusse · {len(cat)} Sprites im Katalog · ohne Treffer: {missing[:20]}")
    if args.show:
        for fid in args.show.split(","):
            print(fid, "->", result[fid][0], "| Kandidaten:", ", ".join(n.replace("GFX_", "") for n in result[fid][1][:8]))
    if args.out:
        args.out.write_text(json.dumps({f: n for f, (n, _) in result.items()}, indent=0), encoding="utf-8")
    if args.sheet:
        sheet({f: result[f] for f, _ in items}, art, args.sheet)
        print(f"Bogen: {args.sheet}")


if __name__ == "__main__":
    main()
