# Proposal: 1946 building additions for WAU (West African Union / French West Africa)

WAU is the mod's "West African Union" (`localization/english/replace/map/countries_l_english.yml`): in 1946 this is French West Africa (AOF) without Togo, i.e. Senegal (shared state with GAM), Mauritania (2 states), French Sudan / Mali (3 states: Western Mali = Bamako/Kayes, Eastern Mali = Segou/Mopti/Sikasso, Timbuktu = Gao/Timbuktu), Niger (Outer Hausaland = Niamey/Zinder/Maradi, Niger = Agadez), Upper Volta (Volta), French Guinea (shared state with GNB), Ivory Coast (Ivory Coast = Abidjan/Bouake/Korhogo, Windward Coast = Daloa/Sassandra/Man, from vanilla hub names) and Dahomey.

## 1. Summary

- Gap to close: **4,393,583** game money a year (data pack).
- Proposed net gain: **4,308,590** (98.1% of the gap, inside the +/-10% band).
- Largest sectors: coffee/cocoa in the Ivory Coast (proxy `building_coffee_plantation`, the mod's Gold Coast convention), Dakar's commerce and administration-driven trade (`building_service_sectors`), groundnut oil mills and palm processing (`building_food_industry`), Guinea bananas, then timber, livestock and fishing. Groundnut farming, AOF's biggest export, has no matching building; it is represented by low-value `building_millet_farm` levels in the groundnut zones, so its weight in GDP terms is understated and taken up by the oil mills and trade.
- Everything is placed where the activity was; no mines are proposed (Guinea bauxite and iron started only in the 1950s, gold and diamonds were artisanal or small, and none of the WAU states has a mining cap in `map_data`).


## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_SENEGAL | `building_service_sectors` | 8 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Dakar: seat of the AOF Government-General, naval base, Dakar-Niger railway terminus (Dakar-Rufisque 182,032 inhabitants in 1944); the groundnut trade ("traite") was run by trading houses (CFAO, SCOA, Maurel & Prom, Peyrissac) through Dakar, Rufisque and Kaolack | high (activity) / medium (size) | S1, S3 |
| STATE_SENEGAL | `building_food_industry` | 6 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 180,774 | Groundnut oil mills (Dakar, Rufisque, Kaolack, Ziguinchor): AOF groundnut-oil exports rose from 6,000 t (1938) to 27,842 t realised in wartime; also flour, bakeries, soap | high (activity) / medium (size) | S1, S4 |
| STATE_SENEGAL | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Banque de l'Afrique occidentale (bank of issue for AOF) and the branches of French commercial banks in Dakar | high | S5 |
| STATE_SENEGAL | `building_millet_farm` | 15 | pm_simple_farming_building_millet_farm pm_manual_harvesting pm_fig_orchards_millet pm_manual_transportation_agro | manor house | 101,115 | Proxy for the groundnut basin (Kaolack, Thies, Diourbel, Louga): groundnuts were AOF's largest export (1938: 369,000 t in shell + 169,000 t shelled), grown in rotation with millet; the mod has no groundnut or oilseed good | high (activity) / low (building choice) | S1 |
| STATE_SENEGAL | `building_fishing_wharf` | 3 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 109,014 | Lebou artisanal fishing at Dakar and the Petite Cote | medium | S6 |
| STATE_IVORY_COAST | `building_coffee_plantation` | 9 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 841,842 | Cocoa and coffee belt of the south-east and centre (Abengourou, Dimbokro, Agboville, Bouake); stands in for cocoa as the mod already does for the Gold Coast (STATE_GOLD_COAST has coffee_plantation 4 and no cocoa building). AOF 1938: cocoa 53,000 t, coffee 14,500 t, nearly all from the Ivory Coast | high (activity) / medium (size) | S1, S2 |
| STATE_IVORY_COAST | `building_logging_camp` | 3 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 140,214 | Timber exports (AOF 1938: 66,000 t, mainly Ivory Coast mahogany, via Port-Bouet/Grand-Bassam) | high | S1, S2 |
| STATE_IVORY_COAST | `building_banana_plantation` | 1 | pm_traditional_growing_banana_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 51,938 | Ivory Coast banana plantations, then small next to Guinea | medium | S2 |
| STATE_IVORY_COAST | `building_service_sectors` | 2 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Abidjan, Grand-Bassam and Bouake trading houses and the produce trade; Abidjan lagoon-port works begun 1937 | medium | S1 |
| STATE_IVORY_COAST | `building_textile_manufactories` | 1 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 60,484 | Gonfreville cotton spinning and weaving mill at Bouake (founded in the 1920s) | medium | S7 |
| STATE_WINDWARD_COAST | `building_coffee_plantation` | 4 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 374,152 | Western Ivory Coast (Daloa, Gagnoa, Soubre, Man): coffee and cocoa frontier, smaller than the south-east in 1946 | medium | S2 |
| STATE_WINDWARD_COAST | `building_logging_camp` | 2 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 93,476 | Sassandra timber trade | medium | S2 |
| STATE_GUINEA | `building_banana_plantation` | 5 | pm_traditional_growing_banana_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 259,690 | Guinea was AOF's banana colony (Kindia, Mamou; exported through Conakry); AOF banana exports 65,000 t in 1938, collapsed in the war (2,647 t realised) and were recovering in 1946 | high (activity) / medium (size) | S1, S2 |
| STATE_GUINEA | `building_coffee_plantation` | 1 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Forest Guinea coffee (Macenta, N'Zerekore) | medium | S8 |
| STATE_GUINEA | `building_service_sectors` | 1 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Conakry port (developed from 1908) and its trading houses | medium | S1 |
| STATE_DAHOMEY | `building_food_industry` | 3 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 90,387 | Palm products (AOF 1938: palm kernels 71,000 t, mostly Dahomey; palm oil): presses and kernel trade around Porto-Novo and Cotonou; the mod has no palm good, so processing stands for the sector | high (activity) / low (building choice) | S1 |
| STATE_DAHOMEY | `building_service_sectors` | 1 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Cotonou wharf (rebuilt 1910, extended 1928) and Porto-Novo trading houses | medium | S1 |
| STATE_WESTERN_MALI | `building_service_sectors` | 1 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Bamako (capital of French Sudan) and Kayes on the Dakar-Niger railway: produce trade | medium | S1 |
| STATE_WESTERN_MALI | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Sudanese cattle and sheep trade to Senegal and the Gold Coast | medium | S8 |
| STATE_WESTERN_MALI | `building_millet_farm` | 5 | pm_simple_farming_building_millet_farm pm_manual_harvesting pm_fig_orchards_millet pm_manual_transportation_agro | manor house | 33,705 | Groundnut proxy for the Kayes / upper Senegal groundnut zone | low | S8 |
| STATE_EASTERN_MALI | `building_cotton_plantation` | 3 | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,414 | Office du Niger irrigated scheme north of Segou (planned for 500,000 ha of cotton; actual output far smaller, AOF cotton fibre exports a few thousand t) | high (activity) / low (size) | S1 |
| STATE_EASTERN_MALI | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Inner Niger delta herds (Mopti) and the cattle trade | medium | S8 |
| STATE_VOLTA | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Mossi plateau cattle trade to the Gold Coast; the colony was partitioned 1932-1947 and was mainly a labour reservoir | medium | S8 |
| STATE_OUTER_HAUSALAND | `building_millet_farm` | 10 | pm_simple_farming_building_millet_farm pm_manual_harvesting pm_fig_orchards_millet pm_manual_transportation_agro | manor house | 67,410 | Groundnut proxy for the Zinder-Maradi groundnut zone of Niger | medium | S8 |
| STATE_OUTER_HAUSALAND | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Niger cattle, sheep and goat skins traded south to Nigeria | medium | S8 |
| STATE_NIGER | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Tuareg herds around Agadez | medium | S8 |
| STATE_MAURITANIA | `building_fishing_wharf` | 3 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 109,014 | Port-Etienne fish drying and salting (Baie du Levrier) | medium | S8 |
| STATE_MAURITANIA | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Moorish herds (gum arabic, the other export, has no building) | medium | S8 |
| STATE_TIMBUKTU | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Niger-bend pastoralism | medium | S8 |
| STATE_INNER_MAURITANIA | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Pastoralism (camels, sheep) | medium | S8 |
| **total** | | **105** | | | **4,308,590** | | | |

Net gain by building type: `coffee_plantation` 1,309,532 (30%); `service_sectors` 1,080,794 (25%); `livestock_ranch` 423,691 (10%); `banana_plantation` 311,628 (7%); `food_industry` 271,161 (6%); `logging_camp` 233,690 (5%); `fishing_wharf` 218,028 (5%); `millet_farm` 202,230 (5%); `banks` 103,938 (2%); `cotton_plantation` 93,414 (2%); `textile_manufactories` 60,484 (1%)

## 3. Ready-to-paste history blocks

Format copied from the WAU and GAM blocks in `common/history/buildings/04_subsaharan_africa.txt` (tabs, `key={`, quoted strings, `reserves=1`). Each block carries a comment line so the additions can be found later.

### STATE_SENEGAL (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Dakar
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=8
						region="STATE_SENEGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			# CWP GDP calibration 1946: Groundnut oil mills
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=6
						region="STATE_SENEGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			# CWP GDP calibration 1946: Banque de l'Afrique occidentale
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=1
						region="STATE_SENEGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			# CWP GDP calibration 1946: Proxy for the groundnut basin
			create_building={
				building="building_millet_farm"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=15
						region="STATE_SENEGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_millet_farm" "pm_manual_harvesting" "pm_fig_orchards_millet" "pm_manual_transportation_agro" }
			}
			# CWP GDP calibration 1946: Lebou artisanal fishing at Dakar and the Petite Cote
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=3
						region="STATE_SENEGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
```

### STATE_IVORY_COAST (`common/history/buildings/04_subsaharan_africa.txt`)

New: the state block `s:STATE_IVORY_COAST={ }` exists but is empty. Paste this inside it (the `region_state:WAU` wrapper is included).

```
		region_state:WAU={
			# CWP GDP calibration 1946: Cocoa and coffee belt of the south-east and centre
			create_building={
				building="building_coffee_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=9
						region="STATE_IVORY_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_coffee_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Timber exports
			create_building={
				building="building_logging_camp"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=3
						region="STATE_IVORY_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
			# CWP GDP calibration 1946: Ivory Coast banana plantations, then small next to Guinea
			create_building={
				building="building_banana_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=1
						region="STATE_IVORY_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_banana_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Abidjan, Grand-Bassam and Bouake trading houses and the prod
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=2
						region="STATE_IVORY_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			# CWP GDP calibration 1946: Gonfreville cotton spinning and weaving mill at Bouake
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=1
						region="STATE_IVORY_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
		}
```

### STATE_WINDWARD_COAST (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Western Ivory Coast
			create_building={
				building="building_coffee_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=4
						region="STATE_WINDWARD_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_coffee_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Sassandra timber trade
			create_building={
				building="building_logging_camp"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=2
						region="STATE_WINDWARD_COAST"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
```

### STATE_GUINEA (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`. (Not the `region_state:GNB` block.)

```
			# CWP GDP calibration 1946: Guinea was AOF's banana colony
			create_building={
				building="building_banana_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=5
						region="STATE_GUINEA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_banana_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Forest Guinea coffee
			create_building={
				building="building_coffee_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=1
						region="STATE_GUINEA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_coffee_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Conakry port
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=1
						region="STATE_GUINEA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_DAHOMEY (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Palm products
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=3
						region="STATE_DAHOMEY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			# CWP GDP calibration 1946: Cotonou wharf
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=1
						region="STATE_DAHOMEY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_WESTERN_MALI (`common/history/buildings/03_north_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Bamako
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=1
						region="STATE_WESTERN_MALI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			# CWP GDP calibration 1946: Sudanese cattle and sheep trade to Senegal and the Gold Coas
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=3
						region="STATE_WESTERN_MALI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
			# CWP GDP calibration 1946: Groundnut proxy for the Kayes / upper Senegal groundnut zone
			create_building={
				building="building_millet_farm"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=5
						region="STATE_WESTERN_MALI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_millet_farm" "pm_manual_harvesting" "pm_fig_orchards_millet" "pm_manual_transportation_agro" }
			}
```

### STATE_EASTERN_MALI (`common/history/buildings/03_north_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`. Use the block in `03_north_africa.txt`, not the monument block in `16_special.txt`.

```
			# CWP GDP calibration 1946: Office du Niger irrigated scheme north of Segou
			create_building={
				building="building_cotton_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=3
						region="STATE_EASTERN_MALI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_cotton_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Inner Niger delta herds
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=3
						region="STATE_EASTERN_MALI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

### STATE_VOLTA (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Mossi plateau cattle trade to the Gold Coast
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=3
						region="STATE_VOLTA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

### STATE_OUTER_HAUSALAND (`common/history/buildings/04_subsaharan_africa.txt`)

New: the state block `s:STATE_OUTER_HAUSALAND={ }` exists but is empty. Paste this inside it (the `region_state:WAU` wrapper is included).

```
		region_state:WAU={
			# CWP GDP calibration 1946: Groundnut proxy for the Zinder-Maradi groundnut zone of Nige
			create_building={
				building="building_millet_farm"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=10
						region="STATE_OUTER_HAUSALAND"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_millet_farm" "pm_manual_harvesting" "pm_fig_orchards_millet" "pm_manual_transportation_agro" }
			}
			# CWP GDP calibration 1946: Niger cattle, sheep and goat skins traded south to Nigeria
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=3
						region="STATE_OUTER_HAUSALAND"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
		}
```

### STATE_NIGER (`common/history/buildings/03_north_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Tuareg herds around Agadez
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=1
						region="STATE_NIGER"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

### STATE_MAURITANIA (`common/history/buildings/03_north_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`. Use the block in `03_north_africa.txt`, not the monument block in `16_special.txt`.

```
			# CWP GDP calibration 1946: Port-Etienne fish drying and salting
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:WAU"
						levels=3
						region="STATE_MAURITANIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			# CWP GDP calibration 1946: Moorish herds
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=2
						region="STATE_MAURITANIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

### STATE_TIMBUKTU (`common/history/buildings/03_north_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Niger-bend pastoralism
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=1
						region="STATE_TIMBUKTU"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

### STATE_INNER_MAURITANIA (`common/history/buildings/03_north_africa.txt`)

Paste inside the existing `region_state:WAU={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Pastoralism
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:WAU"
						levels=1
						region="STATE_INNER_MAURITANIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

## 4. Checks

### Workforce (limit: 70% of spare workforce)

| state | jobs added | spare workforce | share used | ok |
|---|---|---|---|---|
| STATE_SENEGAL | 195,000 | 920,000 | 21.2% | yes |
| STATE_IVORY_COAST | 158,889 | 470,000 | 33.8% | yes |
| STATE_WINDWARD_COAST | 60,000 | 500,000 | 12.0% | yes |
| STATE_GUINEA | 70,000 | 1,120,000 | 6.2% | yes |
| STATE_DAHOMEY | 25,000 | 840,000 | 3.0% | yes |
| STATE_WESTERN_MALI | 43,000 | 760,000 | 5.7% | yes |
| STATE_EASTERN_MALI | 48,000 | 810,000 | 5.9% | yes |
| STATE_VOLTA | 18,000 | 1,610,000 | 1.1% | yes |
| STATE_OUTER_HAUSALAND | 48,000 | 850,000 | 5.6% | yes |
| STATE_NIGER | 6,000 | 90,000 | 6.7% | yes |
| STATE_MAURITANIA | 42,000 | 170,000 | 24.7% | yes |
| STATE_TIMBUKTU | 6,000 | 160,000 | 3.8% | yes |
| STATE_INNER_MAURITANIA | 6,000 | 60,000 | 10.0% | yes |

### Arable land and arable resources

Farms, plantations, ranches and (in this mod) logging camps are listed in `arable_resources` and count against `arable_land`. "Already there" counts every owner in the state region (from `common/history/buildings`).

| state | arable_land | levels already there | levels added | total | added types allowed by `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_SENEGAL | 236 | 4 | 15 | 19 | yes (millet) | yes |
| STATE_IVORY_COAST | 64 | 0 | 13 | 13 | yes (banana, coffee, logging) | yes |
| STATE_WINDWARD_COAST | 28 | 0 | 6 | 6 | yes (coffee, logging) | yes |
| STATE_GUINEA | 253 | 4 | 6 | 10 | yes (banana, coffee) | yes |
| STATE_WESTERN_MALI | 51 | 0 | 8 | 8 | yes (livestock, millet) | yes |
| STATE_EASTERN_MALI | 61 | 0 | 6 | 6 | yes (cotton, livestock) | yes |
| STATE_VOLTA | 241 | 0 | 3 | 3 | yes (livestock) | yes |
| STATE_OUTER_HAUSALAND | 700 | 0 | 13 | 13 | yes (livestock, millet) | yes |
| STATE_NIGER | 220 | 0 | 1 | 1 | yes (livestock) | yes |
| STATE_MAURITANIA | 15 | 0 | 2 | 2 | yes (livestock) | yes |
| STATE_TIMBUKTU | 23 | 0 | 1 | 1 | yes (livestock) | yes |
| STATE_INNER_MAURITANIA | 7 | 0 | 1 | 1 | yes (livestock) | yes |

### Capped resources (`capped_resources`)

| state | building | cap | levels already there (all owners) | added | total | ok |
|---|---|---|---|---|---|---|
| STATE_SENEGAL | building_fishing_wharf | 10 | 0 | 3 | 3 | yes |
| STATE_MAURITANIA | building_fishing_wharf | 15 | 0 | 3 | 3 | yes |

## 5. Unverified facts and assumptions

- **No 1946 export figures were found** online; the tonnages quoted are 1938 (pre-war) and wartime "realised" figures from de Benoist (S1). 1946 was a recovery year, so the 1938 structure is used as the guide for weights, not for sizes.
- **Proxies.** Cocoa -> `building_coffee_plantation` (mod precedent: STATE_GOLD_COAST). Groundnuts -> `building_millet_farm` (no oilseed good in the mod). Palm kernels/oil -> `building_food_industry`. Gum arabic, shea, diamonds: not represented. The team may prefer to add real goods later; then these proxies should be swapped.
- **Sizes are calibrated to the GDP gap, not to tonnage.** One level does not equal a fixed tonnage; the split between states follows the relative export weights above.
- **Windward Coast = western Ivory Coast** is inferred from vanilla hub names (Daloa, Sassandra, Odienne, Duekoue, Soubre); the mod has no own hub names for it.
- **Gonfreville mill at Bouake**: founded in the 1920s from memory, not checked against a source here. **Port-Etienne fishery, Lebou fishing, Forest Guinea coffee, Zinder-Maradi groundnuts, Sudanese cattle trade**: well known in the literature but not verified in this session (marked S8).
- **Ownership** follows the mod's Africa pattern: plantations, farms and ranches by `building_manor_house`, everything else by `building_financial_district` in the same state. No owner building is created explicitly anywhere in the mod's history, so the engine is assumed to create them (as for every other country); test in game.
- **PMs** are those of `building_values.md`. Two may be anachronistic for 1946 West Africa: `pm_electric_shuttless_looms_for_textile_manufactories` (GAM's Senegal textile mill uses `pm_no_automation` instead) and `pm_fig_orchards_millet`; switching them changes the net gain slightly.
- **Line endings**: `03_north_africa.txt` and `04_subsaharan_africa.txt` read as UTF-8 with BOM and LF (not CRLF) on the stick; keep what the file has.
- STATE_SENEGAL holds many urban buildings owned by GAM (banks, hotels, media, chemicals...). That looks like Dakar's 1946 economy given to the Gambia; worth a separate look, because if it is moved to WAU the gap shrinks and this proposal should be reduced accordingly.


## Sources

- S1: J.-R. de Benoist, *L'Afrique occidentale francaise de la Conference de Brazzaville (1944) a l'independance (1960)*, preliminary chapter "L'AOF en 1944" (1938 export tonnages, wartime targets vs realised, ports, Dakar), https://www.webafriqa.site/library/history/joseph-roger-de-benoist/afrique-occidentale-francaise/preliminaire/afrique-occidentale-francaise.html
- S2: Britannica, "western Africa: French territories" (Ivory Coast exports of coffee, cocoa, bananas and lumber; Guinea dependent on bananas), https://www.britannica.com/place/western-Africa/French-territories ; Canadian trade bulletin 1947 (AOF+Cameroon+Togo cocoa exports 72,545 t in 1945), https://publications.gc.ca/collections/collection_2026/isde-ised/c12-54/C12-54-1-11-eng.pdf
- S3: Same as S1 for Dakar's role; trading-house names from general colonial-economy literature (not checked in this session).
- S4: Groundnut oil mill locations: general literature, not checked in this session.
- S5: Wikipedia, "Banque de l'Afrique occidentale", https://en.wikipedia.org/wiki/Banque_de_l%27Afrique_occidentale
- S6, S7, S8: general knowledge, not checked against a source in this session (see section 5).

