# Proposal: 1946 building additions for VNZ (Venezuela)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_VNZ.md` and `building_values_cwp2.md`.

Method in one paragraph: Venezuela in 1946 was an oil economy. By 1945 it produced close to 1 million barrels a day [V1], the third producer in the world since 1940 [V1], and the Maracaibo basin (Zulia and Falcón) gave about 305 million barrels of the 1946 total [V2]; the eastern fields (Monagas, Anzoátegui: Quiriquire, Jusepín, the Oficina area discovered in 1937 [V1]) gave most of the rest. The concessions were held by foreign companies: Creole Petroleum (Standard Oil of New Jersey), Gulf's Mene Grande Oil Company and the Shell group [V2]. Eight refineries in the country treated about 35.2 million barrels in 1946 [V2], a small share of output (most crude was refined in Aruba and Curaçao). Outside oil, the economy was Caracas commerce and government spending of the oil revenue, a few banks, a handful of factories (cement at La Vega near Caracas since 1907 [V3], brewing, food), and stagnant coffee, cocoa and llanos cattle. The proposal adds oil where the mod's caps and workforce allow, Caracas and Maracaibo commerce and banks, and the few documented industries. Mapping of the mod's states by their hub names: **STATE_ZULIA** = the west (Maracaibo, Barquisimeto, Valencia, Mérida, San Cristóbal), **STATE_MIRANDA** = the centre and the llanos (Caracas, Barcelona, Barinas, San Carlos, San Fernando de Apure), **STATE_BOLIVAR** = the east and Guayana (Ciudad Bolívar, Carúpano, El Tigre, Maturín), **STATE_WEST_INDIES** = VNZ's islands (shared with FRA, GBR, NET, USA).

## 1. Summary

- **Gap sized to: about 16.6 M** game money a year. This is the gap that remains if the separate, not yet approved proposal to cut Venezuela's 1946 `construction_sector` from 27 levels to 1 is applied (the data pack's gap, 22,133,353, counts the construction sector's inputs as negative value added). This proposal makes no construction change.
- **Proposed net gain: 2,729,632, about 16% of that gap.** This proposal stops far short, on purpose, as rule 2 allows. The reasons are set out below.
- Levels added: 44; jobs added: 395,000.
- Gain by building type:

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 17 | 1,413,346 | 51.8% |
| `building_oil_rig` | 13 | 539,994 | 19.8% |
| `building_banks` | 5 | 519,690 | 19.0% |
| `building_food_industry` | 3 | 90,387 | 3.3% |
| `building_livestock_ranch` | 3 | 74,769 | 2.7% |
| `building_cement_plants` | 1 | 58,754 | 2.2% |
| `building_beverage_industries` | 1 | 18,138 | 0.7% |
| `building_oil_refineries` | 1 | 14,554 | 0.5% |
| **total** | **44** | **2,729,632** | |

Largest sectors: Caracas and Maracaibo commerce (`service_sectors`, about half the gain), oil in the Maracaibo basin and the Anzoátegui and Guárico fields (`oil_rig`), Caracas and Maracaibo banking.

### Why the proposal stops at about 16%

1. **Workforce, not missing sectors.** The data pack gives VNZ 1.59 M building jobs in a workforce of 1.94 M: only 0.35 M (Miranda), 0.24 M (Zulia), 0.01 M (the islands) and **nothing** in Bolívar are spare. Under rule 5 (70% of spare), at most about 413,000 jobs can be added. To close 16.6 M with them every added job would need to earn about 40 game money a year; the best historical buildings here earn 4 (oil rig), 8 (commerce) and 10 (banks) per job.
2. **Oil's value per worker cannot be represented.** Real Venezuelan oil earned a very large value with few workers (the industry employed tens of thousands, not hundreds of thousands: see section 5, not verified). In the mod an `oil_rig` level is 10,000 jobs for 41,538 net gain. Oil big enough to stand for its real weight (very roughly a third of GDP, about 8 M game money) would need some 190 levels and 1.9 M workers. The 13 levels proposed are what the Zulia and Miranda workforce allows next to commerce.
3. **The eastern oilfields cannot be placed.** STATE_BOLIVAR (Maturín, El Tigre: Quiriquire, Jusepín, Oficina) has no spare workforce in the data pack, so eastern oil goes in only through the Miranda levels (low certainty, see section 5).
4. **No high-value buildings with a 1946 basis are left.** Steelworks, aluminium, hydroelectric dams (Guri, Macagua) and airports came later or need technologies VNZ lacks (`building_skyscraper` needs `early_highrises`, `building_airport` needs `civilian_airlines`; neither is in VNZ's 1946 list).

What would close more: the remaining gap is a question of value added per worker (oil's productivity, the PMs, the price of oil) rather than of missing buildings; see the options in section 5. If the construction cut is approved, it frees about 130,000 jobs (26 levels at 5,000 jobs) in Miranda and Bolívar, room for eastern oil in Bolívar (section 5).

Not represented: asphalt (Guanoco lake, Sucre); the pearl fisheries of Margarita (the islands have about 7,000 spare workers, less than one fishing level); cocoa (no cocoa building); gold at El Callao (STATE_BOLIVAR has no gold cap and no spare workforce); offshore drilling on Lake Maracaibo itself (`building_oil_platform` has no Zulia cap in `map_data`; the rows use `building_oil_rig`).

## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_ZULIA | `building_oil_rig` | 10 | pm_rotary_drilling pm_tanker_trucks | financial district | 415,380 | Maracaibo basin fields (Bolívar coastal field: Lagunillas, Tía Juana, Bachaquero; Mene Grande, La Paz), about 305 M barrels in 1946; Creole, Shell, Mene Grande (Gulf) concessions | high (activity) / low (size, set by workforce) | V1, V2 |
| STATE_ZULIA | `building_oil_refineries` | 1 (merge: 1 -> 2) | pm_thermal_distillates pm_no_refinery_process_controls pm_no_hydrogen_processing pm_no_automation | financial district | 14,554 | Lake Maracaibo refineries (San Lorenzo, Shell, since 1917, and the small topping plants of the lake fields); 8 refineries in the country treated 35.2 M barrels in 1946, and VNZ already has 7 refinery levels | medium | V1, V2 |
| STATE_ZULIA | `building_service_sectors` | 4 (merge: 1 -> 5) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 332,552 | Maracaibo, the oil port and the trade outlet of the Andes coffee states; Barquisimeto and Valencia market towns | medium | V1, GK |
| STATE_ZULIA | `building_banks` | 1 (merge: 1 -> 2) | pm_traditional_financial_services | financial district | 103,938 | Banco de Maracaibo and the branches of the Caracas banks serving the oil zone | medium | GK |
| STATE_ZULIA | `building_food_industry` | 1 (merge: 3 -> 4) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 30,129 | Food processing in Valencia and Maracaibo (milling, dairy, the oil camps' supply) | low | GK |
| STATE_MIRANDA | `building_service_sectors` | 13 (merge: 1 -> 14) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,080,794 | Caracas and La Guaira: the capital's commerce, import trade and services financed by oil revenue (the 1943 Hydrocarbons Law split oil income about 50-50 with the companies) | medium | V1, GK |
| STATE_MIRANDA | `building_banks` | 4 | pm_traditional_financial_services | financial district | 415,752 | Caracas banks: Banco de Venezuela, Banco Caracas, Banco Mercantil y Agrícola, Banco Venezolano de Crédito; the Banco Central de Venezuela (1940) | medium | GK |
| STATE_MIRANDA | `building_oil_rig` | 3 (merge: 1 -> 4) | pm_rotary_drilling pm_tanker_trucks | financial district | 124,614 | Central and eastern fields that fall in this state: Anzoátegui (Barcelona hub; the Anaco area, Mene Grande/Gulf) and Guárico (Las Mercedes) | low (state mapping) | V1, GK |
| STATE_MIRANDA | `building_livestock_ranch` | 3 (merge: 1 -> 4) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Llanos cattle (Apure, Barinas, Guárico, Cojedes), supplying the Caracas market | medium | GK |
| STATE_MIRANDA | `building_food_industry` | 2 (merge: 1 -> 3) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Caracas food industry: flour mills, dairies, sugar and coffee processing | low | GK |
| STATE_MIRANDA | `building_cement_plants` | 1 (merge: 1 -> 2) | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | C.A. Fábrica Nacional de Cementos, La Vega (Caracas), working since 1907 and expanding with the 1940s building boom | medium | V3, V4 |
| STATE_MIRANDA | `building_beverage_industries` | 1 (merge: 2 -> 3) | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Caracas breweries (Cervecería Nacional, Cervecería Polar at Antímano, 1941) and rum distilleries; beer folded in here (the building has liquor PMs only) | medium | GK |
| **total** | | **44** | | | **2,729,632** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_ZULIA | 240,000 | 168,000 | 156,000 | 65.0% | yes |
| STATE_MIRANDA | 350,000 | 245,000 | 239,000 | 68.3% | yes |
| STATE_BOLIVAR | 0 | 0 | 0 | - | yes (nothing added) |
| STATE_WEST_INDIES | 10,000 | 7,000 | 0 | - | yes (nothing added) |

Jobs per level from `building_values_cwp2.md`: oil rig 10,000, refinery 1,000, service sectors 10,000, banks 10,000, food industry 5,000, livestock ranch 6,000, cement 1,000, beverage 10,000. Spare workforce is the data pack's rounded figure (0.24 M, 0.35 M), so the shares are close to the limit by design; a recount on exact figures could take one `service_sectors` level off Miranda.

### Capped and resource buildings (all owners counted; pristine `map_data/state_regions/06_central_america.txt` and `common/history/buildings/07_south_america.txt`)

| state | building | cap | already there | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_ZULIA | `building_oil_rig` | 22 (discovered; 73 undiscovered) | 0 | 10 | 10 | yes |
| STATE_MIRANDA | `building_oil_rig` | 74 (discovered; 182 undiscovered) | 1 | 3 | 4 | yes |

### Arable land

| state | arable_land | levels already there (farms, plantations, ranches, logging) | adding | after | building in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_MIRANDA | 128 | 48 (coffee 32, logging 11, livestock 1, tobacco 1, sugar 1, cotton 1, maize 1) | 3 (livestock) | 51 | yes | yes |

No other capped or arable building is added.

### Technologies

All added buildings are unlocked by technologies in VNZ's 1946 list (`owner_techs_1946.json`): `oil_rig` industrial_revolution, `oil_refineries` petroleum_refining, `service_sectors` modern_urbanism, `banks` economic_science, `food_industry`, `beverage_industries`, `cement_plants` industrial_revolution; ranches need none.

## 5. Unverified facts and assumptions

**Assumed gap.** 16.6 M is the caller's figure for the gap after the construction cut (27 -> 1), not recomputed here. If the cut is not applied, the gap is 22.1 M and this proposal covers about 12% of it.

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- The national 1946 crude total. V1 gives "close to 1 million barrels per day" for 1945; V2 (via a search snippet of the 1947 Minerals Yearbook, page not opened) gives 304.6 M barrels for the western district and 35.2 M barrels treated by 8 refineries in 1946. The Maracaibo share of about 72% is for an earlier year (1941-44 review), not 1946.
- Oil industry employment in 1946 (believed to be in the tens of thousands, GK). Not found.
- The split of the eastern fields between the mod's STATE_MIRANDA and STATE_BOLIVAR: the Anaco and Guárico (Las Mercedes) fields are assumed to lie in Miranda (Barcelona hub). If they are in Bolívar, the three Miranda oil levels have no historical basis there and should be dropped (-124,614).
- Bank names and the Banco Central de Venezuela's founding year (1940), the brewery names and Polar's 1941 founding, the San Lorenzo refinery as Shell's (V1 confirms San Lorenzo began refining in 1917; the owner is GK). Banco de Maracaibo as a 1946 bank: GK.
- Cement: V3 confirms La Vega dates from 1907; V4 lists C.A. Cemento Carabobo (Valencia) and Cementos de Táchira (San Cristóbal) without dates, so no cement is proposed for Zulia. Whether La Vega's 1946 output justifies a second level is not checked.
- Food industry levels are sized as small, low-certainty additions; no 1946 factory census was found.

**Options to close more of the gap (not in the table, for the team):**
- If the construction cut is approved, STATE_BOLIVAR gains about 55,000-60,000 spare workers (12 levels at 5,000): room for 4 `oil_rig` levels at the Quiriquire, Jusepín and Oficina fields (cap 25 discovered, 1 there now): +166,152.
- Raising oil's value per worker (an oil PM or price question for the model) is the only lever proportionate to the gap; that belongs to the L2 calibration, not to history.

**Existing 1946 entries that look unhistorical (not changed here):** steelworks in all three mainland states (Venezuela's first integrated steel plant, SIDOR, came in the 1960s, GK); a `tank_factory` and a `hydroelectric_power_plant` in STATE_BOLIVAR (the Caroní dams came from 1959, GK); 20 `tool_manufactories` in Miranda; 32 `coffee_plantation` levels in Miranda while Venezuelan coffee was stagnant in the 1940s (GK). They already carry part of the model GDP.

**Mapping and building substitutions:**
- Lake Maracaibo was drilled from platforms in the lake; the rows use `building_oil_rig` because `building_oil_platform` has no cap in STATE_ZULIA.
- Owner: oil rigs and refineries are given to `financial district` as private buildings; historically they were foreign concessions (Creole, Shell, Gulf), which the mod's history format does not express here.

## Sources

- [V1] Wikipedia, "History of the Venezuelan oil industry" (third producer by 1940; close to 1 M b/d by 1945; 1943 Hydrocarbons Law, about 50-50 sharing; San Lorenzo refining from 1917; Oficina Formation discovered 1937): https://en.wikipedia.org/wiki/History_of_the_Venezuelan_oil_industry
- [V2] U.S. Bureau of Mines, Minerals Yearbook 1947, petroleum chapter, Venezuela (western district 304,551,185 barrels from Zulia and Falcón; operators Creole, Mene Grande, Shell; 35,160,905 barrels treated by 8 refineries in 1946), seen only through search-result excerpts: https://search.library.wisc.edu/digital/AOGWXY7NLI77KT8U/text/AMDBPFKC4NWJD68I
- [V3] "La fábrica de cementos de La Vega", Materiales de Construcción (CSIC), about 1950 (La Vega near Caracas, dating from 1907, F. L. Smidth plant): https://materconstrucc.revistas.csic.es/index.php/materconstrucc/article/download/3226/4018/13153
- [V4] U.S. Bureau of Mines, "The Mineral Industry of Venezuela" (cement companies: Fábrica Nacional de Cementos, La Vega; Cemento Carabobo, Valencia; Cementos de Táchira, San Cristóbal; year of the volume not seen): https://search.library.wisc.edu/digital/ABZGHCTAHGCYHK8P/text/AQXKCUG2RPGU2586
- GK: general historical knowledge, not checked against a source in this session.
