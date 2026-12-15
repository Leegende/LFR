# LFR Agency Content Pack – Schlanker BFFU-MP-Rahmen (Design)

## 1. Intent & Why

LFR currently has the La Résistance Intelligence Agency system fully disabled via defines (`AGENCY_CREATION_DAYS = 9999`, `AGENCY_CREATION_FACTORIES = 9999`, `CRYPTOLOGY_MAP_ICON_DISTANCE_CUTOFF = 0`), zeroed out in `common/modifiers/00_static_modifiers.txt`, and emptied by `replace_path` across all agency/operation/portrait folders in `descriptor.mod`. Meanwhile, several LFR country ideas and advisor traits (ENG, GER, SOV) already grant `operative_slot`, `decryption_power_factor`, `intel_network_gain_factor`, and `intelligence_agency_defense`.

This pack activates a **lean, competitive BFFU-2 multiplayer Intelligence Agency framework** tailored cleanly to LFR's 19-tag (`1.20.*`, `replace_path`-isolated) Europe map, plus the two compact MP defense upgrades from FFU (`upgrade_safe_house` and `upgrade_internal_security`) adapted to BFFU 2's CIV economy — **without** any active HUD upgrade-alert GUI or dummy alert modifiers.

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
1. **Complete, zero-error LaR Agency activation** across all `replace_path`-emptied folders so players can form agencies, research upgrades, recruit operatives (with authentic portraits and codenames), build intel networks, run operations, and use cryptology.
2. **Unscaled BFFU 2 MP balance** across defines, static modifiers, agency upgrades, operations, operation phases, operation tokens, operative traits, and mission-spotted on_actions.
3. **Two compact FFU defense upgrades** (`upgrade_safe_house`, `upgrade_internal_security`) integrated cleanly into `branch_defense` (4 total upgrades, fitting Vanilla UI's `max_slots_horizontal = 5` with zero `.gui` edits), using BFFU 2 CIV-factory costs (`5` Civs) and verified Vanilla sprites.
4. **Full LFR compatibility**:
   - All 19 LFR tags (`BUL`, `CAN`, `DMZ`, `ENG`, `FIN`, `FRA`, `GER`, `GRE`, `HUN`, `IRE`, `ITA`, `POL`, `ROM`, `SOV`, `SPD`, `SPR`, `SWE`, `UAC`, `YUG`) cleanly handled; `DMZ` excluded as espionage/recruitment target.
   - All tech checks mapped to real LFR tech IDs (`radio_technology`, `computing_2_technology`).
   - All tech-steal folders mapped to real LFR technology folders from `common/technology_tags/00_technology.txt` (`operation_steal_tech_navy` omitted since LFR has no naval tech tree).
   - All operation phase equipment keys mapped to real LFR equipment archetypes (`infantry_weapon_archetype`, `support_equipment_archetype`, `convoy`, `transport_plane_equipment`).
   - Local recruitment decisions (`lar_local_recruitment`) mapped to real LFR continents (`europe`, `africa`, `north_america`) and real LFR state IDs.
   - `fake_intel_unit` subunit added to `common/units/infantry.txt` using LFR's valid categories (`category_infantry`, `category_infantry_line`) and `infantry_weapon_archetype`.
5. **AI performance protection**: AI nations do not create/upgrade agencies or spam operations, preserving LFR's MP tick performance.

### Non-Goals
- No active Agency-Upgrade-Alert HUD, Scripted GUI, `.gfx` alert sprites, or `int_agency_upgrade_modifier` hidden hooks (explicitly excluded by the user).
- No new `.dds`/`.png`/`.tga` graphic files (strictly reuse verified Vanilla sprites, logos, and `dlc028_la_resistance` operative portraits).
- No country focus tree overhauls or country-specific historical operations referencing non-existent Vanilla tags/states (`heavy_water_raid`, `kill_heydrich`, `LaR_FRA_operations`, `NSB_historical_operations`, `POL_historical_operations`, `SIA_operations`).
- No flavor `*_desc` texts in localisation (per `AGENTS.md`).

### Anti-Goals
- No frontline intel-network combat debuffs (`intel_network_state_level_penalty` remains empty/no-op).
- No MP cheese mechanics: no `operation_coup_government`, no `exfiltration_border`, no propaganda stability/war-support abuse, no control-trade drift abuse, no RNG double-collaboration (`outcome_extra_chance = 0`).
- No BFFU debug/trace logs (`BFFUTRACE`) or dead tracking arrays (`ROOT.CIVILIAN`, etc.) or meme portraits (`Portrait_biden_spy.dds`).
- Never touch untracked user files (`gfx/models/lfr_landmarks/*`).

## 3. Constraints

- **HOI4 Version & Isolation**: `1.20.*` with `replace_path` on `common/intelligence_agencies`, `common/intelligence_agency_upgrades`, `common/operations`, `common/operation_phases`, `common/operation_tokens`, `common/units/codenames_operatives`, `common/on_actions`, `common/decisions`, `common/decisions/categories`, `common/unit_leader`, `common/units`, `events`, and `portraits`. `interface/`, `gfx/interface/operatives/`, `dlc/dlc028_la_resistance/gfx/`, and `localisation/` are **not** `replace_path`ed, so Vanilla LaR UI, sprites, and base English localisation remain available.
- **LFR Economy / Techs / Equipment**:
  - `radio` -> `radio_technology`; `mechanical_computing` (1938) -> `computing_2_technology` (1938).
  - `infantry_equipment` -> `infantry_weapon_archetype`; `support_equipment` -> `support_equipment_archetype`; `convoy` and `transport_plane_equipment` exist as-is.
  - No naval technology tree or naval tech folders exist in LFR.
  - Valid infantry subunit categories: `category_infantry`, `category_infantry_line`.
- **LFR Localisation Rules**: UTF-8 with BOM (`utf-8-sig`), no raw keys, no flavor `*_desc` (custom upgrade `*_desc` keys explicitly set to `""` so HOI4 does not display raw keys in upgrade tooltips).

## 4. Approaches Considered

1. **Approach A – Pure BFFU 2 Standard**: Activate the exact 5 Vanilla/BFFU 2 upgrade branches, BFFU 2 defines/modifiers/operations/on_actions/traits, and LFR-adapted agencies/portraits/codenames/recruitment with zero additions. Smallest surface area, misses the two compact MP defense upgrades.
2. **Approach B – BFFU 2 Standard + MP QoL Extras (Active Alert + 2 FFU Defense Upgrades)**: Adds an active HUD upgrade-alert Scripted GUI and the 2 FFU defense upgrades (`upgrade_safe_house`, `upgrade_internal_security`). Higher UI/script surface due to the alert HUD.
3. **Selected Approach – Approach B without Active Alerts**: Chosen directly by the user (`"b aber entferne die aktiven alerts"`). Delivers the complete lean BFFU 2 MP foundation plus `upgrade_safe_house` and `upgrade_internal_security` in `branch_defense`, with zero active alert GUI or hidden alert modifiers.

## 5. Architecture & Component Specification

### 5.1 Defines (`common/defines/LFR_defines.lua`)
Update the operative/intel section in `common/defines/LFR_defines.lua`:
- **Re-enable Agency Creation & Cryptology Icons** (replacing the `9999` and `0` blocks):
  - `NDefines.NOperatives.AGENCY_CREATION_DAYS = 30`
  - `NDefines.NOperatives.AGENCY_CREATION_FACTORIES = 5`
  - `NDefines_Graphics.NGraphics.CRYPTOLOGY_MAP_ICON_DISTANCE_CUTOFF = 1000`
- **AI Performance Protection** (prevent AI from building/upgrading agencies):
  - `NDefines.NOperatives.AGENCY_AI_BASE_NUM_FACTORIES = 9999.0`
  - `NDefines.NOperatives.AGENCY_AI_PER_UPGRADE_FACTORIES = 9999.0`
- **Keep existing LFR network-spread defines** (lines 183–186 of `LFR_defines.lua`: `INTEL_NETWORK_GAIN_RATE_ON_OUT_OF_RANGE = -0.5`, `INTEL_NETWORK_GAIN_DECAY_PER_STEP_FACTOR = 0.8`, `INTEL_NETWORK_STRENGTH_DECAY_WHEN_ABOVE_TARGET = -1.5`, `INTEL_NETWORK_OPERATIVE_GAIN_STACKING_FACTOR = 0.9`) — *Builder call: preserve LFR's existing map-scale network spread tuning rather than overwriting it, as LFR's high-province-density Europe map intentionally tunes step decay and stacking.*
- **Add BFFU 2 MP Operative & Intel Defines (unscaled)**:
  - `NDefines.NCountry.MAX_PROPAGANDA_STABILITY_IMPACT = -0.001`
  - `NDefines.NCountry.MAX_PROPAGANDA_WAR_SUPPORT_IMPACT = -0.001`
  - `NDefines.NCountry.INTEL_FROM_ALLIANCE_FACTOR = 0.45`
  - `NDefines.NBuildings.RADAR_INTEL_EFFECT = 0`
  - `NDefines.NNavy.NAVAL_MINES_INTEL_DIFF_FACTOR = 0.5`
  - `NDefines.NOperatives.INTEL_NETWORK_MAX_INTELLIGENCE_AGENCY_DEFENSE_DETECTION_SCALE_FACTOR = 1.0`
  - `NDefines.NOperatives.OPERATIVE_BASE_CONTROL_TRADE_DRIFT = 0.0`
  - `NDefines.NOperatives.CONTROL_TRADE_STACKING_FACTOR = 0.0`
  - `NDefines.NOperatives.INTEL_NETWORK_MIN_VP_TO_TARGET = 10`
  - Full BFFU 2 `NIntel.*` block:
    - `CIVILIAN_PRODUCTION_RANGE_INTEL_MIN = 0.1`, `MAX = 0.75`, `INTEL_RANGE_AT_LOWEST_INTEL = 1`
    - `CIVILIAN_INTEL_NEEDED_TO_SHOW_CURRENT_FOCUS = 0.4`, `PROGRESS = 0.5`, `FOCUS_TREE = 0.6`
    - `CIVILIAN_TRADE_SHOW_TRADE_AMOUNTS = 0.35`, `PARTNERS = 0.35`
    - `ARMY_ARMY_COUNT_RANGE_INTEL_MIN = 0.15`, `ARMY_DEPLOYED_MANPOWER_COUNT_RANGE_INTEL_MIN = 0.15`
    - `ARMY_INTEL_COMBAT_BONUS_MAX_BONUS = 0.10`, `FACTOR_ATTACK = 1.25`, `FACTOR_DEFENSE = 1.25`, `MIN_INTEL_FOR_BONUS = 20`, `MAX_INTEL_FOR_BONUS = 60`
    - `NAVAL_DOMINANCE_INTEL_LOW = 0.3`, `NAVY_DEPLOYED_MANPOWER_COUNT_RANGE_INTEL_MIN = 0.1`, `AIR_AIRWING_COUNT_INTEL_RANGE_AT_LOWEST_INTEL = 2`
    - `INTEL_TO_SHOW_IDEAS = { 0.2, 0.2, 0.2, 0.2 }`
    - `NAVY_INTEL_MINE_DAMAGE_REDUCTION_FACTOR_MIN_INTEL_FOR_BONUS = 5`, `MAX_INTEL_FOR_BONUS = 40`
    - `STATIC_INTEL_SOURCE_INTEL_NETWORK_MAXIMUMS = { 40.0, 40.0, 40.0, 40.0 }`
    - `INTEL_NETWORK_MAX_CIVILIAN_INTEL = 25.0`, `ARMY_INTEL = 25.0`, `AIRFORCE_INTEL = 25.0`
    - `STATIC_INTEL_SOURCE_RADAR_MAXIMUMS = { 0.0, 0.0, 30.0, 30.0 }`
    - `RADAR_BASE_INTEL_VALUES_FOR_COVERED_LAND_PROVINCES = { 0.0, 0.0, 0.0, 12.0 }`
    - `RADAR_BASE_INTEL_VALUES_FOR_COUNTRY_COVERAGE_PERCENTAGE = { 0.0, 0.0, 0.0, 18.0 }`
    - `RADAR_INTEL_STACKING_FACTOR = 0.0`, `RADAR_LEVEL_INTEL_FACTOR = 0.5`
    - `DYNAMIC_INTEL_SOURCE_AIR_RECON_MAXIMUMS = { 20, 20, 20, 20 }`, `ABSOLUTE_MAXIMUMS = { 21, 21, 21, 21 }`
    - `RECON_PLANE_INTEL_BASE = 0.04`, `LAND_SPOT_DECAY = 0.03`
    - `RECON_PLANE_LAND_DISTRIBUTION = { 15.0, 10.0, 0.0, 10.0 }`, `SEA_DISTRIBUTION = { 0.0, 0.0, 15.0, 0.0 }`
    - `RAID_MIN_INTEL_FOR_WARNING_ON_LAUNCH = 0.05`
  - `NDefines.NFactions.FACTION_INTELLIGENCE_UNLOCK_COST = 2` (leave existing `FACTION_INTELLIGENCE_ALLOWED_ADVISOR_TRAIT = {}` untouched so existing faction setup is not disrupted).

### 5.2 Static Modifiers (`common/modifiers/00_static_modifiers.txt`)
Replace the 8 zeroed agency/decryption blocks (lines 179–202) with exact BFFU 2 values:
- `passive_decryption_modifier`: `air_detection = 0.10`, `air_intercept_efficiency = 0.25`, `civilian/army/navy/airforce_intel_decryption_bonus = 20`.
- `active_decryption_modifier`: `attack_bonus_against = 0.05`, `defense_bonus_against = 0.15`, `breakthrough_bonus_against = 0.15`, `naval_invasion_prep_speed = 0.5`, `naval_invasion_penalty = -0.15`, `planning_speed = 0.5`, `air_detection = 0.20`, `civilian/army/navy/airforce_intel_decryption_bonus = 50`.
- `intel_network_state_level_bonus`: `amphibious_invasion_defence = 0.5`, `planning_speed = 0.25`.
- `intel_network_state_level_penalty`: empty `{ }` (BFFU 2 MP rule: no frontline planning/entrenchment penalty).
- `created_intelligence_agency`: `operative_slot = 1`, `new_operative_slot_bonus = 3`.
- `root_out_resistance_mission_modifier`: `resistance_target = -0.1`.
- `operative_nationality_mission`: `intel_network_gain_factor = 0.3`, `own_operative_detection_chance_factor = -0.1`.
- `operative_nationality_operation`: `operation_outcome = 0.1`, `operation_cost = -0.1`.

### 5.3 Intelligence Agencies (`common/intelligence_agencies/00_intelligence_agencies.txt`)
Define historical agencies using verified Vanilla `GFX_intelligence_agency_logo_*` sprites for all 18 playable LFR tags + all 9 generic fallback logos (`GFX_intelligence_agency_logo_generic_1`..`9`):
- `ENG`: `"MI6"` / `"SIS"` (`GFX_intelligence_agency_logo_uk`)
- `SOV`: `"NKVD"` (`GFX_intelligence_agency_logo_sov`)
- `FRA`: `"Deuxième Bureau"` (`GFX_intelligence_agency_logo_fra`)
- `GER`: `"Abwehr"` (`GFX_intelligence_agency_logo_ger`, non-communist) + `"Stasi"` (`GFX_intelligence_agency_logo_GER_stasi`, communist)
- `ITA`: `"Servizio Informazioni Militare"` (`GFX_intelligence_agency_logo_ita`)
- `SWE`: `"C-byrån"` (`GFX_intelligence_agency_logo_swe`)
- `ROM`: `"Serviciul Special de Informatii"` (`GFX_intelligence_agency_logo_rom`)
- `YUG`: `"OZNA"` (`GFX_intelligence_agency_logo_yug`)
- `SPR`: `"SIPM"` (`GFX_intelligence_agency_logo_spa`)
- `SPD`: `"SIM"` (`GFX_intelligence_agency_logo_spr`)
- `POL`: `"Dwójka"` (`GFX_intelligence_agency_logo_pol`)
- `FIN`: `"PE TIEDOS"` (`GFX_intelligence_agency_logo_fin`)
- `GRE`: `"I Eidikí"` / `"Diéfthynsi Eidikís Asfaleías tou Krátous"` (`GFX_intelligence_agency_logo_gre`)
- `BUL`: `"Natsionalnata Razuznavatelna Sluzhba"` (`GFX_intelligence_agency_logo_bul`)
- `CAN`: `"Royal Canadian Mounted Police"` (`GFX_intelligence_agency_logo_CAN_royal_canadian_mounted_police`)
- `HUN`: `"VKF 2"` (`GFX_intelligence_agency_logo_HUN_IH`, non-communist) + `"Államvédelmi Hatóság"` (`GFX_intelligence_agency_logo_HUN_AVH`, communist)
- `IRE`: `"G2 Intelligence"` (`GFX_intelligence_agency_logo_generic_4`) — *Builder call: Ireland has no dedicated Vanilla agency logo; generic Stag logo fits cleanly without adding new `.dds` files.*
- `UAC`: `"Mudiriyyat al-Istikhabarat"` (`GFX_intelligence_agency_logo_IRQ_DGMI`) — *Builder call: verified Vanilla Middle-East military intelligence logo.*
- `DMZ`: no dedicated agency (falls back to generic if ever selected, never builds via AI).

### 5.4 Agency Upgrades (`common/intelligence_agency_upgrades/intelligence_agency_upgrades.txt`)
All 5 branches (`branch_intelligence`, `branch_defense`, `branch_operation`, `branch_operative`, `branch_crypto`), **zero** alert modifiers or `complete_effect` alert flags, and `ai_will_do = { base = 0 }` across all upgrades:
- **`branch_intelligence`** (4 upgrades, 5 Civs each): `upgrade_economy_civilian`, `upgrade_army_department`, `upgrade_naval_department`, `upgrade_airforce_department` (+25% respective intel factor).
- **`branch_defense`** (4 upgrades, 5 Civs each — fits Vanilla UI `max_slots_horizontal = 5`):
  - `upgrade_passive_defense`: 4 levels (`intelligence_agency_defense`: `1.5`, `1.25`, `1.0`, `1.0`).
  - `upgrade_anti_partisan`: 2 levels (`root_out_resistance_effectiveness_factor = 0.25` each).
  - `upgrade_safe_house` *(FFU MP Defense addition, adapted to BFFU CIV cost)*: `picture = GFX_agency_localized_training_center`, `frame = GFX_upgrade_frame_defense`, `sound = Spy_Agency_Defense_Upgrades_Confirm`, `civilian_factory_use = 5`, 2 levels: each `own_operative_harmed_time_factor = -0.25` and `own_operative_forced_into_hiding_time_factor = -0.25`.
  - `upgrade_internal_security` *(FFU MP Defense addition, adapted to BFFU CIV cost)*: `picture = GFX_agency_interrogation_techniques`, `sound = Spy_Agency_Defense_Upgrades_Confirm`, `civilian_factory_use = 5`, 2 levels: each `enemy_intel_network_gain_factor_over_occupied_tag = -0.15`.
  - *Builder call on icons & cost*: Reuse verified Vanilla `GFX_agency_*` icons (`GFX_agency_localized_training_center` and `GFX_agency_interrogation_techniques`) to respect the no-new-graphics rule, and use `civilian_factory_use = 5` instead of FFU's `political_power_cost = 0.1` so all upgrades follow BFFU 2's CIV economy consistently. No major-only `visible` lock so all playable LFR tags can use them.
- **`branch_operation`** (5 upgrades, exact BFFU 2 values): `upgrade_blueprint_stealing` (5 Civs), `upgrade_portable_radios` (8 Civs, `available = { has_tech = radio_technology }`), `upgrade_invisible_ink` (5 Civs), `upgrade_plastic_explosives` (8 Civs), `upgrade_suicide_pills` (5 Civs).
- **`branch_operative`** (5 upgrades, exact BFFU 2 values): `upgrade_training_centers` (15 Civs, `operative_slot = 1`), `upgrade_commando_training` (5 Civs), `upgrade_interrogation_techniques` (5 Civs), `upgrade_diplo_training` (5 Civs), `upgrade_psycho_warfare` (8 Civs).
- **`branch_crypto`** (5 upgrades, exact BFFU 2 values): `upgrade_form_department` (8 Civs), `upgrade_decryption_boost` (5 Civs, 2 levels: 25, 10), `upgrade_decryption_boost_2` (10 Civs, `has_tech = computing_2_technology`, 3 levels: 25, 15, 10), `upgrade_crypto_strength` (5 Civs, 2 levels: 1, 1), `upgrade_crypto_strength_2` (15 Civs, `has_tech = computing_2_technology`, 3 levels: 2, 2, 2).

### 5.5 Operations, Phases & Tokens
- **Tokens (`common/operation_tokens/00_OperationTokens.txt`)**:
  - Exact BFFU 2 values: `token_airforce`, `token_army`, `token_civilian`, `token_navy` each grant `intel_gain = 20` (up from 10), plus `token_resistance_contacts`. No unused Japan tokens.
- **Operations (`common/operations/00_operations.txt`)**:
  - 18 core operations ported directly from BFFU 2's `00_operations.txt` (omitting `operation_coup_government` per BFFU 2, omitting `operation_steal_tech_navy` since LFR has no naval tech tree, stripping BFFU's dead `ROOT.CIVILIAN`/etc. arrays, excluding `DMZ` via `FROM = { NOT = { tag = DMZ } }` in `visible`, and guarding `allowed = { is_ai = no }` — wait: check if `allowed` or `ai_will_do = { base = 0 }` is safer in MP when a player hotjoins! *Builder call*: use `ai_will_do = { base = 0 }` rather than `allowed = { is_ai = no }` because `allowed` is evaluated at game start and would permanently break hotjoining or player-swapped tags!):
    1. `operation_rescue_operative` (35d, 30% net, 1 op, exp 4, cost 0)
    2. `operation_rescue_general` (35d, 30% net, 1 op, exp 2, cost 0)
    3. `operation_infiltrate_civilian` (60d, 35% net, 1 op, +10 PP + `token_civilian`, no extra RNG)
    4. `operation_infiltrate_armed_forces_army` (60d, 50% net, 1 op, `token_army`)
    5. `operation_infiltrate_armed_forces_navy` (60d, 50% net, 1 op, `token_navy`)
    6. `operation_infiltrate_armed_forces_airforce` (60d, 50% net, 1 op, `token_airforce`)
    7. `operation_fake_intel` (60d, 40% net, 2 ops, spawns `fake_intel_unit`, fires `lar_fake_intel_units.1` after 90d)
    8. `operation_capture_cipher` (75d, 40% net, 2 ops, `has_tech = computing_2_technology`)
    9. `operation_make_resistance_contacts` (60d, 40% net, 1 op, `token_resistance_contacts`)
    10. `operation_boost_resistance` (50d, 45% net, 2 ops, exp 3, cost mult 0.25)
    11. `operation_steal_tech_civilian` (120d, 35% net, 2 ops, exp 4, steals from `industry_folder`)
    12. `operation_steal_tech_army` (120d, 50% net, 2 ops, exp 4, steals from `infantry_folder`, `logistics_folder`, `support_folder`, `artillery_folder`, `armour_ger_folder`, `armour_ita_folder`, `armour_spr_folder`, `armour_hun_folder`, `armour_fra_folder`, `armour_can_folder`, `armour_eng_folder`, `armour_sov_folder`)
    13. `operation_steal_tech_airforce` (120d, 50% net, 2 ops, exp 4, steals from `air_ger_folder`, `air_sov_folder`, `air_eng_folder`, `air_ita_folder`, `air_gen_folder`)
    14. `operation_targeted_sabotage_industry` (90d, 35% net, 2 ops, exp 4)
    15. `operation_targeted_sabotage_infrastructure` (90d, 35% net, 1 op, exp 4)
    16. `operation_targeted_sabotage_resources` (90d, 35% net, 2 ops, exp 4)
    17. `operation_collaboration_government` (120d, 50% net, 2 ops, exp 3, cost mult 0.25, `outcome_extra_chance = 0`)
    18. `operation_coordinated_strike` (3d, 70% net, 1 op, exp 4)
  - No `exfiltration_border` anywhere.
- **Operation Phases (`common/operation_phases/`)**:
  - 13 phase files covering every phase referenced by the 18 operations:
    - BFFU 2 versions: `lar_collaboration_government.txt` (750 inf), `lar_exfiltration.txt` (`exfiltration_border` removed), `lar_resistance_support.txt` (1000/2000 inf + civs), `lar_steal_blueprints.txt` (`small_plane_airframe` removed).
    - Vanilla base versions: `lar_capture_cyphers.txt`, `lar_coordinated_strike.txt`, `lar_fake_intel.txt`, `lar_free_operative.txt`, `lar_infiltrate_military.txt`, `lar_infiltration.txt`, `lar_resistance_contacts.txt`, `lar_targeted_sabotage.txt`, `taog_free_general.txt`.
  - Global equipment remapping across all phase files: `infantry_equipment` -> `infantry_weapon_archetype`, `support_equipment` -> `support_equipment_archetype`. Keep `convoy`, `transport_plane_equipment`, and `civilian_factories` as-is (all verified in LFR).

### 5.6 Operative Traits, Codenames, Portraits & `fake_intel_unit`
- **Operative Traits (`common/unit_leader/00_traits.txt`)**:
  - Apply exact BFFU 2 operative trait rules to the existing operative trait block in LFR's `00_traits.txt`:
    - Remove `operative_linguist`.
    - `operative_master_interrogator`: add `root_out_resistance_effectiveness_factor = 0.5`; remove `gain_xp_leader`.
    - `operative_demolition_expert`: remove `boost_resistance_factor = 0.25`; remove `gain_xp_leader`.
    - `operative_natural_orator`: remove `operation_coup_government_risk` & `operation_coup_government_cost` (since coup is removed); remove `gain_xp_leader`.
    - `operative_infiltrator` & `operative_well_groomed`: remove `gain_xp_leader`.
    - Keep `operative_commando`, `operative_seducer`, `operative_double_agent`, `operative_tough`, `operative_safe_cracker`, `operative_escape_artist` untouched.
- **Operative Codenames (`common/units/codenames_operatives/`)**:
  - Copy clean Vanilla codename lists for LFR's European tags (`ENG`, `FRA`, `GER`, `ITA`, `POL`, `ROM`, `SOV`, `SPR`, `SWE`) plus `generic_opertive_codenames.txt` (also allowing `SPD` on `SPR` codenames).
- **Operative Portraits (`portraits/027_lar_portraits.txt` & `portraits/00_portraits.txt`)**:
  - Copy Vanilla's `dlc/dlc028_la_resistance/portraits/027_lar_portraits.txt` verbatim into `portraits/027_lar_portraits.txt` (authentic Vanilla operative portraits for all 7 continents; zero meme portraits).
  - Update `portraits/00_portraits.txt` default operative fallback to `"GFX_portrait_operative_unknown"` (verified Vanilla sprite).
- **Fake Intel Subunit (`common/units/infantry.txt`)**:
  - Append `fake_intel_unit` (active = no, manpower = 0, combat_width = 1, `categories = { category_infantry category_infantry_line }`, `need = { infantry_weapon_archetype = 1 }`).

### 5.7 On-Actions, Events & Local Recruitment
- **On-Actions (`common/on_actions/LFR_agency_on_actions.txt`)**:
  - Exact BFFU 2 operative callbacks (no `BFFUTRACE`, no SCW/FRA hooks):
    - `on_operative_on_mission_spotted`: 90% capture / 10% kill (0% kill on `control_trade` / `diplomatic_pressure`), 0% hiding.
    - `on_operative_captured`: fires `lar_operative_event.6` for captor; 90% regular (`lar_operative_event.1`) / 10% turned (`lar_operative_event.5`, blocked by `operative_tough` or `operative_double_agent`).
    - `on_operative_death`: fires `lar_operative_event.3` if killer exists.
    - `on_operative_detected_during_operation`: 40% hiding 45d (`lar_operative_event.2`) / 35% capture / 20% harmed 90d (`lar_operative_event.4`) / 5% kill.
    - `on_operation_completed`: 15% chance for `operative_escape_artist` when `just_freed_operative_flag` is set.
    - `on_startup`: sets `historical_capital_for_country = PREV` on every country's `capital_scope` (excluding `DMZ`) so local recruitment works for capitulated countries.
- **Events (`events/LFR_agency_events.txt`)**:
  - `lar_operative_event.1`–`6` (exact Vanilla/BFFU operative notifications, zero `BFFUTRACE`).
  - `lar_fake_intel_units.1` (hidden cleanup deleting fake intel units older than 85 days).
  - `lar_collab_gov.1` (standard collab gov notification).
- **Local Recruitment (`common/decisions/categories/LFR_agency_decision_categories.txt` + `common/decisions/LFR_agency_recruitment_decisions.txt`)**:
  - `lar_local_recruitment` category visible when `has_done_agency_upgrade = upgrade_training_centers`.
  - Covers the 3 LFR continents containing playable capitals:
    - `europe` (`on_map_area` state = `367` Berlin)
    - `africa` (`on_map_area` state = `69` UAC capital)
    - `north_america` (`on_map_area` state = `1` CAN capital)
  - Unlock decisions (`recruit_in_europe`, `recruit_in_africa`, `recruit_in_north_america`: 50 PP, 3 Civs for 90d, only visible if capital is on another continent) and state recruitment decisions (`recruit_in_europe_state`, `recruit_in_africa_state`, `recruit_in_north_america_state`: 0 PP, 180d cooldown, targeting non-ROOT, non-DMZ capitals or capitulated `historical_capital_for_country` states). All `ai_will_do = { base = 0 }`.

### 5.8 Localisation (`localisation/english/LFR_agency_l_english.yml`)
- UTF-8 with BOM (`utf-8-sig`), `l_english:`.
- Contains names for the 2 custom defense upgrades (`upgrade_safe_house:0 "Safe House Network"`, `upgrade_internal_security:0 "Internal Security Directorate"`) with empty `*_desc:0 ""` keys (strictly honoring LFR's no-flavor-desc rule while preventing raw key display).
- Also verifies/provides `fake_intel_unit` name if Vanilla's key is missing, and verifies all Vanilla LaR keys (upgrades, operations, phases, events, traits, recruitment decisions) resolve cleanly.

## 6. What's Left to the Builder

- Exact file formatting, indentation, and comment style matching existing LFR files.
- Exact state anchor selection within `europe` if any better central Europe state than `367` is preferred (any valid European state works identically for the map zoom button).
- Running full LFR validation (`lfr_quick_check.py --changed --sprites`, `check_loc.py`, `validate_hoi4.py`, `cwtools`) and fixing any edge-case warnings before shipping.
