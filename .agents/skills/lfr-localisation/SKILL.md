---
name: lfr-localisation
description: >-
  Erstellung, Prüfung und Synchronisation von HOI4-Lokalisierungsdateien
  (localisation/**/*.yml) inklusive UTF-8 mit BOM, Escape-Regeln,
  Vanilla-Key-Kollisionen (replace/) und EN/DE-Key-Parität.
---

# LFR Lokalisierungs-Workflow

## 1. Verbindliche Regeln
- **UTF-8 mit BOM (`utf-8-sig`)**: Jede `.yml`-Datei in `localisation/` muss mit `\xef\xbb\xbf` beginnen und als erste Nicht-Kommentar-Zeile `l_english:` bzw. `l_german:` tragen.
- **Keine rohen Keys**: Alle Fokusse, Techs, Decisions, Events, Ideas, Dynamic Modifiers, BoP-Ranges und Tooltips vollständig übersetzen; keine `\"`-Fehler im Text.
- **Vanilla-Kollisionen vermeiden**: Überschreibt ein Key einen Vanilla-Key (z. B. in Overhaul-Dateien), gehört er in `localisation/english/replace/` (bzw. `localisation/german/replace/`).
- **Keine Flavor-Descriptions (`*_desc`)**: Keine Flavor-/Fließtext-`*_desc`-Keys für Decisions, Decision-Categories, Fokusse, Ideas/Spirits/Concerns, Technologien, Dynamic/Static Modifiers, Subunits, Equipment, Raids, Special Projects, Faction Goals/Rules oder Traits anlegen. Eigene Keys weglassen; bei Vanilla-IDs oder expliziten `desc =`/`description =`-Skriptreferenzen auf `""` setzen (`replace/` bei Vanilla-Keys). Nur Events (`.d`), Game-Rule-Optionen und funktionale Effekt-/UI-Tooltips bleiben erhalten.

## 2. Schnelle Prüfung & BOM-Fix
- Einzelne Datei oder ganzen `localisation/`-Ordner prüfen (BOM, Header, doppelte Keys, unescaped Quotes, EN↔DE-Parität sofern `localisation/german/` existiert):
  `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation/`
- Fehlenden UTF-8 BOM automatisch reparieren:
  `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation/english/<datei>.yml --fix-bom`
- Auch deutsche Parität hart erzwingen (Exit-Code 1 falls `localisation/german/` fehlt oder Keys fehlen):
  `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation/ --require-de`
