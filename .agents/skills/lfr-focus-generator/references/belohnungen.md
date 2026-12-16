# Belohnungen

## Grundsätze
- Die Belohnung **ist** die Geschichte: „Stalowa Wola“ gibt Stahl und Rohre genau dort, nicht +2 Fabriken irgendwo.
- Pro Säule ein Rhythmus: **klein & sofort → konkret → Preis oder Überraschung → einzigartiger Gipfel**.
- Keine Fabrik-Ketten: nach zwei Bau-Fokussen kommt etwas anderes.
- Nachteile sind erlaubt und erwünscht (befristete Ideen, Stabilität, Konsumgüter, PP).
- Zahlen in BFFU/FFU-Vorlagen werden **nicht** herunterskaliert, wenn der Nutzer diese Vorlage nennt (CLAUDE.md).

## Beträge (Median, Referenz vs. LFR-Bestand)

| Belohnung | LFR (Q1/Med/Q3) | BFFU (Q1/Med/Q3) | Hinweis |
|---|---|---|---|
| PP | 30 / 40 / 50 | 50 / 100 / 120 | |
| Stabilität | 5 / 6 / 8 % | −5 / 5 / 10 % | BFFU gibt auch Abzüge |
| Kriegsunterstützung | 5 / 6 / 8 % | 5 / 10 / 10 % | |
| Manpower | 40k / 65k / 120k | 15k / 25k / 50k | |
| Army XP | 30 / 35 / 44 | 20 / 25 / 50 | |
| Command Power | 25 / 30 / 40 | 25 / 35 / 50 | |
| Techbonus (Höhe) | 1 / 1 / 1,5 | 0,5 / 0,75 / 1 | |
| Zivilfabriken je Fokus | 2 / 4 / 4 | 2 / 2 / 4 | |
| Waffenfabriken je Fokus | 2 / 4 / 4 | 2 / 2 / 4 | |
| Bauplätze je Fokus | 3 / 4 / 6 | 2 / 3 / 4 | |

Summen je Fokusjahr: [balance.md](balance.md).

## Konventionen (LFR)
1. **Events stehen zuerst** in `completion_reward`.
2. Sichtbare Ideen: `show_ideas_tooltip = X` + (befristet) `custom_effect_tooltip = LFR_idea_duration_<N>_tt` + `hidden_effect = { add_ideas / add_timed_idea }`. Kurz: `+idea` / `+timed` in der Spec.
3. Bullets in eigenen Tooltips: `§g   -§! ` (nie `\t`).
4. Keine `*_desc` für Fokusse, Ideen, Decisions.
5. Bauen immer mit Bauplatz: `add_extra_state_shared_building_slots` vor `add_building_construction`, `instant_build = yes`.
6. State-Bau bedingt absichern (`if = { limit = { controls_state = X } … } else = { random_owned_controlled_state … }`).

### Bausteine
```
# Ein benannter State, Fallback wenn verloren
if = {
	limit = { controls_state = 516 }
	516 = {
		add_extra_state_shared_building_slots = 2
		add_building_construction = { type = arms_factory level = 2 instant_build = yes }
	}
}
else = {
	random_owned_controlled_state = {
		limit = { free_building_slots = { building = arms_factory size > 1 include_locked = yes } }
		add_extra_state_shared_building_slots = 2
		add_building_construction = { type = arms_factory level = 2 instant_build = yes }
	}
}
```
```
add_tech_bonus = { name = POL_bonus_x bonus = 1.0 uses = 2 category = artillery }    # %loc POL_bonus_x
add_tech_bonus = { name = POL_bonus_y ahead_reduction = 1.0 uses = 1 category = jet_technology }
add_research_slot = 1
add_mastery = { amount = 80 folder = land track = infantry }
add_equipment_to_stockpile = { type = support_equipment_1_equipment amount = 300 producer = POL }
add_resource = { type = steel amount = 12 state = 516 }
build_railway = { level = 2 start_province = 0000 target_province = 0000 }   # echte Provinz-IDs einsetzen
unlock_decision_category_tooltip = POL_cop_category
activate_mission = pol_mission_x
add_opinion_modifier = { target = FRA modifier = pol_french_creditor }
add_ai_strategy = { type = alliance id = "FRA" value = 100 }
```

## Ideenkiste: ungewöhnliche Belohnungen (gegen Durchschnitt)
| Kategorie | Effekt | Beispielidee |
|---|---|---|
| Karte | `build_railway`, `add_building_construction` mit `province` (Bunker, Versorgung, Flak, Dämme, Radar) | „Die Brücke von X“ mit Versorgungsknoten |
| Karte | `set_province_name`, `set_state_name`, `add_victory_points` | Umbenennung nach Aufbauprojekt |
| Karte | `set_capital = { state = X }` | Regierungsverlegung als Exil-Vorbereitung |
| Umbau | `remove_building` + `add_building_construction` | Zivilwerk wird Rüstungswerk (mit Preis) |
| Zerstörung | `damage_building` | Sabotage an sich selbst (verbrannte Erde) |
| Truppen | `create_unit` mit Namen | Eine benannte Brigade mit Geschichte |
| Material | `add_equipment_to_stockpile` (auch negativ) | Verkauf gegen PP; Spende an Verbündete |
| Treibstoff | `add_fuel` | Strategische Reserve |
| Geheimdienst | `add_intel`, `add_operation_token`, `add_collaboration` | Funkabhör-Station, Sleeper-Netz |
| Besatzung | `add_resistance`, `add_compliance` (State) | Partisanen oder Verwaltungsreform |
| Personen | `recruit_character`, `promote_character`, `add_advisor_role`, `add_country_leader_trait` | Aufstieg/Sturz eines Ministers |
| Diplomatie | `give_guarantee`, `give_military_access`, `add_opinion_modifier`, Event an Nachbarn | Grenzabkommen |
| Forschung | `set_technology` (kleine Techs), `add_breakthrough_points` | Geschenkte Lizenz |
| Industrie | `add_mio_funds`, `add_mio_size`, `add_offsite_building`, `add_cic` | Auslandswerk, Lizenzfertigung |
| Ressourcen | `give_resource_rights` | Förderrechte gegen Waffen |
| Ideen | `remove_ideas`, `swap_ideas` | Ein Startmalus wird sichtbar überwunden |
| Missionen | `add_days_mission_timeout` | Zeit kaufen |

Jeder Baum ab 60 Fokussen nutzt mindestens **acht** verschiedene „besondere“ Arten (`lint.py` zählt sie).

## Preise (Trade-offs), die funktionieren
- Stark jetzt, schwach später (Kredit → Rückzahl-Event).
- Ein Bereich leidet (`consumer_goods_factor`, `stability_factor`, `training_time_army_factor`).
- Verärgert jemanden (Opinion, Ideologiedrift, Nachbar-Event).
- Verbraucht eine knappe Ressource (PP, Command Power, Kontingent-Variable).
- Sperrt einen Weg (Flag → anderer Fokus `available` nicht mehr).

## Techboni-Kategorien
armor, cat_light_armor, cat_medium_armor, cat_heavy_armor, cat_amphibious_armor, air_equipment, light_fighter, cas_bomber, cat_heavy_fighter, tactical_bomber, cat_strategic_bomber, jet_technology, air_transport, infantry_weapons, artillery, cat_anti_tank, support_tech, industry, electronics, motorized_equipment, cat_mechanized_equipment, train_tech, armored_car. (Stand prüfen: `common/technology_tags/`.) **Keine Marine** in LFR.

## Häufige Fehler (vom Linter gefunden)
- `infantry_equipment` gibt es nicht → `infantry_weapon_1_equipment`.
- Marine-Icons und viele Vanilla-Goal-Icons fehlen → `icons.py --check`.
- Ideen-`picture` braucht `GFX_idea_<name>`.
- Effekte aus Vorbild-Mods (z.B. eigene Scripted Effects von BFFU) existieren in LFR nicht.
