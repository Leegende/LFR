---
name: lfr-map-and-buildings
description: >-
  Crash- und Bug-Prävention für LFR-Karten-, Provinz-, Hafen-, Gebäude-,
  Fluss- und Terrain-Änderungen (map/provinces.bmp, map/definition.csv,
  map/buildings.txt, map/rivers.bmp, map/terrain.bmp, history/states/).
  Immer laden vor jeder Bearbeitung an Karte, Provinzen oder States.
---

# LFR Karten-, Gebäude- & Terrain-Workflow

## 1. Zero-Crash-Regeln (vor jeder Karten-Änderung beachten)
- **Aktive Datei direkt überschreiben**: Niemals `rivers_fixed.bmp`, `terrain_fixed.bmp`, `*_backup` oder `*_new` im Repo belassen.
- **Koordinaten-Mapping**: `(x, z)` in `map/buildings.txt` mappt auf Pixel `px = int(x)`, `py = 3071 - int(z)` (bei `4096×3072`).
- **`naval_base_spawn` & `coastal_bunker` (Crash-Ursache Nr. 1)**:
  - `(x, z)` **muss** auf einem **Küsten-Landpixel** (`type == land` in `provinces.bmp` **und** `heightmap.bmp >= 95`) liegen — **niemals** auf Wasser!
  - Bei `naval_base_spawn` ist Spalte 7 die angrenzende **Seeprovinz** (4-Nachbar); bei `coastal_bunker` ist Spalte 7 `0`.
  - Jede Küsten-Landprovinz (`coastal = true`) braucht `naval_base_spawn`, `coastal_bunker` und `floating_harbor`.
- **`floating_harbor`**: `(x, z)` auf angrenzendem **See-Pixel** (`type == sea`, `y = 9.50`), Spalte 1 = State der Küsten-Landprovinz, Spalte 7 = ID der Küsten-Landprovinz.
- **Alle übrigen Landgebäude**: `arms_factory`, `industrial_complex`, `supply_node`, `bunker`, `special_project_facility_spawn`, `air_base`, `radar_station`, `nuclear_reactor_spawn`, `rocket_site_spawn`, `steel_refinery` müssen auf einem Landpixel (`heightmap >= 95`) **exakt im State aus Spalte 1** liegen.
- **Coastal-Flags (`map/definition.csv`)**: Für Land- und Seeprovinzen exakt per 4-Nachbarschaft aus `provinces.bmp` synchron halten.
- **Provinz-Bereinigung**: Niemals automatisch wichtige Städte/VPs oder gewollte Provinzen löschen — vor jeder Entfernung VP-, Namens- und State-Check durchführen.
- **Flüsse (`map/rivers.bmp`)**: Indizierte 8-Bit-Palette exakt beibehalten; keine abgebrochenen Flussenden; keine Mini-Überläufer-Provinzen an Flussgrenzen.
- **Terrain (`map/terrain.bmp`)**: Pixel-Sync immer über `python tools/sync_terrain_bmp.py` (oder `Terrain_Sync_Tool.bat`); kohärente Übergänge (`desert -> hills -> mountains`).

## 2. Token-effiziente Prüfung (nie große Dateien komplett lesen)
- `map/buildings.txt` (~66k Zeilen) und `map/definition.csv` (~17k Zeilen) **niemals** per `read_file` laden.
- Schneller Basis-Check (Palette, CSV, Dimensionen, Restkopien):
  `python .agents/skills/lfr-map-and-buildings/scripts/check_map_integrity.py --quick`
- Voll-Check (Pixel-für-Pixel 4-Nachbarschaft Coastal-Sync + `buildings.txt` Land/See/Heightmap/State-Prüfung):
  `python .agents/skills/lfr-map-and-buildings/scripts/check_map_integrity.py --full`
- Gezielter State-Check:
  `python .agents/skills/lfr-map-and-buildings/scripts/check_map_integrity.py --full --states 50 51`
