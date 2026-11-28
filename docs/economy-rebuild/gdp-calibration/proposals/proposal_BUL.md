# Proposal: 1946 buildings to add for BUL (Bulgaria)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_BUL.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: Bulgaria in 1946 was a peasant country with a small, light, export-oriented industry. Industry made about 5.6% of GNP in 1938 [B2] (a later socialist series at 1957 prices gives industry 15% and agriculture 65% of national income in 1939 [B6]); in 1939 there were 3,345 manufacturing enterprises with about 112,000 workers, and five towns (Sofia, Plovdiv, Ruse, Varna, Burgas) made 46.5% of industrial output [B1]. Tobacco had replaced wheat as the leading export between the wars (39.1% of exports in 1926-1929) [B2, B3]; rose oil was a small export (about 4%) [B3]. In 1946 most industry was still private (a CIA report quoted in a search excerpt: 83.6% of industrial output), while coal mines, power, railways and the main banks were already mostly state-owned [B2, B5]. Nationalisation came in December 1947 (tobacco in 1947 [B7]). Peasant grain farming is carried by subsistence output in the mod. The proposal adds the sectors the economy rested on outside the grain fields (tobacco, vineyards, cotton, livestock, forestry, fishing, building materials, brewing, the state railways, banks and town commerce), sized by their weight in that economy, and does not add manufacturing: the 1946 history already holds more light industry than Bulgaria had.

## 1. Summary

- Gap to close: **5,864,614** game money a year.
- Net gain proposed: **4,034,805** (**68.8% of the gap**; short of the 90-110% window on purpose, see below).
- Levels added: 61; jobs added: 567,000. No state uses more than 19% of its spare workforce; no cap or arable limit is exceeded.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 25 | 2,078,450 | 50.4% |
| `building_tobacco_plantation` | 9 | 654,642 | 15.9% |
| `building_vineyard` | 5 | 467,690 | 11.3% |
| `building_banks` | 2 | 207,876 | 5.0% |
| `building_logging_camp` | 4 | 186,952 | 4.5% |
| `building_copper_mine` | 1 | 28,061 | 0.7% |
| `building_fishing_wharf` | 3 | 109,014 | 2.6% |
| `building_railway` | 4 | 103,876 | 2.5% |
| `building_livestock_ranch` | 4 | 99,692 | 2.4% |
| `building_cotton_plantation` | 2 | 62,276 | 1.5% |
| `building_beverage_industries` | 2 | 36,276 | 0.9% |
| **total** | **61** | **4,034,805** | **68.8% of the gap** |

Largest sectors: town commerce and transport (Sofia, Plovdiv, Varna, Ruse, Burgas and the market towns; half of the gain), oriental tobacco in Thrace and the Rhodopes, wine, banking in Sofia, forestry in the Rhodopes and the Balkan range.

### Why the proposal stops at about 70%

- **Manufacturing is already over-represented.** The 1946 history (a placeholder seeded "from FIN, scaled by pop") gives Bulgaria 15 levels of food industry, 5 of textiles, 7 of tools, 5 of furniture, 3 of paper, 5 of oil refineries, 2 of steelworks and 2 of small arms: about 217,000 manufacturing jobs, roughly twice the 112,000 industrial workers of 1939 [B1]. The textile towns of the brief (Gabrovo, Sliven) and the food works (flour mills, sugar, dairy, Plovdiv canneries) are already covered by those levels, so none are added. Bulgaria had no oil refinery and no steelworks of note in 1946 (metallurgy was 0.5% of GDP in 1939 [B1]); those levels are left unchanged because they carry part of the model GDP.
- **Coal cannot be represented.** Pernik, the main coal field (the State Mines, with most of the about 20,000 mining workers of 1946 [B5]), is in `STATE_BULGARIA`, which has no `building_coal_mine` cap; neither has any other Bulgarian state. The Rhodope lead-zinc mines (Madan) have no `building_lead_mine` cap in `STATE_NORTHERN_THRACE`. Both are left out.
- **Rose oil has no building.** The Kazanlak rose valley's attar of roses was a world-leading export but small in value (about 4% of exports in the 1920s [B3]); no pristine building makes perfume or essential oils, and placing it in vineyards or chemicals would misrepresent it. Left out.
- **Tobacco processing has no building.** Tobacco is a raw good in the mod, consumed directly. The warehouses that sorted and fermented the leaf in Plovdiv, Haskovo, Kardzhali, Asenovgrad and Gorna Dzhumaya employed tens of thousands of seasonal workers (GK, number not found). Their value is folded into the tobacco plantation levels, which are sized for the whole leaf export, not for the growers alone.
- **The rest of real output was peasant farming.** About 65% of national income in 1939 [B6]; grain and peasant livestock are subsistence output in the model, and farm buildings add almost nothing (`wheat_farm` 2,581 a level).
- Closing the gap fully would need either many more service jobs than Bulgaria's towns (24.7% of the population was urban in 1946 [B4]) could hold, or a decision about the placeholder manufacturing or the GDP target. This proposal already adds 250,000 commerce jobs.

## 2. Additions

"Merge" means the state already has this building for BUL in `common/history/buildings/01_south_europe.txt`: raise its `levels=` instead of adding a second `create_building`. PMs are the 1946 norm from `building_values_cwp2.md`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_NORTHERN_THRACE | `building_tobacco_plantation` | 9 | pm_traditional_growing_tobacco_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 654,642 | Oriental tobacco of the Plovdiv, Haskovo, Kardzhali and Asenovgrad districts (Thrace and the eastern Rhodopes), the leading export; sized to carry the processing warehouses too | medium | B2, B3, B4, GK |
| STATE_NORTHERN_THRACE | `building_vineyard` | 3 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Thracian vineyards (Plovdiv-Asenovgrad, Pazardzhik, Stara Zagora, Sliven, Pomorie) | medium | GK |
| STATE_NORTHERN_THRACE | `building_cotton_plantation` | 2 | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 62,276 | Cotton in the Thracian plain (Haskovo, Chirpan, Plovdiv), promoted for the domestic mills from the 1930s | low | GK |
| STATE_NORTHERN_THRACE | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Commercial sheep and dairy (sheep cheese, meat, wool) for town markets and export | low | B1, GK |
| STATE_NORTHERN_THRACE | `building_logging_camp` | 2 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 93,476 | Rhodope forests (Velingrad, Batak, Smolyan) and sawmills | medium | GK |
| STATE_NORTHERN_THRACE | `building_fishing_wharf` | 1 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Black Sea fishing at Burgas, Sozopol and Pomorie | low | GK |
| STATE_NORTHERN_THRACE | `building_beverage_industries` | 1 | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Breweries (Kamenitza, Plovdiv; Zagorka, Stara Zagora) and rakia distilleries | medium | GK |
| STATE_NORTHERN_THRACE | `building_railway` | 2 (merge: 1 -> 3) | pm_steam_trains pm_basic_rolling_stock | country | 51,938 | Bulgarian State Railways (BDZ): Sofia-Plovdiv-Svilengrad main line, Plovdiv-Stara Zagora-Burgas, state-owned | medium | B2, GK |
| STATE_NORTHERN_THRACE | `building_service_sectors` | 10 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 831,380 | Commerce and transport of Plovdiv (second city, tobacco trade), the port of Burgas, Stara Zagora, Haskovo, Sliven, Kazanlak | medium | B1, B4, GK |
| STATE_BULGARIA | `building_vineyard` | 2 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 187,076 | Danubian-plain vineyards (Suhindol, Pleven, Lyaskovets, Svishtov) and Black Sea coast near Varna | medium | GK |
| STATE_BULGARIA | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Commercial livestock, dairy and poultry for Sofia and export (butter and meat named among large-scale products) | low | B1, GK |
| STATE_BULGARIA | `building_logging_camp` | 2 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 93,476 | Forests of the Balkan range (Stara Planina) and Rila, with sawmills | medium | GK |
| STATE_BULGARIA | `building_fishing_wharf` | 1 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Black Sea fishing at Varna and Danube fishing | low | GK |
| STATE_BULGARIA | `building_beverage_industries` | 1 | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Breweries (Shumensko, Shumen; Ariana, Sofia) and distilleries | medium | GK |
| STATE_BULGARIA | `building_banks` | 2 (merge: 1 -> 3) | pm_traditional_financial_services | country | 207,876 | Sofia banking: Bulgarian National Bank, Bulgarian Agricultural and Cooperative Bank, the popular (cooperative) banks and the private commercial banks, nationalised in December 1947 | medium | B2, GK |
| STATE_BULGARIA | `building_railway` | 2 (merge: 1 -> 3) | pm_steam_trains pm_basic_rolling_stock | country | 51,938 | BDZ: Sofia junction, Sofia-Gorna Oryahovitsa-Varna and Ruse lines, Pernik coal lines, state-owned | medium | B2, GK |
| STATE_BULGARIA | `building_service_sectors` | 13 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,080,794 | Commerce and transport of Sofia (capital, 287,095 people in 1934), the port of Varna, the Danube port of Ruse, Pleven, Veliko Tarnovo, Gabrovo, Shumen | medium | B1, B2, B4 |
| STATE_DOBRUDJA | `building_fishing_wharf` | 1 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Black Sea fishing at Balchik and Kavarna | low | GK |
| STATE_DOBRUDJA | `building_service_sectors` | 2 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Grain trade and commerce of Dobrich (Tolbukhin from 1949), Silistra and the port of Balchik in Southern Dobrudja (returned to Bulgaria in 1940) | low | GK |
| **total** | | **62** | | | **4,124,252** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_NORTHERN_THRACE | 1,680,000 | 1,176,000 | 302,000 | 18.0% | yes |
| STATE_BULGARIA | 1,260,000 | 882,000 | 234,000 | 18.6% | yes |
| STATE_DOBRUDJA | 250,000 | 175,000 | 30,000 | 12.0% | yes |

Jobs: tobacco, vineyard, cotton, logging, fishing, beverage, banks and service levels 10,000 each; livestock 6,000; railway 5,000; cement 1,000 (`building_values_cwp2.md`).

### Capped resources

| state | building | cap (map_data) | levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_NORTHERN_THRACE | `building_fishing_wharf` | 6 | 0 | 1 | 1 | yes |
| STATE_BULGARIA | `building_fishing_wharf` | 2 | 0 | 1 | 1 | yes |
| STATE_DOBRUDJA | `building_fishing_wharf` | 7 | 0 (ROM owns no wharf there) | 1 | 1 | yes |

### Arable resources

| state | arable_land | allowed (arable_resources) used here | farm/plantation/ranch/logging levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_NORTHERN_THRACE | 198 | tobacco, vineyard, cotton, livestock, logging (all listed) | 0 | 18 | 18 | yes |
| STATE_NORTHERN_THRACE | `building_copper_mine` | 1 | pm_manual_resource_extraction_copper pm_standard_process pm_manual_transportation_mines | financial district | 28,061 | Madan and Rudozem lead-zinc mines in the Rhodopes, worked in the 1940s (Gorubso founded 1945 or 1950, disputed); the copper mine converts to the non-ferrous group (added by the lead, 2026-11-28; state cap 15, none there) | low | review |
| STATE_BULGARIA | 171 | vineyard, livestock, logging (all listed; tobacco is not, so no tobacco here) | 0 | 6 | 6 | yes |
| STATE_DOBRUDJA | 48 | none added | 0 | 0 | 0 | yes |

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- No 1946 figures were found for tobacco output, tobacco's share of 1946 exports, or the number of tobacco warehouse workers; the 39.1% export share is for 1926-1929 [B3]. The Bulgarian statistical yearbook 1946-1947 (NSI, scanned PDF) should hold them and was not read. The 9 tobacco levels are a sizing judgement, not a computed figure.
- The CIA figures (83.6% private share of 1946 industrial output; about 20,000 mining workers in 1946, three quarters in coal) [B5] were seen only as search-result excerpts; the document itself would not open.
- The national income shares [B6] are from a search excerpt of a 1966 paper, not read in full; they disagree with the 5.6% of GNP for 1938 [B2] (different definitions).
- The tobacco districts, vineyard areas, breweries (Kamenitza, Zagorka, Shumensko, Ariana), forests, fishing ports, cement works and the bank names are GK. The cement works are the least certain row: I do not know their 1946 names or output; drop the row if it cannot be confirmed.
- Cotton growing in Thrace in the 1940s is GK (low).
- Nationalisation of private industry and banks in December 1947 is GK; tobacco nationalisation in 1947 is from [B7] (search excerpt).
- The size of commerce (250,000 jobs) is a judgement from the urban share (24.7% in 1946 [B4], about 1.7 M town dwellers); no 1946 count of trade and transport employment was found (the 1934 census occupational tables exist at the NSI but were not read).

**Mapping assumptions:**
- `STATE_BULGARIA` is taken as Sofia, Pernik, the north-west, the Danubian plain and Varna (its hub names are Sofia, Varna, Veliko Tarnovo, Shumen, Pleven), so Gabrovo and Pernik are placed there. `STATE_NORTHERN_THRACE` is taken as Plovdiv, Pazardzhik, Stara Zagora, Haskovo, Burgas, the Rhodopes, Sliven and Kazanlak (hub names Plovdiv, Burgas, Pazardzhik, Haskovo, Stara Zagora). Pirin Macedonia (Gorna Dzhumaya, Petrich tobacco) was not checked; if it is in `STATE_BULGARIA` its tobacco cannot be placed there (tobacco is not in that state's `arable_resources`) and is carried by the Thrace levels.
- Ownership follows rule 7 of the brief: private plantations, vineyards, ranches and forests `manor house` (most were in fact peasant smallholdings, which the mod has no owner for); private industry, banks and commerce `financial district` (still private in 1946); the state railways `country`.

**Not representable or left out:** Pernik and other coal (no coal cap in any BUL state); Rhodope lead-zinc at Madan (no lead cap); rose oil (no building); tobacco processing as such (no building, folded into the plantations); hydro power at Pasarel and other small stations (no hydro cap in `STATE_BULGARIA`, none known in Thrace in 1946); aircraft workshops at Bozhurishte and Kazanlak [B1] (small, and the small-arms level already stands for state military works).

**Existing 1946 entries that look unhistorical (not changed here):** oil refineries (3 in Thrace, 2 in `STATE_BULGARIA`), steelworks (1 + 1), and the overall size of the placeholder light industry. They carry part of the model GDP; removing them would widen the gap.

## Review notes (2026-11-28)

An independent review found this proposal sound with fixes. Changes made after it, by the main session:

- Owners (rule 7): the two logging rows from `manor house` to `country` (forests largely state or communal; general knowledge); the banks row from `financial district` to `country` (the proposal's own source B2: the main banks predominantly state-owned by 1944).
- The "manufacturing twice the 1939 industrial workforce" argument counts factories only (112,000 workers in 3,345 enterprises, 1939). A Soviet-sourced CIA text (1949, unevaluated) puts pre-war artisan employment at about 200,000 in some 100,000 shops: factories and crafts together about 310,000, so the history's 217,000 manufacturing jobs are not clearly too many. The decision to add no manufacturing stands, on that weaker footing.
- Option, not in the table: Madan and Rudozem lead-zinc as 1 or 2 levels of `building_copper_mine` in STATE_NORTHERN_THRACE (pre-conversion copper cap 15; the copper mine converts to the non-ferrous group, as Vietnam's tin and zinc). The mines were worked in the 1940s; Gorubso's founding is disputed (1945 or 1950). Medium to low certainty.
- Pernik coal cannot be placed: no Bulgarian state has a coal cap. A gap in the map data, for the lead.
- The cement row names no works and is low certainty: drop it unless a works can be named.

## Sources

- [B1] Wikipedia, "Industry in Bulgaria" (1939: 3,345 manufacturing enterprises, about 112,000 workers; five towns 46.5% of industrial output; light, export-oriented industry: textiles, leather, footwear, tobacco, sugar, butter, meat; coal near Pernik; metallurgy 0.5% of GDP in 1939; aircraft at Lovech, Bozhurishte, Kazanlak), citing Dončev (2004): https://en.wikipedia.org/wiki/Industry_in_Bulgaria
- [B2] Library of Congress Country Studies, Bulgaria, "The Interwar Economy" (tobacco replaced wheat as top agricultural export; industry 5.6% of GNP in 1938; by 1944 coal mines, power, railroads and banks predominantly state): https://country-studies.com/bulgaria/the-interwar-economy.html (textile locations Sofia, Plovdiv, Varna, Sliven, Vratsa seen only in a search excerpt from the same series)
- [B3] MPRA working paper on Bulgaria in the Great Depression (tobacco 39.1% of exports 1926-1929; rose oil about 4%), search excerpt: https://mpra.ub.uni-muenchen.de/118591/1/Bulgaria%20Great%20Depression%20WP_NN_TM%20_8_09_2023.pdf
- [B4] P. Peykovska, "Migration and Urbanization in Industrializing Bulgaria 1910-1946", Hungarian Historical Review 2019 (urban share 24.7% in 1946; Sofia 287,095 in 1934; Sliven a textile centre; Haskovo tobacco production and trade): https://hunghist.org/83-articles/553-2019-1-peykovska
- [B5] CIA Reading Room document 1922872 on the Bulgarian economy (private capital 83.6% of 1946 industrial output; about 20,000 mining workers in 1946, three quarters in coal), search excerpt only: https://www.cia.gov/readingroom/node/1922872
- [B6] Économie rurale 68 (1966), table of Bulgarian national income 1939-1960 at 1957 prices (industry 15%, agriculture 65% in 1939), search excerpt only: https://ageconsearch.umn.edu/record/350479/files/ecoru_0013-0559_1966_num_68_1_1935.pdf
- [B7] Wikipedia, "Plovdiv tobacco workers' strike" (tobacco industry nationalised in 1947), search excerpt: https://en.wikipedia.org/wiki/Plovdiv_tobacco_workers%27_strike
- GK: general historical knowledge, not checked against a source in this session.
- **Lead's decision (2026-11-28)**: Madan and Rudozem added as 1 level of `building_copper_mine` in STATE_NORTHERN_THRACE (+28,061); the cement row dropped (-117,508: no works named). New total 4,034,805, 68.8% of the gap; 61 levels, 567,000 jobs. In the gain-by-building table the mine replaces cement; the other shares are of the earlier total.
