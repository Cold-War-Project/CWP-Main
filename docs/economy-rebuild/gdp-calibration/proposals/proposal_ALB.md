# Proposal: 1946 buildings to add for ALB (Albania)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_ALB.md` and `building_values_cwp2.md`.

Method in one paragraph: Albania in 1946 (the People's Republic from January 1946) was the poorest economy in Europe: about three-quarters or more of the people lived from subsistence farming and herding, and the small modern sector had been built by Italian firms between the wars to extract oil, bitumen, chrome and copper for export to Italy [A1, A2, A3]. In 1938 oil output was about 108,000 t and chrome ore about 7,000 t [A2]; after 1944 the state nationalised the mines and oilfields, and the government's 1946 programme put "the restoration and the maximum exploitation" of the oilfields, bitumen, copper and chromium mines first [A2]. Agriculture and herding are carried by the mod's subsistence output; what the 1946 history lacks is everything else (it has only administration, barracks, a university and one food-industry level). The proposal adds the Kuçova (renamed Qyteti Stalin only in 1950) oilfield and the Rubik copper workings as state enterprises, herding, tobacco, timber and fishing at a small scale, the food industry of the towns, the state bank, and the commerce of Tirana, Durrës, Shkodër, Korçë and Vlorë.

## 1. Summary

- Gap to close: **632,516** game money a year.
- Net gain proposed: **625,448** (98.9% of the gap; window 90-110%).
- Levels added: 13; jobs added: 102,000 (16% of the spare workforce).
- Gain by building type (largest first):

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 2 | 166,276 | 26.6% |
| `building_banks` | 1 | 103,938 | 16.6% |
| `building_livestock_ranch` | 4 | 99,692 | 15.9% |
| `building_tobacco_plantation` | 1 | 72,738 | 11.6% |
| `building_logging_camp` | 1 | 46,738 | 7.5% |
| `building_oil_rig` | 1 | 41,538 | 6.6% |
| `building_fishing_wharf` | 1 | 36,338 | 5.8% |
| `building_food_industry` | 1 | 30,129 | 4.8% |
| `building_copper_mine` | 1 | 28,061 | 4.5% |

Largest sectors: town commerce and trade (`service_sectors`, about 27%), the state bank, herding (livestock and its products were the mainstay of rural Albania), tobacco, then the extractive sector (oil and copper together about 11%).

Commerce and services carry 43% of the gain (service sectors and the bank). That is more than their weight in a 1946 Albanian economy, but the alternatives are worse: the extractive sector that really mattered is either not representable (chrome, bitumen) or already oversized in jobs at one level (oil, see section 5).

Cannot be represented: **chrome** (no chrome building or cap; Pogradec/Klos-area chromite workings), **Selenica bitumen** (no bitumen building; the Selenica mine near Vlorë was the oldest industrial site in the country [A1, A3]), **olive oil** (no olive building; folded into `food_industry`), **coal** (STATE_ALBANIA has no coal cap; output was tiny, about 3,700 t in 1938 [A2]).

## 2. Additions

"Merge" means the state already has this building for this owner in history: raise its `levels=` instead of adding a second `create_building`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_ALBANIA | `building_oil_rig` | 1 | pm_rotary_drilling pm_tanker_trucks | country | 41,538 | Kuçova (Devoli) oilfield, opened by the Italian AIPA under a 1928 concession, oil shipped to Italy; about 108,000 t in 1938, nationalised after 1944, restored in 1946 (Patos field nearby) | high (activity) / medium (size) | A2, A5 |
| STATE_ALBANIA | `building_copper_mine` | 1 | pm_manual_resource_extraction_copper pm_standard_process pm_manual_transportation_mines | country | 28,061 | Copper workings of Mirdita (Rubik), begun by Italian firms before the war, nationalised, named in the 1946 programme | medium | A1, A2 |
| STATE_ALBANIA | `building_livestock_ranch` | 4 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 99,692 | Transhumant sheep and goat herding of the mountains and the coastal plain (wool, hides, cheese), the largest rural activity beyond grain | high (activity) / low (size) | GK |
| STATE_ALBANIA | `building_tobacco_plantation` | 1 | pm_traditional_growing_tobacco_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 72,738 | Tobacco of the Shkodër and Durrës districts; tobacco processing among the few interwar factories | medium | A3, GK |
| STATE_ALBANIA | `building_logging_camp` | 1 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 46,738 | Timber and sawmills of the northern and eastern forests; wood processing among the few interwar factories | medium (activity) / low (size) | A3, GK |
| STATE_ALBANIA | `building_fishing_wharf` | 1 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Coastal and lagoon fisheries (Durrës, Vlorë, the Karavasta and Butrint lagoons) | low | GK |
| STATE_ALBANIA | `building_food_industry` | 1 (merge: 1 -> 2) | pm_traditional_groceries pm_no_packaging pm_no_automation | country | 30,129 | Motorised flour mills and olive-oil presses (35 flour mills and 11 oil works already by 1922), the Korçë brewery; nationalised | medium | A1, GK |
| STATE_ALBANIA | `building_banks` | 1 | pm_traditional_financial_services | country | 103,938 | Albanian State Bank, formed in 1945 from the National Bank of Albania (founded 1925 with Italian capital), sole bank of the new state | medium | A1, GK |
| STATE_ALBANIA | `building_service_sectors` | 2 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Commerce and transport of Tirana, Durrës (main port), Shkodër, Korçë and Vlorë; road haulage, the bazaar trade | medium | A1, GK |
| **total** | | **13** | | | **625,448** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_ALBANIA | 630,000 | 441,000 | 102,000 | 16.2% | yes |

Jobs: oil 10,000; copper 3,000; livestock 24,000; tobacco 10,000; logging 10,000; fishing 10,000; food 5,000; bank 10,000; services 20,000.

### Capped and arable resources

STATE_ALBANIA has only one owner (ALB) in `common/history/buildings/01_south_europe.txt`; no farm, plantation, ranch, logging camp, mine, oil rig or wharf is there in 1946.

| resource | cap / arable land (`map_data/state_regions/01_south_europe.txt`) | already there | adding | after | ok |
|---|---|---|---|---|---|
| `building_oil_rig` (resource, discovered_amount) | 6 | 0 | 1 | 1 | yes |
| `building_copper_mine` (capped) | 10 | 0 | 1 | 1 | yes |
| `building_fishing_wharf` (capped) | 8 | 0 | 1 | 1 | yes |
| arable land (livestock, tobacco, logging; all three in `arable_resources`) | 38 | 0 | 6 | 6 | yes |

## 5. Unverified facts and assumptions

- **No 1946 production figures** were found online. The oil and chrome figures are for 1938 [A2]; CIA reading-room abstracts report that by 1949 Kuçova and Patos had passed pre-war output and the Rubik copper mines met their plan [A2], but those documents could not be opened in this session and their OCR is garbled. 1946 output was probably below 1938 because of war damage (GK, not checked).
- **Oil sized by value, not jobs.** One `building_oil_rig` level carries 10,000 jobs; the Kuçova field employed far fewer people (a few thousand at most, GK, not checked). One level is kept because the oilfield was the country's largest modern enterprise; more levels would inflate employment further.
- **The Kuçova page** [A5] gives "more than 170,000 ton" of oil without a year; not used for sizing.
- **AIPA's 1928 agreement** is from [A5]; the nationalisation date (taken over by the state 1944-45) is GK.
- **Albanian State Bank** (Banka e Shtetit Shqiptar, 1945) is GK; [A1] confirms only the National Bank of Albania's 1925 law and Italian capital. One bank level (10,000 jobs, 103,938 net gain) is large for 1946 Albania; the team may prefer a third `service_sectors` level instead (net gain 83,138, total then 95.6% of the gap).
- **Livestock, tobacco, timber and fishing sizes** are estimates from their known place in the rural economy, not from 1946 statistics. The interwar factories processing "food ... cotton, tobacco, and wood" are from [A3]; the specific districts (Shkodër tobacco, northern forests, the lagoons) are GK.
- **Korçë brewery** (founded 1928) is GK, not checked.
- **Copper at Rubik**: [A2]'s abstract names "Rrubig" copper mines in 1949; that they were worked in 1946 is assumed from the 1946 programme's call to restore the copper mines.
- **Owners**: rule 7 applied; oil, copper, food industry and bank as `country` because Albania had nationalised industry, mines and banking by 1946 (GK, consistent with [A2]); the existing ALB food industry is already country-owned, so the food addition merges. Land reform in 1945-46 broke up the large estates, so `manor house` ownership of the ranch and tobacco levels is a game convention, not history.
- **Technologies**: ALB has `mechanized_oil_and_gas_extraction` and `industrial_shaft_mining` among its 1946 technologies (`owner_techs_1946.json`); the check confirms no row lacks a technology. It notes that the oil rig's transport method `pm_tanker_trucks` needs `automobiles`, which ALB lacks in 1946; the other methods of `pmg_fuel_transportation_land` (pipelines) are later still, so the game will pick what it can. A method the owner lacks does not stop the building (brief rule 11).

## Sources

- [A1] Wikipedia, "Economy of the Kingdom of Albania (1928-1939)" (85 industrial enterprises in 1922 incl. 35 motorised flour mills and 11 oil works; Selenica mine about 500 workers; National Bank of Albania law 12 July 1925, 26% Italian capital): https://en.wikipedia.org/wiki/Economy_of_the_Kingdom_of_Albania_(1928%E2%80%931939)
- [A2] Search abstracts of CIA reading-room documents and a JPRS translation, not opened in full (1938: oil 108 thousand t, chromium ore about 7 thousand t, coal 3.7 thousand t; the March 1946 government programme on restoring the oilfields, bitumen, copper and chromium mines; 1949 plan reports for Kuçova, Patos, Rrubig, Selenice): https://www.cia.gov/readingroom/node/1928048 , https://www.cia.gov/readingroom/node/1945144 , https://www.cia.gov/readingroom/node/1934055
- [A3] ERIH, "On the industrial history of Albania" (Selenica bitumen; Italian oil extraction after the First World War; factories processing food, cotton, tobacco and wood; coal, copper and chromite mining by Italian firms; nationalisation from 1944): https://erih.net/how-it-started/industrial-history-of-european-countries/albania
- [A5] Wikipedia, "Kuçovë" (first oil well 1928; AIPA agreement with the Zog government, refinery promised above 50,000 t a year, never built; oil shipped to Italy): https://en.wikipedia.org/wiki/Ku%C3%A7ov%C3%AB
- GK: general historical knowledge, not checked against a source in this session.
