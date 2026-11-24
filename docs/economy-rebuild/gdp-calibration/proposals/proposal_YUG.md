# Proposal: 1946 buildings to add for YUG (Yugoslavia)

Status: proposal for the mod team, not applied. Nothing in `D:/mod` was edited.
Inputs: `datapack_YUG.md`, `building_values.md`, the YUG blocks in `common/history/buildings/01_south_europe.txt` and `02_east_europe.txt` (STATE_TRANSDANUBIA), `map_data/state_regions/*.txt`.

## 1. Summary

- **Gap to close:** 9,297,634 game money a year.
- **Proposed net gain:** 6,367,534 from 122 added levels, **68% of the gap**. This is short of the ±10% band on purpose (rule 6 of the brief): see "Why the proposal stops at about 68%" below and the options in section 5.
- **Jobs added:** 753k. No state goes past 70% of its spare workforce (the most used is 25%), no cap is exceeded.
- **Largest sectors:** urban commerce and services (Belgrade, Zagreb, Sarajevo, Ljubljana, Split...), forestry (Bosnia, Slavonia, Slovenia, Gorski Kotar), hydro power on the Krka/Cetina and at Jajce, coal (Slovenia, eastern Serbia, Istria, Zagorje), banking, Dalmatian bauxite and Split cement, then steel (Zenica, Vares, Jesenice, Sisak), Macedonian and Herzegovinian tobacco, and Trepca lead-zinc.

### What the mod lacks, compared with 1946 Yugoslavia

The 1946 history (a placeholder: its comment says the mix was copied from Finland and scaled by population) gives Yugoslavia about 620,000 jobs in light industry (food, textiles, tools, furniture, paper), but no mines of any kind, no forestry, no farms, no power stations apart from 2 combustion levels, no shipyards, no cement and almost no services. Real Yugoslavia had about 300,000 industrial workers before the war and in the first postwar years, in about 3,000 firms; industry made 15% of national income (Y1). In 1946 industry ran at 79-80% of 1939, agriculture at 69%, transport at 80% (Y1; a 1948 CIA report claims industry was back to the 1939 level, Y2). In 1939 the country mined 7.07 Mt of coal and generated 1,173 GWh (Y1); Bor's mine output peaked at 63,000 t in 1939 with 41,658 t from the smelter (Y6, units as given by the Minerals Yearbook summary) and Trepca about 600,000 t of lead-zinc ore a year (Y3). Bauxite, timber, cement (Split), tobacco and non-ferrous ores were the main exports.

The country in 1946 was war-ravaged and nationalising (the general nationalisation law of private enterprises followed in December 1946, date from memory), so this proposal adds the mining, forestry, power, building-material and commercial base the economy really rested on, sized down for war damage, and adds almost no light industry (the existing levels already exceed the real industrial workforce). All additions are owned by `country` (c:YUG), as every existing YUG building is.

### Why the proposal stops at about 68%

The existing light industry already holds about twice Yugoslavia's real industrial workforce at low value per job (`tool_manufactories` gives 10,369 a level for 5,000 jobs). Adding the sectors that really existed reaches about two thirds of the gap. Most of the rest of real 1946 output was peasant agriculture (about half of national income), which the model counts as subsistence; farm buildings add almost nothing (`wheat_farm` 6,741 a level). Closing the gap fully would need either many more service jobs than Yugoslavia had (internal trade employed about 166,000 in 1948, Y1; this proposal already adds 250,000 `service_sectors` jobs) or a decision about the existing light industry or the GDP target.

### Net gain by building type

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 25 | 2,078,450 | 32.6% |
| `building_logging_camp` | 11 | 514,118 | 8.1% |
| `building_hydroelectric_power_plant` | 3 | 405,543 | 6.4% |
| `building_coal_mine` | 16 | 332,496 | 5.2% |
| `building_banks` | 3 | 311,814 | 4.9% |
| `building_bauxite_mine` | 4 | 237,044 | 3.7% |
| `building_cement_plants` | 4 | 235,016 | 3.7% |
| `building_tobacco_plantation` | 3 | 218,214 | 3.4% |
| `building_glassworks` | 2 | 195,160 | 3.1% |
| `building_combustion_plant` | 3 | 187,107 | 2.9% |
| `building_steelworks` | 5 | 176,770 | 2.8% |
| `building_media_industry` | 2 | 170,460 | 2.7% |
| `building_telecommunications` | 2 | 166,276 | 2.6% |
| `building_shipyard` | 2 | 150,676 | 2.4% |
| `building_iron_mine` | 4 | 145,476 | 2.3% |
| `building_textile_manufactories` | 2 | 120,968 | 1.9% |
| `building_fishing_wharf` | 3 | 109,014 | 1.7% |
| `building_lead_mine` | 5 | 88,305 | 1.4% |
| `building_paper_manufactories` | 1 | 83,169 | 1.3% |
| `building_chemical_plants` | 3 | 76,422 | 1.2% |
| `building_livestock_ranch` | 3 | 74,769 | 1.2% |
| `building_aircraft_manufactories` | 1 | 72,738 | 1.1% |
| `building_wheat_farm` | 10 | 67,410 | 1.1% |
| `building_food_industry` | 2 | 60,258 | 0.9% |
| `building_small_arms_manufactories` | 1 | 38,969 | 0.6% |
| `building_aluminum_refinery` | 1 | 32,754 | 0.5% |
| `building_beverage_industries` | 1 | 18,138 | 0.3% |
| **total** | **122** | **6,367,534** | **68.5% of the gap** |

## 2. Additions

Owner follows the existing pattern in this country's history. "PMs" are those of the existing block where one exists (only the level changes), otherwise those of `building_values.md`; every PM named was found in `common/production_methods`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_KOSOVO | `building_lead_mine` | 5 (new block) | pm_manual_resource_extraction_lead pm_standard_process pm_manual_transportation_mines | country | 88,305 | Trepca (Stari Trg) lead-zinc mine and Zvecan smelter, the largest in Yugoslavia; about 600 kt ore a year before the war | high | Y3 |
| STATE_KOSOVO | `building_coal_mine` | 1 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 20,781 | Kosovo lignite (Obilic area), small in 1946 | low | Y0 |
| STATE_KOSOVO | `building_service_sectors` | 1 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 83,138 | Commerce of Pristina and Prizren | low | Y1 |
| STATE_BOSNIA | `building_iron_mine` | 4 (new block) | pm_manual_resource_extraction_iron pm_standard_process pm_manual_transportation_mines | country | 145,476 | Ljubija and Vares iron ore, the core Yugoslav ore base | high | Y4,Y0 |
| STATE_BOSNIA | `building_steelworks` | 2 (raise existing) | (default, as existing block) | country | 70,708 | Zenica and Vares ironworks | high | Y4,Y0 |
| STATE_BOSNIA | `building_logging_camp` | 6 (new block) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 280,428 | Bosnian forests; sawn timber was a leading Yugoslav export | high | Y1,Y0 |
| STATE_BOSNIA | `building_bauxite_mine` | 1 (new block) | pm_manual_resource_extraction_bauxite pm_standard_process pm_manual_transportation_mines | country | 59,261 | Herzegovina bauxite (Mostar area) | medium | Y4 |
| STATE_BOSNIA | `building_chemical_plants` | 2 (new block) | pm_pre_war_chemicals pm_no_automation | country | 50,948 | Lukavac soda works, Jajce electrochemical works | high | Y0 |
| STATE_BOSNIA | `building_hydroelectric_power_plant` | 1 (new block) | pm_hydroelectric_dam | country | 135,181 | Jajce hydro station feeding the electrochemical works | medium | Y0 |
| STATE_BOSNIA | `building_service_sectors` | 3 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 249,414 | Commerce of Sarajevo, Banja Luka, Mostar | medium | Y1 |
| STATE_BOSNIA | `building_tobacco_plantation` | 1 (new block) | pm_traditional_growing_tobacco_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | country | 72,738 | Herzegovina tobacco for the state monopoly | medium | Y0 |
| STATE_SKOPIA | `building_tobacco_plantation` | 2 (new block) | pm_traditional_growing_tobacco_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | country | 145,476 | Macedonian oriental tobacco (Prilep), a main export crop | high | Y0 |
| STATE_SKOPIA | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 166,276 | Commerce of Skopje and Bitola | low | Y1 |
| STATE_EASTERN_SERBIA | `building_coal_mine` | 4 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 83,124 | Senjski Rudnik, Aleksinac, Rtanj, Bogovina mines | high | Y1,Y0 |
| STATE_EASTERN_SERBIA | `building_textile_manufactories` | 1 (raise existing) | (default, as existing block) | country | 60,484 | Leskovac textile district | high | Y0 |
| STATE_EASTERN_SERBIA | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 166,276 | Commerce of Nis | low | Y1 |
| STATE_EASTERN_SERBIA | `building_glassworks` | 1 (new block) | pm_pre_war_glassworking pm_powered_assembly_lines_industry_for_glassworks | country | 97,580 | Paracin glassworks | medium | Y0 |
| STATE_WESTERN_SERBIA | `building_service_sectors` | 5 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 415,690 | Belgrade commerce and services (capital) | medium | Y1 |
| STATE_WESTERN_SERBIA | `building_banks` | 2 (new block) | pm_traditional_financial_services | country | 207,876 | National Bank and the new state banks, Belgrade | medium | Y0 |
| STATE_WESTERN_SERBIA | `building_telecommunications` | 1 (new block) | pm_copper_lines pm_operator_switchboard | country | 83,138 | PTT network centred on Belgrade | medium | Y0 |
| STATE_WESTERN_SERBIA | `building_media_industry` | 1 (new block) | pm_print_and_radio | country | 85,230 | Borba, Politika, Radio Belgrade | high | Y0 |
| STATE_WESTERN_SERBIA | `building_small_arms_manufactories` | 1 (new block) | pm_semi_automatic_rifles pm_no_artillery_prod pm_no_automation | country | 38,969 | Kragujevac arsenal (later Zastava), Uzice arms works | high | Y0 |
| STATE_WESTERN_SERBIA | `building_aircraft_manufactories` | 1 (new block) | pm_pre_war_aircraft pm_propeller_military_aircraft pm_no_automation | country | 72,738 | Ikarus (formed 1946 from the prewar Zemun / Belgrade aircraft works) | medium | Y0 |
| STATE_WESTERN_SERBIA | `building_combustion_plant` | 1 (new block) | pm_coal_fired_plant | country | 62,369 | Belgrade thermal power station | medium | Y0 |
| STATE_WESTERN_SERBIA | `building_livestock_ranch` | 2 (new block) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | country | 49,846 | Sumadija pig and cattle raising | medium | Y0 |
| STATE_WESTERN_SERBIA | `building_beverage_industries` | 1 (new block) | pm_traditional_distillation_liquor pm_no_automation | country | 18,138 | Plum brandy distilling and Belgrade breweries | medium | Y0 |
| STATE_SLAVONIA | `building_logging_camp` | 2 (new block) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 93,476 | Slavonian oak forests | high | Y0 |
| STATE_SLAVONIA | `building_wheat_farm` | 4 (new block) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_citrus_orchards pm_manual_transportation_agro | country | 26,964 | Slavonian grain estates taken by the state after 1945 | medium | Y5 |
| STATE_SLAVONIA | `building_service_sectors` | 1 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 83,138 | Commerce of Osijek | low | Y1 |
| STATE_CROATIA | `building_service_sectors` | 5 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 415,690 | Zagreb commerce and services | medium | Y1 |
| STATE_CROATIA | `building_banks` | 1 (new block) | pm_traditional_financial_services | country | 103,938 | Zagreb banks (nationalised 1946) | medium | Y0 |
| STATE_CROATIA | `building_telecommunications` | 1 (new block) | pm_copper_lines pm_operator_switchboard | country | 83,138 | Zagreb PTT | medium | Y0 |
| STATE_CROATIA | `building_media_industry` | 1 (new block) | pm_print_and_radio | country | 85,230 | Vjesnik, Radio Zagreb | medium | Y0 |
| STATE_CROATIA | `building_steelworks` | 1 (new block) | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | country | 35,354 | Sisak ironworks | medium | Y0 |
| STATE_CROATIA | `building_shipyard` | 1 (new block) | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | country | 75,338 | Kraljevica and Rijeka yards (Rijeka under Yugoslav administration from 1945) | medium | Y0 |
| STATE_CROATIA | `building_coal_mine` | 2 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 41,562 | Hrvatsko Zagorje brown-coal mines | medium | Y0 |
| STATE_CROATIA | `building_combustion_plant` | 1 (new block) | pm_coal_fired_plant | country | 62,369 | Zagreb thermal station | low | Y0 |
| STATE_CROATIA | `building_logging_camp` | 1 (new block) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 46,738 | Gorski Kotar forests | medium | Y0 |
| STATE_ISTRIA | `building_coal_mine` | 2 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 41,562 | Rasa (Arsa) coal mines, eastern Istria, Yugoslav-held from 1945 | medium | Y0 |
| STATE_ISTRIA | `building_bauxite_mine` | 1 (new block) | pm_manual_resource_extraction_bauxite pm_standard_process pm_manual_transportation_mines | country | 59,261 | Istrian bauxite | medium | Y0 |
| STATE_DELVIDEK | `building_wheat_farm` | 6 (new block) | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_citrus_orchards pm_manual_transportation_agro | country | 40,446 | Vojvodina grain land; confiscated Danube-Swabian estates became state farms | high | Y5 |
| STATE_DELVIDEK | `building_food_industry` | 2 (raise existing) | (default, as existing block) | country | 60,258 | Vojvodina beet-sugar refineries (Crvenka, Vrbas) and flour mills | high | Y0 |
| STATE_DELVIDEK | `building_cement_plants` | 1 (new block) | pm_wet_process_kilns pm_no_automation | country | 58,754 | Beocin cement works | high | Y0 |
| STATE_DELVIDEK | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 166,276 | Commerce of Novi Sad and Subotica | low | Y1 |
| STATE_DELVIDEK | `building_livestock_ranch` | 1 (new block) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | country | 24,923 | Vojvodina pig fattening | medium | Y0 |
| STATE_SLOVENIA | `building_coal_mine` | 6 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 124,686 | Trbovlje, Zagorje, Hrastnik, Velenje mines | high | Y1,Y0 |
| STATE_SLOVENIA | `building_steelworks` | 2 (new block) | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | country | 70,708 | Jesenice (KID), Store and Ravne steelworks | high | Y0 |
| STATE_SLOVENIA | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 166,276 | Commerce of Ljubljana and Maribor | medium | Y1 |
| STATE_SLOVENIA | `building_textile_manufactories` | 1 (raise existing) | (default, as existing block) | country | 60,484 | Kranj and Maribor textile mills | high | Y0 |
| STATE_SLOVENIA | `building_glassworks` | 1 (new block) | pm_pre_war_glassworking pm_powered_assembly_lines_industry_for_glassworks | country | 97,580 | Hrastnik glassworks | high | Y0 |
| STATE_SLOVENIA | `building_combustion_plant` | 1 (new block) | pm_coal_fired_plant | country | 62,369 | Trbovlje thermal station | medium | Y0 |
| STATE_SLOVENIA | `building_logging_camp` | 1 (new block) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 46,738 | Slovene forests | medium | Y0 |
| STATE_SLOVENIA | `building_paper_manufactories` | 1 (new block) | pm_pre_war_paper pm_no_automation | country | 83,169 | Vevce and Radece paper mills | medium | Y0 |
| STATE_DALMATIA | `building_cement_plants` | 3 (new block) | pm_wet_process_kilns pm_no_automation | country | 176,262 | Split cement works (Majdan, Sv. Juraj, Sv. Kajo), the main cement exporter | high | Y1,Y0 |
| STATE_DALMATIA | `building_hydroelectric_power_plant` | 2 (new block) | pm_hydroelectric_dam | country | 270,362 | Krka and Cetina stations (Jaruga, Miljacka, Kraljevac) | high | Y0 |
| STATE_DALMATIA | `building_bauxite_mine` | 2 (new block) | pm_manual_resource_extraction_bauxite pm_standard_process pm_manual_transportation_mines | country | 118,522 | Dalmatian bauxite (Drnis, Sinj) | high | Y4 |
| STATE_DALMATIA | `building_aluminum_refinery` | 1 (new block) | pm_hall_heroult_process pm_primary_aluminum_scrap_recovery pm_no_automation | country | 32,754 | Lozovac aluminium works near Sibenik (small; 1.8 kt Yugoslav aluminium in 1939) | medium | Y1,Y0 |
| STATE_DALMATIA | `building_chemical_plants` | 1 (new block) | pm_pre_war_chemicals pm_no_automation | country | 25,474 | Dugi Rat and Sibenik ferro-alloy and carbide works | medium | Y0 |
| STATE_DALMATIA | `building_shipyard` | 1 (new block) | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | country | 75,338 | Split shipyard | high | Y0 |
| STATE_DALMATIA | `building_fishing_wharf` | 2 (new block) | pm_simple_fishing pm_traditional_packaging_fishing | country | 72,676 | Adriatic sardine fishery | medium | Y0 |
| STATE_DALMATIA | `building_service_sectors` | 2 (new block) | pm_general_services pm_no_restaurants pm_no_clubs | country | 166,276 | Commerce of Split and Dubrovnik | low | Y1 |
| STATE_MONTENEGRO | `building_coal_mine` | 1 (new block) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 20,781 | Pljevlja lignite | medium | Y0 |
| STATE_MONTENEGRO | `building_fishing_wharf` | 1 (new block) | pm_simple_fishing pm_traditional_packaging_fishing | country | 36,338 | Boka Kotorska fishery | low | Y0 |
| STATE_MONTENEGRO | `building_logging_camp` | 1 (new block) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 46,738 | Montenegrin forests | low | Y0 |

## 3. History blocks

Indentation and style follow `common/history/buildings` (tabs, `key={`, quoted strings; those files are UTF-8 with BOM and, as checked on 2026-11-24, **LF** line endings, not CRLF as `.claude/rules/history.md` says). Where the country already has the building in that state, only the `levels=` line of the existing block changes (line numbers as of 2026-11-24); a second `create_building` for the same building in the same state was avoided because whether the engine merges or duplicates it is unverified. New blocks go inside the existing `s:STATE_X={ region_state:YUG={ ... } }` block.

### STATE_KOSOVO

New blocks:

```
			create_building={
				building="building_lead_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=5
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_lead" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_coal_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_BOSNIA

Level changes in existing blocks:

- building_steelworks: raise the existing block, 01_south_europe.txt line 9124: levels=1 -> levels=3

New blocks:

```
			create_building={
				building="building_iron_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=4
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_iron" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_logging_camp"
				add_ownership={
					country={
						country="c:YUG"
						levels=6
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
			create_building={
				building="building_bauxite_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_bauxite" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_chemical_plants"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_chemicals" "pm_no_automation" }
			}
			create_building={
				building="building_hydroelectric_power_plant"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_hydroelectric_dam" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=3
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_tobacco_plantation"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_tobacco_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
```

### STATE_SKOPIA

New blocks:

```
			create_building={
				building="building_tobacco_plantation"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_tobacco_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_EASTERN_SERBIA

Level changes in existing blocks:

- building_textile_manufactories: raise the existing block, 01_south_europe.txt line 10364: levels=1 -> levels=2

New blocks:

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=4
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_glassworks"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_glassworking" "pm_powered_assembly_lines_industry_for_glassworks" }
			}
```

### STATE_WESTERN_SERBIA

New blocks:

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=5
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_copper_lines" "pm_operator_switchboard" }
			}
			create_building={
				building="building_media_industry"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_small_arms_manufactories"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_semi_automatic_rifles" "pm_no_artillery_prod" "pm_no_automation" }
			}
			create_building={
				building="building_aircraft_manufactories"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_aircraft" "pm_propeller_military_aircraft" "pm_no_automation" }
			}
			create_building={
				building="building_combustion_plant"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_coal_fired_plant" }
			}
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
			create_building={
				building="building_beverage_industries"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_distillation_liquor" "pm_no_automation" }
			}
```

### STATE_SLAVONIA

New blocks:

```
			create_building={
				building="building_logging_camp"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
			create_building={
				building="building_wheat_farm"
				add_ownership={
					country={
						country="c:YUG"
						levels=4
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_wheat_farm" "pm_manual_harvesting" "pm_citrus_orchards" "pm_manual_transportation_agro" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_CROATIA

New blocks:

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=5
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_copper_lines" "pm_operator_switchboard" }
			}
			create_building={
				building="building_media_industry"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_steelworks"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_early_steelmaking" "pm_no_electric_steelmaking" "pm_no_automation" }
			}
			create_building={
				building="building_shipyard"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_cargo_ships" "pm_refined_oil_propulsion" "pm_no_automation" }
			}
			create_building={
				building="building_coal_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_combustion_plant"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_coal_fired_plant" }
			}
			create_building={
				building="building_logging_camp"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
```

### STATE_ISTRIA

New blocks:

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_bauxite_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_bauxite" "pm_standard_process" "pm_manual_transportation_mines" }
			}
```

### STATE_DELVIDEK

Level changes in existing blocks:

- building_food_industry: raise the existing block, 02_east_europe.txt line 3550: levels=2 -> levels=4

New blocks:

```
			create_building={
				building="building_wheat_farm"
				add_ownership={
					country={
						country="c:YUG"
						levels=6
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_farming_building_wheat_farm" "pm_manual_harvesting" "pm_citrus_orchards" "pm_manual_transportation_agro" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
```

### STATE_SLOVENIA

Level changes in existing blocks:

- building_textile_manufactories: raise the existing block, 01_south_europe.txt line 9639: levels=1 -> levels=2

New blocks:

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=6
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_steelworks"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_early_steelmaking" "pm_no_electric_steelmaking" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			create_building={
				building="building_glassworks"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_glassworking" "pm_powered_assembly_lines_industry_for_glassworks" }
			}
			create_building={
				building="building_combustion_plant"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_coal_fired_plant" }
			}
			create_building={
				building="building_logging_camp"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
			create_building={
				building="building_paper_manufactories"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_paper" "pm_no_automation" }
			}
```

### STATE_DALMATIA

New blocks:

```
			create_building={
				building="building_cement_plants"
				add_ownership={
					country={
						country="c:YUG"
						levels=3
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_hydroelectric_power_plant"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_hydroelectric_dam" }
			}
			create_building={
				building="building_bauxite_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_bauxite" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_aluminum_refinery"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_hall_heroult_process" "pm_primary_aluminum_scrap_recovery" "pm_no_automation" }
			}
			create_building={
				building="building_chemical_plants"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_pre_war_chemicals" "pm_no_automation" }
			}
			create_building={
				building="building_shipyard"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_cargo_ships" "pm_refined_oil_propulsion" "pm_no_automation" }
			}
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					country={
						country="c:YUG"
						levels=2
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_MONTENEGRO

New blocks:

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
			create_building={
				building="building_logging_camp"
				add_ownership={
					country={
						country="c:YUG"
						levels=1
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_operations" "pm_axes_and_saws" "pm_manual_transportation_misc" }
			}
```

## 4. Checks

### Workforce (70% rule)

| state | jobs added | spare workforce (data pack) | share of spare used | within 70% |
|---|---|---|---|---|
| STATE_KOSOVO | 28.0k | 1.67 M | 2% | yes |
| STATE_BOSNIA | 130.0k | 1.35 M | 10% | yes |
| STATE_SKOPIA | 40.0k | 0.69 M | 6% | yes |
| STATE_EASTERN_SERBIA | 45.7k | 0.68 M | 7% | yes |
| STATE_WESTERN_SERBIA | 130.0k | 0.61 M | 21% | yes |
| STATE_SLAVONIA | 42.0k | 0.59 M | 7% | yes |
| STATE_CROATIA | 110.0k | 0.52 M | 21% | yes |
| STATE_ISTRIA | 9.0k | 0.34 M | 3% | yes |
| STATE_DELVIDEK | 55.0k | 0.32 M | 17% | yes |
| STATE_SLOVENIA | 73.7k | 0.30 M | 25% | yes |
| STATE_DALMATIA | 67.0k | 0.27 M | 25% | yes |
| STATE_MONTENEGRO | 23.0k | 0.21 M | 11% | yes |

### Capped resources (levels from every owner in the state, read from `common/history/buildings`; caps from `map_data/state_regions`)

| state | building | levels now (all owners) | added | after | cap | ok |
|---|---|---|---|---|---|---|
| STATE_KOSOVO | `building_lead_mine` | 0 | 5 | 5 | 24 | yes |
| STATE_KOSOVO | `building_coal_mine` | 0 | 1 | 1 | 10 | yes |
| STATE_BOSNIA | `building_iron_mine` | 0 | 4 | 4 | 48 | yes |
| STATE_BOSNIA | `building_bauxite_mine` | 0 | 1 | 1 | 24 | yes |
| STATE_BOSNIA | `building_hydroelectric_power_plant` | 0 | 1 | 1 | 40 | yes |
| STATE_EASTERN_SERBIA | `building_coal_mine` | 0 | 4 | 4 | 30 | yes |
| STATE_CROATIA | `building_coal_mine` | 0 | 2 | 2 | 60 | yes |
| STATE_ISTRIA | `building_coal_mine` | 2 | 2 | 4 | 44 | yes |
| STATE_ISTRIA | `building_bauxite_mine` | 0 | 1 | 1 | 7 | yes |
| STATE_SLOVENIA | `building_coal_mine` | 0 | 6 | 6 | 60 | yes |
| STATE_DALMATIA | `building_hydroelectric_power_plant` | 0 | 2 | 2 | 30 | yes |
| STATE_DALMATIA | `building_bauxite_mine` | 0 | 2 | 2 | 25 | yes |
| STATE_DALMATIA | `building_fishing_wharf` | 0 | 2 | 2 | 13 | yes |
| STATE_MONTENEGRO | `building_coal_mine` | 0 | 1 | 1 | 50 | yes |
| STATE_MONTENEGRO | `building_fishing_wharf` | 0 | 1 | 1 | 15 | yes |

### Arable land (farms, plantations, ranches and logging camps share the state's `arable_land`; every added type checked against `arable_resources`)

| state | arable levels now (all owners) | added | after | arable_land | types allowed |
|---|---|---|---|---|---|
| STATE_BOSNIA | 0 | 7 | 7 | 80 | yes |
| STATE_SKOPIA | 0 | 2 | 2 | 53 | yes |
| STATE_WESTERN_SERBIA | 0 | 2 | 2 | 47 | yes |
| STATE_SLAVONIA | 0 | 6 | 6 | 32 | yes |
| STATE_CROATIA | 0 | 1 | 1 | 34 | yes |
| STATE_DELVIDEK | 0 | 7 | 7 | 40 | yes |
| STATE_SLOVENIA | 0 | 1 | 1 | 19 | yes |
| STATE_MONTENEGRO | 0 | 1 | 1 | 15 | yes |

## 5. Closing the rest of the gap: options that need a decision

| option | levels | net gain | gap closed after | historical standing |
|---|---|---|---|---|
| A. Copper cap for Bor in STATE_EASTERN_SERBIA (the state has the "Bor" mine hub but no `building_copper_mine` in `capped_resources`; Kosovo and Skopia have copper caps instead), then `copper_mine` +6 | 6 | 168,366 | +1.8 points | Strong: Bor was one of Europe's largest copper mines (record output in 1939, Y6). Recommended map fix. |
| B. Coal cap for STATE_BOSNIA (Kakanj, Breza, Zenica, Kreka/Tuzla brown coal; the state has none), then `coal_mine` +6 | 6 | 124,686 | +1.3 points | Strong: central Bosnian brown coal was a major part of Yugoslav coal output (share not verified). Recommended map fix. |
| C. Upgrade the existing light industry PMs instead of adding buildings (e.g. `tool_manufactories` from default to the PMs SPA uses) | - | not priced | - | Neutral: keeps job numbers realistic; needs the PM values, which are not in `building_values.md`. |
| D. More `service_sectors` (+25 levels spread like section 2) | 25 | 2,078,450 | about 91% | Weak: would put commerce employment at about three times the 1948 figure. |
| E. Oil: `oil_rig` +1 in STATE_CROATIA (Gojlo field near Kutina, early 1940s, date from memory; Croatia has 1 discovered) | 1 | 41,538 | +0.4 points | Medium: real but tiny in 1946, while a level carries 10,000 jobs. |

A+B add about 3 points (to about 72%). Only D reaches the ±10% band, and it is the least historical option.

## 6. Facts not verified, and assumptions

- **Not verified with a fetched source:** every plant named with source Y0 (Zenica, Vares, Jesenice, Store, Ravne, Sisak, Lukavac, Jajce, Dugi Rat, Lozovac, Beocin, Split cement, Paracin, Hrastnik, Leskovac, Kranj, Kragujevac, Ikarus, Rasa, Pljevlja...); these are standard in Yugoslav economic history but were checked from memory. The 1946 output of coal, steel, bauxite, timber and cement was not found; only 1939 figures (Y1) and the 1946 index (79-80% of 1939 for industry).
- **Conflicting sources:** Y1 puts 1946 industry at 79-80% of 1939; Y2 (CIA, 1948) says the 1939 level was reached in 1946. The proposal follows Y1.
- **Bor nationalisation date:** sources disagree (seized 1945-46, formal settlement 1951). Irrelevant here because Bor cannot be placed (option A).
- **State geography** inferred from hub names: STATE_KOSOVO (Pristina, Mitrovica) is Kosovo proper; its 3.48 M pops in the data pack are far above Kosovo's real ~0.73 M (1948), so its large spare workforce was ignored and only Trepca was placed there. STATE_ISTRIA's YUG part is assumed to include Rasa/Labin; STATE_TRANSDANUBIA (YUG part, probably Prekmurje/Medimurje) got nothing.
- **Istria and Rijeka in 1946:** Rijeka and eastern Istria were under Yugoslav administration from 1945 and annexed by the 1947 peace treaty; Pula (Uljanik yard) was in the Allied zone and was left out.
- **Tobacco as `tobacco_plantation`:** Yugoslav tobacco was grown by peasants and bought by the state monopoly, not on estates; the plantation building is the only way the mod can represent it. Certainty of the form is low, of the crop high.
- **Arable land** treated as one pool; no YUG state comes near its limit.
- **Missing PMs in existing YUG blocks:** the seeded light-industry blocks set no `activate_production_methods`; the proposal raises some of them (food in Vojvodina, textiles in Slovenia and eastern Serbia, paper is new in Slovenia) without adding PMs, so they keep the defaults.
- **Not proposed, with reason:** Idrija mercury (no mercury in the mod; Idrija was in the Allied zone until 1947), chrome and antimony (no goods), Bor copper and Bosnian coal (no caps, see section 5), hotels (tourism negligible in 1946), `construction_sector`, railways and ports (not in `building_values.md`).


## Sources

- **Y0**: General economic-history knowledge of the named plant or district; not fetched this session, so check before relying on detail.
- **Y1**: Yugoslav economic history (znaci.org, document 120_5, pp. 15, 40-43): in 1946 industry was at 79% of 1939, agriculture 69%, transport 80%, construction 120%; industrial output 1946 20% below 1939; about 300,000 industrial workers before the war and in the first postwar years, about 3,000 industrial firms in 1939; 1939 output table (coal 7,067 kt; electricity 1,173 GWh; aluminium 1.8 kt; cement 894 kt as read from a garbled table); internal trade employment 1948 about 166,000 (580,000 in 1989 = 3.5 times 1948). https://znaci.org/00001/120_5.pdf
- **Y2**: CIA reading room, "Economic industrial situation" (1948): claims industry reached the 1939 level in 1946 (conflicts with Y1). https://www.cia.gov/readingroom/node/1926816
- **Y3**: Wikipedia, Trepca Mines; US Minerals Yearbook review of 1940 (about 600,000 t ore a year; Zvecan lead smelter 1939-40). https://en.wikipedia.org/wiki/Trep%C3%A7a_Mines
- **Y4**: CIA reading room, "Mineral resources and industry in Yugoslavia" (search summary only). https://www.cia.gov/readingroom/document/cia-rdp82-00039r000100060027-6
- **Y5**: Postwar land reform and colonisation (August 1945 law): confiscated German-owned estates in Vojvodina and Slavonia went to colonists and state farms. From general knowledge, not fetched.
- **Y6**: Bor copper: mine output 63,000 t (record) in 1939, smelter output 41,658 t, French-controlled before the war (US Minerals Yearbook 1940 via search). https://en.wikipedia.org/wiki/Bor_mine
