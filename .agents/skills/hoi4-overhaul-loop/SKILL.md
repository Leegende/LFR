---
name: hoi4-overhaul-loop
description: >-
  Führt die zweistufige LFR-Validierung und das deduplizierte error.log-Triage durch
  (schneller Universal-Check via lfr_quick_check.py + Deep-Check via validate_hoi4.py).
  Immer ausführen, nachdem Fokusse, Technologien, UI-Dateien (.gui/.gfx), Events,
  Decisions, Map-Skripte oder Lokalisierungen geändert wurden.
---

# HOI4 Mod Validierungs- & Reparatur-Loop (LFR Universal)

Nutze diesen zweistufigen Loop nach jeder abgeschlossenen Änderung vor dem Commit.

## Stufe 1: Schneller Ziel-Check (für alle Mod-Domänen)
1. Prüfe ausschließlich deine geänderten Dateien (mit optionalem `--sprites` bei Fokus/UI/Tech/Decision/Idea-Dateien):
   `python .agents/scripts/lfr_quick_check.py --files <pfad1> <pfad2> --sprites`
2. Falls fehlerhaft, direkt beheben und wiederholen bis `Errors: 0` (Exit-Code `0`).

## Stufe 2: Domänen-Spezial-Checks (je nach geänderter Domäne)
- **Fokusse (`common/national_focus/*.txt`)**:
  `python .agents/skills/lfr-focus-and-country/scripts/check_focus_grid.py <pfad_zur_fokus_datei>`
- **Lokalisierung (`localisation/**/*.yml`)**:
  `python .agents/skills/lfr-localisation/scripts/check_loc.py <pfad_oder_ordner>`
- **Karte / Häfen / Flüsse (`map/*`, `history/states/*`)**:
  `python .agents/skills/lfr-map-and-buildings/scripts/check_map_integrity.py --quick`
- **GER / Total-War-Infantry / OKW / Inner Circle**:
  `python scripts/validate_hoi4.py --check-log`

## Stufe 3: Kompaktes `error.log`-Triage (spart Token)
1. NIEMALS `error.log` komplett per `read_file` laden. Stattdessen dedupliziert auswerten:
   `python .agents/scripts/lfr_quick_check.py --error-log --top 20`
2. Optional nach eigenem Tag/System filtern:
   `python .agents/scripts/lfr_quick_check.py --error-log --filter "SOV|ENG|bgfx|building"`
3. Bei `[BGFX-ALERT]` (`bgfx transient vertex buffer exhausted`) die ausgegebene Kachelzahl (`N / 6`) direkt mit `corneredTileSpriteType`-Sprites abgleichen (siehe Skill `lfr-ui-3d-and-gfx`).
4. Alle selbst verursachten Fehler beheben und Stufe 1–3 bis Exit-Code `0` wiederholen.
