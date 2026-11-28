# Phase 12b: researched 1946 building additions, for approval

Written 2026-11-28; corrected after an independent review the same day. **Applied 2026-11-28** (`488ca4b47`) on the user's answers: all six, option (b), L3 not scaling them up, the Dakar move ported (`fix_ownership.py` in the step; West Africa's duplicated Senegal bank and oil-mill rows trimmed in `gdp-calibration/additions_trim.json`), proposals to be researched for the larger of the other poor countries. Result (model, after every chain step): India 0.92, Spain 0.88, French West Africa 1.00, Thailand 0.96, Yugoslavia 0.92, Ethiopia 0.83; Gambia 4.5 -> 2.0; history levels 75,000 -> 76,789; benchmark error x1.55, 72% within x1.5.

**Researched next** (user: 'the larger ones', defined as 4.5 M people or more and below 0.8 [default]): Iran `PER`, Vietnam `DAI`, Afghanistan `AFH`, Nepal `NEP`, Bulgaria `BUL`, Malaysia `MYY`, West Papua `WPP`, Buganda `BUG`, with `proposals/BRIEF_12b.md` and fresh data packs (`gdp-calibration/datapack.py`). The two Chinas (0.86, 0.92), North Korea (0.83) and Ruanda-Urundi (0.90) are near target. Venezuela (0.15), Ecuador and Liberia (below zero) are left out: their gap is the model's construction sector (inputs and no goods output: Venezuela's 27 levels count -5.7 M a year), which V52 settles. Numbers are from the GDP model on this branch (G1, L1 and L3 in place), not from a game.

## 1. What this is

The level scaling (L3, chain step `gdp_levels`) cannot reach 50 countries (class `research` in `gdp-calibration/plan_levels.csv`). 35 are too poor: so few people work in buildings that no multiplier on the existing buildings raises their GDP enough (India's building jobs are 2% of its workforce; it would need ×17.5). 15 small ones are too rich even at the 0.2 floor (section 7).

For six of the poor countries the offline copy has researched proposals: buildings each economy had in 1946, placed in the states where they were, with sources and certainty per row (`gdp-calibration/proposals/proposal_<TAG>.md`, data packs `datapack_<TAG>.md`). They are India and the five next-largest that the offline copy researched; the Republic of China (404 M people, ratio 0.86) and the People's Republic (97 M, 0.93) are larger than five of them but already near their target and were not researched. The lead developer approved the six for the offline copy on 2026-11-24 with the rule "core + city services"; under R10-4 that approval does not carry over, so this document re-checks them and asks again.

## 2. The re-check

| Check | Result |
|---|---|
| Rows | 309 rows in the six proposals |
| Keys | Valid against the pristine history (`3316f3766`) and its mod: no unknown building, no method outside its building. Against this branch's converted history they are not (old iron, lead, copper, bauxite and sulfur mines, the old coal-mine method, skyscrapers), so the step runs **first**, on the pristine history, and the conversions after it convert the added levels: mines to the four mine groups (merges included), skyscrapers to office blocks ×4 (Spain's 32 added skyscraper levels become 128 office-block levels), farms and plantations through the agriculture steps. Preview: "old keys left: none"; no unknown or misplaced production method in the final history |
| Urban Centers and providers | The urban-center and provider steps size from an estimate of each state's urbanization. It read the pristine history only, so it missed the additions (review); it now reads the history with the additions when step `gdp_additions` has run. Estimate: 10,397 Urban Center levels without additions, 10,604 under (a), 10,708 under (b) (India +115 under (a), +202 under (b); Spain about +60) |
| States | All 309 rows are in states the country owns in 1946 (6 in states it shares with another owner); capped resources and arable land suffice on the pristine maps |
| Merges | Rows marked "merge" raise the levels of an existing building of the same owner type in that state, else add a new block. Levels raised: under (a) HND 77, SPA 115, THA 33, YUG 6, ETH 10; under (b) HND 128, SPA 131, THA 41 |
| Totals | History building levels 75,000 before; +1,286 under (a), +1,796 under (b) (printed by the step) |
| Jobs | Taken from subsistence (the proposals' own figures, at the full proposal): India about 9.6 M, Spain 2.68 M, Yugoslavia 753,000, Thailand 511,000; under (a) India's is smaller (its 432 provincial service levels are not added) |
| Safety | The step applies only approved tags; a preview (`CWP_ADDITIONS_PREVIEW=all`) refuses to run outside `chain.py --dry`; a malformed approval file or a tag without a proposal stops the chain with a message |

## 3. Effect (model GDP ÷ Maddison 1946)

| Country | People | Now | (a) additions | (a) + L3 up | (b) additions | (b) + L3 up |
|---|---|---|---|---|---|---|
| India (`HND`) | 423 M | 0.67 | 0.80 | 0.80 | **0.92** | 1.00 (×1.32) |
| Spain (`SPA`) | 28 M | 0.56 | 0.83 | 0.96 (×1.50) | 0.89 | 1.00 (×1.31) |
| French West Africa (`WAU`) | 21 M | 0.67 | 0.96 | 1.00 (×1.45) | 0.97 | 1.00 (×1.32) |
| Thailand (`THA`) | 19 M | 0.72 | 0.91 | 1.00 (×1.35) | 0.96 | 0.99 (×1.15) |
| Ethiopia (`ETH`) | 18 M | 0.65 | 0.83 | 0.83 | 0.83 | 0.83 |
| Yugoslavia (`YUG`) | 16 M | 0.67 | 0.87 | 0.97 (×1.47) | 0.92 | 1.01 (×1.26) |

"+ L3 up": the level scaling afterwards multiplies all of the country's scalable buildings, the added ones included, by the factor shown. That overrides the proposals' own stopping points: Spain's stops at 69% of its gap because its non-farm employment then matches 1950, Yugoslavia's at 68% because its light industry already holds twice the real industrial workforce. **By default the step does not let L3 scale these countries up** (they keep the additions' result; L3 may still cut them); `"l3_up": true` in the approval file allows it.

**(a) and (b) differ only in `building_service_sectors`** (commerce, transport, personal services): (a) adds it only in the major-city states (India: Bengal, Bombay, Madras, Delhi, Punjab, Sindh; Bangkok; Madrid and Barcelona; Belgrade and Zagreb; Dakar and Abidjan; Addis Ababa), (b) everywhere the proposals put it. What (a) leaves out: India 432 of its 767 service levels (provincial towns), Spain 52 of 88, Yugoslavia 15 (Sarajevo, Ljubljana, Split and others), Thailand 8, French West Africa 3.

## 4. What each proposal adds

- **India**: commerce and services (767 levels; 335 under (a)), textile mills (102: Bombay, Ahmedabad, Kanpur, Coimbatore), tea (26: Assam, Bengal, the Nilgiris), banks, coal (58: Jharia, Raniganj), food processing, steel (25: Jamshedpur, Burnpur, Bhadravati), telegraphs and telephones, film (Bombay), an oil rig in Assam.
- **Spain**: commerce and services (about a third of the gain; 36 of 88 levels under (a)), offices in Madrid, Barcelona, Bilbao and Valencia (32 skyscraper levels, 128 office-block levels after conversion), food processing (olive oil, canning), 41 wheat-farm levels, Asturian and Leonese coal, Basque iron and steel, Andalusian lead, copper (Rio Tinto) and sulfur, Catalan textiles.
- **French West Africa**: Ivory Coast coffee and cocoa (both as `coffee_plantation`, the mod's convention), Senegal groundnuts (30 millet-farm levels as a stand-in: the building choice is low certainty), 17 ranch levels, Dakar's commerce and port trade; no mines (Guinea's bauxite and iron start in the 1950s).
- **Thailand**: Bangkok commerce and transport, rice milling, banks, northern teak, fisheries, Siam Cement; tin and rubber cannot be represented (no tin mine or rubber plantation building).
- **Ethiopia**: coffee (Kaffa, Jimma, Sidamo, Wollega in STATE_AMHARA; Harar in STATE_OROMIA), hides and skins (ranches), Addis Ababa's trade and services.
- **Yugoslavia**: urban commerce (Belgrade and Zagreb; Sarajevo, Ljubljana and Split only under (b)), forestry, hydro on the Krka and Cetina and at Jajce, Trepča lead, Dalmatian and Istrian bauxite, Bosnian iron and coal. Bor copper is **not** added: it needs a copper cap in STATE_EASTERN_SERBIA that the map lacks (the proposal's option A, left out).

**Sources.** Each proposal codes its rows by source; general knowledge (not checked against a source) appears as GK (India, Thailand), S0 (Spain), Y0 (Yugoslavia), S6 to S8 (French West Africa), E5 (Ethiopia). Rows resting on general knowledge alone:

| Country | Rows | Share of the proposal's gain |
|---|---|---|
| Thailand | 7 of 11 (every row cites it) | 31% |
| Spain | 70 of 105 | 33% |
| Yugoslavia | 42 of 64 | 48% |
| French West Africa | 14 of 30 | 21% |
| India | 44 of 89 | 7% |
| Ethiopia | 3 of 10 | 12% |

## 5. Dakar

The offline copy moved Dakar's economy first: 13 Gambian (`GAM`) entries in STATE_SENEGAL (bank, chemical plant, power, textiles, tools, railway...) to French West Africa (`gdp-calibration/fix_ownership.py`), and the West African proposal was sized after that move (`proposal_WAU.md`, last section: it should shrink if the move is made). This branch has not made the move: Gambia still holds that economy (it is ×4.5 too rich), and the proposal's Senegal rows (8 service levels, a bank, 6 oil mills) would duplicate part of it.

## 6. Questions

1. **Which countries?** Recommended: all six.
2. **(a) core + city services, or (b) every proposed row?** (b) brings India to 0.92 (1.00 if L3 may scale up), and is what its proposal was written for; it adds service levels and urbanization in provincial states (Urban Centers, reach, and through reach the Informal Sector's entry test). (a) is the offline copy's choice and leaves India at 0.80. Recommended: (b).
3. **May L3 scale these countries up afterwards?** Recommended: no (the default): it would override the proposals' own limits, by ×1.15 to ×1.5.
4. **Dakar**: port `fix_ownership.py` as part of this step (Gambia's Senegal entries to French West Africa) and drop the proposal's duplicated Senegal rows, or leave Dakar as it is? Recommended: port the move; then the West African Senegal rows are re-sized before the step is run.
5. **The other 29 too-poor countries** (35 minus the six; among them the two Chinas, Persia `PER`, Peru `PEU`, North Korea, Indochina `DAI`, Afghanistan, Nepal, Bulgaria, Venezuela, Bolivia, Uruguay; full list: class `research` with `m_required` above 1 in `plan_levels.csv`): research proposals for the larger ones in the same way, or leave them for now. Ecuador (`ECU`) and Liberia (`LIB`) have model GDP below zero: their histories' inputs exceed their outputs, an error to find first.

## 7. Not covered here

- **Too rich at the floor** (15 small tags: Gambia ×4.5, Guinea-Bissau ×3.4, Eswatini ×3.3, Oman ×2.2, Mongolia, Bhutan, Djibouti, Fezzan...): cutting further means removing single-level entries (the offline copy removed 164 with approval, `proposals/removals_group_C.md`) or `cwp_low_yield_subsistence`. A separate list for approval (Gambia also depends on question 4).
- **L2** (output per worker, 20 fully employed economies): a design question.

## 8. To apply after approval

Write `gdp-calibration/additions_approved.json` as `{"tags": ["HND", ...], "all_services": true, "l3_up": false}` (`all_services: false` for (a)), run `python docs/economy-rebuild/tools/chain.py --mod . --pristine 3316f3766`, commit the history with the printed totals.

## 9. Second round: eight researched proposals

**Applied 2026-11-28** on the user's answers: all eight; commerce accepted as researched; Malaysia's rubber left to commerce; Bulgaria with 1 level of Madan and Rudozem lead-zinc (`building_copper_mine`, Northern Thrace) and without the cement row; West Papua's 1946 population fixed from 5.40 M to 0.70 M (`common/history/pops/12_indonesia.txt`: 650,000 Melanesian, 50,000 Moluccan [default split]) and its small proposal kept. Result after the chain: Iran 0.92, Vietnam 0.93, Afghanistan 0.92, Nepal 0.82, Bulgaria 0.87, Malaysia 1.01, Buganda 1.01; the first six 0.82 to 0.99; **West Papua now 1.94 too rich** even at the L3 floor (its existing buildings, flagged as unhistorical by its researcher, exceed the lower target); benchmark error x1.54, 76% within x1.5; history levels 75,000 -> 77,188.

As proposed (before the answers):

Researched 2026-11-28 by four sub-agents from `gdp-calibration/proposals/BRIEF_12b.md` and fresh data packs; reviewed independently (all eight sound, none needing rework; owner and wording fixes made, listed in a "Review notes" section at the end of each proposal). **Not applied.** Model, with option (b) and L3 not scaling them up:

| Country | People | Now | With proposal | Share of its gap | Commerce's share of the gain | Notes |
|---|---|---|---|---|---|---|
| Iran (`PER`) | 14.4 M | 0.57 | 0.92 | 78% (stops short) | 70% | AIOC's Abadan refinery and fields under a PER private owner; the rest of the gap is the mod's low value per oil worker |
| Vietnam, Tonkin only (`DAI`) | 9.8 M | 0.74 | 0.93 | 71% (stops short) | 67% | The all-Vietnam target applied to the poorer north; Saigon's rice and the rubber are `VNM`'s |
| Afghanistan (`AFH`) | 7.3 M | 0.39 | 0.92 | 92% | 37% | Fruit as vineyards (31% of the gain, low certainty), karakul herds |
| Nepal (`NEP`) | 7.2 M | 0.51 | 0.82 | 62% (stops short) | 59% | The Biratnagar jute mill as one 10,000-job level for a mill of about 2,400 |
| Bulgaria (`BUL`) | 7.0 M | 0.56 | 0.88 | 70% (stops short) | 50% | Tobacco, vineyards; no manufacturing added; Pernik coal impossible (no coal cap) |
| Malaysia (`MYY`) | 5.7 M | 0.73 | 1.01 | 99% | 76% | Commerce stands in for rubber (no rubber building); tin as lead mines |
| West Papua (`WPP`) | 5.4 M | 0.73 | 0.80 | 24% (stops short) | 51% | The mod's population is about 5.4 M; the real one was about 0.7 M (UN, 1954) |
| Buganda, the Uganda Protectorate (`BUG`) | 4.8 M | 0.67 | 1.01 | 103% | 13% | Sized from the 1946 export table in Saben's 1947/48 directory |

Preview with all fourteen countries: history levels 75,000 -> 77,190, Urban Center estimate 10,764 levels, no old keys left; planner error over all countries x1.91 -> x1.77 after L3 (66% within x1.5).

### Questions

1. **Which of the eight?** Recommended: all eight.
2. **Commerce's share.** Five lean on commerce for half or more of the gain (Malaysia 76%, Iran 70%, Vietnam 67%, Nepal 59%, Bulgaria 50%), each stated and argued. Accept, or set a cap (for example: commerce at most half of a proposal's gain, the rest of the gap left open)? Recommended: accept as researched.
3. **Malaysia's rubber**: commerce as now, or the stand-in of its section 5 (10 tea-plantation levels in place of about 11 service levels)? Recommended: commerce (a tea plantation would misname the crop in game).
4. **Bulgaria's options**: add Madan and Rudozem lead-zinc (1 or 2 copper-mine levels, converted to non-ferrous; medium to low certainty)? Drop the cement row (no works named)? Recommended: add 1 level; drop cement.
5. **West Papua's population**: fix it from 5.4 M to about 0.7 M (a separate history change in `common/history/pops/12_indonesia.txt`, outside the chain), instead of or as well as the small proposal? Recommended: fix the population, keep the small proposal, then recompute.
6. **Later, not now**: Iran's oil value (a more productive oil method, the question L2 also raises); Bulgaria's missing coal cap (map data); the unhistorical existing buildings most proposals list (a cleanup pass that would itself move these gaps).
