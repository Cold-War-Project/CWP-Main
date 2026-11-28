# Brief: researched 1946 building additions (phase 12b)

For the researcher writing `proposal_<TAG>.md` for one country. Written 2026-11-28 for the economy rebuild of the Cold War Project mod (Victoria 3 1.15.2, 1946 start). The user decides from the proposal; nothing is applied without approval.

## Why

In the mod's 1946 history some countries are far poorer than they were: the GDP model (`gdp-calibration/`) gives them less than 0.8 of their Maddison 1946 GDP per head, and so few of their people work in buildings that scaling the existing buildings cannot close the gap. The fix is to add the buildings the economy really had in 1946, in the states where they were, sized so their net GDP gain closes the gap. Six countries were done this way (`proposal_HND.md`, `proposal_SPA.md`, `proposal_THA.md`, `proposal_WAU.md`, `proposal_YUG.md`, `proposal_ETH.md`): read `proposal_THA.md` (short) and `proposal_ETH.md` as the model of form, `proposal_SPA.md` for a proposal that stops short on purpose.

## Inputs

- `datapack_<TAG>.md`: population, workforce, the gap in game money a year, and per state the people, the building jobs now, the spare workforce and the existing 1946 buildings.
- `building_values_cwp2.md`: every building that can be added, with its usual 1946 methods, value added, jobs and **net GDP gain per level** (value added minus the subsistence output its workers leave). Use these net gains to size, and these building and method names.
- The pristine mod, where the additions are applied: `docs/economy-rebuild/tools/out/pristine_mod/` (`common/buildings`, `common/production_method_groups`, `common/production_methods`, `common/history/buildings`, `map_data/state_regions`). The additions run **before** the mod's conversions, so they use these pristine names: for example `building_iron_mine`, `building_copper_mine`, `building_skyscraper`, which later become the mod's new mine groups and office blocks.

## Rules

1. **History first.** Add what the economy had in 1946 (or the nearest year with evidence), where it was: name the works, the region, the firm or the export where you can. Size each sector by its weight in that economy, then let the levels' net gains close the gap. Do not invent industries to fill a gap.
2. **The gap.** Sum of net gains about 90-110% of the gap. Stopping short is allowed and expected when the historical sectors run out (as Spain at 69%, Yugoslavia at 68%): say why in the summary. Commerce and services (`building_service_sectors`) may close a remaining gap where commerce really was (towns, ports, trade routes), but say what share it carries.
3. **Keys must exist in the pristine mod.** Every building in `common/buildings`; every method in one of that building's method groups (check `production_methods` of each group in `common/production_method_groups`). Methods from `building_values_cwp2.md` are safe; another method needs that check.
4. **States**: only the country's own states (the data pack lists them; a state may have several owners).
5. **Workforce**: in no state more than 70% of its spare workforce (data pack column).
6. **Resources**: mines, oil, logging, fishing and plantations need the state region's cap or arable land: read `capped_resources` and `arable_resources` / `arable_land` in `map_data/state_regions/*.txt` (the pristine copy above), count what is already there (all owners) and stay within it. If a real 1946 activity has no cap or no building, say so and leave it out.
7. **Owner**: plantations, farms and ranches `manor house`; other private buildings `financial district`; state enterprises `country` (as the existing proposals do).
8. **Merging**: where the country already has that building in that state, write `N (merge: old -> new)` in the levels column, as `proposal_THA.md` does.
9. **Sources and certainty.** Every row cites a source code (listed at the end, with URLs where you used one) and a certainty (high, medium, low). General knowledge that you did not check against a source gets its own code, marked as such. Never invent a figure, a firm, a date or a quotation: if unsure, say so in section 5. Wikipedia-level sources are fine; prefer contemporary statistics (UN, League of Nations, colonial reports) where they exist.
10. **Period names**: the 1946 names of places and firms, with today's in brackets where it helps.
11. **Technologies** (added after the launch of 2026-11-28, where India's telecommunications and media and Spain's electronics failed in game): a new building needs every technology in its `unlocking_technologies` (the mod's own `common/buildings`, not the pristine copy) among the owner's 1946 technologies, listed in `docs/economy-rebuild/tools/out/owner_techs_1946.json`. The check below skips such rows and prints `skipped ... lacks <tech>`: leave them out, or say in section 5 which technology the country would need and why it had it in 1946. A method the owner lacks does not stop the building (the game picks another); prefer methods the owner has.

## Output: `proposal_<TAG>.md`, and nothing else

Sections, as `proposal_THA.md`:

- Title, status line ("proposal for the mod team, not applied; written <date> from `datapack_<TAG>.md` and `building_values_cwp2.md`"), a method paragraph.
- `## 1. Summary`: gap, proposed net gain and its share of the gap, levels and jobs added, a table of gain by building type, the largest sectors, what cannot be represented and why.
- `## 2. Additions`: **one table whose header is exactly**
  `| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |`
  (the applier reads this table): one row per state and building; `PMs` the method keys separated by spaces; `owner` one of `financial district`, `manor house`, `country`; `net gain` = levels × the net gain per level.
- `## 4. Checks`: workforce per state (spare, added, share, within 70%), capped and arable resources (cap, already there, added, total, within).
- `## 5. Unverified facts and assumptions`.
- `## Sources`.

(Section 3 of the older proposals, the history blocks, is not needed: the applier writes them.)

## Check before handing over

From `docs/economy-rebuild/gdp-calibration/`:

```
GDP_MODEL=../tools/out/model_pristine.json ADD_TAGS=<TAG> ADD_ALL_SERVICES=1 ADD_TECHS=../tools/out/owner_techs_1946.json ADD_DB="<absolute path of the mod root>" python apply_additions.py ../tools/out/pristine_mod/common/history/buildings --dry
```

It must end `problems: none` with no `skipped ... lacks` line. It reads only the first table of section 2 and writes nothing with `--dry`. It checks buildings, methods and owners only, **not** caps, arable land or workforce: check those by hand (rules 5 and 6).

## Addendum: commercial-farm proposals (round 3 G, 2026-11-28)

Given to the researchers of `proposal_CZH.md`, `proposal_HUN.md` and `proposal_ROM.md` (countries whose 1946 history held
no farm, plantation or ranch, at or above their GDP target). It replaces rule 2 for them:

- The goal is a historically shaped commercial farm sector, not a GDP gap (a farm level adds about 2,600 a year net;
  step `gdp_levels` scales industry afterwards).
- Size each crop by the share of the country's 1946 agricultural output or workforce produced on commercial,
  market-oriented holdings (estates, cooperatives, state and church land, larger peasant farms selling to the market)
  against peasant self-provision, from contemporary or near-period statistics; state the share chosen, why, and its
  certainty.
- Account for the 1945-1946 land reforms and say who farmed commercially in 1946; the owner stays `manor house` (rule 7),
  with the historical owners named in section 5.
- Rules 3-11 hold (70% of spare workforce, arable land and `arable_resources`, technologies).
- Section 1 gives levels and jobs by building, the workers moved out of subsistence, the share of the agricultural
  workforce now in commercial buildings and the net gain (for information), in place of the share of the gap.
