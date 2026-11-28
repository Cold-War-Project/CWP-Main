# Proposal: 1946 commercial farming to add for HUN (Hungary)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_HUN.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: Hungary's 1946 building history holds no farm, ranch or vineyard, so all of its farming is subsistence in the model. This proposal adds the commercial, market-selling part of 1946 farming, not GDP (the country is at 0.98 of its target; the later scaling step brings the total back to target). Before the war the market-oriented core was the estate sector: in the 1935 agricultural census holdings of the two largest classes (medium farms and large estates) held 34.6% of arable land and 48.1% of all farm area, the large estates alone 29.9% of the area in 0.1% of holdings [H1]. The land reform of March 1945 (Prime Ministerial Decree 600/1945 of 18 March 1945 [H2]) dissolved holdings over about 50 ha of landlords, churches and businesses: over 3.2 million ha, 2.9 million of it arable, went to 642,000 recipients (average about 3 ha, at most 8.6 ha), with about 800,000 ha made state forestry and 300,000 ha common pasture [H1]. By 1949 medium farms and large estates held only 6.4% of arable land [H1]. The war had destroyed 53% of agriculture's means of production (twice the agricultural national income of 1938) [H1]; more than half the livestock perished or was taken away [H3]; the cattle stock was 57% of its pre-war level in 1945 and the sheep stock had lost 80% [H1]; and the pengő hyperinflation lasted until the forint of August 1946 [GK]. So in 1946 the commercial farm sector was small and new: the surviving medium farms, the market-selling upper peasantry, the state studs and estates, and the wine districts. I take it at about **12% of the agricultural workforce** (range 8-18%, low certainty; reasoning in section 5), split by crop roughly as grain about two thirds, livestock about a fifth, wine the rest, and placed by region. Only `building_wheat_farm`, `building_livestock_ranch` and `building_vineyard` can be placed: the two HUN states allow no maize farm, tobacco or sugar (their `arable_resources` are wheat, livestock, vineyard and logging only).

## 1. Summary

- Gap in the data pack: 432,201 (not the sizing basis here, see the addendum to the brief). Net gain proposed: **935,418** a year, for information (216% of the gap; the scaling step that follows scales industry down to stay on target).
- Levels added: **91**; jobs added: **341,000**, all taken out of subsistence farming.
- Agricultural workforce in the model (the spare workforce, all subsistence): 2.91 M (Central Hungary 1.75 M, Transdanubia 1.16 M). After the additions **11.7%** of it is in commercial buildings (Central Hungary 11.5%, Transdanubia 12.1%).
- No state uses more than 12.1% of its spare workforce; no arable limit is exceeded (Central Hungary 54 of 188, Transdanubia 38 of 170 counting Austria's existing ranch).

| building | levels | jobs | net gain | share of jobs added |
|---|---|---|---|---|
| `building_wheat_farm` | 75 | 225,000 | 193,575 | 66.0% |
| `building_livestock_ranch` | 11 | 66,000 | 274,153 | 19.4% |
| `building_vineyard` | 5 | 50,000 | 467,690 | 14.7% |
| **total** | **91** | **341,000** | **935,418** | 100% |

Largest sectors: commercial wheat (with maize, which these states cannot hold as its own building) on the Great Plain and the Little Plain; pig and cattle fattening; the wine districts of Tokaj-Hegyalja, Eger, the Kiskunság sand vineyards, Badacsony and the Balaton uplands, Villány, Sopron and Somló.

What cannot be represented: maize as its own building (`building_maize_farm` is not in either state's `arable_resources`; Hungary's second crop, and in some years the first [H1], so it is folded into the wheat-farm levels, both make grain); tobacco (15,000-40,000 ha [H1]) and sugar beet (sugar mills [H1]) have no allowed building in these states; paprika (Szeged, Kalocsa), Makó onions and the apricot and peach orchards between the Danube and the Tisza [H1] have no building (an orchard secondary method on wheat farms exists but would misplace them); the 800,000 ha of new state forestry [H1] could be `building_logging_camp` (allowed in both states) but is not farming and is left out here (an option for the lead).

## 2. Additions

HUN has no farm, ranch or vineyard in either state in `common/history/buildings/02_east_europe.txt`, so every row is a new block. PMs are the first methods of each group from `building_values_cwp2.md`; the base methods need no technology.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_CENTRAL_HUNGARY | `building_wheat_farm` | 45 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 116,145 | Market grain (wheat, with maize folded in) of the Great Plain (Alföld) between and beyond the Danube and the Tisza: the surviving medium farms and the market-selling peasant farms; the country's granary, wheat on nearly 40% of arable land early in the century and a third of the crop exported before 1914 | low | H1, GK |
| STATE_CENTRAL_HUNGARY | `building_livestock_ranch` | 6 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 149,538 | Commercial pig fattening on maize (pigs the dominant branch; 4-5 million head between the wars, war losses made good by 1949) and cattle of the plain (Hortobágy grey cattle), much reduced in 1946 (cattle 57% of pre-war in 1945) | low | H1, GK |
| STATE_CENTRAL_HUNGARY | `building_vineyard` | 3 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 280,614 | Tokaj-Hegyalja and Eger in the north-east; the large sand vineyards of the Great Plain between the Danube and the Tisza (Kecskemét, Kiskunság), planted after phylloxera; national vineyard area about 200,000 ha | medium | H1, GK |
| STATE_TRANSDANUBIA | `building_wheat_farm` | 30 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 77,430 | Market grain of the Little Plain (Kisalföld: Győr, Moson) and Tolna, Baranya and Fejér, formerly a region of great estates (church and aristocratic) broken up in 1945 | low | H1, GK |
| STATE_TRANSDANUBIA | `building_livestock_ranch` | 5 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 124,615 | Pig and dairy cattle of western Hungary; the state studs of Bábolna and Kisbér (state property before and after 1945); sheep, which were mostly an estate branch (52% of sheep on estates over 576 ha), all but gone in 1946 | low | H1, GK |
| STATE_TRANSDANUBIA | `building_vineyard` | 2 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 187,076 | Badacsony and the north shore of Lake Balaton, Villány-Siklós, Sopron, Somló, Mór | medium | GK |
| **total** | | **91** | | | **935,418** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_CENTRAL_HUNGARY | 1,750,000 | 1,225,000 | 201,000 | 11.5% | yes |
| STATE_TRANSDANUBIA | 1,160,000 | 812,000 | 140,000 | 12.1% | yes |

Jobs per level (`building_values_cwp2.md`): wheat farm 3,000, livestock ranch 6,000, vineyard 10,000. Central Hungary 45×3,000 + 6×6,000 + 3×10,000 = 201,000; Transdanubia 30×3,000 + 5×6,000 + 2×10,000 = 140,000.

### Arable land (farms, ranches, vineyards and logging share the state's `arable_land`; every type checked against `arable_resources`)

| state | arable_land | arable_resources | levels there now (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_CENTRAL_HUNGARY | 188 | wheat_farm, livestock_ranch, vineyard, logging_camp | 0 (HUN only owner) | 54 | 54 | yes |
| STATE_TRANSDANUBIA | 170 | wheat_farm, livestock_ranch, vineyard, logging_camp | 1 (AUS `building_livestock_ranch` 1; YUG has no farm there) | 37 | 38 | yes |

Subsistence room left: at 25,000 jobs per subsistence-farm level, Central Hungary keeps 134 arable units (3.35 M jobs) for 1.55 M subsistence workers and Transdanubia 132 units (3.3 M jobs) for 1.02 M, so the farms do not crowd out subsistence. No capped resources are used.

## 5. Unverified facts and assumptions

**The 12% share, and why.** No 1946 figure for the marketed share of output, or for the workforce on market-oriented holdings, was found. The choice rests on: (a) the estate sector (medium farms and large estates) held 34.6% of arable land in 1935 and 6.4% in 1949 [H1]; (b) the 642,000 new owners of 1945 received about 3 ha on average, "too small to provide a livelihood" [H4], and started with livestock and implements largely lost [H1, H3], so they farmed mostly for themselves in 1946; (c) the remaining market supply came from the surviving medium farms, the upper peasantry with farms of roughly 10-57 ha (the later "kulak" farms; their 1946 number and land not found), state studs and estates, and the specialised wine and fruit districts; (d) 1946 was a year of hyperinflation until August and of compulsory deliveries [GK], which pushed farmers toward self-provision and barter. 12% of the agricultural workforce is a judgement inside a range of about 8-18%, low certainty. Pre-war the commercial share would have been well above it (farm servants and day labourers on the estates were a large class [GK, size not checked]); a 1938 history would want two or three times these levels.

**Ownership.** Owner per brief rule 7 is `manor house`. Historically, commercial farming in 1946 was mostly by private peasant farmers (the new smallholders and the middle and upper peasantry), not by estate owners: the estates over about 50 ha were gone [H1]. The state held the studs and some former crown and church estates (Bábolna, Kisbér, Mezőhegyes [GK]), the new state forests and common pastures [H1]; cooperatives were few before 1948-1949 (the area of cooperative farms trebled between 1949 and 1952 [H1]); state farms (állami gazdaságok) were built up mainly from 1948-1949 [GK]. The mod assigns farm organisation methods from the 1946 land law separately, so `manor house` only needs to be a valid owner.

**Not checked against a source (GK):**
- The regional placement: Great Plain and Little Plain grain, the named wine districts (Tokaj-Hegyalja, Eger, Kecskemét/Kiskunság, Badacsony, Villány, Sopron, Somló, Mór), Hortobágy grey cattle, the Bábolna and Kisbér studs. Oros [H1] confirms the Great Plain sand vineyards between the Danube and the Tisza and the paprika, onion and apricot districts, not the others.
- The pengő hyperinflation to the forint of 1 August 1946, and the compulsory delivery system of 1945-1946.
- Mezőhegyes stud (in Békés county, Hungary). The mod's `STATE_BEKES` is owned by ROM and its hub names are Satu Mare and Halmeu (vanilla Partium), so it is probably the Romanian side; whether Hungary's Békés county (Mezőhegyes, Békéscsaba) lies inside `STATE_CENTRAL_HUNGARY` was not checked. Mezőhegyes is not named in a row.
- State geography: `STATE_CENTRAL_HUNGARY` (hub Budapest; vanilla Great Hungarian Plain) is taken as everything east of the Danube including the northern hills (Eger, Tokaj); `STATE_TRANSDANUBIA` as everything west of it. Not checked against the province map.
- The crop split (grain two thirds, livestock a fifth, wine the rest) is by jobs, a judgement from the importance of wheat and maize [H1], not from a 1946 value-of-output table.

**Model notes.** Vineyards carry half the net gain with 5 levels (93,538 a level against 2,581 for a wheat farm); the gain is for information only. The 1946 farm jobs per level (3,000 wheat, 6,000 ranch, 10,000 vineyard) fix how many workers a level moves; with them 91 levels take 341,000 workers out of subsistence. The national agricultural share is only cited loosely: Oros says agriculture's share of national income fell below 50% in the 1940s [H1]; the 1949 census share of active earners in agriculture was not found in a readable table.

**Options for the lead, not in the table:** state forestry as `building_logging_camp` with owner `country` (about 800,000 ha made state forest in 1945 [H1]; allowed in both states); refrigerated or improved methods (HUN has `refrigeration` in its 1946 technologies, but most cold storage and packing plants were war-damaged [GK]).

## Sources

- [H1] Iván Oros (Agricultural Statistics Department, Hungarian Central Statistical Office), "The Hungarian agriculture and its output in the 20th century", Hungarian Statistical Review, special number 5, 2000 (Table 1, holdings by size 1935 and 1949; land reform: over 3.2 million ha affected, 2.9 million arable, 642 thousand recipients, average about 3 ha, minimum 0.7, maximum 8.6 ha, 800 thousand ha state forestry, 300 thousand ha common pasture; WWII losses of means of production 53 percent, twice agricultural national income in 1938; cattle 1,059 thousand in 1945, 57 percent of pre-war; sheep 80 percent lost, under 330 thousand in May 1945; 52 percent of sheep on estates over 1,000 cadastral yokes; pig stock 4-5 million between the wars, recovered by 1949; vineyards about 200 thousand ha, Great Plain sand vineyards; tobacco 15-40 thousand ha; paprika, onion and apricot districts): https://www.ksh.hu/statszemle_archive/2000/2000_K5/2000_K5_003.pdf
- [H2] D. Luka, University of Pécs paper on the 1945 land reform (Prime Ministerial Decree 600/1945 (III.18.) on abolishing large estates), seen in a search excerpt only: https://pea.lib.pte.hu/bitstream/handle/pea/23790/luka-daniel-SESHST-01-13.pdf
- [H3] Hungarian Central Statistical Office, Statistical Yearbook of Hungary 2009, "Centuries" chapter II (war damage table: agriculture 3,682 million pengő at 1938 values, 16.8 percent of total war damage; "more than one-half of the country's livestock perished or was taken away"): https://www.ksh.hu/evkonyvek/2009/magyar-statisztikai-evkonyv-2009/pdf/centuries/2_chapter.pdf
- [H4] Wikipedia, "Collectivization in Hungary" (land reform redistributed about 35 percent of the land; large estates held about half of farmland before; many new plots too small to live on): https://en.wikipedia.org/wiki/Collectivization_in_Hungary
- GK: general historical knowledge, not checked against a source in this session.
