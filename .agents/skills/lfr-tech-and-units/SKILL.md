---
name: lfr-tech-and-units
description: >-
  Regeln und LFR-Vokabular für Technologien (common/technologies/), Subunits
  (common/units/), Equipment-Module, Small-Tech-Layouts und länderspezifische
  Modellnamen. Immer laden vor Änderungen an Tech-Trees, Bataillonen oder Ausrüstung.
---

# LFR Tech-Tree & Units Workflow

## 0. TFB-/BFFU-Standard (verbindlich)
- LFR ist ein **TFB-/BFFU-like Mod**. Einheiten-Stats, Combat Widths (Artillery/AT/SPG/TD = `2` [LFR-Override: Artillerie & Anti-Tank generell `2`], Line AA = `1`, Infanterie/Panzer = `2`), `group = artillery` (inkl. mot/SPG/TD), Equipment-Tier-Werte und Terrain-Modifikatoren werden **unskaliert** aus `BFFU-DEV` / `BFFU 2 (3765324616)` übernommen — niemals Vanilla-Defaults verwenden.
- Bei Übernahmen aus BFFU/TFB ausschließlich LFR-Subunit-IDs, LFR-Equipment-Archetypes (`*_archetype`), LFR-Categories (`common/unit_tags/00_categories.txt`) und LFR-Terrains (`dense_urban` → `metropolis`) beibehalten bzw. mappen.

## 1. Verbindliches LFR-Vokabular (verhindert lautlose Engine-Drops)
- **Niemals** Vanilla-Namen raten (`infantry = {`, `motorized = {`, `urban = {` sind in LFR ungültig!).
- Exakte LFR-Subunits, Categories und Terrains stehen in [references/lfr_vocab.md](references/lfr_vocab.md).
- Jeden nicht-trivialen Modifikator vorab prüfen:
  `python .agents/scripts/lfr_quick_check.py --check-mod <term>`

## 2. Small-Techs, Bonus-/Refit-Techs & Layout
- **Small-Techs (`force_use_small_tech_layout = yes`)**: Pro Tech-Ordner zwingend GUI `techtree_<ordner>_small_item` und 4 Sprites `GFX_technology_<ordner>_small_<status>_item_bg` definieren (sonst rendert HOI4 den 183×84-Rahmen mit Überlappung).
- **Bonus-/Refit-Techs**: Niemals neue Chassis oder Schein-Equipment (`*_name_marker`) anlegen — nur `enable_equipment_modules` + `GFX_<tech>_medium` auf Modul-Grafik setzen.
- **Tech-Jahre**: Realistische `start_year` (1936–1944) und `research_cost` (1.0–2.0); Vorgänger nie mit späterem `start_year` als Nachfolger.
- **Kollisionen rechnerisch prüfen**: Positionen (`x`, `y`) vor Commit numerisch gegen `interface/countrytechtreeview.gui` (`gridboxtype`, `slotsize`, `@year_1936..1944`) abgleichen.
- **Historische Modellnamen**: Neue Ausrüstung/Fahrzeuge immer konsistent für **alle** relevanten Länder benennen (keine Vanilla-Fallback-Grafiken belassen).
- **Tank-Design-Spawn-Ins ohne reguläre Tech-Freischaltung**: Fokus-/Event-/Scripted-Effect-Panzer-Spawn-Ins per `create_equipment_variant = { type = <chassis> allow_without_tech = yes modules = { ... } }` spawnen und **niemals** `set_technology` für reguläre Basis-Chassis oder unerforschte Module im Spawn-Effekt mitvergeben (unerforschte Teile dürfen nicht regulär für neue Designs freigeschaltet werden).

## 3. Pflicht-Check
- `python .agents/scripts/lfr_quick_check.py --files common/technologies/<datei>.txt --sprites`
- Bei `LFR_tech_infantry.txt`: zusätzlich `python scripts/validate_hoi4.py --check-log`
