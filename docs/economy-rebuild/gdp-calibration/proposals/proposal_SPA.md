# Proposal: 1946 buildings to add for SPA (Spain)

Status: proposal for the mod team, not applied. Nothing in `D:/mod` was edited.
Inputs: `datapack_SPA.md`, `building_values.md`, the SPA blocks in `common/history/buildings/01_south_europe.txt`, `map_data/state_regions/*.txt`.

## 1. Summary

- **Gap to close:** 32,493,039 game money a year.
- **Proposed net gain:** 22,353,918 from 419 added levels, **69% of the gap**. This is short of the ±10% band on purpose (rule 6 of the brief): see "Why the proposal stops at about 69%" below and the costed options in section 5.
- **Jobs added:** 2,684k (each taken out of subsistence). No state goes past 70% of its spare workforce, no cap is exceeded.
- **Largest sectors:** urban services and commerce (`service_sectors`, about a third of the gain), office work (`skyscraper` in Madrid, Barcelona, Bilbao, Valencia), food processing (olive oil, canning, flour, beet sugar, citrus packing), Catalan and Levante textiles, banks; then coal (Asturias, Leon, Puertollano, Teruel), the Basque and Asturian iron-and-steel complex, shipyards, fishing, and the Huelva pyrite and copper mines.

### What the mod lacks, compared with 1946 Spain

The 1946 history gives Spain large plantations (sugar, tobacco, cotton, banana: about 2 M jobs), 116 levels of government administration and a 61-level trade centre in Catalonia, but almost no private services (7 levels), little industry (11 textile levels), no coal in Asturias at all, and only 2 iron-mine levels in Vizcaya. Real Spain around 1946-1950 had about half its workers in agriculture, about a quarter in industry and mining and about a quarter in services (S7; the 1950 census table itself was not retrieved). Asturias produced more than half of Spanish hard coal (S2, S6); national output was about 10.5 Mt in 1942-43 (S1); steel ran at 650-900 kt a year between 1940 and 1954 (S4), mostly from Altos Hornos de Vizcaya, the Asturian works and Sagunto.

### How the levels were sized

1. Each sector was given levels in the states where it really was (state contents identified from the hub names in `localization`, including the mod's renames: Santander and Torrelavega are in STATE_ASTURIAS, Ponferrada in STATE_GALICIA, Cartagena and Albacete in STATE_MURCIA/STATE_VALENCIA).
2. Employment was the yardstick: the added service-type jobs (`service_sectors`, `skyscraper`, `banks`, `telecommunications`, `media_industry`: about 1.27 M) bring services to roughly the real ~2.8 M once the existing administration, army, universities, ports and railways are counted; added manufacturing (about 0.9 M jobs) plus the existing ~0.45 M stays under the real ~2 M manufacturing workforce. Mining is the exception: the 208,000 added mining jobs plus the ~140,000 existing ones are more than Spain's real mining workforce (Asturian mining alone had about 30,000 workers in 1950, S3), because a mine level carries 3,000-5,000 jobs; mines were nevertheless kept, because without them the country's best-documented 1946 industries would be missing.
3. Where a state's spare workforce ran out (Catalonia, New Castile, the two Andalusias, the Basque Country, Asturias), cheaper-per-job buildings were preferred (steel, cement, chemicals need 1,000 jobs a level) and job-heavy ones were cut.
4. Italy's 1946 history in this mod (45 M people, a broadly comparable income level, not checked against the data pack) was used as a sanity check for proportions: it has 129 `service_sectors`, 134 `skyscraper`, 130 `food_industry`, 67 `textile_manufactories`, 21 `banks`. Spain after this proposal would have 95, 32, 75, 42 and 13.

### Why the proposal stops at about 69%

With these additions Spain's non-farm employment is already close to its real 1950 size; reaching the gap would need about 600,000 more service jobs (60 more `service_sectors` levels in the provincial states) or industry that Spain did not have. The remaining gap is a question of value added per worker in the model (1946 PMs, prices), not of missing Spanish sectors. Section 5 prices the options so the team can choose.

### Net gain by building type

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 88 | 7,316,144 | 32.7% |
| `building_skyscraper` | 32 | 4,256,672 | 19.0% |
| `building_food_industry` | 69 | 2,078,901 | 9.3% |
| `building_textile_manufactories` | 31 | 1,875,004 | 8.4% |
| `building_banks` | 9 | 935,442 | 4.2% |
| `building_coal_mine` | 28 | 581,868 | 2.6% |
| `building_furniture_manufactories` | 14 | 456,484 | 2.0% |
| `building_shipyard` | 6 | 452,028 | 2.0% |
| `building_fishing_wharf` | 11 | 399,718 | 1.8% |
| `building_steelworks` | 11 | 388,894 | 1.7% |
| `building_iron_mine` | 10 | 363,690 | 1.6% |
| `building_paper_manufactories` | 4 | 332,676 | 1.5% |
| `building_telecommunications` | 4 | 332,552 | 1.5% |
| `building_cement_plants` | 5 | 293,770 | 1.3% |
| `building_wheat_farm` | 41 | 276,381 | 1.2% |
| `building_hydroelectric_power_plant` | 2 | 270,362 | 1.2% |
| `building_media_industry` | 3 | 255,690 | 1.1% |
| `building_sulfur_mine` | 8 | 195,320 | 0.9% |
| `building_lead_mine` | 10 | 176,610 | 0.8% |
| `building_motor_industry` | 2 | 129,726 | 0.6% |
| `building_chemical_plants` | 5 | 127,370 | 0.6% |
| `building_combustion_plant` | 2 | 124,738 | 0.6% |
| `building_livestock_ranch` | 5 | 124,615 | 0.6% |
| `building_copper_mine` | 4 | 112,244 | 0.5% |
| `building_glassworks` | 1 | 97,580 | 0.4% |
| `building_logging_camp` | 2 | 93,476 | 0.4% |
| `building_beverage_industries` | 5 | 90,690 | 0.4% |
| `building_aircraft_manufactories` | 1 | 72,738 | 0.3% |
| `building_electronic_components_manufactories` | 1 | 62,090 | 0.3% |
| `building_tool_manufactories` | 4 | 41,476 | 0.2% |
| `building_small_arms_manufactories` | 1 | 38,969 | 0.2% |
| **total** | **419** | **22,353,918** | **68.8% of the gap** |

## 2. Additions

Owner follows the existing pattern in this country's history. "PMs" are those of the existing block where one exists (only the level changes), otherwise those of `building_values.md`; every PM named was found in `common/production_methods`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_CATALONIA | `building_textile_manufactories` | 22 (new block) | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 1,330,648 | Catalan cotton and wool industry (Barcelona belt, Sabadell, Terrassa), Spain's largest manufacturing branch; held back by autarky but still its core | high | S5,S0 |
| STATE_CATALONIA | `building_service_sectors` | 12 (raise existing) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 997,656 | Barcelona commerce and personal services (2nd city, about 1.3 M inhabitants) | medium | S7 |
| STATE_CATALONIA | `building_skyscraper` | 10 (new block) | pm_typewriters_paper pm_office_telephones_skyscraper | financial district | 1,330,210 | Barcelona offices: insurers, trading houses, industrial head offices | medium | S7 |
| STATE_CATALONIA | `building_banks` | 1 (raise existing) | pm_traditional_financial_services | financial district | 103,938 | Barcelona banks and the Caixa de Pensions savings bank | medium | S0 |
| STATE_CATALONIA | `building_telecommunications` | 1 (raise existing) | pm_copper_lines pm_operator_switchboard | financial district | 83,138 | Telefonica network in Barcelona (state took control of CTNE in 1945) | medium | S10 |
| STATE_CATALONIA | `building_media_industry` | 1 (raise existing) | pm_print_and_radio | financial district | 85,230 | Barcelona press (La Vanguardia) and publishing houses | medium | S0 |
| STATE_CATALONIA | `building_chemical_plants` | 3 (new block) | pm_pre_war_chemicals pm_no_automation | financial district | 76,422 | Cros (Barcelona) acids and fertilisers; potash at Suria and Cardona | medium | S0 |
| STATE_CATALONIA | `building_paper_manufactories` | 2 (new block) | pm_pre_war_paper pm_no_automation | financial district | 166,338 | Catalan paper mills (Capellades and others) | medium | S0 |
| STATE_CATALONIA | `building_cement_plants` | 1 (raise existing) | pm_rotary_cement_kilns pm_pneumatic_hydraulic_control_for_cement_plants | financial district | 58,754 | Asland cement (Barcelona region) | medium | S0 |
| STATE_CATALONIA | `building_glassworks` | 1 (raise existing) | pm_pre_war_glassworking pm_powered_assembly_lines_industry_for_glassworks | financial district | 97,580 | Barcelona glass trade | low | S0 |
| STATE_CATALONIA | `building_food_industry` | 4 (raise existing) | pm_refrigerated_processing pm_canned_food pm_no_automation | financial district | 120,516 | Catalan flour, oil and canning plants | medium | S0 |
| STATE_CATALONIA | `building_beverage_industries` | 1 (new block) | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Penedes cava and wine, Barcelona breweries (Damm, Moritz) | medium | S0 |
| STATE_CATALONIA | `building_combustion_plant` | 1 (raise existing) | pm_coal_fired_plant | country | 62,369 | Barcelona thermal stations backing the Ebro-Pyrenees hydro system | medium | S0 |
| STATE_CATALONIA | `building_coal_mine` | 2 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 41,562 | Berga (Bergueda) lignite basin | high | S1,S0 |
| STATE_CATALONIA | `building_motor_industry` | 1 (raise existing) | pm_combustion_gas_engines_motors pm_no_electronics_motors pm_pneumatic_hydraulic_control_for_motor_industry | financial district | 64,863 | La Maquinista Terrestre y Maritima (engines, locomotives); ENASA founded 1946 in the La Sagrera Hispano-Suiza works | high | S8 |
| STATE_CATALONIA | `building_furniture_manufactories` | 1 (new block) | pm_traditional_furniture pm_no_home_appliances pm_powered_assembly_lines_industry_for_furniture_manufactories | financial district | 32,606 | Catalan wood and furniture trades | low | S0 |
| STATE_NEW_CASTILE | `building_service_sectors` | 24 (raise existing) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,995,312 | Madrid commerce and personal services (capital, about 1.6 M inhabitants) | medium | S7 |
| STATE_NEW_CASTILE | `building_skyscraper` | 18 (new block) | pm_typewriters_paper pm_office_telephones_skyscraper | financial district | 2,394,378 | Madrid head offices: INI (1941), state monopolies, insurers, company seats | medium | S7,S0 |
| STATE_NEW_CASTILE | `building_banks` | 4 (new block) | pm_traditional_financial_services | financial district | 415,752 | Banco de Espana, Banesto, Hispano Americano, Banco Central, Urquijo | high | S0 |
| STATE_NEW_CASTILE | `building_telecommunications` | 3 (new block) | pm_copper_lines pm_operator_switchboard | financial district | 249,414 | Telefonica head office; state control from 1945 | high | S10 |
| STATE_NEW_CASTILE | `building_media_industry` | 2 (new block) | pm_print_and_radio | financial district | 170,460 | Madrid press (ABC, Arriba, Ya) and Radio Nacional | high | S0 |
| STATE_NEW_CASTILE | `building_aircraft_manufactories` | 1 (new block) | pm_pre_war_aircraft pm_propeller_military_aircraft pm_no_automation | financial district | 72,738 | CASA works at Getafe | high | S11 |
| STATE_NEW_CASTILE | `building_food_industry` | 4 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 120,516 | Madrid food processing; La Mancha flour and oil mills | medium | S0 |
| STATE_NEW_CASTILE | `building_beverage_industries` | 1 (new block) | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Valdepenas / La Mancha wine; Mahou beer | medium | S0 |
| STATE_NEW_CASTILE | `building_coal_mine` | 3 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 62,343 | Puertollano coal basin (Ciudad Real) | high | S0 |
| STATE_NEW_CASTILE | `building_cement_plants` | 2 (new block) | pm_wet_process_kilns pm_no_automation | financial district | 117,508 | Cement works around Madrid (Valderrivas) | medium | S0 |
| STATE_NEW_CASTILE | `building_combustion_plant` | 1 (new block) | pm_coal_fired_plant | country | 62,369 | Madrid thermal stations | low | S0 |
| STATE_NEW_CASTILE | `building_wheat_farm` | 10 (new block) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_citrus_orchards pm_manual_transportation_agro | manor house | 67,410 | La Mancha / Toledo cereal estates | high | S0 |
| STATE_NEW_CASTILE | `building_electronic_components_manufactories` | 1 (new block) | pm_vacuum_tube_assemblies pm_no_semiconductor_integration pm_powered_assembly_lines_industry_for_electronic_components_manufactories | financial district | 62,090 | Standard Electrica (ITT) telephone-equipment works, Madrid | medium | S0 |
| STATE_NEW_CASTILE | `building_furniture_manufactories` | 2 (new block) | pm_traditional_furniture pm_no_home_appliances pm_powered_assembly_lines_industry_for_furniture_manufactories | financial district | 65,212 | Madrid wood and furniture trades | low | S0 |
| STATE_OLD_CASTILE | `building_service_sectors` | 10 (raise existing) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 831,380 | Commerce of Valladolid, Burgos, Logrono and the market towns | medium | S7 |
| STATE_OLD_CASTILE | `building_food_industry` | 10 (raise existing) | pm_no_automation pm_refrigerated_processing pm_canned_food | financial district | 301,290 | Flour milling of the wheat belt; beet-sugar refineries | medium | S0 |
| STATE_OLD_CASTILE | `building_beverage_industries` | 2 (new block) | pm_traditional_distillation_liquor pm_no_automation | financial district | 36,276 | La Rioja wine (Logrono hub), Ribera del Duero | high | S0 |
| STATE_OLD_CASTILE | `building_wheat_farm` | 10 (raise existing) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_manual_transportation_agro pm_citrus_orchards | manor house | 67,410 | Tierra de Campos / Valladolid wheat belt | high | S0 |
| STATE_OLD_CASTILE | `building_textile_manufactories` | 1 (new block) | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 60,484 | Palencia blankets, Burgos artificial-fibre mill | low | S12 |
| STATE_OLD_CASTILE | `building_furniture_manufactories` | 1 (new block) | pm_traditional_furniture pm_no_home_appliances pm_powered_assembly_lines_industry_for_furniture_manufactories | financial district | 32,606 | Soria pine sawmills and joinery | low | S0 |
| STATE_MURCIA | `building_lead_mine` | 4 (new block) | pm_manual_resource_extraction_lead pm_standard_process pm_manual_transportation_mines | financial district | 70,644 | Cartagena-Mazarron lead district (state trait sierra_minera_de_cartagena) | high | S0 |
| STATE_MURCIA | `building_shipyard` | 1 (new block) | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | financial district | 75,338 | Cartagena naval yard (SECN; Empresa Nacional Bazan from 1947) | high | S9 |
| STATE_MURCIA | `building_food_industry` | 10 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 301,290 | Murcia fruit and vegetable canning | medium | S0 |
| STATE_MURCIA | `building_service_sectors` | 6 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 498,828 | Commerce of Murcia, Cartagena, Albacete | medium | S7 |
| STATE_MURCIA | `building_hydroelectric_power_plant` | 1 (raise existing) | pm_hydroelectric_dam | country | 135,181 | Segura basin dams | low | S0 |
| STATE_MURCIA | `building_textile_manufactories` | 1 (raise existing) | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 60,484 | Murcia silk and esparto works | low | S0 |
| STATE_EXTREMADURA | `building_wheat_farm` | 10 (new block) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_citrus_orchards pm_manual_transportation_agro | manor house | 67,410 | Tierra de Barros / Badajoz cereal estates | high | S0 |
| STATE_EXTREMADURA | `building_livestock_ranch` | 5 (new block) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 124,615 | Dehesa merino sheep and Iberian pigs | high | S0 |
| STATE_EXTREMADURA | `building_food_industry` | 4 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 120,516 | Pork curing, flour and oil mills | medium | S0 |
| STATE_EXTREMADURA | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Commerce of Badajoz and Caceres | low | S7 |
| STATE_VALENCIA | `building_textile_manufactories` | 6 (new block) | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 362,904 | Alcoy woollens, Valencia silk, Crevillent rugs | medium | S0 |
| STATE_VALENCIA | `building_service_sectors` | 8 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Commerce of Valencia (3rd city) and the Levante ports | medium | S7 |
| STATE_VALENCIA | `building_skyscraper` | 2 (new block) | pm_typewriters_paper pm_office_telephones_skyscraper | financial district | 266,042 | Valencia offices: citrus exporters, Hidroelectrica Espanola, Banco de Valencia | low | S7 |
| STATE_VALENCIA | `building_banks` | 1 (new block) | pm_traditional_financial_services | financial district | 103,938 | Banco de Valencia | medium | S0 |
| STATE_VALENCIA | `building_food_industry` | 10 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 301,290 | Citrus packing (Spain's main farm export), rice mills, canning | high | S0 |
| STATE_VALENCIA | `building_furniture_manufactories` | 8 (new block) | pm_traditional_furniture pm_no_home_appliances pm_powered_assembly_lines_industry_for_furniture_manufactories | financial district | 260,848 | Valencia furniture district | medium | S0 |
| STATE_VALENCIA | `building_steelworks` | 2 (new block) | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | financial district | 70,708 | Altos Hornos del Mediterraneo, Sagunto | high | S0 |
| STATE_VALENCIA | `building_hydroelectric_power_plant` | 1 (new block) | pm_hydroelectric_dam | country | 135,181 | Jucar dams of Hidroelectrica Espanola | medium | S0 |
| STATE_VALENCIA | `building_fishing_wharf` | 1 (new block) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Valencia / Alicante coastal fishing | low | S0 |
| STATE_VALENCIA | `building_motor_industry` | 1 (new block) | pm_combustion_gas_engines_motors pm_no_electronics_motors pm_pneumatic_hydraulic_control_for_motor_industry | financial district | 64,863 | MACOSA (Valencia) locomotives and rolling stock | medium | S0 |
| STATE_VALENCIA | `building_tool_manufactories` | 2 (raise existing) | pm_basic_tools pm_no_precision_instruments pm_powered_assembly_lines_industry_for_tool_manufactories | financial district | 20,738 | Ibi toy and metal-goods workshops | low | S0 |
| STATE_GALICIA | `building_fishing_wharf` | 5 (new block) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 181,690 | Vigo and A Coruna, Spain's leading fishing ports | high | S0 |
| STATE_GALICIA | `building_food_industry` | 8 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 241,032 | Vigo fish canning | high | S0 |
| STATE_GALICIA | `building_shipyard` | 2 (new block) | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | financial district | 150,676 | Ferrol naval yard (SECN, Bazan from 1947), Vigo yards (Barreras) | high | S9 |
| STATE_GALICIA | `building_service_sectors` | 6 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 498,828 | Commerce of Vigo, A Coruna, Santiago | medium | S7 |
| STATE_GALICIA | `building_logging_camp` | 2 (new block) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 93,476 | Galician pine forestry | medium | S0 |
| STATE_GALICIA | `building_iron_mine` | 1 (raise existing) | pm_mechanized_extraction_iron pm_bulk_rail_transportation_mines pm_bulk_explosives_iron | financial district | 36,369 | Bierzo iron ore (the Ponferrada hub lies in this state) | medium | S0 |
| STATE_GALICIA | `building_banks` | 1 (new block) | pm_traditional_financial_services | financial district | 103,938 | Banco Pastor (A Coruna) | high | S0 |
| STATE_GALICIA | `building_furniture_manufactories` | 2 (raise existing) | pm_traditional_furniture pm_no_home_appliances pm_no_automation | financial district | 65,212 | Galician sawmills and joinery | low | S0 |
| STATE_LOWER_ANDALUSIA | `building_sulfur_mine` | 8 (raise existing) | pm_manual_resource_extraction_sulfur pm_standard_process pm_manual_transportation_mines | financial district | 195,320 | Huelva pyrite belt (Tharsis, Riotinto), a main Spanish mineral export | high | S13 |
| STATE_LOWER_ANDALUSIA | `building_copper_mine` | 4 (raise existing) | pm_manual_resource_extraction_copper pm_standard_process pm_manual_transportation_mines | financial district | 112,244 | Riotinto copper (British-owned until 1954) | high | S13 |
| STATE_LOWER_ANDALUSIA | `building_food_industry` | 3 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 90,387 | Olive-oil mills of Seville and Cordoba | high | S0 |
| STATE_LOWER_ANDALUSIA | `building_beverage_industries` | 1 (new block) | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Jerez sherry and brandy | high | S0 |
| STATE_LOWER_ANDALUSIA | `building_shipyard` | 1 (new block) | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | financial district | 75,338 | Cadiz (Matagorda, Echevarrieta) and Seville yards | high | S9 |
| STATE_LOWER_ANDALUSIA | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Seville commerce | medium | S7 |
| STATE_LOWER_ANDALUSIA | `building_cement_plants` | 1 (new block) | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Seville cement works | low | S0 |
| STATE_UPPER_ANDALUSIA | `building_lead_mine` | 6 (new block) | pm_manual_resource_extraction_lead pm_standard_process pm_manual_transportation_mines | financial district | 105,966 | Linares-La Carolina lead district (Jaen) | high | S0 |
| STATE_UPPER_ANDALUSIA | `building_iron_mine` | 1 (new block) | pm_manual_resource_extraction_iron pm_standard_process pm_manual_transportation_mines | financial district | 36,369 | Alquife iron mines (Granada) | high | S0 |
| STATE_UPPER_ANDALUSIA | `building_food_industry` | 6 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 180,774 | Jaen olive-oil mills; Granada sugar mills | high | S0 |
| STATE_UPPER_ANDALUSIA | `building_service_sectors` | 3 (raise existing) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Commerce of Malaga and Granada | medium | S7 |
| STATE_CANARY_ISLANDS | `building_fishing_wharf` | 2 (new block) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 72,676 | Canary fleet on the Saharan bank | medium | S0 |
| STATE_CANARY_ISLANDS | `building_service_sectors` | 3 (raise existing) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Free-port commerce of Las Palmas and Santa Cruz | medium | S7 |
| STATE_CANARY_ISLANDS | `building_food_industry` | 2 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Banana and tomato packing for export | medium | S0 |
| STATE_BASQUE_COUNTRY | `building_iron_mine` | 6 (raise existing) | pm_manual_transportation_mines pm_standard_process pm_mechanized_extraction_iron | financial district | 218,214 | Vizcaya hematite mines (Somorrostro, Gallarta) | high | S0 |
| STATE_BASQUE_COUNTRY | `building_steelworks` | 6 (raise existing) | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | financial district | 212,124 | Altos Hornos de Vizcaya (Barakaldo/Sestao), Spain's largest steelmaker | high | S4,S14 |
| STATE_BASQUE_COUNTRY | `building_shipyard` | 2 (raise existing) | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | financial district | 150,676 | Euskalduna (Bilbao) and SECN Sestao yards | high | S9 |
| STATE_BASQUE_COUNTRY | `building_service_sectors` | 4 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 332,552 | Commerce of Bilbao and San Sebastian | medium | S7 |
| STATE_BASQUE_COUNTRY | `building_banks` | 2 (raise existing) | pm_traditional_financial_services | financial district | 207,876 | Banco de Bilbao and Banco de Vizcaya | high | S15 |
| STATE_BASQUE_COUNTRY | `building_skyscraper` | 2 (new block) | pm_typewriters_paper pm_office_telephones_skyscraper | financial district | 266,042 | Bilbao head offices: Iberduero, insurers, shipping lines | medium | S0 |
| STATE_BASQUE_COUNTRY | `building_paper_manufactories` | 2 (new block) | pm_pre_war_paper pm_no_automation | financial district | 166,338 | Tolosa paper mills (Papelera Espanola) | high | S0 |
| STATE_BASQUE_COUNTRY | `building_fishing_wharf` | 3 (new block) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 109,014 | Pasaia, Bermeo, Ondarroa fleets | high | S0 |
| STATE_BASQUE_COUNTRY | `building_tool_manufactories` | 2 (new block) | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 20,738 | Eibar / Elgoibar machine tools and metal goods | high | S0 |
| STATE_BASQUE_COUNTRY | `building_small_arms_manufactories` | 1 (new block) | pm_semi_automatic_rifles pm_no_artillery_prod pm_no_automation | financial district | 38,969 | Eibar pistol makers (Star, Llama, Astra) | high | S0 |
| STATE_LEON | `building_coal_mine` | 8 (raise existing) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 166,248 | Leon coal basins (Sabero, Villablino, Cistierna) | high | S1,S0 |
| STATE_LEON | `building_textile_manufactories` | 1 (new block) | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 60,484 | Bejar woollen mills (Salamanca) | medium | S0 |
| STATE_LEON | `building_food_industry` | 3 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 90,387 | Flour and beet-sugar mills | low | S0 |
| STATE_LEON | `building_service_sectors` | 3 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Commerce of Leon, Salamanca, Zamora | low | S7 |
| STATE_LEON | `building_wheat_farm` | 5 (raise existing) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_manual_transportation_agro pm_citrus_orchards | manor house | 33,705 | Salamanca / Zamora cereal land | high | S0 |
| STATE_ARAGON | `building_coal_mine` | 3 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 62,343 | Teruel lignite (Utrillas, Andorra) | high | S0 |
| STATE_ARAGON | `building_iron_mine` | 2 (new block) | pm_manual_resource_extraction_iron pm_standard_process pm_manual_transportation_mines | financial district | 72,738 | Ojos Negros iron mines (Teruel), feeding Sagunto | high | S0 |
| STATE_ARAGON | `building_food_industry` | 5 (new block) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 150,645 | Zaragoza beet-sugar refineries and flour mills | medium | S0 |
| STATE_ARAGON | `building_service_sectors` | 4 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 332,552 | Zaragoza commerce | medium | S7 |
| STATE_ARAGON | `building_wheat_farm` | 6 (new block) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_citrus_orchards pm_manual_transportation_agro | manor house | 40,446 | Aragonese dry-farmed cereals | high | S0 |
| STATE_ARAGON | `building_chemical_plants` | 1 (new block) | pm_pre_war_chemicals pm_no_automation | financial district | 25,474 | Electrochemical works at Sabinanigo and Monzon | medium | S0 |
| STATE_ASTURIAS | `building_coal_mine` | 12 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 249,372 | Nalon and Caudal basins: more than half of Spanish hard coal | high | S1,S2,S3,S6 |
| STATE_ASTURIAS | `building_steelworks` | 3 (new block) | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | financial district | 106,062 | Duro Felguera (La Felguera), Fabrica de Mieres, Nueva Montana (Santander) | high | S4,S0 |
| STATE_ASTURIAS | `building_cement_plants` | 1 (new block) | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Tudela Veguin cement | medium | S0 |
| STATE_ASTURIAS | `building_chemical_plants` | 1 (new block) | pm_pre_war_chemicals pm_no_automation | financial district | 25,474 | Solvay soda works, Torrelavega (Cantabria lies in this state) | high | S0 |
| STATE_ASTURIAS | `building_service_sectors` | 1 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Commerce of Oviedo, Gijon, Santander | low | S7 |

## 3. History blocks

Indentation and style follow `common/history/buildings` (tabs, `key={`, quoted strings; those files are UTF-8 with BOM and, as checked on 2026-11-24, **LF** line endings, not CRLF as `.claude/rules/history.md` says). Where the country already has the building in that state, only the `levels=` line of the existing block changes (line numbers as of 2026-11-24); a second `create_building` for the same building in the same state was avoided because whether the engine merges or duplicates it is unverified. New blocks go inside the existing `s:STATE_X={ region_state:SPA={ ... } }` block.

### STATE_CATALONIA

Level changes in existing blocks:

- building_service_sectors: raise the existing block, 01_south_europe.txt line 5598: levels=1 -> levels=13
- building_banks: raise the existing block, 01_south_europe.txt line 5698: levels=1 -> levels=2
- building_telecommunications: raise the existing block, 01_south_europe.txt line 5763: levels=1 -> levels=2
- building_media_industry: raise the existing block, 01_south_europe.txt line 5636: levels=1 -> levels=2
- building_cement_plants: raise the existing block, 01_south_europe.txt line 5722: levels=1 -> levels=2
- building_glassworks: raise the existing block, 01_south_europe.txt line 5749: levels=1 -> levels=2
- building_food_industry: raise the existing block, 01_south_europe.txt line 5829: levels=1 -> levels=5
- building_combustion_plant: raise the existing block, 01_south_europe.txt line 5624: levels=1 -> levels=2
- building_motor_industry: raise the existing block, 01_south_europe.txt line 5843: levels=5 -> levels=6

New blocks:

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=22
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_skyscraper"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=10
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_typewriters_paper" "pm_office_telephones_skyscraper" }
			}
			create_building={
				building="building_chemical_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_chemicals" "pm_no_automation" }
			}
			create_building={
				building="building_paper_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_paper" "pm_no_automation" }
			}
			create_building={
				building="building_beverage_industries"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_distillation_liquor" "pm_no_automation" }
			}
			create_building={
				building="building_coal_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_furniture_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_CATALONIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_furniture" "pm_no_home_appliances" "pm_powered_assembly_lines_industry_for_furniture_manufactories" }
			}
```

### STATE_NEW_CASTILE

Level changes in existing blocks:

- building_service_sectors: raise the existing block, 01_south_europe.txt line 4547: levels=1 -> levels=25

New blocks:

```
			create_building={
				building="building_skyscraper"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=18
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_typewriters_paper" "pm_office_telephones_skyscraper" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=4
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_copper_lines" "pm_operator_switchboard" }
			}
			create_building={
				building="building_media_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_aircraft_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_aircraft" "pm_propeller_military_aircraft" "pm_no_automation" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=4
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_beverage_industries"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_distillation_liquor" "pm_no_automation" }
			}
			create_building={
				building="building_coal_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_combustion_plant"
				add_ownership={
					country={
						country="c:SPA"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_coal_fired_plant" }
			}
			create_building={
				building="building_wheat_farm"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:SPA"
						levels=10
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_wheat_farm" "pm_manual_harvesting" "pm_citrus_orchards" "pm_manual_transportation_agro" }
			}
			create_building={
				building="building_electronic_components_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_vacuum_tube_assemblies" "pm_no_semiconductor_integration" "pm_powered_assembly_lines_industry_for_electronic_components_manufactories" }
			}
			create_building={
				building="building_furniture_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_NEW_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_furniture" "pm_no_home_appliances" "pm_powered_assembly_lines_industry_for_furniture_manufactories" }
			}
```

### STATE_OLD_CASTILE

Level changes in existing blocks:

- building_service_sectors: raise the existing block, 01_south_europe.txt line 5052: levels=1 -> levels=11
- building_food_industry: raise the existing block, 01_south_europe.txt line 5111: levels=1 -> levels=11
- building_wheat_farm: raise the existing block, 01_south_europe.txt line 4966: levels=27 -> levels=37

New blocks:

```
			create_building={
				building="building_beverage_industries"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_OLD_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_distillation_liquor" "pm_no_automation" }
			}
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_OLD_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_furniture_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_OLD_CASTILE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_furniture" "pm_no_home_appliances" "pm_powered_assembly_lines_industry_for_furniture_manufactories" }
			}
```

### STATE_MURCIA

Level changes in existing blocks:

- building_hydroelectric_power_plant: raise the existing block, 01_south_europe.txt line 12614: levels=1 -> levels=2
- building_textile_manufactories: raise the existing block, 01_south_europe.txt line 12653: levels=1 -> levels=2

New blocks:

```
			create_building={
				building="building_lead_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=4
						region="STATE_MURCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_lead" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_shipyard"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_MURCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_cargo_ships" "pm_refined_oil_propulsion" "pm_no_automation" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=10
						region="STATE_MURCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=6
						region="STATE_MURCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_EXTREMADURA

New blocks:

```
			create_building={
				building="building_wheat_farm"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:SPA"
						levels=10
						region="STATE_EXTREMADURA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_wheat_farm" "pm_manual_harvesting" "pm_citrus_orchards" "pm_manual_transportation_agro" }
			}
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:SPA"
						levels=5
						region="STATE_EXTREMADURA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=4
						region="STATE_EXTREMADURA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_EXTREMADURA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_VALENCIA

Level changes in existing blocks:

- building_tool_manufactories: raise the existing block, 01_south_europe.txt line 6636: levels=2 -> levels=4

New blocks:

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=6
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=8
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_skyscraper"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_typewriters_paper" "pm_office_telephones_skyscraper" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=10
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_furniture_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=8
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_furniture" "pm_no_home_appliances" "pm_powered_assembly_lines_industry_for_furniture_manufactories" }
			}
			create_building={
				building="building_steelworks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_early_steelmaking" "pm_no_electric_steelmaking" "pm_no_automation" }
			}
			create_building={
				building="building_hydroelectric_power_plant"
				add_ownership={
					country={
						country="c:SPA"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_hydroelectric_dam" }
			}
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			create_building={
				building="building_motor_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_VALENCIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_combustion_gas_engines_motors" "pm_no_electronics_motors" "pm_pneumatic_hydraulic_control_for_motor_industry" }
			}
```

### STATE_GALICIA

Level changes in existing blocks:

- building_iron_mine: raise the existing block, 01_south_europe.txt line 4686: levels=2 -> levels=3
- building_furniture_manufactories: raise the existing block, 01_south_europe.txt line 4647: levels=5 -> levels=7

New blocks:

```
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=5
						region="STATE_GALICIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=8
						region="STATE_GALICIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_shipyard"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_GALICIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_cargo_ships" "pm_refined_oil_propulsion" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=6
						region="STATE_GALICIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_logging_camp"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_GALICIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_GALICIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
```

### STATE_LOWER_ANDALUSIA

Level changes in existing blocks:

- building_sulfur_mine: raise the existing block, 01_south_europe.txt line 6157: levels=5 -> levels=13
- building_copper_mine: raise the existing block, 01_south_europe.txt line 6194: levels=2 -> levels=6

New blocks:

```
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_LOWER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_beverage_industries"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_LOWER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_distillation_liquor" "pm_no_automation" }
			}
			create_building={
				building="building_shipyard"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_LOWER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_cargo_ships" "pm_refined_oil_propulsion" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_LOWER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_LOWER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
```

### STATE_UPPER_ANDALUSIA

Level changes in existing blocks:

- building_service_sectors: raise the existing block, 01_south_europe.txt line 6419: levels=1 -> levels=4

New blocks:

```
			create_building={
				building="building_lead_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=6
						region="STATE_UPPER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_lead" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_iron_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_UPPER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_iron" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=6
						region="STATE_UPPER_ANDALUSIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
```

### STATE_CANARY_ISLANDS

Level changes in existing blocks:

- building_service_sectors: raise the existing block, 01_south_europe.txt line 8081: levels=1 -> levels=4

New blocks:

```
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_CANARY_ISLANDS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_CANARY_ISLANDS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
```

### STATE_BASQUE_COUNTRY

Level changes in existing blocks:

- building_iron_mine: raise the existing block, 01_south_europe.txt line 5230: levels=2 -> levels=8
- building_steelworks: raise the existing block, 01_south_europe.txt line 5278: levels=3 -> levels=9
- building_shipyard: raise the existing block, 01_south_europe.txt line 5265: levels=1 -> levels=3
- building_banks: raise the existing block, 01_south_europe.txt line 5292: levels=1 -> levels=3

New blocks:

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=4
						region="STATE_BASQUE_COUNTRY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_skyscraper"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_BASQUE_COUNTRY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_typewriters_paper" "pm_office_telephones_skyscraper" }
			}
			create_building={
				building="building_paper_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_BASQUE_COUNTRY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_paper" "pm_no_automation" }
			}
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_BASQUE_COUNTRY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			create_building={
				building="building_tool_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_BASQUE_COUNTRY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_rudimentary_tools" "pm_no_precision_instruments" "pm_no_automation" }
			}
			create_building={
				building="building_small_arms_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_BASQUE_COUNTRY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_semi_automatic_rifles" "pm_no_artillery_prod" "pm_no_automation" }
			}
```

### STATE_LEON

Level changes in existing blocks:

- building_coal_mine: raise the existing block, 01_south_europe.txt line 12728: levels=1 -> levels=9
- building_wheat_farm: raise the existing block, 01_south_europe.txt line 12704: levels=9 -> levels=14

New blocks:

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_LEON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_LEON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_LEON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_ARAGON

New blocks:

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_ARAGON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_iron_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=2
						region="STATE_ARAGON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_iron" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=5
						region="STATE_ARAGON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=4
						region="STATE_ARAGON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_wheat_farm"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:SPA"
						levels=6
						region="STATE_ARAGON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_wheat_farm" "pm_manual_harvesting" "pm_citrus_orchards" "pm_manual_transportation_agro" }
			}
			create_building={
				building="building_chemical_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_ARAGON"
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_chemicals" "pm_no_automation" }
			}
```

### STATE_ASTURIAS

New blocks:

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=12
						region="STATE_ASTURIAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_steelworks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=3
						region="STATE_ASTURIAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_early_steelmaking" "pm_no_electric_steelmaking" "pm_no_automation" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_ASTURIAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_chemical_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_ASTURIAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_chemicals" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:SPA"
						levels=1
						region="STATE_ASTURIAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

## 4. Checks

### Workforce (70% rule)

| state | jobs added | spare workforce (data pack) | share of spare used | within 70% |
|---|---|---|---|---|
| STATE_CATALONIA | 492.7k | 0.71 M | 69% | yes |
| STATE_NEW_CASTILE | 561.5k | 0.82 M | 68% | yes |
| STATE_OLD_CASTILE | 213.7k | 0.73 M | 29% | yes |
| STATE_MURCIA | 143.9k | 0.82 M | 18% | yes |
| STATE_EXTREMADURA | 100.0k | 0.84 M | 12% | yes |
| STATE_VALENCIA | 281.6k | 0.68 M | 41% | yes |
| STATE_GALICIA | 214.7k | 0.46 M | 47% | yes |
| STATE_LOWER_ANDALUSIA | 100.0k | 0.15 M | 67% | yes |
| STATE_UPPER_ANDALUSIA | 83.0k | 0.14 M | 59% | yes |
| STATE_CANARY_ISLANDS | 60.0k | 0.34 M | 18% | yes |
| STATE_BASQUE_COUNTRY | 186.0k | 0.28 M | 66% | yes |
| STATE_LEON | 92.9k | 0.33 M | 28% | yes |
| STATE_ARAGON | 103.0k | 0.25 M | 41% | yes |
| STATE_ASTURIAS | 51.0k | 0.08 M | 64% | yes |

### Capped resources (levels from every owner in the state, read from `common/history/buildings`; caps from `map_data/state_regions`)

| state | building | levels now (all owners) | added | after | cap | ok |
|---|---|---|---|---|---|---|
| STATE_CATALONIA | `building_coal_mine` | 0 | 2 | 2 | 14 | yes |
| STATE_NEW_CASTILE | `building_coal_mine` | 0 | 3 | 3 | 7 | yes |
| STATE_MURCIA | `building_lead_mine` | 0 | 4 | 4 | 21 | yes |
| STATE_MURCIA | `building_hydroelectric_power_plant` | 1 | 1 | 2 | 14 | yes |
| STATE_VALENCIA | `building_hydroelectric_power_plant` | 0 | 1 | 1 | 16 | yes |
| STATE_VALENCIA | `building_fishing_wharf` | 0 | 1 | 1 | 10 | yes |
| STATE_GALICIA | `building_fishing_wharf` | 0 | 5 | 5 | 8 | yes |
| STATE_GALICIA | `building_iron_mine` | 2 | 1 | 3 | 4 | yes |
| STATE_LOWER_ANDALUSIA | `building_sulfur_mine` | 5 | 8 | 13 | 44 | yes |
| STATE_LOWER_ANDALUSIA | `building_copper_mine` | 2 | 4 | 6 | 19 | yes |
| STATE_UPPER_ANDALUSIA | `building_lead_mine` | 0 | 6 | 6 | 46 | yes |
| STATE_UPPER_ANDALUSIA | `building_iron_mine` | 1 | 1 | 2 | 7 | yes |
| STATE_CANARY_ISLANDS | `building_fishing_wharf` | 0 | 2 | 2 | 4 | yes |
| STATE_BASQUE_COUNTRY | `building_iron_mine` | 2 | 6 | 8 | 65 | yes |
| STATE_BASQUE_COUNTRY | `building_fishing_wharf` | 0 | 3 | 3 | 10 | yes |
| STATE_LEON | `building_coal_mine` | 1 | 8 | 9 | 12 | yes |
| STATE_ARAGON | `building_coal_mine` | 0 | 3 | 3 | 18 | yes |
| STATE_ARAGON | `building_iron_mine` | 0 | 2 | 2 | 5 | yes |
| STATE_ASTURIAS | `building_coal_mine` | 0 | 12 | 12 | 72 | yes |

### Arable land (farms, plantations, ranches and logging camps share the state's `arable_land`; every added type checked against `arable_resources`)

| state | arable levels now (all owners) | added | after | arable_land | types allowed |
|---|---|---|---|---|---|
| STATE_NEW_CASTILE | 43 | 10 | 53 | 167 | yes |
| STATE_OLD_CASTILE | 31 | 10 | 41 | 178 | yes |
| STATE_EXTREMADURA | 0 | 15 | 15 | 156 | yes |
| STATE_GALICIA | 9 | 2 | 11 | 122 | yes |
| STATE_LEON | 9 | 5 | 14 | 97 | yes |
| STATE_ARAGON | 0 | 6 | 6 | 81 | yes |

## 5. Closing the rest of the gap: options, not recommended without a decision

| option | levels | net gain | gap closed after | historical standing |
|---|---|---|---|---|
| A. More provincial services: `service_sectors` +15 Old Castile, +15 Murcia, +10 Extremadura, +10 Valencia, +5 Leon, +5 Canary Islands (all stay under 70% of spare) | 60 | 4,988,280 | about 84% | Weak: pushes service employment about 0.6 M above the 1950 level. Only defensible if the team reads `service_sectors` as also covering artisans, domestic service and transport workers. |
| B. Hydro caps where Spain's 1946 hydro actually was (Catalonia: Ebro/Pyrenees; Leon: Duero, Ricobayo; Aragon: Pyrenees; Basque Country/Navarre), then `hydroelectric_power_plant` +5 there. Needs `capped_resources` edits in `map_data/state_regions` | 5 | 675,905 | +2 points | Good, and it would also let the 2 hydro levels proposed above move out of Murcia/Valencia, where they were put only because those are the only Spanish states with a hydro cap. |
| C. Allow `building_banana_plantation` in STATE_CANARY_ISLANDS (`arable_resources`), +4 | 4 | 207,752 | +0.6 points | Good: Canary bananas were the islands' main export; the mod instead has 35 banana levels in Spanish Morocco. |
| D. Coal caps for the Bierzo (STATE_GALICIA, Ponferrada) and Penarroya-Belmez (STATE_LOWER_ANDALUSIA, Cordoba), +4 each | 8 | 166,248 | +0.5 points | Good for the Bierzo; Lower Andalusia has little spare workforce. |
| E. Wine and olive oil as farm buildings: `building_vineyard` is in the `arable_resources` of most Spanish states but not in `building_values.md`; there is no olive building. | - | not priced | - | Historically the two largest commercial crops after cereals. Needs a value for `building_vineyard` first. |

Options A+B+C+D together would bring the proposal to about 87% of the gap.

## 6. Facts not verified, and assumptions

- **Not verified with a fetched source this session:** the 1950 sector shares (taken from search summaries, S7); every firm and plant named with source S0 (Cros, Asland, MACOSA, Standard Electrica, Banco Pastor, Tudela Veguin, Solvay Torrelavega, Sabinanigo, Papelera Espanola, Eibar gunmakers, Bejar mills and others): well established in Spanish economic history but checked from memory; the 1946 values of coal, steel, pyrites, cement and textile employment (only the 1942-43 coal figure, S1, and the 1940-54 steel range, S4, were found).
- **No tonnage-to-level calibration exists** in the data pack, so levels are sized by employment and by proportion to Italy in this mod, not by output.
- **State geography** was inferred from hub names (vanilla plus the mod's renames). STATE_MURCIA and STATE_VALENCIA both carry Cartagena/Murcia names; the Levante additions are split between them by population, and Alcoy is assumed to be in STATE_VALENCIA.
- **Owner buildings:** SPA's history never creates `building_financial_district` or `building_manor_house` explicitly, it only names them as owners, so new owners in STATE_EXTREMADURA (manor house, financial district) and STATE_LEON / STATE_ARAGON (manor house) follow the same assumption that the engine creates them. Check in game that the levels are not dropped.
- **PMs:** existing blocks keep their PMs (some are more advanced than `building_values.md`, e.g. `pm_mechanized_extraction_iron` in the Basque iron mine and `pm_rotary_cement_kilns`); their per-level value may therefore differ slightly from the `building_values.md` figure used in the totals.
- **Arable land** is treated as one pool shared by farms, plantations, ranches and logging camps. The law-driven subsistence reserve (`state_minimum_incorporated_subsistence_arable_land_add`) is not set by the mod's laws (only by an institution, -0.05), so it was ignored.
- **Not proposed, with reason:** Almaden mercury (no mercury good or mine in the mod); Spanish Morocco iron (Rif mines: no iron cap in STATE_AL_RIF, and almost no spare workforce); tourism (`hotels`: Spain had well under a million foreign visitors in the late 1940s); `construction_sector` (not in `building_values.md`); railways and ports (not in `building_values.md`).
- **Possible errors in the existing history** noticed in passing, not part of this proposal: 24 levels of sugar and 19 of cotton plantation in New Castile and 35 banana levels in Spanish Morocco have no 1946 basis; Catalonia's 39 university and 61 trade-centre levels look like Madrid's, not Barcelona's.


## Sources

- **S0**: General economic-history knowledge of the named firm or district (company histories, Wikipedia articles on the firms); not fetched this session, so check before relying on detail.
- **S1**: UK Hansard, written answer 7 March 1944, "Spain (Domestic Fuel Supplies)": Spanish coal output about 6.5 Mt a year in 1930-35 and about 10.5 Mt in 1942 and 1943 (partly a change to unscreened counting). https://api.parliament.uk/historic-hansard/written-answers/1944/mar/07/spain-domestic-fuel-supplies
- **S2**: Cambridge University Press, "The Spanish Economy", chapter Energy: Asturias traditionally about three-fifths of domestic coal output; production back to normal in 1939. https://cambridge.org/core/books/spanish-economy/energy/F4378875FD29F4CBB512D020144BAD05
- **S3**: Universidad de Oviedo, Movimiento obrero en Asturias durante el franquismo, annexes: about 30,000 in Asturian mining in 1950, 49,000 in 1958 (read through a search summary only). https://www.unioviedo.es/AFOHSA/wp-content/uploads/2018/07/MovimientoObreroAsturiasFranquismo_IndiceANEXOS.pdf
- **S4**: Revista Nacional de Arquitectura no. 149 (1954), pp. 17-18: Spanish steel output between about 650,000 and 900,000 t a year from 1940 to 1954 (search summary). https://coam.org/media/Default%20Files/fundacion/biblioteca/revista-arquitectura-100/1946-1958/docs/revista-articulos/revista-nacional-arquitectura-1954-n149-pag17-18.pdf
- **S5**: Wikipedia, History of the cotton industry in Catalonia (autarky from 1939 cut the industry off from the postwar recovery). https://en.wikipedia.org/wiki/History_of_the_cotton_industry_in_Catalonia
- **S6**: Wikipedia, Mining Basins (Asturias). https://en.wikipedia.org/wiki/Mining_Basins_(Asturias)
- **S7**: Sector shares: about half of Spanish workers in agriculture in 1950 and about a quarter in services (search summaries of Statista and academic sources; the exact 1950 census table was not retrieved). https://statista.com/statistics/1240387/spain-employment-by-sector-1950-1973
- **S8**: Wikipedia, Enasa: incorporated 1946 (decree of 1 May 1946), took over the Hispano-Suiza automotive works at La Sagrera, Barcelona. https://en.wikipedia.org/wiki/Enasa
- **S9**: Shipbuilding: SECN yards at Ferrol, Cartagena and Sestao passed to Empresa Nacional Bazan (1947); Euskalduna, Cadiz and Seville yards. From general knowledge, not fetched.
- **S10**: Telefonica: the Spanish state bought ITT's controlling stake in CTNE in 1945. From general knowledge, not fetched. https://en.wikipedia.org/wiki/Telef%C3%B3nica
- **S11**: CASA (Construcciones Aeronauticas SA), Getafe works. https://en.wikipedia.org/wiki/Construcciones_Aeron%C3%A1uticas_SA
- **S12**: Study of the Burgos artificial-fibre industry under autarky (Universidad de Oviedo journal, 2023; search summary). https://reunido.uniovi.es/index.php/RCG/article/download/19782/15794/60168
- **S13**: Riotinto and Tharsis pyrite/copper mines, Huelva. From general knowledge, not fetched. https://en.wikipedia.org/wiki/Rio_Tinto_(corporation)
- **S14**: Altos Hornos de Vizcaya. https://en.wikipedia.org/wiki/Altos_Hornos_de_Vizcaya
- **S15**: Banco de Bilbao and Banco de Vizcaya (later BBVA). https://en.wikipedia.org/wiki/BBVA
