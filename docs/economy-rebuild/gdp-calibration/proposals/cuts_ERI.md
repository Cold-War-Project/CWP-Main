# Proposal: cuts to the 1946 buildings of ERI (Eritrea)

Status: proposal for the mod team, not applied; written 2026-11-28 from `cuts_datapack_ERI.md`.

Method: every entry of the data pack (all in STATE_ERITREA) was compared with what the territory had in 1946 under the British Military Administration (BMA). The main evidence is the BMA's own labour census of June 1944, quoted by Temesgen [T1]: of 188,750 indigenous workers counted, 128,750 were in agriculture or herding, 11,000 worked for the Administration, 9,000 for private firms, 5,000 were merchants and 35,000 were unemployed. The Italian community, the other half of the modern economy, had fallen from 76,000 in 1939 to 38,000 in 1946 [T3]. The modern sector of 1946 therefore employed some tens of thousands at most, against the 243k building jobs of the mod. Entries for activities Eritrea did not have were removed; real activities were kept at one level, or at the number of levels their known scale supports. Ratios are from `python cuts.py check ERI`. Peasant and nomad farming is carried by subsistence output and is not in this table.

## 1. Summary

- **Ratio before and after: 4.82 -> 1.80** (jobs 242,625 -> 131,350; workforce 308,331). Ten rows, levels 24 -> 5.
- **The target band of 1.0-1.2 is not reached by historical cuts.** After the cuts the economy left is the Massawa port, one railway, Asmara's commerce, power, food and brewing, the Tessenei cotton scheme, one level each of commercial grain and livestock farming, one fishery and one small mine, plus the buildings this step may not touch. Each of those existed in 1946; one level of each is already larger than its real workforce (one level of beverage industries is 10,000 jobs, more than the 9,000 Eritreans employed by all private firms in 1944 [T1]), but a level is the smallest unit and removing them would delete a real activity. Further cuts are listed below as options for the mod team, not proposed.
- Levels and jobs cut by sector:

| sector (group) | entries | levels cut | jobs cut | value added cut a year |
|---|---|---|---|---|
| mining (bg_extraction) | ferroalloy mine | 6 | 27,000 | 427,440 |
| ports and railways (bg_infrastructure) | port, railway | 5 | 40,000 | 436,800 |
| plantations (bg_plantations) | sugar, tobacco | 2 | 16,000 | 219,960 |
| fishing (bg_extraction) | fishing wharf | 1 | 10,000 | 46,800 |
| commercial farming (bg_agriculture) | millet farm, livestock ranch | 3 | 10,900 | 65,832 |
| manufacturing (bg_manufacturing) | tool manufactories | 1 | 4,875 | 31,668 |
| higher education (bg_government) | university | 1 | 2,500 | 0 |
| **total** | | **19** | **111,275** | **1,228,500** |

- **The 1946 economy.** Italian Eritrea had been built up for the Ethiopian war and the empire: at the end of Italian rule it counted 2,198 industrial and 2,690 commercial firms, mostly small, and its economy depended on Italian capital, colonial army pay and subsidies [T1]. The British occupation of 1941 broke this: the colonial army was disbanded, industries and infrastructure were dismantled and shipped away as reparations [T1, T2], and only the Allied war effort (US bases at Massawa, Ginda and Gura) gave a short boom, which was over by 1943-1944, when unemployment in Asmara reached 20,000 [T1]. By 1946 the territory had a small urban economy in Asmara and Massawa run largely by the remaining Italians, a railway and port with a few thousand workers (both were large enough to strike in 1949 [T1]), some small gold mines [T4, T5], and a countryside of highland peasants and lowland herders.
- **Kept, and why.** One level each of: `building_port` (Massawa, the territory's port [GK]), `building_railway` (Massawa-Asmara-Keren-Agordat line [GK]; railway strike of 1949 [T1]), `building_service_sectors` (Asmara and Massawa commerce [T1]), `building_combustion_plant` (urban electricity, [GK]), `building_food_industry` and `building_beverage_industries` (Asmara light industry, the Asmara brewery [GK]), `building_cotton_plantation` (Tessenei cotton scheme [GK]), `building_nonferrous_mine` (gold mining, still working in the 1940s [T5]), `building_fishing_wharf` (Red Sea coastal fishing [GK]), `building_millet_farm` and `building_livestock_ranch` (Italian concession farms and market herding [GK]). Not touched by rule: hospital, school, police station, government administration, retail, construction sector. `building_barrack` and `building_naval_administration` (the garrison and the Massawa naval base) add no value added and are kept. The 32 levels of `building_trade_center` were not cut: their value added is negative (-249,600), so cutting them would raise the ratio.
- **Options beyond history, for the team** (cumulative, all checked with `cuts.py check`): fishing wharf 1 -> 0 gives **1.70**; also nonferrous mine 1 -> 0, **1.59**; also combustion plant 1 -> 0, **1.42**; keeping only the port, railway and commerce of the cuttable entries (everything else to 0) gives **1.10**. The floor is set by what this step may not touch (retail, schools, hospitals, police: 279,000 value added a year) and by subsistence output of the workers freed (about 1 a worker), so the ratio cannot fall far below 1.1 even with every cuttable entry removed. A ratio near 1.0 needs either a change in those other steps (retail sized from urbanization, the service buildings sized from demand) or a review of the Maddison target, not more history cuts.

## 2. Cuts

| state | building | levels now | levels after | reason | certainty | source |
|---|---|---|---|---|---|---|
| STATE_ERITREA | `building_ferroalloy_mine` | 6 | 0 | No iron, manganese or chromium mining in Eritrea in 1946; its mining was small gold workings (kept as the nonferrous mine). 27,000 jobs would be three times the whole private-firm workforce of 1944 | medium | T1, T5, GK |
| STATE_ERITREA | `building_port` | 4 | 1 | Massawa was the one real port (Assab was minor); its trade fell with the end of the war boom and the Italian economy. One level of 10,000 jobs is already more than its dock workforce | high | T1, GK |
| STATE_ERITREA | `building_railway` | 3 | 1 | One narrow-gauge line, Massawa-Asmara-Keren-Agordat, run by the railway department (struck in 1949); the Asmara-Massawa cableway had been dismantled | high | T1, T2, GK |
| STATE_ERITREA | `building_sugar_plantation` | 1 | 0 | No sugar estate known in Eritrea in 1946; the region's first large sugar estate was Wonji in Ethiopia (1950s) | medium | GK |
| STATE_ERITREA | `building_tobacco_plantation` | 1 | 0 | No commercial tobacco estates found for 1946; a level is 6,000 jobs | low | GK |
| STATE_ERITREA | `building_tool_manufactories` | 1 | 0 | Asmara had repair workshops, but the manufacturing industry was being destroyed and dismantled in the 1940s and the US aircraft depot at Gura had closed; no tool industry of this size | medium | T1, T2 |
| STATE_ERITREA | `building_university` | 1 | 0 | No university in 1946; higher education in Asmara began in the late 1950s (forerunner of the University of Asmara). Removing it frees 2,500 jobs and raises the ratio slightly | medium | GK |
| STATE_ERITREA | `building_millet_farm` | 3 | 1 | Grain was grown by peasants (subsistence in the mod); commercial grain farming by Italian concessionaires was small and hit by the departure of settlers (76,000 in 1939, 38,000 in 1946) | medium | T1, T3, GK |
| STATE_ERITREA | `building_livestock_ranch` | 2 | 1 | Lowland herding was nomadic (counted with agriculture in the 1944 census); one level for market herds, hides and the Italian dairy farms | medium | T1, GK |
| STATE_ERITREA | `building_fishing_wharf` | 2 | 1 | Red Sea fishing at Massawa and along the coast was artisanal in 1946; commercial fishing grew later. One level kept for the coastal fishery | low | GK |

## 3. Unverified facts and assumptions

- T1 is read from a PDF text extraction in which the place name "Massawa" appears garbled ("Mwwa"); the identification of the US bases (Massawa, Ginda, Gura) and of the 1949 shipping-line strike at Massawa rests on that reading.
- The 1944 labour census in T1 counts indigenous labour only. The Italian workforce of 1946 is not counted there; its size is inferred from the population figure in T3 and not checked.
- That Eritrea had no iron, manganese or chromium mining, no sugar estate and no commercial tobacco estate in 1946 is general knowledge, not checked against a contemporary source. The tobacco cut is the least certain.
- Gold mining in the 1940s: T5 (an Eritrean government brochure of 2008) says Italian gold-mine development was interrupted at the end of the 1940s; T4 (US Minerals Yearbook 1963) names the Ugaro and Medrizien gold mines. Both are known only from search-result summaries; the documents were not opened.
- The University of Asmara's origin in the late 1950s, the Eritrean Railway's route, the Asmara brewery, the Tessenei cotton scheme, Massawa as the main port and Assab as a minor one, the closure of the Gura depot, and the artisanal state of Red Sea fishing in 1946 are general knowledge (GK), not checked.
- Assumed that the mod's `building_nonferrous_mine` stands for Eritrea's gold mining (it has a precious-metals recovery group); if the team reads it as copper or zinc, it would also be a cut.
- The model numbers (value added, staffing, subsistence of 1 a freed worker) are the tool's; the options' ratios are from `cuts.py check` runs of draft tables and depend on the current `model_final.json`.

## Sources

- **T1** Temesgen Tesfamariam Beyan, "Unemployment and Social Disorder during the British Colonial Period in Eritrea (1941-1951)", *Aethiopica* 23 (2020), 149-167, from BMA archives: labour census of June 1944 (Table 1), 2,198 industrial and 2,690 commercial firms at the end of Italian rule, destruction of manufacturing, US bases, 20,000 unemployed in Asmara in May 1943, the 1949 shipping-line and railway strikes. https://journals.sub.uni-hamburg.de/aethiopica/article/view/1478
- **T2** Wikipedia, "British Military Administration (Eritrea)": Italian-built infrastructure and industries dismantled and removed to Kenya as war reparations. https://en.wikipedia.org/wiki/British_Military_Administration_(Eritrea)
- **T3** Wikipedia, "Italian Eritreans": 76,000 Italians in 1939, 38,000 in 1946, 17,183 in Asmara in 1949. https://en.wikipedia.org/wiki/Italian_Eritreans
- **T4** US Bureau of Mines, *Minerals Yearbook 1963* (Ugaro and Medrizien gold mines), seen only as a search-result summary. https://search.library.wisc.edu/digital/ABZGHCTAHGCYHK8P/text/ASNPCMU267OL3X8M
- **T5** Eritrean government mining brochure (2008), seen only as a search-result summary: more than twenty small gold mines from the late 1920s, development interrupted at the end of the 1940s. https://s3.amazonaws.com/rgi-documents/c0d4458c5eb53c1e9be4637092e5516360fadb92.pdf
- **GK** General knowledge, **not checked against a source**.
