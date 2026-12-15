# LFR – Projekt- & Git-Regeln

> **Single Source of Truth**: Die verbindlichen Kernregeln, Skill-Routings (`.agents/skills/`) und CLI-/MCP-Werkzeuge (`lfr_quick_check.py`, `lfr-hoi4` MCP, `justfile`, `cwtools_cli`) stehen in [`AGENTS.md`](AGENTS.md). Diese Datei ergänzt Claude-spezifische Projekt- und Detailregeln ohne Regel-Drift.

## Git-Workflow (Immer pushen)
- **Nach jeder abgeschlossenen Änderung** immer direkt committen und nach `origin main` (`https://github.com/Leegende/LFR.git`) pushen – ohne vorher extra nachzufragen.
- Immer eine **kurze, aussagekräftige Commit-Message** verwenden (kein reines `"a"`).
- **Nutzer-Änderungen & Parallel-Sessions respektieren**: Vor jedem Commit und vor dem Überschreiben sensibler Dateien (`map/definition.csv`, `map/terrain.bmp`, `history/`) `git status` / `git diff` prüfen – der Nutzer editiert teils parallel in VS Code. Niemals lokale Änderungen blind überschreiben; nur eigene geänderte Zieldateien stagen/committen und sicherstellen, dass keine temporären Skripte oder unnötigen Dateien mitcommittet werden.
- Falls der Push fehlschlägt (z. B. Authentifizierung, `rejected` / non-fast-forward), **niemals** ein Force-Push (`--force`) ausführen, sondern den Fehler direkt an den Nutzer melden.

## Projekt-Hinweise & Feste Referenz-Pfade
- HOI4 `1.20.*` Total-Conversion-Map-Mod (**LFR**); `descriptor.mod` nutzt vollständige `replace_path`-Isolation.
- **19 Spiel-Tags**: `BUL`, `CAN`, `DMZ`, `ENG`, `FIN`, `FRA`, `GER`, `GRE`, `HUN`, `IRE`, `ITA`, `POL`, `ROM`, `SOV`, `SPD`, `SPR`, `SWE`, `UAC`, `YUG` (+ `D01`–`D20`).
- Aktueller Kartenstand: **17.122+ Provinzen**, **578+ States**, **112 Strategic Regions** (`4096×3072`).
- **Keine Flavor-Descriptions (`*_desc`)**: Keine Flavor-/Fließtext-`*_desc`-Keys für Decisions, Fokusse, Ideas/Concerns/Laws, Techs, Dynamic/Static Modifiers, Subunits, Equipment, Raids, Special Projects, Faction Goals/Rules oder Traits (eigene weglassen; Vanilla-Keys/explizite `desc =`-Referenzen auf `""` setzen). Nur Events (`.d`), Game Rules (`RULE_*_DESC`) und funktionale Tooltips (`*_tt`) bleiben gepflegt.
- **Validierungs-Tools**: `.agents/scripts/lfr_quick_check.py`, `.agents/scripts/lfr_audit_all_tags.py`, `scripts/validate_hoi4.py`, `justfile` (`just changed`, `just audit`, `just loc`, `just map-quick`, `just errors`, `just cwtools`), `.agents/mcp/lfr_mcp_server.py`.
- **Feste Pfade (nicht jedes Mal neu suchen)**:
  - Vanilla HOI4: `C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV`
  - HOI4 Error-Log: `C:\Users\leegende\Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log`
  - Steam Workshop (`C:\Program Files (x86)\Steam\steamapps\workshop\content\394360\`): `3765324616` (BFFU 2), `3819328016` (Total War Mod Patch), `2559317737` (TFB) + `3703391598` (Italian TFB Addon), `3851402598` (Map Immersion Overhaul)
  - Lokale Mods (`E:\Paradox Interactive\Hearts of Iron IV\mod\`): `BFFU-DEV`, `Florian-Friends-United-FFU`, `Leegende-Micro-Mod`
  - Repo-Tools: `tools/sync_terrain_bmp.py` (`Terrain_Sync_Tool.bat`) für pixelperfekten `terrain.bmp`-Sync.

## Karten-, Fluss-, Terrain-, Gebäude- & Ambient-Regeln (Crash- & Bug-Prävention)
- **Aktive Zieldateien statt `*_fixed`-Kopien (gilt für `terrain`, `rivers` und alle Mod-Dateien)**:
  - Die HOI4-Engine lädt ausschließlich die in `map/default.map` bzw. vom Spiel erwarteten Dateinamen (`rivers.bmp`, `terrain.bmp`, `provinces.bmp`, `heightmap.bmp`, `trees.bmp` usw.).
  - **Niemals** reparierte oder neu generierte Dateien unter Namen wie `rivers_fixed.bmp`, `terrain_fixed.bmp`, `*_new` o. Ä. liegen lassen! Änderungen **müssen** immer direkt die aktive Datei (`map/rivers.bmp`, `map/terrain.bmp` etc.) überschreiben, und eventuelle `*_fixed`-Hilfsdateien sind sofort zu entfernen.
  - Vor jedem Commit prüfen, dass keine ungenutzten `*_fixed`/`*_backup`/`*_new`-Dateien im Repo liegen und alle Änderungen in den tatsächlich geladenen Dateien stecken.
- Nach **jeder** Änderung an `map/provinces.bmp`, `map/definition.csv`, `map/buildings.txt` oder `history/states/` **muss** vor dem Commit geprüft werden, dass **0 Fehler** vorliegen:
  - **Koordinaten-Mapping**: `(x, z)` in `map/buildings.txt` mappt auf Pixel `px = int(x)`, `py = height - 1 - int(z)` (bei `4096×3072`: `py = 3071 - int(z)`).
  - **`naval_base_spawn` & `coastal_bunker` (Crash-Ursache Nr. 1)**: `(x, z)` **muss** auf einem **Küsten-Landpixel** der Küstenprovinz liegen (`type == land` in `provinces.bmp` **und** `heightmap.bmp >= 95`) – **niemals** auf Wasser/Meer! Liegt ein Hafen auf Wasser, ignoriert HOI4 ihn (`not over the land`) und **crasht beim Spielstart** (`is setup as coastal but has no port building`). Bei `naval_base_spawn` ist Spalte 7 die angrenzende **Seeprovinz** (4-Nachbar in `provinces.bmp`); bei `coastal_bunker` ist Spalte 7 `0`. **Jede** Küsten-Landprovinz (`coastal = true`) braucht einen gültigen `naval_base_spawn`, `coastal_bunker` und `floating_harbor`.
  - **`floating_harbor`**: `(x, z)` **muss** auf einem angrenzenden **See-Pixel** (`type == sea`, `y = 9.50`) liegen; Spalte 1 = State der Küsten-Landprovinz, Spalte 7 = ID der Küsten-Landprovinz.
  - **Alle anderen Gebäude** (`arms_factory`, `industrial_complex`, `supply_node`, `bunker`, `special_project_facility_spawn`, `air_base`, `radar_station`, `nuclear_reactor_spawn`, `rocket_site_spawn`, `steel_refinery`): `(x, z)` **muss** auf einem Landpixel (`type == land`, `heightmap.bmp >= 95`, niemals auf See/Lake) **und** exakt in dem State liegen, der in Spalte 1 steht. Jede Landprovinz benötigt `supply_node`, `bunker` und `special_project_facility_spawn`.
  - **Coastal-Flags (`map/definition.csv`)**: Für Land- und Seeprovinzen immer exakt per 4-Nachbarschaft aus `map/provinces.bmp` synchron halten.
- **Provinz-Bereinigung**: Niemals automatisch wichtige Städte/VPs (z. B. Berlin) oder gewollte Provinzen löschen – vor jeder Entfernung VP-, Namens- und State-Check durchführen.
- **Flüsse (`map/rivers.bmp`)**: Indizierte 8-Bit-BMP-Palette zwingend exakt beibehalten (sonst `MAP_ERROR: Palette in rivers.bmp is probably not correct`). Flüsse und Stauseen sauber durchverbinden (keine abgebrochenen Enden); an Flussgrenzen keine Mini-Überläufer-Provinzen hinterlassen.
- **Terrain (`map/terrain.bmp`)**: Für Pixel-Sync immer `tools/sync_terrain_bmp.py` nutzen. Terrain-Übergänge kohärent aufbauen (`desert -> hills -> mountains`), niemals zufällig durchmischen.
- **Ambient Objects (`map/ambient_object.txt`)**: `y`-Höhe exakt aus `map/heightmap.bmp` berechnen (sonst schweben Objekte). Keine Ambient Objects oder Gebäude in `impassable`-Regionen/States platzieren. Wetter-Effekte sind beim Nutzer oft deaktiviert → dauerhaft sichtbare Effekte (z. B. Sandstürme, Büsche) als `ambient_object` anlegen.
- **3D-Meshes ohne Bodenplatten**: Niemals Bodenplatten (flache runde/rechteckige Sockel, Beton-/Rasen-/Sandplatten, Straßenstreifen oder Platz-Unterlagen) in 3D-Map-Objekten, Landmarks, Monumenten, Burgen oder Stadtgebäuden erstellen oder belassen – Modelle immer direkt auf dem HOI4-Terrain (`y = 0`) platzieren und bei neuen/importierten `.mesh`-Dateien eventuelle Bodenplatten immer sofort entfernen.

## Tech-Trees, Icons & Wirtschaft (Häufige Korrekturen)
- **Bonus-/Refit-Techs**: Niemals neue Chassis oder Schein-Equipment (`*_name_marker`) anlegen – nur `enable_equipment_modules` + `GFX_<tech>_medium` auf die Modul-Grafik setzen (kleine Icon-Box).
- **Kleine Techs (`force_use_small_tech_layout = yes`)**: Pro Tech-Ordner zwingend GUI `techtree_<ordner>_small_item` und 4 Sprites `GFX_technology_<ordner>_small_<status>_item_bg` definieren (sonst rendert HOI4 den 183×84-Rahmen und alles überlappt).
- **Layout & Optik**: Asymmetrischer BFFU-Stil (kleine Bonus-Techs, Seitenäste, keine Überlappungen). Vor dem Commit Überlappungen **rechnerisch in Python** (Bounding-Boxes) prüfen. GUI- und Lokalisierungs-Änderungen erfordern im Spiel einen Neustart (kein Tech-Hot-Reload).
- **Namen & Texturen**: Echte historische Modellnamen immer für **alle** Länder umsetzen (nicht nur eins), keine Vanilla-Fallback-Grafiken liegen lassen. Für TFB-/Total-War-/BFFU-/FFU-Texturen direkt die oben gelisteten Mod-Pfade nutzen; bei unklaren Zuordnungen kurz beim Nutzer rückfragen.
- **Wirtschaft & Balance (BFFU/FFU-Maßstab)**: Nennt der Nutzer BFFU/FFU als Vorlage, Werte **unskaliert** übernehmen (niemals eigenmächtig auf Vanilla-Maßstab umrechnen). Balance gilt für eine **reine Europa-Partie** (keine Ressourcen in Amerika; Gummi nur aus Kolonien und Raffinerien).

## UI-Flackern (`bgfx`-Puffer)
- Bei flackernden oder fehlenden UI-Buttons zuerst `error.log` auf `bgfx transient vertex buffer exhausted (N vertices ...)` prüfen und `N / 6` mit der Kachelzahl von `corneredTileSpriteType`-Sprites (winzige Mitte, z. B. `GFX_tiled_generic_bg_1`) abgleichen – **nicht** blind Map-Defines deaktivieren.

## Token-Spar-Regeln (Effizienter Workflow)
- **Feste Pfade & Tools direkt nutzen**: Pfade aus „Projekt-Hinweise“ und bestehende Skripte in `tools/` verwenden, statt Laufwerke/Workshop-Ordner neu zu durchsuchen oder Skripte neu zu schreiben.
- **Große Dateien nie komplett lesen**: `map/buildings.txt`, `map/definition.csv`, `interface/countrytechtreeview.gui`, `common/technologies/*.txt` und `error.log` immer gezielt per Suche/Filter oder Python-Ausschnitt auswerten (bei `error.log` nur letzte relevante Fehlerzeilen).
- **Keine riesigen Bilder/Contact-Sheets laden**: Layout-Checks zuerst numerisch in Python (Bounding-Boxes) durchführen. Wenn visuelle Prüfung nötig ist, Bild vorher herunterskalieren (max. 1024 px, JPEG) und nicht mehrfach lesen.
- **Skripte bündeln statt Einzelbefehle**: Analyse, Änderung und 0-Fehler-Validierung in möglichst wenige Python-Skripte bündeln; stdout auf kompakte Zusammenfassungen begrenzen. In Windows PowerShell 5.1 kein `&&`/`||` und keine POSIX-Flags (`grep`, `head -n`, `rm -rf`) verwenden.
- **Kurzes Git-Checking**: `git log -n 5 --oneline` statt voller Logs; unnötige Plan-Updates bei Kleinaufgaben vermeiden.
