---
name: lfr-focus-and-country
description: >-
  Workflow, Design-Standards und Grid-Validierung für LFR-Länderinhalte
  (Fokusse in common/national_focus/, Decisions, Events, Ideas, BoP, Dynamic Modifiers
  und Charaktere) sowie BFFU/FFU-Balance für die 18-Tag-Europa-Karte. Immer laden,
  bevor Länder-Skripte oder Fokusbäume erstellt oder bearbeitet werden.
---

# LFR Fokusbaum- & Länder-Workflow

> **Neuer Fokusbaum oder großer Ast?** Zuerst Skill [`lfr-focus-generator`](../lfr-focus-generator/SKILL.md) laden; dieser Workflow hier gilt für Änderungen an Bestehendem.

## 1. Vor dem Editieren: Referenz & Sprites laden
1. Prüfe bestehende Länder-Dateien in [references/lfr_countries.md](references/lfr_countries.md), statt `common/` komplett zu durchsuchen.
2. Verifiziere alle neuen/geänderten Fokus- und Idea-Icons vorab:
   `python .agents/scripts/lfr_quick_check.py --find-sprite <query>`
3. Verifiziere unbekannte Country-Modifier vorab:
   `python .agents/scripts/lfr_quick_check.py --check-mod <modifier_name>`

## 2. Design-, Layout- & Balance-Regeln
- **Fokus-Layout**: Asymmetrischer BFFU2/OAK2-Stil (Waben-/Diamant-Ästhetik, Seitenäste). Mindestabstand auf derselben `y`-Zeile: `dx >= 2`. Keine blockierten Mutex-Pfeile oder sich kreuzende Linien.
- **Keine Flavor-Descriptions (`*_desc`)**: Keine `*_desc`-Fließtexte für Fokusse, Decisions, Decision-Categories, Ideas, Concerns, Dynamic Modifiers, Raids oder Special Projects anlegen (bei Vanilla-Fallbacks oder expliziten Skript-`description =`-Keys `""` in `replace/` bzw. Loc setzen). Fokus-Tooltips bleiben über `interface/nationalfocusview.gui` ohne `desc`-Box.
- **Tooltip-Formatierung**: Niemals `\t`-Tabs verwenden; `§g   -§! ` für eigene Bullets (Ebene 2: `§g       -§! ` — Leerzeichen **innerhalb** von `§g` gegen HOI4-Line-1-Trim), bei `$MODIFIER_*$`-Referenzen **kein** zusätzliches `§g-§! ` voranstellen (Ebene 1: `"$MODIFIER_...$: $RIGHT|+=%1$"`, Ebene 2: `"    $MODIFIER_...$: §G+X%§!"`), führendes `\n` vor `Modify §Y...§! by:` und `§GAvailable§! as`, `1` Leerzeichen nach Standard-Icons (`2` nur nach `£trigger_no  `/`£trigger_yes  `/`£*_inline  `). Details und Templates siehe Skill `lfr-localisation`.
- **Events immer zuerst in `completion_reward`**: Sichtbare Event-Aufrufe (`country_event` / `news_event` inkl. direkt zugehörigem `custom_effect_tooltip = *_event_tt` sowie konditionale Event-`if`/`else`-Blöcke) stehen in Fokus-`completion_reward`-Blöcken immer ganz oben an erster Stelle (Ausnahme: unsichtbare `hidden_effect = { news_event = ... }`, die erst nach Karten-/State-Effekten feuern).
- **Tank-Design-Spawn-Ins ohne reguläre Tech-Freischaltung**: Fokus- und Scripted-Effect-Panzer-Spawn-Ins per `create_equipment_variant = { type = <chassis> allow_without_tech = yes modules = { ... } }` spawnen — ohne `set_technology` für reguläre Chassis/Module, damit unerforschte Teile nicht für neue Designs freigeschaltet werden.
- **Wirtschaft & Balance (Reine Europa-Karte)**:
  - Es gibt keine außereuropäischen Ressourcen-Regionen; Gummi kommt primär über Kolonien/Raffinerien.
  - Nennt der Nutzer **BFFU** oder **FFU** als Vorlage, Werte **unskaliert** übernehmen (niemals eigenmächtig auf Vanilla-Maßstab runterrechnen). Referenz-Pfade stehen in `AGENTS.md`.
- **Cross-References schützen**: Bestehende Trigger-/Event-/Focus-IDs (z. B. `GER_totaler_krieg`, `GER_molotov_ribbentrop_pact`, `LFR_on_actions.txt`) niemals still umbenennen.

## 3. Pflicht-Verifikation nach dem Editieren
1. Grid & Referenzen rechnerisch prüfen (löst `relative_position_id`-Ketten auf, prüft Zyklen, Duplikate, fehlende `prerequisite`/`mutually_exclusive`-IDs und `dx < 2`-Überlappungen):
   `python .agents/skills/lfr-focus-and-country/scripts/check_focus_grid.py common/national_focus/<datei>.txt`
2. Syntax & Sprites prüfen:
   `python .agents/scripts/lfr_quick_check.py --files common/national_focus/<datei>.txt --sprites`
3. Lokalisierung in `localisation/english/` (und ggf. `localisation/german/`) synchronisieren und mit `check_loc.py` prüfen.
