# Proposal: 1946 building additions for MYY (Malaya)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_MYY.md` and `building_values_cwp2.md`.

Method in one paragraph: MYY holds three states in the mod's 1946: `STATE_MALAYA` (the peninsula, which it shares with Singapore, `SGP`), `STATE_NORTH_BORNEO` (Sarawak and North Borneo, shared with Brunei, `BRU`) and a sliver of `STATE_TENASSERIM` (shared with Thailand and Burma). Singapore's entrepot trade, smelters and industry belong to `SGP` and are left out. The 1946 economy of the Malayan Union was rubber first by a wide margin: rubber exports from Malaya and Singapore were worth GBP 57.7 M in 1946 against GBP 2.5 M for tin, whose dredges were still being repaired after the occupation [M1, M2]. The mod has no rubber plantation and no rubber good, so the largest sector cannot be added (as for Thailand and India). Tin can be: `building_lead_mine` is converted by the chain into the non-ferrous mine group, and the peninsula's 24-level lead cap is the one representable tin deposit. The proposal adds what is supported (tin of the Kinta and Klang valleys at its 1946-47 recovery level, banks, rice and coconut-oil milling, fisheries, timber), and lets commerce in the peninsula's towns (Penang, Kuala Lumpur, Ipoh, Malacca, Klang and Port Swettenham), which handled the rubber and tin trade, close the rest.

## 1. Summary

- Gap to close: **2,766,890** game money a year.
- Net gain proposed: **2,738,152** (99.0% of the gap; window 90-110%).
- Levels added: 44; jobs added: 362,000.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 25 | 2,078,450 | 75.9% |
| `building_banks` | 2 | 207,876 | 7.6% |
| `building_lead_mine` (tin) | 9 | 158,949 | 5.8% |
| `building_fishing_wharf` | 3 | 109,014 | 4.0% |
| `building_logging_camp` | 2 | 93,476 | 3.4% |
| `building_food_industry` | 3 | 90,387 | 3.3% |
| **total** | **44** | **2,738,152** | |

Largest sectors: commerce and transport (`service_sectors`, about 76% of the gain), banking, tin, fisheries.

What cannot be represented:
- **Rubber** (estates and smallholdings, the bulk of Malaya's 1946 exports and of its wage employment): no building or good in the mod. Its weight is reflected only through the commerce levels in the rubber-trading towns. Without commerce the historically supported additions reach about 24% of the gap. An option to represent rubber with a stand-in is in section 5; it is not in the table.
- **Tin smelting** (Eastern Smelting, Penang; Straits Trading, Butterworth): no smelter building; left out.
- **Coal** (Malayan Collieries, Batu Arang): already 2 levels; 1946 was a year of restart and strikes [M3], so none is added.
- **Iron ore** (Trengganu) and **bauxite** (Johore): Japanese-run before and during the war; no evidence of 1946 working found; left out.
- **Sarawak oil** (Miri): the field was being restored in 1946 and the large Seria field is Brunei's; MYY already has 1 oil rig; nothing added. North Borneo's spare workforce (80,000) allows little in any case.

## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_MALAYA | `building_service_sectors` | 24 (merge: 1 -> 25) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,995,312 | Commerce, transport and services of Penang, Kuala Lumpur, Ipoh, Malacca, Seremban, Klang and Port Swettenham: the rubber and tin export trade, Chinese and Indian wholesale and retail, road and rail haulage (Singapore excluded, it is `SGP`) | medium (activity high, size medium) | M1, M2, M0 |
| STATE_NORTH_BORNEO | `building_service_sectors` | 1 (merge: 1 -> 2) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Trade of Kuching, Sibu, Sandakan and Jesselton (rubber, sago, timber), all war-damaged | low | M0 |
| STATE_MALAYA | `building_banks` | 2 (merge: 1 -> 3) | pm_traditional_financial_services | financial district | 207,876 | Exchange banks' branches in Penang, Kuala Lumpur and Ipoh (Chartered Bank, Hongkong and Shanghai Bank, Mercantile Bank) and Chinese banks financing tin and rubber | medium | M0 |
| STATE_MALAYA | `building_lead_mine` | 9 (merge: 1 -> 10) | pm_manual_resource_extraction_lead pm_standard_process pm_manual_transportation_mines | financial district | 158,949 | Tin (converted to the non-ferrous mine group): European dredging companies and Chinese gravel-pump mines in the Kinta valley (Perak) and Selangor, restarting with government rehabilitation loans; mine output about 9,000 tons in 1946, 27,026 tons in 1947, against about 80,000 before the war | high (activity) / low (size) | M1, M4, M5 |
| STATE_MALAYA | `building_fishing_wharf` | 3 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 109,014 | Malay inshore fisheries of the east coast (Kelantan, Trengganu, Pahang) and the Chinese fishing villages of the west coast; dried and salted fish | medium (activity) / low (size) | M0 |
| STATE_MALAYA | `building_logging_camp` | 2 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 93,476 | Timber extraction and sawmilling for reconstruction (Forest Department licences, Chinese sawmills) | low | M0 |
| STATE_MALAYA | `building_food_industry` | 3 (merge: 3 -> 6) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 90,387 | Rice mills (Kedah, Province Wellesley, Krian), coconut-oil and copra mills, estate palm-oil mills (Selangor, Johore) | medium | M0 |
| **total** | | **44** | | | **2,738,152** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_MALAYA | 1,130,000 | 791,000 | 352,000 | 31.2% | yes |
| STATE_NORTH_BORNEO | 80,000 | 56,000 | 10,000 | 12.5% | yes |

Jobs: service 24 x 10,000; banks 2 x 10,000; lead mine 9 x 3,000; fishing 3 x 10,000; logging 2 x 10,000; food 3 x 5,000 = 352,000 in STATE_MALAYA.

### Capped resources (`capped_resources`, STATE_MALAYA; all owners counted)

| state | building | cap | already there | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_MALAYA | `building_lead_mine` | 24 | 2 (MYY 1, SGP 1) | 9 | 11 | yes |
| STATE_MALAYA | `building_fishing_wharf` | 10 | 0 | 3 | 3 | yes |

### Arable land (STATE_MALAYA, arable_land 105)

Logging is in the state's `arable_resources`. Already there (all owners): MYY rice 24, banana 8, sugar 8, livestock 3, tea 2, coffee 1; SGP rice 1, coffee 1 = 48. Adding logging 2: total 50 of 105. OK.

## 5. Unverified facts and assumptions

**Could not verify:**
- No 1946 national income or employment by sector for Malaya was found in this session. The 1947 census (Del Tufo, 1949) has occupations and is the place to check the services and fishing sizes [M6]. Sizes of services, fisheries, timber and food processing are judgements, not figures.
- The 1946 tin mine output is inferred: the 1947 review says 1947 output (27,026 tons) "more than trebled" 1946 [M4]; the 1946 forecast had been 12,300 tons [M4]; 1946 exports were 7,619 tons [M2]. The pre-war figure of about 80,000 tons is GK. Ten tin levels (30,000 jobs) is a guess for the 1946-47 workforce.
- Bank names, the fishing regions, the rice-milling areas and palm-oil estates are GK (M0).
- Malayan Collieries' 1946 restoration (30 June 1946) and the strikes of late 1946 are from Wikipedia [M3]; 1940 output 781,509 tons.
- MYY's slice of `STATE_TENASSERIM` (0.19 M pops) is assumed to be Perlis and northern Kedah; nothing is added there.

**Building-type substitutions:**
- Tin -> `building_lead_mine`, because the chain converts lead, copper and bauxite mines into the non-ferrous mine group (`tools/conv_mines.py`), whose design includes tin (`decision-record/CWP Economy Rework - v2 Plan (Mining & Agriculture).md`). Until that conversion runs the levels output `lead`.
- Rice and coconut-oil milling -> `building_food_industry`. The existing MYY food industry block keeps its PMs (`pm_refrigerated_processing`), so the merged levels' real gain may differ a little from the table.

**Rubber option (not in the table, for the lead to decide):** the mod has no rubber good. If the team wants rubber carried now rather than by commerce, the nearest stand-in is a plantation that the state's `arable_resources` allows (coffee, tea, sugar, banana), for example 10 levels of `building_tea_plantation` (net 935,380), replacing about 11 service levels. Every such stand-in outputs the wrong good and would have to be converted when a rubber plantation exists (agriculture module A16), so this proposal does not use it.

**Existing 1946 entries that look unhistorical (not changed):** banana 8 and sugar 8 plantations in STATE_MALAYA (perhaps meant for rubber, coconut and pineapple), steelworks, shipyard and 3 oil refineries; gold 5, iron 2 and a small-arms factory in STATE_NORTH_BORNEO. They already carry part of the model GDP.

## Review notes (2026-11-28)

An independent review found this proposal sound. Changes made after it, by the main session:

- Commerce carries 76% of the gain, the highest of the eight, standing in for rubber; the lead chooses between it and the stand-in plantation of section 5.
- Tin as `building_lead_mine` (9 levels at 17,661 each) is undervalued until the conversion makes it a non-ferrous mine. Tin is confirmed: 7,619 tons exported in 1946; 1947 mine output 27,026 tons, "more than trebled" 1946.

## Sources

- [M1] HC Deb 07 July 1948, rubber and tin industries (rehabilitation "satisfactory but slow"): https://api.parliament.uk/historic-hansard/commons/1948/jul/07/rubber-and-tin-industries
- [M2] HC Deb 24 January 1951, written answer, tin and rubber exports of the Federation of Malaya and Singapore 1946-49 (1946: tin 7,619 tons, GBP 2,511,861; rubber 558,001 tons, GBP 57,730,719): https://api.parliament.uk/historic-hansard/written_answers/1951/jan/24/tin-and-rubber-exports
- [M3] Wikipedia, "Batu Arang" (Malayan Collieries; properties returned 30 June 1946; strikes late 1946): https://en.wikipedia.org/wiki/Batu_Arang
- [M4] US Bureau of Mines, Minerals Yearbook (tin chapters, 1945 and 1947: 1946 forecast of 12,300 tons; 1947 mine output 27,026 tons, more than three times 1946): https://search.library.wisc.edu/digital/A47FDW5A6Y2PTF8V/text/AXE7U4RAMOPHX68H and https://search.library.wisc.edu/digital/AOGWXY7NLI77KT8U/text/AEEQMWUM2IX7IX8D
- [M5] HC Deb 30 April 1947, tin industry rehabilitation loans: https://api.parliament.uk/historic-hansard/written-answers/1947/apr/30/tin-industry-rehabilitation-loans
- [M6] M. V. Del Tufo, Malaya: A Report on the 1947 Census of Population (London, 1949), not consulted directly.
- [M0] general historical knowledge, not checked against a source in this session.
