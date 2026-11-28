# Proposal: 1946 building additions for PER (Iran)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_PER.md` and `building_values_cwp2.md`. Building and method names are those of the pristine mod (`docs/economy-rebuild/tools/out/pristine_mod/`).

Method in one paragraph: Iran in 1946 was a farming and pastoral country (more than half of the active population was still in agriculture at the first census, 1956 [P1]) with three modern pieces: the Anglo-Iranian Oil Company's enclave in Khuzestan (the fields round Masjed-e Soleyman and the Abadan refinery, the largest in the world by 1938 [P2]; Persian crude output 16.84 M tons in 1945 [P3]); the state and private factories of the Reza Shah years (more than 800 new plants by 1941 [P4]: textile mills in Isfahan and Mazandaran, sugar mills round Tehran, cement, tobacco) [P5, P6]; and the Trans-Iranian Railway (1,700 km of track by 1938 [P4]). The modern sectors together employed only about 170,000 workers on the eve of the war [P4]. Around them stood the larger traditional economy that the mod has to carry through buildings: hand-woven carpets for export (the Iran Carpet Company held the export monopoly from 1935 [P7]), the bazaar trade and road transport of the cities, and the wool, hides and fruit of the tribes and villages. The proposal adds what each of these had, in the states where it was, sizes the modern pieces by their known employment, and lets bazaar commerce (`building_service_sectors`) carry the cities. It stops at 78% of the gap on purpose (see the summary).

The mod's states, read by their hubs: **STATE_IRAKAJEMI** = Tehran, Qazvin, Qom, Hamadan (the capital state); **STATE_MAZANDARAN** = the Caspian provinces, Gilan and Mazandaran (Rasht, Sari, Chalus); **STATE_ISFAHAN** = Isfahan, Kashan, Yazd; **STATE_KHORASAN** = Mashhad; **STATE_FARS** = Shiraz, Bushehr and the Behbehan/Yasuj hills; **STATE_KHUZESTAN** = Ahvaz, Abadan, Khorramshahr, Masjed-e Soleyman, Dezful; **STATE_LURISTAN** = Khorramabad, Kermanshah; **STATE_PERSIAN_KURDISTAN** = Senneh (Sanandaj), Saqqez; **STATE_KERMAN**, **STATE_SEMNAN**, **STATE_SISTAN**, **STATE_LARISTAN** (Bandar Abbas). Iranian Azerbaijan (`STATE_TABRIZ`) belongs to `AZR` in the mod's 1946, so Tabriz's mills and carpets are not PER's and are left out.

## 1. Summary

- Gap to close: **12,176,980** game money a year (data pack).
- Proposed net gain: **9,517,159** (**78.2%** of the gap; stops short of the 90-110% window on purpose, see below).
- Levels added: **156**; jobs added: **1,240,000**.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 80 | 6,651,040 | 69.9% |
| `building_textile_manufactories` | 14 | 909,132 | 9.6% |
| `building_oil_refineries` | 25 | 363,850 | 3.8% |
| `building_banks` | 3 | 311,814 | 3.3% |
| `building_vineyard` | 3 | 280,614 | 2.9% |
| `building_livestock_ranch` | 11 | 274,153 | 2.9% |
| `building_food_industry` | 7 | 210,903 | 2.2% |
| `building_oil_rig` | 4 | 166,152 | 1.7% |
| `building_cotton_plantation` | 4 | 124,552 | 1.3% |
| `building_tobacco_plantation` | 1 | 72,738 | 0.8% |
| `building_fishing_wharf` | 2 | 72,676 | 0.8% |
| `building_cement_plants` | 1 | 58,754 | 0.6% |
| `building_coal_mine` | 1 | 20,781 | 0.2% |
| **total** | **156** | **9,517,159** | |

Largest sectors: bazaar commerce and road transport of the cities (`service_sectors`, about 70% of the gain, a third of it in Tehran), carpets and the textile mills (`textile_manufactories`), the AIOC enclave in Khuzestan (refinery and fields together 5.5%), banking in Tehran, then the farm and pastoral exports (fruit, wool and hides, cotton, tobacco) and the Reza Shah factories (sugar, cement).

**Why it stops at 78%.** Without commerce the historical sectors reach 2.87 M, 24% of the gap. The rest is the bazaar economy, and 80 levels already put 800,000 workers into it, on top of the 120,000 in the existing `service_sectors` levels and the hotels, trade centres and administration the mod already has. That is about the most that the 1946 towns could hold: in 1956 industry and services together employed somewhat less than half of the active population of about 6 M [P1], and PER's buildings already employ 1.55 M. The single largest piece of the real gap is oil: Iran's 1946 GDP per head includes AIOC's output of some 17 M tons a year [P3], while the mod's oil rig and refinery yield little per worker (41,538 and 14,554 a level), and AIOC's workforce (tens of thousands, not hundreds of thousands) cannot be stretched to that value without inventing jobs. Two ways to close the remaining 2.66 M if the team wants: (a) about 32 more `service_sectors` levels in Tehran and the provincial capitals (spread over the provincial capitals, every state can stay within 70% of its spare workforce), or (b) treat the oil gap separately (more productive oil methods or a higher value for the oil enclave), which is a modelling choice, not a history addition.

Not represented: the Caspian fisheries (the Soviet-Iranian fisheries company and its caviar: `STATE_MAZANDARAN` has no `building_fishing_wharf` cap in `map_data`); Tabriz industry and carpets (state owned by `AZR`); the Trans-Iranian Railway's own workforce (PER already has 14 `building_railway` levels across its states, and no new levels are proposed); opium, gum tragacanth and pistachios (no matching building; pistachios and dried fruit are only partly carried by the vineyard rows); the Tobacco Monopoly's Tehran cigarette factory (no tobacco manufactory building; the leaf is in the Gilan tobacco row).

## 2. Additions

"Merge" means PER already has this building in this state: the applier raises the existing entry's levels.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_KHUZESTAN | `building_oil_refineries` | 25 | pm_thermal_distillates pm_no_refinery_process_controls pm_no_hydrogen_processing pm_no_automation | financial district | 363,850 | Abadan refinery of the Anglo-Iranian Oil Company, the world's largest by 1938; Abadan had 173,000 people in 1949; AIOC addressed 25,000 workers in the 1951 strike. One level = 1,000 jobs | high (activity) / medium (size) | P2, P3, P8 |
| STATE_KHUZESTAN | `building_oil_rig` | 3 | pm_rotary_drilling pm_tanker_trucks | financial district | 124,614 | AIOC's Khuzestan fields (Masjed-e Soleyman, Haft Kel, Agha Jari and others) and pipelines to Abadan; Persian crude 16.84 M tons in 1945 | high (activity) / low (size) | P3, GK |
| STATE_FARS | `building_oil_rig` | 1 | pm_rotary_drilling pm_tanker_trucks | financial district | 41,538 | Gachsaran field in the Behbehan/Yasuj hills, worked by AIOC; placement in this state assumed from the hubs | medium (activity) / low (state) | GK |
| STATE_IRAKAJEMI | `building_textile_manufactories` | 3 (merge: 1 -> 4) | pm_tailored_garments pm_no_automation | financial district | 194,814 | Tehran textile mills and the carpet weaving of Arak (Sultanabad), Hamadan and Qom | medium | P5, P7, GK |
| STATE_ISFAHAN | `building_textile_manufactories` | 4 | pm_tailored_garments pm_no_automation | financial district | 259,752 | Isfahan's cotton and woollen mills (eleven spinning and weaving mills founded 1934-38, about 11,000 textile workers, in decline in the 1940s) and the carpet and silk weaving of Kashan, Isfahan and Yazd | high (activity) / medium (size) | P5, P7 |
| STATE_MAZANDARAN | `building_textile_manufactories` | 1 | pm_tailored_garments pm_no_automation | country | 64,938 | State mills of the Caspian: the Shahi spinning mill (1932), Behshahr textiles, the Chalus silk factory, the Shahi jute plant | high | P6 |
| STATE_KHORASAN | `building_textile_manufactories` | 2 (merge: 3 -> 5) | pm_tailored_garments pm_no_automation | financial district | 129,876 | Mashhad and Khorasan carpets (with the Turkmen and Baluch rugs of the province) | medium | P7, GK |
| STATE_KERMAN | `building_textile_manufactories` | 2 | pm_tailored_garments pm_no_automation | financial district | 129,876 | Kerman's export carpet industry, commercialised from the 1890s | high (activity) / medium (size) | P7 |
| STATE_FARS | `building_textile_manufactories` | 1 | pm_tailored_garments pm_no_automation | financial district | 64,938 | Shiraz and Qashqai tribal rugs and the Shiraz bazaar weavers | medium | P7, GK |
| STATE_PERSIAN_KURDISTAN | `building_textile_manufactories` | 1 (merge: 1 -> 2) | pm_tailored_garments pm_no_automation | financial district | 64,938 | Senneh (Sanandaj) and Bijar carpets | medium | P7, GK |
| STATE_IRAKAJEMI | `building_food_industry` | 3 (merge: 1 -> 4) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 90,387 | State sugar mills of Kahrizak (revived 1931), Karaj and Varamin; Tehran flour mills | high (activity) / medium (size) | P6 |
| STATE_MAZANDARAN | `building_food_industry` | 2 (merge: 1 -> 3) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Rice husking in Gilan and Mazandaran, Caspian fish salting and caviar processing | medium | GK |
| STATE_KHORASAN | `building_food_industry` | 1 | pm_traditional_groceries pm_no_packaging pm_no_automation | country | 30,129 | Mashhad (Abkuh) sugar factory and flour mills | low | GK |
| STATE_FARS | `building_food_industry` | 1 | pm_traditional_groceries pm_no_packaging pm_no_automation | country | 30,129 | Marvdasht sugar factory and Shiraz flour mills | low | GK |
| STATE_IRAKAJEMI | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | country | 58,754 | State cement works at Rey, south of Tehran | medium (activity) / low (date) | P6, GK |
| STATE_IRAKAJEMI | `building_coal_mine` | 1 | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | country | 20,781 | Shemshak coal in the Alborz north of Tehran, feeding the railway and the capital | medium | P4, GK |
| STATE_IRAKAJEMI | `building_banks` | 3 | pm_traditional_financial_services | country | 311,814 | Bank Melli Iran (1928, the state bank and bank of issue), Bank Sepah, the Agricultural Bank, and the British Imperial Bank of Iran, all headquartered in Tehran | high (activity) / medium (size) | GK |
| STATE_IRAKAJEMI | `building_vineyard` | 2 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 187,076 | Grapes and raisins of Qazvin and Malayer, dried fruit for export | medium (activity) / low (size) | GK |
| STATE_FARS | `building_vineyard` | 1 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Shiraz vineyards and orchards | medium (activity) / low (size) | GK |
| STATE_MAZANDARAN | `building_cotton_plantation` | 2 | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 62,276 | Gorgan and Mazandaran cotton, feeding the Shahi and Behshahr mills | medium | P6, GK |
| STATE_KHORASAN | `building_cotton_plantation` | 2 | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 62,276 | Khorasan cotton (Sabzevar, Neyshabur), exported north and to the Tehran mills | medium | GK |
| STATE_MAZANDARAN | `building_tobacco_plantation` | 1 | pm_traditional_growing_tobacco_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 72,738 | Gilan cigarette tobacco, bought by the state Tobacco Monopoly | medium | GK |
| STATE_FARS | `building_livestock_ranch` | 4 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 99,692 | Qashqai and Khamseh tribal flocks: wool, hides and skins for the bazaar and the carpet looms | medium | GK |
| STATE_LURISTAN | `building_livestock_ranch` | 3 (merge: 1 -> 4) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Lur and Bakhtiari pastoralists of the Zagros | medium | GK |
| STATE_PERSIAN_KURDISTAN | `building_livestock_ranch` | 2 (merge: 2 -> 4) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Kurdish flocks, wool and gut exported through Kermanshah | medium | GK |
| STATE_KHORASAN | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Kurdish, Turkmen and Baluch herds of Khorasan, wool and lambskins | medium | GK |
| STATE_FARS | `building_fishing_wharf` | 1 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Persian Gulf fishing at Bushehr | low | GK |
| STATE_LARISTAN | `building_fishing_wharf` | 1 (merge: 1 -> 2) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 36,338 | Persian Gulf fishing at Bandar Abbas and Bandar Lengeh | low | GK |
| STATE_IRAKAJEMI | `building_service_sectors` | 31 (merge: 1 -> 32) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 2,577,278 | Tehran's bazaar, wholesale trade, road haulage and crafts (the capital had over half a million people before the war), with Qazvin, Qom and Hamadan | medium | P4, GK |
| STATE_MAZANDARAN | `building_service_sectors` | 9 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 748,242 | Rasht, Babol, Sari and the Caspian ports (Bandar Pahlavi, Bandar Shah at the railway's northern end): the Soviet and Caspian trade | medium | GK |
| STATE_ISFAHAN | `building_service_sectors` | 8 (merge: 1 -> 9) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Isfahan, Kashan and Yazd bazaars | medium | GK |
| STATE_KHORASAN | `building_service_sectors` | 8 (merge: 1 -> 9) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | Mashhad (the Imam Reza shrine, pilgrims, trade with Soviet Central Asia and Afghanistan) | medium | GK |
| STATE_FARS | `building_service_sectors` | 6 (merge: 1 -> 7) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 498,828 | Shiraz bazaar and the port of Bushehr | medium | GK |
| STATE_LURISTAN | `building_service_sectors` | 4 (merge: 1 -> 5) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 332,552 | Kermanshah (on the Baghdad road), Khorramabad, Borujerd | medium | GK |
| STATE_KHUZESTAN | `building_service_sectors` | 3 (merge: 1 -> 4) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Abadan, Ahvaz and Khorramshahr: the oil towns and the Shatt al-Arab port trade | medium | P8, GK |
| STATE_KERMAN | `building_service_sectors` | 3 (merge: 1 -> 4) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Kerman and Rafsanjan bazaars (carpets, pistachios) | medium | GK |
| STATE_SEMNAN | `building_service_sectors` | 3 (merge: 1 -> 4) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Semnan, Damghan and Shahrud on the Tehran-Mashhad road and railway | low | GK |
| STATE_PERSIAN_KURDISTAN | `building_service_sectors` | 3 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Sanandaj and Saqqez market towns | low | GK |
| STATE_SISTAN | `building_service_sectors` | 1 (merge: 1 -> 2) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Zahedan, railhead of the line from India, and the Afghan border trade | low | GK |
| STATE_LARISTAN | `building_service_sectors` | 1 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 83,138 | Bandar Abbas port trade | low | GK |
| **total** | | **156** | | | **9,517,159** | | | |

Notes on the table:
- **Carpets** are put in `building_textile_manufactories` (pm_tailored_garments outputs clothes): the mod has no carpet good or building. This is the largest substitution in the proposal (10 of the 14 textile levels).
- **AIOC** was a British company (the British government held the majority of its shares); the applier only knows PER-owned entries, so the refinery and fields are `financial district`. The team may prefer to give them to a GBR-owned entry by hand.
- **Merges with owner `country`**: in `STATE_IRAKAJEMI` the existing `building_food_industry` entry is not state-owned; the applier then raises the existing entry (it takes the first ownership entry when no `country` entry is there), so the sugar mills join a private owner. Harmless for GDP.

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_IRAKAJEMI | 890,000 | 623,000 | 409,000 | 46.0% | yes |
| STATE_MAZANDARAN | 630,000 | 441,000 | 140,000 | 22.2% | yes |
| STATE_SEMNAN | 530,000 | 371,000 | 30,000 | 5.7% | yes |
| STATE_KHORASAN | 520,000 | 364,000 | 137,000 | 26.3% | yes |
| STATE_LURISTAN | 320,000 | 224,000 | 58,000 | 18.1% | yes |
| STATE_ISFAHAN | 280,000 | 196,000 | 120,000 | 42.9% | yes |
| STATE_FARS | 250,000 | 175,000 | 129,000 | 51.6% | yes |
| STATE_KERMAN | 210,000 | 147,000 | 50,000 | 23.8% | yes |
| STATE_PERSIAN_KURDISTAN | 230,000 | 161,000 | 52,000 | 22.6% | yes |
| STATE_KHUZESTAN | 150,000 | 105,000 | 85,000 | 56.7% | yes |
| STATE_SISTAN | 100,000 | 70,000 | 10,000 | 10.0% | yes |
| STATE_LARISTAN | 100,000 | 70,000 | 20,000 | 20.0% | yes |
| **total** | 4,210,000 | | **1,240,000** | 29.5% | |

Jobs per level from `building_values_cwp2.md`: service, textile, plantation, vineyard, fishing, oil rig 10,000; food 5,000; livestock 6,000; coal 3,000; refinery and cement 1,000.

### Capped resources (`capped_resources` and `resource` in `map_data/state_regions/08_middle_east.txt`)

PER is the only owner in each of these state regions (checked in `common/history/buildings`).

| state | building | cap | already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_KHUZESTAN | `building_oil_rig` | 55 discovered (89 undiscovered) | 0 | 3 | 3 | yes |
| STATE_FARS | `building_oil_rig` | 35 discovered (43 undiscovered) | 0 | 1 | 1 | yes |
| STATE_IRAKAJEMI | `building_coal_mine` | 28 | 0 | 1 | 1 | yes |
| STATE_FARS | `building_fishing_wharf` | 7 | 0 | 1 | 1 | yes |
| STATE_LARISTAN | `building_fishing_wharf` | 10 | 1 | 1 | 2 | yes |

### Arable land and arable resources

Farms, plantations, ranches and logging camps count against `arable_land`; every added type is in the state's `arable_resources`.

| state | arable_land | levels already there | added | total | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_IRAKAJEMI | 141 | 12 (livestock 11, wheat 1) | 2 | 14 | vineyard: yes | yes |
| STATE_MAZANDARAN | 136 | 17 (tea 9, sugar 6, logging 1, rice 1) | 3 | 20 | cotton, tobacco: yes | yes |
| STATE_KHORASAN | 127 | 1 (logging) | 4 | 5 | cotton, livestock: yes | yes |
| STATE_LURISTAN | 70 | 2 (livestock 1, cotton 1) | 3 | 5 | livestock: yes | yes |
| STATE_FARS | 84 | 2 (cotton 1, wheat 1) | 5 | 7 | vineyard, livestock: yes | yes |
| STATE_PERSIAN_KURDISTAN | 65 | 3 (livestock 2, wheat 1) | 2 | 5 | livestock: yes | yes |

## 5. Unverified facts and assumptions

**Not checked against a source in this session (GK):**
- AIOC's 1946 employment in Iran was not found; the 25,000 workers of the 1951 strike leaflet [P8] are the only head count found, and it is not clear whether it covers Abadan alone. 25 refinery levels (25,000 jobs) and 3 + 1 oil-field levels (40,000 jobs) are estimates. The 1946 crude output was not found either (1945: 16.84 M tons [P3]).
- Which Khuzestan fields produced in 1946 (Masjed-e Soleyman, Haft Kel, Agha Jari, Naft-e Sefid, Lali) and whether Gachsaran lies in the mod's `STATE_FARS` or `STATE_KHUZESTAN`: from memory and the hub names, not checked.
- Bank Melli's founding year (1928), Bank Sepah and the Agricultural Bank, the Imperial Bank of Iran's presence in Tehran: general knowledge, believed correct.
- The Rey cement works: [P6] confirms state cement factories but not the place or the year (believed 1933).
- Sugar factories at Mashhad (Abkuh) and Marvdasht: from memory, low certainty; Kahrizak, Karaj and Varamin are from [P6].
- Shemshak coal and its use by the railway: general knowledge; [P4] only lists coal among the modern sectors.
- Carpet-weaving employment and 1946 carpet exports were not found; the post-war market was weak (chemical dyes, old designs) [P7]. The split of carpet levels between Arak/Hamadan, Isfahan/Kashan, Kerman, Mashhad, Shiraz and Senneh follows the known weaving centres, not counts.
- Fruit, cotton, tobacco, wool and livestock sizes are judgement, not statistics. Gilan tobacco for the Tobacco Monopoly, Gorgan and Khorasan cotton, Qazvin and Malayer raisins: general knowledge.
- Tehran's population "over half a million before the war": general knowledge (about 540,000 in 1939), not checked.

**Mapping assumptions:**
- State extents are read from the hub names (vanilla and mod localization); the mod renamed some hubs (for example `STATE_IRAKAJEMI`'s wood hub is now Semnan, `STATE_LURISTAN`'s Kermanshah), so Arak, Hamadan and Kermanshah could sit in a neighbouring state.
- `STATE_PERSIAN_KURDISTAN` is treated as PER's in 1946, as the data pack has it (the Mahabad republic of 1946 is not a separate owner in the mod's history).
- Owners: state mills, sugar, cement, coal and the banks `country` (they were state enterprises or state banks; the Imperial Bank was British and private, folded into the same row); carpets, bazaar trade and AIOC `financial district`; farms and herds `manor house`.

**Existing 1946 entries that look unhistorical (not changed here):** an aircraft factory, chemical plant and two glassworks in `STATE_IRAKAJEMI`; oil refineries in `STATE_IRAKAJEMI` (2) and `STATE_SEMNAN` (1) while Abadan has none; a steelworks, small-arms and munitions plants in `STATE_KERMAN`; 12 barracks in `STATE_SISTAN`; 9 tea and 6 sugar plantation levels in `STATE_MAZANDARAN` (Lahijan tea existed but was small in 1946). They carry part of the model GDP now; moving them (for example the refineries to Abadan) would change the gap.

## Review notes (2026-11-28)

An independent review found this proposal sound with fixes. Changes made after it, by the main session:

- The Irakajemi sugar row merges into an existing private entry, so its owner is now `financial district` (the applier raises that entry either way; GDP unchanged).
- The banks row (3 levels, `country`) covers the state banks (Bank Melli and others); the British, private Imperial Bank of Iran is not in it.
- AIOC's refinery and fields stay under a PER `financial district` (the applier has no British owner); the team may give them to GBR by hand. Sizes (25 refinery and 4 rig levels, 65,000 jobs) are plausible against "employees and contractors some 80,000" in the late 1940s (search result). The gap left is the model's low value per oil worker; this proposal's option (b), a more productive oil method, is the one for the lead.

## Sources

- [P1] Encyclopaedia Iranica, "Employment" (1956 census: more than half the active population in agriculture, the two other sectors almost equally sharing the rest; no national data before 1956), https://www.iranicaonline.org/articles/employment/ (read through a search summary; the page refused a direct fetch)
- [P2] Wikipedia, "Abadan, Iran" (refinery the largest in the world by 1938; population 173,000 in 1949), https://en.wikipedia.org/wiki/Abadan,_Iran
- [P3] Hansard, HC Deb 23 July 1946 vol 425 c1849, "Anglo-Iranian Oil Company (Output)" (1945 crude output in Persia 16,840,000 tons), https://api.parliament.uk/historic-hansard/commons/1946/jul/23/anglo-iranian-oil-company-output
- [P4] Wikipedia, "Economic history of Iran" (after the Library of Congress country study: fewer than 20 modern plants in 1925, more than 800 new by 1941; 1,700 km of railway in 1938; modern sectors about 170,000 workers, less than 4% of the labour force), https://en.wikipedia.org/wiki/Economic_history_of_Iran
- [P5] Encyclopaedia Iranica, "Isfahan xiv(2): industries of Isfahan city" (eleven spinning and weaving mills 1934-38, about 11,000 textile workers; 1940s a period of decline), https://iranicaonline.org/articles/isfahan-xiv2-industries-of-isfahan-city (search summary; direct fetch refused)
- [P6] Encyclopaedia Iranica, "Industrialization i" and "Textile industry in Iran" (Kahrizak sugar revived 1931, Škoda sugar factories at Karaj and Varamin; Shahi spinning mill 1932; state mills of Behshahr and Qaemshahr (Shahi), the Chalus silk factory, the Qaemshahr jute plant; state tobacco and cement factories), https://www.iranicaonline.org/articles/industrialization-i/ (search summary; direct fetch refused)
- [P7] Encyclopaedia Iranica, "Carpets xi-xiii" and "Kerman xv: carpet industry" (Iran Carpet Company 1935 with the export monopoly; post-war resistance to Persian carpets; Kerman's commercial weaving from the 1890s; Ziegler's Sultanabad enterprise), https://www.iranicaonline.org/articles/carpets-xii , https://iranicaonline.org/articles/kerman-15-carpet-industry (search summaries)
- [P8] SOAS History Blog, "The 1951 Oil Strike in Iran" (AIOC leaflets to 25,000 workers; some 8,700 refinery workers returned), https://blogs.soas.ac.uk/soashistoryblog/2023/03/15/the-1951-oil-strike-in-iran-student-worker-solidarity-against-colonial-capitalism/
- GK: general historical knowledge, not checked against a source in this session (see section 5).
