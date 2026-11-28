# Proposal: 1946 buildings to add for HKN (Hong Kong)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_HKN.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: HKN is the British colony of Hong Kong, which in the mod owns one province (`xB03161`, the port province) of `STATE_SHAOZHOU` as a treaty port; the rest of the state region belongs to ROC (`common/history/states/00_states.txt`). The colony's own *Annual Report for 1946* [H1] is the main source. Its population was back to about 1,600,000 by late 1945; trade in 1946 was HK$933.5 M of imports and HK$765.6 M of exports, and by the year's end it ran at HK$194 M a month against about HK$100 M before the war, about half of pre-war volume. Industry was still crippled after the Japanese occupation (December 1941 to August 1945): 903 factories and workshops were working at the end of 1946 against about 1,200 in 1941, and at full operation they would have employed about 30,000 workers against about 90,000 in 1941; the ten dockyards had 5,000-7,000 workers against 12,000-15,000 before the war; the sugar refinery was out of action; knitting had practically stopped; weaving had 90 of its 150 pre-war factories working [H1]. The Shanghai spinners who built Hong Kong's cotton industry came from 1947 on [H2], after the start date. So the 1946 economy outside the existing buildings was the entrepôt: the harbour, the trading houses (hongs) and Chinese merchants, the note-issuing and exchange banks, and the utilities. The proposal adds those, plus the few industries the report names, and stops where the workforce rule binds.

## 1. Summary

- Gap to close: **2,684,194** game money a year.
- Net gain proposed: **2,389,311** (**89.0% of the gap**; just below the 90-110% window, see below).
- Levels added: 28; jobs added: 266,000 (68.2% of the spare workforce of 390,000; the rule's limit is 273,000).

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 18 | 1,496,484 | 62.6% |
| `building_banks` | 6 | 623,628 | 26.1% |
| `building_telecommunications` | 1 | 83,138 | 3.5% |
| `building_textile_manufactories` | 1 | 64,938 | 2.7% |
| `building_combustion_plant` | 1 | 62,369 | 2.6% |
| `building_cement_plants` | 1 | 58,754 | 2.5% |
| **total** | **28** | **2,389,311** | **89.0% of the gap** |

Largest sectors: entrepôt commerce, shipping agencies, wholesale and harbour work (63% of the gain), banking and exchange (26%), the telephone company, the two electricity companies, the Kowloon cement works and the reopening weaving factories.

### Why the proposal stops at 89%

- **The workforce rule binds.** The state's spare workforce is 390,000, so the limit is 273,000 added jobs; the proposal uses 266,000. The remaining 7,000 jobs fit no further level of the buildings used except cement-type buildings, and Hong Kong had no second cement works.
- **Industry was not there to add.** The existing 1946 history already gives HKN a shipyard, food, textile, paper, oil refinery, pharmaceutical, motor and tank-factory level (about 70,000 industrial jobs), more than the 30,000 factory workers the 1946 report expected at full operation [H1]. Adding more industry would invent it (rule 1). A further shipyard level is left out for the same reason: one level (10,000 jobs) already exceeds the 5,000-7,000 dockyard workers of 1946.
- **Fishing is full.** Hong Kong's fisheries were recovering fast (over 56,000 fisherfolk and 5,000 junks by December 1946 [H1]), but `STATE_SHAOZHOU`'s `building_fishing_wharf` cap of 10 is used by ROC's 10 levels.
- Commerce and banking carry 89% of the proposal, which is the entrepôt economy the report describes; the remaining 11% is industry and utilities.

## 2. Additions

"Merge" means HKN's part of `STATE_SHAOZHOU` already has this building in `common/history/buildings/11_east_asia.txt`: raise its `levels=` instead of adding a second `create_building`. PMs are the 1946 norm from `building_values_cwp2.md`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_SHAOZHOU | `building_service_sectors` | 18 (merge: 1 -> 19) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,496,484 | Entrepôt trade through Victoria Harbour (HK$1,699 M of trade in 1946, about half pre-war volume and rising to HK$194 M a month by December), British hongs and Chinese merchant houses, shipping agencies, lighterage, godowns, retail in Victoria and Kowloon | medium | H1 |
| STATE_SHAOZHOU | `building_banks` | 6 (merge: 2 -> 8) | pm_traditional_financial_services | financial district | 623,628 | Note-issuing banks (Hongkong and Shanghai Banking Corporation, Chartered Bank, Mercantile Bank of India), authorised exchange banks (Bank of China, Bank of Communications, Chase Bank and others), Chinese native banks and the gold and exchange market serving the China trade | medium | H1, H3 |
| STATE_SHAOZHOU | `building_telecommunications` | 1 | pm_copper_lines pm_operator_switchboard | financial district | 83,138 | Hong Kong Telephone Company; Cable and Wireless's cable and radio links | medium | H1 |
| STATE_SHAOZHOU | `building_textile_manufactories` | 1 (merge: 1 -> 2) | pm_tailored_garments pm_no_automation | financial district | 64,938 | Cotton weaving: 90 of the 150 pre-war weaving factories (25,000 workers before the war) running at the end of 1946, short of yarn until Japanese yarn arrived in December; textile and piece-goods exports HK$128 M | medium | H1 |
| STATE_SHAOZHOU | `building_combustion_plant` | 1 | pm_coal_fired_plant | financial district | 62,369 | Hongkong Electric Company (Hong Kong Island) and China Light and Power Company (Kowloon), coal-fired stations back in service after the occupation | medium | H1 |
| STATE_SHAOZHOU | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Green Island Cement Company's works at Hok Un, Kowloon (kilns since about 1899), supplied with the local magnetite mine's whole output in 1946 | medium | H1, H4 |
| **total** | | **28** | | | **2,389,311** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_SHAOZHOU (HKN's part) | 390,000 | 273,000 | 266,000 | 68.2% | yes |

Jobs: services, banks, telecommunications, textile 10,000 a level; power plant 5,000; cement 1,000. The data pack rounds the spare workforce to 0.39 M; if the exact figure is below 380,000, drop one `service_sectors` level (gain 2,306,173, 85.9%).

### Capped and arable resources

No farm, plantation, ranch, logging camp, mine or fishing wharf is added. For the record, `STATE_SHAOZHOU` (`map_data/state_regions/11_east_asia.txt`, pristine copy): `building_fishing_wharf` cap 10, used 10 (ROC), so none can be added; `building_iron_mine` cap 36, used 1 (HKN); `arable_land` 275, used 11 (HKN 9, ROC 2).

### Technologies

All buildings used are unlocked for HKN in `owner_techs_1946.json`: `service_sectors` (modern_urbanism), `banks` (economic_science), `telecommunications` (telephone), `combustion_plant` (mass_electrification), `textile_manufactories`, `cement_plants` (industrial_revolution).

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- No employment figure for commerce, the harbour or banking in 1946 was found. The service and bank levels (240,000 jobs) are sized to the gap within the workforce rule, not to a count; they overstate banking employment in particular (eight levels are 80,000 jobs). The report [H1] was read in two of its three parts; the last third (finance, commerce, communications) was not read.
- The HK$1,699 M trade total is the sum of the report's import and export figures, which exclude government-sponsored cargo.
- Native banks and the gold market [H3] are named from the HKU thesis's abstract and GK, not from 1946 figures.
- Green Island Cement's Hok Un works: founding dates differ between sources (1887, 1889, 1890; Hok Un kilns 1899 or 1900) [H4]; the 1946 report says only "the local cement works" [H1]. The postwar restart date was not found.
- Cable and Wireless in the telecommunications row is GK.

**Mapping and ownership assumptions:**
- HKN's one province in `STATE_SHAOZHOU` stands for the whole colony (Hong Kong Island, Kowloon, the New Territories); its 1.63 M pops match the report's 1.6 M.
- Every addition is private (`financial district`): the banks, the utilities and the cement company were private British or Chinese firms.

**Existing 1946 entries that look unhistorical (not changed here):** tank factory 1, motor industry 1, pharmaceutical industry 1 and oil refinery 1 (Hong Kong had oil depots, not a refinery, GK), and tea, tobacco and banana plantations. They already carry part of the model GDP; removing them would widen the gap and is a decision for the team.

## Sources

- [H1] Hong Kong Government, *Annual Report on Hong Kong for the Year 1946* (population, trade, factories and workers, dockyards, weaving, knitting, ginger, matches, rubber shoes, sugar refinery, utilities, banks, fisheries, mines), transcribed at https://www.histsyn.com/2023/01/EYB1946.html
- [H2] Hong Kong Memory, "Dockyards of Hong Kong" (shipbuilding at 30-40% of pre-war by 1946) and postwar industry (embargo and Shanghai industrialists shifting the economy to manufacturing): https://www.hkmemory.hk/collections/Dockyards/History/Dockyard_Development/index.html
- [H3] University of Hong Kong thesis on Hong Kong's financial arrangements and entrepôt trade, 1945-1950 (abstract only): https://hub.hku.hk/handle/10722/325768
- [H4] Wikipedia, "Green Island Cement": https://en.wikipedia.org/wiki/Green_Island_Cement ; Industrial History of Hong Kong, "Green Island Cement Company during World War Two": https://industrialhistoryhk.org/?p=5104
- GK: general historical knowledge, not checked against a source in this session.
