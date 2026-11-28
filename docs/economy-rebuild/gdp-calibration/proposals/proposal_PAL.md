# Proposal: 1946 buildings to add for PAL (Mandatory Palestine)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_PAL.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

What PAL is: the tag has no name in the mod's localization, so it was confirmed from the history. `common/history/countries/PAL - Palestine.txt` gives it colonial laws (`effect_starting_laws_1946_colonial_plantation`); `common/history/diplomacy/00_subject_relationships.txt` makes it a British protectorate; `common/history/characters/pal - palestine.txt` gives it Alan Cunningham (High Commissioner 1945-48), Chaim Weizmann, David Ben-Gurion and Amin al-Husseini; it owns the whole of `STATE_PALESTINE` with Arab and Jewish homelands. PAL is therefore the British Mandate of Palestine of 1946, before partition.

Method in one paragraph: Palestine in 1946 had two economies side by side. The Jewish economy was mostly urban (about 76% of Jews lived in towns in 1942) with fast-growing industry around Tel Aviv and Haifa Bay; the Arab economy was mostly rural (about 68% of Arabs in villages) with citrus, olives and grain [P1]. In the 1939 census of industry, concessions (the Palestine Electric Corporation, the Jerusalem Electric Corporation, Palestine Potash and three smaller ones) had 13.8% of industrial employment but 53% of the capital, Jewish firms 65% of employment and Arab firms 21% [P2]; the Haifa refinery (1939) was outside the census [P1, P2]. The war brought military orders: Jewish industry with about 20,000 workers produced about $40 M of war orders in 1942 [P3], and diamond polishing grew to be the second largest in the world after Holland's [P4]. Citrus, the main pre-war export (15 M cases in 1938-39), collapsed when shipping stopped and was recovering slowly [P5]. The existing 1946 history already has a broad industrial base (textiles 9, tools 3, steel, chemicals, paper, furniture, refinery, shipyard). The proposal adds the named works it lacks (Nesher cement, Phoenicia glass, the power stations, Potash, the refinery's real size), banking and commerce in the four towns, fruit and wine, and stops where the workforce rule binds.

## 1. Summary

- Gap to close: **1,567,413** game money a year.
- Net gain proposed: **1,441,526** (**92.0% of the gap**; window 90-110%).
- Levels added: 21; jobs added: 154,000 (67.0% of the spare workforce of 230,000; the rule's limit is 161,000).

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 6 | 498,828 | 34.6% |
| `building_banks` | 4 | 415,752 | 28.8% |
| `building_banana_plantation` | 2 | 103,876 | 7.2% |
| `building_glassworks` | 1 | 93,569 | 6.5% |
| `building_vineyard` | 1 | 93,538 | 6.5% |
| `building_combustion_plant` | 1 | 62,369 | 4.3% |
| `building_food_industry` | 2 | 60,258 | 4.2% |
| `building_cement_plants` | 1 | 58,754 | 4.1% |
| `building_oil_refineries` | 2 | 29,108 | 2.0% |
| `building_chemical_plants` | 1 | 25,474 | 1.8% |
| **total** | **21** | **1,441,526** | **92.0% of the gap** |

Largest sectors: commerce in Jerusalem, Tel Aviv and Jaffa (separate municipalities until 1950), Haifa and the Arab towns (35%), banking (29%), citrus (`banana_plantation` is the mod's fruit building), then the Haifa Bay works (Phoenicia glass, Nesher cement, the refinery), the wine cellars, the Palestine Electric Corporation's thermal stations, food processing and the Dead Sea potash works.

Commerce and banking carry 63% of the proposal. That is high for a country with Palestine's industry, but the industry the record names is already largely in the 1946 history, and the remaining named works are small in jobs (cement, glass, refinery, potash). The workforce rule then limits what can be added: 154,000 of the 161,000 allowed jobs are used.

Not representable: **diamond polishing** (Netanya, Tel Aviv, Jerusalem; exports of £5.5 M in 1946 [P4]; the mod has no gem-cutting building), the British garrison's and government's spending (income, not a building), the Kirkuk-Haifa pipeline terminal (no building), and the Dead Sea's bromine and magnesium beyond the one chemical level.

## 2. Additions

"Merge" means `STATE_PALESTINE` already has this building for PAL in `common/history/buildings/08_middle_east.txt`: raise its `levels=` instead of adding a second `create_building`. PMs are the 1946 norm from `building_values_cwp2.md`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_PALESTINE | `building_service_sectors` | 6 (merge: 2 -> 8) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 498,828 | Commerce and transport of Tel Aviv and Jaffa (separate municipalities until 1950), Haifa (port, railway and pipeline terminus), Jerusalem (administration, pilgrimage) and the Arab market towns (Nablus, Hebron, Gaza); a mostly urban Jewish population | medium | P1, GK |
| STATE_PALESTINE | `building_banks` | 4 (merge: 2 -> 6) | pm_traditional_financial_services | financial district | 415,752 | Anglo-Palestine Bank (the Jewish Agency's bank), Barclays (Dominion, Colonial and Overseas), the Ottoman Bank, the Arab Bank (Jerusalem, 1930) and about thirty local Jewish banks and credit co-operatives | medium | P6, P7 |
| STATE_PALESTINE | `building_banana_plantation` | 2 (merge: 2 -> 4) | pm_traditional_growing_banana_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 103,876 | Citrus groves of the coastal plain, Arab and Jewish owned (around Jaffa, Lydda, Ramla and Gaza; Petah Tikva, Rehovot; district list general knowledge, review 2026-11-28); 15 M cases exported in 1938-39, cut to a fraction by the war, recovering from 1944 | high (activity) / low (size) | P5 |
| STATE_PALESTINE | `building_glassworks` | 1 | pm_pre_war_glassworking pm_no_automation | financial district | 93,569 | Phoenicia glass works, Haifa Bay (1934, window glass), the first in the region | high | P8 |
| STATE_PALESTINE | `building_vineyard` | 1 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Vineyards and wine cellars of Rishon LeZion and Zikhron Ya'akov (Carmel), and the Latrun and Cremisan monastery cellars | medium | GK |
| STATE_PALESTINE | `building_combustion_plant` | 1 | pm_coal_fired_plant | financial district | 62,369 | Palestine Electric Corporation's thermal stations: Reading station in Tel Aviv (1938) and the Haifa station; the Naharayim hydro station is already in the history | high | P9 |
| STATE_PALESTINE | `building_food_industry` | 2 (merge: 2 -> 4) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Flour mills, citrus packing and juice, olive-oil and soap works (Nablus soap, Shemen in Haifa), dairies; much of the wartime war orders were food | medium | P3, GK |
| STATE_PALESTINE | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Nesher Portland cement works near Haifa (syndicate formed 1923; expected to exceed 40,000 tons a month in 1934, able to meet all of Palestine's needs) | high | P10 |
| STATE_PALESTINE | `building_oil_refineries` | 2 (merge: 1 -> 3) | pm_thermal_distillates pm_no_refinery_process_controls pm_no_hydrogen_processing pm_no_automation | financial district | 29,108 | Haifa refinery (Consolidated Refineries, began operations 1939) at the end of the Kirkuk-Haifa pipeline, a main fuel source of the British forces in the Middle East | high (works) / medium (size) | P1, P11 |
| STATE_PALESTINE | `building_chemical_plants` | 1 (merge: 1 -> 2) | pm_pre_war_chemicals pm_no_automation | financial district | 25,474 | Palestine Potash Company: Kallia (north Dead Sea, 1930-31) and Sodom (1934-37) evaporation works; potash, bromine and magnesium; 63,527 tons exported in 1939 | high | P11, P12 |
| **total** | | **21** | | | **1,441,526** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_PALESTINE | 230,000 | 161,000 | 154,000 | 67.0% | yes |

Jobs: services, banks, plantation, vineyard 10,000 a level; glassworks, power plant, food 5,000; cement, refinery, chemicals 1,000. The data pack rounds the spare workforce to 0.23 M; if the exact figure is below 220,000, drop one `service_sectors` level (gain 1,358,388, 86.7%).

### Capped and arable resources

`STATE_PALESTINE` (`map_data/state_regions/08_middle_east.txt`, pristine copy): `arable_land = 34`; `arable_resources` include `building_banana_plantation` and `building_vineyard`. PAL is the only owner in the state region. No capped building (mine, fishing wharf, oil rig, hydro) is added.

| state | resource | limit | already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_PALESTINE | arable land (farms, plantations, ranches, logging) | 34 | 19 (millet 1, livestock 7, tobacco 4, cotton 4, banana 2, logging 1) | 3 (banana 2, vineyard 1) | 22 | yes |

### Technologies

All buildings used are unlocked for PAL in `owner_techs_1946.json`: `service_sectors` (modern_urbanism), `banks` (economic_science), `combustion_plant` (mass_electrification), `oil_refineries` (petroleum_refining), `chemical_plants` (industrial_chemistry), `glassworks`, `food_industry`, `cement_plants` (industrial_revolution); plantations need none. PAL lacks `telephone` and `radio`, so neither telecommunications nor media (the Palestine Broadcasting Service, 1936) is proposed.

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- The *Survey of Palestine* (December 1945 - January 1946, prepared for the Anglo-American Committee of Inquiry) has the 1942-45 industry, labour, citrus and national income tables, but its PDF was too large to read in this session. Every size below rests on older or partial figures and should be checked against it.
- Cliff's 1946 essay [P2] gives Jewish industrial employment as rising "from 6 thousand (1939) to 61 thousand (1943)" in the extracted text; the 1939 figure looks like an extraction error and is not used.
- No 1946 figure for citrus exports in cases was found [P5]; the plantation levels (2 more, 4 in all) assume a partial recovery. Arab-owned groves had overtaken Jewish-owned ones during the war (Wikipedia, "Jaffa orange", search excerpt).
- The banks: the six foreign banks and thirty local banks are a 1930 count [P7]; the 1946 count was not found. Four more bank levels (40,000 jobs) overstate banking employment.
- The vineyard row (Carmel cellars, Latrun, Cremisan) is GK. The Haifa refinery's 1946 throughput was not found; "a main fuel source of the British forces" is GK.
- Shemen (Haifa) and the Nablus soap works in the food row are GK; the combined row is medium.
- The Nesher figures are from 1934 [P10]; the works' 1946 output was not found. The Weizmann Institute history places the 1923 syndicate's founding in London.

**Mapping and ownership assumptions:**
- `STATE_PALESTINE` (1.84 M pops) is the whole mandate west of the Jordan.
- All non-farm additions are private (`financial district`), the concessions included (Palestine Electric Corporation, Palestine Potash, Consolidated Refineries were private companies under government concession). Fruit and wine are `manor house` (rule 7), although much citrus and most wine was grown by smallholders and co-operatives.
- Citrus is represented by `building_banana_plantation`, whose method outputs `fruit`; there is no citrus building.

**Existing 1946 entries that look unhistorical (not changed here):** iron mine 4 and copper mine 3 (Palestine mined neither in 1946, GK), oil rig 1 (no oil was produced, GK). They carry part of the model GDP; removing them would widen the gap and is a decision for the team.

**Content note:** the period is contested and within living memory. The rows describe economic activity only; Arab and Jewish sectors are both named where the sources name them.

## Sources

- [P1] Wikipedia, "Economy of Mandatory Palestine" (urban and rural shares 1942; Haifa industrial zone; Haifa refinery from 1939 at the end of the Kirkuk-Haifa pipeline): https://en.wikipedia.org/wiki/Economy_of_Mandatory_Palestine
- [P2] T. Cliff, *Middle East at the Crossroads* (1946), chapter 10 (1939 census of industry by sector: concessions 13.8% of employment, 53.2% of capital; named concessions): https://www.marxists.org/archive/cliff/works/1946/probme/chap10.html
- [P3] JTA, "Palestine Jewish industries produced $40,000,000 worth of war orders in 1942" (about 20,000 workers): https://www.jta.org/archive/palestine-jewish-industries-produced-40000000-worth-of-war-orders-in-1942 ; JTA, 27 September 1943, "Palestine's industrial progress aids war effort" (Dead Sea chemicals, Haifa refinery, Haifa Bay repair and parts workshops): https://www.jta.org/archive/palestines-industrial-progress-aids-war-effort-u-s-commerce-department-reports
- [P4] Diamonds: Papers Past, "Diamond cutting industry stops", 21 June 1948 (1946 exports £5,501,000): https://paperspast.natlib.govt.nz/newspapers/GISH19480621.2.6 ; B. de Vries, *Diamonds and War* (Berghahn, open access): https://v1.berghahnbooks.com/downloads/OpenAccess/DeVriesDiamonds/9781845458003.epub (search excerpts only)
- [P5] Citrus: Hansard, HC Deb 19 July 1939 vol 350 c383 (15,000,000 cases in 1938-39): https://api.parliament.uk/historic-hansard/commons/1939/jul/19/citrus-exports ; New Zealand newspaper, 6 February 1947 (1942 exports about 14% of pre-war peak; limited UK imports resumed 1943): https://dynamic-rsnz.natlib.govt.nz/newspapers/RMPOST19470206.2.66 (search excerpts)
- [P6] Arab Bank, "Our history" (registered 21 May 1930, opened in Jerusalem 14 July 1930): https://www.arabbank.com/mainmenu/home/about/our-history <!-- privacy-ok: a URL path, not a home folder -->
- [P7] Mitter, "Bankrupt: financial life in late Mandate Palestine", IJMES (six foreign banks and thirty local banks in 1930; Anglo-Palestine Bank the Jewish Agency's financial arm): https://www.iast.fr/sites/default/files/IAST/documents/mitter_ijmes_bankrupt.pdf (search excerpt)
- [P8] JTA, 22 October 1934, "Glass works first of kind in region": https://www.jta.org/1934/10/22/archive/glass-works-first-of-kind-in-region ; Phoenicia, company history (founded 1934 in Haifa): https://www.phoenicia-ltd.com/History
- [P9] Wikipedia, "Reading Power Station" (Tel Aviv, 1938) and "Israel Electric Corporation" (Palestine Electric Corporation, Rutenberg, 1923): https://en.wikipedia.org/wiki/Reading_Power_Station , https://en.wikipedia.org/wiki/Israel_Electric_Corporation
- [P10] JTA, 2 August 1934, "Haifa cement works meets Palestine needs" (Nesher): https://www.jta.org/archive/haifa-cement-works-meets-palestine-needs ; Weizmann Institute history (Palestine Portland Cement Syndicate, 1923): https://heb.wis-wander.weizmann.ac.il/node/10345 (search excerpt)
- [P11] Jewish Virtual Library, "Palestine Potash Company" (founded 1929, Kallia plant 1930, Sodom): https://www.jewishvirtuallibrary.org/palestine-potash-company ; Wikipedia, "Dead Sea Works": https://en.wikipedia.org/wiki/Dead_Sea_Works
- [P12] US Minerals Yearbook, potash chapters (19,800 t in 1934; 63,527 t exported in 1939; 1940 output expected near 80,000 t): https://search.library.wisc.edu/digital/ANL3GAHUQMHTGL8Q/text/AKLNJIUMRMSQVR8S (search excerpts)
- GK: general historical knowledge, not checked against a source in this session.
