# Proposal: 1946 commercial farming to add for ROM (Romania)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_ROM.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: this round is not about GDP. Romania is already above its target in the model (ratio 1.74 in the data pack), and its 1946 building history holds no farm, plantation or ranch at all, so all of its farming is subsistence. The proposal adds the market-oriented part of Romanian agriculture as commercial buildings, in the states where it was, sized by a chosen share of the agricultural workforce (about 7% of the model's subsistence workforce, see "Sizing" below). Romania in the 1930s was a peasant country (78.7% of the active population in agriculture in the 1930 census [R2]) that still exported grain from its plains [R3]. The 1921 reform had already cut large owners' share of arable land from 47.7% to 10.4% [R1]; the reform of 23 March 1945 (decree-law 187) expropriated every holding above 50 ha and the land of Germans and "war criminals": 1,443,911 ha from 143,219 owners, of which 1,057,674 ha went to 726,129 peasant families (1.3 ha on average) and 387,565 ha stayed with the state as reserves [R1]. So in 1946 commercial farming meant the state reserve land (the later state farms), holdings under the 50 ha limit worked for the market (the rich and middle peasants of the plains), the vineyards, and the marketed surplus of peasant grain and livestock; the old boyar estates were gone. Grain is placed as `building_wheat_farm`, which stands for wheat and maize together: no Romanian state region lists `building_maize_farm` in its `arable_resources`.

## 1. Summary

- Gap in the data pack: **-6,832,314** (Romania is above target). This proposal does not try to close or widen it; the net gain is given for information.
- Levels added: **163**; jobs added: **569,000**, all taken out of subsistence.
- Workers moved out of subsistence: 569,000 of a model spare (subsistence) workforce of 8.21 M, **6.9%**. Against a historical agricultural workforce of about 7.0 M (78.7% [R2] of the model workforce of 9.34 M would be 7.35 M; 75% gives 7.0 M), the commercial buildings hold **about 8%** of agricultural workers.
- Net gain: **1,327,095** game money a year (for information; the later scaling step adjusts industry).
- No state uses more than 17.3% of its spare workforce (Dobrudja; Wallachia and Moldavia 6-7%); no state uses more than 36% of its arable land (Dobrudja, 17 of 48), and every type added is in the state's `arable_resources`.

| building | levels | jobs | net gain | share of jobs |
|---|---|---|---|---|
| `building_wheat_farm` (wheat and maize) | 147 | 441,000 | 379,407 | 77.5% |
| `building_vineyard` | 8 | 80,000 | 748,304 | 14.1% |
| `building_livestock_ranch` | 8 | 48,000 | 199,384 | 8.4% |
| **total** | **163** | **569,000** | **1,327,095** | |

### Sizing: what share is commercial, and why

- **Chosen share: about 7% of the model's subsistence workforce (about 8% of the historical agricultural workforce). Certainty: low.** No source read in this session gives the 1946 share of Romanian farm output or labour on market-oriented holdings; the share is a judgement from these pieces:
  - Before 1945 the land in large holdings was already small: 10.4% of arable land after the 1921 reform [R1], though the 1930 census still found 6,700 owners holding 24% of land (all land, including forest and pasture) [R1]. About 60% of arable area was in holdings of up to 10 ha in the 1930s [R3].
  - The 1945 reform moved 1.06 M ha (perhaps 10% of Romania's arable land; GK, the arable total was not checked) from holdings above 50 ha to peasants with under 5 ha, who grew mainly for their own needs [R1]. The 0.39 M ha state reserve [R1] and the holdings of 10-50 ha, which both interwar studies describe as producing for domestic and foreign markets [R3], are what stayed commercial.
  - Commercial holdings had more land per worker than peasant plots, so their share of labour is smaller than their share of land or of marketed output. A labour share of 7-8% is meant to correspond to perhaps 15-20% of farm output sold to the market (GK, low).
  - In the game a wheat-farm level makes about 1.9 a year per worker against about 0.5 for a subsistence worker (`building_values_cwp2.md`), so a 7% labour share already gives the commercial buildings about a fifth of farm value added, which matches the intended picture.
- **The 1946 drought and famine is not modelled.** 1946 was the second drought year in a row (16 counties affected), with famine in Moldavia; a government committee for aid to the drought regions (C.A.R.S.) was set up on 31 August 1946 [R4]. Marketed grain was also cut by compulsory deliveries and the deliveries owed to the Soviet Union under the 1944 armistice (GK). The mod's start should show the structure of the economy, not a one-year harvest failure, so the Moldavian levels are sized for a normal year. The famine could be represented later as a temporary state modifier on Moldavia (not part of this proposal).
- **Owner.** All rows use `manor house`, as brief rule 7 asks. Historically most commercial farming in 1946 was by peasant smallholders and middle peasants, plus the state on its reserve land (see section 5); the mod assigns farm organisation methods from the 1946 land law separately.

### What cannot be represented

- **Maize as such:** no Romanian state allows `building_maize_farm`; maize, Romania's largest crop by area (GK), is carried by the wheat-farm levels (both make grain).
- **Sugar beet, sunflower, flax and hemp:** no pristine building makes them.
- **Tobacco:** only `STATE_DOBRUDJA` allows `building_tobacco_plantation`, and Romanian tobacco in the 1940s was grown mainly outside Northern Dobruja (GK, low): left out. Southern Dobruja, a tobacco district, had gone to Bulgaria in 1940.
- **Cotton:** allowed in Wallachia, Moldavia and Dobrudja, but cotton growing in Romania was a post-1948 campaign (GK, low): left out.
- **Logging and fishing** are outside this round's scope (commercial farming only).

## 2. Additions

ROM has no farm, plantation or ranch in any state, so every row is a new building (no merges). PMs are the 1946 norm from `building_values_cwp2.md` (first method of each group).

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_WALLACHIA | `building_wheat_farm` | 60 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 154,860 | Wheat and maize of the Wallachian plain and the Bărăgan (Ialomița, Teleorman, Romanați, Dolj), the core of the prewar grain export through Brăila and the Danube ports; most of the 1945 state reserve land and the remaining holdings under 50 ha worked for the market | medium | R1, R3, GK |
| STATE_WALLACHIA | `building_vineyard` | 3 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Dealu Mare (Prahova, Buzău), Pietroasele, Drăgășani and Segarcea vineyards, selling wine to Bucharest and the towns | medium | GK |
| STATE_WALLACHIA | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Commercial cattle, pig and dairy production for Bucharest and the plain towns | low | GK |
| STATE_MOLDAVIA | `building_wheat_farm` | 20 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 51,620 | Grain of southern Moldavia (Covurlui, Tecuci, Putna) shipped through Galați; sized for a normal year, not the 1946 drought | low | R3, R4, GK |
| STATE_MOLDAVIA | `building_vineyard` | 3 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Odobești, Panciu, Nicorești, Cotnari and Huși vineyards, Romania's largest wine-growing area | medium | GK |
| STATE_BANAT | `building_wheat_farm` | 25 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 64,525 | Banat plain (Timiș-Torontal) around Timișoara, Romania's most market-oriented farming; the Swabian (German) farms confiscated in 1945 went partly to colonists and partly to the state reserve | medium | R1, GK |
| STATE_BANAT | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Pig fattening and dairy of the Banat villages | low | GK |
| STATE_BEKES | `building_wheat_farm` | 15 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 38,715 | Western plain of Crișana (Arad, Bihor, Satu Mare): grain on the former estates and the larger peasant holdings | low | R1, GK |
| STATE_BEKES | `building_vineyard` | 1 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Miniș-Măderat vineyards near Arad | medium | GK |
| STATE_DOBRUDJA | `building_wheat_farm` | 15 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 38,715 | Wheat of Northern Dobruja (Constanța, Tulcea), large holdings and colonist farms, exported through Constanța | low | R3, GK |
| STATE_DOBRUDJA | `building_livestock_ranch` | 2 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 49,846 | Commercial sheep raising on the Dobrujan steppe (wool, meat, cheese) | low | GK |
| STATE_SOUTHERN_TRANSYLVANIA | `building_wheat_farm` | 5 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 12,905 | Grain of the Alba and Sibiu basins; Transylvanian Saxon farms (German-owned, confiscated in 1945) | low | R1, GK |
| STATE_SOUTHERN_TRANSYLVANIA | `building_vineyard` | 1 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Târnave (Târnava valley) and Alba vineyards (white wine) | medium | GK |
| STATE_SOUTHERN_TRANSYLVANIA | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Saxon dairy farming and the transhumant sheep of Mărginimea Sibiului | low | GK |
| STATE_NORTHERN_TRANSYLVANIA | `building_wheat_farm` | 5 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 12,905 | Grain of the Transylvanian Plain (Câmpia Transilvaniei) around Cluj and Târgu Mureș, where Hungarian-owned estates had been | low | R1, GK |
| STATE_NORTHERN_TRANSYLVANIA | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Cattle and dairy of the Someș and Mureș valleys | low | GK |
| STATE_BUKOVINA | `building_wheat_farm` | 2 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 5,162 | Southern Bukovina (Suceava, Rădăuți): small marketed grain surplus | low | GK |
| STATE_BUKOVINA | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Cattle and dairy of the Bukovina uplands | low | GK |
| **total** | | **163** | | | **1,327,095** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

Jobs per level: wheat farm 3,000, vineyard 10,000, livestock ranch 6,000 (`building_values_cwp2.md`).

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_WALLACHIA | 3,640,000 | 2,548,000 | 222,000 | 6.1% | yes |
| STATE_MOLDAVIA | 1,320,000 | 924,000 | 90,000 | 6.8% | yes |
| STATE_BANAT | 580,000 | 406,000 | 81,000 | 14.0% | yes |
| STATE_BEKES | 660,000 | 462,000 | 55,000 | 8.3% | yes |
| STATE_DOBRUDJA | 330,000 | 231,000 | 57,000 | 17.3% | yes |
| STATE_SOUTHERN_TRANSYLVANIA | 940,000 | 658,000 | 31,000 | 3.3% | yes |
| STATE_NORTHERN_TRANSYLVANIA | 460,000 | 322,000 | 21,000 | 4.6% | yes |
| STATE_BUKOVINA | 280,000 | 196,000 | 12,000 | 4.3% | yes |
| **total** | **8,210,000** | | **569,000** | **6.9%** | |

### Arable resources (all owners counted)

The pristine history (`common/history/buildings/01_south_europe.txt`, `02_east_europe.txt`) holds no farm, plantation, ranch or logging camp in any of these state regions, for ROM or for the other owners (BUL in Dobrudja, RUS in Bukovina). Every building added is listed in the state's `arable_resources` (`map_data/state_regions/01_south_europe.txt`, `02_east_europe.txt`).

| state | arable_land | allowed types used here | levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_WALLACHIA | 252 | wheat farm, vineyard, livestock ranch | 0 | 65 | 65 | yes |
| STATE_MOLDAVIA | 154 | wheat farm, vineyard | 0 | 23 | 23 | yes |
| STATE_BANAT | 92 | wheat farm, livestock ranch | 0 | 26 | 26 | yes |
| STATE_BEKES | 92 | wheat farm, vineyard | 0 | 16 | 16 | yes |
| STATE_DOBRUDJA (shared with BUL) | 48 | wheat farm, livestock ranch | 0 (ROM and BUL) | 17 | 17 | yes |
| STATE_SOUTHERN_TRANSYLVANIA | 100 | wheat farm, vineyard, livestock ranch | 0 | 7 | 7 | yes |
| STATE_NORTHERN_TRANSYLVANIA | 74 | wheat farm, livestock ranch | 0 | 6 | 6 | yes |
| STATE_BUKOVINA (shared with RUS) | 112 | wheat farm, livestock ranch | 0 (ROM and RUS) | 3 | 3 | yes |

`proposal_BUL.md` adds nothing on arable land in Dobrudja, so the shared region stays at 17 of 48. No capped resource is used.

### Technologies

None of the three buildings has `unlocking_technologies` in the mod's `common/buildings` (`02_agro.txt`, `04_plantations.txt`); the check command confirms.

## 5. Unverified facts and assumptions

**The share chosen (about 7% of the subsistence workforce) is a judgement, low certainty.** No 1946 figure for the marketed share of Romanian farm output, or for employment on holdings above 10 ha, was read in this session. The pieces it rests on are in section 1; the 1941 agricultural census and the 1948 general agricultural census would give the holdings by size class and should be checked (a Babeș-Bolyai paper with a 1930 and 1941 farm-size table was found but could not be read: the PDF did not extract).

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- The 1930 agricultural share (78.7% of the active population) is from a search excerpt of a Hungarian table based on the 1930 census [R2]; another summary gives 72.3% of the whole population.
- The interwar structure (60% of arable area in holdings up to 10 ha; rich-peasant and landlord holdings producing for the market) is from search excerpts [R3]; the papers were not read in full.
- The drought details (second drought year, 16 counties, C.A.R.S. founded 31 August 1946) are from search excerpts [R4]. No Romanian 1946 harvest figure or famine death toll was found.
- The armistice deliveries and compulsory grain quotas cutting marketed grain in 1945-1947 are GK.
- The distribution of the 1945 state reserve land across the states is not known; it is assumed to lie mostly on the plains (Wallachia, Banat), GK.
- That German-owned land of the Banat Swabians and Transylvanian Saxons was confiscated in 1945 is in [R1] in general terms (the law targeted German citizens and collaborators); the extent for the Swabians and Saxons as communities is GK.
- Every wine region, livestock area and grain district named in section 2 is GK. The vineyard regions are well known; the livestock rows are the least certain.
- Maize as the largest crop by area, the absence of cotton before 1948 and the location of Romanian tobacco are GK.
- The total arable area of postwar Romania (used only for the "perhaps 10%" in section 1) was not checked.

**Who farmed commercially in 1946 (for section 5 of the brief, owner type):** after March 1945 there were almost no private holdings above 50 ha left. Commercial farming was done by (a) the state on its 387,565 ha reserve [R1] (state farms as an institution, the IAS, date from 1948, GK); (b) middle and rich peasants with up to 50 ha (the "chiaburi" of the later collectivisation campaign, GK), who sold grain, wine and livestock; (c) peasant smallholders selling a surplus, and peasant vineyards. The rows use `manor house` only because the brief requires it; the real owners were smallholders and the state.

**Mapping assumptions:** `STATE_BEKES` is taken as Crișana and Satu Mare (Oradea, Arad, Satu Mare: the region's mod and vanilla hub names), `STATE_BUKOVINA` for ROM as Southern Bukovina (Suceava, Rădăuți), `STATE_DOBRUDJA` for ROM as Northern Dobruja (Constanța, Tulcea).

## Sources

- [R1] Wikipedia, "Land reform in Romania" (1921 reform: large owners' share of arable land 47.7% to 10.4%; 1930 census: 6,700 owners held 24% of land; decree-law 187 of 23 March 1945: holdings above 50 ha, 1,443,911 ha from 143,219 owners, 1,057,674 ha to 726,129 families, average 1.3 ha, 387,565 ha state reserve, January 1947 communiqué; German citizens' land targeted): https://en.wikipedia.org/wiki/Land_reform_in_Romania
- [R2] Hungarian-language statistical table from the 1930 Romanian census (vol. VII, 1941 edition): agriculture 78.7% of the active population; seen as a search excerpt only: https://mek.oszk.hu/04700/04757/pdf/erdtor30.pdf
- [R3] Search excerpts on interwar Romanian agriculture (by the 1930s 60% of arable area in holdings up to 10 ha; rich-peasant holdings of 10-50 ha and landlord holdings produced for domestic and foreign markets; Romania before 1914 one of the heaviest cereal exporters in proportion to production, with a smaller surplus after the land reform). The excerpts came from these documents, not read in full: https://core.ac.uk/download/524818314.pdf, https://mpra.ub.uni-muenchen.de/85091/1/MPRA_paper_85091.pdf, https://ageconsearch.umn.edu/record/157602/files/tb126.pdf (USDA, 1922)
- [R4] Search excerpts on the 1945-1947 drought and the 1946 famine in Moldavia: https://ceeol.com/search/article-detail?id=1109756 (drought of 1945-1947 and the peasantry; 16 counties), https://ceeol.com/search/article-detail?id=460338 (drought in Iași county, 1946), https://adevarul.ro/stiri-locale/calarasi/marea-foamete-care-a-lovit-romania-lipsa-2095938.html (C.A.R.S. founded 31 August 1946)
- GK: general historical knowledge, not checked against a source in this session.
