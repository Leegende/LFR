#!/usr/bin/env python3
"""Fokusbaum wie im Spiel zeichnen: echte Icons, Titelleisten, Linien, Ausschlüsse.

  python shot.py --mod lfr --tag GER --out ger.png                  # ganzer Baum
  python shot.py --mod bffu --tag GER --out bffu.png --tiles        # zusätzlich Kacheln in lesbarer Größe
  python shot.py --file stage/common/national_focus/X.txt --out x.png [--stage stage]
  python shot.py --mod lfr --tag GER --out c.png --crop 0,0,20,10   # Ausschnitt in Rasterkoordinaten
"""

from __future__ import annotations

import argparse
import functools
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hoi4parse import MODS, VANILLA, get, load_loc, load_trees, parse_file, strip_loc, trees_for_tag, walk  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UNIT_X, UNIT_Y = 96, 130          # focus_spacing aus nationalfocusview.gui
BG = (24, 26, 30, 255)


def sprite_index(roots: list) -> dict:
    """GFX-Name → Texturdatei; spätere Wurzeln überschreiben frühere."""
    index = {}
    chosen = {}  # relativer Pfad → Datei: eine spätere Wurzel ERSETZT gleichnamige Dateien (wie im Spiel)
    for n, root in enumerate(roots):
        base_dir = root / "interface"
        for f in sorted(base_dir.rglob("*.gfx")) if base_dir.is_dir() else []:
            chosen[f.relative_to(base_dir).as_posix().lower()] = (n, f, root)
    for _, f, root in sorted(chosen.values(), key=lambda x: (x[0], str(x[1]))):
        for _, key, _, value, _ in walk(parse_file(str(f))):
            if not (key and key.lower().endswith("spritetype") and isinstance(value, list)):
                continue
            fields = {k.lower(): v for k, _, v, _ in value if k and isinstance(v, str)}
            name, tex = fields.get("name"), fields.get("texturefile")
            if not (name and tex):
                continue
            tex = tex.strip('"').replace("//", "/")
            for base in [root] + roots[::-1]:
                p = base / tex
                if p.is_file():
                    index[name.strip('"')] = p
                    break
    return index


def titlebar_styles(roots: list) -> dict:
    styles = {}
    for root in roots:
        d = root / "common" / "national_focus"
        for f in (sorted(d.glob("*.txt")) if d.is_dir() else []):
            if "style" not in f.read_text(encoding="utf-8-sig", errors="replace")[:4000]:
                continue
            for k, _, v, _ in parse_file(str(f)):
                if k == "style" and isinstance(v, list):
                    name = get(v, "name")
                    styles[name] = {key: get(v, key) for key in ("unavailable", "available", "completed", "current")}
                    if get(v, "default") == "yes":
                        styles[None] = styles[name]
    return styles


class Art:
    def __init__(self, roots: list):
        self.sprites = sprite_index(roots)
        self.styles = titlebar_styles(roots)
        self.missing: set = set()

    @functools.lru_cache(maxsize=4000)
    def image(self, name: str):
        path = self.sprites.get(name)
        if not path:
            self.missing.add(name)
            return None
        try:
            return Image.open(path).convert("RGBA")
        except Exception:  # einzelne DDS-Formate kann Pillow nicht lesen
            self.missing.add(name)
            return None

    state = "unavailable"  # --state: Titelleisten so zeichnen (available/completed zeigen die Astfarben)

    def plate(self, style):
        s = self.styles.get(style) or self.styles.get(None) or {}
        return self.image(s.get(self.state) or "GFX_focus_unavailable") if s else self.image("GFX_focus_unavailable")


def load_font(size: int):
    for p in (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) > 2:
        lines = [lines[0], " ".join(lines[1:])]
    for i, line in enumerate(lines):
        while draw.textlength(line, font=fnt) > width and len(line) > 3:
            line = line[:-2] + "…"
        lines[i] = line
    return lines


def draw_tree(tree, art: Art, names, crop=None) -> Image.Image:
    fs = tree.focuses
    if crop:
        x0, y0, x1, y1 = crop
        fs = {i: f for i, f in fs.items() if x0 <= f.pos[0] <= x1 and y0 <= f.pos[1] <= y1}
    xs = [f.pos[0] for f in fs.values()]
    ys = [f.pos[1] for f in fs.values()]
    ox, oy = min(xs), min(ys)
    pad = 60
    w = (max(xs) - ox) * UNIT_X + 180 + 2 * pad
    h = (max(ys) - oy) * UNIT_Y + 150 + 2 * pad
    img = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(img)

    def origin(f):
        return pad + (f.pos[0] - ox) * UNIT_X, pad + (f.pos[1] - oy) * UNIT_Y

    # Linien zuerst
    for f in fs.values():
        cx, cy = origin(f)
        for grp in f.prereqs:
            for p in grp:
                if p not in fs:
                    continue
                px, py = origin(fs[p])
                start = (px + 87, py + 88)
                end = (cx + 87, cy - 16)
                mid = cy - 30
                pts = [start, (start[0], mid), (end[0], mid), end]
                color = (150, 150, 140, 255) if len(grp) > 1 else (200, 195, 170, 255)
                for a, b in zip(pts, pts[1:]):
                    if len(grp) > 1:  # gestrichelt = ODER
                        length = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
                        for s in range(0, int(length), 14):
                            t0, t1 = s / length, min(1, (s + 8) / length)
                            d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                                    (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color, width=3)
                    else:
                        d.line([a, b], fill=color, width=3)
    done = set()
    for f in fs.values():
        for m in f.mutex:
            if m in fs and (m, f.id) not in done:
                done.add((f.id, m))
                a, b = sorted([origin(f), origin(fs[m])])
                y = a[1] + 30
                d.line([(a[0] + 150, y), (b[0] + 24, b[1] + 30)], fill=(200, 50, 45, 255), width=4)
                mx, my = (a[0] + 150 + b[0] + 24) // 2, (y + b[1] + 30) // 2
                d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(200, 50, 45, 255))
                d.line([(mx - 5, my - 5), (mx + 5, my + 5)], fill=(255, 255, 255, 255), width=3)
                d.line([(mx - 5, my + 5), (mx + 5, my - 5)], fill=(255, 255, 255, 255), width=3)

    title_font = load_font(13)
    for f in fs.values():
        x, y = origin(f)
        plate = art.plate(f.one("text_icon"))
        if plate:
            img.alpha_composite(plate, (x + 87 - plate.width // 2, y + 68 - plate.height // 2))
        else:
            d.rounded_rectangle([x + 10, y + 48, x + 164, y + 90], 6, fill=(60, 60, 66, 255))
        icon = f.one("icon")
        if isinstance(icon, list):  # dynamisches Icon: erste Variante
            icon = next((v for _, k, _, v, _ in walk(icon) if k == "value" and isinstance(v, str)), None)
        pic = art.image(icon) if isinstance(icon, str) else None
        if pic:
            if pic.width > 130 or pic.height > 110:
                pic = pic.copy()
                pic.thumbnail((130, 110))
            img.alpha_composite(pic, (max(0, x + 87 - pic.width // 2), max(0, y + 20 - pic.height // 2)))
        else:
            d.ellipse([x + 60, y - 5, x + 114, y + 45], outline=(230, 80, 80, 255), width=3)
        lines = wrap(d, names(f), title_font, 146)
        ty = y + 68 - len(lines) * 8
        for line in lines:
            tw = d.textlength(line, font=title_font)
            d.text((x + 87 - tw / 2 + 1, ty + 1), line, font=title_font, fill=(0, 0, 0, 255))
            d.text((x + 87 - tw / 2, ty), line, font=title_font, fill=(235, 232, 220, 255))
            ty += 16
    return img


def save_tiles(img: Image.Image, out: pathlib.Path, tile_w=1500, tile_h=950):
    paths = []
    n = 0
    for ty in range(0, img.height, tile_h - 100):
        for tx in range(0, img.width, tile_w - 150):
            box = (tx, ty, min(tx + tile_w, img.width), min(ty + tile_h, img.height))
            tile = img.crop(box)
            if len(tile.getcolors(maxcolors=40) or range(41)) <= 3:  # leere Kachel
                continue
            n += 1
            p = out.with_name(f"{out.stem}_{n:02d}.jpg")
            tile.convert("RGB").save(p, quality=82)
            paths.append(p)
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", choices=list(MODS), default="lfr")
    ap.add_argument("--tag")
    ap.add_argument("--file")
    ap.add_argument("--stage", help="Staging-Ordner (für Loc und neue Sprites)")
    ap.add_argument("--tree", help="Baum-ID, falls ein Land mehrere hat")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=2000, help="Übersicht auf diese Breite verkleinern")
    ap.add_argument("--crop", help="x0,y0,x1,y1 in Rasterkoordinaten")
    ap.add_argument("--tiles", action="store_true", help="zusätzlich Kacheln in Originalgröße (JPEG)")
    ap.add_argument("--state", choices=["unavailable", "available", "completed"], default="unavailable",
                    help="Titelleisten-Zustand (available zeigt die Astfarben)")
    args = ap.parse_args()

    root = MODS[args.mod]["root"]
    roots = [VANILLA] if root == VANILLA else [VANILLA, root]
    if args.stage:
        roots.append(pathlib.Path(args.stage))
    if args.file:
        p = pathlib.Path(args.file)
        p = p if p.is_absolute() else MODS["lfr"]["root"] / p
        trees = load_trees(MODS["lfr"]["root"], only_files=[p])
        if not args.stage and len(p.resolve().parents) > 2:
            stage = p.resolve().parents[2]
            if (stage / "localisation").is_dir():
                roots.append(stage)
    elif args.tag:
        trees = trees_for_tag(load_trees(root), args.tag.upper())
    else:
        ap.error("--tag oder --file angeben")
    if args.tree:
        trees = [t for t in load_trees(root) if t.id == args.tree]
    if not trees:
        sys.exit("Kein Baum gefunden")
    tree = max(trees, key=lambda t: len(t.focuses))

    loc = {}
    for r in roots:
        loc.update(load_loc(r))
    art = Art(roots)
    art.state = args.state

    def names(f):
        return strip_loc(loc.get(f.id, f.id.replace("_", " ")))

    crop = tuple(int(v) for v in args.crop.split(",")) if args.crop else None
    img = draw_tree(tree, art, names, crop)
    out = pathlib.Path(args.out)
    over = img
    if img.width > args.width:
        over = img.resize((args.width, max(1, img.height * args.width // img.width)), Image.LANCZOS)
    over.convert("RGB").save(out, quality=85)
    xs = [f.pos[0] for f in tree.focuses.values()]
    ys = [f.pos[1] for f in tree.focuses.values()]
    print(f"{tree.id}: {len(tree.focuses)} Fokusse · Raster {max(xs) - min(xs)}×{max(ys) - min(ys)} · Bild {img.width}×{img.height} → {out}")
    if args.tiles:
        for p in save_tiles(img, out):
            print(p)
    if art.missing:
        print(f"ohne Textur: {len(art.missing)} z.B. {sorted(art.missing)[:5]}")


if __name__ == "__main__":
    main()
