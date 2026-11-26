# Phase 7f: independent review (build 1d25411bc) and what was done

Reviewer: a read-only sub-agent briefed with the goal, the design, the diff and the rules. Checks that passed: check_mod on 2,068 files gave 0 findings; every harvest-file change carries the hook tag; no date triggers; scopes, emissions and W, the climate loss caps, gains, variables and text were all found correct (details in the review output).

| # | Finding | Done |
|---|---|---|
| M1 | The first countdown ran 4 years, because the region pass of the same year counted one off; a queued step's toast said "five years" | The announcement sets warn_years + 1. Texts say "in five years, or five years after a change already under way" |
| M2 | `cwp_agri_great_green_wall` was read but never set (variable-checker line); the text listed an adaptation that did not exist | `gen_agri_climate.GREEN_WALL`, set by gen_agri from `MEGA_ENABLED`: the read and the text ("of 4", "and the Great Green Wall") appear only with 7g |
| M3 | Event `.1` could be left with one option; judge amendment 23 was not built | Option `.1.e` "Promote drought-tolerant crops" shows where shelterbelts cannot start: state modifier `cwp_agri_drought_tolerant_programme` (millet farms +10% throughput) and country modifier `cwp_agri_climate_programme_cost` (`country_expenses_add`, weekly cost 500), both 10 years [default] |
| M4 | V4 (`var:` in a harvest `chance`) is untested and there is no `bands` fallback | Accepted risk, recorded in PROGRESS: V4 is a blocking launch test (Launches 19). If it fails, the fallback is a `bands` mode (literal trait or flag bands in `chance`), to be built then |
| L1 | Climate restore could overshoot and swing back | The delta is capped at the surplus (`max = -room`, ceiling) |
| L2 | Ranching hit twice by dust storms | The ranching line is dropped. Logging and subsistence farms keep the -0.04 they inherit from `bg_agriculture` [default] |
| L4 | Storms between two New Years cost no soil | `on_harvest_condition_started_in_country` marks the regions with a dust storm |
| L5 | "ploughed" | "plowed" |
| L6 | Message names | Gain and loss warning "Changing Climate"; "Farmland Lost to a Drying Climate"; the 7c Land tooltip names the climate's tenth cap. The tooltip's warnings line still has no climate term (the Climate item shows the countdown) |
| L7 | Parameter comment | Corrected |
| L8 | Smaller departures | `dust_base_chance` 0.002 as planned. Not built, recorded: `climate_base_burn_override`, a dust storm from `.91`, and the rounding asymmetry (losses floored, gains rounded) |
| L9 | PROGRESS out of date | Updated with phase 7 |
