# Mechanik-Katalog

Passend zum Würfel (`roll.py`). Regel: **höchstens eine große Mechanik je Baum** (plus kleine Techniken). Keine Mechanik ist auch gut. Jede Mechanik muss
1. dem Spieler eine Entscheidung geben, die ohne sie nicht da wäre,
2. auf einen Blick lesbar sein,
3. im Baum sichtbar beginnen und enden.

Namensmuster: `<TAG>_…` bzw. `<tag>_…`. Dateien über `%file` in der Spec anlegen. Alle Snippets im Spiel prüfen (Neustart, `error.log`).

---

## A. Sichtbarer Staatswert (meter)
Ein Dynamic Modifier mit Werten aus Variablen. Fokusse, Events, Decisions verschieben ihn; Schwellen schalten Dinge frei.

```
%file common/dynamic_modifiers/LFR_dynamic_modifiers_POL.txt
POL_unity_modifier = {
	icon = GFX_idea_generic_political_support   # Sprite mit icons.py / lfr_quick_check prüfen
	enable = { always = yes }
	stability_factor = POL_unity_stab
	war_support_factor = POL_unity_ws
}

%file common/scripted_effects/LFR_scripted_effects_POL.txt
pol_unity_setup = {
	set_variable = { POL_unity = 40 }
	add_dynamic_modifier = { modifier = POL_unity_modifier }
	pol_unity_update = yes
}
pol_unity_update = {
	clamp_variable = { var = POL_unity min = 0 max = 100 }
	set_variable = { POL_unity_stab = POL_unity }
	multiply_variable = { POL_unity_stab = 0.002 }
	subtract_from_variable = { POL_unity_stab = 0.10 }
	set_variable = { POL_unity_ws = POL_unity_stab }
	force_update_dynamic_modifier = yes
}

%file common/on_actions/LFR_on_actions_POL.txt
on_actions = {
	on_startup = {
		effect = {
			POL = {
				if = {
					limit = { NOT = { has_country_flag = pol_setup_done } }
					set_country_flag = pol_setup_done
					pol_unity_setup = yes
				}
			}
		}
	}
}
```
Im Fokus:
```
add_to_variable = { POL_unity = 8 tooltip = pol_unity_tt }
hidden_effect = { pol_unity_update = yes }
```
`%loc pol_unity_tt | §g   -§! National Unity: $RIGHT|+=0$`
Freischalten: `available = { check_variable = { POL_unity > 60 } }`.
Fallen: Ein Wert, der nur steigt, ist kein Konflikt. Er braucht Quellen **und** Senken.

## B. Machtwaage (bop)
Zwei Lager; Extreme geben starke, aber riskante Zustände.

```
%file common/bop/LFR_POL_bop.txt
POL_power_balance = {
	initial_value = 0.0
	left_side = POL_sanacja_side
	right_side = POL_opposition_side
	decision_category = POL_bop_category
	range = { id = POL_bop_center min = -0.15 max = 0.15 modifier = { stability_factor = 0.03 } on_activate = {} on_deactivate = {} }
	side = {
		id = POL_sanacja_side
		icon = GFX_bop_IRE_dail_side
		range = { id = POL_bop_sanacja_low min = -0.5 max = -0.15 modifier = { political_power_factor = 0.08 } on_activate = {} on_deactivate = {} }
		range = { id = POL_bop_sanacja_high min = -1 max = -0.5 modifier = { political_power_factor = 0.15 stability_factor = -0.08 } on_activate = {} on_deactivate = {} }
	}
	side = {
		id = POL_opposition_side
		icon = GFX_bop_IRE_dail_side
		range = { id = POL_bop_opp_low min = 0.15 max = 0.5 modifier = { conscription_factor = 0.05 } on_activate = {} on_deactivate = {} }
		range = { id = POL_bop_opp_high min = 0.5 max = 1 modifier = { conscription_factor = 0.10 political_power_factor = -0.10 } on_activate = {} on_deactivate = {} }
	}
}
```
Start (Scripted Effect, on_startup wie oben):
```
set_power_balance = { id = POL_power_balance left_side = POL_sanacja_side right_side = POL_opposition_side set_value = -0.20 }
```
Im Fokus: `add_power_balance_value = { id = POL_power_balance value = 0.10 tooltip_side = POL_opposition_side }`
Dazu Kategorie `POL_bop_category` in `common/decisions/categories/` und Loc für alle IDs. Studienbeispiel: `common/bop/LFR_IRE_bop.txt` (beide Seiten positiv, „verzeihend“).
Fallen: Waage ohne Decisions ist Dekoration.

## C. Wachsender Nationalgeist (reformleiter)
Eine Idee, die per `swap_ideas` in Stufen mitwächst. Am Ende schlägt sie um (stark, aber mit Preis).

```
%idea reform_1 | Peasant Army
picture: generic_volunteer_expedition_bonus
modifier:
	conscription_factor = 0.02
	army_org_factor = -0.03

%idea reform_2 | Drilled Peasant Army
picture: generic_volunteer_expedition_bonus
modifier:
	conscription_factor = 0.03
	training_time_army_factor = -0.05
```
Fokus: `swap_ideas = { remove_idea = ~reform_1 add_idea = ~reform_2 }` (vorher `+idea reform_1`).
Fallen: Mehr als eine Leiter pro Baum verwirrt. Jede Stufe ändert spürbar etwas.

## D. Knappe Ersatzwährung (kontingent)
Variable als Vorrat (Devisen, Stahl, Treibstoff). Fokusse füllen, Decisions geben aus, Knappheit erzeugt Wahl.
```
set_variable = { POL_fx = 20 }
add_to_variable = { POL_fx = 15 tooltip = pol_fx_tt }
```
Decision: `custom_cost_trigger = { check_variable = { POL_fx > 24 } }`, `custom_cost_text = pol_fx_cost_25`, im `complete_effect` `add_to_variable = { POL_fx = -25 }`.
Anzeige über einen Dynamic Modifier (Name mit `[?POL_fx|0]` in der Loc) oder `custom_trigger_tooltip`.
Fallen: Wenn man nie ans Limit kommt, ist es nur Buchhaltung.

## E. Fristen-Missionen (missionen)
Ziel mit Zeit, Belohnung **und** echtem Fehlschlag.
```
%file common/decisions/LFR_decisions_POL.txt
POL_readiness_category = {
	pol_mission_westwall = {
		icon = GFX_decision_generic_factory
		allowed = { original_tag = POL }
		available = { custom_trigger_tooltip = { tooltip = pol_westwall_tt 214 = { any_province_building_level = { province = { id = 9999 } building = bunker level > 2 } } } }
		activation = { always = no }
		is_good = no
		days_mission_timeout = 240
		complete_effect = { add_war_support = 0.05 }
		timeout_effect = { add_stability = -0.08 }
	}
}
```
Aktivieren im Fokus: `activate_mission = pol_mission_westwall`. Kategorie in `common/decisions/categories/`.
State-Gebäude prüft man direkt (`214 = { arms_factory > 3 }`), Provinz-Gebäude mit `any_province_building_level` (Provinz-ID einsetzen).
Fallen: Unschaffbare Fristen frustrieren; Belohnung und Strafe müssen klar im Tooltip stehen.

## F. Bauprogramm auf der Karte (bauprogramm)
Der Fokus schaltet Decisions frei, mit denen der Spieler **wählt, wo** gebaut wird.
```
POL_cop_category = {
	pol_build_in_state = {
		icon = GFX_decision_generic_factory
		allowed = { original_tag = POL }
		visible = { has_completed_focus = POL_cop }
		state_target = any_owned_state
		on_map_mode = map_and_decisions_view
		target_trigger = {
			FROM = {
				is_controlled_by = ROOT
				is_core_of = ROOT
				free_building_slots = { building = arms_factory size > 0 include_locked = yes }
			}
		}
		cost = 50
		days_re_enable = 180
		complete_effect = {
			FROM = {
				add_extra_state_shared_building_slots = 1
				add_building_construction = { type = arms_factory level = 1 instant_build = yes }
			}
		}
		ai_will_do = { base = 2 }
	}
}
```
Fallen: Ohne Einschränkung (Kosten, Cooldown, begrenzte Ladungen über Variable) wird es zur Gelddruckmaschine.

## G. Innere Lager mit Gunst (fraktionen)
3–4 Variablen (Armee, Kirche, Bauern, Industrie …). Jeder Fokus hebt eine und senkt eine andere. Bei Extremen: Events (Streik, Putschversuch, Loyalitätsbonus) über `on_weekly_TAG` oder beim Fokusabschluss prüfen.
Anzeige: Dynamic Modifier mit `[?POL_army|0]` je Lager oder Inlay-Fenster.
Fallen: Mehr als vier Werte sind unlesbar.

## H. Konstrukteurs-Wettbewerb (prototypen)
Zwei Fokusse (mutex) oder ein Event „Welcher Entwurf?“: Ergebnis ist eine **Fahrzeug-/Flugzeug-Variante** oder ein MIO-Bonus.
```
create_equipment_variant = { name = "Modell" type = <chassis> allow_without_tech = yes modules = { ... } }
mio:POL_org = { add_mio_funds = 500 }
add_tech_bonus = { name = POL_prototype bonus = 1.0 uses = 1 category = cat_light_armor }
```
Varianten und Module genau aus `common/scripted_effects/LFR_tank_variants_effects.txt` übernehmen; MIO-Organisationen stehen in `common/military_industrial_organization/organizations/`.
Fallen: Variante ohne Sinn (schlechter als Standard) wirkt wie ein Trostpreis.

## I. Befehlspult (befehlspult)
Ein Fokus schaltet eine Kategorie mit 3–4 „Befehlen“ frei; immer nur einer aktiv (`modifier` + `days_remove`, `visible` sperrt die anderen), Cooldown. Studienbeispiel: `LFR_decisions_HUN.txt` (Honvéd-Operationstafel).

## J. Mobilisierungsstufen (mobilstufen)
Fokusse/Decisions schalten Stufen 1–3 frei; jede Stufe `swap_ideas` mit mehr Nutzen **und** mehr Kosten (`consumer_goods_factor`, `stability_factor`). Zurückstufen möglich, aber teuer.

## K. Arsenal und Handel (handel)
Events an andere Länder: „Wir bieten 2000 Gewehre.“ → Annahme/Ablehnung → Material wechselt, Opinion, Devisen.
```
FRA = { country_event = { id = pol_focus.10 days = 3 } }
# Option beim Empfänger:
FROM = { add_equipment_to_stockpile = { type = infantry_weapon_1_equipment amount = -2000 producer = FROM } }
add_equipment_to_stockpile = { type = infantry_weapon_1_equipment amount = 2000 producer = FROM }
```
KI-Antworten mit `ai_chance` je Beziehung gewichten.

## L. Exil und Untergrund (untergrund)
Fokusse mit `available_if_capitulated = yes` und `available = { has_capitulated = yes }`; Freiwillige (`create_unit` bei Verbündeten), Widerstand (`add_resistance`), Rückkehr-Gipfel. Studienbeispiele: Fokusse der BFFU/Horst-Exilzweige (`study.py tree bffu POL`).

## M. Bündnis-Schach (buendnis)
Fokus sendet Angebot, Antwort öffnet oder schließt Zweige über Flags.
```
# Fokus-Belohnung (Events zuerst):
SOV = { country_event = { id = pol_focus.20 days = 2 } }
custom_effect_tooltip = pol_offer_sent_tt
# Antwort-Event beim Empfänger, Option „Annehmen“:
FROM = { set_country_flag = pol_sov_accepted country_event = { id = pol_focus.21 } }
```
Folge-Fokus: `available = { has_country_flag = pol_sov_accepted }`, Ausweichfokus `available = { has_country_flag = pol_sov_refused }`.

## N. Forschungsrennen (forschungsrennen)
Früh: `ahead_reduction`-Bonus mit Kosten; spät: hoher Bonus (`bonus = 1.0`, `uses = 2`). Höchstens eines. Kategorien: `common/technology_tags/` (z.B. armor, cat_light_armor, cat_medium_armor, cat_heavy_armor, light_fighter, cas_bomber, tactical_bomber, cat_strategic_bomber, jet_technology, infantry_weapons, artillery, cat_anti_tank, support_tech, industry, electronics, motorized_equipment, cat_mechanized_equipment, train_tech, armored_car).

## O. Anspruchsleiter (anspruchsleiter)
Forderung → Schiedsspruch/Event beim Besitzer → Übergabe oder Kriegsziel → Integration.
```
add_state_claim = 89
FRA = { country_event = { id = pol_focus.30 days = 1 } }
create_wargoal = { type = take_state_focus target = LIT generator = { 46 } }
add_state_core = 46
```
Jeder Kriegseffekt braucht `will_lead_to_war_with = TAG` im Fokus. Kein historisch absurdes Kriegsziel (LFR-Regel: keine ahistorischen Kriegsziele).

## P. Strecken und Knoten (streckennetz)
```
build_railway = { level = 2 start_province = 9999 target_province = 8888 }
add_building_construction = { type = supply_node level = 1 instant_build = yes province = 1234 }
```
Provinz-IDs aus `history/states/*.txt` (VPs) und `map/`; `if`-Abfrage `controls_state` voranstellen. Im Tooltip Orte nennen.

## Q. Generalstab der Köpfe (stab)
```
recruit_character = POL_person          # muss in common/characters/ existieren
promote_character = POL_person
retire_character = POL_person
```
Charakter-Wahl ändert spätere Fokusse (`available = { has_character = POL_person }` bzw. Flags). Neue Personen nur mit vorhandenen Porträts (LFR: keine neuen Grafiken ohne Auftrag).

## R. Sonderoperationen (operationen)
Fokus schaltet Decisions/Missionen mit Ort und Voraussetzung frei (`state_target`, Spezialkräfte im Zustand, Überlegenheit). Belohnung: Widerstand, Sabotage, Beute. Studienbeispiel: `LFR_decisions_IRE.txt` / `HUN` (Sabotage).

## Techniken (jederzeit, zusätzlich)

### Baum-Umbau (Twist „umbau“)
```
allow = { has_country_flag = pol_war_branch }       # Fokus im neuen Zweig
# irgendwo:
set_country_flag = pol_war_branch
mark_focus_tree_layout_dirty = yes
```
Alternativ `offset = { x = -10 y = 0 trigger = { ... } }` (in `extra:`), um Zweige zu verschieben.

### Bypass mit Ersatz
`bypass` überspringt ohne Belohnung. Wenn der Spieler trotzdem etwas bekommen soll: `available = { OR = { ... } }` und in der Belohnung `if/else`.

### Dynamisches Icon
Statt `icon: X` ein Block; die erste passende Bedingung gewinnt:
```
%focus fahne | Flag or Crown
icon:
	GFX_goal_generic_fortify_city = { has_government = democratic }
	GFX_goal_generic_political_pressure = yes
extra:
	dynamic = yes
```

### Einheiten-Spawn
LFR definiert Vorlagen in Scripted Effects (nicht in OOB-Dateien). Immer: Vorlage anlegen, falls sie fehlt, dann in einem kontrollierten State erzeugen.
```
custom_effect_tooltip = pol_spawn_podhale_tt
hidden_effect = {
	if = {
		limit = { NOT = { has_template = "Podhale Rifle Brigade" } }
		division_template = {
			name = "Podhale Rifle Brigade"
			regiments = {
				mountaineer_battalion = { x = 0 y = 0 }
				mountaineer_battalion = { x = 0 y = 1 }
				mountaineer_battalion = { x = 0 y = 2 }
				pack_artillery_battalion = { x = 1 y = 0 }
			}
			support = { engineers_support = { x = 0 y = 0 } }
		}
	}
	random_owned_controlled_state = {
		prioritize = { 32 }
		create_unit = {
			division = "name = \"1. Podhale Brigade\" division_template = \"Podhale Rifle Brigade\" start_experience_factor = 0.4 start_equipment_factor = 0.8"
			owner = ROOT
		}
	}
}
```
Bataillonsnamen aus `common/units/` übernehmen (LFR hat eigene). Vorbild: `LFR_scripted_effects_BUL.txt`.

### Ausrüstung schenken
`add_equipment_to_stockpile = { type = infantry_weapon_1_equipment amount = 800 producer = POL }`
LFR-Namen: `infantry_weapon_1_equipment`, `artillery_0..3_equipment`, `support_equipment_1_equipment`, `motorised_equipment`, `anti_tank_1..3_equipment`, `anti_air_1_equipment`, `train_1_equipment`. Panzer: `common/units/equipment/tank_chassis_*.txt`.

### Doktrin
`add_mastery = { amount = 80 folder = land track = infantry }` (Ordner `land`, `air`, `special_forces`; kein `naval` — LFR hat keine Marine).

### Ressourcen und Werke
`add_resource = { type = steel amount = 12 state = 516 }` · `add_offsite_building = { type = arms_factory level = 1 }` (Ausland/Lizenz).

### Inlay-Fenster und Scripted GUI
Aufwendig. Nur, wenn der Nutzer es will; Vorlagen: `common/focus_inlay_windows/`, `common/scripted_guis/`, `interface/`. Braucht GUI-Prüfung im Spiel.
