---
trigger: always_on
---
# Clausewitz Engine & LFR UI Validierungsregeln

1. **Klammern & Scopes**: Jede geöffnete `{` muss exakt geschlossen `}` werden. Prüfe sauberes Scoping (`ROOT`, `FROM`, `PREV`, `owner`, `controller`, `THIS`).
2. **Kein leerer Tech-Tooltip (LFR Subunits & Terrains)**:
   - In `common/technologies/*.txt` darf kein Subunit-Block ungültige oder leere Parameter enthalten.
   - Nutze ausschließlich LFR-Subunits aus `common/units/*.txt` (z. B. `infantry_battalion`, `motorised`, `mechanised`, `mountaineer_battalion`, `marine_battalion`, `ranger_battalion`, `shocktrooper_battalion`, `sturmtruppe_battalion`) und Kategorien aus `common/unit_tags/00_categories.txt` (z. B. `category_infantry`, `category_infantry_line`, `category_special_forces`). Verwende **niemals** `infantry = { ... }` oder `motorized = { ... }`.
   - Terrain-Unterblöcke gehören sauber in den Subunit-Block mit LFR-Terrain-Keys aus `common/terrain/00_terrain.txt` (`town`, `metropolis`, `urban_terrain`, `forest`, `hills`, `mountain`, `plains`, `jungle`, `marsh`, `desert`, `deep_desert`, `desert_mountain`, `safari`, `safari_desert`) sowie `amphibious` und `river`. Verwende **niemals** `urban = { ... }`.
   - Armee- und Logistik-Modifikatoren müssen gegen Vanilla `common/technologies/` und `common/modifier_definitions/` verifiziert sein (`supply_consumption_factor`, `attrition`, `winter_attrition_factor`, `heat_attrition_factor`, `truck_attrition_factor`, `dig_in_speed_factor`, `max_dig_in`, `out_of_supply_factor`, `equipment_capture_factor`, `coordination_bonus`, `initiative_factor`, `land_reinforce_rate`, `org_loss_when_moving`, `army_attack_factor`, `army_defence_factor`, `breakthrough_factor`).
3. **Realistische Tech-Jahre**: Setze `start_year` (1936–1944) und `research_cost` (1.0–2.0) so, dass frühe und mittlere Techs niemals mehrjährige Ahead-of-Time-Strafen für ihren vorgesehenen Forschungszeitpunkt erzeugen und Vorgänger-Techs kein späteres `start_year` als ihre Nachfolger haben.
4. **Kollisionsfreies Grid**:
   - Prüfe rechnerisch alle `x`/`y`-Koordinaten in `common/national_focus/LFR_focus_GER.txt` (inklusive aufgelöster `relative_position_id`-Ketten) auf doppelte oder überlappende Positionen (Abstand `< 2` auf derselben `y`-Zeile verboten).
   - Prüfe rechnerisch alle Tech-Positionen in `common/technologies/LFR_tech_infantry.txt` gegen `gridboxtype`, `slotsize`, `format`, `@stripes_left` und `@year_1936..1944` in `interface/countrytechtreeview.gui`, sodass sich weder Tech-Kacheln noch die Jahreszahlen links überlagern.
5. **UI-Bounds & Keine neuen Grafiken**:
   - In `.gui`-Dateien (insbesondere `interface/LFR_GER_okw_scripted_gui.gui` und `interface/LFR_GER_inner_circle_scripted_gui.gui`) müssen `position` und `size` aller Kind-Container, `iconType`-, `buttonType`- und `instantTextBoxType`-Elemente innerhalb des Eltern-Containers bleiben, Widget-Namen eindeutig sein und Textbox-Breiten (`maxWidth`) rechtsbündige Tooltips sauber begrenzen.
   - Jeder `spriteType`/`quadTextureSprite`/`icon`-Name muss in Vanilla `interface/*.gfx` oder bestehenden LFR-`interface/*.gfx` existieren; keine neuen `.dds`/`.png`/`.tga`-Dateien erstellen.
6. **Zweisprachige Lokalisierung & Cross-References**:
   - Alle von uns erstellten/bearbeiteten Keys müssen sowohl in `localisation/english/` (`l_english:`) als auch in `localisation/german/` (`l_german:`) in **UTF-8 mit BOM** vorliegen.
   - Externe Referenzen aus anderen LFR-Dateien (`GER_totaler_krieg`, `GER_molotov_ribbentrop_pact`, `infantry_weapon_1_equipment_technology`, `special_forces_equipment_technology`, `night_vision_1_technology`, `night_vision_2_technology`, `LFR_on_actions.txt`) müssen intakt bleiben.
