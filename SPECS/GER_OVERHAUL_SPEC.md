# Technische & Design-Spezifikation: LFR GER Total Overhaul & Total-War Infantry

## 0. LFR-Kontext (Verbindliche Basisdaten)
- **Spielversion & Isolation**: HOI4 `1.20.*`, vollständige `replace_path`-Isolation in `descriptor.mod`.
- **18-Tag-Europa-Karte**: `BUL`, `CAN`, `DMZ`, `ENG`, `FIN`, `FRA`, `GER`, `GRE`, `HUN`, `IRE`, `ITA`, `POL`, `ROM`, `SOV`, `SPR`, `SWE`, `UAC`, `YUG`.
  - Österreich, Sudetenland, Böhmen/Mähren, Memel, Benelux und Skandinavien gehören bei Spielstart zu `DMZ` und werden über verifizierte LFR-State-IDs / State-Flags (`SUDETENLAND`, `PRUSSIA`, `SECONDVIENNA`) annektiert.
- **LFR-Subunits (Auswahl Infanterie/Mobile)**: `infantry_battalion`, `light_infantry_battalion`, `motorised`, `mechanised`, `cavalry_battalion`, `mountaineer_battalion`, `marine_battalion`, `ranger_battalion`, `shocktrooper_battalion`, `sturmtruppe_battalion`.
- **LFR-Terrains**: `town`, `metropolis`, `urban_terrain`, `forest`, `hills`, `mountain`, `plains`, `jungle`, `marsh`, `desert`, `deep_desert`, `desert_mountain`, `safari`, `safari_desert`, plus `amphibious` und `river`.
- **Zwingende externe Cross-References**:
  - `history/countries/*.txt` & `common/raids/`: `infantry_weapon_1_equipment_technology`, `special_forces_equipment_technology`
  - `common/special_projects/projects/LFR_GER_projects.txt`: `night_vision_1_technology`, `night_vision_2_technology`
  - `common/ideas/LFR_laws.txt`: `GER_totaler_krieg`
  - `common/national_focus/LFR_focus_SOV.txt`: `GER_molotov_ribbentrop_pact`
  - `common/on_actions/LFR_on_actions.txt`: OKW-/Inner-Circle-Fokusse und Timer-Variablen synchron halten.

## 1. Zwingende Bugfixes am Bestand (ohne neue Grafiken)
1. **UI-Bug `Reform the OKW` (`interface/LFR_GER_okw_scripted_gui.gui` & `common/decisions/categories/LFR_decision_categories_GER.txt`)**:
   - Exakte DDS-Dimensionen prüfen (`GER_gui_hitler_table.dds` 498×277, Button-Sprites 58×86) und Container `GER_quest_scripted_decisions_ui` so bemaßen und positionieren, dass alle 14 Weisung-Buttons (2×7) sauber innerhalb des Hintergrunds ohne Überlappung sitzen und rechtsbündige Tooltips nicht abgeschnitten werden.
2. **UI-Bug Inner Circle (`interface/LFR_GER_inner_circle_scripted_gui.gui`)**:
   - Doppelten Widget-Namen in `ascended_advisor_3_container` (`ascended_advisor_2_trait_box` → `ascended_advisor_3_trait_box`) beheben.
   - `fuhrer_container`, `ascended_advisor_1..3_container` und `advisors_container` horizontal und vertikal streng innerhalb von `ger_inner_circle_ui_window` ausrichten, sodass weder Porträts überlappen noch die untere Beraterleiste nach unten aus dem Container ragt.
3. **Infanterie-Tech-Tree Kollisionen (`common/technologies/LFR_tech_infantry.txt` & `interface/countrytechtreeview.gui`)**:
   - Alle `folder = { position = { x = ... y = ... } }`-Einträge und die zugehörigen `gridboxtype`-Wurzeln in `infantry_folder` koordinatentechnisch entzerren.
   - Sicherstellen, dass alle großen Kacheln (183×84) und kleinen Bonus-Kacheln (`force_use_small_tech_layout = yes`, 72×72) einen Mindestabstand zu benachbarten Kacheln sowie zu `@stripes_left` / `@year_1936..1944` einhalten (0 Pixel-Überlappung).
4. **Leerer `Effect: -> Infantry:`-Block & `start_year`-Bug (`Street Fighting Kit`)**:
   - `street_fighting_kit_technology` mit realistischem `start_year = 1940` und `research_cost = 1.2` anlegen (keine 5,97-Jahre-Ahead-of-Time-Strafe).
   - Im `infantry_battalion`- und `sturmtruppe_battalion`-Block ausschließlich verifizierte LFR-Terrain-Unterblöcke (`urban_terrain`, `town`, `metropolis`) mit gültigen Kampfmodifikatoren setzen, sodass der Tooltip im Spiel voll und klar sichtbar ist.

## 2. Total-War-Infanterie mit systemübergreifenden Modifikatoren (`common/technologies/LFR_tech_infantry.txt`)
Gliederung in vier klar lesbare, im BFFU-Stil (große Kern-Techs + kleine asymmetrische Seitenäste) gestaltete Säulen:
1. **Kernbewaffnung & Feuerkraft (1936–1944)**:
   - Lineare Ausrüstungs-Kette `infantry_weapon_1_equipment_technology` (1936) bis `infantry_weapon_5_equipment_technology` (1944) mit `enable_equipments` für `infantry_weapon_<n>_equipment`.
   - Kleine Feuerkraft-, Panzerabwehr- (inkl. `shaped_charge_technology`), Scharfschützen-, Granatwerfer- und Nachtsicht-Upgrades (`night_vision_1_technology`, `night_vision_2_technology`).
2. **Taktische Doktrin-Spezialisierung (Entscheidungspfad via `xor`)**:
   - Einstieg `headquarter_technology` (1936) → exklusive Spezialisierung:
     - **Stoßtruppen / Sturm-Infanterie**: Angriff, Durchbruch, `coordination_bonus`, `initiative_factor`, Angriffsboni für `infantry_battalion` / `sturmtruppe_battalion` / `shocktrooper_battalion`.
     - **Halte- & Linien-Infanterie**: Verteidigung, `max_dig_in`, `dig_in_speed_factor`, Organisation, reduzierter Org-Verlust in Bewegung (`org_loss_when_moving`) für `infantry_battalion` / `category_infantry_line`.
   - Gemeinsamer Abschluss `general_staff_technology` (1942).
3. **Gelände-, Ortskampf- & Spezialtruppen-Spezialisten**:
   - Einstieg `field_equipment_technology` (1936) + `special_forces_equipment_technology` (1936):
     - `camouflage_uniforms_technology` (1937) → `street_fighting_kit_technology` (1940: `urban_terrain`, `town`, `metropolis`).
     - Dedizierte Terrain-Techs mit LFR-Terrain-Keys: `winter_equipment_technology` (1938), `arctic_equipment_technology` (1940), `desert_equipment_technology` (1939: `desert`, `deep_desert`), `jungle_equipment_technology` (1940: `jungle`, `marsh`), `forest_warfare_technology` (1939: `forest`, `hills`), `river_assault_technology` (1941: `river`, `amphibious`).
     - Spezialtruppen-Ausbau (`marine_battalion`, `mountaineer_battalion`, `ranger_battalion`, `shocktrooper_battalion`).
4. **Tross, Logistik & Motorisierung („Über den Tellerrand“)**:
   - Eigener Funktionsstrang (1937–1943) mit Vanilla-verifizierten Logistik- und Mobilitätsmodifikatoren: `supply_consumption_factor`, `attrition`, `winter_attrition_factor`, `truck_attrition_factor`, `out_of_supply_factor`, `equipment_capture_factor`, `motorised = { maximum_speed = ... }`, `mechanised = { maximum_speed = ... }`.

## 3. Komplettes Deutschland-Overhaul (`GER`) — aus einem Guss ohne Vanilla-Reste
- **Pacing**: Angelehnt an Horstorical Multiplayer, Hearts of Oak, BFFU/FFU und Götterdämmerung (straffe 35- und 70-Tage-Fokusse, klares Danzig-1939- und Barbarossa-1941-Timing, vorgefertigte gebalancte Generäle ohne Grinding-Zwang, echte Trade-offs).
- **Fünf visuell getrennte Hauptsäulen in `common/national_focus/LFR_focus_GER.txt`**:
  1. **Wirtschaft & Vierjahresplan**: Gabelung Göring/MEFO (*Economy of Conquest*, schnelle frühe Fabriken & Synthetik auf Kosten von Konsumgüter- und Eroberungszwängen bis *Autarky Achieved*) vs. Schacht/Todt/Speer (*Konsolidierte Rüstung* bis *Wirtschaftswunder*, ab 1941/42 stabiler). Bindet `GER_totaler_krieg` und echte GER-State-IDs ein.
  2. **Innenpolitik, Inner Circle / OKW & Balance of Power**: Bindet `ger_inner_circle_inlay_window`, OKW-Ernennungen und `common/bop/LFR_GER_bop.txt` (Wehrmacht/OKW vs. Parteiapparat/SS) mit klaren Vor- und Nachteilen ein.
  3. **Heer, Panzerdoktrin, Total-War-Infanterie & MIOs**: Gabelung *Schwerpunkt-Panzerkrieg* (Henschel/Porsche/MAN/Krupp MIOs, Durchschlagskraft, hoher Treibstoffverbrauch) vs. *Breiter Infanterie-Artillerie-Verbund* (Mauser/Rheinmetall/Opel MIOs, Total-War-Infanterieboni, robuste Ostfront-Logistik).
  4. **Luftwaffe, Kriegsmarine & Spezialprojekte**: Gabelung *Reichsluftverteidigung / Jäger* vs. *Operative Luftwaffe / CAS & Bomber* (Messerschmitt/Focke-Wulf/Junkers/Heinkel/Dornier MIOs), *U-Boot-Krieg* vs. *Überwasserflotte*, sowie Anbindung an `common/special_projects/projects/LFR_GER_projects.txt` und `common/raids/`.
  5. **Außenpolitik & Operations-Missionen**: Rheinland → Anschluss & Sudetenland (`DMZ`-State-Transfers) → Erster/Zweiter Wiener Schiedsspruch & Zerschlagung der Rest-Tschechei → `GER_molotov_ribbentrop_pact` → Fall Weiß (`POL`) → Weserübung (`DMZ` Skandinavien) → Fall Gelb (`FRA` + `DMZ` Benelux) → Unternehmen Barbarossa (`SOV`) → Fall Blau / Atlantikwall.
- **Begleitsysteme**: `common/decisions/LFR_decisions_GER.txt` (zeitkritische Operations-Missionen mit Risiko/Belohnung, MEFO-/Autarkie-Decisions, Besatzungspolitik), `events/LFR_events_GER.txt` (historische LARP-Events mit Konsequenzen), vollständige `l_english` + `l_german` Lokalisierung (UTF-8 mit BOM).
