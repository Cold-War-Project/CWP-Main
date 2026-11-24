# Economy rebuild: progress

State of the build on branch `full-economy-rebuild`. The implementing agent reads this first in every session and updates it after every step ([`CLAUDE.md`](CLAUDE.md) §7). Write entries so that a reader with no other context can act on them.

## Phases

Status: `not started`, `in progress`, `built` (static checks clean), `launched` (no new error.log lines), `checkpoint pending` (built, launched and reviewed; waiting for an observer run; the next phase may start), `accepted` (acceptance checks and review done).

| Phase | Work | Status | Completed at commit | Notes |
|---|---|---|---|---|
| 0 | Plan folder committed; reference for 1.15.2; inventory incl. vanilla references; history chain driver; `tools/econ_bench` extended and baseline requested; the eight architecture tests | not started | | |
| 1 | Mining | not started | | |
| 2 | Core foundations | not started | | |
| 3 | Providers, the university, the barracks and administration security PMG | not started | | |
| 4 | Scripted passes | not started | | |
| 5 | Services split | not started | | |
| 6 | Rural mechanics | not started | | |
| 7a | Module A: goods, Fertiliser Plant, farm PMs, mechanisation | not started | | |
| 7b | Module A: water and Irrigation Works | not started | | |
| 7c | Module A: land potential, projects, soil health, land loss | not started | | |
| 7d | Module A: agricultural policy, Grain Reserve, food security | not started | | |
| 7e | Module A: farm organisation and transition shocks | not started | | |
| 7f | Module A: climate and harvest conditions | not started | | |
| 7g | Module A: megaprojects | not started | | |
| 8 | Manufacturing | not started | | |
| 9 | Research and companies | not started | | |
| 10 | Politics, AI, interface | not started | | |
| 11 | Informal Economy | not started | | |
| 12 | 1946 history and calibration | not started | | |
| 13 | Housing and recalibration | not started | | |

## State at import (2026-11-24)

- The plan was copied into `docs/economy-rebuild/`. No mod file has been changed for the rebuild.
- Branch `full-economy-rebuild` was at the head of `CWP2` (`054a4b285`) when the plan was imported.
- The calibration pass the plan calls "done in the mod" (build spec §2.2 R9-2 and §12, GDP document §12) was made in an offline copy of the mod and is not in this branch, which is `CWP2` plus the plan. Checked: `grain` costs 20 and `professional_services` 90 in `common/goods/00_goods.txt`; `cwp_low_yield_subsistence` is not defined anywhere under `common/`. It is ignored (R10-4): calibration is phase 12.
- `building_skyscraper` appears 275 times in 15 files under `common/history/buildings`, as the spec says. The spec's other counts were not rechecked.
- `gdp-calibration/` was copied without `model*.json` and `stage/`; its scripts still default to `D:/` paths. `state_country.csv` matched this branch's (state, owner) pairs, 779 of 779, in the review of 2026-11-24.
- Vanilla files in folders the mod does not replace reference keys the plan removes (review of 2026-11-24, not checked one by one, some may already be stubbed): about 13 files name the three institutions (for example `common/journal_entries/00_scotland_yard.txt`, `common/power_bloc_principles/00_power_bloc_principles.txt`, `events/discrimination_events.txt`), 4 name old mine buildings or groups (`common/terrain/01_terrain.txt`, `common/scripted_triggers/00_gfx_route_graphics_triggers.txt`, `events/law_events/law_events.txt`, `common/scripted_buttons/03_paraguay_scripted_buttons.txt`), and `common/modifier_type_definitions/01_building_modifier_types.txt` names old goods. In the mod, the three institutions are referenced in about 30 files, including `common/scripted_effects/00_starting_law_packages.txt` and `common/ai_strategies/`. Recount all of this in the phase 0 inventory.

## Verification tests (spec §4.2)

| # | Result | Date, game version | Fallback taken |
|---|---|---|---|
| V0 | | | |
| V1 | | | |
| V2 | | | |
| V3 | | | |
| V4 | | | |
| V5 | | | |
| V6 | | | |
| V7 | | | |
| V8 | | | |
| V9 | | | |
| V10 | | | |
| V11 | | | |
| V12 | | | |
| V14 | | | |
| V15 | | | |
| V16 | | | |
| V17 | | | |
| V18 | | | |
| V19 | | | |

V13 is void (round 8, R8-3).

## History chain

Pristine commit (history and state regions): not set.

| Order | Step | Script | Last printout (totals before and after) |
|---|---|---|---|

## Baselines and observer runs

| Purpose | Commit | Request or run id | Result |
|---|---|---|---|

## `[default]` choices

| Date | Phase | Choice | Why | Where it is recorded in the spec or FP |
|---|---|---|---|---|

## Open questions for the user

None yet.

## Removals made

The user's word is given for every removal that is part of the rebuild (R10-3, [`CLAUDE.md`](CLAUDE.md) §5.8). Record each one here.

| Phase | Keys removed | References before conversion (mod / vanilla) | Removed-key report after | Commit |
|---|---|---|---|---|

For the three institutions, also list what their removal takes away that the new public services don't replace.

## Shared files touched

| Phase | File | What changed |
|---|---|---|

## Untested in game

Nothing built yet.

## Facts in player-facing text not checked against a source

None yet.

## Session log

| Date | Done | Next |
|---|---|---|
| 2026-11-24 | Plan imported; instructions (`CLAUDE.md`), kickoff prompt and this file written; round 10 recorded in the spec (§2.3, §8, §9) and the FP (§44, Appendix C.5): Module A built, optional modules Housing and Informal Economy, removals approved including the three institutions, the offline calibration ignored. A first draft of the instructions was reviewed independently; the round 10 corrections were made after that review | Phase 0, starting with committing this folder |
