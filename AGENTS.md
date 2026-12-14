# Projekt-Regeln: LFR HOI4 Germany Total Overhaul & Total-War Infantry

## Verbindliche Rahmenbedingungen
- **Engine & Isolation**: HOI4 `1.20.*` Total-Conversion-Map-Mod (**LFR**); `descriptor.mod` nutzt vollständige `replace_path`-Isolation (18-Tag-Europa-Karte: `BUL`, `CAN`, `DMZ`, `ENG`, `FIN`, `FRA`, `GER`, `GRE`, `HUN`, `IRE`, `ITA`, `POL`, `ROM`, `SOV`, `SPR`, `SWE`, `UAC`, `YUG`).
- **Sprache & Lokalisierung**: Alle UI-Texte, Fokusse, Techs, Events, Decisions, Missionen, Ideas, Dynamic Modifiers, Balance of Power und Tooltips müssen vollständig sowohl in `localisation/english/` (`l_english:`) als auch in `localisation/german/` (`l_german:`) gepflegt werden (**UTF-8 mit BOM**). Keine rohen Keys im Spiel.
- **KEINE NEUEN GRAFIKEN**: Erstelle niemals neue `.dds`-, `.png`- oder `.tga`-Dateien und keine `spriteType`-Definitionen auf nicht existierende Bildpfade. Verwende ausschließlich verifizierte `spriteType`-Namen aus Vanilla `interface/*.gfx` oder bestehenden LFR-`interface/*.gfx`-Dateien.
- **Keine Abkürzungen / Platzhalter**: Schreibe jede Datei vollständig aus. Verwende niemals `...`, `# TODO` oder verkürzte Auslassungen in HOI4-Skripten.
- **Vanilla- & LFR-Abgleich vor Benutzung**: Jeder Modifikator, jede Subunit (`common/units/*.txt`, z. B. `infantry_battalion`, `motorised`, `mechanised`, `sturmtruppe_battalion`), jede Unit-Category (`common/unit_tags/00_categories.txt`), jeder Terrain-Key (`common/terrain/00_terrain.txt`: `town`, `metropolis`, `urban_terrain`, `forest`, `hills`, `mountain`, `plains`, `jungle`, `marsh`, `desert`, `deep_desert`, `desert_mountain`, `safari`, `safari_desert` + `amphibious`/`river`) und jedes Sprite muss vor Verwendung verifiziert werden. Niemals Modifikatoren oder Vanilla-Namen aus dem Gedächtnis raten, da HOI4 ungültige Modifikatoren in Tech- und Subunit-Blöcken lautlos verwirft.
- **Aktive Zieldateien & keine Restkopien**: Niemals `*_fixed`, `*_backup` oder `*_new` im Repo belassen; Änderungen gehen direkt in die aktiven Dateien.
- **Git- & Parallel-Session-Sicherheit**: Niemals fremde/parallele lokale Änderungen (`LFR_SOV*`, `history/states/*`, `common/buildings/*`, `gfx/*`, `divisiondesignerview.gui` usw.) verändern, stagen oder zurücksetzen. Niemals `git add .` oder `git add -A` ausführen — immer nur explizit selbst geänderte/erstellte Dateien committen und nach `origin main` pushen (niemals `--force`).

## Pfade (Verifiziert)
- **Mod-Root**: `.` (`C:/Users/leegende/Documents/Paradox Interactive/Hearts of Iron IV/mod/LFR`)
- **Vanilla HOI4 Basis**: `C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV`
- **HOI4 Logs**: `C:/Users/leegende/Documents/Paradox Interactive/Hearts of Iron IV/logs/error.log`
- **Referenz-Mods (Workshop / Lokal)**: Siehe `CLAUDE.md` (`3765324616` BFFU 2, `3819328016` Total War Mod Patch, `2559317737` TFB, `BFFU-DEV`, `Florian-Friends-United-FFU`, `Leegende-Micro-Mod`).

## Autonomer Arbeitsmodus
- Arbeite alle Punkte in `TASKS.md` streng der Reihe nach ab.
- Nutze unter Windows PowerShell 5.1 niemals `&&`/`||` oder POSIX-Flags (`grep`, `head -n`, `rm -rf`).
- Beende den Lauf erst, wenn alle Aufgaben in `TASKS.md` abgehakt (`[x]`) sind, `python scripts/validate_hoi4.py --check-log` mit Exit-Code `0` durchläuft und alle bekannten UI-, Tech-, Fokus- und Lokalisierungs-Bugs aus `SPECS/GER_OVERHAUL_SPEC.md` behoben sind.
