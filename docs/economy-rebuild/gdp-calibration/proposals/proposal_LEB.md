# Proposal: 1946 buildings to add for LEB (Lebanon)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_LEB.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: LEB is the Lebanese Republic of 1946 (independent since 1943, last French troops gone in 1946), one mod state, `STATE_LEBANON` (`common/history/states/00_states.txt`, sole owner). Lebanon's economy was already then a services economy: Beirut was the main port of the Levant with transit trade to Syria, Iraq and the Gulf, a banking centre built around the Banque de Syrie et du Liban (the issuing bank for Syria and Lebanon, a Paribas affiliate) and a summer-resort country for families from Egypt, Palestine, Iraq and Transjordan [L1, L2, L5]. Agriculture and industry together made up only about 31.5% of net national product as late as 1954 [L3]; in 1964 trade alone was 27% of national income [L4]. Modern industry was thin: the Société des Ciments Libanais at Chekka (1929), the small Tripoli refinery at the end of the Iraq Petroleum Company's pipeline (1940), textiles, food processing and tobacco [L6, L7]. The proposal sizes those few industries by what is known of them and lets Beirut's commerce, banking and resorts carry the gap, as the history says they did.

## 1. Summary

- Gap to close: **2,389,125** game money a year.
- Net gain proposed: **2,377,784** (**99.5% of the gap**; window 90-110%).
- Levels added: 31; jobs added: 280,000 (44.4% of the state's spare workforce of 630,000).

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 18 | 1,496,484 | 62.9% |
| `building_banks` | 3 | 311,814 | 13.1% |
| `building_hotels` | 2 | 181,876 | 7.6% |
| `building_banana_plantation` | 2 | 103,876 | 4.4% |
| `building_media_industry` | 1 | 85,230 | 3.6% |
| `building_textile_manufactories` | 1 | 64,938 | 2.7% |
| `building_food_industry` | 2 | 60,258 | 2.5% |
| `building_cement_plants` | 1 | 58,754 | 2.5% |
| `building_oil_refineries` | 1 | 14,554 | 0.6% |
| **total** | **31** | **2,377,784** | **99.5% of the gap** |

Largest sectors: commerce and transit trade (Beirut port and souks, Tripoli, Sidon; 63% of the gain), banking (13%), summer-resort tourism in the Mount Lebanon villages (8%), fruit (citrus on the coast, apples in the mountains; `banana_plantation` is the mod's fruit building), the Beirut press, then a small industry: one textile level, two food levels, the Chekka cement works and the Tripoli refinery.

Commerce and services (`service_sectors`, `banks`, `hotels`, `media_industry`) carry 87% of the proposal. That matches the record: services and trade were the bulk of Lebanon's national product [L3, L4]. Without them the historically supported industry and agriculture reach about 12% of the gap.

Not representable: emigrant remittances and Allied wartime spending (income, not a building); silk reeling (largely gone by the 1940s, GK, and no silk building); the Régie des Tabacs cigarette works (no tobacco-processing building; the existing tobacco plantation stays as it is); the IPC pipeline terminal itself (no building; the refinery level stands for the Tripoli installation).

## 2. Additions

"Merge" means `STATE_LEBANON` already has this building for LEB in `common/history/buildings/08_middle_east.txt`: raise its `levels=` instead of adding a second `create_building`. PMs are the 1946 norm from `building_values_cwp2.md`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_LEBANON | `building_service_sectors` | 18 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,496,484 | Beirut port and its transit trade to Syria, Iraq and the Gulf, Beirut souks and wholesale houses, Tripoli and Sidon; trade the largest sector of national income | medium | L2, L3, L4 |
| STATE_LEBANON | `building_banks` | 3 | pm_traditional_financial_services | financial district | 311,814 | Banque de Syrie et du Liban (issuing bank and commercial bank, Paribas group), with French and local private banks in Beirut | medium | L1, L5 |
| STATE_LEBANON | `building_hotels` | 2 | pm_boarding_houses pm_no_hotel_transport pm_no_gambling | financial district | 181,876 | Summer resorts of Mount Lebanon (Sofar, Bhamdoun, Aley: the Grand Sofar Hotel of 1892, the Grand Aley of 1926), filled each summer by families from Egypt, Palestine, Iraq and Transjordan | medium | L2 |
| STATE_LEBANON | `building_banana_plantation` | 2 (merge: 1 -> 3) | pm_traditional_growing_banana_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 103,876 | Fruit: coastal citrus (Sidon, Tripoli) and mountain apples, Lebanon's farm exports | low | L3, GK |
| STATE_LEBANON | `building_media_industry` | 1 | pm_print_and_radio | financial district | 85,230 | Beirut's Arabic and French press (the largest in the Levant) and the radio station | low | GK |
| STATE_LEBANON | `building_textile_manufactories` | 1 | pm_tailored_garments pm_no_automation | financial district | 64,938 | Cotton and silk weaving workshops and mills of Beirut and Mount Lebanon, grown under wartime import scarcity | low | L3, GK |
| STATE_LEBANON | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Flour mills, olive-oil presses, soap, confectionery and fruit packing (Beirut, Tripoli, Sidon) | low | L3, GK |
| STATE_LEBANON | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Société des Ciments Libanais, Chekka (incorporated 1929), output reported at about 100,000 tons by 1940 | high (works) / medium (output) | L6 |
| STATE_LEBANON | `building_oil_refineries` | 1 | pm_thermal_distillates pm_no_refinery_process_controls pm_no_hydrogen_processing pm_no_automation | financial district | 14,554 | Tripoli refinery (1940), a small topping plant at the Tripoli terminal of the Iraq Petroleum Company's Kirkuk pipeline | medium | L7 |
| **total** | | **31** | | | **2,377,784** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_LEBANON | 630,000 | 441,000 | 280,000 | 44.4% | yes |

Jobs: services, banks, hotels, plantation, textile 10,000 a level; media 8,000; food 5,000; cement, refinery 1,000.

### Capped and arable resources

`STATE_LEBANON` (`map_data/state_regions/08_middle_east.txt`, pristine copy): `arable_land = 34`; `arable_resources` include `building_banana_plantation`; caps `building_coal_mine = 44`, `building_fishing_wharf = 5`. LEB is the only owner in the state region.

| state | resource | limit | already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_LEBANON | arable land (farms, plantations, ranches, logging) | 34 | 3 (tobacco 1, banana 1, livestock 1) | 2 | 5 | yes |
| STATE_LEBANON | `building_fishing_wharf` cap | 5 | 1 | 0 | 1 | yes |

No mine is added: the state's only mine cap is coal, and Lebanon mined no coal of note in 1946 (GK).

### Technologies

Every building used is unlocked for LEB in `owner_techs_1946.json`: `service_sectors` and `hotels` (modern_urbanism), `banks` (economic_science), `media_industry` (radio), `textile_manufactories`, `food_industry`, `cement_plants` (industrial_revolution), `oil_refineries` (petroleum_refining); the plantation needs none.

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- No 1946 sector breakdown was found. Albert Badre's national income estimates for about 1948-1950 are the contemporary source and were not reached; the shares used are from 1954 [L3] and 1964 [L4]. The split between services (18), banks (3) and hotels (2) is a sizing judgement on that basis.
- The number of banks in Beirut in 1946 was not found. Only the Banque de Syrie et du Liban is sourced [L5]; "French and local private banks" is GK.
- Summer tourism in the 1940s: the sources [L2] describe the interwar pattern and the resort hotels; no 1946 visitor figure was found. 1946 summer visitors from Palestine and Egypt are assumed to have resumed after the war.
- The 100,000 tons of cement in 1940 comes from a fragmentary search excerpt of [L6]; one passage there dates the first kiln to 1931 instead of 1929.
- Whether the Tripoli topping plant was built by a French company and later sold to IPC [L7] is not settled; ownership as `financial district` either way.
- Textiles, food processing, fruit exports and the press are GK; each is kept small (low certainty). The fruit row is the least certain: the mod has no citrus or apple building, `banana_plantation` (output fruit) stands for both.
- The Maddison target (3,410 a head) puts Lebanon above Palestine's 1946 neighbours; the proposal closes the gap as the data pack gives it and does not question the target.

**Mapping and ownership assumptions:**
- `STATE_LEBANON` (1.24 M pops) is the whole republic: Beirut, Mount Lebanon, Tripoli, Sidon, the Bekaa and the south.
- All non-farm additions are private (`financial district`): the Banque de Syrie et du Liban was a private French-controlled bank, the cement company and the refinery were private or foreign concessions.

**Existing 1946 entries:** tobacco 1 (the Régie's leaf), banana 1, fishing 1, livestock 1, port 1, barracks 1 are kept; the banana level is merged into.

## Sources

- [L1] Wikipedia, "Banque de Syrie et du Liban" (successor of the Imperial Ottoman Bank's Levant business from 1919, named BSL in 1939, issuing bank for Syria and Lebanon from 1920, commercial and central bank in one): https://en.wikipedia.org/wiki/Banque_de_Syrie_et_du_Liban ; BNP Paribas history, "Banque de Syrie et du Liban, the financial arm of Paribas in the Levant": https://histoire.bnpparibas/en/banque-de-syrie-et-du-liban/
- [L2] Summer resorts: Les Clés du Moyen-Orient, "Brève histoire de l'industrie touristique au Liban" (Sofar, Bhamdoun, Aley "golden triangle", Egyptian, Jordanian, Palestinian and Iraqi families): https://www.lesclesdumoyenorient.com/Breve-histoire-de-l-industrie-touristique-au-Liban-de-la-fin-du-XIXe-a-aujourd.html ; Lebanese embassy (Washington), "The Economy" (Beirut the leading Arab port of the eastern Mediterranean after the Second World War, free zone for re-exports): https://www.lebanonembassyus.org/?p=475 ; Britannica, "Lebanon: Trade" (Beirut free zone and transit storage): https://www.britannica.com/place/Lebanon/Trade . The Grand Sofar (1892) and Grand Aley (1926) dates were seen in search excerpts only.
- [L3] World Bank, economic report on Lebanon, 1950s (agriculture and industry together about 31.5% of net national product in 1954; light industry developed since the war; fruit exports up): https://documents1.worldbank.org/curated/en/606841468266101720/pdf/multi0page.pdf (seen as a search excerpt, not read in full)
- [L4] USGS Minerals Yearbook, Lebanon chapter (national income 1964 LL 2,400 M: trade 27%, agriculture 13%, industry 12%, services 11%): https://search.library.wisc.edu/digital/AMULNQFCJ5WAZY8U/text/AKH4QJX4RMLALG8F (search excerpt)
- [L5] PBS Global Connections timeline (Beirut banking at mid-century): https://www.pbs.org/wgbh/globalconnections/mideast/timeline/text/links/event_617.html ; H. Safieddine, *Banking on the State* (Stanford UP), not consulted: https://www.sup.org/books/middle-east-studies/banking-state/excerpt/excerpt-introduction
- [L6] Société des Ciments Libanais (now Holcim Liban), Chekka, incorporated 1929: Global Energy Monitor, https://www.gem.wiki/Holcim_Chekka_Cement_Plant ; Jadaliyya, "Koura's Land: From Fertile Resource to Raw Material for Cement Factories" (production rising to 100,000 tons in 1940; excerpt): https://www.jadaliyya.com/Details/38475
- [L7] Tripoli refinery established 1940 for Kirkuk crude through the IPC pipeline (Lebanese Directorate General of Oil, https://en.dgo.gov.lb/category/2 ); Qatar Digital Library, Middle East reconstruction file (small topping plant of 1940/41): https://www.qdl.qa/en/archive/81055/vdc_100043455635.0x00003f ; Wikipedia, "Kirkuk–Haifa oil pipeline" (branch to Tripoli): https://en.wikipedia.org/wiki/Kirkuk%E2%80%93Haifa_oil_pipeline
- GK: general historical knowledge, not checked against a source in this session.
