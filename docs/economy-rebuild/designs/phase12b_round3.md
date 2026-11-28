# Phase 12b, round 3: proposals for approval (2026-11-28)

Nothing here is applied. Each section is a history change that needs the user's word (economy rebuild `CLAUDE.md` 8:
history additions and removals). Numbers are the GDP model's (`gdp-calibration/model.py` on the chain's final history,
`docs/economy-rebuild/tools/out/model_removals.json`; base prices, full staffing; ratio = model GDP per head / Maddison
1946 target, the planner's money unit). Scripts that produced them are named in each section; the scratch copies are
not kept, the inputs and outputs are.

The model is not yet checked against the game's own GDP (V52: the first observer run lost its GDP lines to an
instrument bug, fixed; the rerun is TESTING step 16). Sections A and C depend most on that check, because the model
counts the construction sector as negative value added and subsistence at a fixed value per worker.

## Decisions (user, 2026-11-28) and results

| | Decision | Done |
|---|---|---|
| A | The rule at 3% | Chain steps `construction` before `gdp_levels` (40 countries, 811 -> 373 levels, 34 entries removed) and `construction_after` after it, because L3 lowered the other value added of the countries it cut (MEX 21 -> 9, SAF 16 -> 10, NET 16 -> 12, TUR 7 -> 4, IRE 2 -> 1; 347 levels in all). The one-level minimum leaves tiny economies above 3% (Maldives, Somalia, Abu Dhabi, Bahrain, Kuwait, Oman) |
| B | The list, all countries | Chain step `gdp_removals` (`tools/conv_gdp_removals.py`, last), list `gdp-calibration/removals_approved_cwp2.csv`: 289 of 294 removed; 5 refused (Libya 4, Somaliland 1, entries now of 2 levels: see H) |
| C | C2: subsistence yield from arable land per subsistence worker, a general rule | Not built: to be designed with L2 |
| D | Keep the floor at 0.2 | Nothing to do |
| E | India's Telephone and Radio, Spain's Vacuum Tubes | In `common/history/countries/HND - India.txt` and `SPA - Spain.txt`; the additions' check reads the working tree; the 11 skipped blocks are back |
| F | All nine, option (b), no `l3_up` | In `gdp-calibration/additions_approved.json` (23 tags). Albania's and Bolivia's oil-rig rows name methods that need `automobiles`, which neither has: the game should pick another method (unverified) |
| G | Research commercial farms for the three | Proposals `gdp-calibration/proposals/proposal_{CZH,HUN,ROM}.md`, for approval (section G2 below; not applied) |

Chain rerun `016f4a4be`. Model of the finished history (`plan_levels.py` on it): typical error x1.68, 73% within x1.5.
Construction countries: ARG 0.52, VNZ 0.46, ECU 0.94, LIB 0.60, CAN 0.60, AST 0.58, SWE 0.58, SAF 1.01, POR 1.00, NEJ 0.95.
Round 3 additions: BOL 0.57, URU 0.65, LEB 0.98, HKN 0.97, PAL 0.94, ALB 0.95, GUA 0.98; HND 0.88, SPA 0.86 (the money
unit moved about 5% with the new median). Removal countries: AOZ 1.33, EQA 1.27, DLA 1.27, TNZ 1.45, PPN 1.70, SML 1.11,
WPP 1.34, ABU 1.20, LZO 1.26, MTB 1.46, OMA 1.77, TSW 3.62, GNB 3.17, and the three of H.

## H. Libya, Eritrea and Somaliland after the construction cut (new question)

Their construction inputs were 44%, 28% and 32% of their other value added, which hid how large their 1946 histories
are. With construction cut, the model has them at **6.35, 4.82 and 5.66** of target after the removals (the B preview
had 1.02, 1.15 and 0.99 with the construction in). Libya has 521k jobs for 385k workers and Somaliland 426k for 235k,
mostly manufacturing (25 and 27 levels), urban facilities and infrastructure; Eritrea's 242k are mostly mines and 40
infrastructure levels. Because jobs exceed workers, cutting levels hardly lowers the modelled GDP until jobs fall
below the workforce, so L3 now leaves Libya and Somaliland alone (class `research`), which is why five of B's rows
found 2-level entries. A second single-level pass offers only 13 entries (Libya 6.35 -> 6.08).

Options: (H1) researched cuts by sector of their multi-level entries, as B but sized to the 1946 economy under British
military administration (recommended: the histories read like the prewar Italian colonies at full scale); (H2) exempt
the three from the construction rule (the model's GDP falls back, the treasury still pays for construction no economy
of that size carried); (H3) leave them until L2 and C2.

Question H: H1, H2 or H3?

**Answered 2026-11-28: H1.** Data packs `gdp-calibration/proposals/cuts_datapack_{LBY,ERI,SLL}.md`, tool `gdp-calibration/cuts.py`, chain step `gdp_cuts`; proposals `cuts_<TAG>.md` for approval.

### H2. The researched cuts (for approval)

Three researchers (one per country) cut what each economy did not have in 1946 and kept one level of what it had,
with sources and certainties in each file. They were not allowed to cut hospitals, schools, police stations,
government administration, retail, construction or owner buildings. `cuts.py check` passes for all three.

| | LBY Libya | ERI Eritrea | SLL Somaliland |
|---|---|---|---|
| Territory in 1946 | British (Tripolitania, Cyrenaica) and French (Fezzan) military administration | British Military Administration | British Somaliland protectorate (the mod's `STATE_SOMALILAND` is shared with SML, the former Italian Somalia) |
| Cut | 25 rows, 53 -> 3 levels, 322k jobs: textiles, pharmaceuticals, arms, glass, tools, refineries, shipyard; Tripoli port 7 -> 1, desert railway and power, desert services and telecoms, fishing 5 -> 1 | 10 rows, 24 -> 5 levels, 111k jobs: ferroalloy mine 6 -> 0, port 4 -> 1, railway 3 -> 1, sugar and tobacco estates, tools, one fishery | 13 rows, 46 -> 2 levels, 298k jobs: all 27 manufacturing levels, the ferroalloy mine, tea and coffee estates, the railway the protectorate never had, port 2 -> 1 |
| Kept (one level each, as in 1946) | ports of Tripoli and Benghazi, tuna and sponge fishing, food industry, the Tripoli and Benghazi railways, ranches, a wheat farm | Massawa port, the Asmara railway, commerce, power, food, a brewery, the Tessenei cotton scheme, the gold mine, one fishery, farm and ranch | Berbera port, fishing, livestock ranches, a sorghum farm, commerce |
| Main evidence | UN and Library of Congress descriptions (seen through summaries; the 1953 Higgins UN report not read) | the British labour census of June 1944 (Temesgen, *Aethiopica* 23, 2020): 128,750 of 188,750 Eritrean workers in farming or herding, 35,000 unemployed | Wikipedia "British Somaliland" (1947 budget, Berbera's customs, the railway decision of 1945); no colonial report read |
| Ratio, history only | 6.35 -> 2.70 | 4.82 -> 1.80 | 5.66 -> 2.27 |
| **Ratio, with retail following the cuts** | **2.12** (retail 14 -> 4) | **1.73** (retail 3 -> 2) | **1.53** (retail 10 -> 2) |

**Why none reaches 1.0-1.2.** Their targets are tiny (Libya's 458,808 a year is barely above what its 385,000 workers
yield at subsistence), and the buildings the researchers could not cut already carry most of it. Above all retail:
step `urban_center` gave each state as many retail levels as its 1946 buildings' urbanization, before any cut, so
Somaliland kept 10 retail levels (325,000 a year, more than its whole target) for a protectorate whose buildings are
now gone. **Retail following the cuts** (`cuts.py`, `"rescale_retail": true` in the approval) scales each cut state's
retail by the share of its buildings' urbanization the cuts leave (at least 1 level; providers left out) [default,
for approval with the cuts]. It is weighted by today's group urbanization values, not the pristine ones step
`urban_center` used, so it is the same idea, not the same rule (the pristine weights would give Tripoli and
Somaliland 1 retail level each, not 2: review 2026-11-28). Each file's section 1 also lists further cuts the researchers
judged possible but not supported by evidence (for example Eritrea's fishery, gold mine and power plant: 1.80 -> 1.42
without the retail rescale). Eritrea's 32 trade-centre levels carry most of its urbanization and were kept (negative value added: cutting them
raises the ratio). A dry chain run with all three approved: world typical error x1.68 -> x1.59.

**Answered 2026-11-28: apply the three with retail following the cuts** (chain step `gdp_cuts`; 53 entries cut, LBY 2.12, ERI 1.73, SLL 1.53; world typical error x1.59).

Question H2: apply the three cut lists, with retail following the cuts (recommended), without it, or not; and any of
the further cuts beyond the evidence?

## G2. Commercial farms for Czechoslovakia, Hungary and Romania (for approval)

Researched by three sub-agents (`gdp-calibration/proposals/BRIEF_12b.md` with an addendum: size each crop by the share
of 1946 farming done on commercial, market-oriented holdings, not by a GDP gap). Every row is a new block, owner
`manor house`, the first methods of each group, no technology needed; the applier's check passes for all three
(`problems: none`, no row skipped; rerun by the main session), and the arable resources and caps were spot-checked.

| | CZH Czechoslovakia | HUN Hungary | ROM Romania |
|---|---|---|---|
| Added | rye farms 60 (Bohemia), wheat farms 10, ranches 21, vineyard 1 (Slovakia) | wheat farms 75, ranches 11, vineyards 5 (Central Hungary, Transdanubia) | wheat farms 147, vineyards 8, ranches 8 (eight states, Wallachia 65 levels) |
| Jobs | 346k | 341k | 569k |
| Commercial share of farm workers, chosen | 30% Czech lands, 15% Slovakia (17% of the 2.01 M active in farming on 1 Sept 1946) | about 12% (range 8-18%) | about 7-8% |
| Basis | 1945 decrees: 1.41 M ha of confiscated German, Hungarian and collaborators' farmland in the Czech lands, held by the National Land Fund or given to settlers; cooperatives and state farms only from 1949 | Oros (Hungarian statistical office, 2000): medium and large holdings 34.6% of arable land in 1935, 6.4% in 1949; 1945 reform 3.2 M ha to 642,000 people; war destroyed 53% of farm capital | March 1945 reform: 1.44 M ha expropriated above 50 ha, 1.06 M ha to 726,129 families, 388,000 ha state reserve; 1946 drought and Moldavian famine noted, not modelled |
| Share certainty | low (judgement; no source for the marketed share) | low (judgement) | low (judgement) |
| Cannot be shown | sugar beet and hops (no building), wheat in Bohemia (rye farms stand in); Moravia gets nothing: it has no spare workforce in the model | maize, tobacco, sugar beet (not in these states' arable resources; maize folded into wheat) | maize as its own building, sugar beet, sunflower; tobacco only allowed in Dobrudja |
| Model after the whole chain (preview) | **0.85** (now 1.00): L3 would need x2.4 to scale its industry up, above its limit of 2, because the farms take the spare workers it scaled into | 1.00 (now 1.00) | 1.35 (now 1.27; already at the 0.2 floor) |

Step `gdp_levels` keeps scaling these three as before (`conv_gdp_additions.L3_FREE`); without that, Czechoslovakia
would not be scaled up at all and Hungary would stay at 0.98. The owner is `manor house` by the brief's rule only:
in all three, 1946 commercial farming was mostly private peasant farms (new smallholders and the middle peasantry),
with the state's land funds and reserves; the Farm Organization methods come from the 1946 land law (step `agri_org`).
Facts not checked against a source are listed in each proposal's section 5 (crop regions, stud farms, wine districts,
the 1945-46 delivery quotas, the date of the first state farms).

**Answered 2026-11-28: apply all three** (chain rerun `0813979d0`).

Question G2: apply all three; Czechoslovakia at a smaller share (for example half; not yet measured) or not at all; and Romania, which rises further above target until C2?

## A. Construction sector levels sized to the economy

**Finding.** `building_construction_sector` buys goods and makes none, so the model counts its inputs against GDP.
World-wide its 1946 inputs are 2.8% of the rest of the value added (USA 122 levels, 2.1%; Britain 15, 0.8%; USSR 10,
0.4%; India 1, 0.2%), but some histories hold far more than the economy carries:

| tag | levels | inputs a week | other value added a week | share |
|---|---|---|---|---|
| ECU Ecuador | 15 | 61,200 | 35,909 | 170% |
| LIB Liberia | 6 | 24,480 | 19,733 | 124% |
| VNZ Venezuela | 27 | 110,160 | 174,872 | 63% |
| LBY Libya | 12 | 43,020 | 98,127 | 44% |
| ARG Argentina | 155 | 529,440 | 2,071,530 | 26% |
| POR Portugal | 34 | 73,380 | 394,752 | 19% |
| SAF South Africa | 67 | 140,700 | 1,129,253 | 12% |
| AST Australia | 28 | 102,360 | 1,125,434 | 9% |

Whatever the game's GDP does with them (V52), the treasury pays these inputs: Ecuador's construction alone costs more
than its economy produces.

**Proposal.** A chain step before `gdp_levels`: cut a country's 1946 construction levels so their inputs are at most
3% of its other value added (about the world share), never raise them, keep at least one level. 38 countries, 429 of
811 levels. Model effect (ratio now -> after; countries of class `scale` are then levelled again by L3):

| tag | levels | ratio | | tag | levels | ratio |
|---|---|---|---|---|---|---|
| ARG | 155 -> 18 | 0.41 -> 0.53 | | VNZ | 27 -> 1 | 0.16 -> 0.42 |
| CAN | 45 -> 17 | 0.59 -> 0.62 | | ECU | 15 -> 1 | -0.04 -> about 0.45 |
| SAF | 67 -> 16 | 1.00 -> 1.11 | | LIB | 6 -> 1 | -0.02 -> about 0.5 |
| AST | 28 -> 9 | 0.56 -> 0.60 | | POR | 34 -> 5 | 0.98 -> 1.17 |
| SWE | 15 -> 8 | 0.58 -> 0.60 | | NEJ | 12 -> 3 | 0.83 -> 0.93 |
| MEX | 32 -> 21 | 1.05 -> 1.07 | | TUR | 16 -> 8 | 1.10 -> 1.14 |
| IDS | 12 -> 4 | 1.00 -> 1.08 | | LBY, ERI, SLL | 12 / 13 / 6 -> 1 | already too rich (C) |

The other 22 countries lose one to three levels. (Ecuador and Liberia: the model's buildings' value added, 52 weeks,
over the target; estimate.) **Cost:** fewer construction points at the start, so these countries build more slowly in
the first years; Argentina's 18 levels are about what its economy pays for. The rule is a [default] threshold: 3% can
be 5% (fewer cuts) on the user's word.

Question A: apply the rule at 3%, at another share, or not until V52?

## B. Removals for the too-rich countries at the scaling floor

**Finding.** After L3, 29 countries remain above 1.25 of target. In most of them the buildings alone exceed the target
and cannot be cut further: L3 stops at 0.2 of their levels and most entries hold a single level.

**Proposal.** Remove single-level 1946 entries, the least plausible for a poor 1946 economy first (arms, high
technology, heavy industry, metropolitan services, light industry, power; never farms, plantations, mines, logging,
fishing or oil), until the country is at 1.2 of target or the candidates run out. Generated by
`gdp-calibration/propose_removals.py` on this branch's final history; the list is
`gdp-calibration/removals_proposed_cwp2.csv` (294 rows; `apply_removals.py --dry` applies 293, refusing one 2-level
office block in Westphalia). By country, ratio before -> after:

| tag | entries | ratio | | tag | entries | ratio |
|---|---|---|---|---|---|---|
| AOZ | 84 | 1.55 -> 1.39 | | LBY | 22 | 2.93 -> 1.02 |
| EQA | 35 | 1.75 -> 1.19 | | ERI | 18 | 3.71 -> 1.15 |
| DLA | 28 | 1.78 -> 1.20 | | SLL | 14 | 3.34 -> 0.99 |
| TNZ | 19 | 1.81 -> 1.53 | | LZO | 14 | 1.85 -> 1.33 |
| PPN | 17 | 2.34 -> 1.79 | | MTB | 13 | 1.99 -> 1.53 |
| SML | 8 | 1.84 -> 1.17 | | OMA | 8 | 2.16 -> 1.86 |
| WPP | 6 | 1.83 -> 1.41 | | TSW | 4 | 5.24 -> 3.81 |
| ABU | 3 | 1.73 -> 1.26 | | GNB | 1 | 3.39 -> 3.33 |

The American Occupation Zone's 84 include 11 arms works and 18 high-technology entries (electronics, pharmaceuticals and the like) in the
occupation zone. Not checked one by one against 1946 sources: the list ranks by kind, not by a researched history.

**West Papua (WPP) is a special case:** its 12b additions were approved in round 2, and it is too rich (1.83) only
because its population was then cut from 5.40 M to 0.70 M (user's answer), leaving its older 1946 buildings out of
scale. The 6 removals proposed are of those older entries; withdrawing or shrinking the approved additions instead is
the other way to bring it down (its additions alone gave 1.01 at the old population).

Question B: approve the list (all, or by country), or ask for researched lists first for the larger ones (AOZ, TNZ,
EQA, DLA)?

## C. Lower subsistence yield where subsistence carries the economy

**Finding.** In six too-rich countries subsistence output (doubled by L1) is most of GDP, so no building cut helps.
The subsistence factor that would bring each to 1.2 of target (model, `subsistence_factor.py` method: buildings' value
added plus the planner's subsistence value per non-building worker):

| tag | ratio | subsistence share | factor |
|---|---|---|---|
| ROM Romania | 1.34 | 54% | 0.81 |
| MYM Burma | 1.39 | 69% | 0.80 |
| KKY Kikuyu | 1.27 | 30% | 0.82 |
| MGL Mongolia | 1.62 | 66% | 0.61 |
| BMB Malawi (Nyasaland in 1946) | 1.76 | 58% | 0.46 |
| BHU Bhutan | 1.34 | 19% | 0.44 |

Elsewhere subsistence is too small a share for this lever (Greece 7%, AOZ 3%).

**Options.** (C1) a 1946 state modifier `cwp_low_yield_subsistence` on these countries' states, subsistence
throughput by the factor, permanent (the offline copy's lever; tag-chosen in the history, which reads like a starting
condition but is not derived from anything simulated); (C2) derive it: subsistence throughput by arable land per
subsistence worker in the state region (poor land, low yield), applied everywhere, so these six fall out of a general
rule (a design note first: it changes every subsistence economy, India's and China's too); (C3) leave them.

Question C: C1, C2 (designed later, with L2), or C3?

## D. Lower scaling floor for the rest

Greece (1.38, 93% buildings) and AOZ, the American Occupation Zone of Germany (1.55, after removals 1.39), are building-driven but beyond
single-level removals, because their entries hold several levels. L3's floor of 0.2 is what stops them; a floor of 0.1
for these would bring both to about 1.0 (estimate: the buildings' share halves again). TNZ (Tanzania), MTB (Zimbabwe's tag; Southern
Rhodesia in 1946), PPN (Papua New Guinea) and LZO (Zambia) would stay above 1.25 after B.

Question D: a floor of 0.1 for Greece and AOZ only, for every `scale_floor` country, or keep 0.2?

## E. India's 1946 technologies

The 12b additions for India held 5 telecommunications and 5 media blocks (Bombay, Bengal, Madras, Punjab, Delhi);
the game refused them because India's 1946 history lacks Telephone and Radio, so the chain now skips them (India stays
at 0.91 of target without them; they were 13 levels). India had telephone exchanges in its cities and All India Radio
broadcasting since 1936 (general knowledge, not checked against a source). Spain's electronic components factory
needed Vacuum Tubes.

Question E: give India `telephone` and `radio` in its 1946 history (and Spain `vacuum_tubes`), so the researched rows
come back, or leave them out?

## F. Researched additions for the remaining too-poor countries

Researched by four sub-agents from `gdp-calibration/proposals/BRIEF_12b.md` (rule 11, technologies, added this round)
on the user's decision Q5 of round 1. Each `proposal_<TAG>.md` passes the applier's check (`problems: none`, no
technology skip); caps, arable land and workforce were checked by hand in its section 4. Model ratio after the whole
chain (preview `CWP_ADDITIONS_PREVIEW=all ADD_ALL_SERVICES=1 chain.py --dry`, without section A):

| tag | levels | jobs | share of gap | ratio now -> preview | largest sectors | why short |
|---|---|---|---|---|---|---|
| LEB Lebanon | 31 | 280k | 99.5% | 0.31 -> 1.03 | commerce 63%, banks, mountain resorts, Chekka cement, Tripoli refinery | – |
| HKN Hong Kong | 28 | 266k | 89% | 0.45 -> 0.97 | commerce 63%, banks 26%, telephone, Green Island cement | 70% workforce rule; the history already holds more industry than the 1946 Annual Report's 30,000 factory workers |
| PAL Mandatory Palestine | 21 | 154k | 92% | 0.74 -> 0.99 | commerce 35%, banks 29%, citrus, Nesher cement, Haifa refinery, Palestine Potash, the Electric Corporation | diamond polishing has no building |
| ALB Albania | 13 | 102k | 98.9% | 0.55 -> 0.99 | commerce and the State Bank 43%, ranching, tobacco, Kuçova oil, Rubik copper | chrome and Selenica bitumen have no building |
| GUA Guatemala | 23 | 211k | 93.5% | 0.72 -> 0.99 | coffee 49%, commerce 39% | – |
| ECU Ecuador | 45 | 405k | 90.8% of the post-A gap | -0.04 -> 0.47 (about 0.95 with A) | commerce 49%, coffee, textiles and toquilla hats, banks | sized to the gap after A |
| BOL Bolivia | 52 | 343k | 45% | 0.21 -> 0.60 | commerce 46%, banks, ranching, tin (Catavi-Siglo XX, Huanuni), Corocoro copper, railways | the non-farm workforce (1950 census: 72% in farming) is used up: value per mine worker, not missing buildings |
| URU Uruguay | 46 | 365k | 47% | 0.39 -> 0.68 | commerce 44%, banks, Rincón del Bonete dam, ranching, frigoríficos | the 70% workforce rule binds |
| VNZ Venezuela | 44 | 395k | 16% of the post-A gap | 0.16 -> 0.26 (about 0.5 with A) | commerce 52%, oil (Zulia) 20%, banks 19% | 82% of the workforce already works in buildings; oil's value per worker would need about 190 oil rig levels |

Commerce (`service_sectors`) carries 35-63% of each gain, as in the earlier rounds (the user accepted option (b),
every service row, for those). **Venezuela, Bolivia and Uruguay are output-per-worker cases**, like the L2 class: their
researchers stopped where the history ran out, and say the rest needs more value per worker (oil and mining above
all), which the L2 design takes up. Sources and certainty are in each file's rows and section 5; the researchers
found few 1946 figures (1938, 1950 and 1954 figures stand in), and every proposal lists the facts not checked.
Several existing 1946 entries look unhistorical and were left unchanged (Hong Kong's tank, motor and pharmaceutical
levels; Palestine's iron and copper mines; Guatemala's steelworks and munitions; Venezuela's steelworks and tank
factory; Uruguay's 24 trade-centre levels).

Review (independent sub-agent, 2026-11-28): no blocking error; every row's arithmetic, cap, arable count, merge and owner type
reproduced; the check passes for all nine. Fixed after it: Uruguay's telephone row owner (the existing entry is a
financial district's, so the merged level is too), the Bank of London and South America (not the London and River Plate,
merged 1923), Tel Aviv and Jaffa as two municipalities, the Arab citrus districts named beside the Jewish ones, Kucova
without its 1950 name, the Banco de Guatemala's opening (1 July 1946), YPFB (December 1936) and Standard Oil's
expropriation (March 1937) as two events, two citation slips. Still doubtful and flagged in the files: Venezuela's three
Miranda oil levels (the eastern fields may lie in the mod's Bolivar state), Ecuador's balsa and pre-boom bananas,
Albania's manor-house owners after the 1945-46 land reform, workforce use at 67-68% of rounded spare figures (URU, HKN,
PAL, VNZ Miranda).

**These nine have no major-city list in the applier, so the figures assume option (b), every service row.** Under the
older rule (services only in listed major cities) all their service rows would drop; share of the gap without services:
VNZ 7.9%, ECU 46.6%, BOL 24.2%, URU 26.2%, LEB 36.9%, HKN 33.3%, PAL 60.1%, ALB 72.6%, GUA 56.8%.

Question F: which of the nine to apply (all, or by country), under option (b) as before, and whether L3 may scale them
up (`l3_up`, default no)?

## G. Farms in Czechoslovakia, Hungary and Romania

The open note of 2026-11-26 (no farms, plantations or ranches in five Eastern Bloc histories) is half closed: the 12b
additions gave Yugoslavia 10 farm, 3 plantation and 3 ranch levels and Bulgaria 11 plantation and 4 ranch levels.
Czechoslovakia (ratio 1.00 after L3), Hungary (1.00) and Romania (1.34, section C) still have none: their farming is
all subsistence. Adding commercial farms there would move workers out of subsistence and raise GDP, and L3 would then
scale their industry down to stay on target.

Question G: research commercial farms for Czechoslovakia and Hungary (and Romania with C), or leave farming to the AI's
first years?
