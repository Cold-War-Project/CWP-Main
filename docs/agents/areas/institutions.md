# Institutions as state capacity

Design intent (Jack, 2026-11-19): institutions are **state capacity** for everything that takes capacity to pull off. A multiracial democracy needs investment in Citizenship and Voting just as healthcare needs the Health System. Every level grants authority. Low-capacity states (most of post-colonial Africa, much of India and China) tend to under-invest and so fail to develop; states with established bureaucracies invest more readily and pull ahead in standard of living and development. That must come from mechanics, never from dated or forced outcomes (`AGENTS.md`).

Audit of `CWP2` @ 067047b1, 2026-11-19. Read-only: nothing below is implemented yet. Static reading only; numbers marked *(run)* need an observer run to confirm.

## What exists

16 institutions in `common/institutions/00_institutions.txt`, each attached to one law group (`institution = ...` in every law of the group):

| Institution | Law group | Base effect per level (besides authority) |
|---|---|---|
| Administration | bureaucracy | tax capacity +20, decree cost -5% |
| Judiciary | judiciary | **authority +10** (others +5); loyalists from legitimacy +5% |
| Voting | distribution_of_power | wealth threshold -5. No legitimacy: see the engine note below the table |
| Citizenship | citizenship | none |
| Church and State | church_and_state | none |
| Free Speech | free_speech | none |
| Home Affairs | internal_security | coup resistance, activism growth -5% |
| Police | policing | turmoil effects -10% |
| Economic System | economic_system | market access price impact, government dividends |
| Corporate Affairs | corporate_affairs | +0.5 company slot and +0.5 free charter per level (each corporate-affairs law adds a flat +1 slot and +1 charter: +1 at level 1, +3 at full; fractions floor), economy of scale cap +5. See [companies.md](companies.md) |
| Land Reform | land_reform | subsistence arable minimum -0.02; every land law reserves 0.02 x its maximum level, so the share never goes below zero |
| Schools | education_system | innovation +10, tech spread +5 |
| Health System | health_system | working adult ratio +1% |
| Workplace Safety | labor_rights | working conditions -20% |
| Social Security | welfare | welfare payments +0.18, food security +2% |
| Border Control | migration | migration restrictiveness +2 |

**Pictures.** `background_texture` is a strip about 1575 x 103 on the screen; the name covers its left third, the level lamps its right quarter. All 17 institutions have a strip cut from our own paintings: `tools/icon_art/institution_strips.py` holds the tables and draws them. Schools (a lecture hall), Health System (a tap in a tenement yard: public hygiene) and Church and State (a priest in a march) come from full-size paintings that are not in this repository (`--paintings`). Art we still need: a police station or patrol (Police shows soldiers before a crowd), a hospital ward, a church beside a town hall, and a welfare office or a pension counter (Social Security shows veterans at a table). Nothing names the photographs `schools.dds` and `health_service.dds` any more (the second has a stock agency's watermark), nor `conscription.dds` in that folder.
**Engine note (31 Dec 2026, seen in game on 0.3.3 and later).** An institution can't give legitimacy. `country_legitimacy_govt_total_votes_add` in the Voting institution showed in its tooltip (+30 at level 3), but the legitimacy breakdown counted only the laws. The bonus therefore sits in the voting laws, with vanilla's values (wealth 65, census 85, universal suffrage 110, single party 100). Expect the same of the other `country_legitimacy_*` modifiers in an institution or `institution_modifier`. `law_politicized_bureaucrats` has such a line (incoherence +5% per level), not checked in game. Whether the Judiciary's loyalists and radicals from legitimacy count is not known yet.

Each law adds a further `institution_modifier`, also per level. Examples: public schools +12.5% education access per level, public health insurance -5% mortality and SoL +0.5, universal suffrage voting power +10, multicultural acceptance bonuses.

**Authority.** Every level gives +5 (Judiciary +10), so the intent "authority from each level" holds. The per-level law modifiers make it lopsided, though. State religion, state atheism, ethnostate and outlawed dissent give +40 per level, single-party state +50, politicized bureaucrats +35. Multicultural, protected speech, universal suffrage, total separation and independent judiciary give 0. At 1946 start levels, institution authority comes to:

| Package (example) | Levels | Base authority | Law authority |
|---|---|---|---|
| liberal_republic (USA, FRA, ITA) | 55 | 300 | 250 |
| soviet_socialist_republic (RUS, YUG) | 62 | 325 | 815 |
| fascist_corporatist_state (SPA, POR) | 55 | 290 | 825 |
| south_asian_dominion (HND, MYM, SRI; as audited in November 2026) | 1 | 5 | 0 |
| colonial_plantation (20 colonies) | 5 | 25 | 30 |

This fits "multiracial democracy costs capacity": a liberal state buys rights, not authority, with its bureaucracy. It also means an authoritarian state gets roughly three times the authority per bureaucracy point.

**Cost.** Levels cost bureaucracy, and the cost is per citizen ("Bureaucracy cost of bringing an Institution Investment to the citizens", `country_bureaucracy_investment_cost_factor_mult`). CWP does not override the vanilla cost define. Bureaucracy comes from Government Administration: 30 per level on organic administration, 150 on filing systems, 300, 450, 600 on later PMs (`common/production_methods/07_government.txt`), and the output is workforce-scaled, so it needs 4,500 clerks and 500 bureaucrats per level. This is the capacity chain already in the game: **tax revenue and literate pops → staffed administrations → bureaucracy → institution levels → tax capacity, literacy, health → more revenue.** A populous, illiterate state pays the full per-citizen cost and can't staff the buildings that pay it. That is exactly the intended trap, coming from mechanics.

Only one law makes capacity cheaper: elected bureaucrats, -10% investment cost per Administration level. Two amendments add -5%.

**Max levels.** Laws and era_1 technologies set them. Radio, telephone, economic_science, academia and medical_science each give +5 to some institutions. Society tiers 4 and 5 (50 countries) start without radio, telephone and medical_science, so poor states can't build Health, Social Security, Workplace Safety, Police, Home Affairs or Free Speech above their law's allowance until the technology spreads. That is a second capacity gate from mechanics.

## 1946 start levels

Set in `common/scripted_effects/00_starting_law_packages.txt` per package, with no per-country overrides:

| Levels | Packages |
|---|---|
| 47 to 62 | liberal_republic, parliamentary_monarchy, social_democracy, soviet_socialist_republic, peoples_democracy, fascist_corporatist, settler_dominion, apartheid, kemalist, japanese_occupation, postwar_military_occupation |
| 33 | latin_american_constitutional_republic |
| 1 to 5 | colonial packages, south_asian_dominion, middle_eastern_constitutional_monarchy, islamic_absolute_monarchy, latin_american_authoritarian, both Chinese packages |
| **0 set** | postwar_parliamentary_democracy (CZH, HUN), peoples_democracy_coalition (POL, ROM, BUL, AZR, KUR, XIN) |

The rich/poor gap is already very wide at the start, which fits the intent. Problems:

1. **Package, not capacity.** Levels follow government form, so capacity is set by constitution, not by the state. The Philippines, Indonesia (a revolutionary republic at war) and Lebanon get the same 55 levels as the USA and France. Bolivia, Ecuador and Venezuela get 2 while Argentina gets 33. Nationalist China gets 4, Egypt, Iran and Thailand 5, India 1. Albania and Mongolia get the USSR's 62.
2. **Eight countries have no levels set.** Czechoslovakia and Hungary, two of the most capable bureaucracies in the region, start at the default minimum, below Bolivia. Poland, Romania and Bulgaria do too.
3. **Odd values inside packages.** Schools are 2 for GBR, the Nordics, the USSR and Japan but 5 for the USA, France and Italy. Voting is 3 in every democracy and is never raised (IG thread, run to 1952); raising mature democracies to 5 gave a small, noisy gain and was not landed.

## How the AI invests

The engine invests bureaucracy surplus by `institution_scores` in `common/ai_strategies`. The scores are additive (the default plus one political strategy) and are all flat `value =` numbers, with nothing conditional on capacity, literacy, deficit or development. Economic System and Corporate Affairs score 200 in every political strategy, Administration 100, Border Control 15. The default strategy scores Social Security -100 (vanilla 10). That is the cause of the welfare gutting; the fix, econ/ai-social-security, is queued.

So the AI's only capacity sense is the bureaucracy it has left over. There's no "build administration so we can afford schools" logic beyond whatever the budget AI does for government buildings. Empty government buildings are downsized after about two years, the hiring trap noted under Economy.

## Fit with the intent

| Intent | Status |
|---|---|
| Institutions cost capacity | **Yes**, per-citizen bureaucracy cost from literate-staffed administrations (vanilla mechanic, untouched) |
| Every level gives authority | **Yes**, +5 (Judiciary +10), plus large law-driven extras for authoritarian laws |
| Multiculturalism and voting rights need investment | **Partly.** Their law effects scale with level, so a low level is a weak democracy, but the base Citizenship, Church and State and Free Speech institutions give nothing beyond authority |
| Low-capacity states under-invest and stagnate | **Mostly from start data.** The mechanic exists, but nothing makes the gap *self-reinforcing*: capacity doesn't make further capacity cheaper (except elected bureaucrats), and institutions work equally well in a district with no administration |
| Established bureaucracies invest and pull ahead | **Not observed.** Western democracies don't raise voting from 3 by 1952 *(run)*; whether they raise anything is unmeasured |

## Jack's decisions (2026-11-19)

- **Do:** track institution levels, bureaucracy and authority in observer runs (proposal 1); a 1946 capacity tier for each country (2); AI investment by capacity, administration first. The AI is the top priority (5).
- **Compounding comes from funding, not discounts.** Drop proposal 3. Bureaucracy begets bureaucracy because higher institution levels raise the state's ability to fund more: Economic System makes companies more profitable, Administration raises tax capacity, and so on. Tune those revenue effects rather than cost discounts.
- **No staffed-administration gate** (drop 4). The incorporated/unincorporated divide already covers it. Make some states unincorporated at the 1946 start for certain countries, but use that sparingly.
- **Keep the authority gap** (6). Democracies having less direct control over their citizens is an intended trade-off.

## Proposals

In order. 1 and 2 are cheap and unlock the rest.

1. **Measure it in observer runs.** Add per-country institution levels (sum and per institution), bureaucracy produced and used, authority, and tax capacity to `tools/econ_bench/save.py`, at 1946, 1950, 1960 and 1980. Benchmark ordering, not values: the level sum should correlate with a real capacity proxy, such as tax revenue as a share of GDP or V-Dem's public-administration indicators, and the gap between the top and bottom quintiles should widen, not close, through 1980. That gives the economy benchmark thread a capacity row next to GDP per capita. It's owned there; this area supplies the extraction.
2. **Start levels by capacity, not by package.** Keep packages for laws, and add a separate `effect_starting_state_capacity_tier_N` (1 to 5) set per country from 1946 evidence: civil service size, literacy, tax/GDP. It scales or caps the package's levels. That fixes IDS/PHI/LEB at 55, CZH/HUN/POL at 0, ROC at 4 and the Latin American cliff, and gives the history thread one number per country to own.
3. **Capacity compounds, mechanically.** Move a cost discount onto the Administration institution itself, about -3% investment cost per level (`country_bureaucracy_investment_cost_factor_mult`), keeping elected bureaucrats' extra. An established bureaucracy then makes every other institution cheaper, which is the "ascend" half of the intent, while a level-1 state pays full price. A low-risk, one-line change.
4. **Institutions have to reach the people.** Add `state_institution_impact_add` (an engine modifier, unused in the mod) to Government Administration's workforce-scaled state modifiers, so a state without a staffed administration gets reduced institution effects. Interior India and China then pay the per-citizen cost but get little back until administration spreads. This is the strongest lever for the "fail to develop" half, and also the riskiest: test the default impact value and the size on a run before tuning.
5. **AI scores follow capacity.** Test whether `institution_scores` accept conditional script values. If they do, raise Administration's score while bureaucracy is in deficit or Administration is below 3 ("build capacity first"), and Schools and Health once Administration is established. If they don't, use separate strategies selected by literacy or bureaucracy. Either way, land the Social Security -100 fix first.
6. **Decide the authority asymmetry.** Keep it (authoritarian states trade rights for control, which is historical), or cap law-driven authority at about +20 per level so a five-level ethnostate isn't worth 225. It's Jack's call. The default recommendation is to keep it and watch authority in the runs from proposal 1.
7. **Give the three empty institutions a base effect.** Citizenship (acceptance or assimilation scaling), Church and State, and Free Speech currently do nothing at the institution level beyond authority. Small base effects make "investing in multiculturalism" a visible choice in every law, not only multicultural.

## Fit with economic tuning

Institutions are a lever that changes the *slope* of development, not its level. That suits the benchmark's need for India and Africa to stay low and Japan and Germany to climb, without dated modifiers. Suggested sequencing with the economy benchmark thread: land proposal 1 with the next bench change, then 2 and 3 together on one observer run, compare GDP-per-capita spread and capacity ordering with the current baseline, and only then try 4. Proposal 4 interacts with arable land and subsistence tuning, so give it its own run.

## Implementation (branch `feat/institution-capacity`, 2026-11-19)

Stacked on `econ/ai-social-security` (ac5610fab), which fixes the default strategy's Social Security -100.

### Why the AI didn't invest: the spending cap

`institution_scores` do accept conditional script values (vanilla 1.15.1 uses `if = { limit = { has_journal_entry = ... } multiply = 2 }` inside them, and the root is the country). The scores weren't the main problem, though. In run 69ca9a5ba (CWP2 + social security fix, 1946-51) the 46 states with 30+ levels raised **no institution at all** in five years and cut every kind (workplace safety 64 levels, border control 65, citizenship 54), with 2-3x spare bureaucracy (GBR used 33k of 100k). The binding constraint is `NAI MAX_INSTITUTION_SPENDING_BASE` / `_PER_INSTITUTION` (vanilla 0.015 / 0.005): the AI only raises an institution while its institution bureaucracy spending stays under that share of weekly GDP, and at CWP's bureaucracy scale every developed state is above it from day one. A x10 test (508bb87a2, 1946-49) raised 212 levels against 66 on the baseline; GBR/FRA/SWE grew 2-3 levels instead of losing them.

The cap scales with GDP, so it is also the funding-based compounding Jack asked for: a richer state may put more of its bureaucracy into institutions. The same goes for the existing revenue effects: Administration's tax capacity and Economic System's dividends and market access. No cost discounts were added.

So rich democracies never raised voting from 3 because the AI raised nothing; the cause was neither a bureaucracy shortfall nor the scores.

### Changes

| File | Change |
|---|---|
| `common/defines/cwp_ai.txt` | `MAX_INSTITUTION_SPENDING_BASE` 0.15, `_PER_INSTITUTION` 0.05 (x10; noted in [ai.md](ai.md), change 9) |
| `common/ai_strategies/00_default_strategy.txt` | Administration +300 while below level 3, +150 while short of bureaucracy (`approaching_bureaucracy_shortage` or `bureaucracy < 0`); since 2026-11-20 both only while `cwp_ai_state_affordable` and `cwp_ai_tax_capacity_binds` hold. Schools, Health System and Economic System add `cwp_ai_institution_after_administration` |
| `common/script_values/cwp_institution_values.txt` | `cwp_ai_institution_after_administration`: -120 below Administration 2 (since 2026-11-20 only while the Administration push is active), +60 from Administration 3 with bureaucracy to spare (since 2026-11-20 only while affordable) |
| `common/buildings/07_government.txt` | Government administration `ai_value`: 1000, +1000 where the state taxes past its capacity, +500 while the owner is short of bureaucracy (vanilla's rule without its Victorian journal entry) |
| `common/scripted_effects/cwp_state_capacity_effects.txt` | `effect_starting_state_capacity_tier_1..5`: cap every institution at the tier, and from tier 3 floor the core six (Administration, Judiciary, Police, Economic System, Schools, Health System) at tier-2 where the laws allow them |
| `common/history/countries/*.txt` (all 138) | One `effect_starting_state_capacity_tier_N = yes` line at the end of each country block, after the law package |
| `common/history/states/00_states.txt` | Four states unincorporated at start (below) |

Observer tracking is on a separate branch, `tools/econ-bench-institutions` (one commit on the economy thread's 7ee874308): `save.py` `extract_capacity()` (institution levels and their sum, authority and free authority, bureaucracy produced and used, incorporated population share), tax take and tax lost over capacity (`building_tax_waste`; tax capacity itself isn't in the save), `aggregate` metrics, and `capacity.py` (Spearman of level sum vs the 1946 tier and vs GDP per capita, top-minus-bottom quintile gap, levels raised and cut between samples, per-country table) wired into `geo_report`. Save facts: `institutions` database entries carry `institution`, `investment`, `country` (plain id); authority and bureaucracy sit in the `ai` section's `spending_variables` (country id there is the plain id; ids at or above 16777216 are real countries and must not be masked); `weekly_income` slots 1/2/3/4 are income, poll, pop-paid and dividends tax, 0, 5 and 6 are unidentified (slot 5 is large for overlord and colonial powers), 7 is the investment-pool transfer (not a tax), 9 tariffs, 10 government dividends (see economy-benchmarks.md).

### 1946 capacity tiers

Packages still set laws and the levels their constitution implies; the tier says how much of that the state could staff and fund in 1946. Evidence weighed: civil service tradition and reach, literacy, tax take. The history thread owns this table; change a tier by editing the country's one line.

| Tier | Cap / core floor | Countries (reason) |
|---|---|---|
| 5 | 5 / 3 | AST Australia (Commonwealth wartime tax state, literacy ~97%); BEL Belgium (literacy ~97%, strong fiscal state); CAN Canada (Ottawa civil service, wartime tax state); DEN Denmark (Nordic bureaucracy, literacy ~99%); FIN Finland (Nordic bureaucracy, literacy ~95%); FRA France (Napoleonic prefectoral state, literacy ~96%); GBR Great Britain (Whitehall civil service, literacy ~99%, tax ~35% GDP); JAP Japan (Meiji bureaucracy intact under occupation, literacy ~95%); LUX Luxembourg (literacy ~99%, small efficient state); NET The Netherlands (literacy ~99%, strong fiscal state); NOR Norway (Nordic bureaucracy, literacy ~99%); NZL New Zealand (welfare state since 1938, literacy ~98%); RUS Russia (Soviet party-state apparatus, total extraction, literacy ~90% (claimed)); SWE Sweden (old Nordic bureaucracy, literacy ~99%); SWI Switzerland (cantonal+federal admin, literacy ~99%); USA United States of America (federal civil service, literacy ~97%, wartime tax take ~25% GDP) |
| 4 | 4 / 2 | AOZ American Occupation Zone (German Beamtentum under occupation); ARG Argentina (literacy ~86%, Peronist state expanding fast); AUS Austria (Habsburg civil service tradition, occupied); BOZ British Occupation Zone (German Beamtentum under occupation); CZH Czechoslovakia (interwar Czech civil service, literacy ~95%); DDR German Democratic Republic (German Beamtentum, Soviet zone); FOZ French Occupation Zone (German Beamtentum under occupation); HUN Hungary (strong Habsburg-era administration, literacy ~90%); ICL Iceland (literate, tiny administration); IRE Ireland (British-model civil service, literacy ~95%, low tax); ITA Italy (unified prefectoral state, literacy ~86%, weak south); SAF South Africa (effective white administration and tax state; capacity narrow by race); URU Uruguay (Batllist welfare state, literacy ~90%) |
| 3 | 3 / 1 | BRZ Brazil (Vargas' DASP civil service, literacy ~50%); BUL Bulgaria (literacy ~75%, centralised); CHL Chile (literacy ~75%, stable administration); COS Costa Rica (literacy ~79%, stable); CUB Cuba (literacy ~78%); CYP Cyprus (British colonial administration, literacy ~65%); GRE Greece (literacy ~75%, civil war); HKN Hong Kong (efficient colonial administration); MEX Mexico (PRI state, literacy ~50%); MLT Malta (literate colonial administration); MTB Zimbabwe (self-governing settler colony administration); NEW Newfoundland (Commission of Government, literate); PHI Philippines (US-trained civil service, literacy ~60%, war damage); POL Poland (literate but civil service and intelligentsia destroyed in the war); POR Portugal (literacy ~55%, Salazar's balanced budgets); ROM Romania (literacy ~77%, centralised prefectures); SGP Singapore (efficient colonial administration); SPA Spain (literacy ~83%, Francoist state); SRI Sri Lanka (Ceylon Civil Service, literacy ~58%); TUR Turkey (Kemalist centralised state, literacy ~30% but strong administration) |
| 2 | 2 / - | YUG Yugoslavia (over a million war dead, administration rebuilt from nothing); ALB Albania (literacy ~20%); AZR Azerbaijan (Soviet-backed provincial government); CLM Colombia (literacy ~60%, weak reach outside cities); DCR Dominican Republic (Trujillo's extractive state); ECU Ecuador (literacy ~55%); EGY Egypt (old centralised state, literacy ~20%); GLC Ghana (Gold Coast colonial administration, literacy ~10%); HND India (ICS at the top, literacy ~12%, tax ~5% GDP); IRQ Iraq (Mandate-built administration, literacy ~10%); KKY Kenya (settler colonial administration); LEB Lebanon (confessional state, small administration, literacy ~50%); LZO Zambia (Copperbelt colonial administration); MAO Macao (small colonial administration); MGL Mongolia (Soviet-model state, sparse); MOR Morocco (French protectorate administration); MYM Myanmar (Burma Civil Service, war-wrecked); MYY Malaysia (Malayan Civil Service, war-wrecked); NAM South West Africa (South African mandate administration); NRK North Korea (Soviet-built administration); PAL Palestine (Mandate administration); PER Persia (Reza Shah's ministries, literacy ~15%); PEU Peru (literacy ~45%); PNM Panama (literacy ~65%, small state); PRC Communist China (cadre-run base areas, effective locally); ROC Nationalist China (modern ministries but collapsing fiscal base, hyperinflation); STK South Korea (Japanese-era administration, literacy ~25%, US military government); SYR Syria (French Mandate administration); THA Thailand (royal ministries, literacy ~50%); TUN Tunis (French protectorate administration); VNZ Venezuela (oil revenue, literacy ~50%) |
| 1 | 1 / - | ABU, ADE, AFH, BHN, BHU, BMB, BOL, BRU, BST, BUG, CNG, DAI, DJI, DLA, ELS, EOT, EQA, ERI, ESW, ETH, FEZ, GAM, GNB, GRN, GUA, HAI, HON, IDS, KUR, KUW, LBY, LIB, MGS, MKU, MLD, NEJ, NEP, NIC, OMA, OVM, PPN, PRG, QAT, RWD, SDN, SIL, SLL, SML, SOK, TIB, TNZ, TSW, VNM, WAU, WPP, XIN, YEM, ZZB (little administration beyond the capital) |

### Unincorporated at start (sparing)

Implemented (each was outside its government's direct administration in 1946):

| State | Owner | Reason |
|---|---|---|
| Qinghai | ROC | Ma Bufang's warlord administration; Nanjing's ministries did not reach it |
| Ningxia | ROC | Ma Hongkui's provincial regime, likewise |
| Acre | BRZ | Federal territory (1904-1962), run from Rio, not a state |
| Hyderabad | HND | The Nizam's princely state: own revenue, army and administration outside British India |

Proposed, not implemented: Kashmir (princely state; left alone because the partition content in `cwp_decolonization_effects.txt` and `04_india_buttons.txt` handles it), Canada's Yukon and Northwest Territories, Australia's Northern Territory (federal territories with appointed administrations), Xikang (Liu Wenhui; not a separate state region on the vanilla map). Alaska and Hawaii were already unincorporated.

### Results: 1946-1960 observer runs (one game each, so a signal, not a verdict)

Test `observer/20261119-1726-f17eaa062` (this branch) against baseline `observer/20261119-1816-ac5610fab` (CWP2 067047b19 + social security fix). Extracted with `tools/econ-bench-institutions`.

| | base 1946 | base 1960 | test 1946 | test 1960 |
|---|---|---|---|---|
| Spearman, level sum vs 1946 tier | 0.73 | 0.80 | 0.81 | 0.67 |
| Spearman, level sum vs GDP per capita | 0.64 | 0.81 | 0.72 | 0.81 |
| Top-minus-bottom quintile gap (levels) | 53.5 | **40.9** (closing) | 52.7 | **58.2** (widening) |
| GDP per capita, top fifth / bottom fifth | 33.6 | 50.0 | 35.6 | 53.1 |
| AI levels raised / cut, 1946-60 | | +186 / -927 | | +1084 / -475 |
| World GDP (M) | 3403 | 6661 | 3349 | 7220 |

| Country, 1946 -> 1960 | base: levels, GDP, SoL | test: levels, GDP, SoL |
|---|---|---|
| USA | 53->51, 1944, 18.6 | 54->61, 2199, 25.8 |
| GBR | 57->53, 540, 20.5 | 59->74, 595, 25.8 (voting 3->5) |
| FRA | 55->43, 360, 17.8 | 56->69, 406, 23.0 |
| SWE | 57->46, 53, 23.1 | 59->71, 51, 26.9 (voting 3->5) |
| USSR | 62->48, 480, 21.9 | 64->61, 591, 21.6 |
| Japan | 55->41, 512, 19.1 | 57->61, 560, 17.4 |
| Argentina | 33->31, 100 | 33->47, 115 |
| Turkey | 49->36, 83 | 40->54, 89 |
| India | 2->3, 37 | 2->5, 38 (bureaucracy fully used: 37.9k of 37.9k) |
| Indonesia | 39->12 (collapse 1955), 28 | 12->12, 31 |

Reading: the base AI divests everywhere and the gap closes; with the branch, established states invest (UK and Sweden raise Voting to 5, the USA health and social security) and low-capacity states stay put because they have no bureaucracy to spare, so the gap widens. Rank against the 1946 tier falls to 0.67 as middle-tier states (Argentina, Turkey, Czechoslovakia) build up, while rank against GDP per capita holds at 0.81: capacity follows development, not the 1946 table. Error lines: menu 6 = baseline; end of run 30 (baseline 50), none naming a changed file, all kinds seen in other runs.

Open:
- The USA stays at Voting 3: it uses 113k of its 126k bureaucracy, and elected bureaucrats cap its Administration at 3. More government administration would let it fund more.
- The USSR barely invests (64->61) with 34k spare bureaucracy; its political strategy may score little it doesn't already have at 5. Not looked into.
- Some countries lose every institution at once (ICL, ALB, NRK, YUG, LEB, IDS 1955) in base and test alike, presumably a law or regime reset. That belongs to the politics thread.
- Japan's SoL falls in the test run (19.3->17.4). It's a known Japan problem (economy thread); here it may be run noise.
- Tax/GDP from the save looks high for Brazil and Turkey (30-40%). That's for the economy thread.


## Follow-up (branch `feat/institution-capacity-2`, 2026-11-20)

**USSR barely investing.** At the x10 cap the USSR neither raised nor cut after 1948 (64 -> 61 by 1960, 34k bureaucracy spare). Its laws allow more: Judiciary is held at 3 by puppet judiciary (intended), but Police (militarized police +2, telephone +5) and Schools (compulsory primary +2, academia +5) could reach 5. Its political strategy (egalitarian agenda) scores Schools 150, the highest it has room for. The cause is the GDP-scaled cap again. The USSR runs all its institutions near 5 over 200M people on a quarter of US GDP, so it sits between 1x the cap (needed to raise) and 2x (where the AI cuts). Countries with a similar measured ratio still raised; the engine's own GDP figure evidently differs from the save's `gdp` channel, so read the ratio loosely. At x30 (0.45 / 0.15) the USSR raises Police and Schools to 5 (64 -> 68 by 1958) and keeps 67k bureaucracy spare. Rich democracies change little, because they are limited by the one-level-a-year growth rate rather than the cap.

Run `observer/20261119-2009-4e901e214` (this branch, which also contains `local/history-1946-governments`), 1946-1960.6:

| | x10 (f17eaa062) 1960 | x30 (4e901e214) 1960 | base 1960 |
|---|---|---|---|
| Quintile gap (1946: ~53) | 58.2 | 57.5 | 40.9 |
| Spearman vs 1946 tier / vs GDP per capita | 0.67 / 0.81 | 0.65 / 0.78 | 0.80 / 0.81 |
| AI levels raised / cut | +1084 / -475 | +1119 / -494 | +186 / -927 |
| USSR levels | 61 | 68 | 48 |
| Japan levels | 61 | 70 | 41 |
| UK / Sweden / France levels | 74 / 71 / 69 | 73 / 74 / 58 | 53 / 46 / 43 |
| USA levels, GDP (M), SoL | 61, 2199, 25.8 | 61, 1916, 19.6 | 51, 1944, 18.6 |
| World GDP (M) | 7220 | 6973 | 6661 |

France ends bureaucracy-bound (35.6k made, 35.5k used) and trades levels. The USA's lower GDP and SoL than the x10 run come from a build that also changes 1946 governments (history-1946-governments, the USA's included), on one game each, so they're not attributed to the cap; worth watching in the next staging run. Error lines: menu 6, end 36, none from changed files, all kinds seen in other runs.

**Institution wipes after bankruptcy are engine behaviour, not the AI.** In every bankrupt country (ICL, ALB, NRK, YUG, LEB, SWI, NET...) all institutions sit at exactly 1 within months of declaring bankruptcy (SWI: 1949.2 levels 3-5, bankrupt 1949.6.18, 1949.11 all 1), with no `target`/`growth` on the reset ones. AI cuts go through target/growth at about a level a year, slowed a further 95% by `declared_bankruptcy`. The wipes also happen unchanged at the x30 cap. No script, define or on_action in vanilla or the mod does it, so raising `INSTITUTION_SPENDING_DECREASE_SPENDING_RATIO` would not help, and I left it at 2.0. The only softening would be scripted (record levels on `on_country_default`, restore part after), which the coordinator preferred not to do. Fewer early bankruptcies is the real lever (economy thread). Bankrupt by 1949: x10 run XIN, DAI, LEB, ROC, ALB, ICL, NRK, SWI, NET, YUG; base XIN, ICL, YUG, NRK, DAI, ALB, YEM, SWI, PRC.

**With the AI thread's `fix/ai-admin-affordability`** (branch `feat/institution-capacity-ai-admin`, a merge of both). Their `should_auto_expand` gate (no goods shortage, not in default, not borrowing past 25% scaled debt) and `MONEY_SPENDING_BUREAUCRACY_CRITICAL_THRESHOLD = 0.85` are kept as they are. The only textual conflict was the end of the `NAI` block in `cwp_ai.txt`; both blocks are kept. Our government administration `ai_value` bonuses (taxes over capacity, bureaucracy short) now apply only under the same affordability and input checks. The two don't duplicate each other: `should_auto_expand` governs the building's own automatic expansion, while `ai_value` steers where the AI places government construction, so both paths now agree.

## Serial defaults in China and India (branch `fix/institution-affordability`, 2026-11-20)

Diagnosis from `observer/ai-res-base-831affc99` (CWP2 gameplay hash 9c2502031e0f, 1946-1962). HND defaults and declares bankruptcy 1952 and 1958; the PRC in 1950, 1953, 1955, 1957 and 1962; the ROC is in default from Nov 1946 (civil war: military goods 1.1M a week against 190k income) until it falls.

- **Government administration costs more than these states earn.** HND 1957: offices 148k/week against 103k income (1.44x; GBR 0.05x); PRC 442k against ~430-600k. Cost per unit of bureaucracy is the same everywhere (~4-5 money a week); the gap is revenue. India's GDP per head reads ~1/60 of Britain's (historically ~1/11), its taxes 7-29k/week, and bureaucracy demand scales with headcount: 15k for its states' population (`STATE_BUREAUCRACY_POP_BASE_COST` 4 per 100k) plus ~5k per level-1 institution across 400M people. Below a bureaucracy ratio of 1.0 the engine builds offices regardless of money (ai.md).
- **Interest is ~20%** (superseded, see [interest-rates.md](interest-rates.md)). `base_values` sets `country_loan_interest_rate_add = 0.2`; vanilla's banking technologies (-0.02 each) don't exist in CWP, and `common/country_ranks` cuts it only for great powers (-50%) and superpowers (-75%). HND paid 313k/week on 72.5M debt, the PRC 441k on 111M. Economy thread.
- **Construction.** The PRC ran construction sectors at 0.9-1.2x its income while in debt (budget terms capped at income/2500 points, about all of income).
- **Ours.** No tax is lost to capacity in HND or the PRC, so a higher Administration level buys no revenue; yet our +300 score raised PRC Administration 1 -> 2 around 1959-61, about 13k bureaucracy (~15% of income in offices). It came after most of the defaults, so it isn't the main cause, but it is a wrong push. India had no Administration institution then, so it wasn't affected (it starts with level 1 since 23 Dec 2026, see "India, Burma and Ceylon").

Changes:
- `common/scripted_triggers/cwp_institution_triggers.txt`: `cwp_ai_state_affordable` (not in default, not borrowing at 25%+ scaled debt as in the admin building's money test, and under 50% scaled debt at all, so a weekly surplus doesn't flip it) and `cwp_ai_tax_capacity_binds` (an incorporated state taxes past its capacity).
- `00_default_strategy.txt`: Administration's +300/+150 only when both hold. `wanted_construction_output`: while not affordable, the budget-funded terms are capped at income/10000 (about a quarter of income; x1.25 under the industrial strategies, and the investment-pool and GDP-base terms sit outside the cap) instead of income/2500 (ai.md change 10). It caps the target; whether the AI removes sectors above the target is unconfirmed.
- `cwp_institution_values.txt`: the +60 for Schools/Health/Economic System after Administration also needs `cwp_ai_state_affordable`, and the -120 below Administration 2 applies only while the Administration push is active (otherwise healthy states with low Administration and no binding capacity would hold those three down for good).
- Reviewed by an independent agent: no bugs; fixed its points on the -120, the weekly `taking_loans` flip and stale docs. Open: the engine may cut Administration first in broke states now that its score is 10 there (political strategies add 100).

- `common/history/states/00_states.txt`: Rajputana, Mysore and Malwa (the Rajputana and Central India Agencies and the Kingdom of Mysore, princely states outside British Indian administration) unincorporated at start, like Hyderabad. They carry no population bureaucracy cost until India incorporates them, as it did 1947-50 historically; the AI does that when it can afford it. Gujarat, Bundelkhand and Travancore mixed princely and British districts and were left alone.

Left for the economy thread: the interest rate below great power (now [interest-rates.md](interest-rates.md)), India's revenue (GDP and tax take far below history), and the population bureaucracy cost. More of 1946 India unincorporated (the princely states, about a quarter of its people, were outside British Indian administration) is a further option within Jack's "sparingly".
Left for the economy thread: the 20% interest rate for everyone below great power (replaced in the currency stage 1 draft, currency.md), India's revenue (GDP and tax take far below history), and the population bureaucracy cost. More of 1946 India unincorporated (the princely states, about a quarter of its people, were outside British Indian administration) is a further option within Jack's "sparingly".

## Start administration: ROC, Norway, Switzerland (branch `local/start-admin-capacity`, 2026-11-26)

Start-audit hand-off I1 (`~/forge/notes/start-audit/plans/judge.md` §2.4). Numbers from the 1946.11 save of `observer/20261125-2138-1125213836-179435116-cddb`.

- **Norway and Switzerland collected no income tax.** NOR: taxes 6% of GDP, no income or dividend tax at all, until 1951; SWI: 3%, income tax only from 1947. Same tax laws as SWE (22%) and DEN (28%). The cause is tax capacity: NOR started with 2 administration levels, all in Eastern Norway (Western and Northern Norway had none); SWI 5 for 4.6M people; DEN 15 for 4.3M, SWE 25 for 7M. Income tax appeared exactly when the AI raised NOR to 5 levels (1951) and SWI to 9 (1947). It wasn't our tier-5 institution floor: both ran their bureaucracy at roughly balance.
  Change: NOR 2 -> 9 levels (Eastern 4, Western 3, Northern 2), SWI 5 -> 12 (East 7, West 5), about Denmark's density, all on filing systems (+50 tax capacity per level).
- **ROC started with 700 levels** (646 owned in the save): 58.6k bureaucracy against 42.9k demand, costing 487k/week against 182k income. Demand is 12.3k for the states' population and ~30k for five level-1 institutions across 411M people. The tier-2 cap doesn't bind (all at 1). 236 levels ran organic administration in game (30 bureaucracy per 5,000 workers, against 150 per 4,000 on filing systems).
  Change: every ROC state's levels x0.51 (700 -> 357), organic -> filing systems in history: about 54k bureaucracy for the 43-46k demand, if every level stays on filing systems. Filing systems and mail couriers take paper (about 3.5k for ROC, down from 6.6k), and ROC makes only ~0.6k at start, so the AI may again switch some levels to organic administration as it did in game (236 levels); each switched level gives 120 less bureaucracy, and about 100 switched would put ROC just under demand. Check ROC's PM mix in the test run. This compares with India's landed cut (`local/history-egy-hnd-costs`, 454 -> 155), sized the same way. ROC still runs a war deficit (military goods ~1.1M/week); this only removes the office overhang.
- The history thread owns these files. The edit is small enough to read from the diff (31 ROC blocks scaled, 5 NOR/SWI blocks set or added). Reviewed by an independent agent: no bugs; paper is the open risk.

## Start social security and surplus offices (Dec 2026)

The parliamentary-monarchy, social-democracy and settler-dominion packages set Social Security to 5. In the February 1946 save nine countries
(GBR, CAN, NET, AST, BEL, SWE, DEN, NOR, NZL) spent 45-88% of revenue and 14-35% of GDP on welfare payments and most opened
in deficit. Real transfers, health included, were still only 7-13% of GDP in 1960 in those countries
([Lindert, table 1, OECD data](https://personal.lse.ac.uk/LARCINES/SummerSchool/lindert.pdf)). All three now set 3:
countries at 3-4 paid about 3-10% of GDP in the same save. Turkey is set to 1, Yugoslavia is on state capacity tier 2.

The start bureaucracy rule below only ever adds offices. `python3 -m tools.start_history gaps` also takes them off where a
country has more than its bureaucracy use and its taxpayers need, and moves them to states short of tax capacity (table and formula in
`start-situation.md`, "Start gaps"). The blocks it resizes lose their `start-admin +N` mark, so a rerun of `start-admin` (with a save of the
new history) starts from the new sizes.

## Start bureaucracy (branch `fix/start-institutions`, 2026-12-05)

Jack's Indonesia playtest: tax waste at -100% and a debt spiral from the first month. Cause: at the CWP2 start (first autosave 1946.2.1 of a build with CWP2's history) 45 of 138 countries used more bureaucracy than their offices made, and 19 used at least twice as much, so `administrative_overburden` (vanilla static modifier: tax waste = used / produced - 1, all taxes gone at 2x) wiped out every tax they had: Indonesia, North Korea, Ethiopia, Vietnam (DAI), Lebanon, Yugoslavia, Albania, Hungary, Bolivia, Afghanistan, Nepal and others, plus 26 at partial waste (South Africa 84%, South Korea 83%, the Netherlands 78%, the USA 32%). In the CWP2 observer run Indonesia collected no tax at all through 1948.

**Measuring it.** Effective production = (100 + staffed office levels x the PM's bureaucracy x (1 - input shortage)) x the country's bureaucracy multiplier. The AI's own figure in the save (`spending_variables` `bureaucracy_income`) is not production: it counts offices still queued and ignores input shortages, so a state with no office and ten queued reads covered. Check: every country at effective used/produced >= 2.0 in the 1946.2 and 1946.12 saves had a tax take of exactly 0, every one below had some. The multiplier is the AI figure over the full office output where nothing is queued (clamped 1.0-1.6), else 1.

**The rule.** At the start, used <= 0.85 x effective produced (at least 15% spare), so no country opens with overburden waste and the first year's paper shortages and AI institution raises fit. Levers, in order (tool `python3 -m tools.start_history start-admin`, `tools/start_history/start_admin.py`, rerunnable, marks `start-admin` in each block's `# start_history` comment):

1. **Production method.** Every 1946 government administration runs `pm_filing_systems` (except the PRC's locked Beijing block) (150 a level against 30 on organic administration, for 5 more paper and 1,000 fewer clerks). Every 1946 country knows `economic_science` (EWE does not and has no office). This alone covers Hungary, Bulgaria, Czechoslovakia, Romania, Poland, Switzerland, Austria, Panama, Libya, Cyprus and others.
2. **Levels.** The lobbying institution (added 2026-12-02; three packages, soviet_socialist_republic, peoples_democracy and fascist_corporatist_state, set it to 3) is now capped at the state-capacity tier like the other sixteen (`cwp_state_capacity_effects.txt`). It binds for Albania, Vietnam (DAI), Mongolia and North Korea. The other institution levels stay as the tiers and packages set them; the 1946 schools levels (`zz_cwp_1946_school_systems.txt`) deliberately sit above the tier for literacy and are not touched.
3. **Offices.** Where the first two do not reach the margin, more filing-systems offices: N = ceil((used / 0.85 - produced) / yield), yield = multiplier x 150 x staffing share (at least 0.5) x (1 - shortage) - 1. The shortage is the larger of the start save's and a first-year save's (1946.12, same build), so isolated markets short of paper (Indonesia 0.47) get enough offices. Spread over the country's blocks in proportion; a country without one gets a new block in its capital's region_state block. A rerun with `--save-has-provision` starts from the offices already added and may also take them off again, never more than it added.

No affordability cap. The earlier "administration sized to revenue" cuts (486cb3771, ed40e3bd5) read revenue that the overburden had already wiped out; in the CWP2 run the zero-tax states collected tax as soon as their AI-built offices covered the use (North Korea 0 -> 52k a week, Uganda 0 -> 21k, Indonesia 0 -> 309k with 87 offices), far more than an office costs (650-1,000 a week). The added offices cost about 700k a week worldwide (USA 227 offices, about 7% of its income; Russia 117; Indonesia 57, about 47k).

Locks: ROC and PRC are not touched (the Chinese Civil War thread owns the tags; PRC opens at 0.88, ROC at 0.63). Commit-scoped locks on every building do not stop the office count: Indonesia's three Java blocks were last written by the Dutch-enclave split (6139c25a1, decolonization thread) and get their share. Russia is sized like everyone else (0.94 -> 0.85, +117); the command-economy provision on `econ/command-bureaucracy` adds its offices for the +9 planning cost on top, and each tool keeps the other's mark (expect plain text conflicts in the RUS blocks: rerun both tools). The per-country table is in the start-audit report (`start-audit-2/institutions.md` in the Forge notes).

**Rerun on the combined round-2 tree (460eb0c62 probe, saves 1946.11.1 and 1947.9.1).** Net about -90 offices: the USA (-153), South Africa (-37), Japan (-16), France (-12) and a dozen others shed provision the merged laws and institutions no longer need; Russia (+105), Indonesia (+23), Spain (+20), Ethiopia (+13) and Iceland (+7) gain. India's result (+44) was not applied: by 1946.11 Pakistan had split off with part of its offices, so the save understates British India's 1 January administration (it opened at 0.83). Every country is at <= 0.85 after it except ROC (1.01, locked). The first save of that probe is ten months in, so AI-built or AI-downsized offices count as history (Iceland measured 1 of its 6 offices); rerun on a 1946.2 save when one exists.

Rerun the tool (`--save <first autosave> --later <1946.12 save> --save-has-provision --write`) after any change to 1946 laws, tiers, populations or administration, on a start save of that build. Open: confirm in a run that the tax take of the former zero-tax states is non-zero from the first month, and watch paper prices in isolated markets (Indonesia).

## India, Burma and Ceylon: appointed officials and courts (branch `fix/india-1946-civil-service`, 23 December 2026, untested in game)

The `south_asian_dominion` package gave HND, MYM and SRI hereditary bureaucrats and arbitrary legalism, and so neither an Administration nor a Judiciary institution. The tier table above puts these countries in tiers 2 and 3 because of their civil services, so the laws were a mistake.

- **Bureaucracy: appointed.** The Indian Civil Service was filled by competitive examination from the 1850s, with examinations in India from 1922; it had 980 officers in 1947, about half of them Indian (Wikipedia, "Indian Civil Service"). Ceylon's service also took cadets by open examination (Wikipedia, "Ceylon Civil Service"). Burma's grew out of the Indian one after the separation of 1937; its recruitment was not checked against a source.
- **Judiciary: judicial interference, not independent.** High Court judges held office to the age of 60 and could be removed only on a report of the Privy Council's Judicial Committee (Government of India Act 1935, section 220). But the government appointed, paid and promoted the magistrates who tried most criminal cases (J. D. Young, "The Judiciary and the Executive", Allahabad High Court). That is ordinary justice under executive control, the rule in [start-laws.md](start-laws.md), and the same law as the crown colonies. Ceylon and Burma follow the package; their courts were not checked separately. The settler states' superior courts (SAF, MTB, NAM) stay independent by the earlier ruling in that file; whether their magistrates should count the same way is open there.
- **Level 1 of each,** below the tier cap, as in Nationalist China: every level costs India about 5,350 bureaucracy. The AI can raise them.

**Offices.** Two things have to be covered, both calculated from the 1946 history, not measured:

1. *Bureaucracy.* India opened at 0.83 used / produced on an older build. Losing the hereditary law's -25% population cost adds about 3.7k and the two institutions at most 10.7k; without more offices that would be about 1.4 (40% of taxes wasted).
2. *Tax capacity.* The hereditary law also gave every state 200 tax capacity on a base of 100, against 20 and 5% from Administration level 1. Most Indian states already have far more people than they can tax efficiently (about 7 in 10 by this estimate), so losing it would cut revenue, and in Burma waste would rise from about 1 in 8 to nearly half.

So every state gets the offices it needs to tax what it could before (none to four), and India's remaining ones are spread by size: India 155 to 267 (+112), Burma 10 to 23 (+13, the first ones in Kachin, Mandalay and Shan), Ceylon 6 to 9 (+3). All are marked `start-admin` like the other provisions, for 0.85 or less. Rerun `start-admin` on a start save of this build, but do not let it take off offices a state needs for tax capacity, which the tool does not look at. India can pay: on build 6e9c231ba (November 1946) it took in 473k a week and spent 148k, and an office cost about 660 a week.

Other effects: 200 less authority from arbitrary legalism against about 40 from the two institutions, 15% less political strength for aristocrats, and countries that split off India inherit the new laws.

Check in game: India, Burma and Ceylon show the two laws and level 1 institutions; bureaucracy and authority are positive; no tax waste from bureaucracy in the first months, and tax capacity by state no worse than before; offices find clerks and paper; Pakistan opens solvent after a partition.
## Names that follow the law (Jack, 2026-12-24)

An institution's name depends on the law that provides it: Education reads "Public School System" under Public Schools and "Religious School System" under Religious Schools. Not run in game yet.

- **Names and calls:** `localization/english/cwp/institutions/cwp_institution_names_l_english.yml`; **which law gives which name:** `common/customizable_localization/cwp_institution_names.txt` (one entry per institution, country scope).
- `institution_x` itself is a call that reads the laws of the played or observed country, so every engine text that names an institution follows. With no such country, or no law that provides the institution, it falls back to `cwp_institution_x_generic`.
- **Country panel:** `gui/00_cwp_institution_names.gui` replaces vanilla's `country_panel_institution_item` so another country's institutions are named after *its* laws. It tells institutions apart by comparing names, so no two names may be the same.
- **Laws that are not in force:** the tooltip texts of a law that would replace the current one say "its institution", and modifier names (cost, maximum investment, impact) keep the generic name (`localization/english/replace/institutions/`), because the institution's own name is the one under the current law. Write `$cwp_institution_x_generic$` in a new modifier's text.
- **Known limit:** other engine texts about another country or a power bloc (trigger tooltips such as "Has the X institution", the state incorporation tooltip, principle effects) use the player's name for the institution.
- **When adding a law that provides an institution**, add its name in both files. For a new institution also add a row in the `.gui` file.
- Model: The Great Rework (Workshop) names institutions with `GetCustom` inside `institution_x` and compares `Institution.GetNameNoFormatting` with `Localize('institution_x')` in its GUI.

## What a level of Social Security pays (25 December 2026)

Welfare payments top up every incorporated worker who earns less than a share of the normal wage. Vanilla pays 20% a level, 30% under
old-age pensions. At level 5 that was 150%: from a sixth to four fifths of the workforce drew it, the unemployed in Britain and the
Netherlands lived better than laborers with a job (1962: wealth 28 and 29 against 27 and 26), and it took 46 to 95% of Dutch income in every save up to 1962.

Now each level pays 18% under every law, so level 5 pays 90%. Pensions keep what makes them pensions: 20% more income for dependents a level, minimum
wages, food security, votes. Aid through chiefs still pays 10%, and veterans' pensions add 6% (was 10%).

Share of government income (without the investment pool), at the pops' real wages in saves of 1946 to 1962. "Before" is the level the country had then, 5 unless noted:

| | Before 1946 / 1950 / 1962 | Level 3 now | Level 5 now |
|---|---|---|---|
| Netherlands | 95 / 58 (level 4) / 59% | 15 / 13 / 6% | 33 / 33 / 19% |
| Britain | 77 / 51 (level 4) / 37% | 10 / 13 / 8% | 25 / 31 / 15% |
| Sweden | 81 / 70 / 53% | 6 / 6 / 8% | 19 / 21 / 17% |
| Belgium | 70 / 10 (level 3) / 69% | 12 / 4 / 15% | 24 / 10 / 25% |
| Australia | 61 / 8 (level 3) / 48% | 6 / 2 / 7% | 19 / 8 / 17% |

As a share of GDP, level 5 comes to 4 to 12% in Britain, Sweden, Norway, the Netherlands and Belgium between 1950 and 1962. Real transfers were 8 to 13% of GDP
in 1960 ([Lindert, table 1, OECD data](https://personal.lse.ac.uk/LARCINES/SummerSchool/lindert.pdf); health included, which the game pays for separately). By 1991 it falls to
1 to 6%, below the real 20% and more: wages in the save have outgrown the floor. A game government also collects a smaller share of GDP than a real one.

**Start.** Constitutional monarchies, social democracies, settler dominions (all 5 before) and Turkey's package (4) start at level 3, and so do the
liberal republics such as the USA, Ireland and Austria (2 before), whose level 3 now pays about what level 2 did. The welfare state is there
to be built from 1946 on, one level at a time, and a player may go to 5 at once.

**The AI** scores Social Security in every political strategy, by up to 200, which outweighed the penalty for debt. All these scores are now multiplied by
`cwp_ai_social_security_room`: 0 from level 2 on unless the regular budget, before construction, leaves an eighth of revenue free and debt is
under 30% of the credit limit. The penalties at 40% and 70% of the limit therefore work, and stop at level 2. An eighth and no more: vanilla's AI starts
to cut taxes at a surplus of about a fifth, and running programs already take part of the room (Britain 1946: 15% left at level 3 with programs counted, 32% without).

**The poor.** Under level 5 the unemployed get 40% less than before, about 4 wealth levels, which puts them a little below laborers with a job. Level 3 pays 54%, close to the old
level 2, on which they lived at wealth 13 in the USA in 1946 and 14 in France in 1950: poorer than peasants there, and the reason to build further. Poor laws and wage subsidies pay a tenth less than before. An income of 0.9 of the normal wage was level 3 until now, and in
the 1950 save the unemployed on it lived at 19 to 22 in Denmark, Belgium, Australia and Italy, and at 15 in Canada.

An earlier version of this fix capped pensions at level 3 until technologies of the 1960s and 1970s. It was dropped: no large welfare state could
be built before then, and levels 4 and 5 stayed too dear afterwards.

Not run in game; the figures hold wages and jobs as they were. A run should show Dutch welfare (`weekly_expenses`, item 14) under 20% of income in 1946 and under 40% after,
Britain and Sweden at level 4 or 5 by the early 1950s, and no fall in the level while a country is solvent. If the level drops when the score is 0, give the value a small minimum. The Social Revolution entry
still asks for pensions at level 5, which AI countries now reach later or not at all.
## Obstinance (Jack, 2026-12-26)
When 20% of a state's workforce backs cultural, religious or national movements at 50% activism, the state loses 100% of every institution's effect (vanilla's `OBSTINANCE_MAX` and static modifier `state_obstinance`). With Social Security that made a loop players could not leave: poor pops turn radical, radicals make the movement obstinate, benefits stop, pops get poorer. Jack: keep the hit on institutions, add no separate state modifier, and have obstinance itself dampen the radicals and loyalists that come from changes in standard of living.
- `common/static_modifiers/zz_vanilla_obstinance_modifiers.txt` keeps vanilla's five penalties and adds two, both -50% at full obstinance: radicals and loyalists from standard of living changes, and radicals from political movements (from 50% activism a movement turns 0.5% to 2.5% of its supporters radical each month).
- By its name and text, the first covers only a *change* in standard of living (about 3% of a pop per level, less for the well-off). Pops living below what they expect also turn radical every month (`RADICALS_MONTHLY_FROM_LOW_SOL`), and no modifier type covers that.
- The cut works both ways: a recovery wins people back more slowly too.
- Tried and dropped the same day: a monthly script that paid the lost benefits back through a second state modifier (9c0d8c928). `state_welfare_payments_mult` can't do it either: at full obstinance it would multiply zero.
- With Hearts and Minds (-25%), an African independence modifier (-25%) and emergency powers (-15%), radicals from movements can total -115%. The engine should stop at zero; not confirmed.
- Untested in game. Check: the obstinance tooltip lists all seven effects and fits; whether the first also cuts the monthly radicals from low standard of living; no new error.log lines; over a long run, whether obstinate movements calm down sooner.
