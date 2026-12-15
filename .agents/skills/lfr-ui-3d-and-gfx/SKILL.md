---
name: lfr-ui-3d-and-gfx
description: >-
  Regeln und Diagnose für HOI4 UI (.gui), Sprites (.gfx), bgfx transient vertex buffer
  Fehler, 3D-Meshes (.mesh) und map/ambient_object.txt. Immer laden bei UI-Anpassungen,
  flackernden Buttons, 3D-Map-Objekten oder Sprite-Suchen.
---

# LFR UI-, `bgfx`- & 3D-Workflow

## 1. Sprites & Keine neuen Grafiken
- Erstelle **niemals** neue `.dds`-, `.png`- oder `.tga`-Dateien, außer explizit vom Nutzer beauftragt.
- Suche existierende LFR- oder Vanilla-Sprites direkt mit:
  `python .agents/scripts/lfr_quick_check.py --find-sprite <query>`
- Für TFB-/Total-War-/BFFU-/FFU-Texturen nutze die festen Mod-Pfade aus `AGENTS.md`.

## 2. `.gui`-Bounds & `bgfx`-Puffer-Diagnose
- **Bounds & Namen**: Alle Kind-Container, Buttons, Icons und Textboxen müssen innerhalb des Eltern-Containers bleiben; Widget-Namen müssen eindeutig sein; rechtsbündige Tooltips mit `maxWidth` begrenzen.
- **Flackernde oder fehlende UI-Buttons (`bgfx`-Crash)**:
  1. `error.log` auswerten:
     `python .agents/scripts/lfr_quick_check.py --error-log --filter "bgfx|sprite|gui"`
  2. Meldet `lfr_quick_check.py` `[BGFX-ALERT] max_vertices=N -> K tiles`, prüfe `corneredTileSpriteType`-Sprites mit winzigem Mittelteil (z. B. `GFX_tiled_generic_bg_1`), die auf große Container gestreckt werden (1 Kachel = 6 Vertices) — **nicht** blind Map-Defines deaktivieren!

## 3. 3D-Meshes & `ambient_object.txt`
- **3D-Meshes ohne Bodenplatten**: Niemals flache runde/rechteckige Sockel, Beton-/Rasen-/Sandplatten oder Platz-Unterlagen in Landmarks, Monumenten, Burgen oder Stadtgebäuden erstellen oder belassen — Modelle immer direkt auf `y = 0` setzen; bei importierten `.mesh`-Dateien eventuelle Bodenplatten sofort entfernen.
- **Ambient Objects (`map/ambient_object.txt`)**: `y`-Höhe exakt aus `map/heightmap.bmp` berechnen (sonst schweben Objekte) und **niemals** in `impassable`-States/Regionen platzieren. Dauerhafte Umgebungseffekte (z. B. Sandstürme, Büsche) als `ambient_object` anlegen, da Wetter-Effekte oft deaktiviert sind.

## 4. Validierung
- `python .agents/scripts/lfr_quick_check.py --files <gui_oder_gfx_datei> --sprites`
- Bei `LFR_GER_okw_scripted_gui.gui` / `LFR_GER_inner_circle_scripted_gui.gui` / `countrytechtreeview.gui`: `python scripts/validate_hoi4.py --check-log`
