# LFR Hungary (`HUN`) — „Die Kronen-Sanduhr“ (The Crown Hourglass) Focus Tree Redesign

- **Date:** 2026-12-15
- **Target Country:** Kingdom of Hungary (`HUN`) — Historical Axis Minor (LFR `1.20.*` Europe Map)
- **Selected Approach:** Approach 1 — **The Crown Hourglass** (*Cascading 2-Stage 3-Way Unified Tree*)
- **Scope:** Full redesign of `LFR_focus_HUN.txt` (`190 → 74` focuses, `5 pillars → 1 unified root`), clean removal of BoP, Crown Council Inlay, and 12-Button Honvéd Ops Board (`7` deleted files), and full rewiring of all retained HUN systems (7 MIOs, 6 Special Projects, 6 Historical Raids, 4 Elite Tank Variants, 3 Core + 3 State Dynamic Modifiers, 5 Industrial Concerns, 33+1 Characters, 13 Events, 3 Decision Categories, EN Localisation).
- **Status:** Reviewed (Builder Check applied — all 6 technical findings resolved) — Ready for User Approval

---

## 1. Intent & Why

LFR's current Hungary (`HUN`) implementation suffers from **Major-grade bloat on an Axis Minor**:
- **190 focuses** (~`4,319` focus days at `FOCUS_POINT_DAYS = 1`, `1.7×` a full 1936–1943 MP match), split into **5 completely disconnected pillars** (`47 / 42 / 40 / 31 / 30` focuses).
- **Zero** overarching 3-way strategic choices — only 8 isolated local 2-way stat swaps that quickly re-merge without defining a real Axis-MP identity.
- Heavy UI/mechanic overhead (Crown Council Inlay, 12-Button Honvéd Operations Board, Balance of Power, 8 Dynamic Modifiers) that makes Hungary tedious rather than crisp for Minor players.

Benchmarking all **9 installed HOI4 MP reference mods** (`FFU`, `BFFU2`, `TFB`, `Hearts of Oak 2`, `LWs`, `WWB`, `SFU`, `HMM2`, `Boogie`) surfaced three proven principles:
1. **FFU's 3-Way Political Identity** (`Monarchists / Status Quo / Arrow Cross`): Sharp, memorable risk–reward tradeoffs right at the start of the game, with `~71` focuses and `~1,770` days per playthrough.
2. **BFFU2-Ireland & SFU's Structural Unity**: A single connected root (`1` component, `~54–76` focuses) where early choices **cascade** and genuinely restrict or shape later military options.
3. **FFU-Germany's Flexible Center (`Schacht / Todt / Göring`)**: Making the center option (`Horthy Regency`) the balanced strategic bridge while both flanks (`Monarchists` and `Arrow Cross`) offer higher ceilings at the cost of locking out the opposite extreme.

**The Crown Hourglass** synthesizes all three into a fresh, original Axis-Minor focus architecture: **one unified 74-focus tree** (`37` focuses / `1,617` days per run) that merges Hungarian political identity with hard Axis-MP roles across two consequential 3-way decisions, while keeping every strong gameplay asset (`MIOs`, `Special Projects`, `Raids`, `Toldi/Turán/Zrínyi/44M Tas` tanks, clean `Dynamic Modifiers`) and stripping away BoP, Inlay, and Ops-Board clutter.

---

## 2. Goals, Non-Goals & Anti-Goals

### Goals
- Replace `common/national_focus/LFR_focus_HUN.txt` (`190` focuses, `5` disconnected pillars) with **74 focuses** in **1 single-root, 100%-connected vertical Hourglass** (`x = 0..28`, `y = 0..18`, `min dx = 3`).
- Deliver **two consequential 3-way choices** that blend Hungarian politics with Axis-MP roles:
  - **Act II (1936–37, State & Economy):** *Monarchists (Krone & Bauxit)* vs. *Horthy Regency (Flexible Center)* vs. *Arrow Cross (Totaler Krieg)*.
  - **Act IV (1939–41, Wartime Doctrine):** *MKHL Air Shield* vs. *Gyorshadtest Armor Spearhead* vs. *Ostfront Mass Army*, with cascading restrictions (`Monarchists` block *Ostfront Mass*; `Arrow Cross` blocks *MKHL Air*; `Horthy` unlocks all 3 → **7 distinct Axis-MP builds**), plus 1 internal 2-way tactical split inside each doctrine.
- Remove **Balance of Power**, **Crown Council Inlay Window**, and the **12-Button Honvéd Operations Board** completely with zero dangling script/GUI/GFX/loc references.
- Retain and cleanly rewire **all 7 MIOs**, **all 6 Special Projects**, **all 6 Historical Raids**, **all 4 Elite Tank Variant spawners** (`Turán II`, `Zrínyi II`, `Honvéd Tiger I`, `44M Tas`), **3 Core + 3 State Dynamic Modifiers**, **5 Industrial Concerns**, **33 existing Characters + Otto von Habsburg**, **13 streamlined Events**, and **3 clean Decision Categories**.
- Maintain balanced LFR Axis-Minor power parity (`3 → 5` research slots, `~7–12` focus Civs, `~15–24` focus Mils, `~250–600` bonus Aluminium on top of Hungary's 1936 starting `20 Civs / 15 Mils / 940 Aluminium`).
- Achieve **0 errors** across `check_focus_grid.py`, `lfr_quick_check.py --sprites`, `check_loc.py`, `lfr_audit_all_tags.py`, and `validate_hoi4.py`.

### Non-Goals
- Redesigning any other LFR Minor or Major focus tree in this work package (this spec covers `HUN` only; if successful, the Hourglass philosophy can later inform other Minors separately).
- Rebalancing starting 1936 map states, factories, resources, or `LFR_tech_armor_hun.txt` / `tank_chassis_hun.txt` stats.
- Changing Germany's `GER_first_vienna_award` or `GER_second_vienna_award` focuses or Romania's focus tree.
- Creating German (`localisation/german/`) translations.

### Anti-Goals (Hard Constraints — Never Violate)
- **No new `.dds`, `.tga`, or `.png` graphic files.** Reuse only the verified sprites in `interface/LFR_HUN.gfx` plus 2 new `spriteType` aliases in `interface/LFR_HUN.gfx` pointing to existing integrated DoD / GTD Otto von Habsburg `.dds` textures (`Portrait_otto_von_hapsburg.dds` & `portrait_HUN_otto_von_habsburg_small.dds`).
- **Do NOT delete any `.dds`/`.tga` texture files** in `gfx/` or `_removed/` when removing BoP/Inlay/Ops-Board scripts and `.gui`/`.gfx` definitions.
- **No Flavor Descriptions (`*_desc`).** Omit all `*_desc` keys for focuses, decisions, decision categories, ideas, MIOs, SPs, raids, and dynamic modifiers. Only event texts (`hun_lfr.*.d`) and functional tooltips (`*_tt`) are localized.
- **Events First in `completion_reward`.** Every visible `country_event` (plus its immediately paired `custom_effect_tooltip = *_event_tt`) MUST be placed at the very top of its focus `completion_reward` block.
- **Parallel-Session Safety (`AGENTS.md`).** Never modify, stage, or reset unrelated modified/untracked files (`LFR_agency_*`, `LFR_defines.lua`, `00_static_modifiers.txt`, `00_traits.txt`, `infantry.txt`, `00_portraits.txt`, `sync_qol_ui.py`, `docs/specs/*`, `docs/superpowers/specs/2026-12-15-lfr-agency-bffu-mp-design.md`, `gfx/models/lfr_landmarks/*`).
- **Zero Navy Content.** Hungary is landlocked (`0%` naval focuses, dockyards, or naval advisors).
- **No `*_backup` / `*_old` / `*_new` files left in the repo.**

---

## 3. Technical & Engine Constraints

1. **Focus Pacing (`NDefines.NFocus.FOCUS_POINT_DAYS = 1`):** `cost = N` equals exactly `N` in-game days. To match FFU/LFR-GER MP tempo across `37` playable focuses per run (`~1,617` days ≈ 4.4 years continuous, spanning Jan 1936 → 1942 with war/Vienna gates):
   - Fast diplomatic/Trianon pivots: `21d–28d`
   - Standard political/economic/military focuses: `35d–42d`
   - Major industrial/operational pillars: `49d`
   - Research slots & Act capstones: `56d`
2. **Grid Geometry (`lfr-focus-and-country`):**
   - Coordinates span `x = 0..28`, `y = 0..18`, with verified **`min dx = 3`** on every row (exceeding the `dx >= 2` minimum).
   - Zero crossing prerequisite arrows (`Act I → Act II 3-way → Act III Waist → Act IV 3-way → Act V Climax`).
   - `continuous_focus_position = { x = 100 y = 2550 }` (cleanly below `y = 18`).
   - **No `inlay_window` block** inside `focus_tree = { id = HUN_focus ... }`.
3. **External Cross-Reference Safety & QoL UI Sync:**
   - **Gameplay scripts:** Verified `0` non-HUN country/event files reference any `HUN_*` focus ID. `GER_first_vienna_award` transfers state `130` (`Vojvodina`), `GER_end_of_czechoslovakia` transfers `59, 123, 124, 163` (`has_state_flag = SLOVAKIA`), and `GER_second_vienna_award` transfers `154, 155, 156, 301, 429` (`has_state_flag = SECONDVIENNA`).
   - **Conditional Coring (Zero Axis Ally Friction):** `HUN_integrate_vienna_awards` sets flag `hun_vienna_integration_active`, immediately cores every one of the 10 historic states (`59, 123, 124, 130, 154, 155, 156, 163, 301, 429`) currently controlled by `HUN`, and an `on_state_control_changed` hook in `LFR_HUN_on_actions.txt` automatically cores any remaining states from that 10-state set the instant Germany transfers them — never granting premature live cores on Axis ally `ROM`.
   - **QoL UI Plus+ Focus Tracking:** `common/scripted_effects/LFR_qol_ui_effects.txt` and `common/scripted_localisation/LFR_qol_ui_focus_loc.txt` currently list the 190 old `HUN_*` focus IDs (while `tools/sync_qol_ui.py` & `LFR_qol_ui_research_loc.txt` are owned by a parallel session). We will **surgically update ONLY the `HUN_focus` sections** in `LFR_qol_ui_effects.txt` and `LFR_qol_ui_focus_loc.txt` to match the 74 new IDs, leaving `tools/sync_qol_ui.py` and `LFR_qol_ui_research_loc.txt` completely untouched.
4. **Building & Special Project Facility Cap Guards (`state_max = 1`):**
   - In HOI4 1.20 (`common/buildings/00_buildings.txt`), `nuclear_facility`, `air_facility`, and `land_facility` share `state_max = 1` (`group_by = special_project_facility`). Every facility spawn therefore uses a **unique core state** (`nuclear_facility` → **`201` Alföld**; `air_facility` → **`254` Budapest**; Gyorshadtest `land_facility` → **`200` Győr**; Ostfront `land_facility` → **`427` Northern Hungary**) and checks that the state has `0` existing facilities of any type before spawning. All factories/radars/airbases/bunkers similarly guard against slot/level caps.
5. **Localisation:** UTF-8 with BOM (`EF BB BF`), `l_english:` header, zero Vanilla key collisions in `localisation/english/LFR_HUN_overhaul_l_english.yml`.
6. **Verified Vocabulary:** All modifiers reused from verified `LFR_HUN_dynamic_modifiers.txt`, `LFR_ideas_HUN.txt`, and `targeted_modifier = { tag = SOV attack_bonus_against = 0.10 }`. Every sprite verified against `interface/LFR_HUN.gfx` (`74` unique sprites, `0` missing, `0` duplicates).

---

## 4. Approaches Considered

| Approach | Summary | Trade-offs | Decision |
| :--- | :--- | :--- | :--- |
| **1. The Crown Hourglass** | Single-root vertical hourglass (`74` focuses, `1` component): Act I Start → Act II 3-Way Regime/Eco (*Monarchists / Horthy / Arrow Cross*) → Act III Shared Győr/Trianon/Vienna Waist → Act IV 3-Way Wartime Doctrine (*MKHL Air / Gyorshadtest Armor / Ostfront Mass*) with cascading gating (`Horthy` = flexible center, flanks block opposite extreme → **7 builds**) → Act V Greater Hungary Climax. | Two strategic decision moments instead of one; slightly wider than a single-branch hidden tree, but highest replayability, unmistakable vertical story, zero crossing lines, and organic homes for all MIOs/SPs/Raids/Tanks. | **Selected by user** |
| **2. Total Tri-Path Commitment** | Immediate 3-way split (`Habsburg+Air` / `Horthy+Tanks` / `Szálasi+Ostfront`) using `allow_branch` to hide the 2 unchosen paths (~`40` visible focuses). | Maximum simplicity on screen, but completely rigid (no *Horthy + Air* or *Arrow Cross + Tanks*) and leaves 2/3 of Hungary's tanks/SPs/raids locked out per run. | Rejected |
| **3. Interlocking Dual-Spine Web** | Two parallel cross-linked 3-way spines (State/Eco with FFU-Todt hybrid center + Military Doctrine) converging into 9 custom synergy keystones. | Maximum `3 × 3 = 9` build freedom, but wider horizontal layout and softer strategic commitment since every regime mixes freely with every military role. | Rejected |

---

## 5. Complete Architecture: „Die Kronen-Sanduhr“ (74 Focuses)

### 5.1 Visual Hourglass Topology & Cascading 7-Build Matrix

```text
                        [ACT I: y=0..1 | 3 Focuses | 98d]
                              (14,0) Buda Regency
                             /                   \
             (11,1) Secret Rearmament     (17,1) Eco Stabilization
                    \_____________________ _____________________/
                                          v
              [ACT II: y=2..6 | 3-Way Mutex | 3×9 = 27 Focuses | 413d/path]
       (4,2) MONARCHISTS          (14,2) HORTHY REGENCY       (24,2) ARROW CROSS
     (1-2-3-2-1 Diamond)           (1-2-3-2-1 Diamond)        (1-2-3-2-1 Diamond)
     Alu/Civ/Research/Stab         Balanced/Eff-Cap/Vitéz     -CG/Mils/+MP/+10% SOV
       (4,6) Capstone               (14,6) Capstone            (24,6) Capstone
                    \_____________________|_____________________/
                                          v
              [ACT III: y=7..10 | Shared Waist | 12 Focuses | 497d]
                           (14,7) Renounce Trianon (Bled)
                     Győr Program | Berlin–Budapest | Honvéd Staff
                  Csepel | 4th Slot+NucFac | Vienna Cores | Rail | Board
                     Mobilize Győr | Resource Clearinghouse | Directives
                    /_____________________|_____________________\
                                          v
              [ACT IV: y=11..15 | 3-Way Mutex + Cascading Gate | 3×9 = 27 | 371d/run]
     (4,11) MKHL AIR SHIELD      (14,11) GYORSHADTEST        (24,11) OSTFRONT MASS
     [Blocks: Arrow Cross]       [Allowed: ALL 3]            [Blocks: Monarchists]
     2-Way: Bf-109 vs WM-23      2-Way: Turán vs Tiger       2-Way: DiGÉP vs Assault
     AirFac + 3 Air SPs + Raids  LandFac + Tas SP + 4 Tanks  LandFac + Rocket SP + Árpád
       (4,15) RMI Jet               (14,15) 44M Tas            (24,15) 44M Rockets
                    \_____________________|_____________________/
                                          v
              [ACT V: y=16..18 | Greater Hungary Climax | 5 Focuses | 238d]
                          (14,16) Proclaim Greater Hungary
                 5th Research Slot | Szent László Drop | Total Mob
                         (14,18) Bastion of the Carpathian Basin
```

#### Cascading 7-Build Matrix (Enforced via clean `available` gates on Act IV roots)

| Act II Political Regime | MKHL Air Shield (`x=4`) | Gyorshadtest Armor (`x=14`) | Ostfront Mass (`x=24`) |
| :--- | :---: | :---: | :---: |
| **Monarchists** (*Krone & Bauxit*) | ✅ *Bauxite Sky* (Peak Alu/Tech Air) | ✅ *Royal Tech Armor* (Fast `44M Tas`) | ❌ Blocked (`NOT = { has_completed_focus = HUN_strengthen_the_monarchists }`) |
| **Horthy Regency** (*Flexible Center*) | ✅ *István's Wings* (Balanced Air) | ✅ *Royal Hussars* (Historic Mobile) | ✅ *Danube Shield* (2nd Army + Árpád) |
| **Arrow Cross** (*Totaler Krieg*) | ❌ Blocked (`NOT = { has_completed_focus = HUN_empower_the_arrow }`) | ✅ *Iron Spearhead* (Mil-Rush Tiger) | ✅ *Eastern Crusade* (`+10% SOV`, Mass MP) |

---

### 5.2 Complete 74-Focus Specification Table

All coordinates verified numerically (`min dx = 3`, `1` root, `1` connected component, `74` unique sprites from `interface/LFR_HUN.gfx`).

#### Act I — The Crown's Crossroads (`y = 0..1`, 3 Focuses, 98d)

| ID | `(x, y)` | Cost | Icon | Prereq | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_buda_castle_regency` | `(14,0)` | `28` | `GFX_hun_focus_horthy` | *(Root)* | **Event `hun_lfr.1` (first!)**; `+35 PP`, `+5% Stab`. |
| `HUN_secret_rearmament` | `(11,1)` | `35` | `GFX_hun_focus_trianon` | `HUN_buda_castle_regency` | Swap `hun_lfr_treaty_of_trianon_idea` → `hun_lfr_secret_rearmament_idea`; add `hun_lfr_honvedseg` DM; `+25 Army XP`; unlocks baseline Army Chief **`János Vörös`** & Infantry HC **`Gusztáv Jány`** (all 16 generals remain recruited Day 1). |
| `HUN_economic_stabilization` | `(17,1)` | `35` | `GFX_hun_focus_eco_rec` | `HUN_buda_castle_regency` | Add `hun_lfr_gyor_economy` DM; `+2 Civs` (`254`); unlocks 5 Industrial Concerns (`Weiss Manfréd`, `Ganz`, `MÁV`, `MAORT`, `Orion`). |

#### Act II — First 3-Way Choice: „Ungarns Kurs“ (`y = 2..6`, 27 Focuses = 3×9, 413d per path)
*All 3 Act II roots require BOTH `HUN_secret_rearmament` AND `HUN_economic_stabilization`, and are 3-way `mutually_exclusive`.*

**Path 1 (Left, `x = 0..8`): Monarchists — *Krone & Bauxit* (`+7 Civs`, `+2 Mils`, `+350 Alu`, `+12% Research`, `-10% CG`)**

| ID | `(x, y)` | Cost | Icon | Prereq | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_strengthen_the_monarchists` | `(4,2)` | `42` | `GFX_hun_focus_crown_stephen` | Act I both | `-5% Stab`; unlocks **`Pál Teleki`** advisor (plus existing Day-1 `István Bethlen`); adds `hun_lfr_monarchist_court_idea` (`+5% Stab`, `+5% Building Speed`). |
| `HUN_crown_otto_von_habsburg` | `(2,3)` | `49` | `GFX_hun_focus_court` | `HUN_strengthen_the_monarchists` | **Event `hun_lfr.2` (first!)**; promotes `HUN_otto_von_habsburg` (King Ottó II, `oligarchism`); swaps `monarchist_court` → `hun_lfr_apostolic_monarchy_idea` (`+10% Stab`, `+10% PP`, `+15% Non-Core MP`, `+0.02 Compliance`). |
| `HUN_danube_trade_charter` | `(6,3)` | `42` | `GFX_hun_focus_diplo_treaty` | `HUN_strengthen_the_monarchists` | `+3 Civs` (`254, 200, 201`); `+150 Alu` (`254`); Eco DM: `civ_speed +0.08`. |
| `HUN_liberalize_the_economy` | `(0,4)` | `42` | `GFX_hun_focus_civ` | `HUN_crown_otto_von_habsburg` | Adds `hun_lfr_liberal_trade_idea` (`-25%` Economy Law cost, `-6% CG`, `+5% Research`); Eco DM: `buildings_speed +0.05`. |
| `HUN_ajka_bauxite_cartel` | `(4,4)` | `49` | `GFX_hun_focus_aluminium` | `crown_otto` OR `danube_trade` | `+200 Alu` (`200`); `+2 Civs` (`200`); Eco DM: `resources +0.15`, `output +0.04`. |
| `HUN_pengo_gold_standard` | `(8,4)` | `42` | `GFX_hun_focus_pengo` | `HUN_danube_trade_charter` | Eco DM: `consumer -0.04`, `eff_cap +0.08`; `+2 Civs` (`425`), `+2 Mils` (`254`). |
| `HUN_constitutional_suffrage_act` | `(2,5)` | `42` | `GFX_hun_focus_admin` | `liberalize` AND `ajka_bauxite` | `+12% Stab`, `+100 PP`; Eco DM: `eff_gain +0.08`, `pp +0.05`. |
| `HUN_royal_academy_of_sciences` | `(6,5)` | `49` | `GFX_hun_focus_research` | `ajka_bauxite` AND `pengo_gold` | Eco DM: `research +0.07`; `2× 100%` Industry & Electronics tech bonus; `+50 PP`. |
| `HUN_apostolic_danube_commonwealth` | `(4,6)` | `56` | `GFX_hun_focus_unity` | `suffrage` AND `royal_academy` | Eco DM: `eff_cap +0.05`, `output +0.05`, `stability +0.05`; `+10% War Support`. *(Locks out Ostfront Mass in Act IV.)* |

**Path 2 (Center, `x = 10..18`): Horthy Regency — *Ordnung & Balance* (`+4 Civs`, `+8 Mils`, `+150 Alu`, `+13% Eff Cap`, Flexible Center)**

| ID | `(x, y)` | Cost | Icon | Prereq | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_horthy_regency_status_quo` | `(14,2)` | `42` | `GFX_hun_focus_nat_unity` | Act I both | **Event `hun_lfr.3` (first!)**; `+8% Stab`, `+75 PP`; unlocks **`Pál Teleki`** & **`Béla Imrédy`** advisors; adds `hun_lfr_regency_stability_idea` (`+8% Stab`, `+8% PP`, `+5% Eff Gain`). |
| `HUN_order_of_vitez_estates` | `(12,3)` | `42` | `GFX_hun_focus_vitez` | `HUN_horthy_regency_status_quo` | Adds `hun_lfr_order_of_vitez_idea` (`+6% Morale`, `+6% Core Def`, `+8% Conscription Factor`, `-10% Vet Loss`); `+2 Mils` (`201`); unlocks `Vitéz Land Grants` decision. |
| `HUN_national_labour_reform` | `(16,3)` | `42` | `GFX_hun_focus_ind1` | `HUN_horthy_regency_status_quo` | Eco DM: `eff_cap +0.08`, `eff_gain +0.06`; `+2 Civs` (`254, 200`). |
| `HUN_deputy_regent_istvan` | `(11,4)` | `42` | `GFX_hun_focus_tradition` | `HUN_order_of_vitez_estates` | `+8% Stab`, `+50 PP`, `+25 Air XP`; unlocks `István Horthy` advisor. |
| `HUN_rome_protocols_accord` | `(14,4)` | `49` | `GFX_hun_focus_ita_friend` | `vitez` OR `labour_reform` | `+2 Civs` (`425`), `+2 Mils` (`200`), `+150 Alu` (`200`); Eco DM: `mil_speed +0.08`. |
| `HUN_danube_industrial_syndicate` | `(17,4)` | `42` | `GFX_hun_focus_ind2` | `HUN_national_labour_reform` | Eco DM: `output +0.06`, `consumer -0.05`; `+2 Mils` (`427`). |
| `HUN_ludovika_officer_cadre` | `(12,5)` | `49` | `GFX_hun_focus_academy` | `deputy_istvan` AND `rome_protocols` | Army DM: `org +0.05`, `planning +0.10`, `xp +0.10`; `+25 Army XP`; unlocks `Szombathelyi` & `Werth` chiefs. |
| `HUN_regents_balanced_rearmament` | `(16,5)` | `49` | `GFX_hun_focus_mod_ind` | `rome_protocols` AND `industrial_syndicate` | Eco DM: `eff_cap +0.05`, `line_change +0.10`, `resources +0.08`; `+2 Mils` (`254`). |
| `HUN_pillars_of_the_regency` | `(14,6)` | `56` | `GFX_hun_focus_befriend_hun` | `ludovika` AND `balanced_rearmament` | Eco DM: `output +0.04`, `research +0.04`; Army DM: `org_regain +0.06`; `+10% War Support`. *(Unlocks ALL 3 Act IV Doctrines!)* |

**Path 3 (Right, `x = 20..28`): Arrow Cross — *Etatismus & Totaler Krieg* (`+1 Civ`, `+10 Mils`, `+100 Alu`, `-17% CG`, `+2.5% MP`, `+10% SOV`, `-22% Stab`)**

| ID | `(x, y)` | Cost | Icon | Prereq | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_empower_the_arrow` | `(24,2)` | `42` | `GFX_hun_focus_cross` | Act I both | `+15%` Fascism, `+100 PP`, `-5% Stab`; unlocks **`Béla Imrédy`** advisor (Axis economic corporatist). |
| `HUN_march_on_budapest` | `(22,3)` | `49` | `GFX_hun_focus_life_party` | `HUN_empower_the_arrow` | **Event `hun_lfr.6` (first!)**; sets ruling party `fascism` (`Ferenc Szálasi`); `-12% Stab`, `+15% War Support`; adds `hun_lfr_hungarist_etatism_idea` (`-12% CG`, `+12% Mil Speed`, `+10% Civ/Infra Speed`, `-10% Stab`, `-10% PP`). |
| `HUN_gendarmerie_and_paramilitaries` | `(26,3)` | `42` | `GFX_hun_focus_outlaw` | `HUN_empower_the_arrow` | Adds `hun_lfr_paramilitary_levies_idea` (`+2.5% Recruitable Pop`, `+10% Org Regain`, `-15% Training Time`); `+2 Mils` (`426`). |
| `HUN_nationalize_danube_industry` | `(20,4)` | `49` | `GFX_hun_focus_mil` | `HUN_march_on_budapest` | Eco DM: `consumer -0.05`, `mil_speed +0.12`, `output +0.06`; `+3 Mils` (`254, 427`); `-5% Stab`. |
| `HUN_devalue_the_pengo_war_bonds` | `(24,4)` | `42` | `GFX_hun_focus_ind3` | `march` OR `gendarmerie` | `+3 Mils` (`200, 201`), `+100 Alu` (`200`); Eco DM: `conversion -0.25`, `eff_start +0.08`. |
| `HUN_total_labor_conscription` | `(28,4)` | `42` | `GFX_hun_focus_manpower` | `HUN_gendarmerie_and_paramilitaries` | Army DM: `conscription +0.15`; Eco DM: `buildings_speed +0.08`; `+1 Civ` (`201`), `+2 Mils` (`425`). |
| `HUN_war_economy_directorate` | `(22,5)` | `42` | `GFX_hun_focus_dev_hun` | `nationalize` AND `devalue_pengo` | Enacts `war_economy` (or `+100 PP` if already at/above); Eco DM: `output +0.06`; `+10% War Support`. |
| `HUN_hungarist_youth_militias` | `(26,5)` | `49` | `GFX_hun_focus_life_move` | `devalue_pengo` AND `total_labor` | Army DM: `morale +0.08`, `reinforce +0.03`, `training -0.10`; `+40k` Manpower. |
| `HUN_crusade_against_bolshevism` | `(24,6)` | `56` | `GFX_hun_focus_turul` | `war_economy` AND `youth_militias` | Adds `hun_lfr_crusade_bolshevism_idea` (**`targeted_modifier = { tag = SOV attack_bonus_against = 0.10 }`**, `+5% Breakthrough`, `+5% Core Def`, `-5% Stab`). *(Locks out MKHL Air in Act IV.)* |

#### Act III — The Waist: Trianon, Győr & Axis Core (`y = 7..10`, 12 Shared Focuses, 497d)

| ID | `(x, y)` | Cost | Icon | Prereq | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_renounce_trianon` | `(14,7)` | `21` | `GFX_hun_focus_treaty` | OR of 3 Act II Capstones | **Event `hun_lfr.4` (first!)**; removes `hun_lfr_secret_rearmament_idea` / `hun_lfr_treaty_of_trianon_idea`; `+10% War Support`, `+50 PP`. |
| `HUN_announce_the_gyor_program` | `(10,8)` | `49` | `GFX_hun_focus_diosgyor` | `HUN_renounce_trianon` | **Event `hun_lfr.5` (first!)**; `+3 Mils` (`254, 200`), `+2 Civs` (`201`); Eco DM: `mil_speed +0.08`, `output +0.05`; unlocks **`Károly Bartha`** advisor & Győr Decisions category. |
| `HUN_berlin_budapest_accord` | `(14,8)` | `21` | `GFX_hun_focus_ger_mission` | `HUN_renounce_trianon` | **Event `hun_lfr.7` (first!)**; joins Axis (`GER = { add_to_faction = HUN }` if valid); `+100 Alu` (`254`); unlocks Axis Coordination decisions & **`Döme Sztójay`** advisor. |
| `HUN_unveil_the_honved_staff` | `(18,8)` | `42` | `GFX_hun_focus_expand_army` | `HUN_renounce_trianon` | Adds `hun_lfr_mkhl` DM (base `+0.03` Air XP & Mission Eff so never empty); `+25 Army XP`, `+25 Air XP`; unlocks baseline Air Chief **`László Háry`**, `VKF-2` (**`Hermann Pokorny`** + Intel category) & Raid **`HUN_mkhl_belgrade_strike`**. |
| `HUN_weiss_manfred_csepel_works` | `(6,9)` | `42` | `GFX_hun_focus_steel` | `HUN_announce_the_gyor_program` | `+2 Mils` (`254`), `+1 Civ` (`254`); unlocks focus traits & `+400` funds for **Weiss Manfréd Tank** & **MWG Rába** MIOs; unlocks Budapest Hub decision. |
| `HUN_budapest_technical_university` | `(10,9)` | `56` | `GFX_hun_focus_research2` | `HUN_announce_the_gyor_program` | **`+1 Research Slot` (4th Slot!)**; builds `nuclear_facility` in **`201` (Alföld)** (cap-guarded across all 3 facility types) → unlocks **SP `sp_hun_bauxite_synthetic_complex`**; Eco DM: `research +0.04`. |
| `HUN_integrate_vienna_awards` | `(14,9)` | `42` | `GFX_hun_focus_ruthenia` | `HUN_berlin_budapest_accord` | *Available:* controls any of `59, 123, 124, 130, 154, 155, 156, 163, 301, 429` OR `date > 1939.6.1`. **Event `hun_lfr.8` (first!)**; sets `hun_vienna_integration_active` flag, immediately cores all controlled states from the 10-state set (`59, 123, 124, 130, 154, 155, 156, 163, 301, 429` — covering 1st Vienna, `SLOVAKIA` & `SECONDVIENNA`), with auto-coring on future transfer via `on_state_control_changed`; `+2 Civs`, `+2 Mils`, `+60k` Manpower. |
| `HUN_danube_rail_and_air_network` | `(18,9)` | `42` | `GFX_hun_focus_railroad` | `HUN_unveil_the_honved_staff` | Upgrades Budapest–Győr–Miskolc rail/supply; `+2 Airbases` (`254, 427`, cap-guarded); Eco DM: `rail_speed +0.15`; Army DM: `supply -0.05`. |
| `HUN_honved_modernization_board` | `(22,9)` | `42` | `GFX_hun_focus_small_arms` | `HUN_unveil_the_honved_staff` | `2× 100%` Infantry & Artillery tech bonus; `+350` funds to **FÉG Small Arms** & **DiGÉP Artillery** MIOs; Army DM: `org +0.04`, `defence +0.04`. |
| `HUN_mobilize_the_gyor_arsenals` | `(9,10)` | `49` | `GFX_hun_focus_hydro` | `csepel_works` AND `budapest_tech_uni` | `+3 Mils` (`200, 427`), `+100 Alu` (`200`); Eco DM: `eff_cap +0.05`, `output +0.05`; unlocks Győr Hub decision. |
| `HUN_axis_resource_clearinghouse` | `(14,10)` | `42` | `GFX_hun_focus_oil` | `HUN_integrate_vienna_awards` | *(Optional Act III branch — never soft-locks Act IV!)* `+50 Oil` (`425`), `+80 Steel` (`427`), `+100 Alu` (`254`); Eco DM: `synth_speed +0.15`, `resources +0.08`. |
| `HUN_operational_war_directives` | `(19,10)` | `49` | `GFX_hun_focus_intel` | `danube_rail` AND `honved_board` | `+30 Army XP`, `+30 Air XP`, `+40 CP`; unlocks **`Ferenc Szombathelyi`** (defensive Army Chief, fallback unlock for non-Horthy paths); opens Act IV Wartime Doctrines. |

#### Act IV — Second 3-Way Choice: „Kriegsauftrag“ (`y = 11..15`, 27 Focuses = 3×9, 371d per run)
*All 3 Act IV roots require BOTH `HUN_mobilize_the_gyor_arsenals` AND `HUN_operational_war_directives`, are 3-way `mutually_exclusive`, and enforce the cascading Act II restrictions via `available`. Each doctrine contains one 2-way tactical `mutually_exclusive` choice at `y = 12`.*

**Doctrine A (Left, `x = 0..8`): MKHL Air Shield — *Achsen-Air-Controller* *(Monarchists / Horthy; blocks Arrow Cross)***

| ID | `(x, y)` | Cost | Icon | Prereq / Gate | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_doctrine_mkhl_air_shield` | `(4,11)` | `42` | `GFX_hun_focus_mkhl` | Act III both; `NOT = { has_completed_focus = HUN_empower_the_arrow }` | **Event `hun_lfr.9` (first!)**; builds `air_facility` in **`254` (Budapest)** (cap-guarded across all 3 facility types); unlocks Air HC **`Gyula Kádár`** & Raid **`HUN_mkhl_kiev_airfield_strike`**; MKHL DM: `superiority +0.06`, `xp +0.15`. |
| `HUN_dunai_messerschmitt_lines` | `(2,12)` | `42` | `GFX_hun_focus_air_prod` | `doctrine_mkhl`; *Mutex `wm23`* | `+3 Mils` (`200`); adds `hun_lfr_danube_messerschmitt_lines_idea` (mass fighter IC reduction); unlocks **Dunai Repülő** MIO trait & **SP `sp_hun_wm23_ezust_nyil`**; `1× 100%` Light Fighter bonus. |
| `HUN_wm23_ezust_nyil_program` | `(6,12)` | `42` | `GFX_hun_focus_mavag_air` | `doctrine_mkhl`; *Mutex `messerschmitt`* | `+2 Mils` (`254`); adds `hun_lfr_domestic_airframe_lines_idea` (`+8% Agility`, `+5% Air Attack`); unlocks **Dunai Repülő** MIO trait & **SP `sp_hun_wm23_ezust_nyil`**; `1× 125%` Fighter/Heavy Fighter bonus. |
| `HUN_bauxite_airframe_surge` | `(0,13)` | `42` | `GFX_hun_focus_fighter` | `messerschmitt` OR `wm23` | `+200 Alu` (`200, 254`), `+2 Mils` (`425`); MKHL DM: `airbase_speed +0.20`; Eco DM: `output +0.04`. |
| `HUN_zoltan_bay_radar_net` | `(4,13)` | `49` | `GFX_hun_focus_radar` | `messerschmitt` OR `wm23` | Builds Radar in `254` & `200` (cap-guarded); unlocks **SP `sp_hun_zoltan_bay_radar`** & Air Chief **`Kálmán Hardy`**; MKHL DM: `intercept +0.08`, `night -0.08`. |
| `HUN_honved_ground_support_wings` | `(8,13)` | `42` | `GFX_hun_focus_cas` | `messerschmitt` OR `wm23` | Unlocks **Weiss Aviation Bomber** MIO trait, **`István Horthy` Air Chief** slot & Raid **`HUN_mkhl_kharkov_depot_strike`**; `1× 100%` CAS/TAC bonus; MKHL DM: `cas +0.10`, `cas_present +0.10`. |
| `HUN_puma_fighter_aces` | `(2,14)` | `49` | `GFX_hun_focus_fighter2` | `bauxite_surge` AND `zoltan_bay` | MKHL DM: `agility +0.08`, `aces +0.35`, `accidents -0.25`, `training_xp +0.20`; `+40 Air XP`. |
| `HUN_axis_air_controller_hq` | `(6,14)` | `49` | `GFX_hun_focus_air_def` | `zoltan_bay` AND `ground_support` | MKHL DM: `superiority +0.08`, `mission +0.08`, `range +0.10`, `static_aa +0.15`; unlocks Axis Air Liaison decision; `+2 Airbases`. |
| `HUN_rmi_jet_propulsion` | `(4,15)` | `56` | `GFX_hun_focus_wonder` | `puma_aces` AND `air_controller_hq` | Unlocks **SP `sp_hun_danube_jet_turbine`**; `1× 150%` Jet/Air tech bonus; MKHL DM: `attack +0.08`, `defence +0.08`; `+2 Mils` (`254`). |

**Doctrine B (Center, `x = 10..18`): Gyorshadtest Spearhead — *Mobile Panzer-Elite* *(Allowed: ALL 3 Act II Paths)***

| ID | `(x, y)` | Cost | Icon | Prereq / Gate | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_doctrine_gyorshadtest_spearhead` | `(14,11)` | `42` | `GFX_hun_focus_gyorshadtest` | Act III both | **Event `hun_lfr.10` (first!)**; builds `land_facility` in **`200` (Győr)** (cap-guarded across all 3 facility types); unlocks Army Chief **`Henrik Werth`** & Armor HC **`Béla Miklós`**; Army DM: `armor_speed +0.08`, `speed +0.05`, `breakthrough +0.06`. |
| `HUN_domestic_turan_zrinyi_program` | `(12,12)` | `42` | `GFX_hun_focus_tank_prod` | `doctrine_gyorshadtest`; *Mutex `panzer_licenses`* | `+2 Mils` (`254`); adds `hun_lfr_domestic_turan_lines_idea`; unlocks **MÁVAG Heavy** MIO trait; `2× 125%` Medium/Heavy Armor bonus; spawns **`lfr_hun_spawn_turan2_variant`** & **`lfr_hun_spawn_zrinyi_variant`**. |
| `HUN_german_panzer_licenses` | `(16,12)` | `42` | `GFX_hun_focus_mil_deal` | `doctrine_gyorshadtest`; *Mutex `domestic_turan`* | `+2 Mils` (`200`); adds `hun_lfr_german_panzer_license_idea`; unlocks German Tank Blueprints decision & **MÁVAG Heavy** MIO trait; `2× 125%` Armor bonus; spawns **`lfr_hun_spawn_tiger_honved_variant`**. |
| `HUN_raba_mechanized_corps` | `(11,13)` | `42` | `GFX_hun_focus_motorized` | `turan` OR `panzer_licenses` | `+2 Mils` (`200`); `1× 100%` Motorized/Mechanized bonus; Army DM: `org_loss_move -0.12`, `recon +0.10`; `+250` Motorized stockpiled. |
| `HUN_csaba_and_nimrod_support` | `(14,13)` | `42` | `GFX_hun_focus_radio` | `turan` OR `panzer_licenses` | `1× 100%` Armored Car / Mobile AA / Tank Radio bonus; Army DM: `coordination +0.06`, `armor_defence +0.06`. |
| `HUN_gyorshadtest_ukraine_blitz` | `(17,13)` | `49` | `GFX_hun_focus_tanks2` | `turan` OR `panzer_licenses` | Unlocks Raid **`HUN_gyorshadtest_voronezh_raid`**; `+25 Oil` (`425`); Army DM: `armor_attack +0.08`, `river +0.10`, `max_planning +0.08`. |
| `HUN_combined_arms_hussars` | `(12,14)` | `49` | `GFX_hun_focus_comb_arms` | `raba_mech` AND `csaba_nimrod` | Army DM: `org +0.06`, `breakthrough +0.08`, `supply -0.06`; `+2 Mils` (`254`). |
| `HUN_mavag_heavy_assault_regiments` | `(16,14)` | `49` | `GFX_hun_focus_heavy_tank` | `csaba_nimrod` AND `ukraine_blitz` | Army DM: `armor_attack +0.06`, `armor_defence +0.06`, `vet_losses -0.12`; `+500` Weiss Manfréd & MÁVAG MIO funds. |
| `HUN_44m_tas_heavy_medium` | `(14,15)` | `56` | `GFX_hun_focus_mavag_army` | `combined_arms` AND `mavag_heavy` | Unlocks **SP `sp_hun_44m_tas_panther`**; `1× 150%` `44M Tas` bonus; spawns **`lfr_hun_spawn_tas_rocket_variant`**; Army DM: `armor_attack +0.08`, `breakthrough +0.06`; `+2 Mils` (`200`). |

**Doctrine C (Right, `x = 20..28`): Ostfront Mass Army — *Masse, Feuerkraft & Karpaten-Wall* *(Horthy / Arrow Cross; blocks Monarchists)***

| ID | `(x, y)` | Cost | Icon | Prereq / Gate | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_doctrine_ostfront_mass_army` | `(24,11)` | `42` | `GFX_hun_focus_black_legion` | Act III both; `NOT = { has_completed_focus = HUN_strengthen_the_monarchists }` | **Event `hun_lfr.11` (first!)**; builds `land_facility` in **`427` (Northern Hungary)** (cap-guarded across all 3 facility types); Army DM: `conscription +0.15`, `inf_defence +0.06`, `training -0.10`. |
| `HUN_digep_heavy_ordnance` | `(22,12)` | `42` | `GFX_hun_focus_artillery` | `doctrine_ostfront`; *Mutex `assault_shock`* | `+2 Mils` (`427`); unlocks **DiGÉP Artillery** MIO trait & Artillery HC **`Lajos Csatay`**; `2× 100%` Artillery & AT tech bonus; Army DM: `art_attack +0.10`, `art_defence +0.08`. |
| `HUN_honved_assault_shock_corps` | `(26,12)` | `42` | `GFX_hun_focus_at` | `doctrine_ostfront`; *Mutex `digep`* | `+2 Mils` (`201`); unlocks **FÉG Small Arms** MIO trait; `2× 100%` Infantry Weapons & Support bonus; Army DM: `inf_attack +0.10`, `reinforce +0.04`. |
| `HUN_arpad_line_bastion` | `(20,13)` | `42` | `GFX_hun_focus_arpad` | `digep` OR `assault_shock` | Unlocks Árpád Line Fortification decision (`hun_lfr_arpad_bastion`); cap-guarded Carpathian bunkers (`427`); Army DM: `dig_in +0.15`, `dig_in_speed +0.15`. |
| `HUN_ostfront_winter_logistics` | `(24,13)` | `42` | `GFX_hun_focus_winter` | `digep` OR `assault_shock` | Army DM: `winter -0.25`, `cold_acclim +0.30`, `supply -0.08`, `out_of_supply -0.15`; unlocks Winter/Logistics HC **`Elemér Gorondy-Novák`**. |
| `HUN_rongyos_garda_commandos` | `(28,13)` | `49` | `GFX_hun_focus_rongyos` | `digep` OR `assault_shock` | Unlocks Raid **`HUN_rongyos_garda_vinnytsia_sabotage`** & VKF-2 rail-sabotage decision; `1× 100%` Mountain/SF tech bonus; Army DM: `sf_cap +0.12`, `morale +0.08`. |
| `HUN_danuvia_mass_arsenals` | `(22,14)` | `49` | `GFX_hun_focus_fortify` | `arpad_line` AND `winter_logistics` | `+3 Mils` (`254, 427`); unlocks **FÉG Small Arms** & **DiGÉP Artillery** MIO traits (+400 funds each); Eco DM: `output +0.06`; Army DM: `defence +0.06`. |
| `HUN_second_army_don_bend` | `(26,14)` | `49` | `GFX_hun_focus_mountain` | `winter_logistics` AND `rongyos_garda` | Army DM: `attack +0.06`, `org_regain +0.10`, `vet_losses -0.15`; `+80k` Manpower. |
| `HUN_44m_buzoganyveto_rockets` | `(24,15)` | `56` | `GFX_hun_focus_rocketry` | `danuvia_mass` AND `second_army` | Unlocks **SP `sp_hun_44m_buzoganyveto`**; `2× 125%` Rocket/AT/Artillery bonus; Army DM: `art_attack +0.10`, `breakthrough +0.08`; `+2 Mils` (`427`). |

#### Act V — Greater Hungary Climax (`y = 16..18`, 5 Shared Focuses, 238d)

| ID | `(x, y)` | Cost | Icon | Prereq / Gate | Key Gameplay Effects |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `HUN_proclaim_greater_hungary` | `(14,16)` | `35` | `GFX_hun_focus_greater_hun` | OR of 3 Act IV Capstones (`rmi_jet`, `44m_tas`, `44m_buzoganyveto`) | **Event `hun_lfr.13` (first!)**; safety-cores all controlled states in the 10-state historic set (`59, 123, 124, 130, 154, 155, 156, 163, 301, 429`); adds `hun_lfr_greater_hungary_triumph_idea` (`+10% War Support`, `+10% PP`, `+5% Core Attack/Def`); `+100 PP`. |
| `HUN_axis_war_academy` | `(10,17)` | `49` | `GFX_hun_focus_szekely` | `HUN_proclaim_greater_hungary` | **`+1 Research Slot` (5th Slot!)**; Eco DM: `research +0.05`; `+35 Army XP`, `+35 Air XP`. |
| `HUN_szent_laszlo_division` | `(14,17)` | `49` | `GFX_hun_focus_szent_laszlo` | `HUN_proclaim_greater_hungary` | Unlocks Raid **`HUN_szent_laszlo_dnieper_drop`** & `Zoltán Szügyi`; `1× 100%` Special Forces bonus; Army DM: `sf_cap +0.15`, `morale +0.08`. |
| `HUN_total_danube_mobilization` | `(18,17)` | `49` | `GFX_hun_focus_fort_city` | `HUN_proclaim_greater_hungary`; *Available:* `has_war = yes` | `+4 Mils` (`254, 200, 427, 201`); Eco DM: `output +0.08`; Army DM: `reinforce +0.04`; `+60k` Manpower. |
| `HUN_bastion_of_the_carpathian_basin` | `(14,18)` | `56` | `GFX_hun_focus_arpad_legacy` | `war_academy` AND `szent_laszlo` AND `total_mob` | Final Capstone: Army DM `attack +0.05`, `defence +0.06`; Eco DM `eff_cap +0.06`; MKHL DM `mission +0.06`; `+15% War Support`. |

---

### 5.3 Complete 1:1 Advisor & Character Unlock Matrix (`common/characters/LFR_HUN.txt`)

All 16 field generals stay recruited Day 1 in `history/countries/HUN.txt`; focuses gate **only advisor slots** (`available = { ... }`), guaranteeing **every one of the 7 builds has at least 1 Army Chief (`Vörös`), 1 Air Chief (`Háry`), and full cabinet coverage**:

| Character | Advisor Slot | New Unlock Trigger |
| :--- | :--- | :--- |
| `HUN_janos_voros` | Army Chief (Baseline) | `has_completed_focus = HUN_secret_rearmament` *(All 7 builds)* |
| `HUN_gusztav_jany` | High Command (Infantry) | `has_completed_focus = HUN_secret_rearmament` *(All 7 builds)* |
| `HUN_ferenc_szombathelyi` | Army Chief (Defense) | `OR = { has_completed_focus = HUN_ludovika_officer_cadre has_completed_focus = HUN_operational_war_directives }` |
| `HUN_henrik_werth` | Army Chief (Offense) | `OR = { has_completed_focus = HUN_ludovika_officer_cadre has_completed_focus = HUN_doctrine_gyorshadtest_spearhead }` |
| `HUN_bela_miklos` | High Command (Armor) | `has_completed_focus = HUN_doctrine_gyorshadtest_spearhead` |
| `HUN_elemer_gorondy_novak` | High Command (Winter/Logistics) | `has_completed_focus = HUN_ostfront_winter_logistics` |
| `HUN_lajos_csatay` | High Command (Artillery) | `OR = { has_completed_focus = HUN_digep_heavy_ordnance has_completed_focus = HUN_danuvia_mass_arsenals }` |
| `HUN_zoltan_szugyi` | High Command (Special Forces) | `has_completed_focus = HUN_szent_laszlo_division` |
| `HUN_laszlo_hary` | Air Chief (Baseline) | `has_completed_focus = HUN_unveil_the_honved_staff` *(All 7 builds)* |
| `HUN_kalman_hardy` | Air Chief (Air Defense) | `has_completed_focus = HUN_zoltan_bay_radar_net` |
| `HUN_gyula_kadar` | High Command (Air Combat) | `has_completed_focus = HUN_doctrine_mkhl_air_shield` |
| `HUN_istvan_horthy` | Political Advisor / Air Chief | Pol: `has_completed_focus = HUN_deputy_regent_istvan`; Air Chief: `has_completed_focus = HUN_honved_ground_support_wings` |
| `HUN_pal_teleki` | Political Advisor | `OR = { has_completed_focus = HUN_strengthen_the_monarchists has_completed_focus = HUN_horthy_regency_status_quo }` |
| `HUN_bela_imredy` | Political Advisor | `OR = { has_completed_focus = HUN_horthy_regency_status_quo has_completed_focus = HUN_empower_the_arrow }` |
| `HUN_karoly_bartha` | Political Advisor (Armaments) | `has_completed_focus = HUN_announce_the_gyor_program` |
| `HUN_dome_sztojay` | Political Advisor (Axis Liaison) | `has_completed_focus = HUN_berlin_budapest_accord` |
| `HUN_hermann_pokorny` | Political Advisor (VKF-2 Intel) | `has_completed_focus = HUN_unveil_the_honved_staff` |
| `HUN_otto_von_habsburg` | Country Leader *(NEW)* | Promoted by `HUN_crown_otto_von_habsburg` (`GFX_hun_portrait_otto_von_habsburg` / `GFX_hun_idea_otto_von_habsburg`). |

*(Ungated Day-1 advisors/theorists `Gömbös`, `Bethlen`, `Kozma`, `Serédi`, `Bajnóczy`, `Király`, `Varga` remain unchanged.)*

---

## 6. Exact File Deletions, System Cleanup & Rewiring Plan

### 6.1 Files to Delete Completely (BoP, Crown Council Inlay & 12-Button Ops Board — 7 Files)
1. `common/bop/LFR_HUN_bop.txt`
2. `common/focus_inlay_windows/hun_crown_council_inlay_window.txt`
3. `common/scripted_guis/LFR_HUN_honved_scripted_gui.txt`
4. `common/scripted_localisation/LFR_HUN_inlay_scripted_loc.txt`
5. `interface/LFR_HUN_inlay.gui`
6. `interface/LFR_HUN_inlay.gfx`
7. `interface/LFR_HUN_honved_scripted_gui.gui`

*(Keep `interface/LFR_HUN_goals_shine.gfx` intact; add only 2 Otto von Habsburg `spriteType` aliases to `interface/LFR_HUN.gfx` pointing to existing DoD/GTD textures; delete ZERO `.dds`/`.tga` files.)*

### 6.2 Retained Files to Update & Rewire (17 Files)

| File | Exact Changes |
| :--- | :--- |
| `common/national_focus/LFR_focus_HUN.txt` | Full replacement with the 74-focus Crown Hourglass tree (`id = HUN_focus`, no `inlay_window`, `continuous_focus_position = { x = 100 y = 2550 }`). |
| `common/dynamic_modifiers/LFR_HUN_dynamic_modifiers.txt` | Remove `hun_lfr_crown_unity` and `hun_lfr_crown_surge`; keep `hun_lfr_gyor_economy`, `hun_lfr_honvedseg`, `hun_lfr_mkhl`, `hun_lfr_danube_arsenal_hub`, `hun_lfr_arpad_bastion`, `hun_lfr_sabotage_chaos`; prune unused variables. |
| `common/ideas/LFR_ideas_HUN.txt` | Remove all `hun_stance_*`, `hun_gyor_treasury_surge_idea`, `hun_op_1_*..hun_op_12_*`, and unused legacy spirits; keep `treaty_of_trianon`, `secret_rearmament`, `order_of_vitez`, `domestic_turan_lines`, `german_panzer_license`, `domestic_airframe_lines`, `danube_messerschmitt_lines`, `greater_hungary_triumph`, all 5 Industrial Concerns, and add the crisp Act II spirits (`monarchist_court`, `apostolic_monarchy`, `liberal_trade`, `regency_stability`, `hungarist_etatism`, `paramilitary_levies`, `crusade_bolshevism`). |
| `common/scripted_effects/LFR_scripted_effects_HUN.txt` | Remove `hun_lfr_sync_crown_unity`, all `hun_lfr_bop_shift_*`, and all `hun_desk_*` effects; keep clean `hun_lfr_setup_effect` (initializing only active DM variables + `hun_lfr_treaty_of_trianon_idea`, adding NO BoP/inlay/ops vars) and preserve all 4 `lfr_hun_spawn_*_variant` functions intact. |
| `common/scripted_triggers/LFR_scripted_triggers_HUN.txt` | Remove `hun_lfr_honved_op_ready`; keep territorial triggers (`hun_lfr_controls_*`, `hun_lfr_owns_greater_hungary_core`). |
| `common/on_actions/LFR_HUN_on_actions.txt` | Remove `on_monthly_HUN` (inlay meters/treasury/bauxite quota) and `on_weekly_HUN` (crown surge restore); keep `on_startup` and `on_war_relation_added` (firing `hun_lfr.12`), and add a lightweight `on_state_control_changed` hook that auto-cores states `59, 123, 124, 130, 154, 155, 156, 163, 301, 429` once `HUN` controls them while `hun_vienna_integration_active` is set. |
| `common/decisions/categories/LFR_decision_categories_HUN.txt` | Remove `hun_lfr_regency_category` and `hun_lfr_honved_ops_category`; keep 3 clean categories: `hun_lfr_gyor_board_category` (`OR = { has_completed_focus = HUN_announce_the_gyor_program has_completed_focus = HUN_order_of_vitez_estates }`), `hun_lfr_vkf2_intel_category` (`HUN_unveil_the_honved_staff`), `hun_lfr_axis_coordination_category` (`HUN_berlin_budapest_accord`). |
| `common/decisions/LFR_decisions_HUN.txt` | Remove BoP decisions, doctrine respec, and `emergency_munitions_bond`; remove all `hun_crown_unity` / `hun_bauxite_quota` / `hun_treasury_pool` writes; move `hun_dec_vitez_land_grants` into `hun_lfr_gyor_board_category` (so it appears immediately in 1936 on Horthy's path); rewire `csepel_bauxite`, `zala_oil`, `diosgyor_steel`, `danube_hub_budapest`, `danube_hub_gyor`, `vkf2_signal_intercepts`, `rongyos_garda_rail_disruption`, `request_german_tank_blueprints`, `axis_air_controller_liaison`, and `carpathian_arpad_fortification` to new focus IDs. |
| `common/characters/LFR_HUN.txt` + `history/countries/HUN.txt` + `common/country_leader/LFR_HUN_traits.txt` + `interface/LFR_HUN.gfx` | Add `HUN_otto_von_habsburg` (recruited in `history/countries/HUN.txt`), trait `hun_lfr_apostolic_king_trait`, and 2 `spriteType` aliases in `interface/LFR_HUN.gfx` (`GFX_hun_portrait_otto_von_habsburg` → `gfx/leaders/HUN/Portrait_otto_von_hapsburg.dds`, `GFX_hun_idea_otto_von_habsburg` → `gfx/interface/ideas/portrait_HUN_otto_von_habsburg_small.dds`); rewire all 20 advisor unlock hooks per Section 5.3. |
| `common/scripted_effects/LFR_qol_ui_effects.txt` + `common/scripted_localisation/LFR_qol_ui_focus_loc.txt` | Surgically replace **ONLY the `HUN_focus` sections** with the 74 new `HUN_*` focus IDs so MP focus-progress tracking works with `0` `error.log` errors — leaving `tools/sync_qol_ui.py` and `LFR_qol_ui_research_loc.txt` (parallel session) completely untouched. |
| `common/military_industrial_organization/organizations/LFR_HUN_organization.txt` | Rewire the 10 `has_completed_focus` trait unlock triggers to exact Crown Hourglass IDs (base MIOs remain open day 1; Weiss/Rába unlock in Act III, Air/Tank/Infantry/Arty specialist traits unlock in Act IV). |
| `common/special_projects/projects/LFR_HUN_projects.txt` | Rewire all 6 SP `available` focus hooks (`sp_hun_bauxite_synthetic_complex` → `HUN_budapest_technical_university`; `sp_hun_wm23_ezust_nyil` → `HUN_dunai_messerschmitt_lines` OR `HUN_wm23_ezust_nyil_program`; `sp_hun_zoltan_bay_radar` → `HUN_zoltan_bay_radar_net`; `sp_hun_danube_jet_turbine` → `HUN_rmi_jet_propulsion`; `sp_hun_44m_tas_panther` → `HUN_44m_tas_heavy_medium` OR `HUN_german_panzer_licenses`; `sp_hun_44m_buzoganyveto` → `HUN_44m_buzoganyveto_rockets`). |
| `common/raids/LFR_HUN_raids.txt` | Rewire all 6 Raid `available` focus hooks (`belgrade_strike` → `HUN_unveil_the_honved_staff`; `kiev_airfield_strike` → `HUN_doctrine_mkhl_air_shield`; `kharkov_depot_strike` → `HUN_honved_ground_support_wings`; `voronezh_raid` → `HUN_gyorshadtest_ukraine_blitz`; `vinnytsia_sabotage` → `HUN_rongyos_garda_commandos`; `szent_laszlo_dnieper_drop` → `HUN_szent_laszlo_division`). |
| `events/LFR_events_HUN.txt` | Streamline to **13 clean historical events** (`hun_lfr.1`..`hun_lfr.13`), removing all `hun_lfr_bop_shift_*` and inlay variable writes. |
| `localisation/english/LFR_HUN_overhaul_l_english.yml` | UTF-8 with BOM; remove dead BoP/Inlay/Ops-Board/legacy-focus keys; provide crisp EN names for all 74 focuses, 13 events (`.t`, `.d`, `.a`), updated ideas, traits, Otto von Habsburg, decisions, and tooltips — **0 `*_desc` flavor entries**. |

---

## 7. Verification & Zero-Regression Criteria

Before any commit or completion claim, ALL of the following must pass with `0` errors:
1. **Grid & Graph Integrity:** `python .agents/skills/lfr-focus-and-country/scripts/check_focus_grid.py common/national_focus/LFR_focus_HUN.txt` → `74` focuses, `0` overlaps (`min dx >= 2`), `0` missing prerequisites/mutexes, `0` cycles, `1` connected component.
2. **7-Build Reachability Audit (Python check):** Simulate all 7 valid `(Act II × Act IV)` builds + both Act IV sub-choices (`14` terminal build variants) and assert:
   - `HUN_renounce_trianon`, `HUN_budapest_technical_university` (4th slot), `HUN_proclaim_greater_hungary`, `HUN_axis_war_academy` (5th slot), and `HUN_bastion_of_the_carpathian_basin` are reachable in **14/14** variants.
   - All 6 SPs, 6 Raids, 7 MIO focus traits, 4 Elite Tank Variants, and 18 Character unlock hooks match existing focus IDs (`0` broken `has_completed_focus` references anywhere in `common/` or `events/`).
   - Zero references remain in the entire repo to deleted BoP/Inlay/Ops-Board IDs (`hun_lfr_bop`, `hun_crown_council`, `hun_honved_`, `hun_desk_`, `hun_inlay_`, `hun_crown_unity`, `hun_treasury_pool`, `hun_bauxite_quota`).
3. **Syntax, Modifiers & Sprites:** `python .agents/scripts/lfr_quick_check.py --changed --sprites` → `Errors=0`.
4. **Localisation:** `python .agents/skills/lfr-localisation/scripts/check_loc.py localisation` → `Errors=0`, `0` missing keys for all 74 focuses/ideas/events/decisions, `0` new `*_desc` flavor entries.
5. **Repo-Wide Audit:** `python .agents/scripts/lfr_audit_all_tags.py --ci` → `Errors=0`.
6. **Parallel-Session Safety:** Confirm `git status` shows ONLY owned HUN files modified/deleted and ZERO unintended edits to parallel-session files.

---

## 8. Explicit Agent Calls & Items Left to the Builder

### Calls Made in This Design (For User Review)
1. **All 3 paths stay visible (no `allow_branch` hiding):** At `74` focuses (`x = 0..28`), the entire Hourglass fits cleanly in one view, allowing players and MP scouts to read the cascading Act II → Act IV synergies at a glance.
2. **Focus Cost Pacing (`35d–56d`, `1,617d` per run):** Shifted up from old Hungary's spammy `21d` micro-focuses to FFU/LFR-GER tempo so Act I–III align naturally with historical 1938 Bled/Győr/Vienna Awards and Act IV–V span 1939–1942 cleanly.
3. **Flexible Center (`Horthy` unlocks all 3 doctrines; `Monarchists` block *Ostfront Mass*; `Arrow Cross` blocks *MKHL Air*):** Gives all 3 regimes access to Hungary's iconic `Turán/Zrínyi/Tas` tanks via *Gyorshadtest*, while enforcing sharp flank tradeoffs and spatial left-to-right intuition.
4. **Otto von Habsburg as Monarchist King (`HUN_otto_von_habsburg`):** Uses 2 new `spriteType` aliases in `interface/LFR_HUN.gfx` pointing to the verified existing DoD/GTD textures (`Portrait_otto_von_hapsburg.dds` + `portrait_HUN_otto_von_habsburg_small.dds`), avoiding LFR's generic placeholder in `interface/_leader_portraits.gfx` with zero new `.dds` files.
5. **Role-Scoped SPs & Raids:** Keeps `sp_hun_bauxite_synthetic_complex` + `Belgrade` & `Szent László` raids shared on all builds, while Air SPs/Raids live in *MKHL*, `44M Tas` + 4 Elite Tanks + `Voronezh` live in *Gyorshadtest*, and `44M Buzogányvető` + `Árpád` + `Rongyos Gárda` live in *Ostfront Mass* — making Act IV choices genuinely consequential.
6. **Keep 3 Core Dynamic Modifiers (`gyor_economy`, `honvedseg`, `mkhl`) + 3 State DMs:** Removes `crown_unity` and `crown_surge` (inlay leftovers) while preserving clean SP variable compatibility (`hun_eco_*`, `hun_army_*`, `hun_mkhl_*`).
7. **Baseline Chiefs & No Zero-Chief Lockouts:** All 7 builds receive baseline Army Chief `Vörös` (Act I) and Air Chief `Háry` (Act III), while specialist chiefs/High Command unlock on their matching paths; all 16 generals stay recruited Day 1.
8. **Conditional 10-State Coring (`SLOVAKIA` + `1st/2nd Vienna`):** Includes `59` & `123` alongside `124, 130, 154, 155, 156, 163, 301, 429`, cored only once controlled (instant + `on_state_control_changed`) so Hungary never holds premature live cores on Axis ally `ROM`.
9. **Unique Facility States (`state_max = 1`):** `nuclear_facility` in `201` (Alföld), `air_facility` in `254` (Budapest), Gyorshadtest `land_facility` in `200` (Győr), Ostfront `land_facility` in `427` (Northern Hungary) — zero facility collisions.
10. **Surgical QoL UI Resync:** Updates only the `HUN_focus` blocks in `LFR_qol_ui_effects.txt` and `LFR_qol_ui_focus_loc.txt` (zero broken `HUN_*` focus refs, leaving parallel-session `tools/sync_qol_ui.py` untouched), and places `hun_dec_vitez_land_grants` into `hun_lfr_gyor_board_category` so Horthy players see it immediately in 1936.

### Left to the Builder
- Exact numeric tuning of minor advisor/event PP/XP rewards (within the documented path totals).
- Exact AI weight (`ai_will_do`) balancing so historical AI Hungary favors Horthy → Gyorshadtest/MKHL unless scripted otherwise.
- Exact English phrasing of the 13 event descriptions (`hun_lfr.*.d`) and concise tooltip strings (`*_tt`).
- Exact commit grouping (single atomic commit for the HUN Crown Hourglass overhaul, staged explicitly by filename, pushed to `origin main` only after 0-error validation).
