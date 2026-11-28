# Proposal: 1946 building additions for BUG (Uganda Protectorate)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_BUG.md` and `building_values_cwp2.md`.

BUG is the mod's "Buganda", but it holds the whole state region `STATE_UGANDA` (all 40 provinces, `common/history/states/00_states.txt`), a British puppet in `common/history/diplomacy/00_subject_relationships.txt`, with 4.79 M pops: that is the **Uganda Protectorate** (Buganda, Busoga, the Eastern and Northern Provinces, Bunyoro, Toro, Ankole, Kigezi), not the kingdom of Buganda alone. The mod's population is close to the real one (the 1948 census counted about 4.96 M; Saben's 1947 estimate was 4.08 M [U1]).

Method in one paragraph: Uganda in 1946 was a peasant export economy. Domestic exports were £9.66 M, of which cotton (lint and seed) 59.4%, coffee 18.6%, tobacco 8.1%, hides and skins 2.9%, sugar 2.1%, timber 1.1% and tea 0.9% [U1, table 12]. Cotton and coffee were grown by African smallholders, ginned and cured in Asian- and European-owned ginneries and curing works, and traded through Kampala and Jinja by Asian merchants and the Cotton Exporters Group; sugar came from two Asian-owned estates (Lugazi, Kakira), tea from four estate factories [U1]. The mod has these crops only as plantations, so peasant cotton and coffee are represented by `building_cotton_plantation` and `building_coffee_plantation` levels (ginning and curing folded into them, as their value is in the export price), sized by export weight; the processing works, banks, the railway and the trade of Kampala and Jinja take the rest. Copper (Kilembe) and the Owen Falls dam are not 1946 and are left out.

## 1. Summary

- Gap to close: **1,257,878** game money a year (data pack).
- Proposed net gain: **1,300,462** (103.4% of the gap, inside the 90-110% band).
- Levels added: 28 (all in `STATE_UGANDA`); jobs added: 261,000 (14.3% of the state's spare workforce).
- Gain by building type (largest first):

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_cotton_plantation` | 15 | 467,070 | 35.9% |
| `building_coffee_plantation` | 3 | 280,614 | 21.6% |
| `building_service_sectors` | 2 | 166,276 | 12.8% |
| `building_banks` | 1 | 103,938 | 8.0% |
| `building_tobacco_plantation` | 1 | 72,738 | 5.6% |
| `building_food_industry` | 2 | 60,258 | 4.6% |
| `building_sugar_plantation` | 1 | 51,938 | 4.0% |
| `building_logging_camp` | 1 | 46,738 | 3.6% |
| `building_railway` | 1 | 25,969 | 2.0% |
| `building_livestock_ranch` | 1 | 24,923 | 1.9% |

- Largest sectors: cotton (59% of 1946 exports), coffee (19%), then the trade of Kampala and Jinja and the banks (together about 21% of the gain), tobacco (Bunyoro leaf; cigarette works at Jinja and Kampala).
- Commerce (`building_service_sectors`) carries 12.8% of the gain; without it the historical sectors reach 90.2% of the gap.
- Cotton is weighted below its export share: one cotton level gives a third of the net gain of a coffee level, so 16 cotton levels against 4 coffee levels in total (value added about 1.7 : 1) already stands for an export ratio of 3.2 : 1; more cotton levels would push the jobs far above any plantation-labour reading of the crop.
- Not represented: **copper** (Kilembe: Kilembe Mines Ltd formed 1950, production from 1956 [U4]; the state's copper cap stays empty); **tin and wolfram** in Ankole (Mwirasandu worked since 1927 [U5], 0.8% of 1946 exports [U1]: no tin building and no cap); **the Owen Falls dam** at Jinja (begun 1948, not 1946); **Lake Victoria fisheries** (0.5% of exports [U1]; `STATE_UGANDA` has no `building_fishing_wharf` cap); **cigarette factories** (British American Tobacco at Jinja, East African Tobacco Co. at Kampala [U1]: no tobacco-manufacturing building; their weight is left in the tobacco row); chillies, sisal, rubber, ivory and gold (each 1% of exports or less).

## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_UGANDA | `building_cotton_plantation` | 15 (merge: 1 -> 16) | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 467,070 | African smallholder cotton of Buganda, Busoga, Teso, Lango and Bukedi, ginned in about 190 mostly Asian-owned ginneries (192 in 1929; 194 in 1951, 171 of them Asian-owned): 1946 exports 219,195 bales of 400 lb, the 1946/47 crop 228,000 bales; cotton 59.4% of 1946 exports (£5.73 M) and on average 70% of export value over 1937-46 | high (activity) / medium (size) | U1, U2, U3 |
| STATE_UGANDA | `building_coffee_plantation` | 3 (merge: 1 -> 4) | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Native robusta of Buganda and Busoga (12,587 t in 1946/47), Bugishu arabica on Mt Elgon (about 2,600 t), non-African robusta estates (1,354 t); total crop 31,057 t in 1945/46 and 17,487 t in 1946/47; seven licensed curing mills at Kampala, Masaka, Port Bell, Lugazi and Lukumbi; coffee 18.6% of 1946 exports (£1.80 M) and rising | high (activity) / medium (size) | U1 |
| STATE_UGANDA | `building_tobacco_plantation` | 1 (merge: 1 -> 2) | pm_traditional_growing_tobacco_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 72,738 | Fire-cured leaf of Bunyoro (2.10 M lb bought in 1945/46, 1.69 M lb in 1946/47) and West Nile; tobacco 8.1% of 1946 exports (£0.79 M), also feeding the cigarette works at Jinja (BAT) and Kampala (East African Tobacco Co.) | high (activity) / medium (size) | U1 |
| STATE_UGANDA | `building_sugar_plantation` | 1 (merge: 1 -> 2) | pm_traditional_growing_sugar_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 51,938 | Lugazi (Mehta, 1924; about 22,000 t of refined sugar a year) and Kakira (Madhvani; about 30,000 t): "not less than 20,000 labourers" on the two estates, i.e. two levels in all; most of the sugar went to Kenya and is not in the export figures | high | U1 |
| STATE_UGANDA | `building_livestock_ranch` | 1 (merge: 1 -> 2) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Hides and skins, 2.9% of 1946 exports (£0.28 M, more than double 1945); cattle of Ankole, Teso, Karamoja | high (activity) / medium (size) | U1 |
| STATE_UGANDA | `building_logging_camp` | 1 (merge: 1 -> 2) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 46,738 | Timber exports £104,000 in 1946 (from £12,500 in 1945), plus the wartime timber traffic railed to Kenya that the export figures do not count; Budongo and Mabira forests | medium | U1, GK |
| STATE_UGANDA | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Coffee curing mills (A. Baumann & Co., Jamal Ramji, Uganda Coffee Curing Co.), cotton-seed oil mills (Uganda Cotton & Oil Mills Ltd), jaggery works and small soap works | medium | U1 |
| STATE_UGANDA | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Branches of Barclays Bank (D.C. & O.), the Standard Bank of South Africa and the National Bank of India (Entebbe office), financing the cotton and coffee seasons | medium | U1 |
| STATE_UGANDA | `building_service_sectors` | 2 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Kampala and Jinja commerce: about 27,000 Indians, mostly traders, and the up-country dukas through which some £2.8 M a season reached cotton growers; the Cotton Exporters Group (1943) at Kampala and Jinja; lake steamers (1,385 miles) and motor transport | high (activity) / medium (size) | U1 |
| STATE_UGANDA | `building_railway` | 1 | pm_steam_trains pm_basic_rolling_stock | country | 25,969 | Kenya and Uganda Railways and Harbours: 343 miles of metre gauge in Uganda (Tororo-Soroti, Jinja-Kampala over the Ripon Falls bridge, 1931); 350,203 t loaded outwards at Uganda stations in 1946 | high | U1, U6 |
| **total** | | **28** | | | **1,300,462** | | | |

## 4. Checks

### Workforce (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_UGANDA | 1,830,000 | 1,281,000 | 261,000 | 14.3% | yes |

Jobs: cotton 150,000, coffee 30,000, tobacco 10,000, sugar 10,000, ranch 6,000, logging 10,000, food 10,000, banks 10,000, services 20,000, railway 5,000.

### Arable land and arable resources

BUG is the only owner in `STATE_UGANDA` (one `region_state` in `common/history/buildings/04_subsaharan_africa.txt`).

| state | arable_land | levels already there (all owners) | levels added | total | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_UGANDA | 321 | 9 (coffee 1, livestock 1, millet 1, banana 1, tobacco 1, cotton 1, tea 1, logging 1, sugar 1) | 22 (cotton 15, coffee 3, tobacco 1, sugar 1, livestock 1, logging 1) | 31 | yes (cotton, coffee, tobacco, sugar, livestock, logging all listed) | yes |

### Capped resources (`capped_resources`)

None added. The state's caps are `building_copper_mine` 18 and `building_solar_farm` 55; both stay at 0 (copper is not mined until 1956).

## 5. Unverified facts and assumptions

- **Main source is one directory.** Most figures come from the OCR text of Saben's Commercial Directory and Handbook of Uganda 1947/48 [U1], which compiles official trade returns; OCR errors are possible. One is visible: the grower payment for 1946/47 reads "£23 million" in the OCR, but 300 M lb of seed cotton at 19 cents a lb is 57 M shillings, about £2.85 M, so "£2¾ million" is assumed. The 1946 export percentages (cotton 59.4%, coffee 18.6%, tobacco 8.1%) were read from the OCR table and agree with the £ values in the same table.
- **Ginnery count for 1946** not found: 192 in 1929 [U1] and 194 in 1951 (22 European, 171 Asian, 1 African) [U3, read from a search summary of the Hansard answer, page not opened]. "About 190" is the inference.
- **Proxies.** Peasant cotton and coffee are represented by plantation buildings owned by `building_manor_house`, the mod's convention, though in Uganda the growers were smallholders and the processors Asian and European firms. Ginning has no building of its own and is folded into the cotton levels; coffee curing is split between the coffee levels and `building_food_industry`.
- **Sizes are set by the GDP gap and the export weights**, not by tonnage per level. The cotton row is weighted down (see summary). The sugar row is sized by labour (20,000 labourers [U1] = 2 levels of 10,000 jobs), not by output.
- **Tobacco exports** (£0.79 M) may include some manufactured cigarettes sent to Kenya; the table does not say.
- **Timber**: the Budongo and Mabira forest names are general knowledge (GK), not checked in this session.
- **Railway owner** `country`: the line belonged to the Kenya and Uganda Railways and Harbours, a joint government administration (East African Railways and Harbours from 1948 [GK]); it is given to BUG as a state enterprise.
- **Banks**: the three banks appear in Saben's advertiser index and text [U1]; the location of their branches (Kampala, Jinja) is assumed, only the National Bank of India's Entebbe office is stated.
- **Existing 1946 entries** in the state (one level each of nine farm types and a `trade_center`) are left as they are. The existing culture mix (`hutu`, `chewa`) looks like a placeholder for Ganda and other Ugandan peoples; not in the scope of this proposal.
- **Owen Falls**: construction began in 1948 (brief; GK), so no `building_hydroelectric_power_plant` is proposed.

## Review notes (2026-11-28)

An independent review found this proposal sound. Changes made after it, by the main session:

- No changes.

## Sources

- [U1] Saben's Commercial Directory and Handbook of Uganda 1947/48 (1st issue), Kampala: chapters "Uganda Cotton", "Coffee", "Sugar", "Tea", "Tobacco", statistical tables 9, 10 and 12 (principal exports 1935-46 in tons and £; railway freight), population and wages; OCR text at https://archive.org/stream/sabens-directory-uganda-1947/SabensDirectoryUganda1947_djvu.txt
- [U2] Hansard, written answers, 11 February 1948, "Cotton exports and production" (Uganda exports 264,454 bales in 1945, 219,195 in 1946, 250,393 in 11 months of 1947; pre-war average about 300,000 bales): https://api.parliament.uk/historic-hansard/written_answers/1948/feb/11/cotton-exports-and-production
- [U3] Hansard, written answers, 14 March 1951, "Uganda cotton ginneries" (194 ginneries; 22 European, 171 Asian, 1 African; seen in a search summary only): https://api.parliament.uk/historic-hansard/written_answers/1951/mar/14/uganda-cotton-ginneries
- [U4] Wikipedia, "Kilembe Mines" (Kilembe Mines Ltd formed July 1950; production from 1956): https://en.wikipedia.org/wiki/Kilembe_Mines
- [U5] Daily Monitor, "Billions lost as colonialists ferry minerals out of Uganda" (Mwirasandu tin from 1927, Ankole tin mines): https://www.monitor.co.ug/uganda/magazines/people-power/billions-lost-as-colonialists-ferry-minerals-out-of-uganda-1598858
- [U6] Kawa, "Economic and social progress made in Uganda (1900-1945)" (railway dates: Tororo-Soroti 1921, Jinja-Kampala 1931; Lugazi 1924, Kakira 1929/30): https://kawa.ac.ug/eastafricanhistory/economic_and_social_progress_made_in_uganda_19001945.html
- GK: general historical knowledge, not checked against a source in this session.
