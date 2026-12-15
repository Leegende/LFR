# LFR Focus `add_resource` Rebalance Log (TFB & LFR Standard)

- **Date**: 2026-12-15
- **Scope**: All 15 LFR national focus files containing `add_resource` (`141` focuses, `231` `add_resource` entries; `224` modified, `7` GER entries unchanged as already on TFB/LFR scale).
- **Economic Standard (`common/resources/00_resources.txt`, identical in LFR and TFB `2559317737`)**:
  - `steel`, `aluminium`, `oil`, `tungsten`, `coal`: `cic = 0.01` (**100 units = 1.00 Civilian Factory** trade value).
  - `rubber`, `chromium`: `cic = 0.02` (**50 units = 1.00 Civilian Factory** trade value).
- **Symmetry & Fallback Rule**: Paired `if`/`else` / `else_if` / `capital_scope` fallback branches are updated identically so effective in-game resource gain stays consistent regardless of state control.

## Per-Country Summary

| Country File | Focuses | Entries (Mod / Total) | Resource Totals (Raw Before -> After) | Notes |
| :--- | ---: | ---: | :--- | :--- |
| `LFR_focus_GER.txt` | 10 | 8 / 15 | aluminium: 672 -> 900, oil: 200 -> 200, steel: 586 -> 1000, tungsten: 48 -> 350 | 5 focuses (7 entries) already on TFB/LFR scale; 5 focuses (8 entries) raised |
| `LFR_focus_SOV.txt` | 17 | 29 / 29 | aluminium: 166 -> 660, chromium: 82 -> 340, oil: 240 -> 660, rubber: 120 -> 340, steel: 284 -> 1180, tungsten: 24 -> 120 | Direct grants |
| `LFR_focus_ENG.txt` | 10 | 20 / 20 | aluminium: 310 -> 500, chromium: 140 -> 220, coal: 210 -> 340, oil: 220 -> 380, rubber: 240 -> 320, steel: 345 -> 600, tungsten: 140 -> 220 | Direct grants |
| `LFR_focus_FRA.txt` | 14 | 23 / 23 | aluminium: 400 -> 560, chromium: 220 -> 280, oil: 230 -> 380, rubber: 48 -> 80, steel: 790 -> 1110, tungsten: 135 -> 240 | Direct grants |
| `LFR_focus_ITA.txt` | 22 | 39 / 39 | aluminium: 480 -> 730, chromium: 390 -> 510, oil: 810 -> 1300, rubber: 52 -> 260, steel: 750 -> 1160, tungsten: 260 -> 480 | Includes 3 `if/else` fallback entries |
| `LFR_focus_CAN.txt` | 8 | 13 / 13 | aluminium: 90 -> 200, chromium: 68 -> 180, coal: 60 -> 120, oil: 35 -> 120, rubber: 44 -> 140, steel: 205 -> 520, tungsten: 60 -> 140 | Direct grants |
| `LFR_focus_ROM.txt` | 7 | 10 / 10 | oil: 300 -> 580, rubber: 24 -> 80, steel: 144 -> 640 | Includes 3 `if/else` fallback entries |
| `LFR_focus_HUN.txt` | 9 | 11 / 11 | aluminium: 450 -> 540, coal: 24 -> 80, oil: 100 -> 220, steel: 159 -> 300 | Direct grants |
| `LFR_focus_BUL.txt` | 5 | 11 / 11 | aluminium: 72 -> 240, chromium: 124 -> 420, coal: 36 -> 180, steel: 20 -> 100 | Includes 2 `if/else` fallback entries |
| `LFR_focus_FIN.txt` | 3 | 5 / 5 | chromium: 40 -> 100, steel: 180 -> 420, tungsten: 35 -> 100 | Direct grants |
| `LFR_focus_GRE.txt` | 5 | 5 / 5 | aluminium: 45 -> 160, chromium: 48 -> 120, coal: 24 -> 80, steel: 36 -> 140, tungsten: 45 -> 100 | Direct grants |
| `LFR_focus_IRE.txt` | 6 | 8 / 8 | aluminium: 70 -> 180, coal: 76 -> 260, rubber: 24 -> 60, steel: 125 -> 240 | Direct grants |
| `LFR_focus_SPR.txt` | 8 | 22 / 22 | rubber: 48 -> 160, steel: 316 -> 1200, tungsten: 208 -> 800 | Includes 17 `if/else` fallback entries |
| `LFR_focus_UAC.txt` | 10 | 12 / 12 | aluminium: 75 -> 140, chromium: 35 -> 80, oil: 460 -> 580, steel: 255 -> 560, tungsten: 100 -> 220 | Direct grants |
| `LFR_focus_YUG.txt` | 7 | 8 / 8 | aluminium: 80 -> 160, chromium: 105 -> 220, steel: 116 -> 440, tungsten: 24 -> 80 | Direct grants |

## Focus-by-Focus Change Log

### `LFR_focus_GER.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `GER_secure_swedish_trade` | L1409 | `347` | `steel` | 350 | 350 | 0 | 3.50 | already TFB standard |
| `GER_schlattmann_programm` | L2875 | `176` | `steel` | 100 | 100 | 0 | 1.00 | already TFB standard |
| `GER_schlattmann_programm` | L2880 | `175` | `steel` | 100 | 100 | 0 | 1.00 | already TFB standard |
| `GER_develop_hungary` | L3131 | `254` | `aluminium` | 200 | 200 | 0 | 2.00 | already TFB standard |
| `GER_develop_romania` | L3354 | `157` | `oil` | 200 | 200 | 0 | 2.00 | already TFB standard |
| `GER_iberian_tungsten_accord` | L4027 | `364` | `tungsten` | 24 | 150 | +126 | 1.50 | - |
| `GER_iberian_tungsten_accord` | L4028 | `189` | `tungsten` | 16 | 100 | +84 | 1.00 | - |
| `GER_alpine_hydro_aluminium_smelters` | L4145 | `196` | `aluminium` | 16 | 150 | +134 | 1.50 | - |
| `GER_ruhr_industrial_heartland` | L4203 | `186` | `steel` | 12 | 150 | +138 | 1.50 | - |
| `GER_silesian_coal_steel_basin` | L4237 | `177` | `steel` | 12 | 150 | +138 | 1.50 | - |
| `GER_silesian_coal_steel_basin` | L4238 | `?` | `aluminium` | 6 | 100 | +94 | 1.00 | - |
| `GER_salvage_and_substitute_alloys` | L5379 | `186` | `steel` | 12 | 150 | +138 | 1.50 | - |
| `GER_salvage_and_substitute_alloys` | L5380 | `186` | `tungsten` | 8 | 100 | +92 | 1.00 | - |
| `GER_scraping_aluminium` | L8269 | `186` | `aluminium` | 250 | 250 | 0 | 2.50 | already TFB standard |
| `GER_scraping_aluminium` | L8270 | `196` | `aluminium` | 200 | 200 | 0 | 2.00 | already TFB standard |

### `LFR_focus_SOV.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `SOV_kulak_operation` | L154 | `263` | `steel` | 16 | 80 | +64 | 0.80 | - |
| `SOV_great_archipelago` | L378 | `263` | `steel` | 24 | 100 | +76 | 1.00 | - |
| `SOV_great_archipelago` | L379 | `263` | `chromium` | 16 | 60 | +44 | 1.20 | - |
| `SOV_northern_security_zone` | L1404 | `160` | `steel` | 20 | 80 | +60 | 0.80 | - |
| `SOV_wealth_of_motherland` | L1728 | `218` | `steel` | 24 | 120 | +96 | 1.20 | - |
| `SOV_wealth_of_motherland` | L1729 | `218` | `aluminium` | 16 | 80 | +64 | 0.80 | - |
| `SOV_wealth_of_motherland` | L1733 | `263` | `chromium` | 18 | 80 | +62 | 1.60 | - |
| `SOV_magnitogorsk_kombinat` | L1888 | `218` | `steel` | 36 | 160 | +124 | 1.60 | - |
| `SOV_baku_oil` | L1936 | `15` | `oil` | 50 | 200 | +150 | 2.00 | - |
| `SOV_donbas_coal_and_steel` | L2031 | `220` | `steel` | 40 | 160 | +120 | 1.60 | - |
| `SOV_ural_aluminium_mills` | L2105 | `263` | `aluminium` | 42 | 180 | +138 | 1.80 | - |
| `SOV_ural_aluminium_mills` | L2110 | `217` | `aluminium` | 24 | 100 | +76 | 1.00 | - |
| `SOV_urals_mining_combines` | L2133 | `218` | `steel` | 32 | 120 | +88 | 1.20 | - |
| `SOV_urals_mining_combines` | L2134 | `218` | `chromium` | 24 | 100 | +76 | 2.00 | - |
| `SOV_second_baku` | L2322 | `217` | `oil` | 45 | 160 | +115 | 1.60 | - |
| `SOV_second_baku` | L2325 | `300` | `oil` | 25 | 100 | +75 | 1.00 | - |
| `SOV_synthetic_rubber` | L2608 | `336` | `rubber` | 24 | 100 | +76 | 2.00 | - |
| `SOV_synthetic_rubber` | L2613 | `272` | `rubber` | 16 | 80 | +64 | 1.60 | - |
| `SOV_sverdlovsk_uralmash` | L2844 | `263` | `steel` | 32 | 120 | +88 | 1.20 | - |
| `SOV_tankograd` | L2896 | `218` | `steel` | 30 | 120 | +90 | 1.20 | - |
| `SOV_siberian_colonization` | L3028 | `263` | `steel` | 30 | 120 | +90 | 1.20 | - |
| `SOV_siberian_colonization` | L3029 | `263` | `aluminium` | 24 | 100 | +76 | 1.00 | - |
| `SOV_uranium_mines` | L3121 | `218` | `chromium` | 24 | 100 | +76 | 2.00 | - |
| `SOV_uranium_mines` | L3122 | `218` | `tungsten` | 24 | 120 | +96 | 1.20 | - |
| `SOV_murmansk_persian_corridors` | L5810 | `15` | `oil` | 120 | 200 | +80 | 2.00 | - |
| `SOV_studebaker_logistics` | L5832 | `160` | `rubber` | 40 | 80 | +40 | 1.60 | - |
| `SOV_studebaker_logistics` | L5833 | `160` | `aluminium` | 30 | 100 | +70 | 1.00 | - |
| `SOV_studebaker_logistics` | L5836 | `218` | `rubber` | 40 | 80 | +40 | 1.60 | - |
| `SOV_studebaker_logistics` | L5837 | `218` | `aluminium` | 30 | 100 | +70 | 1.00 | - |

### `LFR_focus_ENG.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `ENG_bevin_boys_coal_army` | L868 | `329` | `coal` | 60 | 100 | +40 | 1.00 | - |
| `ENG_bevin_boys_coal_army` | L869 | `296` | `coal` | 60 | 100 | +40 | 1.00 | - |
| `ENG_sheffield_yorkshire_steel` | L1262 | `296` | `steel` | 80 | 140 | +60 | 1.40 | - |
| `ENG_clydeside_scottish_industry` | L1420 | `76` | `steel` | 60 | 100 | +40 | 1.00 | - |
| `ENG_clydeside_scottish_industry` | L1421 | `50` | `aluminium` | 50 | 80 | +30 | 0.80 | - |
| `ENG_south_wales_coal_tinplate` | L1447 | `329` | `coal` | 90 | 140 | +50 | 1.40 | - |
| `ENG_south_wales_coal_tinplate` | L1448 | `329` | `steel` | 45 | 80 | +35 | 0.80 | - |
| `ENG_cornwall_highland_ores` | L1590 | `143` | `tungsten` | 80 | 120 | +40 | 1.20 | - |
| `ENG_cornwall_highland_ores` | L1591 | `50` | `aluminium` | 80 | 120 | +40 | 1.20 | - |
| `ENG_cornwall_highland_ores` | L1592 | `447` | `steel` | 60 | 100 | +40 | 1.00 | - |
| `ENG_colonial_rubber_oil_lifeline` | L1616 | `319` | `rubber` | 120 | 160 | +40 | 3.20 | - |
| `ENG_colonial_rubber_oil_lifeline` | L1617 | `319` | `oil` | 120 | 200 | +80 | 2.00 | - |
| `ENG_colonial_rubber_oil_lifeline` | L1618 | `318` | `aluminium` | 80 | 140 | +60 | 1.40 | - |
| `ENG_scottish_hydro_aluminium` | L2041 | `50` | `aluminium` | 100 | 160 | +60 | 1.60 | - |
| `ENG_scottish_hydro_aluminium` | L2042 | `50` | `tungsten` | 60 | 100 | +40 | 1.00 | - |
| `ENG_imperial_resource_cartel` | L2188 | `54` | `chromium` | 80 | 120 | +40 | 2.40 | - |
| `ENG_imperial_resource_cartel` | L2189 | `319` | `rubber` | 120 | 160 | +40 | 3.20 | - |
| `ENG_imperial_resource_cartel` | L2190 | `319` | `oil` | 100 | 180 | +80 | 1.80 | - |
| `ENG_northern_steel_colossus` | L2256 | `296` | `steel` | 100 | 180 | +80 | 1.80 | - |
| `ENG_cyprus_eastern_bastion` | L4417 | `54` | `chromium` | 60 | 100 | +40 | 2.00 | - |

### `LFR_focus_FRA.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `FRA_lorraine_iron_basins` | L1229 | `441` | `steel` | 120 | 160 | +40 | 1.60 | - |
| `FRA_berre_oil_refineries` | L1282 | `356` | `oil` | 60 | 100 | +40 | 1.00 | - |
| `FRA_nord_coal_combines` | L1339 | `97` | `steel` | 120 | 160 | +40 | 1.60 | - |
| `FRA_pechiney_bauxite` | L1405 | `356` | `aluminium` | 100 | 140 | +40 | 1.40 | - |
| `FRA_pechiney_bauxite` | L1412 | `292` | `aluminium` | 80 | 100 | +20 | 1.00 | - |
| `FRA_michelin_synthetic_rubber` | L1463 | `444` | `rubber` | 48 | 80 | +32 | 1.60 | - |
| `FRA_normandy_iron_smelters` | L1683 | `342` | `steel` | 110 | 150 | +40 | 1.50 | - |
| `FRA_heavy_metallurgy_plan` | L1830 | `441` | `steel` | 60 | 100 | +40 | 1.00 | - |
| `FRA_imperial_bauxite_tungsten` | L2092 | `343` | `tungsten` | 45 | 80 | +35 | 0.80 | - |
| `FRA_imperial_bauxite_tungsten` | L2098 | `57` | `chromium` | 60 | 80 | +20 | 1.60 | - |
| `FRA_imperial_bauxite_tungsten` | L2104 | `42` | `steel` | 80 | 120 | +40 | 1.20 | - |
| `FRA_allied_raw_materials_pool` | L2170 | `292` | `aluminium` | 90 | 120 | +30 | 1.20 | - |
| `FRA_allied_raw_materials_pool` | L2176 | `441` | `steel` | 100 | 140 | +40 | 1.40 | - |
| `FRA_allied_raw_materials_pool` | L2182 | `356` | `oil` | 50 | 100 | +50 | 1.00 | - |
| `FRA_algerian_departments` | L3350 | `42` | `steel` | 100 | 140 | +40 | 1.40 | - |
| `FRA_moroccan_protectorate` | L3380 | `57` | `chromium` | 80 | 100 | +20 | 2.00 | - |
| `FRA_moroccan_protectorate` | L3387 | `446` | `tungsten` | 40 | 80 | +40 | 0.80 | - |
| `FRA_gulf_oil_concessions` | L3481 | `99` | `oil` | 120 | 180 | +60 | 1.80 | - |
| `FRA_atlas_mineral_syndicate` | L3592 | `36` | `steel` | 100 | 140 | +40 | 1.40 | - |
| `FRA_atlas_mineral_syndicate` | L3599 | `57` | `chromium` | 80 | 100 | +20 | 2.00 | - |
| `FRA_atlas_mineral_syndicate` | L3605 | `42` | `aluminium` | 80 | 120 | +40 | 1.20 | - |
| `FRA_atlas_mineral_syndicate` | L3611 | `39` | `tungsten` | 50 | 80 | +30 | 0.80 | - |
| `FRA_belgrade_athens_ties` | L3996 | `356` | `aluminium` | 50 | 80 | +30 | 0.80 | - |

### `LFR_focus_ITA.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `ita_albanian_protectorate` | L1005 | `306` | `oil` | 30 | 80 | +50 | 0.80 | if/else fallback |
| `ita_aviazione_legionaria` | L1033 | `117` | `tungsten` | 40 | 80 | +40 | 0.80 | - |
| `ita_aviazione_legionaria` | L1034 | `117` | `steel` | 40 | 80 | +40 | 0.80 | - |
| `ita_danube_oil_accord` | L1116 | `109` | `oil` | 60 | 100 | +40 | 1.00 | - |
| `ita_danube_oil_accord` | L1117 | `109` | `aluminium` | 60 | 100 | +40 | 1.00 | - |
| `ita_danube_oil_accord` | L1119 | `115` | `chromium` | 60 | 80 | +20 | 1.60 | - |
| `ita_demand_tunisia` | L1438 | `36` | `steel` | 30 | 80 | +50 | 0.80 | - |
| `ita_dalmatian_governorate` | L1486 | `131` | `aluminium` | 80 | 120 | +40 | 1.20 | - |
| `ita_croatian_client` | L1522 | `131` | `chromium` | 120 | 150 | +30 | 3.00 | - |
| `ita_triumph_greece` | L1559 | `115` | `chromium` | 100 | 120 | +20 | 2.40 | - |
| `ita_triumph_greece` | L1560 | `115` | `aluminium` | 80 | 120 | +40 | 1.20 | - |
| `ita_snia_viscosa` | L1929 | `107` | `rubber` | 16 | 80 | +64 | 1.60 | - |
| `ita_terni_steelworks` | L2021 | `439` | `steel` | 120 | 160 | +40 | 1.60 | - |
| `ita_terni_steelworks` | L2027 | `108` | `steel` | 100 | 140 | +40 | 1.40 | - |
| `ita_montecatini_alum` | L2063 | `109` | `aluminium` | 100 | 150 | +50 | 1.50 | - |
| `ita_montecatini_alum` | L2068 | `106` | `aluminium` | 80 | 120 | +40 | 1.20 | - |
| `ita_edison_alpine_dams` | L2192 | `117` | `steel` | 100 | 140 | +40 | 1.40 | - |
| `ita_edison_alpine_dams` | L2193 | `117` | `tungsten` | 60 | 100 | +40 | 1.00 | - |
| `ita_pirelli_rubber` | L2336 | `107` | `rubber` | 20 | 100 | +80 | 2.00 | - |
| `ita_pirelli_rubber` | L2341 | `110` | `rubber` | 16 | 80 | +64 | 1.60 | - |
| `ita_finsider_steel` | L2427 | `437` | `steel` | 80 | 120 | +40 | 1.20 | - |
| `ita_finsider_steel` | L2433 | `114` | `steel` | 60 | 100 | +40 | 1.00 | - |
| `ita_azienda_carboni` | L2481 | `440` | `chromium` | 60 | 80 | +20 | 1.60 | - |
| `ita_azienda_carboni` | L2482 | `440` | `steel` | 80 | 120 | +40 | 1.20 | - |
| `ita_axis_industrial_pool` | L2922 | `109` | `oil` | 80 | 120 | +40 | 1.20 | - |
| `ita_axis_industrial_pool` | L2923 | `109` | `aluminium` | 80 | 120 | +40 | 1.20 | - |
| `ita_agip_libya_oil` | L5006 | `91` | `oil` | 80 | 120 | +40 | 1.20 | - |
| `ita_agip_libya_oil` | L5007 | `91` | `steel` | 60 | 100 | +40 | 1.00 | - |
| `ita_agip_libya_oil` | L5013 | `77` | `oil` | 40 | 80 | +40 | 0.80 | - |
| `ita_agip_libya_oil` | L5014 | `77` | `tungsten` | 60 | 100 | +40 | 1.00 | - |
| `ita_cyprus_springboard` | L5492 | `147` | `chromium` | 50 | 80 | +30 | 1.60 | - |
| `ita_secure_suez` | L5597 | `26` | `tungsten` | 50 | 100 | +50 | 1.00 | - |
| `ita_secure_suez` | L5601 | `115` | `tungsten` | 50 | 100 | +50 | 1.00 | if/else fallback |
| `ita_levant_corridor` | L5636 | `115` | `oil` | 80 | 140 | +60 | 1.40 | - |
| `ita_develop_egypt` | L5669 | `69` | `oil` | 120 | 160 | +40 | 1.60 | - |
| `ita_develop_egypt` | L5670 | `69` | `steel` | 80 | 120 | +40 | 1.20 | - |
| `ita_develop_egypt` | L5677 | `114` | `oil` | 60 | 100 | +40 | 1.00 | if/else fallback |
| `ita_middle_east_oil` | L5723 | `115` | `oil` | 160 | 240 | +80 | 2.40 | - |
| `ita_triumph_levant` | L5832 | `115` | `oil` | 100 | 160 | +60 | 1.60 | - |

### `LFR_focus_CAN.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `CAN_golden_horseshoe_steelworks` | L971 | `377` | `steel` | 60 | 140 | +80 | 1.40 | - |
| `CAN_alcan_arvida_smelters` | L1096 | `1` | `aluminium` | 90 | 200 | +110 | 2.00 | - |
| `CAN_mine_the_canadian_shield` | L1119 | `377` | `steel` | 50 | 140 | +90 | 1.40 | - |
| `CAN_mine_the_canadian_shield` | L1120 | `377` | `tungsten` | 36 | 80 | +44 | 0.80 | - |
| `CAN_mine_the_canadian_shield` | L1121 | `377` | `chromium` | 28 | 80 | +52 | 1.60 | - |
| `CAN_mine_the_canadian_shield` | L1123 | `1` | `tungsten` | 24 | 60 | +36 | 0.60 | - |
| `CAN_polymer_corporation_sarnia` | L1151 | `377` | `rubber` | 24 | 80 | +56 | 1.60 | - |
| `CAN_cape_breton_coal_steel` | L1200 | `312` | `coal` | 60 | 120 | +60 | 1.20 | - |
| `CAN_cape_breton_coal_steel` | L1201 | `312` | `steel` | 35 | 100 | +65 | 1.00 | - |
| `CAN_sudbury_nickel_alloys` | L1262 | `377` | `steel` | 60 | 140 | +80 | 1.40 | - |
| `CAN_sudbury_nickel_alloys` | L1263 | `377` | `chromium` | 40 | 100 | +60 | 2.00 | - |
| `CAN_imperial_oil_turner_valley` | L1286 | `377` | `oil` | 35 | 120 | +85 | 1.20 | - |
| `CAN_synthetic_fuel_complex` | L1425 | `376` | `rubber` | 20 | 60 | +40 | 1.20 | - |

### `LFR_focus_ROM.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `ROM_evacuate_transylvanian_industry` | L384 | `256` | `steel` | 24 | 100 | +76 | 1.00 | - |
| `ROM_evacuate_transylvanian_industry` | L393 | `157` | `steel` | 24 | 100 | +76 | 1.00 | if/else fallback |
| `ROM_transylvanian_steel_vow` | L464 | `256` | `steel` | 16 | 80 | +64 | 0.80 | - |
| `ROM_transylvanian_steel_vow` | L468 | `157` | `steel` | 16 | 80 | +64 | 0.80 | if/else fallback |
| `ROM_ploesti_extraction_drive` | L1216 | `157` | `oil` | 80 | 160 | +80 | 1.60 | - |
| `ROM_resita_metallurgical_basin` | L1433 | `256` | `steel` | 32 | 140 | +108 | 1.40 | - |
| `ROM_resita_metallurgical_basin` | L1441 | `157` | `steel` | 32 | 140 | +108 | 1.40 | if/else fallback |
| `ROM_ploesti_cracking_towers` | L1526 | `157` | `oil` | 120 | 220 | +100 | 2.20 | - |
| `ROM_synthetic_rubber_plants` | L1702 | `157` | `rubber` | 24 | 80 | +56 | 1.60 | - |
| `ROM_oil_engine_of_axis` | L1904 | `157` | `oil` | 100 | 200 | +100 | 2.00 | - |

### `LFR_focus_HUN.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `HUN_ajka_bakony_bauxite_trust` | L844 | `254` | `aluminium` | 120 | 140 | +20 | 1.40 | - |
| `HUN_ajka_bakony_bauxite_trust` | L845 | `425` | `aluminium` | 60 | 80 | +20 | 0.80 | - |
| `HUN_diosgyor_steel_works` | L946 | `427` | `steel` | 85 | 120 | +35 | 1.20 | - |
| `HUN_maort_zala_oilfields` | L1040 | `425` | `oil` | 55 | 120 | +65 | 1.20 | - |
| `HUN_mecsek_power_stations` | L1090 | `425` | `coal` | 24 | 80 | +56 | 0.80 | - |
| `HUN_axis_aluminium_cartel` | L1153 | `254` | `aluminium` | 100 | 120 | +20 | 1.20 | - |
| `HUN_danube_bauxite_smelters` | L1402 | `254` | `aluminium` | 90 | 100 | +10 | 1.00 | - |
| `HUN_zala_refinery_complex` | L1505 | `425` | `oil` | 45 | 100 | +55 | 1.00 | - |
| `HUN_carpathian_resource_grid` | L1596 | `427` | `steel` | 50 | 100 | +50 | 1.00 | - |
| `HUN_carpathian_resource_grid` | L1597 | `254` | `aluminium` | 80 | 100 | +20 | 1.00 | - |
| `HUN_steel_heart_of_the_danube` | L1621 | `254` | `steel` | 24 | 80 | +56 | 0.80 | - |

### `LFR_focus_BUL.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `BUL_pernik_coal_and_steel` | L833 | `149` | `steel` | 20 | 100 | +80 | 1.00 | - |
| `BUL_pernik_coal_and_steel` | L835 | `150` | `coal` | 18 | 100 | +82 | 1.00 | - |
| `BUL_tobacco_and_chrome_cartels` | L1158 | `150` | `chromium` | 16 | 60 | +44 | 1.20 | - |
| `BUL_rhodope_mineral_extraction` | L1174 | `150` | `chromium` | 24 | 80 | +56 | 1.60 | - |
| `BUL_rhodope_mineral_extraction` | L1175 | `150` | `coal` | 18 | 80 | +62 | 0.80 | - |
| `BUL_rhodope_mineral_extraction` | L1177 | `149` | `aluminium` | 24 | 80 | +56 | 0.80 | - |
| `BUL_balkan_chrome_for_axis` | L2451 | `150` | `chromium` | 20 | 80 | +60 | 1.60 | - |
| `BUL_macedonian_chrome_mines` | L2600 | `142` | `chromium` | 40 | 120 | +80 | 2.40 | - |
| `BUL_macedonian_chrome_mines` | L2601 | `142` | `aluminium` | 24 | 80 | +56 | 0.80 | - |
| `BUL_macedonian_chrome_mines` | L2605 | `150` | `chromium` | 24 | 80 | +56 | 1.60 | if/else fallback |
| `BUL_macedonian_chrome_mines` | L2606 | `149` | `aluminium` | 24 | 80 | +56 | 0.80 | if/else fallback |

### `LFR_focus_FIN.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `FIN_outokumpu_copper_and_steel` | L696 | `352` | `steel` | 60 | 140 | +80 | 1.40 | - |
| `FIN_outokumpu_copper_and_steel` | L697 | `352` | `tungsten` | 35 | 100 | +65 | 1.00 | - |
| `FIN_arctic_rail_and_oulu_hub` | L1163 | `113` | `steel` | 50 | 120 | +70 | 1.20 | - |
| `FIN_arctic_rail_and_oulu_hub` | L1164 | `113` | `chromium` | 40 | 100 | +60 | 2.00 | - |
| `FIN_kuopio_steel_smelters` | L1206 | `352` | `steel` | 70 | 160 | +90 | 1.60 | - |

### `LFR_focus_GRE.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `GRE_parnassos_bauxite_mines` | L755 | `12` | `aluminium` | 45 | 160 | +115 | 1.60 | - |
| `GRE_epirus_steel_smelters` | L826 | `25` | `steel` | 36 | 140 | +104 | 1.40 | - |
| `GRE_macedonia_chrome_extraction` | L881 | `145` | `chromium` | 48 | 120 | +72 | 2.40 | - |
| `GRE_attica_tungsten_refining` | L1068 | `12` | `tungsten` | 45 | 100 | +55 | 1.00 | - |
| `GRE_thrace_coal_electrification` | L1288 | `145` | `coal` | 24 | 80 | +56 | 0.80 | - |

### `LFR_focus_IRE.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `IRE_coal_cattle_pact_renewal` | L179 | `304` | `coal` | 24 | 80 | +56 | 0.80 | - |
| `IRE_bord_na_mona_turf_board` | L810 | `286` | `coal` | 20 | 80 | +60 | 0.80 | - |
| `IRE_ringsend_coal_and_power` | L848 | `304` | `coal` | 32 | 100 | +68 | 1.00 | - |
| `IRE_ringsend_coal_and_power` | L849 | `304` | `steel` | 45 | 100 | +55 | 1.00 | - |
| `IRE_haulbowline_irish_steel` | L891 | `331` | `steel` | 80 | 140 | +60 | 1.40 | - |
| `IRE_irish_aluminium_smelters` | L1003 | `304` | `aluminium` | 40 | 100 | +60 | 1.00 | - |
| `IRE_irish_aluminium_smelters` | L1004 | `331` | `aluminium` | 30 | 80 | +50 | 0.80 | - |
| `IRE_synthetic_fuel_and_rubber` | L1133 | `331` | `rubber` | 24 | 60 | +36 | 1.20 | - |

### `LFR_focus_SPR.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `SPR_galician_wolfram_extraction` | L970 | `365` | `tungsten` | 32 | 120 | +88 | 1.20 | - |
| `SPR_galician_wolfram_extraction` | L973 | `capital_scope` | `tungsten` | 32 | 120 | +88 | 1.20 | if/else fallback |
| `SPR_galician_wolfram_extraction` | L977 | `358` | `tungsten` | 24 | 80 | +56 | 0.80 | if/else fallback |
| `SPR_galician_wolfram_extraction` | L980 | `capital_scope` | `tungsten` | 24 | 80 | +56 | 0.80 | if/else fallback |
| `SPR_wolfram_mining_boom` | L1073 | `452` | `tungsten` | 28 | 120 | +92 | 1.20 | - |
| `SPR_wolfram_mining_boom` | L1076 | `capital_scope` | `tungsten` | 28 | 120 | +92 | 1.20 | if/else fallback |
| `SPR_wolfram_mining_boom` | L1080 | `22` | `tungsten` | 20 | 80 | +60 | 0.80 | if/else fallback |
| `SPR_wolfram_mining_boom` | L1083 | `capital_scope` | `tungsten` | 20 | 80 | +60 | 0.80 | if/else fallback |
| `SPR_altos_hornos_vizcaya` | L1164 | `450` | `steel` | 28 | 100 | +72 | 1.00 | if/else fallback |
| `SPR_altos_hornos_vizcaya` | L1178 | `?` | `steel` | 28 | 100 | +72 | 1.00 | if/else fallback |
| `SPR_asturias_mining_complex` | L1205 | `359` | `steel` | 24 | 100 | +76 | 1.00 | - |
| `SPR_asturias_mining_complex` | L1211 | `capital_scope` | `steel` | 24 | 100 | +76 | 1.00 | if/else fallback |
| `SPR_rif_iron_mines` | L1239 | `51` | `steel` | 30 | 120 | +90 | 1.20 | - |
| `SPR_rif_iron_mines` | L1246 | `capital_scope` | `steel` | 30 | 120 | +90 | 1.20 | if/else fallback |
| `SPR_sagunto_steelworks` | L1346 | `8` | `steel` | 22 | 80 | +58 | 0.80 | if/else fallback |
| `SPR_sagunto_steelworks` | L1360 | `?` | `steel` | 22 | 80 | +58 | 0.80 | if/else fallback |
| `SPR_synthetic_rubber_calvo_sotelo` | L1872 | `513` | `rubber` | 24 | 80 | +56 | 1.60 | if/else fallback |
| `SPR_synthetic_rubber_calvo_sotelo` | L1885 | `?` | `rubber` | 24 | 80 | +56 | 1.60 | if/else fallback |
| `SPR_autarkic_steel_self_sufficiency` | L1907 | `450` | `steel` | 30 | 120 | +90 | 1.20 | - |
| `SPR_autarkic_steel_self_sufficiency` | L1910 | `capital_scope` | `steel` | 30 | 120 | +90 | 1.20 | if/else fallback |
| `SPR_autarkic_steel_self_sufficiency` | L1914 | `359` | `steel` | 24 | 80 | +56 | 0.80 | if/else fallback |
| `SPR_autarkic_steel_self_sufficiency` | L1917 | `capital_scope` | `steel` | 24 | 80 | +56 | 0.80 | if/else fallback |

### `LFR_focus_UAC.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `UAC_aswan_hydroelectric_barrage` | L847 | `26` | `tungsten` | 45 | 100 | +55 | 1.00 | - |
| `UAC_helwan_royal_steel_works` | L881 | `69` | `steel` | 60 | 120 | +60 | 1.20 | - |
| `UAC_mosul_kirkuk_gushers` | L899 | `457` | `oil` | 180 | 220 | +40 | 2.20 | - |
| `UAC_aswan_chromium_tungsten` | L955 | `26` | `tungsten` | 55 | 120 | +65 | 1.20 | - |
| `UAC_aswan_chromium_tungsten` | L955 | `26` | `chromium` | 35 | 80 | +45 | 1.60 | - |
| `UAC_alexandria_coal_foundries` | L973 | `72` | `steel` | 55 | 120 | +65 | 1.20 | - |
| `UAC_basrah_aluminium_smelters` | L1008 | `458` | `aluminium` | 75 | 140 | +65 | 1.40 | - |
| `UAC_basrah_aluminium_smelters` | L1008 | `458` | `steel` | 45 | 100 | +55 | 1.00 | - |
| `UAC_strategic_oil_reserves` | L1396 | `64` | `oil` | 160 | 200 | +40 | 2.00 | - |
| `UAC_euphrates_oil_survey` | L3140 | `64` | `oil` | 120 | 160 | +40 | 1.60 | - |
| `UAC_cairo_steel_expansion` | L3158 | `69` | `steel` | 45 | 100 | +55 | 1.00 | - |
| `UAC_commonwealth_steel_imports` | L3339 | `72` | `steel` | 50 | 120 | +70 | 1.20 | - |

### `LFR_focus_YUG.txt`

| Focus ID | Line | State / Scope | Resource | Old | New | Delta | Civ-Equiv | Note |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `YUG_zenica_steel_combine` | L879 | `134` | `steel` | 36 | 140 | +104 | 1.40 | - |
| `YUG_smederevo_sartid_works` | L939 | `136` | `steel` | 24 | 100 | +76 | 1.00 | - |
| `YUG_bor_copper_combine` | L967 | `137` | `steel` | 28 | 100 | +72 | 1.00 | - |
| `YUG_trepca_chromium_complex` | L990 | `140` | `chromium` | 60 | 120 | +60 | 2.40 | - |
| `YUG_trepca_chromium_complex` | L991 | `140` | `tungsten` | 24 | 80 | +56 | 0.80 | - |
| `YUG_adriatic_bauxite_corridor` | L1014 | `141` | `aluminium` | 80 | 160 | +80 | 1.60 | - |
| `YUG_slovenian_alpine_forges` | L1042 | `432` | `steel` | 28 | 100 | +72 | 1.00 | - |
| `YUG_skopje_chrome_smelters` | L1192 | `142` | `chromium` | 45 | 100 | +55 | 2.00 | - |
