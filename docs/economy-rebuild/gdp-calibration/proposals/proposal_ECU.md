# Proposal: 1946 building additions for ECU (Ecuador)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_ECU.md` and `building_values_cwp2.md`.

Method in one paragraph: Ecuador in 1946 was an agrarian export economy in transition. Cacao, the export of the century before 1930, had declined through the 1930s and 1940s with disease and lost markets [E2]; during the Second World War rice, balsa, rubber and cinchona bark (cascarilla) became the "war exports" [E1], rice being the best performer of the 1940s and bananas only taking off from 1948 [E1]. Other exports were coffee (coastal and warm Sierra valleys), toquilla straw ("Panama") hats woven in Manabí and Azuay, tagua nuts, gold from foreign-owned mines in El Oro, and crude oil from the Santa Elena peninsula, mostly the Ancón field of Anglo-Ecuadorian Oilfields [E1, E3]. Industry was mainly Sierra textiles (91.5% of textile capital was in the Sierra in 1934 [E1]), a cement works in Guayaquil [E4] and food processing. Guayaquil handled the export trade, Quito was the capital. The mod has one state for the country (STATE_ECUADOR, hubs Quito, Guayaquil, Cuenca, Ambato, San Lorenzo), so all rows go there; the additions follow the weight of these sectors, and commerce in Guayaquil and Quito closes the rest.

## 1. Summary

- **Gap sized to: about 3.2 M** game money a year. The data pack shows no gap (`nan`) because the model GDP is negative now (-243,623): the 15 levels of `construction_sector` count as negative value added. 3.2 M is the caller's figure for the gap after the separate, not yet approved, cut of that sector from 15 levels to 1. This proposal makes no construction change.
- **Proposed net gain: 2,905,330, 90.8% of that gap** (window 90-110%).
- Levels added: 45; jobs added: 405,000.
- Gain by building type:

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 17 | 1,413,346 | 48.6% |
| `building_coffee_plantation` | 3 | 280,614 | 9.7% |
| `building_textile_manufactories` | 4 | 259,752 | 8.9% |
| `building_banks` | 2 | 207,876 | 7.2% |
| `building_banana_plantation` | 3 | 155,814 | 5.4% |
| `building_sugar_plantation` | 3 | 155,814 | 5.4% |
| `building_food_industry` | 4 | 120,516 | 4.1% |
| `building_livestock_ranch` | 4 | 99,692 | 3.4% |
| `building_logging_camp` | 2 | 93,476 | 3.2% |
| `building_cement_plants` | 1 | 58,754 | 2.0% |
| `building_oil_rig` | 1 | 41,538 | 1.4% |
| `building_beverage_industries` | 1 | 18,138 | 0.6% |
| **total** | **45** | **2,905,330** | |

Largest sectors: Guayaquil and Quito commerce (`service_sectors`, 48.6% of the gain), coffee, Sierra textiles and toquilla hats, banking, the coastal plantations (bananas, sugar), rice milling and food processing.

Commerce carries almost half. Without it the historically supported additions reach about 47% of the gap. Commerce is placed where it really was: Guayaquil handled nearly all of the export trade (the coastal export crops left through it [E5]) and Quito was the capital and the Sierra's market.

Not represented, and why:
- **Cacao**, still among the main exports in 1946 though declining: there is no cocoa building.
- **Rice**, the leading wartime export: `building_rice_farm` is not in STATE_ECUADOR's `arable_resources`, and its net gain per level (2,581) is negligible. Rice milling in Guayaquil is carried in `building_food_industry`.
- **Gold** (Portovelo, El Oro, foreign-owned until 1950 [E1]): STATE_ECUADOR has no gold cap in `map_data`.
- **Toquilla hats, tagua, cinchona, rubber**: no matching buildings; hats are folded into `building_textile_manufactories` (see section 5).

## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_ECUADOR | `building_service_sectors` | 17 (merge: 1 -> 18) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,413,346 | Guayaquil, the export and import port of the coast, its export houses and river trade (Guayas basin); Quito, the capital and Sierra market; Cuenca | medium | E1, E5, GK |
| STATE_ECUADOR | `building_coffee_plantation` | 3 (merge: 1 -> 4) | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Coffee of the coast (Manabí) and the warm Sierra valleys (Loja), an export that gained weight after the cacao boom ended | medium | E1 |
| STATE_ECUADOR | `building_textile_manufactories` | 4 (merge: 1 -> 5) | pm_tailored_garments pm_no_automation | financial district | 259,752 | Sierra textile mills (Quito, Otavalo, Ambato area), the main import-substituting industry; toquilla straw hats of Manabí and Azuay (counted as manufactures) folded in | medium (mills) / low (hats as this building) | E1 |
| STATE_ECUADOR | `building_banks` | 2 (merge: 1 -> 3) | pm_traditional_financial_services | financial district | 207,876 | Guayaquil and Quito banks (Banco de Guayaquil, Banco del Pichincha, La Previsora); Banco Central del Ecuador (1927) | medium | GK |
| STATE_ECUADOR | `building_banana_plantation` | 3 (merge: 1 -> 4) | pm_traditional_growing_banana_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 155,814 | Coastal bananas (Guayas, Los Ríos, El Oro), exported before the boom that began in 1948 | high (activity) / low (size) | E1, E2 |
| STATE_ECUADOR | `building_sugar_plantation` | 3 (merge: 1 -> 4) | pm_traditional_growing_sugar_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 155,814 | Guayas sugar estates and mills (Ingenio Valdez at Milagro, Ingenio San Carlos) supplying the home market | medium | GK |
| STATE_ECUADOR | `building_food_industry` | 4 (merge: 1 -> 5) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 120,516 | Guayaquil rice mills (piladoras) for the 1940s rice export boom; cacao and coffee processing; Sierra flour mills | medium | E1, GK |
| STATE_ECUADOR | `building_livestock_ranch` | 4 (merge: 1 -> 5) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 99,692 | Sierra haciendas (cattle, dairy, sheep for the wool mills) | medium | GK |
| STATE_ECUADOR | `building_logging_camp` | 2 (merge: 1 -> 3) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 93,476 | Balsa wood, a wartime export (aircraft and rafts), from the coastal forests | medium | E1, E5 |
| STATE_ECUADOR | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | San Eduardo cement works, Guayaquil (Industrias y Construcciones, working since 1923; later La Cemento Nacional), the only cement works | high (works) / medium (name in 1946) | E4 |
| STATE_ECUADOR | `building_oil_rig` | 1 (merge: 1 -> 2) | pm_rotary_drilling pm_tanker_trucks | financial district | 41,538 | Santa Elena peninsula oilfields, mostly Ancón (Anglo-Ecuadorian Oilfields Ltd.), exporting crude since the 1920s; refinery from 1923 | high (activity) / low (size) | E1, E3 |
| STATE_ECUADOR | `building_beverage_industries` | 1 (merge: 1 -> 2) | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Cane spirits and breweries of Guayaquil and Quito; beer folded in (the building has liquor PMs only) | low | GK |
| **total** | | **45** | | | **2,905,330** | | | |

## 4. Checks

### Workforce (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_ECUADOR | 780,000 | 546,000 | 405,000 | 51.9% | yes |

Jobs: service sectors 170,000; coffee, banana, sugar 30,000 each; textiles 40,000; livestock 24,000; logging 20,000; food 20,000; banks 20,000; oil 10,000; beverage 10,000; cement 1,000.

### Capped resources (all owners; pristine `map_data/state_regions/07_south_america.txt`, `common/history/buildings/07_south_america.txt`)

| state | building | cap | already there | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_ECUADOR | `building_oil_rig` | 13 (discovered; 26 undiscovered) | 1 | 1 | 2 | yes |

### Arable land

| state | arable_land | levels already there (farms, plantations, ranches, logging) | adding | after | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_ECUADOR | 64 | 8 (banana, livestock, sugar, tobacco, maize, coffee, cotton, logging: 1 each) | 15 (coffee 3, banana 3, sugar 3, livestock 4, logging 2) | 23 | yes (all five types listed) | yes |

ECU is the only owner in STATE_ECUADOR.

### Technologies

All added buildings are unlocked by technologies in ECU's 1946 list (`owner_techs_1946.json`): `service_sectors` modern_urbanism, `banks` economic_science, `textile_manufactories`, `food_industry`, `cement_plants`, `beverage_industries`, `oil_rig` industrial_revolution; plantations, ranches and logging need none.

## 5. Unverified facts and assumptions

**Assumed gap.** 3.2 M is the caller's figure for the gap after the construction cut (15 -> 1); the data pack has no usable gap (model GDP negative, target `nan`). If the cut is not applied, the model GDP stays dragged down by the construction sector and this proposal's share cannot be stated.

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- **No 1946 export shares** were found. E1 (a preliminary paper, "do not quote" on its cover, used here only for the qualitative order of products) shows the 1940-1950 export mix as a chart without numbers; the sizes of coffee, bananas and balsa are therefore estimates. Cacao and rice, both large, could not be represented at all (section 1).
- Bank names (Banco de Guayaquil, Banco del Pichincha, La Previsora) and the Banco Central's founding year (1927): GK.
- Sugar estates (Valdez at Milagro, San Carlos): GK, believed in operation in 1946.
- Cement: E4 is a commercial history page (Holcim Ecuador). The San Eduardo plant of Industrias y Construcciones finished in 1923; whether the firm was already called La Cemento Nacional in 1946 conflicts between sources (1948 or 1974).
- Oil: E3 confirms Ancón and Anglo-Ecuadorian for 1940; 1946 output not found. One mod level is 10,000 jobs, far above the real oilfield workforce (not found; believed a few thousand, GK).
- Balsa as a logging camp, toquilla hats as textile manufactories, rice mills as food industry: building-type substitutions, not checked against employment data.

**Building-type and PM notes:**
- PMs are those of `building_values_cwp2.md` (the values the net gain was computed for). Where the existing ECU entry uses other PMs, the merged level keeps the existing ones and the real gain may differ a little.
- Owner: the oil rig is given to `financial district`; historically it was a British-owned concession.

**Existing 1946 entries that look unhistorical (not changed here):** 13 levels of `government_administration` and 3 universities (large for a country of 3 M with about 0.43 M building jobs; Quito, Guayaquil and Cuenca each had a university, GK); an `iron_mine` and a `combustion_plant`. They already carry part of the model GDP.

## Sources

- [E1] J. C. Reyna Pérez, "El comercio exterior del Ecuador 1890-1950", Universitat de Barcelona, doctoral seminar paper, 8 April 2021, preliminary version (war exports rice, balsa, rubber, cascarilla; rice best performer from 1940; banana boom from 1948; toquilla hats from Manabí and Azuay counted as manufactures; gold mines in El Oro foreign-owned until 1950; oil at Santa Elena, refinery 1923, exports from 1925; 91.5% of textile capital in the Sierra in 1934): https://www.ub.edu/portal/documents/5244544/5318371/SDocHE_2021-04-08_Reyna.pdf/23802ee5-ea9a-34e1-ad6e-07a72193668b
- [E2] Library of Congress, Ecuador: A Country Study, "Growth and structure of the economy" (decline of cacao in the 1930s and 1940s; bananas the main export by the early 1950s): https://countrystudies.us/ecuador/38.htm
- [E3] "Petroleum Developments in Ecuador during 1940", AIME (all 1940 production from the Santa Elena peninsula, mostly Ancón, controlled mostly by Anglo-Ecuadorian Oilfields Ltd.), seen through a search-result excerpt: https://onemine.org/documents/papers-production-foreign-petroleum-developments-in-ecuador-during-1940
- [E4] Holcim Ecuador history (Industrias y Construcciones, 29 March 1921; San Eduardo plant, Guayaquil, finished July 1923), seen through search-result excerpts: https://www.eluniverso.com/patrocinado/holcim-lider-en-materiales-de-construccion/
- [E5] U.S. government wartime publication "Ecuador, Snow on the Equator" (coastal export crops through Guayaquil; balsa, toquilla, tagua from the western Andean slopes): https://www.govinfo.gov/content/pkg/GOVPUB-PR32_4600-3f338c238ea8c4df83153bbff612ab97/html/GOVPUB-PR32_4600-3f338c238ea8c4df83153bbff612ab97.htm
- GK: general historical knowledge, not checked against a source in this session.
