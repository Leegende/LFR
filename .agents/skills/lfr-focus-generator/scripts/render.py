#!/usr/bin/env python3
"""Fokusbaum als Bild zeichnen (Vorschau und Referenz-Studium).

  python render.py --file common/national_focus/LFR_focus_POL.txt --out pol.png
  python render.py --mod oak --tag GER --out oak_ger.jpg --max-width 1024
"""

from __future__ import annotations

import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from PIL import Image, ImageDraw, ImageFont

from effects import effects, focus_category
from hoi4parse import MODS, VANILLA, get, load_loc, load_trees, strip_loc, trees_for_tag
from layout import check_layout, edges

COLORS = {
    "politik": (139, 92, 176), "wirtschaft": (64, 135, 72), "forschung": (52, 106, 170), "militaer": (168, 60, 52),
    "diplomatie": (196, 138, 40), "system": (84, 96, 112), "sonstiges": (90, 90, 90),
}


def font(size):
    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, fnt, width, lines=2):
    words, out, cur = text.split(), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if draw.textlength(cand, font=fnt) <= width or not cur:
            cur = cand
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    out = out[:lines]
    for i, ln in enumerate(out):
        while draw.textlength(ln, font=fnt) > width and len(ln) > 3:
            ln = ln[:-2] + "…"
        out[i] = ln
    return out


def render(tree, names, out: pathlib.Path, max_width: int | None = None, unit=(52, 92), title=""):
    fs = tree.focuses
    ux, uy = unit
    xs = [f.pos[0] for f in fs.values()]
    ys = [f.pos[1] for f in fs.values()]
    minx, miny = min(xs), min(ys)
    W = int((max(xs) - minx + 3) * ux)
    H = int((max(ys) - miny + 2) * uy)
    img = Image.new("RGB", (W, H), (24, 26, 30))
    d = ImageDraw.Draw(img)
    fnt, small = font(int(ux * 0.21)), font(int(ux * 0.19))

    def center(f):
        return ((f.pos[0] - minx + 1.5) * ux, (f.pos[1] - miny + 1.0) * uy)

    bw, bh = ux * 1.85, uy * 0.56
    for p, c, is_or in edges(fs):
        px, py = center(fs[p])
        cx, cy = center(fs[c])
        mid = cy - uy * 0.5
        pts = [(px, py + bh / 2), (px, mid), (cx, mid), (cx, cy - bh / 2)]
        col = (150, 150, 120) if is_or else (205, 200, 180)
        for a, b in zip(pts, pts[1:]):
            if is_or:
                n = max(1, int(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 // 8))
                for i in range(0, n, 2):
                    s = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
                    e = (a[0] + (b[0] - a[0]) * min(n, i + 1) / n, a[1] + (b[1] - a[1]) * min(n, i + 1) / n)
                    d.line([s, e], fill=col, width=2)
            else:
                d.line([a, b], fill=col, width=2)
    seen = set()
    for f in fs.values():
        for m in f.mutex:
            if m in fs and (m, f.id) not in seen:
                seen.add((f.id, m))
                a, b = center(f), center(fs[m])
                d.line([a, b], fill=(225, 60, 60), width=2)
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(225, 60, 60))
                d.text((mx, my), "×", font=fnt, fill="white", anchor="mm")
    bad = check_layout(fs)
    bad_ids = {s.split("'")[1] for s in bad["errors"] if "'" in s}
    for f in fs.values():
        x, y = center(f)
        col = COLORS[focus_category(effects(f.reward))]
        box = [x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2]
        d.rounded_rectangle(box, radius=7, fill=col, outline=(255, 70, 70) if f.id in bad_ids else (225, 225, 225), width=3 if f.id in bad_ids else 1)
        label = names(f)
        lines = wrap(d, label, fnt, bw - 8)
        for i, ln in enumerate(lines):
            d.text((x, y - bh * 0.18 + i * (bh * 0.30) - (0 if len(lines) > 1 else -bh * 0.1)), ln, font=fnt, fill="white", anchor="mm")
        d.text((x, y + bh * 0.34), f"{round(f.cost * MODS['lfr']['focus_days'])}", font=small, fill=(230, 230, 190), anchor="mm")
    if title:
        d.text((8, 8), title, font=font(int(ux * 0.34)), fill=(255, 240, 200))
    if max_width and img.width > max_width:
        img = img.resize((max_width, int(img.height * max_width / img.width)), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):
        img.save(out, quality=88)
    else:
        img.save(out)
    return img.size, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", choices=list(MODS), help="Referenz-Mod")
    ap.add_argument("--tag")
    ap.add_argument("--file", help="Fokus-Datei (LFR-relativ oder absolut)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-width", type=int)
    ap.add_argument("--ids", action="store_true", help="Fokus-IDs statt Namen anzeigen")
    ap.add_argument("--days", type=int, help="Tage pro cost (überschreibt die Mod-Einstellung)")
    args = ap.parse_args()
    key = args.mod or "lfr"
    if args.file:
        p = pathlib.Path(args.file)
        if not p.is_absolute():
            p = MODS["lfr"]["root"] / p
        trees = load_trees(MODS["lfr"]["root"], only_files=[p])
        if not trees:
            sys.exit(f"Kein focus_tree in {p}")
        tree = max(trees, key=lambda t: len(t.focuses))
    else:
        trees = trees_for_tag(load_trees(MODS[key]["root"]), args.tag.upper())
        if not trees:
            sys.exit(f"Kein Baum für {args.tag} in {key}")
        tree = trees[0]
    loc = dict(load_loc(VANILLA))
    loc.update(load_loc(MODS[key]["root"]))
    if args.file:  # gestagte Datei: <stage>/common/national_focus/x.txt -> <stage>/localisation
        stage = p.resolve().parents[2]
        if (stage / "localisation").is_dir():
            loc.update(load_loc(stage))

    def names(f):
        if args.ids:
            return f.id.replace("_", " ")
        return strip_loc(loc.get(f.id, f.id.replace("_", " ")))

    days = args.days or MODS[key]["focus_days"]
    MODS["lfr"]["focus_days"] = days
    size, bad = render(tree, names, pathlib.Path(args.out), max_width=args.max_width, title=f"{tree.id} · {len(tree.focuses)} Fokusse")
    print(f"gezeichnet: {args.out} ({size[0]}x{size[1]}) · Fehler {len(bad['errors'])} · Warnungen {len(bad['warnings'])} · Linienkreuzungen {bad['crossings']}")
    for e in bad["errors"][:8]:
        print("  [ERROR]", e)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
