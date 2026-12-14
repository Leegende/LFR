---
name: hoi4-overhaul-loop
description: >-
  Führt die vollständige zweistufige Validierung für LFR HOI4-Mods durch
  (statischer Python-Check gegen Vanilla-HOI4-Dateien + Auswertung der HOI4 error.log).
  Immer nutzen, nachdem Fokusse, Technologien, UI-Dateien (.gui) oder Lokalisierungen geändert wurden.
---

# HOI4 Mod Validierungs- & Reparatur-Loop

Führe nach jedem abgeschlossenen Modul (UI-Fixes, Infanterie-Tech-Tree, BoP/Modifiers/Charaktere, Fokusbaum, Events/Decisions, Lokalisierung) folgende Schritte ohne Unterbrechung aus:

## Schritt 1: Validator-Skript prüfen (`scripts/validate_hoi4.py`)
Stelle sicher, dass `scripts/validate_hoi4.py` existiert (Aufruf mit `--help` für Optionen) und folgende Prüfungen gegen das in `AGENTS.md` definierte Vanilla-HOI4-Verzeichnis sowie die LFR-Basisdateien durchführt:
1. **Syntax & Klammern**: Balance aller `{` und `}` in sämtlichen geprüften `.txt`-, `.gui`- und `.gfx`-Dateien.
2. **Sprite- & Textur-Existenz**: Extrahiere alle `spriteType`-Namen aus Vanilla `interface/*.gfx` und dem Mod. Melde jeden `icon`-, `quadTextureSprite`- oder `spriteType`-Verweis, der nicht existiert, sowie jede neu hinzugefügte `.dds`/`.png`/`.tga`-Datei.
3. **Modifikator-, Subunit- & Terrain-Abgleich**: Extrahiere gültige Modifikator-, Subunit- und Terrain-Namen aus Vanilla (`common/technologies/`, `common/ideas/`, `common/modifiers/`, `common/modifier_definitions/`, `common/country_leader/`) und LFR (`common/units/`, `common/unit_tags/`, `common/terrain/00_terrain.txt`, `common/modifier_definitions/`). Melde jeden unbekannten Modifikator, jedes leere Subunit-Block-Objekt und jeden falschen Subunit-/Terrain-Key.
4. **Koordinaten-Kollisionen**: Prüfe alle Fokus-Positionen in `LFR_focus_GER.txt` (aufgelöste `relative_position_id`) auf Überlappungen sowie alle Tech-Positionen in `LFR_tech_infantry.txt` auf doppelte Slots, Kachel-Überlappungen und Kollisionen mit Jahres-Labels in `interface/countrytechtreeview.gui`.
5. **GUI-Bounds**: Prüfe `LFR_GER_okw_scripted_gui.gui` und `LFR_GER_inner_circle_scripted_gui.gui` auf eindeutige Widget-Namen und Container-Grenzen.
6. **Lokalisierung & Cross-References**: Prüfe, ob jeder GER-Fokus, jede Infanterie-Tech, jede Decision, jedes Event, jede Idea, jeder Dynamic Modifier und jeder BoP-Range in sowohl `l_english` als auch `l_german` (UTF-8 mit BOM) übersetzt ist und externe Referenzen erhalten bleiben.

## Schritt 2: Statische Korrekturschleife
Starte `python scripts/validate_hoi4.py`. Solange Fehler oder Warnungen auftreten, behebe diese sofort in den Mod-Dateien und wiederhole den Aufruf bis Exit-Code `0`.

## Schritt 3: Laufzeit- & error.log-Prüfung
Starte `python scripts/validate_hoi4.py --check-log`, um die aktuelle `error.log` aus `C:/Users/leegende/Documents/Paradox Interactive/Hearts of Iron IV/logs/error.log` auf GER-, Infanterie-, Tech-, UI-, Modifier- und Lokalisierungsfehler auszuwerten (vorbestehende fremde SOV-/Map-Meldungen getrennt ausweisen). Behebe jeden GER-/Infanterie-/UI-relevanten Log-Eintrag und wiederhole Schritt 2 und 3 bis zur Fehlerfreiheit.
