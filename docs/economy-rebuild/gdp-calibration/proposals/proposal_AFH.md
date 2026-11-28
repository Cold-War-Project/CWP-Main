# Proposal: 1946 building additions for AFH (Afghanistan)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_AFH.md` and `building_values_cwp2.md`. Building and method names are those of the pristine mod (`docs/economy-rebuild/tools/out/pristine_mod/`).

Method in one paragraph: Afghanistan in 1946 had almost no modern industry. Its money economy rested on three things: karakul (Persian lamb) skins from the flocks of the north, the most valuable export and the source of foreign exchange for imports and motor transport [A1, A2]; fresh and dried fruit and nuts sent to British India [A3]; and the caravan and bazaar trade of Kabul, Kandahar, Herat and Mazar-i-Sharif on the routes between India, Persia and Soviet Central Asia. The modern sector was a handful of enterprises launched in the 1930s under the Bank-i-Milli (founded by Abdul Majid Zabuli, 1931-33) and the state: the Spinzar cotton company at Kunduz (1935), the Baghlan sugar factory (1940, German investment), a few textile and ginning plants, and Da Afghanistan Bank (1938) [A4, A5, A6, A7]; the war cut off machinery and stopped further building [A8]. The mod carries grain farming and most herding through subsistence output, so the proposal adds the commercial side: karakul and wool flocks, the fruit gardens, Kunduz cotton, the Baghlan sugar mill, carpets, the two banks and the bazaar towns.

The mod's states, read by their hubs: **STATE_KABUL** = Kabul, Ghazni, Jalalabad (with the Koh-i-Daman and the Kohistan north of the capital); **STATE_BALKH** = Mazar-i-Sharif, Kunduz, Maimana, Faizabad (the karakul and cotton north, Baghlan and Pul-i-Khumri assumed in it); **STATE_HERAT** = Herat, Farah; **STATE_KANDAHAR** = Kandahar, Girishk; **STATE_CENTRAL_HIGHLANDS** = Bamian and the Hazarajat; **STATE_NORTHERN_BALUCHISTAN** = Chakhansur and the lower Helmand. AFH's small share of `STATE_TAJIKISTAN` (shared with RUS) gets nothing: 10,000 spare workers and 8 barracks.

## 1. Summary

- Gap to close: **3,670,607** game money a year (data pack).
- Proposed net gain: **3,377,419** (**92.0%** of the gap, inside the 90-110% window).
- Levels added: **61**; jobs added: **501,000**.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 15 | 1,247,070 | 36.9% |
| `building_vineyard` | 11 | 1,028,918 | 30.5% |
| `building_livestock_ranch` | 26 | 647,998 | 19.2% |
| `building_textile_manufactories` | 3 | 194,814 | 5.8% |
| `building_cotton_plantation` | 4 | 124,552 | 3.7% |
| `building_banks` | 1 | 103,938 | 3.1% |
| `building_food_industry` | 1 | 30,129 | 0.9% |
| **total** | **61** | **3,377,419** | |

Largest sectors: bazaar and caravan trade of the four cities (`service_sectors`, 37%), the fruit gardens of Kandahar, Kabul and Herat (`vineyard`, 31%: grapes and raisins, with the other orchard fruit and nuts folded in), the karakul and wool flocks (`livestock_ranch`, 19%, nearly half of it in the north), then carpets, Kunduz cotton, the banks and the Baghlan sugar factory. Without commerce the historical additions reach 2.13 M, 58% of the gap.

Not represented: karakul as a distinct product (the mod has no fur good; the flocks are `livestock_ranch`); the Kabul, Jabal-us-Siraj and Chak-i-Wardak power stations (no `building_hydroelectric_power_plant` cap in `STATE_KABUL`); coal at Karkar near Pul-i-Khumri (not confirmed as worked in 1946, left out although `STATE_BALKH` has a coal cap of 14); the state's Kabul workshops (arsenal, the government's small factories), for which no source was found; the Helmand valley works, begun only in 1946 by Morrison-Knudsen (not confirmed, and construction is not an economy of its own in the mod).

## 2. Additions

"Merge" means AFH already has this building in this state: the applier raises the existing entry's levels.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_BALKH | `building_livestock_ranch` | 12 (merge: 2 -> 14) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 299,076 | Karakul sheep of the northern plains (Maimana, Andkhoy, Aqcha, Mazar-i-Sharif): karakul skins the most valuable export, and wool | high (activity) / medium (size) | A1, A2 |
| STATE_KANDAHAR | `building_livestock_ranch` | 4 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 99,692 | Pashtun and Kuchi nomad flocks of the south: wool, ghee, hides, live sheep to India | medium | GK |
| STATE_HERAT | `building_livestock_ranch` | 3 (merge: 1 -> 4) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Herat and Badghis flocks, wool and some karakul | medium | A1, GK |
| STATE_CENTRAL_HIGHLANDS | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Hazarajat sheep and goats, and the summer pastures of the Kuchi nomads | medium | GK |
| STATE_KABUL | `building_livestock_ranch` | 2 (merge: 1 -> 3) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Flocks round Ghazni and the eastern hills | medium | GK |
| STATE_NORTHERN_BALUCHISTAN | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Baluch herders of Chakhansur and the lower Helmand | low | GK |
| STATE_KANDAHAR | `building_vineyard` | 4 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 374,152 | Kandahar grapes, raisins and pomegranates, the main fruit export to British India | high (activity) / low (size) | A3, GK |
| STATE_KABUL | `building_vineyard` | 4 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 374,152 | Vineyards and orchards of the Koh-i-Daman and Kohistan north of Kabul, Jalalabad fruit | medium (activity) / low (size) | A3, GK |
| STATE_HERAT | `building_vineyard` | 3 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Herat valley grapes, raisins and melons | medium (activity) / low (size) | A3, GK |
| STATE_BALKH | `building_cotton_plantation` | 3 | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,414 | Kunduz cotton, organised by the Spinzar company (founded 1935) and sold mostly to the Soviet Union | high (activity) / medium (size) | A3, A6 |
| STATE_HERAT | `building_cotton_plantation` | 1 (merge: 1 -> 2) | pm_traditional_growing_cotton_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 31,138 | Herat cotton | low | GK |
| STATE_BALKH | `building_textile_manufactories` | 2 | pm_tailored_garments pm_no_automation | financial district | 129,876 | Turkmen and Uzbek carpet weaving of the north (Andkhoy, Aqcha, Mazar-i-Sharif), cotton ginning and the first Pul-i-Khumri textile works | medium (carpets) / low (mill) | A8, GK |
| STATE_HERAT | `building_textile_manufactories` | 1 | pm_tailored_garments pm_no_automation | financial district | 64,938 | Herat carpets and bazaar weavers | low | GK |
| STATE_BALKH | `building_food_industry` | 1 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 30,129 | Baghlan sugar factory, founded 1940 with German investment, the first of its kind in the country | medium | A7 |
| STATE_KABUL | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Bank-i-Milli Afghan (1931-33, Zabuli's bank, which led the new companies) and Da Afghanistan Bank (1938), both in Kabul | high (activity) / medium (size) | A4, A5 |
| STATE_KABUL | `building_service_sectors` | 7 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 581,966 | Kabul bazaar, the capital's trade and the motor road to Peshawar and British India | medium | A2, GK |
| STATE_KANDAHAR | `building_service_sectors` | 3 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Kandahar, the fruit and wool market on the road to Quetta (Chaman railhead) | medium | GK |
| STATE_BALKH | `building_service_sectors` | 3 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Mazar-i-Sharif and Kunduz: karakul and cotton trade with the Soviet border | medium | A1, A3, GK |
| STATE_HERAT | `building_service_sectors` | 2 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Herat bazaar on the roads to Persia and Soviet Turkmenistan | medium | GK |
| **total** | | **61** | | | **3,377,419** | | | |

Notes on the table:
- **Fruit** is put in `building_vineyard`, the only fruit building the mod has; the orchards' apricots, pomegranates, melons, almonds and pistachios are folded in with the grapes and raisins. The 11 levels carry 31% of the gain; their size rests on fruit being one of the two main export groups, not on a count.
- **Carpets** are put in `building_textile_manufactories` (pm_tailored_garments outputs clothes): the mod has no carpet good or building.
- **Owner**: the Bank-i-Milli was a private bank with state powers and Spinzar a private company at the start, so both stay with `financial district` and `manor house`; Da Afghanistan Bank was the state bank, folded into the same bank row.

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_KABUL | 560,000 | 392,000 | 132,000 | 23.6% | yes |
| STATE_BALKH | 470,000 | 329,000 | 157,000 | 33.4% | yes |
| STATE_CENTRAL_HIGHLANDS | 200,000 | 140,000 | 18,000 | 9.0% | yes |
| STATE_HERAT | 180,000 | 126,000 | 88,000 | 48.9% | yes |
| STATE_KANDAHAR | 180,000 | 126,000 | 94,000 | 52.2% | yes |
| STATE_NORTHERN_BALUCHISTAN | 130,000 | 91,000 | 12,000 | 9.2% | yes |
| **total** | 1,720,000 | | **501,000** | 29.1% | |

Jobs per level from `building_values_cwp2.md`: service, textile, plantation and vineyard 10,000; livestock 6,000; food 5,000.

### Capped resources

No capped building (mine, fishing wharf, oil rig) is proposed.

### Arable land and arable resources (`map_data/state_regions/09_central_asia.txt`)

Farms, plantations, ranches and logging camps count against `arable_land`; every added type is in the state's `arable_resources`. AFH is the only owner with buildings in these state regions (RUS shares only `STATE_TAJIKISTAN`, which gets nothing).

| state | arable_land | levels already there | added | total | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_KABUL | 203 | 3 (logging 2, livestock 1) | 6 | 9 | livestock, vineyard: yes | yes |
| STATE_BALKH | 145 | 4 (livestock 2, logging 1, tea 1) | 15 | 19 | livestock, cotton: yes | yes |
| STATE_HERAT | 91 | 2 (cotton 1, livestock 1) | 7 | 9 | livestock, vineyard, cotton: yes | yes |
| STATE_KANDAHAR | 93 | 1 (wheat 1) | 8 | 9 | livestock, vineyard: yes | yes |
| STATE_CENTRAL_HIGHLANDS | 88 | 1 (tea 1) | 3 | 4 | livestock: yes | yes |
| STATE_NORTHERN_BALUCHISTAN | 24 | 0 | 2 | 2 | livestock: yes (the only type) | yes |

## 5. Unverified facts and assumptions

**Not checked against a source in this session (GK):**
- No 1946 trade or production statistics were found. Karakul as the most valuable export rests on 1948 sources [A1, A2]; a German source's claim of 100 M dollars of karakul exports in 1946 [A9] could not be corroborated and is not used for sizing.
- Fruit as the second export group, mostly to British India, is supported only in general terms [A3]; the split between Kandahar (4), Kabul (4) and Herat (3) is a judgement.
- Bank-i-Milli's founding year is given as 1931, 1932 or 1933 in different sources [A4, A5]; Da Afghanistan Bank 1938 [A5].
- The Pul-i-Khumri textile works: a source dates the factory to about 70 years before an undated news article and gives it 7,000 employees at its height [A7]; whether it worked in 1946 was not established, hence the low certainty and only a share of one level.
- Kuchi and Pashtun nomad flocks, Hazarajat herds, Baluch herders, Herat cotton and Herat carpets: general knowledge.
- Kandahar's trade through the Chaman railhead to Quetta and Kabul's motor road to Peshawar: general knowledge.

**Mapping assumptions:**
- Baghlan and Pul-i-Khumri are taken to lie in `STATE_BALKH` (its hubs are Mazar-i-Sharif, Kunduz, Maimana and Faizabad); the Koh-i-Daman and Kohistan in `STATE_KABUL`.
- `STATE_NORTHERN_BALUCHISTAN` has no AFH block in `common/history/buildings`; the applier creates one (the dry check confirms it handles this).
- Owners as rule 7 of the brief: herds and gardens `manor house`, the rest `financial district`. No state enterprise is proposed; the Baghlan sugar factory might be `country` if it was state-run, which was not established.

**Existing 1946 entries that look unhistorical (not changed here):** a tea plantation in `STATE_BALKH` and one in `STATE_CENTRAL_HIGHLANDS` (Afghanistan grew no commercial tea); two logging camps in `STATE_KABUL` (the Kunar and Paktia forests were worked, but they lie east and south of Kabul).

## Review notes (2026-11-28)

An independent review found this proposal sound with fixes. Changes made after it, by the main session:

- The fruit gardens as `building_vineyard` (11 levels, 31% of the gain, 110,000 jobs) are the largest substitution and rest on "fruit was the second export group": their size is **low certainty**. Trimming to 8 levels and moving the difference to commerce or herds is an option for the lead.
- Baghlan sugar: the founding date is disputed (1938, 1940 or 1941 by source); Bank-i-Milli was the principal owner, with German technical help. The row's medium certainty and `financial district` owner stand.
- Possibly missing: the Jabal-us-Siraj textile mill (1930s; from memory, not checked) in STATE_KABUL.

## Sources

- [A1] Wikipedia, "1948 in Afghanistan" (the falling price of karakul lambskins, the most valuable of the country's exports, unbalanced trade), https://en.wikipedia.org/wiki/1948_in_Afghanistan
- [A2] CIA FOIA reading room, 1948 report on Afghanistan (export of karakul skins provides foreign exchange for essential imports and for motor transport), https://www.cia.gov/readingroom/print/2012591 (read through a search summary; the print page did not return the document)
- [A3] Wikipedia, "Economic history of Afghanistan" (1930s development programme, banks; Spinzar of Kunduz a large cotton supplier, mostly exported to the Soviet Union; fruit mainly exported to British India), https://en.wikipedia.org/wiki/Economic_history_of_Afghanistan
- [A4] Wikipedia, "Abdul Majid Zabuli" (Bank-e-Meli Afghan from cotton-trade capital, 1931; the Ashami company 1932), https://en.wikipedia.org/wiki/Abdul_Majid_Zabuli
- [A5] Encyclopaedia Iranica, "Economy xi: in modern Afghanistan" (Bank-e Melli and D'Afghanestan Bank founded 1932 and 1938; private manufacturing plants under Bank-e Melli's lead), https://www.iranicaonline.org/articles/economy-xi-in-modern-afghanistan (search summary; direct fetch refused)
- [A6] Afghan Ministry of Finance, on the Spinzar Kunduz corporation (founded 1935), https://www.mof.gov.af/en/node/3890 (search summary)
- [A7] Pajhwok Afghan News, on the Baghlan sugar factory (founded 1940 with German investment, the first of its kind) and the Pul-i-Khumri textile factory, https://pajhwok.com/2025/01/23/baghlan-sugar-factory-resumes-operation-after-a-long-hiatus/ (search summary)
- [A8] UNIDO document on Afghan industry (cotton ginning, sugar and textile factories were established, then the Second World War stopped the movement for want of machinery), https://downloads.unido.org/ot/46/84/4684501/00001-10000_01690.pdf (search summary)
- [A9] Bundeszentrale für politische Bildung, "Das traditionelle Handwerk Afghanistans" (claim of 100 M dollars from karakul in 1946; not used), https://www.bpb.de/themen/asien/afghanistan-das-zweite-gesicht/150913/das-traditionelle-handwerk-afghanistans
- GK: general historical knowledge, not checked against a source in this session (see section 5).
