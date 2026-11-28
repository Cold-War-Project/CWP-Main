# Phase 12b: researched 1946 building additions, for approval

Written 2026-11-28. **Nothing here is applied**: the chain step `gdp_additions` exists and does nothing until countries are listed in `gdp-calibration/additions_approved.json`. Numbers are from the GDP model on this branch (G1, L1 and L3 in place), not from a game.

## 1. What this is

The level scaling (L3, chain step `gdp_levels`) cannot reach 50 countries (class `research` in `gdp-calibration/plan_levels.csv`). 34 of them are too poor: so few people work in buildings that no multiplier on the existing buildings can raise their GDP (India's building jobs are 2% of its workforce; it would need ×17.5). 15 small ones are too rich even at the 0.2 floor (section 6).

For the six largest of the poor ones the offline copy has researched proposals: buildings each economy really had in 1946, placed in the states where they were, with sources and certainty per row (`gdp-calibration/proposals/proposal_<TAG>.md`, with the data packs `datapack_<TAG>.md`). They were written on 2026-11-24 against the offline copy, and the lead developer approved them there with the rule "core + city services". Under R10-4 that approval does not carry over: this document re-checks them against this branch and asks again.

## 2. The re-check

| Check | Result |
|---|---|
| Rows | 309 rows in the six proposals |
| Building and method keys | Valid against the pristine history (`3316f3766`) and its mod: no unknown building, no method outside its building (`apply_additions.py --dry`, problems: none). Against this branch's converted history they are not: 9 old mine keys (iron, lead, copper, bauxite, sulfur), the old coal-mine method, skyscrapers. So the step runs **first**, on the pristine history, and the existing conversions (`conv_mines` to the four mine groups, `conv_offices` to office blocks ×4, and the later steps) treat the added levels exactly as the 1946 ones. Preview: "old keys left: none" after the mines step |
| States | All 309 rows are in states the country owns in 1946 (`common/history/states`); the applier creates no building in a foreign state |
| Merges | Rows marked "merge" raise the levels of an existing building of the same owner type in that state, else add a new block, as before; merge targets on this branch: HND 77, SPA 115, THA 33, YUG 6, ETH 10 levels raised |
| Chain | A `chain.py --dry` preview with all six (`CWP_ADDITIONS_PREVIEW=all`) runs every step cleanly |

## 3. Effect (model, ratio of model GDP to Maddison 1946)

| Country | People | Now (after L3) | (a) core + city services | (b) every proposed row | Proposed for the offline copy |
|---|---|---|---|---|---|
| India (`HND`) | 423 M | 0.67 | 0.80 | **1.00** (now in the scaling class) | 100% of its gap; 81% of the gain is `service_sectors` |
| Spain (`SPA`) | 28 M | 0.56 | 1.02 | 1.00 | 69% of its gap (historical sectors run out) |
| French West Africa (`WAU`) | 21 M | 0.67 | 1.00 | 0.99 | 98% |
| Thailand (`THA`) | 19 M | 0.72 | 1.00 | 1.00 | 99% (69% `service_sectors`) |
| Ethiopia (`ETH`) | 18 M | 0.65 | 0.81 | 0.81 | 98% |
| Yugoslavia (`YUG`) | 16 M | 0.67 | 0.96 | 1.00 | 68% |

After L3 the four that move into the scaling range are trimmed to target; India under (a) and Ethiopia stay in `research`. Benchmark error over all countries: ×1.56 now, ×1.56 with the additions (they are within the benchmarks' rounding; the gain is in these six).

**(a) and (b) differ only in `building_service_sectors`** (commerce, transport, personal services): (a) adds it only in the major-city states (India: Bengal, Bombay, Madras, Delhi, Punjab, Sindh; Bangkok; Madrid and Barcelona; Belgrade and Zagreb; Dakar and Abidjan; Addis Ababa), (b) everywhere the proposals put it. India's proposal places 432 of its 767 service levels outside the six city states (provincial towns' bazaars, carters, moneylenders, shops); (a) leaves them out.

## 4. What each proposal adds (largest first)

- **India**: commerce and services (767 levels; 335 under (a)), textile mills (102: Bombay, Ahmedabad, Kanpur, Coimbatore), tea (26: Assam, Bengal, Nilgiris), banks, coal (58: Jharia and Raniganj), food processing, steel (25: Jamshedpur, Burnpur, Bhadravati), telegraphs and telephones, film (Bombay).
- **Spain**: commerce and services (about a third), offices in Madrid, Barcelona, Bilbao and Valencia, food processing (olive oil, canning), Asturian and Leonese coal, Basque iron and steel, Andalusian lead, copper (Rio Tinto) and sulfur, Catalan textiles; stops at 69% because Spain's non-farm employment then matches 1950.
- **French West Africa**: Ivory Coast coffee and cocoa, Dakar's commerce and port trade, Senegal groundnuts; no mines (Guinea's bauxite and iron start in the 1950s).
- **Thailand**: Bangkok commerce and transport, rice milling, banks, northern teak, fisheries, Siam Cement; tin and rubber cannot be represented (no tin mine or rubber plantation building).
- **Ethiopia**: coffee (Kaffa, Jimma, Sidamo, Wollega, Harar), hides and skins, Addis Ababa's trade and services.
- **Yugoslavia**: urban commerce (Belgrade, Zagreb, Sarajevo, Ljubljana, Split), forestry, hydro on the Krka and Cetina and at Jajce, Bor copper, Trepča lead, Dalmatian and Istrian bauxite, Bosnian iron and coal; stops at 68% (the existing light industry already holds twice Yugoslavia's real industrial workforce).

Facts in the proposals are marked high, medium or low certainty per row with their source (`GK` = general knowledge, not checked against a source); `datapack_<TAG>.md` holds the data they rest on.

## 5. Questions

1. **Which of the six to apply?** Recommended: all six.
2. **(a) core + city services, or (b) every proposed row?** (b) brings India to target (0.67 → 1.00) and is what its proposal was written for; it adds service-sector levels and urbanization in provincial states (which also feeds Urban Centers, reach and the Informal Sector's entry test). (a) is what the lead developer chose for the offline copy and leaves India at 0.80. Recommended: (b) for India's sake, or (a) if provincial commerce should come from the game rather than the history.
3. **The other 28 too-poor countries** (Peru, North Korea, Indochina `DAI`, Afghanistan, Nepal, Bulgaria, Venezuela, Bolivia, Uruguay, Ecuador and Lebanon with model GDP at or below zero...; full list: class `research` with `m_required` above 1 in `plan_levels.csv`): no proposals exist. Options: research proposals for the larger ones in the same way (a sub-agent per country, then this review again), or leave them for now. Ecuador's and Lebanon's negative model GDP points to history errors (inputs above outputs) worth finding first.

## 6. Not covered here

- **Too rich at the floor** (15 small tags: Gambia ×4.5, Guinea-Bissau ×3.4, Eswatini ×3.3, Oman ×2.2, Mongolia, Bhutan, Djibouti, Fezzan...): cutting further means removing single-level entries (the offline copy removed 164 with approval, `proposals/removals_group_C.md`) or `cwp_low_yield_subsistence`. A separate list for approval.
- **L2** (output per worker, 20 fully employed economies): a design question.

## 7. To apply after approval

Write `gdp-calibration/additions_approved.json` as `{"tags": ["HND", ...], "all_services": true}` (`false` for option (a)), run `python docs/economy-rebuild/tools/chain.py --mod . --pristine 3316f3766`, commit the history with the printed totals.
