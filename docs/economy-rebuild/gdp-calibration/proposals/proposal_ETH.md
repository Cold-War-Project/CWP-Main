# Proposal: 1946 building additions for ETH (Ethiopia)

ETH is Ethiopia without Eritrea (under British administration in 1946). Its three mod states map to regions by their hub names: **STATE_OROMIA** = Shewa and Harar (Entoto/Addis Ababa, Ankober, Dire Dawa, Goba; the capital state), **STATE_AMHARA** = the south-west and south (Jimma, Nekemte, Irgalem, Negele: Kaffa, Wollega, Sidamo), **STATE_GONDER** = the north (Gonder, Dessie, Mek'ele, Bahir Dar: Begemder, Wollo, Tigray). The state names do not match the regions they cover; the placements below follow the hubs.

## 1. Summary

- Gap to close: **1,786,371** game money a year (data pack).
- Proposed net gain: **1,747,587** (97.8% of the gap, inside the +/-10% band).
- Largest sectors: coffee (10 levels, about 54% of the gain: Kaffa/Jimma/Sidamo/Wollega in STATE_AMHARA, Harar in STATE_OROMIA), hides and skins (`building_livestock_ranch`, all three states), Addis Ababa and Dire Dawa commerce (`building_service_sectors`), then the small modern sector around Addis Ababa and Dire Dawa: the State Bank, flour mills, the Dire Dawa cement works and cotton mill.
- Not proposed: gold (Adola in Sidamo was worked by the state, but STATE_AMHARA has no gold cap in `map_data`), railway workshops (no matching building; the Djibouti line already has `building_railway` levels), Eritrean industry (not ETH in 1946).


## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_AMHARA | `building_coffee_plantation` | 7 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 654,766 | South-western and southern forest and garden coffee (Kaffa/Jimma, Illubabor, Wollega/Nekemte, Sidamo/Irgalem): the bulk of Ethiopian coffee; coffee and hides & skins were about nine-tenths of exports in 1934 and still the core of the 1940s trade | high (activity) / medium (size) | E1, E2 |
| STATE_AMHARA | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Hides and skins (cattle, sheep, goats), the second export | high (activity) / medium (size) | E1, E2 |
| STATE_OROMIA | `building_coffee_plantation` | 3 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Harar ("Harar longberry") coffee in the Chercher highlands, railed out through Dire Dawa | high (activity) / medium (size) | E1, E5 |
| STATE_OROMIA | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Hides and skins of the Shewa and Harar highlands and the Somali/Ogaden lowland herds | high (activity) / medium (size) | E1, E2 |
| STATE_OROMIA | `building_service_sectors` | 3 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Addis Ababa (capital, Mercato market, Greek/Armenian/Indian/Arab trading houses) and Dire Dawa, the railway town: the country's commerce | high (activity) / medium (size) | E3, E5 |
| STATE_OROMIA | `building_food_industry` | 3 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 90,387 | Flour and oil mills in Addis Ababa and Dire Dawa, coffee cleaning, the St George brewery (beer folded in here: the mod's beverage building only has liquor PMs) | medium | E5 |
| STATE_OROMIA | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | State Bank of Ethiopia (founded 1942/43, replacing the Bank of Ethiopia) with branches in Harar and Dire Dawa | high (activity) / medium (date) | E4, E5 |
| STATE_OROMIA | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Dire Dawa cement works (Italian-era plant) | medium | E5 |
| STATE_OROMIA | `building_textile_manufactories` | 1 | pm_tailored_garments pm_electric_shuttless_looms_for_textile_manufactories | financial district | 60,484 | Dire Dawa cotton mill (Italian-era) and small Addis Ababa workshops | low | E5 |
| STATE_GONDER | `building_livestock_ranch` | 4 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 99,692 | Northern highlands (Gonder, Wollo/Dessie, Tigray/Mekele): hides and skins, livestock and butter to the Eritrean and Sudanese markets | medium | E1, E5 |
| **total** | | **29** | | | **1,747,587** | | | |

Net gain by building type: `coffee_plantation` 935,380 (54%); `service_sectors` 249,414 (14%); `livestock_ranch` 249,230 (14%); `banks` 103,938 (6%); `food_industry` 90,387 (5%); `textile_manufactories` 60,484 (3%); `cement_plants` 58,754 (3%)

## 3. Ready-to-paste history blocks

Format copied from the ETH blocks in `common/history/buildings/04_subsaharan_africa.txt` (tabs, `key={`, quoted strings, `reserves=1`). Each block carries a comment line so the additions can be found later.

### STATE_AMHARA (`common/history/buildings/04_subsaharan_africa.txt`)

**Edit, do not add:** `building_coffee_plantation` already exists in this block (manor house, `levels=1`). Change that entry to `levels=8` (+7). Its PMs stay as they are (`pm_specialized_harvesting_plantation`); the gain was computed with manual harvesting, so the real gain may differ a little. The mod never has two `create_building` entries for the same building and owner in one state, so a second entry is avoided.

**Edit, do not add:** `building_livestock_ranch` already exists in this block (manor house, `levels=1`). Change that entry to `levels=4` (+3). Its PMs are the same as proposed. The mod never has two `create_building` entries for the same building and owner in one state, so a second entry is avoided.

### STATE_OROMIA (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:ETH={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Harar
			create_building={
				building="building_coffee_plantation"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:ETH"
						levels=3
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_growing_coffee_plantation" "pm_manual_harvesting_plantation" "pm_no_transport_plantation" }
			}
			# CWP GDP calibration 1946: Hides and skins of the Shewa and Harar highlands and the Som
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:ETH"
						levels=3
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_butchering_tools" "pm_simple_ranch_no" "pm_standard_fences" "pm_unrefrigerated" }
			}
			# CWP GDP calibration 1946: Addis Ababa
			create_building={
				building="building_service_sectors"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:ETH"
						levels=3
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_general_services" "pm_no_restaurants" "pm_no_clubs" }
			}
			# CWP GDP calibration 1946: Flour and oil mills in Addis Ababa and Dire Dawa, coffee cle
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:ETH"
						levels=3
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			# CWP GDP calibration 1946: State Bank of Ethiopia
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:ETH"
						levels=1
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
			# CWP GDP calibration 1946: Dire Dawa cement works
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:ETH"
						levels=1
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			# CWP GDP calibration 1946: Dire Dawa cotton mill
			create_building={
				building="building_textile_manufactories"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:ETH"
						levels=1
						region="STATE_OROMIA"
					}
				}
				reserves=1
				activate_production_methods={ "pm_tailored_garments" "pm_electric_shuttless_looms_for_textile_manufactories" }
			}
```

### STATE_GONDER (`common/history/buildings/04_subsaharan_africa.txt`)

Paste inside the existing `region_state:ETH={ ... }` block of this state, after the last `create_building`.

```
			# CWP GDP calibration 1946: Northern highlands
			create_building={
				building="building_livestock_ranch"
				add_ownership={
					building={
						type="building_manor_house"
						country="c:ETH"
						levels=4
						region="STATE_GONDER"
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
| STATE_AMHARA | 88,000 | 1,530,000 | 5.8% | yes |
| STATE_OROMIA | 112,889 | 1,780,000 | 6.3% | yes |
| STATE_GONDER | 24,000 | 1,050,000 | 2.3% | yes |

### Arable land and arable resources

Farms, plantations, ranches and (in this mod) logging camps are listed in `arable_resources` and count against `arable_land`. "Already there" counts every owner in the state region (from `common/history/buildings`).

| state | arable_land | levels already there | levels added | total | added types allowed by `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_AMHARA | 288 | 4 | 10 | 14 | yes (coffee, livestock) | yes |
| STATE_OROMIA | 294 | 4 | 6 | 10 | yes (coffee, livestock) | yes |
| STATE_GONDER | 261 | 4 | 4 | 8 | yes (livestock) | yes |

### Capped resources (`capped_resources`)

No capped building (mine, fishing wharf, oil rig) is proposed.

## 5. Unverified facts and assumptions

- **No 1946 export statistics** were found online. The only firm share is pre-war (coffee plus hides and skins about nine-tenths of exports in 1934, E1); the 1944-46 picture of coffee and hides exchanged for cotton goods comes from an FAO-hosted study (E2). Coffee is given about half of the gain on that basis.
- **Split of coffee between the south-west (7) and Harar (3)** is an estimate: south-western forest coffee was the larger volume, Harar the better-known grade. Not checked against a 1940s source.
- **State Bank of Ethiopia founding year** (1942 by proclamation, operating 1943) is from memory; E4 only confirms branches in Harar and Dire Dawa.
- **Dire Dawa cement works and cotton mill, St George brewery, Addis Ababa flour mills**: from general knowledge of Italian-era industry, not verified in this session (E5). The textile mill is the least certain item (low).
- **Ownership**: plantations and ranches by `building_manor_house`, others by `building_financial_district`, as in the mod's Africa pattern; ETH's existing `building_trade_center` is state-owned, and the team may prefer `country = { }` ownership for the bank and the cement works (Italian assets taken over by the state after 1941). No owner building is created explicitly in the mod's history, so the engine is assumed to create them; test in game.
- **PMs** are those of `building_values.md`. ETH's existing coffee level in STATE_AMHARA uses `pm_specialized_harvesting_plantation`; the proposal uses `pm_manual_harvesting_plantation` (the PM the net gain was computed for). `pm_electric_shuttless_looms_for_textile_manufactories` is probably too modern for 1946 Ethiopia; `pm_no_automation`-style choices change the gain slightly.
- **Line endings**: `04_subsaharan_africa.txt` reads as UTF-8 with BOM and LF on the stick; keep what the file has.


## Sources

- E1: 1938 report (Papers Past, Timaru Herald 5 Jan 1938): coffee, hides and skins "formed nine-tenths of the total Abyssinian exports" in 1934, https://paperspast.natlib.govt.nz/newspapers/THD19380105.2.53
- E2: FAO-hosted study on the 1944-46 Ethiopian economy (exchange of coffee and hides for cotton and paper), https://www.fao.org/4/x5362e04.htm
- E3: Wikipedia, "Economic history of Ethiopia" (economy little changed by 1941; small industry attempts mainly in Eritrea), https://en.wikipedia.org/wiki/Economic_history_of_Ethiopia
- E4: Search result on Ethiopian banking (branches in Harar, Dire Dawa, Gore, Dembidolo); Wikipedia, "Economy of the Ethiopian Empire" (Bank of Abyssinia 1905, Bank of Ethiopia 1932), https://en.wikipedia.org/wiki/Economy_of_the_Ethiopian_Empire
- E5: general knowledge, not checked against a source in this session (see section 5).

