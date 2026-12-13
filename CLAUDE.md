# LFR – Projekt- & Git-Regeln

## Git-Workflow (Immer pushen)
- **Nach jeder abgeschlossenen Änderung** immer direkt committen und nach `origin main` (`https://github.com/Leegende/LFR.git`) pushen – ohne vorher extra nachzufragen.
- Immer eine **kurze, aussagekräftige Commit-Message** verwenden (kein reines `"a"`).
- Vor dem Commit `git status` prüfen und sicherstellen, dass keine temporären Skripte oder unnötigen Dateien mitcommittet werden.
- Falls der Push fehlschlägt (z. B. Authentifizierung, `rejected` / non-fast-forward), **niemals** ein Force-Push (`--force`) ausführen, sondern den Fehler direkt an den Nutzer melden.

## Projekt-Hinweise
- HOI4 `1.20.*` Total-Conversion-Map-Mod (**LFR**).
- `descriptor.mod` nutzt vollständige `replace_path`-Isolation.
- Aktueller Kartenstand: **17.122 Provinzen**, **578 States**, **112 Strategic Regions**.

## Karten- & Gebäude-Regeln (Crash-Prävention)
Nach **jeder** Änderung an `map/provinces.bmp`, `map/definition.csv`, `map/buildings.txt` oder `history/states/` **muss** vor dem Commit geprüft werden, dass **0 Fehler** vorliegen:
- **Koordinaten-Mapping**: `(x, z)` in `map/buildings.txt` mappt auf Pixel `px = int(x)`, `py = height - 1 - int(z)` (bei `4096×3072`: `py = 3071 - int(z)`).
- **`naval_base_spawn` & `coastal_bunker` (Crash-Ursache Nr. 1)**:
  - `(x, z)` **muss** auf einem **Küsten-Landpixel** der Küstenprovinz liegen (`type == land` in `provinces.bmp` **und** `heightmap.bmp >= 95`) – **niemals** auf Wasser/Meer! Liegt ein Hafen auf Wasser, ignoriert HOI4 ihn (`not over the land`) und **crasht beim Spielstart** (`is setup as coastal but has no port building`).
  - Bei `naval_base_spawn` ist Spalte 7 die angrenzende **Seeprovinz** (4-Nachbar in `provinces.bmp`); bei `coastal_bunker` ist Spalte 7 `0`.
  - **Jede** Küsten-Landprovinz (`coastal = true`) braucht einen gültigen `naval_base_spawn`, `coastal_bunker` und `floating_harbor`.
- **`floating_harbor`**: `(x, z)` **muss** auf einem angrenzenden **See-Pixel** (`type == sea`, `y = 9.50`) liegen; Spalte 1 = State der Küsten-Landprovinz, Spalte 7 = ID der Küsten-Landprovinz.
- **Alle anderen Gebäude** (`arms_factory`, `industrial_complex`, `supply_node`, `bunker`, `special_project_facility_spawn`, `air_base`, `radar_station`, `nuclear_reactor_spawn`, `rocket_site_spawn`, `steel_refinery`):
  - `(x, z)` **muss** auf einem Landpixel (`type == land`, `heightmap.bmp >= 95`, niemals auf See/Lake) **und** exakt in dem State liegen, der in Spalte 1 steht.
  - Jede Landprovinz benötigt `supply_node`, `bunker` und `special_project_facility_spawn`.
- **Coastal-Flags (`map/definition.csv`)**: Für Land- und Seeprovinzen immer exakt per 4-Nachbarschaft aus `map/provinces.bmp` synchron halten.
