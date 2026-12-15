# Clausewitz Engine & LFR Validierungsregeln

1. **Syntax & Scopes**: Jede geöffnete `{` muss exakt `}` schließen. Sauberes Scoping (`ROOT`, `FROM`, `PREV`, `THIS`, `owner`, `controller`).
2. **LFR-Vokabular (Pflicht)**:
   - Subunits aus `common/units/*.txt` nutzen (`infantry_battalion`, `motorised`, `mechanised`, `sturmtruppe_battalion` usw.) — **niemals** `infantry = {` oder `motorized = {`.
   - Terrains aus `common/terrain/00_terrain.txt` nutzen (`town`, `metropolis`, `urban_terrain`, `forest`, `hills`, `mountain`, `plains`, `jungle`, `marsh`, `desert`, `deep_desert`, `desert_mountain`, `safari`, `safari_desert`, `amphibious`, `river`) — **niemals** `urban = {`.
   - Modifikatoren und Sprites vor Verwendung über `.agents/scripts/lfr_quick_check.py` verifizieren.
3. **Karten- & Asset-Integrität (Zero-Crash)**:
   - `naval_base_spawn` & `coastal_bunker` zwingend auf Küsten-Landpixel (`type == land` und `heightmap >= 95`), `floating_harbor` auf angrenzenden See-Pixel; Coastal-Flags in `definition.csv` exakt zu `provinces.bmp` synchron.
   - `rivers.bmp` indizierte 8-Bit-Palette exakt bewahren; `terrain.bmp` nur per `tools/sync_terrain_bmp.py` synchronisieren.
   - 3D-Meshes (`gfx/models/`) ohne Bodenplatten (`y = 0`); `ambient_object.txt` auf exakter `heightmap`-Höhe, nie in `impassable`.
   - Aktive Dateien direkt überschreiben — keine `*_fixed`, `*_backup`, `*_new`.
4. **UI & Tech-Grid**:
   - `.gui`-Widgets eindeutig benennen, innerhalb Eltern-Bounds halten, Tooltips mit `maxWidth` begrenzen; bei `bgfx transient vertex buffer exhausted (N vertices)` sofort `N / 6` gegen `corneredTileSpriteType`-Kacheln prüfen.
   - `force_use_small_tech_layout = yes` braucht `techtree_<ordner>_small_item` + 4 `GFX_technology_<ordner>_small_<status>_item_bg`.
5. **Pflicht-Validierung vor Commit**:
   - Immer `python .agents/scripts/lfr_quick_check.py --files <geänderte_dateien>` + `--error-log` (und bei GER/Infantry/OKW zusätzlich `python scripts/validate_hoi4.py --check-log`) mit Exit-Code `0` ausführen.
