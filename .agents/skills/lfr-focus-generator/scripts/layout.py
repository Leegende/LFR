"""Geometrie-Prüfungen für Fokusbäume (HOI4-Linienführung angenähert).

Linienmodell: vom Eltern-Fokus senkrecht bis knapp über die Kindzeile (cy - 0.5),
dann waagerecht zur Kindspalte, dann senkrecht hinein. Ein Fokus belegt 2 Spalten.
"""

from __future__ import annotations

import collections


def edges(focuses):
    """(parent, child, gruppe_ist_or) für alle internen Voraussetzungen."""
    for f in focuses.values():
        for grp in f.prereqs:
            for p in grp:
                if p in focuses:
                    yield p, f.id, len(grp) > 1


def row_index(focuses):
    rows = collections.defaultdict(list)
    for f in focuses.values():
        rows[f.pos[1]].append(f)
    for r in rows.values():
        r.sort(key=lambda f: f.pos[0])
    return rows


def exclusive(focuses, a, b):
    """True, wenn a und b sich ausschließen (dürfen dann an gleicher Stelle liegen, z.B. allow_branch)."""
    fa, fb = focuses[a], focuses[b]
    return b in fa.mutex or a in fb.mutex


def check_layout(focuses, min_dx: int = 2):
    """Liefert {'errors': [...], 'warnings': [...], 'crossings': n}."""
    errors, warnings = [], []
    rows = row_index(focuses)
    for y, items in sorted(rows.items()):
        for i in range(len(items) - 1):
            a, b = items[i], items[i + 1]
            if b.pos[0] - a.pos[0] < min_dx:
                msg = f"y={y}: '{a.id}' (x={a.pos[0]}) und '{b.id}' (x={b.pos[0]}) überlappen (dx={b.pos[0] - a.pos[0]} < {min_dx})"
                if a.one("allow_branch") is not None or b.one("allow_branch") is not None:
                    warnings.append(msg + " — nur ok, wenn allow_branch nie beide zeigt")
                else:
                    errors.append(msg)
    horiz, vert = [], []
    for p, c, _ in edges(focuses):
        px, py = focuses[p].pos
        cx, cy = focuses[c].pos
        if cy <= py:
            errors.append(f"'{c}' (y={cy}) liegt nicht unter seiner Voraussetzung '{p}' (y={py})")
            continue
        for r in range(py + 1, cy):
            for n in rows.get(r, []):
                if n.id not in (p, c) and abs(n.pos[0] - px) < 1:
                    warnings.append(f"Linie {p} → {c} läuft durch '{n.id}' (x={n.pos[0]}, y={r})")
        ymid = cy - 0.5
        if cx != px:
            horiz.append((ymid, min(px, cx), max(px, cx), p, c))
        vert.append((px, py, ymid, p, c))
    crossings = 0
    for hy, x1, x2, hp, hc in horiz:
        for vx, y1, y2, vp, vc in vert:
            if hp == vp or hc == vc or hp == vc or hc == vp:
                continue
            if x1 < vx < x2 and y1 < hy < y2:
                crossings += 1
    done = set()
    for f in focuses.values():
        for m in f.mutex:
            if m not in focuses or (m, f.id) in done:
                continue
            done.add((f.id, m))
            o = focuses[m]
            if f.id not in o.mutex:
                errors.append(f"mutually_exclusive einseitig: {f.id} nennt {m}, aber nicht umgekehrt")
            if o.pos[1] != f.pos[1]:
                warnings.append(f"Mutex {f.id} / {m} liegt nicht in derselben Reihe (y={f.pos[1]} vs {o.pos[1]})")
                continue
            lo, hi = sorted((f.pos[0], o.pos[0]))
            between = [n.id for n in rows[f.pos[1]] if lo < n.pos[0] < hi and n.id not in f.mutex and n.id not in o.mutex]
            if between:
                warnings.append(f"Mutex-Pfeil {f.id} ↔ {m} ist durch {between[0]} blockiert")
    return {"errors": errors, "warnings": warnings, "crossings": crossings}


def shape_metrics(focuses):
    """Kennzahlen zur Form: Symmetrie, Reihenbelegung, Seitenäste."""
    if not focuses:
        return {}
    xs = [f.pos[0] for f in focuses.values()]
    ys = [f.pos[1] for f in focuses.values()]
    w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    mid = (max(xs) + min(xs)) / 2
    cells = {(f.pos[0], f.pos[1]) for f in focuses.values()}
    mirrored = sum(1 for x, y in cells if (int(2 * mid - x), y) in cells)
    rows = row_index(focuses)
    per_row = [len(rows[y]) for y in sorted(rows)]
    children = collections.Counter(p for p, _, _ in edges(focuses))
    fan = [n for n in children.values()]
    return {
        "width": w, "height": h, "symmetry": mirrored / len(cells),
        "max_row": max(per_row), "avg_row": sum(per_row) / len(per_row),
        "branch_points": sum(1 for n in fan if n >= 2), "linear_share": sum(1 for n in fan if n == 1) / max(1, len(fan)),
        "max_fanout": max(fan) if fan else 0,
    }
