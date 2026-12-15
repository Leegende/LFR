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

## 2. Tooltip-Formatierungsstandard (LFR Vanilla+)
- **Keine `\t`-Tabs & kein Line-1-Trim**: `cg_16b` rendert `\t` mit `0 px`, und HOI4 C++ `TrimLeft()` entfernt führende ASCII-Leerzeichen am Anfang von `$DESC$` (Zeile 1). Deshalb stehen die Einrückungs-Leerzeichen **innerhalb** des Farbtags: Ebene-1-Bullets nutzen `§g   -§! `, Ebene-2-Bullets `§g       -§! ` (Fokus-Voraussetzungen in `replace/LFR_focus_l_english.yml`: `   ` bzw. `      `).
- **Idea-/Law-/Spirit-/Dynamic-Modifier-Boni & Anti-Doppel-Bullet**:
  - Alle Modifier-Display-Keys (`MODIFIER_*`, `MODIFIERS_*`, `modifier_*`, `*_research`, `*_cost_factor`, `*_speed_factor` usw. — **keine** UI-Header/Stat-Labels wie `STABILITY`, `STAT_*`) in `replace/LFR_override_*.yml` beginnen automatisch mit `§g   -§! `.
  - `EFFECT_ADD_*_IDEA*`, `EFFECT_CHANGE_LAW_*`, `EFFECT_ADD_DYMAMIC_MODIFIER*` und `EFFECT_ADD_RELATION_MODIFIER` in `replace/LFR_tooltip_readability_l_english.yml` schließen nach `$DESC$` mit `\n` ab; `EFFECT_SHOW_IDEA_TOOLTIP_DETAILED` lässt das abschließende `\n` weg, damit `LFR_idea_duration_<N>_tt` nahtlos als letzter Bullet anschließt.
  - **Mehrzeilige Idea-Tooltips im Skript (`show_ideas_tooltip`)**: Da HOI4 bei `add_ideas` und `add_timed_idea` die `$DESC$`-Liste inline kommagetrennt rendert, werden sichtbare `add_ideas` / `add_timed_idea` in Fokus-, Decision-, Event-Option-, Scripted-Effect-, Faction-Goal-, Inlay- und Raid-Effekten stets als `show_ideas_tooltip = <idea_id>` (+ `custom_effect_tooltip = LFR_idea_duration_<N>_tt` bei zeitlich begrenzten Ideas) vor `hidden_effect = { ... }` gekapselt (innerhalb von `effect_tooltip = { ... }` ohne `hidden_effect`).
  - Bei `$MODIFIER_*$` / `$modifier_*$` in Variablen- oder Berater-Tooltips **niemals** ein zweites `§g-§! ` voranstellen:
    - Ebene 1 (`add_to_variable`- oder direkte Liste): `"$MODIFIER_MAX_PLANNING$: $RIGHT|+=%1$"`
    - Ebene 2 (unter Berater/National Spirit): `"    $MODIFIER_CONSUMER_GOODS_FACTOR$: §G-4%§!"` (4 Leerzeichen + `§g   -§! ` = 7 Leerzeichen Einrückung)
  - Niemals mit Bullet versehene `$MODIFIER_*$`-Keys mitten im Fließtext oder in UI-Labels einbetten.
- **Standard-Templates**:
  - `Modify`-Header: `"\n£pol_idea_slot Modify §Y<Name>§! by:"`
  - Berater-/General-Freischaltung: `"\n£pol_power §GAvailable§! as §YPolitical Advisor§!:\n§g   -§! £political_advisor_cost_modifier_texticon §Y<Name>§! §g(£pol_power 125)§!\n    $MODIFIER_STABILITY_FACTOR$: §G+8%§!"`
  - Eigene `add_to_variable`-Tooltips ohne `$MODIFIER_*$`: `"§g   -§! £<icon> <Label>: $RIGHT|+=%1$"` (stets mit verifiziertem `: $RIGHT|...$`)
  - Event-Vorschauen (`*_event_tt`): `"§g   -§! £<icon> <Label>: §G+X§!"` (bei Auswahloptionen: `"§g   -§! §Y<Option>§!§g:§! £<icon> §G+X§!"`)
- **Icon-Abstände & Verifikation**:
  - `1` Leerzeichen nach Standard-27px-Icons (`£icon Text`).
  - `2` Leerzeichen **nur** nach 18×18px-Vanilla-Icons (`£trigger_no  `, `£trigger_yes  `), `£*_inline  `, den 4 schmalen Research-Icons (`£electronics_texticon  `, `£excavation_texticon  `, `£synthetic_resources_texticon  `, `£production_category_texticon  `) sowie `£ctrl  ` / `£b  `.
  - Jedes verwendete `£icon` muss in `interface/**/*.gfx` existieren; bei neuen/geänderten Keys immer per Python-Expansion auf `0` doppelte `§g-§!` auf derselben Zeile und `0` `\t` prüfen.

## 3. Schnelle Prüfung & BOM-Fix
- Einzelne Datei oder ganzen `localisation/`-Ordner prüfen (BOM, Header, doppelte Keys, unescaped Quotes, EN↔DE-Parität sofern `localisation/german/` existiert):
  `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation/`
- Fehlenden UTF-8 BOM automatisch reparieren:
  `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation/english/<datei>.yml --fix-bom`
- Auch deutsche Parität hart erzwingen (Exit-Code 1 falls `localisation/german/` fehlt oder Keys fehlen):
  `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation/ --require-de`
