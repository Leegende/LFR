# LFR Verifiziertes Unit- & Terrain-Vokabular

## Verbotene Vanilla-Keys (sofort ersetzen!)
- `infantry = { ... }` -> nutze `infantry_battalion` oder `category_infantry` / `category_infantry_line`
- `motorized = { ... }` -> nutze `motorised` oder `category_motorised`
- `mechanized = { ... }` -> nutze `mechanised` oder `category_mechanised`
- `urban = { ... }` -> nutze `town`, `metropolis` und `urban_terrain`
- `dense_urban` -> nutze `metropolis`

## Gültige LFR-Subunits (`common/units/*.txt`)
- **Infanterie / Spezialkräfte**: `infantry_battalion`, `light_infantry_battalion`, `motorised`, `mechanised`, `cavalry_battalion`, `camelry_battalion`, `elephants_battalion`, `mountaineer_battalion`, `marine_battalion`, `ranger_battalion`, `shocktrooper_battalion`, `sturmtruppe_battalion`, `amtrac`, `amtrac_marine`, `amtrac_mountaineer`, `amtrac_ranger`, `amtrac_shocktrooper`, `amtrac_sturmtruppe`, `blackshirt_assault_regimental`, `commandos_regimental`, `converts_battalion`, `sniper_regimental`
- **Artillerie / AT / AA / Panzer**: `artillery_battalion`, `heavy_artillery_battalion`, `pack_artillery_battalion`, `rocket_artillery_battalion`, `motorised_rocket_artillery_battalion`, `anti_air_battalion`, `heavy_anti_air_battalion`, `pack_anti_air_battalion`, `anti_tank_battalion`, `heavy_anti_tank_battalion`, `pack_anti_tank_battalion`, `light_tank_battalion`, `medium_tank_battalion`, `heavy_tank_battalion`, `railway_gun`, `super_heavy_railway_gun`, `super_heavy_artillery_battalion`
- **Support Companies**: `engineers_support`, `assault_engineers_support`, `armored_assault_engineers_support`, `mechanised_engineers_support`, `amtrac_engineers_support`, `pioneers_support`, `rangers_support`, `recon_support`, `motorised_recon_support`, `mechanised_recon_support`, `armored_car_recon_support`, `light_tank_recon_support`, `light_tank_amphibious_recon_support`, `ranger_recon_support`, `helicopter_recon_support`, `amtrac_recon_support`, `field_hospital_support`, `mechanised_field_hospital_support`, `helicopter_field_hospital_support`, `logistics_company_support`, `horse_logistics_company_support`, `motorbike_logistics_company_support`, `motorised_logistics_company_support`, `mechanised_logistics_company_support`, `helicopter_logistics_company_support`, `maintenance_company_support`, `armored_maintenance_company_support`, `signal_company_support`, `armored_signal_company_support`
- **Air**: `fighter`, `heavy_fighter`, `jet_fighter`, `cas`, `fighter_bomber`, `tac_bomber`, `jet_tac_bomber`, `strat_bomber`, `transport_plane`

## Gültige LFR-Terrains (`common/terrain/00_terrain.txt` + Kampf-Terrains)
`plains`, `forest`, `hills`, `mountain`, `rock`, `jungle`, `marsh`, `desert`, `deep_desert`, `desert_mountain`, `town`, `metropolis`, `urban_terrain`, `safari`, `safari_desert`, `amphibious`, `river`, `fort`, `night`

## Häufige geprüfte Modifikatoren (gegen Vanilla + LFR)
- **Tech-Root / Armee**: `supply_consumption_factor`, `attrition`, `winter_attrition_factor`, `heat_attrition_factor`, `truck_attrition_factor`, `dig_in_speed_factor`, `max_dig_in`, `out_of_supply_factor`, `equipment_capture_factor`, `coordination_bonus`, `initiative_factor`, `land_reinforce_rate`, `org_loss_when_moving`, `army_attack_factor`, `army_defence_factor`, `breakthrough_factor`, `land_night_attack`
- **Subunit-Stats**: `soft_attack`, `hard_attack`, `defense`, `breakthrough`, `max_organisation`, `default_morale`, `maximum_speed`, `reliability`, `suppression_factor` *(Achtung: `suppression_factor` nur in Subunit-Blöcken, nicht am Tech-Root!)*
