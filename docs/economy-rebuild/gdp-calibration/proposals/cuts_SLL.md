# Cuts proposal: SLL (Somaliland), 1946 buildings

Status: proposal for the mod team, not applied; written 2026-11-28 from `cuts_datapack_SLL.md`.

Method: SLL's territory in the mod was identified from its country history, the state split in `common/history/states/00_states.txt`, its pops and the subject relationships. Each data-pack entry was then compared with what is known of that territory's economy around 1946. Anything the territory did not have (factories, plantation crops it did not grow, mines, a refinery, a railway, a university) is cut to 0. Real sectors that the mod has at far too large a scale (the port, fishing) are cut to the smallest level that remains. The pastoral, trading and administrative entries are kept. The ratio before and after comes from `python cuts.py check SLL`. Most of the history here is general knowledge that was not checked against a contemporary source; see section 3.

## 1. Summary

**Territory.** SLL is the **British Somaliland Protectorate** (today Somaliland). It is one of two owners of the mod's `STATE_SOMALILAND`. The other is SML (Somalia: the former Italian Somalia, under British military occupation in 1946, with its own market). SLL holds 34 of that state's 123 provinces (SML 89; `common/history/states/00_states.txt`, review 2026-11-28), including its port province. Its pops are 0.59 M (450,777 Somali, 138,388 Oromo). It is a protectorate of the overlord in `common/history/diplomacy/00_subject_relationships.txt`. The Juba and Shebelle plantations, Mogadishu and Kismayu belong to SML and are not part of this proposal.

**Ratio.** Before: **5.66**. After: **2.27** (jobs 426,212 -> 127,950; workforce 235,666). Levels 46 -> 2 in the rows below: 44 levels and 298,262 jobs cut.

| sector | levels cut | jobs cut | entries |
|---|---|---|---|
| manufacturing | 27 | 181,762 | textiles 11, tools 10, food industry 3, oil refineries 2, furniture 1 (all to 0) |
| extraction | 6 | 43,500 | ferroalloy mine 3 (to 0), fishing wharf 3 (4 -> 1) |
| plantations | 4 | 36,000 | tea 3, coffee 1 (to 0) |
| infrastructure | 5 | 30,000 | railway 4 (to 0), port 1 (2 -> 1) |
| power | 1 | 5,000 | combustion plant (to 0) |
| government | 1 | 2,000 | university (to 0) |

**The 1946 economy.** British Somaliland was one of the poorest territories in the world. Almost all of its people were nomadic pastoralists herding camels, sheep and goats. Its exports were live animals, mainly to Aden ("Aden's butcher's shop" [W1]), with hides and skins, ghee and aromatic gums (frankincense and myrrh) [GK]. Some rain-fed sorghum was grown on the north-western plateau around Hargeisa, Gabiley and Borama [GK]. Berbera was the main port, and its customs dues paid much of the administration. The whole 1947 administrative budget was £213,139, with British grants-in-aid covering the rest [W1]. The capital had moved from Berbera to Hargeisa in 1941 [W1]. There was no railway: in 1945 officials considered building one and decided against it [W1]. The protectorate had no factories, mines, refinery or university [GK]. Oil exploration began only later [GK, W2].

**Kept, and why.**
- Livestock ranch 3: pastoralism is the economy.
- Millet farm 1: sorghum on the north-western plateau.
- Port 1: Berbera.
- Fishing wharf 1: small coastal fishing.
- Service sectors 1: the livestock and import trade of Berbera and Hargeisa, and lorry transport.
- Trade center 3: Berbera traders.
- Barrack 1: a locally raised force, the Somaliland Camel Corps or its successor.
- Not cuttable under the brief: retail 10, school, hospital, police station, government administration, construction sector.

**Why the target is not reached.** With every allowed entry cut to 0, including the real ones, the ratio would still be **1.31**. With every non-historical entry cut but port and fishing kept at one level each and everything else above retained, the floor is **1.85**. The remainder comes mainly from `building_retail` (10 levels, 60,000 jobs, 325,000 value added a year: more than the whole target of 281,432). That entry is generated from urbanization by another step, and this proposal may not cut it. The history runs out here, so the proposal stops at 2.27. This proposal does not cut the service sector or the combustion plant to 0 for the sake of the number. (The combustion plant is cut because a 5,000-job power station is not historical, not to reach the target.) Getting closer to 1.0-1.2 needs the retail step to give SLL far fewer levels. Ten retail levels for a nomadic population of 0.59 M looks like an artefact of the urbanization input, and that is for the owner of that step to decide.

## 2. Cuts

| state | building | levels now | levels after | reason | certainty | source |
|---|---|---|---|---|---|---|
| STATE_SOMALILAND | `building_textile_manufactories` | 11 | 0 | No textile mills in the protectorate; cloth was imported through Berbera and Zeila | medium | GK |
| STATE_SOMALILAND | `building_tool_manufactories` | 10 | 0 | No metalworking industry; tools were imported or made by local smiths | medium | GK |
| STATE_SOMALILAND | `building_food_industry` | 3 | 0 | No food-processing plant is known; ghee and dried meat were household and pastoral products, counted as subsistence | medium | GK |
| STATE_SOMALILAND | `building_oil_refineries` | 2 | 0 | No refinery and no oil production; exploration wells were drilled only from the 1950s and found no producing field | medium | GK, W2 |
| STATE_SOMALILAND | `building_furniture_manufactories` | 1 | 0 | No furniture industry | medium | GK |
| STATE_SOMALILAND | `building_tea_plantation` | 3 | 0 | Tea was not grown in the protectorate (semi-arid lowlands and plateau, no plantation agriculture) | medium | GK |
| STATE_SOMALILAND | `building_coffee_plantation` | 1 | 0 | No commercial coffee; the region's coffee is Harar, in Ethiopia | medium | GK |
| STATE_SOMALILAND | `building_ferroalloy_mine` | 3 | 0 | No chromite or manganese mining is known; mineral working was negligible (today still only simple quarrying) | medium | GK, W2 |
| STATE_SOMALILAND | `building_fishing_wharf` | 4 | 1 | Coastal fishing (Berbera, Zeila and the smaller anchorages) was small-scale and artisanal; one level is the smallest the mod keeps | medium | GK |
| STATE_SOMALILAND | `building_railway` | 4 | 0 | The protectorate never had a railway; a line was considered in 1945 and rejected | high | W1, GK |
| STATE_SOMALILAND | `building_port` | 2 | 1 | Berbera was the one real port, handling the livestock trade to Aden; Zeila was minor | medium | W1, GK |
| STATE_SOMALILAND | `building_combustion_plant` | 1 | 0 | At most small diesel generating sets in Hargeisa and Berbera, far below a 5,000-job power station | low | GK, W1 |
| STATE_SOMALILAND | `building_university` | 1 | 0 | No university or college in 1946; higher education meant study abroad (the first university in today's Somaliland was founded decades later) | medium | GK |

## 3. Unverified facts and assumptions

- **Not checked against a source (GK):** the export mix (live animals, hides and skins, ghee, frankincense and myrrh), sorghum growing around Hargeisa, Gabiley and Borama, the absence of factories, mines, a refinery and a university, the small scale of fishing, Zeila's minor role, and when oil exploration began. No British annual colonial report for Somaliland of 1946-1950 was consulted. Those reports would be the right source to confirm the export figures and any power station.
- **Power.** The Berbera caption on Wikipedia, without a source, says the British built a power station there (and an aerodrome, a hospital and a broadcasting service), without a date [W1]. If it existed in 1946, it was a small diesel plant. Hence the low certainty on that row.
- **Barrack.** It is kept as the local force. The Camel Corps was disbanded or evacuated after the Italian invasion of 1940 [W1]. Which unit garrisoned the protectorate in 1946 (often given as the Somaliland Scouts) was not checked.
- **Service sectors, trade center, livestock ranch, millet farm.** These are kept as plausible, but their sizes were not checked against figures. The livestock ranch's 14,400 jobs may overlap with pastoral subsistence.
- **Territory.** It is read from the mod's files: the SML/SLL province split of `STATE_SOMALILAND`, the protectorate pact and the pops. I assume the 34 SLL provinces are the British protectorate and the 89 SML provinces Italian Somalia (and in this state perhaps the Ogaden). The split itself was not checked on the map.
- **Mod text.** The port hub name of the state is "Maghrebia" in `localization/english/replace/map/cwp_map_names_l_english.yml` (vanilla: Berbera). This looks wrong for this coast and should be checked by the map thread. This proposal does not change it.
- **Target.** The proposed cuts reach 2.27, not 1.0-1.2. The rest of the gap is mainly the retail entry, which this proposal may not cut (section 1).

## Sources

- **W1**: Wikipedia, "British Somaliland", https://en.wikipedia.org/wiki/British_Somaliland (read 2026-11-28). Used for: the capital at Hargeisa from 1941; Berbera as the main port whose customs funded the administration; the 1947 budget of £213,139; "Aden's butcher's shop"; the 1945 decision against a railway; the unsourced Berbera caption about a power station.
- **W2**: Wikipedia, "Economy of Somaliland", https://en.wikipedia.org/wiki/Economy_of_Somaliland (read 2026-11-28). Used for: oil exploration licences only from 2012, and mining today limited to simple quarrying.
- **GK**: general knowledge of the author, **not checked against a source**.
- **Mod files** used to identify the territory: `common/history/countries/SLL - Somaliland.txt`, `common/history/states/00_states.txt` (`s:STATE_SOMALILAND`), `common/history/pops/04_subsaharan_africa.txt`, `common/history/diplomacy/00_subject_relationships.txt`, `localization/english/replace/map/countries_l_english.yml`.

Certainty (review 2026-11-28: "high" lowered to "medium" where the only sources are general knowledge or a work not read): 6 rows.
