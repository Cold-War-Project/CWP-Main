# Proposal: 1946 buildings to add for NEP (Nepal)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_NEP.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: Nepal in 1946 was ruled by the Rana prime ministers and had almost no modern economy. The 1941 census counted 6,283,649 people [N3]; nearly all lived from hill and Terai farming, which the mod carries as subsistence output (the state's subsistence building is the rice farm). The Company Act of 1936 allowed the first joint-stock firms; the first was the Biratnagar Jute Mills (1936, capital 160,000 Indian rupees, an Indian-Nepalese venture) [N1, N2]. Processing plants for matches, cigarettes, rice and vegetable oil followed [N3]; during the war fourteen small private companies appeared in mining, power, paper and soap, including two paper mills in 1942, and many lost money once wartime scarcity ended [N2]. Nepal Bank Limited, the first bank, opened in November 1937, 60% government-owned [N4]. Exports went almost entirely to India: timber (sal from the Terai, sold to the Indian railways as sleepers since the late nineteenth century), rice, ghee, jute and other farm goods [N5, N7]. Gurkha pay and pensions were a large income but are not a building. The proposal adds that thin modern sector and the Terai and Kathmandu commerce, and stops well short of the gap because the historical sectors run out.

## 1. Summary

- Gap to close: **2,034,815** game money a year.
- Net gain proposed: **1,260,912** (**62.0% of the gap**; short of the 90-110% window on purpose, see below).
- Levels added: 20; jobs added: 182,000 (10.3% of the spare workforce of `STATE_HIMALAYAS`). No cap or arable limit is exceeded.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 9 | 748,242 | 59.3% |
| `building_logging_camp` | 5 | 233,690 | 18.5% |
| `building_banks` | 1 | 103,938 | 8.2% |
| `building_textile_manufactories` | 1 | 64,938 | 5.2% |
| `building_food_industry` | 2 | 60,258 | 4.8% |
| `building_livestock_ranch` | 2 | 49,846 | 4.0% |
| **total** | **20** | **1,260,912** | **62.0% of the gap** |

Largest sectors: commerce (Kathmandu Valley merchants and the Tibet trade, Terai bazaar towns trading with India; 59% of the gain), Terai sal timber for India, Nepal Bank, the Biratnagar jute mill, small rice, oil, match and cigarette mills.

### Why the proposal stops at about 62%

- **There was almost nothing else.** Nepal's whole factory workforce in 1946 was a few thousand people: the jute mill, Nepal's largest employer, had about 2,400 workers at its peak [N1]. One `textile_manufactories` level (10,000 jobs) already overstates it; one food level each for rice and oil mills and for match and cigarette works is generous. Adding more industry would invent it (rule 1).
- **Commerce already carries most of the proposal** (59%). Nine service levels are 90,000 jobs, a large share of a country whose towns (Kathmandu, Patan, Bhaktapur, Biratnagar, Birgunj, Nepalgunj) held perhaps a few per cent of the people (GK, not checked). More would exceed what Nepal's towns could hold.
- **Not representable:** Gurkha remittances (income, not production); the Sundarijal hydro station (1936, 600 kW, later 900 kW [N3]) and the Morang station, because `STATE_HIMALAYAS` has no `building_hydroelectric_power_plant` cap; traditional copper and iron working in the hills (iron and lead caps exist, 8 each, but no 1946 mining firm was found beyond the wartime companies of [N2], so none is added); the two 1942 paper mills (a `paper_manufactories` level is 5,000 jobs, far above mills of that size; left out, see section 5); the Morang Sugar Mills, founded 1947 [N6], after the start date.
- The remaining gap is peasant farming and the Maddison estimate itself (706 a head), which for Nepal in 1946 is an interpolation with little underlying data (GK). The team may prefer to accept the gap or revisit the target.

## 2. Additions

"Merge" means `STATE_HIMALAYAS` already has this building for NEP in `common/history/buildings/09_central_asia.txt`: raise its `levels=` instead of adding a second `create_building`. PMs are the 1946 norm from `building_values_cwp2.md`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_HIMALAYAS | `building_textile_manufactories` | 1 | pm_tailored_garments pm_no_automation | financial district | 64,938 | Biratnagar Jute Mills (Morang, founded 1936, Indian-Nepalese joint stock company, about 2,400 workers at peak); jute sacking in high wartime demand | high | N1, N2, N3 |
| STATE_HIMALAYAS | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Terai rice and vegetable-oil mills, match and cigarette works founded after 1936 (Biratnagar and other Terai towns) | medium | N3, N2 |
| STATE_HIMALAYAS | `building_logging_camp` | 5 | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | country | 233,690 | Terai and inner-Terai sal forests, a Rana state monopoly worked by contractors from British India; logs and railway sleepers sold to India, a main export and state revenue | medium | N3, N5, N7 |
| STATE_HIMALAYAS | `building_livestock_ranch` | 2 (merge: 1 -> 3) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Ghee, hides and wool, exported to India | low | N7 |
| STATE_HIMALAYAS | `building_banks` | 1 | pm_traditional_financial_services | country | 103,938 | Nepal Bank Limited, Kathmandu, opened 15 November 1937, 60% government and 40% private; the only bank | high | N4 |
| STATE_HIMALAYAS | `building_service_sectors` | 9 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 748,242 | Kathmandu Valley commerce (Newar merchants, the Kathmandu-Lhasa trade) and the Terai bazaar towns on the Indian railheads (Biratnagar, Birgunj, Janakpur, Bhairahawa, Nepalgunj); porterage and the Raxaul-Amlekhganj railway and ropeway traffic | low | N3, N7, GK |
| **total** | | **20** | | | **1,260,912** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_HIMALAYAS | 1,760,000 | 1,232,000 | 182,000 | 10.3% | yes |

Jobs: textile, logging, banks, services 10,000 a level; food 5,000; livestock 6,000.

### Capped and arable resources

No capped building is added (the state's caps are `building_lead_mine` 8 and `building_iron_mine` 8; neither is used).

| state | arable_land | allowed (arable_resources) used here | farm/plantation/ranch/logging levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_HIMALAYAS | 146 | logging, livestock (both listed) | 3 (tea 1, livestock 1, tobacco 1; NEP is the only owner) | 7 | 10 | yes |

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- No 1946 figures were found for Nepal's exports, timber sales, rice exports, or employment in trade. All levels are sizing judgements; the logging level count (5) and the service count (9) rest on no quantity.
- The founder of the jute mill differs between sources (Radhakrishna Chamaria with 25% government share; or the Golchha family with Indian partners) [N1]; this does not change the row. The 2,400 workers are the mill's peak, the year not given.
- The match, cigarette, rice and oil mills [N3] are named without dates, places or size. A "Juddha Match Factory" is often mentioned but I found no source for it; it is not named in the table.
- The timber sources [N5] were seen only as search-result abstracts (sleeper sales to British Indian railways; 200,000 free sleepers under the 1923 treaty; state timber sales from 1924).
- The export list [N7] comes from search excerpts of an FAO paper and a NepJOL article, not read in full.
- The Newar Lhasa trade, the bazaar towns, the ropeway and the Nepal Government Railway (Raxaul-Amlekhganj) in the service row are GK.
- The two paper mills of 1942 [N2] may still have been running in 1946; if the team wants them, one `paper_manufactories` level (83,169, 5,000 jobs) would represent them at an overstated size.

**Mapping and ownership assumptions:**
- `STATE_HIMALAYAS` is the whole of NEP in the mod (7.21 M pops), Terai and Kathmandu Valley included.
- Timber is owned by `country` (forests were Rana state property, worked by contractors), Nepal Bank by `country` (60% government); the jute mill, mills and commerce by `financial district`; ranching by `manor house` (rule 7).
- The jute mill is placed in `building_textile_manufactories` with the default garments method, as no jute or sacking method exists; the level's job count overstates the mill's.

**Existing 1946 entries:** tea plantation 1 (Ilam tea, historical, GK), tobacco 1 and livestock 1 are kept; the livestock level is merged into.

## Review notes (2026-11-28)

An independent review found this proposal sound. Changes made after it, by the main session:

- The jute mill's 2,400 workers (Kathmandu Post, Kantipur, with 400 staff) is confirmed; one source (Rising Nepal) claims up to 7,000, undated.

## Sources

- [N1] Wikipedia, "Biratnagar Jute Mill" (founded 1936; about 2,400 workers and 400 staff at peak; founding accounts differ) and "Biratnagar Jute Mill Strike" (March 1947): https://en.wikipedia.org/wiki/Biratnagar_Jute_Mill
- [N2] Library of Congress Country Studies, Nepal, industry (Company Act 1936; Biratnagar Jute Mills 1936 with capital IRs 160,000; fourteen wartime companies in mining, power, paper, soap; two paper mills 1942; public companies 1936-1951): https://countrystudies.us/nepal/44.htm
- [N3] Spotlight Nepal, "State of Nepal's economy and development prior to the introduction of Padma Shamsher's constitution", 20 April 2020 (jute mill 1936; match, cigarette, rice, vegetable-oil plants after; Sundarijal 600 kW, 1936; Ranas' timber contractors; 1941 census 6,283,649): https://www.spotlightnepal.com/2020/04/20/state-of-nepals-economy-and-development-prior-to-the-introduction-of-padma-shamshers-constitution
- [N4] Nepal Bank Limited, "NBL in brief" (established 15 November 1937 under the Nepal Bank Act 1937; government 60%, private 40%): https://nepalbank.com.np/nbl-in-brief
- [N5] Timber history, search abstracts only: Banko Janakari article on sleeper sales, https://nepjol.info/index.php/BANKO/article/view/63355/60803 ; A. Bhandari, Studies in Nepali History and Society 28(2), https://martinchautari.org.np/journal-details/studies-in-nepali-history-and-society/abstracts/sinhas-vol-28-no-2-avash-bhandari
- [N6] Morang Sugar Mills Limited, established 1947 at Biratnagar: https://stcnepal.com/?p=989178
- [N7] Export composition, search excerpts only: FAO, https://www.fao.org/docrep/014/i2305e/i2305e11.pdf (timber, rice, ghee); NepJOL, https://nepjol.info/index.php/voice/article/download/57963/43324/171617 (India took practically all exports until 1960)
- GK: general historical knowledge, not checked against a source in this session.
