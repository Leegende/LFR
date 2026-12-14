#!/usr/bin/env python3
"""Synchronisiert map/terrain.bmp pixelgenau mit map/provinces.bmp und map/definition.csv.

Verwendung:
  - Ohne Argumente: Öffnet die grafische Oberfläche (Knopfdruck-Tool).
  - --cli:          Führt die Synchronisierung direkt im Terminal aus.
  - --check:        Prüft nur auf Abweichungen (Dry-Run, keine Dateiänderung).
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image

LAKE_SENTINEL = 254

# Kanonisches Mapping von definition.csv-Terrain-Namen auf terrain.bmp-Palettenindizes
# (abgeleitet aus common/terrain/00_terrain.txt und dem bestehenden terrain.bmp).
# Seen ("lakes") erhalten keinen eigenen Index 14 (texture = 255 deaktiviert Interpolation),
# sondern werden aus dem naechstgelegenen natuerlichen Land-Terrain befuellt.
TERRAIN_TO_INDEX: dict[str, int] = {
    "plains": 0,
    "forest": 1,
    "hills": 2,
    "rock": 2,
    "desert": 7,
    "safari": 8,
    "marsh": 9,
    "mountain": 11,
    "deep_desert": 12,
    "town": 13,
    "urban_terrain": 13,
    "metropolis": 13,
    "lakes": LAKE_SENTINEL,
    "ocean": 15,
    "jungle": 21,
}

INDEX_TO_NAME: dict[int, str] = {
    0: "plains",
    1: "forest",
    2: "hills/rock",
    7: "desert",
    8: "safari",
    9: "marsh",
    11: "mountain",
    12: "deep_desert",
    13: "urban/town/metropolis",
    14: "lakes (legacy)",
    15: "ocean",
    21: "jungle",
}


def fill_lakes_from_nearest_land(expected_terr: np.ndarray) -> np.ndarray:
    """Ersetzt LAKE_SENTINEL-Pixel durch den Index des naechstgelegenen natuerlichen Land-Terrains."""
    lake_mask = expected_terr == LAKE_SENTINEL
    if not np.any(lake_mask):
        return expected_terr

    natural_land = (
        (expected_terr != 13)
        & (expected_terr != 14)
        & (expected_terr != 15)
        & (expected_terr != LAKE_SENTINEL)
        & (expected_terr != 255)
    )
    if not np.any(natural_land):
        return np.where(lake_mask, np.uint8(0), expected_terr)

    try:
        from scipy.ndimage import distance_transform_edt

        iy, ix = distance_transform_edt(
            ~natural_land, return_distances=False, return_indices=True
        )
        filled = expected_terr[iy, ix]
        return np.where(lake_mask, filled, expected_terr)
    except ImportError:
        # Pure-NumPy 4-Nachbar-Dilatation als Fallback ohne SciPy
        filled = np.where(natural_land, expected_terr, np.uint8(255))
        remaining = lake_mask.copy()
        while np.any(remaining):
            prev_remaining = int(np.sum(remaining))
            up = np.pad(filled[:-1, :], ((1, 0), (0, 0)), constant_values=255)
            dn = np.pad(filled[1:, :], ((0, 1), (0, 0)), constant_values=255)
            lt = np.pad(filled[:, :-1], ((0, 0), (1, 0)), constant_values=255)
            rt = np.pad(filled[:, 1:], ((0, 0), (0, 1)), constant_values=255)
            for nb in (up, dn, lt, rt):
                take = (filled == 255) & (nb != 255)
                if np.any(take):
                    filled[take] = nb[take]
            remaining = lake_mask & (filled == 255)
            if int(np.sum(remaining)) == prev_remaining:
                break
        out = np.where(lake_mask, filled, expected_terr)
        return np.where(out == 255, np.uint8(0), out)


def find_mod_root() -> Path:
    """Findet das Mod-Stammverzeichnis (enthält map/definition.csv)."""
    here = Path(__file__).resolve()
    for candidate in (here.parent, here.parent.parent, Path.cwd()):
        if (candidate / "map" / "definition.csv").is_file():
            return candidate
    raise FileNotFoundError(
        "Mod-Stammverzeichnis nicht gefunden (map/definition.csv fehlt)."
    )


def sync_terrain(
    mod_root: Path,
    dry_run: bool = False,
    log: Callable[[str], None] = print,
) -> dict[str, object]:
    """Synchronisiert map/terrain.bmp mit provinces.bmp und definition.csv."""
    t0 = time.perf_counter()
    map_dir = mod_root / "map"
    def_path = map_dir / "definition.csv"
    prov_path = map_dir / "provinces.bmp"
    terr_path = map_dir / "terrain.bmp"

    log(f"Lade {def_path.name} ...")
    lut = np.full(1 << 24, 255, dtype=np.uint8)
    unknown_terrains: Counter[str] = Counter()
    rgb_to_terrain: dict[int, str] = {}

    with def_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f, delimiter=";"):
            if len(row) < 7:
                continue
            r, g, b = int(row[1]), int(row[2]), int(row[3])
            terrain = row[6].strip()
            rgb = (r << 16) | (g << 8) | b
            rgb_to_terrain[rgb] = terrain
            idx = TERRAIN_TO_INDEX.get(terrain)
            if idx is None:
                unknown_terrains[terrain] += 1
            else:
                lut[rgb] = idx

    if unknown_terrains:
        log(f"WARNUNG: Unbekannte Terrain-Typen in definition.csv: {dict(unknown_terrains)}")

    log(f"Lade {prov_path.name} und {terr_path.name} ...")
    with Image.open(prov_path) as prov_img, Image.open(terr_path) as terr_img:
        if prov_img.size != terr_img.size:
            raise ValueError(
                f"Größenfehler: provinces.bmp {prov_img.size} != terrain.bmp {terr_img.size}"
            )
        if terr_img.mode != "P":
            raise ValueError(f"terrain.bmp muss im Paletten-Modus 'P' sein, ist aber '{terr_img.mode}'.")

        palette = terr_img.getpalette()
        if not palette:
            raise ValueError("terrain.bmp besitzt keine Farbpalette.")

        prov_arr = np.asarray(prov_img.convert("RGB"), dtype=np.uint32)
        curr_terr = np.array(terr_img, dtype=np.uint8, copy=True)

    prov_rgb = (prov_arr[:, :, 0] << 16) | (prov_arr[:, :, 1] << 8) | prov_arr[:, :, 2]

    expected_terr = lut[prov_rgb]
    unmapped_mask = expected_terr == 255
    unmapped_count = int(np.sum(unmapped_mask))
    if unmapped_count > 0:
        log(f"WARNUNG: {unmapped_count} Pixel haben keine gültige Zuordnung und behalten ihren alten Wert.")
        expected_terr = np.where(unmapped_mask, curr_terr, expected_terr)

    expected_terr = fill_lakes_from_nearest_land(expected_terr)

    diff_mask = curr_terr != expected_terr
    changed_pixels = int(np.sum(diff_mask))

    # Aufschlüsselung nach altem -> neuem Index
    breakdown: list[tuple[int, int, int]] = []
    if changed_pixels > 0:
        old_vals = curr_terr[diff_mask].astype(np.uint16)
        new_vals = expected_terr[diff_mask].astype(np.uint16)
        pairs = (old_vals << 8) | new_vals
        uniq_pairs, counts = np.unique(pairs, return_counts=True)
        for p_val, cnt in sorted(zip(uniq_pairs.tolist(), counts.tolist()), key=lambda x: -x[1]):
            breakdown.append((p_val >> 8, p_val & 0xFF, cnt))

        log(f"Gefundene Abweichungen: {changed_pixels:,} Pixel")
        for old_i, new_i, cnt in breakdown[:15]:
            old_n = INDEX_TO_NAME.get(old_i, f"idx {old_i}")
            new_n = INDEX_TO_NAME.get(new_i, f"idx {new_i}")
            log(f"  - {old_i:2d} ({old_n}) -> {new_i:2d} ({new_n}): {cnt:,} px")
    else:
        log("Keine Abweichungen gefunden – terrain.bmp ist bereits 100% synchron.")

    if not dry_run and changed_pixels > 0:
        log(f"Speichere {terr_path.name} (8-Bit Indexed BMP mit Original-Palette) ...")
        out_img = Image.fromarray(expected_terr, mode="P")
        out_img.putpalette(palette)
        buf = io.BytesIO()
        out_img.save(buf, format="BMP")
        data = buf.getvalue()
        mode = "r+b" if terr_path.exists() else "wb"
        with terr_path.open(mode) as f:
            f.seek(0)
            f.write(data)
            f.truncate()
        log("Fertig! terrain.bmp erfolgreich aktualisiert.")
    elif dry_run and changed_pixels > 0:
        log("Dry-Run (--check): Keine Änderungen geschrieben.")

    elapsed = time.perf_counter() - t0
    log(f"Dauer: {elapsed:.2f} s")

    return {
        "changed_pixels": changed_pixels,
        "unmapped_pixels": unmapped_count,
        "breakdown": breakdown,
        "elapsed": elapsed,
        "saved": (not dry_run and changed_pixels > 0),
    }


def launch_gui(mod_root: Path) -> None:
    """Startet das Knopfdruck-Tool als Tkinter-Fenster."""
    import tkinter as tk
    from tkinter import scrolledtext

    root = tk.Tk()
    root.title("LFR – terrain.bmp Sync Tool")
    root.geometry("640x430")
    root.minsize(540, 360)
    root.configure(bg="#1e1e2e")

    header = tk.Label(
        root,
        text="LFR Terrain-BMP Synchronizer",
        font=("Segoe UI", 15, "bold"),
        fg="#cdd6f4",
        bg="#1e1e2e",
    )
    header.pack(pady=(14, 4))

    sub = tk.Label(
        root,
        text=f"Mod-Ordner: {mod_root}",
        font=("Segoe UI", 9),
        fg="#a6adc8",
        bg="#1e1e2e",
    )
    sub.pack(pady=(0, 12))

    btn_frame = tk.Frame(root, bg="#1e1e2e")
    btn_frame.pack(pady=(0, 12))

    status_var = tk.StringVar(value="Bereit.")

    log_box = scrolledtext.ScrolledText(
        root,
        wrap=tk.WORD,
        font=("Consolas", 9.5),
        bg="#11111b",
        fg="#cdd6f4",
        insertbackground="#cdd6f4",
        relief=tk.FLAT,
        padx=10,
        pady=8,
    )
    log_box.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 10))
    log_box.configure(state=tk.DISABLED)

    status_lbl = tk.Label(
        root,
        textvariable=status_var,
        font=("Segoe UI", 9, "bold"),
        fg="#89b4fa",
        bg="#1e1e2e",
        anchor="w",
    )
    status_lbl.pack(fill=tk.X, padx=16, pady=(0, 10))

    def append_log(msg: str) -> None:
        def _do() -> None:
            log_box.configure(state=tk.NORMAL)
            log_box.insert(tk.END, msg + "\n")
            log_box.see(tk.END)
            log_box.configure(state=tk.DISABLED)

        root.after(0, _do)

    def set_buttons(enabled: bool) -> None:
        state = tk.NORMAL if enabled else tk.DISABLED
        sync_btn.configure(state=state)
        check_btn.configure(state=state)

    def run_task(dry_run: bool) -> None:
        set_buttons(False)
        log_box.configure(state=tk.NORMAL)
        log_box.delete("1.0", tk.END)
        log_box.configure(state=tk.DISABLED)
        status_var.set("Prüfe terrain.bmp ..." if dry_run else "Synchronisiere terrain.bmp ...")

        def worker() -> None:
            try:
                res = sync_terrain(mod_root, dry_run=dry_run, log=append_log)
                changed = int(res["changed_pixels"])
                if dry_run:
                    msg = (
                        f"Prüfung abgeschlossen: {changed:,} abweichende Pixel."
                        if changed > 0
                        else "Alles synchron (0 Abweichungen)."
                    )
                else:
                    msg = (
                        f"Erfolgreich gespeichert ({changed:,} Pixel aktualisiert)."
                        if changed > 0
                        else "Bereits 100% synchron – nichts zu tun."
                    )
                root.after(0, lambda: status_var.set(msg))
            except Exception as exc:
                append_log(f"FEHLER: {exc}")
                root.after(0, lambda: status_var.set(f"Fehler: {exc}"))
            finally:
                root.after(0, lambda: set_buttons(True))

        threading.Thread(target=worker, daemon=True).start()

    sync_btn = tk.Button(
        btn_frame,
        text="terrain.bmp jetzt synchronisieren",
        command=lambda: run_task(dry_run=False),
        font=("Segoe UI", 11, "bold"),
        bg="#a6e3a1",
        fg="#11111b",
        activebackground="#94e2d5",
        activeforeground="#11111b",
        relief=tk.FLAT,
        padx=18,
        pady=8,
        cursor="hand2",
    )
    sync_btn.pack(side=tk.LEFT, padx=(0, 10))

    check_btn = tk.Button(
        btn_frame,
        text="Nur prüfen",
        command=lambda: run_task(dry_run=True),
        font=("Segoe UI", 10),
        bg="#313244",
        fg="#cdd6f4",
        activebackground="#45475a",
        activeforeground="#cdd6f4",
        relief=tk.FLAT,
        padx=14,
        pady=8,
        cursor="hand2",
    )
    check_btn.pack(side=tk.LEFT)

    root.mainloop()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Synchronisiert map/terrain.bmp mit map/provinces.bmp und map/definition.csv."
    )
    parser.add_argument("--cli", action="store_true", help="Im Terminal ohne GUI ausführen")
    parser.add_argument("--check", action="store_true", help="Nur prüfen, nichts speichern (Dry-Run)")
    args = parser.parse_args()

    mod_root = find_mod_root()

    if args.cli or args.check:
        res = sync_terrain(mod_root, dry_run=args.check)
        if args.check and res["changed_pixels"]:
            return 1
        return 0

    launch_gui(mod_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
