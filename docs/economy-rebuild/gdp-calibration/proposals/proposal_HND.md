# Proposal: 1946 buildings to add for HND (British India before partition)

Status: proposal for the mod team, not applied. Written 2026-11-24 from `datapack_HND.md` and `building_values.md`. Nothing in `D:/mod` was edited.

Method in one paragraph: the gap (target GDP minus model GDP) was split by the structure of Indian national income. The National Income Committee's estimate for 1948-49 [S1] gives roughly: agriculture 49%, mining + factories + small enterprises 17% (factories 6.3%, small enterprises 10.1%), commerce, transport and communication 18.5% (railways 2.0%, other commerce and transport 15.6%), and the rest professions, government, domestic service and house property. Agriculture and cottage work are already carried by subsistence output, and government by the existing `government_administration`. What the mod lacks is the organised industry, mining, plantations and, above all, the commerce and services of the towns. Industry, mines and plantations were sized from real employment and output where a figure was found (the game's productivity per worker for textiles, about 7.9 game money a year, is close to the real 1948-49 factory figure of about 6 per worker, so employment is a fair guide there); commerce and services then close the rest, which matches their real weight (commerce and transport alone were 2.5 times factory output).

## 1. Summary

- Gap to close: **78,791,834** game money a year.
- Net gain proposed: **78,783,063** (100.0% of the gap; window 90-110%).
- Levels added: 1,062; jobs added: 9,565,678.
- Gain by building type (largest first):

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 767 | 63,766,846 | 80.9% |
| `building_textile_manufactories` | 102 | 6,169,368 | 7.8% |
| `building_tea_plantation` | 26 | 2,431,988 | 3.1% |
| `building_banks` | 13 | 1,351,194 | 1.7% |
| `building_coal_mine` | 58 | 1,205,298 | 1.5% |
| `building_food_industry` | 30 | 903,870 | 1.1% |
| `building_steelworks` | 25 | 883,850 | 1.1% |
| `building_telecommunications` | 7 | 581,966 | 0.7% |
| `building_media_industry` | 6 | 511,380 | 0.6% |
| `building_cement_plants` | 6 | 352,524 | 0.4% |
| `building_coffee_plantation` | 2 | 187,076 | 0.2% |
| `building_iron_mine` | 5 | 181,845 | 0.2% |
| `building_tool_manufactories` | 12 | 124,428 | 0.2% |
| `building_shipyard` | 1 | 75,338 | 0.1% |
| `building_oil_rig` | 1 | 41,538 | 0.1% |
| `building_oil_refineries` | 1 | 14,554 | 0.0% |


Largest sectors: commerce, transport and professional services (`service_sectors`, about 81% of the gain, the biggest non-farm sector in the 1948-49 accounts), textiles (cotton mills of Bombay and Ahmedabad and the Hooghly jute mills), tea, coal and banking.

Industry, mines and plantations alone reach about 19% of the gap. That is not padding: by the 1948-49 accounts factory industry was 6.3% of national income against 15.6% for "other commerce and transport" alone. If the team does not want services to carry most of the gap, the honest alternative is to stop at about 20% of the gap rather than add unhistorical heavy industry.

## 2. Additions

"Merge" means the state already has this building for this country in history: raise the `levels=` at the given line instead of adding a second `create_building` (see section 3).

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_BOMBAY | `building_textile_manufactories` | 26 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 1,572,584 | Bombay City cotton mills (65 mills working Aug 1946), largest mill centre; plus Sholapur | high | S2, S3 |
| STATE_GUJARAT | `building_textile_manufactories` | 16 (merge: 1 -> 17) | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 967,744 | Ahmedabad (74 mills working Aug 1946), Baroda, Surat, Broach | high | S2 |
| STATE_WEST_BENGAL | `building_textile_manufactories` | 35 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 2,116,940 | Hooghly jute mills round Calcutta (~300k workers, ~65k looms, late 1940s) = 32; Bengal cotton mills = 3 | high | S4 |
| STATE_MADRAS | `building_textile_manufactories` | 8 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 483,872 | Coimbatore, Madurai and Madras city (Buckingham & Carnatic) cotton mills | medium | GK |
| STATE_AGRA | `building_textile_manufactories` | 5 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 302,420 | Kanpur (Cawnpore) cotton and woollen mills; Kanpur placed in STATE_AGRA by assumption | medium | GK |
| STATE_CENTRAL_PROVINCES | `building_textile_manufactories` | 4 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 241,936 | Nagpur (Empress Mills), Akola, Hinganghat, Berar mills | medium | GK |
| STATE_MALWA | `building_textile_manufactories` | 3 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 181,452 | Indore, Ujjain and Gwalior cotton mills | medium | GK |
| STATE_DELHI | `building_textile_manufactories` | 2 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 120,968 | Delhi Cloth Mills, Birla Cotton Mills | medium | GK |
| STATE_PUNJAB | `building_textile_manufactories` | 2 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 120,968 | Lahore and Amritsar mills, Dhariwal woollen mills | medium | GK |
| STATE_MYSORE | `building_textile_manufactories` | 1 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 60,484 | Bangalore (Binny) and Davangere mills | medium | GK |
| STATE_BIHAR | `building_steelworks` | 20 | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | financial district | 707,080 | TISCO Jamshedpur, largest steel plant in the British Empire by 1939; Tinplate Co. of India | high | S9 |
| STATE_WEST_BENGAL | `building_steelworks` | 4 | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | financial district | 141,416 | IISCO Burnpur and Kulti (Asansol), Bengal Iron Co. | medium | GK |
| STATE_MYSORE | `building_steelworks` | 1 | pm_early_steelmaking pm_no_electric_steelmaking pm_no_automation | financial district | 35,354 | Mysore Iron and Steel Works, Bhadravati (state-owned) | medium | GK |
| STATE_BIHAR | `building_cement_plants` | 2 | pm_wet_process_kilns pm_no_automation | financial district | 117,508 | Dalmianagar, Japla, Khalari, Chaibasa works | medium | S7, GK |
| STATE_CENTRAL_PROVINCES | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Kymore / Katni (ACC) works; exact location vs state border unchecked | low | S10, GK |
| STATE_PUNJAB | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Wah and Dandot (ACC) works | medium | S10, GK |
| STATE_RAJPUTANA | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Lakheri (ACC) works, Bundi | medium | S10, GK |
| STATE_MADRAS | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Madukkarai (ACC) and Dalmiapuram works | medium | S10, GK |
| STATE_BIHAR | `building_food_industry` | 8 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 241,032 | North Bihar (Champaran, Saran) vacuum-pan sugar factories | medium | S6, GK |
| STATE_AWADH | `building_food_industry` | 7 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 210,903 | Eastern UP (Gorakhpur, Basti, Gonda) sugar factories | medium | S6, GK |
| STATE_AGRA | `building_food_industry` | 7 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 210,903 | Western UP (Meerut, Muzaffarnagar, Saharanpur) sugar factories | medium | S6, GK |
| STATE_BOMBAY | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Deccan canal sugar factories (Ahmednagar), Bombay flour and oil mills | medium | GK |
| STATE_MADRAS | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Rice and groundnut-oil mills, Nellikuppam sugar | low | GK |
| STATE_PUNJAB | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Flour mills (Lahore, Lyallpur), cotton ginning towns | low | GK |
| STATE_EAST_BENGAL | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Rice and oilseed mills (Narayanganj, Chittagong) | low | GK |
| STATE_WEST_BENGAL | `building_tool_manufactories` | 3 (merge: 1 -> 4) | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 31,107 | Calcutta engineering firms (Burn, Jessop, Braithwaite), Kharagpur and Kanchrapara railway shops | medium | GK |
| STATE_BOMBAY | `building_tool_manufactories` | 3 | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 31,107 | Bombay engineering (46k employed in Bombay Presidency already in 1934), Parel and Matunga railway shops | medium | S5 |
| STATE_BIHAR | `building_tool_manufactories` | 2 | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 20,738 | Jamalpur railway workshops; Tata Locomotive (TELCO, 1945) Jamshedpur | medium | GK |
| STATE_PUNJAB | `building_tool_manufactories` | 2 | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 20,738 | Moghalpura railway workshops, Lahore | medium | GK |
| STATE_MADRAS | `building_tool_manufactories` | 1 (merge: 3 -> 4) | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 10,369 | Perambur railway workshops, Madras engineering | medium | GK |
| STATE_RAJPUTANA | `building_tool_manufactories` | 1 | pm_rudimentary_tools pm_no_precision_instruments pm_no_automation | financial district | 10,369 | Ajmer railway workshops (B.B.&C.I.) | medium | GK |
| STATE_CIRCARS | `building_shipyard` | 1 | pm_general_cargo_ships pm_refined_oil_propulsion pm_no_automation | financial district | 75,338 | Scindia shipyard, Vizagapatam (opened 1941) | medium | GK |
| STATE_ASSAM | `building_oil_rig` | 1 | pm_rotary_drilling pm_tanker_trucks | financial district | 41,538 | Assam Oil Company field at Digboi, the only producing field of British India besides Attock | high | GK |
| STATE_ASSAM | `building_oil_refineries` | 1 | pm_thermal_distillates pm_no_refinery_process_controls pm_no_hydrogen_processing pm_no_automation | financial district | 14,554 | Digboi refinery | high | GK |
| STATE_BIHAR | `building_coal_mine` | 35 (merge: 1 -> 36) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 727,335 | Jharia, Bokaro, Karanpura fields (Bihar the largest producer; Jharia+Raniganj+Bokaro ~90% of output) | high | S5, S8 |
| STATE_WEST_BENGAL | `building_coal_mine` | 15 (merge: 5 -> 20) | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 311,715 | Raniganj field (second largest) | high | S5, S8 |
| STATE_CENTRAL_PROVINCES | `building_coal_mine` | 5 | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 103,905 | Pench Valley, Ballarpur, Chanda fields | medium | GK |
| STATE_HYDERABAD | `building_coal_mine` | 3 | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 62,343 | Singareni Collieries (Hyderabad State) | medium | GK |
| STATE_BIHAR | `building_iron_mine` | 3 | pm_manual_resource_extraction_iron pm_standard_process pm_manual_transportation_mines | financial district | 109,107 | Singhbhum ore (Noamundi, Gua) feeding Jamshedpur and Burnpur | medium | GK |
| STATE_ORISSA | `building_iron_mine` | 2 (merge: 1 -> 3) | pm_manual_resource_extraction_iron pm_standard_process pm_manual_transportation_mines | financial district | 72,738 | Mayurbhanj/Keonjhar ore (Gorumahisani, Badampahar) | medium | GK |
| STATE_ASSAM | `building_tea_plantation` | 15 | pm_traditional_growing_tea_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 1,403,070 | Assam Valley and Surma Valley tea gardens, about half of Indian tea acreage | high | S5, GK |
| STATE_WEST_BENGAL | `building_tea_plantation` | 4 (merge: 4 -> 8) | pm_traditional_growing_tea_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 374,152 | Dooars, Terai and Darjeeling gardens | high | S5, GK |
| STATE_MADRAS | `building_tea_plantation` | 3 | pm_traditional_growing_tea_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Nilgiris and Anamalai gardens | medium | S5, GK |
| STATE_TRAVANCORE | `building_tea_plantation` | 3 | pm_traditional_growing_tea_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | High Range (Kannan Devan) and Peermade gardens | medium | S5, GK |
| STATE_EAST_BENGAL | `building_tea_plantation` | 1 | pm_traditional_growing_tea_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Sylhet / Chittagong gardens; Sylhet was in Assam province in 1946, mod state mapping unchecked | low | GK |
| STATE_MYSORE | `building_coffee_plantation` | 2 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 187,076 | Mysore (Chikmagalur, Hassan) and Coorg coffee estates | medium | GK |
| STATE_BOMBAY | `building_banks` | 4 | pm_traditional_financial_services | financial district | 415,752 | Bombay: Central Bank of India, Bank of India, Reserve Bank, insurance companies, stock exchange | high | GK |
| STATE_WEST_BENGAL | `building_banks` | 4 | pm_traditional_financial_services | financial district | 415,752 | Calcutta: Imperial Bank of India head office, exchange banks, managing agencies | high | GK |
| STATE_MADRAS | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Madras: Indian Bank, Indian Overseas Bank, Chettiar bankers | medium | GK |
| STATE_DELHI | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Delhi: Marwari and Punjabi banking houses, government finance | medium | GK |
| STATE_PUNJAB | `building_banks` | 1 (merge: 1 -> 2) | pm_traditional_financial_services | financial district | 103,938 | Lahore: Punjab National Bank head office (moved to Delhi 1947) | medium | GK |
| STATE_SINDH | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Karachi port banking and insurance | medium | GK |
| STATE_GUJARAT | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Ahmedabad and Baroda (Bank of Baroda) banking | medium | GK |
| STATE_WEST_BENGAL | `building_telecommunications` | 2 | pm_copper_lines pm_operator_switchboard | country | 166,276 | Posts and Telegraphs Department, Calcutta telephone and cable traffic | low | GK |
| STATE_BOMBAY | `building_telecommunications` | 2 | pm_copper_lines pm_operator_switchboard | country | 166,276 | Posts and Telegraphs, Bombay telephone exchange, overseas radio-telegraph | low | GK |
| STATE_DELHI | `building_telecommunications` | 1 | pm_copper_lines pm_operator_switchboard | country | 83,138 | Posts and Telegraphs headquarters, New Delhi | low | GK |
| STATE_MADRAS | `building_telecommunications` | 1 | pm_copper_lines pm_operator_switchboard | country | 83,138 | Posts and Telegraphs, Madras | low | GK |
| STATE_PUNJAB | `building_telecommunications` | 1 | pm_copper_lines pm_operator_switchboard | country | 83,138 | Posts and Telegraphs, Lahore | low | GK |
| STATE_BOMBAY | `building_media_industry` | 2 | pm_print_and_radio | financial district | 170,460 | Bombay film industry and English and vernacular press (Times of India) | medium | GK |
| STATE_WEST_BENGAL | `building_media_industry` | 1 | pm_print_and_radio | financial district | 85,230 | Calcutta press (Statesman, Amrita Bazar Patrika) and New Theatres films | medium | GK |
| STATE_MADRAS | `building_media_industry` | 1 | pm_print_and_radio | financial district | 85,230 | Madras press (The Hindu) and Tamil film studios | medium | GK |
| STATE_PUNJAB | `building_media_industry` | 1 | pm_print_and_radio | financial district | 85,230 | Lahore press and film studios | low | GK |
| STATE_DELHI | `building_media_industry` | 1 | pm_print_and_radio | financial district | 85,230 | All India Radio headquarters, Hindustan Times | medium | GK |
| STATE_WEST_BENGAL | `building_service_sectors` | 91 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 7,565,558 | Commerce, road and water transport, professions: Calcutta: largest port, wholesale and import-export centre | medium | S1 |
| STATE_BOMBAY | `building_service_sectors` | 89 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 7,399,282 | Commerce, road and water transport, professions: Bombay: port, cotton exchange, wholesale and professional services | medium | S1 |
| STATE_AWADH | `building_service_sectors` | 64 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 5,320,832 | Commerce, road and water transport, professions: United Provinces market towns, Lucknow | medium | S1 |
| STATE_PUNJAB | `building_service_sectors` | 54 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 4,489,452 | Commerce, road and water transport, professions: Lahore, Amritsar, Lyallpur grain and cloth markets | medium | S1 |
| STATE_MADRAS | `building_service_sectors` | 52 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 4,323,176 | Commerce, road and water transport, professions: Madras port and southern trade | medium | S1 |
| STATE_EAST_BENGAL | `building_service_sectors` | 51 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 4,240,038 | Commerce, road and water transport, professions: Dacca, Narayanganj and Chittagong jute and rice trade | medium | S1 |
| STATE_BIHAR | `building_service_sectors` | 43 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 3,574,934 | Commerce, road and water transport, professions: Patna and market towns | medium | S1 |
| STATE_AGRA | `building_service_sectors` | 39 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 3,242,382 | Commerce, road and water transport, professions: Agra, Meerut, Allahabad, Kanpur trade | medium | S1 |
| STATE_HYDERABAD | `building_service_sectors` | 39 (merge: 1 -> 40) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 3,242,382 | Commerce, road and water transport, professions: Hyderabad city and Deccan trade | medium | S1 |
| STATE_GUJARAT | `building_service_sectors` | 39 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 3,242,382 | Commerce, road and water transport, professions: Ahmedabad, Surat, Baroda merchant communities | medium | S1 |
| STATE_DELHI | `building_service_sectors` | 32 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 2,660,416 | Commerce, road and water transport, professions: Delhi: capital, north Indian wholesale hub | medium | S1 |
| STATE_CENTRAL_PROVINCES | `building_service_sectors` | 27 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 2,244,726 | Commerce, road and water transport, professions: Nagpur, Jubbulpore trade | medium | S1 |
| STATE_RAJPUTANA | `building_service_sectors` | 17 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,413,346 | Commerce, road and water transport, professions: Marwari trading towns, Jaipur | medium | S1 |
| STATE_SINDH | `building_service_sectors` | 17 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,413,346 | Commerce, road and water transport, professions: Karachi port and trade | medium | S1 |
| STATE_ASSAM | `building_service_sectors` | 15 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,247,070 | Commerce, road and water transport, professions: river and tea trade | medium | S1 |
| STATE_CIRCARS | `building_service_sectors` | 15 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,247,070 | Commerce, road and water transport, professions: Vizagapatam, Kakinada port trade | medium | S1 |
| STATE_MYSORE | `building_service_sectors` | 13 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,080,794 | Commerce, road and water transport, professions: Bangalore | medium | S1 |
| STATE_ORISSA | `building_service_sectors` | 12 (merge: 1 -> 13) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 997,656 | Commerce, road and water transport, professions: Cuttack and market towns | medium | S1 |
| STATE_BUNDELKHAND | `building_service_sectors` | 12 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 997,656 | Commerce, road and water transport, professions: market towns | medium | S1 |
| STATE_MALWA | `building_service_sectors` | 11 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 914,518 | Commerce, road and water transport, professions: Indore cotton and opium trade towns | medium | S1 |
| STATE_KURNOOL | `building_service_sectors` | 8 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Commerce, road and water transport, professions: market towns | medium | S1 |
| STATE_TRAVANCORE | `building_service_sectors` | 8 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Commerce, road and water transport, professions: Cochin and Alleppey port trade | medium | S1 |
| STATE_PASHTUNISTAN | `building_service_sectors` | 8 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Commerce, road and water transport, professions: Peshawar frontier trade | medium | S1 |
| STATE_HILL_PUNJAB | `building_service_sectors` | 6 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 498,828 | Commerce, road and water transport, professions: Simla, Rawalpindi | medium | S1 |
| STATE_KASHMIR | `building_service_sectors` | 4 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 332,552 | Commerce, road and water transport, professions: Srinagar | medium | S1 |
| STATE_BALUCHISTAN | `building_service_sectors` | 1 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Commerce, road and water transport, professions: market towns | medium | S1 |
| **total** | | **1062** | | | **78,783,063** | | | |

## 3. History blocks

Format copied from the existing HND entries (`key={` style, quoted strings, tabs). Each group goes inside the existing `s:STATE_X={ region_state:HND={ ... } }` block of the named file. Blocks are written for building types the state does not yet have; for types it already has, the table below gives the line to edit.

### STATE_BOMBAY (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=26
						region="STATE_BOMBAY"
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
						country="c:HND"
						levels=2
						region="STATE_BOMBAY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_tool_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=3
						region="STATE_BOMBAY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_rudimentary_tools" "pm_no_precision_instruments" "pm_no_automation" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=4
						region="STATE_BOMBAY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:HND"
						levels=2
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
						country="c:HND"
						levels=2
						region="STATE_BOMBAY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=89
						region="STATE_BOMBAY"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_GUJARAT (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_GUJARAT"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=39
						region="STATE_GUJARAT"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_WEST_BENGAL (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=35
						region="STATE_WEST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_steelworks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=4
						region="STATE_WEST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_early_steelmaking" "pm_no_electric_steelmaking" "pm_no_automation" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=4
						region="STATE_WEST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:HND"
						levels=2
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
						country="c:HND"
						levels=1
						region="STATE_WEST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=91
						region="STATE_WEST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_MADRAS (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=8
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_tea_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:HND"
						levels=3
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_tea_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:HND"
						levels=1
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
						country="c:HND"
						levels=1
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=52
						region="STATE_MADRAS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_AGRA (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=5
						region="STATE_AGRA"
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
						country="c:HND"
						levels=7
						region="STATE_AGRA"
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
						country="c:HND"
						levels=39
						region="STATE_AGRA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_CENTRAL_PROVINCES (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=4
						region="STATE_CENTRAL_PROVINCES"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_CENTRAL_PROVINCES"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_coal_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=5
						region="STATE_CENTRAL_PROVINCES"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=27
						region="STATE_CENTRAL_PROVINCES"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_MALWA (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=3
						region="STATE_MALWA"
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
						country="c:HND"
						levels=11
						region="STATE_MALWA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_DELHI (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_DELHI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_DELHI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:HND"
						levels=1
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
						country="c:HND"
						levels=1
						region="STATE_DELHI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=32
						region="STATE_DELHI"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_PUNJAB (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_tool_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_rudimentary_tools" "pm_no_precision_instruments" "pm_no_automation" }
			}
			create_building={
				building="building_telecommunications"
				add_ownership={
					country={
						country="c:HND"
						levels=1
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
						country="c:HND"
						levels=1
						region="STATE_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_print_and_radio" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=54
						region="STATE_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_MYSORE (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_MYSORE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
			create_building={
				building="building_steelworks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_MYSORE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_early_steelmaking" "pm_no_electric_steelmaking" "pm_no_automation" }
			}
			create_building={
				building="building_coffee_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:HND"
						levels=2
						region="STATE_MYSORE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_coffee_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=13
						region="STATE_MYSORE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_BIHAR (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_steelworks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=20
						region="STATE_BIHAR"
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
						country="c:HND"
						levels=2
						region="STATE_BIHAR"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=8
						region="STATE_BIHAR"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_tool_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_BIHAR"
					}
				}
				reserves=1
				activate_production_methods={ "pm_rudimentary_tools" "pm_no_precision_instruments" "pm_no_automation" }
			}
			create_building={
				building="building_iron_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=3
						region="STATE_BIHAR"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_iron" "pm_standard_process" "pm_manual_transportation_mines" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=43
						region="STATE_BIHAR"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_RAJPUTANA (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_RAJPUTANA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_tool_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_RAJPUTANA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_rudimentary_tools" "pm_no_precision_instruments" "pm_no_automation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=17
						region="STATE_RAJPUTANA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_AWADH (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=7
						region="STATE_AWADH"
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
						country="c:HND"
						levels=64
						region="STATE_AWADH"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_EAST_BENGAL (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=2
						region="STATE_EAST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_tea_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:HND"
						levels=1
						region="STATE_EAST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_tea_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=51
						region="STATE_EAST_BENGAL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_CIRCARS (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_shipyard"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_CIRCARS"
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
						country="c:HND"
						levels=15
						region="STATE_CIRCARS"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_ASSAM (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_oil_rig"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_ASSAM"
					}
				}
				reserves=1
				activate_production_methods={ "pm_rotary_drilling" "pm_tanker_trucks" }
			}
			create_building={
				building="building_oil_refineries"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_ASSAM"
					}
				}
				reserves=1
				activate_production_methods={ "pm_thermal_distillates" "pm_no_refinery_process_controls" "pm_no_hydrogen_processing" "pm_no_automation" }
			}
			create_building={
				building="building_tea_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:HND"
						levels=15
						region="STATE_ASSAM"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_tea_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=15
						region="STATE_ASSAM"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_HYDERABAD (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_coal_mine"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=3
						region="STATE_HYDERABAD"
					}
				}
				reserves=1
				activate_production_methods={ "pm_manual_resource_extraction_coal" "pm_standard_process" "pm_manual_transportation_mines" }
			}
```

### STATE_TRAVANCORE (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_tea_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:HND"
						levels=3
						region="STATE_TRAVANCORE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_tea_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=8
						region="STATE_TRAVANCORE"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_SINDH (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_SINDH"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=17
						region="STATE_SINDH"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_BUNDELKHAND (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=12
						region="STATE_BUNDELKHAND"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_KURNOOL (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=8
						region="STATE_KURNOOL"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_PASHTUNISTAN (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=8
						region="STATE_PASHTUNISTAN"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_HILL_PUNJAB (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=6
						region="STATE_HILL_PUNJAB"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_KASHMIR (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=4
						region="STATE_KASHMIR"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### STATE_BALUCHISTAN (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:HND"
						levels=1
						region="STATE_BALUCHISTAN"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
```

### Level changes to existing blocks

Line numbers are those of the `levels=` line as the files stand on 2026-11-24; re-check before editing. The existing block keeps its own PMs unless noted.

| state | building | file:line | levels now | levels after |
|---|---|---|---|---|
| STATE_GUJARAT | `building_textile_manufactories` | `10_india.txt:844` | 1 | 17 |
| STATE_WEST_BENGAL | `building_tool_manufactories` | `10_india.txt:230` | 1 | 4 |
| STATE_WEST_BENGAL | `building_coal_mine` | `10_india.txt:194` | 5 | 20 |
| STATE_WEST_BENGAL | `building_tea_plantation` | `10_india.txt:146` | 4 | 8 |
| STATE_MADRAS | `building_tool_manufactories` | `10_india.txt:2780` | 3 | 4 |
| STATE_PUNJAB | `building_banks` | `10_india.txt:1104` | 1 | 2 |
| STATE_BIHAR | `building_coal_mine` | `10_india.txt:118` | 1 | 36 |
| STATE_HYDERABAD | `building_service_sectors` | `10_india.txt:2976` | 1 | 40 |
| STATE_ORISSA | `building_iron_mine` | `10_india.txt:2392` | 1 | 3 |
| STATE_ORISSA | `building_service_sectors` | `10_india.txt:2366` | 1 | 13 |

Notes on merges:
- `STATE_GUJARAT` textile: the existing block uses `"pm_tailored_garments" "pm_no_automation"`. The net gains in this proposal assume `pm_electric_shuttless_looms_for_textile_manufactories` (from `building_values.md`, also used by the existing Travancore block). Either switch the merged block to that PM or expect a slightly different gain.
- `STATE_WEST_BENGAL` tea: the existing block uses `pm_pesticides_tea_plantation`; keeping it changes the per-level gain a little.
- `STATE_WEST_BENGAL` / `STATE_MADRAS` tools: the existing blocks use `pm_basic_tools`, not `pm_rudimentary_tools`; keep theirs.
- Why merge: [VERIFY] whether a second `create_building` of a type already present in the state adds levels or fails. Raising the existing `levels=` avoids the question.

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_WEST_BENGAL | 7,740,000 | 5,418,000 | 1,393,115 | 18.0% | yes |
| STATE_BOMBAY | 7,090,000 | 4,963,000 | 1,222,114 | 17.2% | yes |
| STATE_AWADH | 20,040,000 | 14,028,000 | 675,000 | 3.4% | yes |
| STATE_MADRAS | 8,020,000 | 5,614,000 | 665,112 | 8.3% | yes |
| STATE_BIHAR | 16,079,999 | 11,255,999 | 622,000 | 3.9% | yes |
| STATE_PUNJAB | 12,510,000 | 8,757,000 | 606,778 | 4.9% | yes |
| STATE_GUJARAT | 10,690,000 | 7,482,999 | 542,224 | 5.1% | yes |
| STATE_EAST_BENGAL | 18,750,000 | 13,125,000 | 530,000 | 2.8% | yes |
| STATE_AGRA | 14,610,000 | 10,227,000 | 469,445 | 3.2% | yes |
| STATE_HYDERABAD | 11,760,000 | 8,231,999 | 399,000 | 3.4% | yes |
| STATE_DELHI | 2,490,000 | 1,743,000 | 365,778 | 14.7% | yes |
| STATE_CENTRAL_PROVINCES | 10,080,000 | 7,056,000 | 321,556 | 3.2% | yes |
| STATE_ASSAM | 5,510,000 | 3,856,999 | 311,000 | 5.6% | yes |
| STATE_SINDH | 470,000 | 329,000 | 180,000 | 38.3% | yes |
| STATE_RAJPUTANA | 6,170,000 | 4,319,000 | 176,000 | 2.9% | yes |
| STATE_CIRCARS | 5,610,000 | 3,926,999 | 160,000 | 2.9% | yes |
| STATE_MYSORE | 3,070,000 | 2,149,000 | 159,889 | 5.2% | yes |
| STATE_MALWA | 4,220,000 | 2,954,000 | 136,667 | 3.2% | yes |
| STATE_ORISSA | 4,550,000 | 3,185,000 | 130,000 | 2.9% | yes |
| STATE_BUNDELKHAND | 4,460,000 | 3,122,000 | 120,000 | 2.7% | yes |
| STATE_TRAVANCORE | 2,810,000 | 1,966,999 | 110,000 | 3.9% | yes |
| STATE_KURNOOL | 3,110,000 | 2,177,000 | 80,000 | 2.6% | yes |
| STATE_PASHTUNISTAN | 2,700,000 | 1,889,999 | 80,000 | 3.0% | yes |
| STATE_HILL_PUNJAB | 2,340,000 | 1,638,000 | 60,000 | 2.6% | yes |
| STATE_KASHMIR | 1,510,000 | 1,057,000 | 40,000 | 2.6% | yes |
| STATE_BALUCHISTAN | 410,000 | 287,000 | 10,000 | 2.4% | yes |

### Capped and resource buildings

| state | building | cap (map_data) | levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_ASSAM | `building_oil_rig` | 8 | 0 | 1 | 1 | yes |
| STATE_BIHAR | `building_coal_mine` | 81 | 1 | 35 | 36 | yes |
| STATE_WEST_BENGAL | `building_coal_mine` | 80 | 5 | 15 | 20 | yes |
| STATE_CENTRAL_PROVINCES | `building_coal_mine` | 21 | 0 | 5 | 5 | yes |
| STATE_HYDERABAD | `building_coal_mine` | 6 | 0 | 3 | 3 | yes |
| STATE_BIHAR | `building_iron_mine` | 30 | 0 | 3 | 3 | yes |
| STATE_ORISSA | `building_iron_mine` | 36 | 1 | 2 | 3 | yes |

Agricultural buildings (no level cap besides arable land; the building must be in the state's `arable_resources`):

| state | building | allowed in arable_resources | arable_land | farm/plantation/ranch levels of HND after this proposal | ok |
|---|---|---|---|---|---|
| STATE_ASSAM | tea_plantation | yes | 435 | 10 rice + 15 tea = 25 | yes |
| STATE_WEST_BENGAL | tea_plantation | yes | 1119 | 8 tea = 8 | yes |
| STATE_MADRAS | tea_plantation | yes | 891 | 3 tea = 3 | yes |
| STATE_TRAVANCORE | tea_plantation | yes | 301 | 3 tea = 3 | yes |
| STATE_EAST_BENGAL | tea_plantation | yes | 710 | 14 ranch + 1 tea = 15 | yes |
| STATE_MYSORE | coffee_plantation | yes | 435 | 1 banana + 2 coffee = 3 | yes |

No other owner (POR in Bombay is the only foreign owner in these states, with 1 iron mine) shares a capped building used here.

## 5. Unverified facts and assumptions

**Could not verify (marked GK in the table = general historical knowledge, not checked against a source in this session):**
- The 1948-49 sector shares [S1] were read from a search summary of the MoSPI table; the PDF itself could not be machine-read. They cover the Indian Union only, not undivided India.
- 1946 cotton mill employment was not found. Bounds used: 1951 Indian Union 685,000 [S3]; Bombay province mill counts for Aug 1946 [S2] (the scan is garbled, so the worker counts in it were not used). 70 cotton levels = about 620k jobs.
- Jute: ~260k men + 42k women and 65,266 looms is from an undated trade-union publication that refers to 1949 [S4]; 32 levels = about 285k jobs.
- Coal: only the 1940 employment figure (209,173) [S5] was found; 1946 output (about 30 M t) and employment (about 300k+) are GK. Coal is sized at 58 new levels (174k jobs) so that HND's total including the existing 25 levels stays near real employment.
- Tea: 832,879 workers in 1937-38 [S5]. 26 new levels (260k jobs, about 30 levels in all) is deliberately below employment because tea workers were low-productivity; value added was sized at about 1% of national income (GK).
- TISCO 1946 output and headcount were not found (GK: about 0.75-0.9 M t of saleable steel, 30k+ workers). 25 steel levels = 25k jobs.
- Sugar: 137 factories and about 0.9 M t in 1946-47 [S6] (OCR of the table is garbled); the UP/Bihar split is GK.
- Cement: 1.54 M t in 1946 [S7]; plant locations are GK.
- Banks, telecommunications and media sizes are GK estimates; organised banking and insurance was a small share of national income (well under 1%).

**Mapping assumptions (historical place -> mod state), not checked against the province map:**
- Calcutta and the Hooghly belt in `STATE_WEST_BENGAL`; Bombay City in `STATE_BOMBAY`; Ahmedabad in `STATE_GUJARAT`; Lahore in `STATE_PUNJAB`; Karachi in `STATE_SINDH`; Jamshedpur and Jharia in `STATE_BIHAR` (supported by the `state_trait_jharia_dhanbad_coalfield` trait); Vizagapatam in `STATE_CIRCARS`; Indore in `STATE_MALWA`.
- Kanpur placed in `STATE_AGRA`; it may be in `STATE_AWADH`. Swap the 5 textile levels if so.
- Sylhet tea (Assam province in 1946) placed partly in `STATE_EAST_BENGAL`.

**Building-type substitutions (the allowed list has no exact match):**
- Jute and cotton mills -> `building_textile_manufactories` (its only 1946 base PM is `pm_tailored_garments`; there is no fabric/jute PM).
- Sugar, rice, flour and oil mills -> `building_food_industry` (outputs groceries, not sugar).
- Railway and general engineering workshops -> `building_tool_manufactories` (`building_railway` is not in the allowed list).
- Posts and Telegraphs -> `building_telecommunications`, owned by the country (government department).
- Not representable with the allowed list: mica (Bihar, world's main source), manganese (Central Provinces, Madras), rubber (Travancore), cotton ginning and pressing, leather (Kanpur, Madras), handloom weaving, railways and ports themselves.

**Risks for the team to weigh:**
- 767 levels of `service_sectors` (7.67 M jobs) is the bulk of the proposal. Services is a local good; that much supply may push its price down and leave the in-game GDP short of the computed figure. Test with a new game and read the GDP at start before tuning; if prices crash, convert part of the services into `banks`, `hotels` or `media_industry` levels in Bombay and Calcutta, or accept a smaller close.
- Existing 1946 entries that look unhistorical and inflate or misplace output (not changed here, for the team to review): 12 coffee plantations in Sindh, 14 coal mines in Assam (Assam coal was small), 6 paper mills in East Bengal (the paper mills were in West Bengal), 9 banana plantations in Gujarat, 21 wheat farms in Bundelkhand, a gold mine in Bombay (Hutti was in Hyderabad), a shipyard in Mysore. Moving them would change the gap.
- The 70% workforce limit is far from binding anywhere (highest use: 38% of spare in `STATE_SINDH`, whose mod population is far below real Sindh; 18% in `STATE_WEST_BENGAL`, 17% in `STATE_BOMBAY`), so the job counts are not a constraint.

## Sources

- [S1] MoSPI, National Accounts Statistics old series, 1948-49, Table 2.1 (percentage distribution of net national output by industry of origin): https://mospi.gov.in/sites/default/files/reports_and_publication/cso_national_accounts/national_%20accounts_statistics_old_series/1948_49/T2.1.pdf (read via search summary)
- [S2] Indian Labour Archives, "Miscellaneous 1946" (cotton mills working on 31 Aug 1946, Bombay Province): https://www.indianlabourarchives.org/bitstream/20.500.14121/3795/1/Miscellaneous-1946.pdf
- [S3] International Labour Review 1962 (cotton mill employment 685,000 in 1951): https://webapps.ilo.org/public/libdoc/ilo/P/09602/09602(1962-86-5)467-487.pdf
- [S4] "Capital and Labour in the Jute Industry", Trade Union Publication Series No. 1: https://www.indianlabourarchives.org/bitstream/20.500.14121/2153/1/Capital%20and%20Labour%20in%20the%20Jute%20Industry%20Trade%20Union%20Publication%20Series%20No.%201.pdf
- [S5] US Bureau of Labor Statistics, "Wartime Labor Conditions in India" (factories 2.73 M in 1940, coal mines 209,173 in 1940, tea 832,879 in 1937-38, railways 666k in 1940-41, Bombay engineering 46,039 in 1934): https://fraser.stlouisfed.org/title/wartime-labor-conditions-india-4240/fulltext
- [S6] ICAR-IISR sugar statistics, India (1946-47: 137 factories, ~903 kt): https://iisr.icar.gov.in/iisr/download/database/india.pdf
- [S7] N. Dandekar, "Cement industry in India" (1956): 15.42 lakh t in 1946: https://indianliberals.pages.dev/primary-works/cement-industry-in-india-n-dandekar-oct9-1956/
- [S8] Report of the Royal Commission on Labour in India (1931), coalfields: https://digi.econbiz.de/viewer/fulltext/1850495947/141/
- [S9] Tata Iron & Steel company history: https://www.fundinguniverse.com/company-histories/tata-iron-steel-co-ltd-history
- [S10] ACC Limited (1936 merger of eleven cement companies): https://en.wikipedia.org/wiki/ACC_Limited
- GK: general historical knowledge, not checked against a source in this session; treat as medium or low certainty as marked.
