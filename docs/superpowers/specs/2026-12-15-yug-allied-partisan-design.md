# Design Spec: LFR Yugoslavia (`YUG`) — Exclusively Allied 3-Act Overhaul (1936–1941 Balkan War → Active Partisan War → Soviet Co-op Handoff)

- **Date**: 2026-12-15
- **Mod / Engine**: LFR Total-Conversion Mod (HOI4 `1.20.*`, Europe-only map, 19 fixed tags, `FOCUS_POINT_DAYS = 1`)
- **Selected Approach**: **Approach 2 — Unified 5-Pillar Focus Tree (No Tree Swap) + Playable On-Map Free-Republic Partisan Uprisings + Scaled `SOV` Co-op Handoff**

---

## 1. Intent & the Why

In LFR multiplayer and singleplayer games, Yugoslavia (`YUG`) occupies one of the most dramatic strategic windows in the war: preparing from 1936 to 1941, fighting the **1941 Yugoslav / Balkan War alongside Greece (`GRE`)** against the Axis (`GER` Weisung Nr. 26, `ITA`, `HUN`, `BUL`), waging an intense **Partisan struggle** after Axis occupation, and then transitioning as a human player into **Soviet (`SOV`) Co-op** for Barbarossa.

Today's existing `YUG` implementation (`LFR_focus_YUG.txt`: 152 focuses / 3,444 focus-days ≈ 9.4 years) undermines that exact arc:
- Most content is paced for 1943–1945 liberation/nuclear endgame that a 1941→Partisan→`SOV` Co-op player never reaches.
- All 152 focuses lack `available_if_capitulated = yes`, causing the focus tree to **hard-lock on capitulation**.
- LFR's `descriptor.mod` strips vanilla `common/resistance_activity` and `common/resistance_compliance_modifiers` via `replace_path`, making passive vanilla resistance mechanics nearly inert — so an exciting Partisan War **must** be built out of active on-map state modifiers, building sabotage, and playable scripted uprisings.
- Existing `YUG_balkan_entente_shield` (Greece/Allies) is mutually exclusive with `YUG_pan_slavic_technical_accord` (USSR), directly blocking the Allies→`GRE`→Partisan→`SOV` narrative.

**Why this redesign matters:** Turning `YUG` into a tightly paced, high-agency, replayable 3-act highlight nation ensures every single focus clicked between 1936 and 1942 matters — first in the Spanish Civil War and the 1941 Balkan War with Greece, then in active Partisan warfare behind Axis lines, and finally as a hard-earned strategic payoff carried into Soviet Co-op.

---

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
1. **Exclusively Allied `YUG`**: Keep `YUG` firmly in the Allies faction (`ENG`, `FRA`, `CAN`, `IRE`, `UAC`, `YUG`, `GRE`) from 1936 onward.
2. **Tight 1936–1941 Pacing (Act I)**: Streamline the focus tree so core political, economic, military, and Balkan-shield paths reach full combat readiness by **April 1941** (~1,920 game days at `FOCUS_POINT_DAYS = 1`), inspired by BFFU's snappy pacing, sharp mutually-exclusive doctrine identities, and pre-war volunteer general-grinding.
3. **Meaningful Joint `YUG`–`GRE` Balkan War**: Deepen operational synergy with Greece along the Vardar–Salonika corridor (`142` North Macedonia ↔ `145` Thessaloniki) and the 267-VP Dinaric/Southern mountain redoubt.
4. **Visceral, Playable Act II Partisan War**: Replace inert passive resistance with (a) on-map targeted Axis resource/rail sabotage (`state_target = yes`), (b) playable scripted **"Free Republic" mountain uprisings** (real `create_unit` Proletarian Brigades + evacuation survival missions), (c) offsite underground workshops & Allied/Soviet airdrops, and (d) full `available_if_capitulated = yes` usability across all Partisan & `SOV`-handoff focuses.
5. **Rewarding Act III `SOV` Co-op Handoff**: Convert Act I defense + Act II Partisan campaign performance (`yug_partisan_score`) into a 3-tier Soviet Boost package (national spirit, offsite workshops, equipment, 1st Yugoslav Volunteer Brigade, optional transfer of leveled generals via `set_nationality = SOV`) and a clean zero-lag handoff to `SOV` Co-op.
6. **Bug & Exploit Cleanup**: Fix all 6 verified defects in current `YUG` scripts (unused `yug_cohesion`, self-debuffing `resistance_damage_to_garrison`, Banovina Inlay 45-day ping-pong exploit, unguarded division spawner fallbacks, Day-1 Ops 7–12 unlock bug, and random-Europe sabotage targeting) plus the 0-starting-airbase deficit.
7. **Reuse Existing Assets**: Preserve and elevate `YUG`'s existing 32 historical characters, 7 MIOs, 6 Special Projects, 3 ahead-of-time vehicle variants, 6 Raids, Banovina Council Inlay GUI, 12-Button Balkan Ops Board GUI, Dual-Positive BoP, and verified sprites in `LFR_YUG.gfx`.

### Non-Goals
- **No Axis Croatia path and no `CRO` / `SER` country tags** (explicitly rejected by user; Croatia remains part of Allied `YUG`, and Italy keeps its existing `ita_croatian_client` occupation focus untouched).
- **No naval content** (`0% Navy` — preserve LFR's zero-dockyard / zero-naval-focus policy for `YUG`).
- **No new `.dds`/`.png`/`.tga` graphics** (reuse existing verified sprites in `LFR_YUG.gfx` / vanilla / LFR).
- **No edits to `LFR_SOV*` files** (protect parallel user work; all `YUG → SOV` effects live inside `YUG` files scoping `SOV = { ... }`).
- **No 1944–1945 liberation/postwar filler** (Trieste reclamation, Danube liberation drive, postwar reconstruction filler pruned to keep focus pacing tight).

### Anti-Goals (Failure Modes to Prevent)
- **Dead tree after capitulation**: Any Act II/III focus or partisan board button accidentally locked when `has_capitulated = yes`.
- **Accidental un-capitulation loop**: Flipping too many VPs during Free Republic uprisings (`>= 114.8 VP` out of `574 VP`) causing HOI4 to un-capitulate `YUG` and break or re-fire `on_capitulation`.
- **Starved Partisan pockets**: Spawning Free Republic brigades that immediately suffer `-33%` out-of-supply paralysis with zero local supply grace.
- **Passive-only Partisan gameplay**: Relying on vanilla `resistance_target` / `resistance_growth` modifiers that do nothing in LFR because `resistance_activity` and `resistance_compliance_modifiers` are wiped by `replace_path`.
- **Broken QoL UI / Cross-References**: Leaving stale focus IDs in auto-generated `LFR_qol_ui_effects.txt` or `LFR_qol_ui_focus_loc.txt` (must run `python tools/sync_qol_ui.py`), or breaking `LFR_YUG_projects.txt`, `LFR_YUG_raids.txt`, `LFR_decisions_YUG.txt`, `LFR_YUG_balkan_ops_scripted_gui.txt`, or `LFR_focus_GRE.txt`.

---

## 3. Hard Engine & LFR Mod Constraints (Verified)

| Constraint | Verified Fact | Design Consequence |
|---|---|---|
| **Faction Lock** | `ENG.txt` places `YUG` & `GRE` in Allies on Day 1; `LFR_on_actions.txt` re-adds leavers; `00_diplo_action_valid_triggers.txt` disables `leave_faction`. | `YUG` stays Allied throughout; no faction-switch workarounds needed. |
| **Focus Pacing** | `FOCUS_POINT_DAYS = 1` (`LFR_defines.lua:22`). Jan 1936 → Apr 1941 = **~1,920 days**. | Act I critical path across Pillars 1–3 + 5A + 4A must fit comfortably within **~1,650–1,850 days** (mostly `14`/`21`/`28`-day focuses). |
| **Vanilla Resistance Disabled** | `descriptor.mod:95-96` sets `replace_path="common/resistance_activity"` & `replace_path="common/resistance_compliance_modifiers"` (both directories absent). | Act II Partisan impact MUST come from active state dynamic modifiers (`local_supplies`, `local_resources_factor`, `local_factories`, `attrition`, `army_speed_factor_for_controller`, `state_production_speed_buildings_factor`), explicit `damage_building`, and scripted uprisings (`set_state_controller` + `create_unit`). |
| **VP & Surrender Math** | `YUG` has **17 core states, 574 total VP** (80% surrender threshold = **< 114.8 VP**). Dinaric/South states (`134`: 92, `140`: 75, `142`: 39, `141`: 26, `435`: 25, `431`: 10) hold **267 VP (46.5%)**. | Act I allows dramatic fallback after losing Belgrade (`136`, 106 VP) into the 267-VP mountain redoubt with `GRE`. Act II Free Republics MUST be capped at **1 active state at a time** (max single state = `134` Bosnia at 92 VP = 16.0% < 20%), preventing un-capitulation! |
| **Capitulation Lock** | HOI4 locks every focus lacking `available_if_capitulated = yes` once `has_capitulated = yes`. | Every Act II/III focus in Pillar 4 (post-prep) and Pillar 5B (`SOV` track) MUST explicitly set `available_if_capitulated = yes`. `on_capitulation` MUST guard with one-time flag `yug_first_capitulation_done`. |
| **Air Base Deficit** | `0` of `YUG`'s 17 starting states have an `air_base` in `history/states/`. | Early Act I focuses in Pillar 2/3 must construct `air_base` levels (Serbia `136`, Bosnia `134`, Dalmatia `128`, Macedonia `142`) so VVKJ IK-3 wings and air raids actually operate in April 1941. *(Designer's call: add via Act I focuses rather than editing `history/states/*`, respecting parallel user edits to `history/states/*`.)* |
| **SCW Volunteers** | `LFR_SPR_on_actions.txt` runs `SPR` vs `SPD`; `00_diplo_action_valid_triggers.txt` does NOT block `send_volunteers`; only `neutrality` ideology defaults `can_send_volunteers = no` (`00_ideologies.txt:208`). | An early Pillar 1 focus granting `set_rule = { can_send_volunteers = yes }` + volunteer modifiers enables historical Yugoslav **"Španci"** volunteers to `SPD`. *(Builder must verify live acceptance in-game.)* |
| **Zero-Lag AI Parking** | `LFR_defines.lua:125` sets `WANTED_UNITS_MAX_WANTED_CAP = 1`. | Once the human player fires the Act III `SOV` handoff and hotjoins `SOV` Co-op, AI `YUG` creates zero division-spam lag. |
| **LFR Scripting Rules** | Zero `*_desc` flavor text (events `.d` & functional `*_tt` only); visible events FIRST in focus `completion_reward`; `dx >= 2` zero-overlap grid; verified modifiers only; run `python tools/sync_qol_ui.py` after focus edits; zero `LFR_SOV*` edits. | Strictly enforced across all files and verified with `check_focus_grid.py`, `lfr_quick_check.py --sprites`, `check_loc.py`, and `sync_qol_ui.py`. |

---

## 4. Approaches Considered & Selection

| Approach | Summary | Trade-offs | Outcome |
|---|---|---|---|
| **Approach 1: Two-Phase Focus Tree Swap** | Separate ~70-focus Act I tree (`YUG_focus`) swapping via `load_focus_tree` on capitulation to a ~38-focus `YUG_partisan_focus` tree + playable Free Republic uprisings. | Maximum dramatic Act II reset and clean screen after capitulation; higher engine/swap complexity and two trees to maintain in QoL sync. | Considered (initially recommended) |
| **Approach 2: Unified 5-Pillar Focus Tree + Playable Uprisings** | Single streamlined ~98–104 focus `YUG_focus` tree with 5 tight diamond-honeycomb pillars; Pillars 1–3 + 5A + 4A drive Act I (1936–1941), while Pillar 4B (Partisans) and Pillar 5B (`SOV` Co-op Handoff) carry `available_if_capitulated = yes` alongside playable Free Republic uprisings. | Zero `load_focus_tree` swap risk; player can plan the entire 3-act synergy (caches → partisans → `SOV` boost) from Day 1; simpler QoL sync. Minor trade-off: Pillars 1–3 remain visible (locked) after capitulation. | **SELECTED BY USER** |
| **Approach 3: Streamlined Tree + Off-Map Sabotage Only** | Same Act I + `SOV` handoff, but Act II Partisans run purely through off-map decisions/board modifiers without playable on-map Free Republic brigade pockets. | Lowest MP risk and fastest build, but removes real partisan unit micro from Act II. | Rejected |

---

## 5. Detailed Design — Unified 5-Pillar Tree & 3-Act Loop

### 5.1 Focus Tree Architecture & Pacing Budget (`LFR_focus_YUG.txt`)

- **Total size**: **~100 focuses** (down from 152 focuses / 3,444 days), organized in **5 compact diamond-honeycomb pillars** (`dx >= 2`, `0% Navy`, preserving `yug_banovina_council_inlay_window` repositioned cleanly to the right of Pillar 5).
- **Act I Critical Path (1936.1.1 → April 1941, ~1,920 days available)**: A player picks 1 political track (~10 focuses / ~210d), core economy & caches (~14 focuses / ~315d), 1 military doctrine + compact air (~16 focuses / ~360d), pre-war Greece/Balkan shield (~7 focuses / ~154d), and pre-war underground prep (~5 focuses / ~112d) = **~1,150–1,400 days** core + **~500 days** of flexible side-picks (e.g., Spanish Civil War volunteers, extra mines/refineries, special project unlocks, extra air/forts) — leaving **zero dead filler** before the Axis strike!
- **Act II & III Path (Post-Capitulation, `available_if_capitulated = yes`)**: ~22–26 focuses across Pillar 4B (~15–17 focuses / ~315–360d) and Pillar 5B (~7–9 focuses / ~154–196d) — playable directly through 1941–1942 before handing off to `SOV` Co-op.

| Pillar | Theme | Focus Count (Target) | Act | `available_if_capitulated` |
|---|---|---|---|---|
| **Pillar 1** | Crown, Banovina Cohesion, March 27 & "Španci" | ~19 focuses | Act I (1936–1941) | `no` |
| **Pillar 2** | Balkan Minerals, Airfields & Underground Caches | ~21 focuses | Act I (1936–1941) | `no` (evacuation/cache recovery node `yes`) |
| **Pillar 3** | VKJ Asymmetric Doctrines & Compact VVKJ Air Wing | ~23 focuses | Act I (1936–1941) | `no` |
| **Pillar 4** | Underground Prep → Active Partisan War & Free Republics | ~21 focuses (4 prep + 17 Act II) | Act I Prep → Act II | Prep `no`; **all 17 Act II nodes `yes`** |
| **Pillar 5** | Joint `YUG`–`GRE` Balkan Shield → `SOV` Co-op Handoff | ~16 focuses (8 GRE/Allies + 8 SOV) | Act I → Act III | 5A `no`; **all 8 Act III `SOV` nodes `yes`** |
| **Total** | | **~100 focuses** | | **~26 capitulation-safe focuses** |

---

### 5.2 Pillar 1 — Crown, Banovina Cohesion, March 27 Crisis & "Španci" (~19 focuses)

#### Real `yug_cohesion` System (Fixing the Unused Variable)
- `yug_cohesion` (`0..100`, starts at `45`) is no longer cosmetic text on the Banovina Inlay. A scripted recalculation effect (`yug_lfr_sync_cohesion_tier`) runs whenever cohesion changes (and on `on_monthly_YUG`), dynamically updating `yug_lfr_federal_state` tiers:
  - **Fractured (`0–34`)**: `-0.08` stability, `-0.12` conscription_factor, `-0.06` army_core_defence_factor; **Wartime Fifth-Column Risk**: at war with Axis while cohesion `< 45`, an event fires triggering temporary rail sabotage in Croatia/Slovenia (`129`/`133`) unless mitigated!
  - **Fragile Compromise (`35–59`, starting tier)**: `-0.04` stability, `-0.06` conscription_factor, `0` core defense.
  - **Triune Concord (`60–79`)**: `+0.04` stability, `+0.06` conscription_factor, `+0.05` army_core_defence_factor.
  - **Unbreakable Federation (`80–100`)**: `+0.08` stability, `+0.12` conscription_factor, `+0.10` army_core_defence_factor, `+0.05` mobilization_speed.
- **Bug Fix**: Remove self-debuffing `resistance_damage_to_garrison = yug_fed_resistance_dmg` from `yug_lfr_federal_state` (replace with verified `resistance_damage_to_garrison_on_our_occupied_states` where appropriate, plus active Partisan variables).

#### Sharp 3-Way Political Identity (Mutually Exclusive)
Opener: `YUG_belgrade_regency_question` (`14d`, Event `yug_lfr.1`) branches into 3 distinct, high-impact playstyles + 2 side-hooks:
1. **Left — `YUG_cvetkovic_macek_sporazum` (Banovina Federalist Path)**: Fast +cohesion (`+20` across branch), Banovina of Croatia + Slovenian Alpine Charter + Bosnian Civic Charter → highest stability, manpower (`conscription_factor`), CIV construction, and **eliminates wartime fifth-column risk**. Unlocks Vladko Maček.
2. **Center — `YUG_march_27_directorate` (King Peter II & Gen. Simović Wartime Defiance Path)**: Crowns King Peter II early (`yug_lfr.3`), *"Bolje Grob Nego Rob!"*, Royal Mobilization Act, Supreme Defense Council → highest **war support, core defense, mobilization speed, and early Banovina Council sector unlocks** (trades slight initial stability/cohesion dip for peak April 1941 combat punch).
3. **Right — `YUG_belgrade_central_directorate` (Stojadinović State-Directed War Economy Path)**: Treasury Reform, Central Ministry of State, Vojvodina Agrarian Pact → highest **construction speed, local resources, and early MIL ramp** (lower cohesion — requires active Banovina management to avoid wartime fifth-column friction).

#### Pre-War Action Hook: Yugoslav Volunteers to Spain ("Španci")
- Side-branch off the opener (`cost = 14`, available while `SPD` exists and is at war with `SPR`):
  - **`YUG_spanci_volunteer_brigades`**: Grants `set_rule = { can_send_volunteers = yes }`, timed idea `yug_lfr_spanci_volunteers_idea` (`send_volunteer_size = 2`, `send_volunteer_divisions_required = -1.0`, `send_volunteers_tension = -1.0`, `experience_gain_army_factor = 0.15`), spawns/boosts officer cadre XP (`Koča Popović`, `Peko Dapčević`, `Ivan Gošnjak` — historical Yugoslav Spanish Civil War veterans!).
  - Follow-up (`cost = 14`, available once at war or after SCW lessons): **`YUG_spanish_combat_lessons`** — converts SCW combat into `+35` Army XP, `+10` Partisan Readiness, mountain/night combat doctrine bonus, and an early commander trait upgrade!
  - *(Fallback guard: if `SPD` has already capitulated/annexed, focus remains completable as "Spanish Exiles & International Cadres" granting Army XP, infantry equipment, and Partisan Readiness so it is never a dead node.)*

#### Pillar 1 Convergence & Capstone
- Converges at `YUG_supreme_defense_council` (unlocking all 3 Banovina Council Inlay sectors + Balkan Ops Board) → `YUG_coronation_of_peter_ii` / `YUG_total_national_defense` → `YUG_shield_of_the_balkans` (strong defensive/mobilization payoff reachable before April 1941).

---

### 5.3 Pillar 2 — Balkan Minerals, Early Airfields & Underground Caches (~21 focuses)

Streamlined from 34 focuses down to ~21 high-density, pre-1941 focuses:
- **Opening Dual Track** (`YUG_industrial_directorate`):
  - **Left (State Heavy Industry)**: `YUG_drzavna_industrija` → `YUG_zenica_steel_combine` (Bosnia `134`), `YUG_kragujevac_zastava_arsenal` (Serbia `136`), `YUG_rakovica_motor_works`, `YUG_iron_gate_hydroelectric` (Event `yug_lfr.6`), `YUG_cacak_sloboda_munitions`.
  - **Right (Strategic Minerals & Research)**: `YUG_allied_mineral_syndicates` → `YUG_bor_copper_combine` (`137`), `YUG_trepca_chromium_complex` (`140`), `YUG_adriatic_bauxite_corridor` (`141`), `YUG_belgrade_technical_faculty` (+1 Research Slot early!), `YUG_zagreb_heavy_engineering` (with early `air_base` + MILs!).
- **Solving the 0-Airbase Deficit**:
  - `YUG_zagreb_heavy_engineering` / `YUG_sava_danube_rail_grid` adds `air_base` +2 in `136` Serbia (Belgrade/Zemun) and `128` Dalmatia; `YUG_dinaric_underground_arsenals` adds `air_base` +2 in `134` Bosnia and `142` Macedonia (guarded by `free_building_slots`).
- **Pre-War Underground Caches & Dinaric Evacuation (Direct Bridge to Act II!)**:
  - **`YUG_dinaric_underground_arsenals`** (Bosnia `134` / Montenegro `141` / W. Serbia `435`): Builds MILs in the mountain core, unlocks **`yug_dec_dinaric_industrial_evacuation`** (rescues border factories into Bosnia/Montenegro/W. Serbia when war starts), **AND unlocks 3 Pre-War Underground Cache Decisions** (`yug_dec_cache_bosnia`, `yug_dec_cache_montenegro`, `yug_dec_cache_uzice` — each costs 25 PP + 500 infantry weapons before capitulation):
    - Each buried cache sets a country flag (`yug_cache_134_buried`, `yug_cache_141_buried`, `yug_cache_435_buried`) and increments `yug_cached_depots`.
    - **Payoff in Act II**: Upon capitulation, each buried cache automatically converts into **+1 offsite MIL**, **+1,500 infantry weapons / +100 pack artillery / +150 support equipment**, **+15 Partisan Readiness**, and empowers the matching **Free Republic Uprising** with +1 bonus veteran brigade! (Pure risk/reward planning from 1938–1940!)
- **Research & Special Projects**:
  - Keeps `+2` Research Slots (`YUG_belgrade_technical_faculty` early, `YUG_royal_academy_of_sciences` mid-late).
  - Keeps `YUG_vinca_physics_institute` (fast electronics/industry/research hub + nuclear breakthrough facility, preserving `sp_yug_vinca_nuclear_institute` with zero broken references), while pruning postwar fluff (`YUG_allied_synthetic_rubber_pact`, `YUG_balkan_electrification_grid`, `YUG_pavle_savic_isotope_lab`, `YUG_dispersed_mountain_workshops`, `YUG_kraljevo_wagon_works`, `YUG_sisak_oil_refineries`, `YUG_slovenian_alpine_forges`, `YUG_skopje_chrome_smelters`, `YUG_drina_neretva_dams`, `YUG_smederevo_sartid_works` — folding essential resource/factory yields into the remaining 21 punchy focuses so total Act I economic output stays equally strong!).

---

### 5.4 Pillar 3 — VKJ Asymmetric Doctrines & Compact VVKJ Air Wing (~23 focuses)

Streamlined from 39 focuses into **3 BFFU-style sharp, mutually-exclusive Army identities** + a **compact VVKJ Air Wing** (preserving all 7 MIOs, 5 land/air Special Projects, 3 ahead-of-time vehicle variants, and 6 Raids):

Opener: `YUG_vrhovna_komanda_reform` (Event `yug_lfr.9`, `+30` Army XP, clears initial `-4%` VKJ org penalty) branches into:
1. **Left — `YUG_plan_r41_frontier_bastion` (Static Frontier Wall & Heavy Anti-Tank)** *(Mutually exclusive with tracks 2 & 3)*:
   - `YUG_rupnik_frontier_line` (forts in `133`/`432`), `YUG_sava_danube_defense_grid` (forts + `yug_lfr_danube_fortress_state` in `130`/`136`), `YUG_vardar_gorge_fortifications` (forts in `142`/`137` protecting the `GRE` flank!), `YUG_heavy_anti_tank_battalions`, `YUG_fortress_artillery_doctrine`, `YUG_belgrade_flak_ring`.
   - Identity: Maximum entrenchment (`max_dig_in_factor`), anti-tank piercing, and holding northern/river lines as long as possible to stall Axis Barbarossa timing!
2. **Center — `YUG_dinaric_mountain_redoubt` (Alpine Mountaineer & Pack-Artillery Core)** *(Mutually exclusive with tracks 1 & 3)*:
   - `YUG_bosnian_alpine_bastion` (`yug_lfr_dinaric_bastion_state` in `134`/`141`/`431`/`435`), `YUG_pack_artillery_brigades` (unlocks `sp_yug_dinaric_mountain_ordnance`), `YUG_montenegrin_mountain_corps` (spawns guarded Elite Dinaric Mountaineers), `YUG_karst_supply_trails`, `YUG_royal_shocktrooper_corps` (spawns guarded Royal Guard Shock Div).
   - Identity: Unbeatable mountain defense, supply reduction, and Special Forces cap — tailor-made for the **267-VP Dinaric/Vardar redoubt** alongside Greek Evzones!
3. **Right — `YUG_mobile_balkan_spearhead` (Armored Recon & Rocket-Mech Counterstrike)** *(Mutually exclusive with tracks 1 & 2)*:
   - `YUG_skoda_armor_cooperation` (unlocks `sp_yug_vuk_armored_car` + `Rakovica M40 Vuk` variant, chassis-tech gated per LFR convention), `YUG_rakovica_mechanised_works` (unlocks `sp_yug_oganj_rocket_halftrack` + `IMR-Zastava Oganj` variant, Event `yug_lfr.10`), `YUG_allied_crusader_brigades` (`Kralj Petar Mk III` rocket Crusader variant), `YUG_motorised_logistics_trains`.
   - Identity: Fast mobile counterattacks to pinch off Italian/Hungarian/Bulgarian spearheads and relieve `GRE`!
4. **Compact VVKJ Air Wing (Right Side-Wing, 4 focuses, non-exclusive)**:
   - `YUG_ikarus_ik3_squadrons` (Event `yug_lfr.11`, unlocks `sp_yug_ikarus_ik5_program` + adds `air_base` in `136`), `YUG_rogozarski_assault_wings` (unlocks `sp_yug_rogozarski_r313_program` + Trieste raid), `YUG_balkan_tactical_strike_wings` (unlocks Graz/Ploiești/Sofia air raids), `YUG_belgrade_radar_warning_net`.
5. **Convergence & Capstone**:
   - `YUG_combined_arms_synthesis` + `YUG_balkan_commando_detachments` (unlocks commando raids) → `YUG_invincible_balkan_phalanx`.

---

### 5.5 Pillar 4 — Underground Network, On-Map Sabotage & Free Republic Partisan War (~21 focuses)

This is the centerpiece of Act II. **All 17 post-prep focuses explicitly set `available_if_capitulated = yes`.**

#### Phase 4A: Pre-War Underground Preparation (4 focuses, Act I)
1. **`YUG_military_intelligence_bureau`** (`21d`, Act I): Sets up intelligence network + `+15` Partisan Readiness.
2. **Choice (Non-exclusive OR Soft-Exclusive Convergence — Designer's Call: Soft-Exclusive opening converging at `YUG_unified_resistance_command` so player chooses their flavor lead!)**:
   - **`YUG_ravna_gora_network`** (`21d`, Mihailović Royalist Cadre, Event `yug_lfr.13`): Boosts Allied Cairo/SOE airdrop volume, intel gain, and counter-sabotage.
   - **`YUG_novj_liberation_front`** (`21d`, Tito's NOVJ Partisan Front, Event `yug_lfr.14`): Boosts Proletarian Brigade combat stats, Free Republic uprising strength, and `yug_partisan_score` gain.
3. **`YUG_unified_resistance_command`** (`21d`, `available_if_capitulated = yes`): Bridges pre-war prep into full Act II Partisan warfare; unlocks the **Strategic Resource Sabotage** and **Free Republic Uprising** decision mechanics even if taken right after capitulation!

#### Capitulation Transition (`on_capitulation` in `LFR_YUG_on_actions.txt`)
- Guarded with one-time country flag `yug_first_capitulation_done` (prevents duplicate firing if any Free Republic pocket later falls again!):
  - Fires dramatic Event **`yug_lfr.19` ("Belgrade Falls — Into the Mountains!")**:
    - Grants baseline **underground offsite workshops** (`+3` offsite MIL, `+2` offsite CIV) **plus** bonus offsite MILs/stockpiles for every Pre-War Underground Cache buried in Act I (`yug_cached_depots`).
    - Sets `yug_partisan_war_active = yes`, sets `yug_partisan_readiness = 65` (minimum floor so the player can strike immediately!).
    - Awards Act I survival milestone `yug_partisan_score` (`+15` if held past May 1, 1941; `+30` if held past June 1, 1941; `+45` if held past July 1, 1941!).
    - Unlocks Act II bottom-row Partisan Operations on the **12-Button Balkan Ops Board** and switches the Banovina Council Inlay Partisan readiness heartbeat into wartime overdrive (`+10` / month while capitulated & at war!).

#### Phase 4B: Active Partisan War Focuses (17 focuses — ALL `available_if_capitulated = yes`)
Organized in 3 interwoven sub-tracks leading to `YUG_unbroken_balkan_spirit`:
- **Track 4B-1 — Allied/SOE Airdrops & Offsite Workshops**:
  - `YUG_soe_cairo_liaison` (`+2` offsite MIL, Allied infantry/support airdrop), `YUG_allied_airdrop_beacons` (unlocks repeatable Allied supply drop decision), `YUG_captured_weapons_depots` (`+2` offsite MIL, `equipment_capture_factor +0.15`), `YUG_dinaric_partisan_hospitals` (`experience_loss_factor -0.20`, `army_morale_factor +0.08`).
- **Track 4B-2 — Strategic Sabotage & Rail War (On-Map `state_target` Decisions!)**:
  - `YUG_hinterland_rail_sabotage` (unlocks on-map sabotage of Axis-occupied `YUG` core rail arteries), `YUG_mineral_denial_cells` (unlocks high-value resource denial strikes on `142` Macedonia 600 Chromium, `141` Montenegro 400 Aluminium, `134` Bosnia 105 Aluminium, `432` Lower Styria 200 Steel), `YUG_night_ambush_doctrine` (`land_night_attack +0.15`, `army_speed_factor +0.08`), `YUG_operational_intel_rings` (grants Allied intel / radar disruption on Axis Balkan states).
- **Track 4B-3 — Free Republic Uprisings & Proletarian Brigades ("Seven Enemy Offensives")**:
  - `YUG_proletarian_assault_brigades` (unlocks elite **Proletarian Partisan Brigade** template + buffs `special_forces_attack/defence`, `no_supply_grace`, `out_of_supply_factor`),
  - **`YUG_uzice_republic_uprising`** (unlocks Free Republic Uprising #1 in **Western Serbia `435`** — 25 VP, 1 supply hub),
  - **`YUG_montenegro_july_uprising`** (unlocks Free Republic Uprising #2 in **Montenegro `141`** — 26 VP),
  - **`YUG_neretva_counter_doctrine`** (unlocks Free Republic Uprising #3 in **Herzegovina `431`** — 10 VP + bridge demolition ambush buff),
  - **`YUG_bihac_avnoj_republic`** (unlocks Free Republic Uprising #4 in **Bosnia `134`** — 92 VP, 2 supply hubs, peak climax uprising!),
  - `YUG_sutjeska_breakout_doctrine` (evacuation survival bonus: `+30%` retreat speed / `-25%` encirclement attrition, boosts `yug_partisan_score` on surviving an Axis counter-offensive!),
  - `YUG_balkan_liberation_radio` (`+15` Partisan Score, war support & Allied morale boost) → **`YUG_unbroken_balkan_spirit`** (capstone: `+25` Partisan Score + permanent Balkan Partisan legacy bonus!).

#### Exact Mechanics of Active On-Map Sabotage & Free Republic Uprisings (Engine-Safe!)

1. **Targeted On-Map Sabotage Decisions (`state_target = yes`, `on_map_mode = map_and_decisions_view`)**:
   - Filters strictly to `is_core_of = YUG` states controlled by an enemy (`controller = { has_war_with = YUG }`), replacing the buggy random-Europe sabotage decision!
   - Costs `20 PP` + `35 Partisan Readiness` (per-state cooldown 90 days via state flag).
   - Applies verified state dynamic modifier **`yug_lfr_partisan_sabotage_state`** for 90 days:
     - `local_supplies = -0.35`
     - `local_resources_factor = -0.45` (verified! Directly cripples Axis Macedonian Chromium `142` & Montenegrin Aluminium `141`!)
     - `local_factories = -0.35`
     - `state_production_speed_buildings_factor = -0.35`
     - `attrition = 0.15`
     - `army_speed_factor_for_controller = -0.20`
   - Plus explicit `damage_building` (`infrastructure` damage 2, `rail_way` / `arms_factory` damage 1 where present) and `+10 yug_partisan_score` + `+15` Army XP!

2. **Playable "Free Republic" Uprising Loop (Engine-Safe VP & Supply Rules)**:
   - **Eligible Single States (all safely < 114.8 VP = 20% surrender threshold)**:
     - `435` Western Serbia (**Užice Republic**, 25 VP, 1 supply hub)
     - `141` Montenegro (**July 13 Uprising**, 26 VP)
     - `431` Herzegovina (**Neretva Redoubt**, 10 VP)
     - `134` Bosnia (**Bihać / AVNOJ Republic**, 92 VP = 16.0%, 2 supply hubs)
   - **Strict Anti-Uncapitulation Guard**:
     - Global country flag `yug_free_republic_active` allows **at most ONE Free Republic uprising active at any time** (plus trigger `NOT = { any_owned_state = { is_controlled_by = YUG } }` or controlled VP check, guaranteeing `YUG` never crosses 114.8 VP / 20%!).
     - Each state can be raised once (`fire_only_once = yes` per state uprising decision), giving up to **4 thrilling staged mountain uprising battles**!
   - **What Happens When You Launch a Free Republic Uprising**:
     1. Costs `25 PP` + `45 Partisan Readiness`; sets `yug_free_republic_active`.
     2. Flips target state controller to `YUG` (`set_state_controller = YUG`) — *only if* enemy currently holds the state and has no unbreakable encirclement guard issue (builder verifies exact province-controller edge cases in-game!).
     3. Applies state dynamic modifier **`yug_lfr_free_republic_state`** (120 days, `enable = { controller = { original_tag = YUG } }`): `local_supplies = 0.60`, `attrition = -0.30`, `army_defence_factor = 0.20`, `max_dig_in_factor = 0.15`.
     4. Grants country timed spirit **`yug_lfr_partisan_pocket_supply_idea`** (90 days): `no_supply_grace = 240`, `out_of_supply_factor = -0.55`, `supply_consumption_factor = -0.35` — ensuring your Partisan Brigades fight at full lethal effectiveness even when completely surrounded by Axis forces!
     5. Spawns **3 veteran Proletarian Partisan Brigades** (`create_unit`, 60% XP, 100% equipment — **+1 bonus brigade** if you buried an Act I Underground Cache in that state!) directly inside the Free Republic for genuine player micro!
     6. Activates a **45-Day Timed Survival Mission** (`yug_mission_hold_free_republic` — *"Survive the Axis Anti-Partisan Offensive"*):
        - **If `YUG` still controls at least 1 province / the state when the 45-day timer completes** (OR clicks the manual **"Tactical Breakout & Evacuate Cadres"** decision after 20+ days): awards **`+25 yug_partisan_score`**, `+35` Army XP, `+2,000` captured Axis rifles, `+150` support equipment, clears `yug_free_republic_active`, and triggers a clean narrative event (*"Cadres Evacuated Across the Gorge"*).
        - **If Axis crushes the pocket early**: clears `yug_free_republic_active` cleanly, still awards `+10 yug_partisan_score` ("Heroic Stand — Axis Forces Diverted from Barbarossa!"), and lets the player prepare the next Free Republic!

---

### 5.6 Pillar 5 — Joint `YUG`–`GRE` Balkan Shield → `SOV` Co-op Handoff Climax (~16 focuses)

**Crucial Fix:** Completely removes the existing mutual exclusion between `YUG_balkan_entente_shield` (Greece/Allies) and `YUG_pan_slavic_technical_accord` (USSR)! Instead, Pillar 5 flows chronologically from **5A (1936–1941 Joint War with Greece & Allies)** directly into **5B (1941+ Soviet Radio Link → `SOV` Co-op Handoff Climax, all `available_if_capitulated = yes`)**.

#### Track 5A: Joint `YUG`–`GRE` "Yugo War" & Allied Support (8 focuses, Act I)
1. `YUG_balkan_diplomatic_shield` (`14d`): Opener — diplomatic prep & opinion boosts with `GRE`, `ENG`, `FRA`, `SOV`.
2. `YUG_balkan_entente_shield` (`21d`, Event `yug_lfr.15` — mutual `GRE` + `YUG` pact): Grants joint defense idea `yug_lfr_balkan_entente_idea` to `YUG` **and** a reciprocal buff (`yug_lfr_gre_brotherhood_idea`: `+5%` mountain defense, `+10%` entrenchment speed, `+10%` planning speed when allied with `YUG`) to `GRE`!
3. **`YUG_salonika_corridor_accord`** (`21d`): Fortifies & improves rail/supply in `142` North Macedonia (connecting directly to `GRE`'s `145` Thessaloniki!), gives both `YUG` and `GRE` `+25` Army XP + fuel, and unlocks the joint war decision **`yug_dec_joint_vardar_counterstrike`** (when both `YUG` and `GRE` are at war with Axis, fires a 90-day joint combat surge on both nations!).
4. `YUG_british_war_mission` (`21d`): Unlocks British arms convoys & Cairo liaison.
5. `YUG_adriatic_allied_airfields` (`21d`): Air bases + radar + Allied air XP in `128`/`141`.
6. `YUG_joint_mediterranean_staff` (`21d`): Shared Allied planning & coordination (`coordination_bonus`, `land_reinforce_rate`).
7. `YUG_safeguard_albania` (`21d`): Combat bonus vs. `ITA` + southern flank forts in `140` Kosovo / `141` Montenegro to help `GRE` collapse Italian Albania!
8. `YUG_allied_balkan_command` (`21d`): Act I Allied apex — boosts both `YUG` & `GRE` war support, CP gain, and supply consumption during the 1941 Axis onslaught!

*(Designer's Call — marked for user check: Keep all `YUG`–`GRE` hooks triggered cleanly from `YUG` files scoping `GRE = { ... }`, without editing `GRE`'s 156-focus tree, EXCEPT optionally adding 1 small mirror decision in `LFR_decisions_GRE.txt` if desired. Defaulting to `YUG`-side-only scoping avoids breaking `GRE`'s already-verified 156-focus layout.)*

#### Track 5B: Soviet Radio Link & `SOV` Co-op Handoff Climax (8 focuses — ALL `available_if_capitulated = yes`)
1. `YUG_pan_slavic_technical_accord` (`21d`, `available_if_capitulated = yes`): Establishes Belgrade–Moscow military liaison (`SOV` artillery/support shipment; also unlocks pre-war if player wants early `SOV` tech synergy!).
2. `YUG_soviet_artillery_mission` (`21d`, `available_if_capitulated = yes`): Grants `SOV` artillery/rocket bonuses + `katyusha` research synergy.
3. `YUG_stavka_radio_cipher` (`21d`, `available_if_capitulated = yes`): Connects Yugoslav Partisan HQ directly to Stavka; adds `+15` `yug_partisan_score` and shares Balkan Axis intel with `SOV` (`+10` `sov_partisan_readiness` clamped `0..100` if `SOV` is at war!).
4. `YUG_eastern_airdrop_corridor` (`21d`, `available_if_capitulated = yes`): Soviet night supply drops to Yugoslav Partisans (`+2,000` rifles, `+150` pack artillery, `+15` Partisan Readiness, `+1` offsite MIL).
5. `YUG_red_army_deep_battle` (`21d`, `available_if_capitulated = yes`): Doctrine exchange (`breakthrough_factor`, `army_org_regain`) + `+10` `yug_partisan_score`.
6. `YUG_first_yugoslav_brigade_ussr` (`21d`, `available_if_capitulated = yes`, requires `SOV` exists & not at war with `YUG`): Forms the historical **1st Yugoslav Volunteer Brigade** inside `SOV` territory (ready for Barbarossa!).
7. `YUG_partisan_intelligence_dossier` (`21d`, `available_if_capitulated = yes`): Delivers Axis Balkan OOB & mountain-warfare dossiers to Stavka (`+50` Army XP & `+40` CP to `SOV`, `+15` `yug_partisan_score`).
8. **Capstone: `YUG_transfer_command_to_stavka` (`14d`, `available_if_capitulated = yes`, available once `has_capitulated = yes` OR `SOV = { has_war_with = GER }`)**:
   - Fires the **Act III Climax Event `yug_lfr.20` ("Marshal Tito & the Balkan Cadre Report to Stavka")**, reading `yug_partisan_score` and awarding a **3-Tier Scaled `SOV` Co-op Package** (100% defined in `LFR_ideas_YUG.txt` & `LFR_scripted_effects_YUG.txt`, **ZERO edits to `LFR_SOV*`**):

| `yug_partisan_score` Tier | Spirit Granted to `SOV` (in `LFR_ideas_YUG.txt`) | Material / Force Payoff to `SOV` |
|---|---|---|
| **Tier 1 — Balkan Vanguard (`0–49`)** | `yug_sov_coop_legacy_t1`: `land_night_attack +0.05`, `special_forces_defence_factor +0.05`, `supply_consumption_factor -0.03`, `army_org_regain +0.04` | `+2` offsite MIL, `+1` offsite CIV, `+40` Army XP, `+30` CP, `+40k` manpower, 1 veteran Yugoslav Volunteer Brigade in `SOV` |
| **Tier 2 — Heroes of the Dinaric Alps (`50–99`)** | `yug_sov_coop_legacy_t2`: `land_night_attack +0.08`, `special_forces_attack_factor +0.06`, `special_forces_defence_factor +0.08`, `supply_consumption_factor -0.05`, `breakthrough_factor +0.04`, `army_org_regain +0.06` | `+4` offsite MIL, `+2` offsite CIV, `+75` Army XP, `+50` CP, `+80k` manpower, 2 veteran Yugoslav Volunteer Brigades in `SOV`, `+15` clamped `sov_partisan_readiness` |
| **Tier 3 — Unbroken Flame of the Balkans (`100+`)** | `yug_sov_coop_legacy_t3`: `land_night_attack +0.12`, `special_forces_attack_factor +0.10`, `special_forces_defence_factor +0.12`, `supply_consumption_factor -0.08`, `breakthrough_factor +0.06`, `army_org_regain +0.08`, `attrition -0.06` | `+6` offsite MIL, `+3` offsite CIV, `+120` Army XP, `+75` CP, `+120k` manpower, 3 veteran Yugoslav Volunteer Brigades in `SOV`, `+25` clamped `sov_partisan_readiness`, **plus persistent low-intensity Axis Balkan disruption (`yug_lfr_persistent_partisan_drain`) on occupied `YUG` cores** |

   - **Climax Event Choices (`yug_lfr.20`)**:
     - **Option A (MP Co-op Handoff — Standard)**: Delivers the full Tier 1/2/3 boost to `SOV` + **transfers battle-hardened Partisan Generals (`YUG_josip_broz_tito`, `YUG_koca_popovic`, `YUG_peko_dapcevic`, `YUG_arso_jovanovic`) to `SOV` via `set_nationality = SOV`** + parks `YUG` cleanly for the player to hot-join `SOV` Co-op!
     - **Option B (Stay & Keep Fighting as Balkan Partisan Support)**: Delivers the full Tier 1/2/3 boost to `SOV` while keeping generals on `YUG` so a player who wants to keep clicking sabotage/uprisings on `YUG` can do so!
     - **Option C (SP-Only Tag Switch, `trigger = { SOV = { is_ai = yes } }`)**: Delivers the full boost + transfers generals + executes `SOV = { change_tag_from = YUG }` so even a **singleplayer** `YUG` player seamlessly takes over `SOV`!

---

### 5.7 Upgrades & Bug Fixes to Existing `YUG` UI Panels & Scripts

1. **Banovina Council Inlay (`yug_banovina_council_inlay_window.txt` + `LFR_YUG_on_actions.txt`)**:
   - **Fix Ping-Pong Exploit**: Clicking `Fortify` or `Mobilize` switches a **persistent sector stance idea** (e.g., `Fortify` = `+6%` dig-in / `+10%` bunker speed; `Mobilize` = `+6%` training speed / `+5%` org regain) with a 60-day stance lock and **NO instant free CP/XP burst**. Instead, `on_monthly_YUG` grants `+6` sector meter while in active stance (and `+10` Partisan Readiness / month while capitulated & at war!).
   - Display `yug_partisan_score` cleanly on the inlay tooltip/status line so the player can track their Act III Tier 1/2/3 progress live!
2. **12-Button Balkan Ops Board (`LFR_YUG_balkan_ops_scripted_gui.txt`)**:
   - **Fix Day-1 Unlock Bug**:
     - **Top Row (Ops 1–6 — Act I Balkan War Ops)**: Rupnik Alert, Danube Bridges, Vardar Ambush, Dinaric Redoubt, April Sky, Salonika Corridor — gated to their Pillar 3/5A focuses + `NOT = { has_capitulated = yes }`.
     - **Bottom Row (Ops 7–12 — Act II Partisan & Stavka Ops)**: Repurposed for the active Partisan War (**all usable while capitulated!**):
       - Op 7 (*Neretva Ambush*), Op 8 (*Sutjeska Breakout*), Op 9 (*Adriatic Supply Interdiction*), Op 10 (*Macedonian Chrome Denial*), Op 11 (*Belgrade Underground Strike*), Op 12 (*Stavka Combined Signal*) — gated to Pillar 4B focuses / `has_capitulated = yes` or `surrender_progress > 0.25`, awarding real partisan combat buffs + `+10 yug_partisan_score` each!
3. **Division Spawner Guard Fix (`LFR_scripted_effects_YUG.txt`)**:
   - Replace every unguarded `else = { capital_scope = { create_unit = ... } }` in `yug_lfr_spawn_dinaric_mountaineer_division`, `yug_lfr_spawn_royal_guard_division`, and `yug_lfr_spawn_proletarian_assault_division` with an explicit `any_controlled_state` check + equipment-stockpile fallback when capitulated!
4. **Special Projects & Raids Continuity (`LFR_YUG_projects.txt`, `LFR_YUG_raids.txt`)**:
   - Verify all 6 Special Projects and 6 Raids map cleanly to focus IDs retained in the ~100-focus tree (zero orphaned focus triggers!).
5. **Mandatory QoL UI Auto-Sync**:
   - Run `python tools/sync_qol_ui.py` after finalizing `LFR_focus_YUG.txt` so both `common/scripted_effects/LFR_qol_ui_effects.txt` and `common/scripted_localisation/LFR_qol_ui_focus_loc.txt` are 100% synchronized.

---

## 6. Calls Made by Designer (For User Review)

These calls were settled cleanly to keep the design sharp and aligned with LFR constraints — the user can override any of them before we move to implementation planning:

1. **All `YUG`–`GRE` Synergy Scoped From `YUG` Files Only**: Rather than modifying `GRE`'s recently finalized 156-focus tree (`LFR_focus_GRE.txt`), `YUG`'s focuses and joint decisions scope `GRE = { ... }` directly to grant mutual buffs, XP, and shared Vardar–Salonika defense bonuses. *(Can easily add 1–2 mirror decisions in `LFR_decisions_GRE.txt` if desired.)*
2. **Air Bases Added via Early Act I Focuses (Not `history/states/*`)**: Avoids touching `history/states/*` (which the user may edit in parallel) while ensuring `YUG` has functional airfields in `136`, `134`, `128`, `142` well before April 1941.
3. **Max 1 Active Free Republic Uprising at a Time**: Hard-guards against accidental un-capitulation (`134 + 141 = 118 VP > 114.8 VP`), while allowing up to 4 sequential staged uprisings (`435` Užice → `141` Montenegro → `431` Neretva → `134` Bihać).
4. **Spanish Civil War ("Španci") Volunteers Included as Optional 2-Focus Branch**: Gives the `YUG` player exciting pre-1939 micro & commander leveling (historical Yugoslav SCW veterans) with a graceful fallback if `SPD` has already fallen.
5. **Singleplayer-Friendly Bonus Option in Climax Event (`yug_lfr.20`)**: Primary option is MP-safe Boost + Commander Transfer + Hotjoin `SOV` Co-op; adds an automatic SP-only `change_tag_from = YUG` option when `SOV = { is_ai = yes }`.
6. **Pruned 1944–1945 Postwar Filler**: Removed late-war liberation/Trieste/postwar-reconstruction focuses from Pillars 1, 2, 3, and 5 so the unified tree sits cleanly at ~100 high-impact focuses instead of 152 bloated ones.

---

## 7. What's Left to the Builder

The implementation planner & builder have full freedom on the following execution details within the constraints above:
- Exact focus `x`/`y` grid coordinates across all 5 pillars (must pass `check_focus_grid.py` with `dx >= 2`, zero overlap, organic diamond-honeycomb silhouette, and updated `yug_banovina_council_inlay_window` `x`-position).
- Exact sprite assignments per focus/idea/decision from verified sprites in `LFR_YUG.gfx` / vanilla (`lfr_quick_check.py --sprites` = 0 errors).
- Exact English localisation text in `localisation/english/LFR_YUG_overhaul_l_english.yml` (UTF-8 with BOM, **zero `*_desc` flavor text**, event `.d` texts and functional `*_tt` tooltips only, verified with `check_loc.py`).
- Exact numeric tuning of individual focus bonuses/costs within the 1936–1941 ~1,700-day Act I budget and BFFU/LFR balance envelope.
- **Pre-shipping / Live Verification Probes** (3 HOI4 1.20 engine behaviors that must be verified in-game):
  1. Confirm `YUG` can send volunteers to `SPD` after `set_rule = { can_send_volunteers = yes }` in LFR's SCW setup.
  2. Confirm a capitulated `YUG` (`has_capitulated = yes`) raising a single-state Free Republic pocket (`435` / `141` / `431` / `134`) stays capitulated, spawns usable brigades, and receives functional supply with `yug_lfr_free_republic_state` + `yug_lfr_partisan_pocket_supply_idea`.
  3. Confirm `set_nationality = SOV` preserves leveled XP and traits for `YUG_josip_broz_tito`, `YUG_koca_popovic`, `YUG_peko_dapcevic`, `YUG_arso_jovanovic` cleanly without errors in `error.log`.
