# Economy rebuild: progress

State of the build on branch `full-economy-rebuild`. The implementing agent reads this first in every session and updates it after every step ([`CLAUDE.md`](CLAUDE.md) §7). Write entries so that a reader with no other context can act on them.

## Phases

Status: `not started`, `in progress`, `built` (static checks clean), `launched` (no new error.log lines), `checkpoint pending` (built, launched and reviewed; waiting for an observer run; the next phase may start), `accepted` (acceptance checks and review done).

| Phase | Work | Status | Completed at commit | Notes |
|---|---|---|---|---|
| 0 | Plan folder committed; reference for 1.15.2; inventory incl. vanilla references; history chain driver; `tools/econ_bench` extended and baseline requested; the eight architecture tests | in progress | | Plan committed `16f95f818`. No Forge tools in the 2026-11-24 session (Windows): launches and runs wait for the user |
| 1 | Mining | checkpoint pending | | All of spec 8 phase 1 built (`5bcf355db`..`c54f62722`): goods, groups, mines, PMs, history and state-region conversion, equal-value inputs, references, removals, Mining Royalties, deposit growth and survey decrees, sulphur by-product. Static checks clean. Not launched (no game in this session); independent review running. Urbanization table rows for the new goods (FP 24.3 step 6) are made in phase 4, where the table is built |
| 2 | Core foundations | built, review and launch pending | | `7224190a4`..: goods (`7224190a4`), Urban Center funding and `building_retail` (`4a443e037`), history step and urbanization x100 (`1cf2822a1`), institutions out of play (`658ceb2aa`), docs (`b0a4aed8a`, `c0592c30a`). Not launched yet |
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
| V0 | **Done 2026-11-24.** The user ran `script_docs` in 1.15.2 (with the mod loaded). Engine names: 1.15.2 adds the effect `conclude_journal_entry` and the triggers `can_regime_change`, `has_naval_mission_without_area`, `is_character_interaction_available`; none removed, so every name the rebuild uses holds. Effects, triggers, iterators, event targets, index by scope and database folders rebuilt in the guide (`3289836f7`); the modifier, on_action and custom loc lists stay at 1.15.1 because a mod-loaded run puts mod names in them (a vanilla-only `script_docs` run would refresh them) | 2026-11-24, 1.15.2 | – |
| V1 | **Pass.** `econ/arch-tests` `d360c81f2`, United Kingdom. `state_urbanization_per_level_add = 1` applied with `multiplier = -50` to Home Counties: urban center levels 16,237 to 32,474 (exactly double; urbanization 1,623,700 / 50). With `multiplier = 100` on another state: 85 to 42 (8,500 / 200). Negative multipliers work, `total_urbanization` reads as a value, levels update at the next monthly tick. No log lines | 2026-11-24, 1.15.2 | – |
| V2 | **Pass.** `sg:steel.state_goods_consumption` 945.8, `state_goods_production` 307.4, `sg:electricity.state_goods_consumption` 1,194.5 in Home Counties, read as script values and shown in loc. Market-scope `market_goods_*` not tested (not needed while state reads work) | 2026-11-24, 1.15.2 | – |
| V3 | **Pass with staff.** First pack: a funded building with no workers and no output bought nothing. Second pack (V3b, `fe1315b2e`): with 100 clerks per level and no output it buys paper (120 of 200 clerks hired, 6 of 10 paper bought, so inputs scale with the share of jobs filled), costs $318 under Governmental Expenses and is listed under Goods for Government Buildings; with no workers but a token professional services output it still buys nothing. So the condition is employment, not output: inputs scale with occupancy, and a building with no jobs has none | 2026-11-24, 1.15.2 | Every government-funded building in the rebuild (providers, funding PMGs) employs staff; no token outputs. A building that should only spend money needs at least a few jobs per level |
| V4 | | | |
| V5 | | | |
| V6 | | | |
| V7 | **Pass.** `state_region = { add_arable_land = 10 }` on Home Counties (map value 286): 'from local geography' +296 at the start and +296 after save and reload. Split regions not tested | 2026-11-24, 1.15.2 | – |
| V8 | | | |
| V9 | | | |
| V10 | | | |
| V11 | | | |
| V12 | | | |
| V14 | | | |
| V15 | | | |
| V16 | | | |
| V17 | | | |
| V18 | **Fail for choices the AI disagrees with.** At game start 148 AI ferro-alloy mines were set to `pm_exploration_programme` (no unlock conditions, so every activation applied); by 1946.3.1 only 106 were still on it (42 switched back by the AI in two months). 53 precious metals mines set to `pm_refined_metals_for_market`: 53 kept, a choice the AI likely makes itself. A scripted PM is not a lock | 2026-11-24, 1.15.2 (2 months, not the full year: the result is already clear) | **Lock by law** (spec fallback): a funding-step or drainage PM whose alternatives are disallowed by the active law (`unlocking_laws` / `disallowing_laws`), or a scripted state button with `ai_chance`. Phase 1 is unaffected: it never sets AI mine PMs by script, it only reads the AI's own choice (`cwp_mine_values.txt`). Binds phase 2 (funding steps) and 7b (drainage) |
| V19 | **Pass.** All 24 building-group urbanization values x100 and Urban Center `levels_per_mesh = 100`: London's mesh on the map is the same size as on `full-economy-rebuild`; Home Counties has 16,237 urban center levels (urbanization 1,623,700). Side effects to handle in phase 2: Urban Center employment and outputs are per level, so they also grew x100 (vacancies 56.8M laborers, deposits output 24.8K); and the level counts approach the 16-bit limit (see V20) | 2026-11-24, 1.15.2 | – |
| V20 (new) | **Pass: no level limit, and the x100 scale survives a reload.** Home Counties at threshold -60 reached 40,592 urban center levels and ran on. The crash on loading and unpausing a save (3 of 3 with the first two packs; access violation `C0000005`, not memory) was traced to the **test buildings with no jobs**: run 1 (`full-economy-rebuild`, no tests) and run 2 (third pack `0d1c5c41f`: x100 scale and V20, no test buildings) both saved, reloaded and unpaused without a crash; the first pack's only test building had no jobs and crashed. Added to the modding guide's pitfalls (chapter 15) | 2026-11-24, 1.15.2 | None needed. Rule for the rebuild: **every building has jobs** (also V3) |

V13 is void (round 8, R8-3).

Added by the build:

| # | Item | Result | Fallback |
|---|---|---|---|
| V8b | **Confirmed in game (2026-11-24).** Bullion: 160 gold, 'Building Precious Metals output -100%'. Market: the switch tooltip shows '-100% Building Gold output'. `goods_output_<good>_mult = -1` in a PM's `building_modifiers.unscaled` zeroes that output. Used by the precious metals mine's Output PMG: extraction makes both `gold` and `precious_metals`, `pm_bullion_for_reserves` cancels `precious_metals`, `pm_refined_metals_for_market` cancels `gold`. The modifier types exist (vanilla uses `goods_output_fruit_mult` in harvest conditions); no vanilla PM uses one | Pending a launch: build a precious metals mine, switch the Output PM, read the building's output | Extraction PMs carry `building_throughput_add` by tier and the Output PMs carry the goods output |

## History chain

Pristine commit (history and state regions): `16f95f818` (the plan's import commit; history and state regions identical to `CWP2` `054a4b285`).

Run: `python docs/economy-rebuild/tools/chain.py --mod . --pristine 16f95f818` from the mod root. Never edit `common/history/buildings` or `map_data/state_regions` by hand.

| Order | Step | Script | Last printout (totals before and after) |
|---|---|---|---|
| 1 | mines | `tools/conv_mines.py` | 2026-11-24. Caps: iron 8,435 -> ferro-alloy 8,435; copper 2,860 + lead 3,507 + bauxite 1,350 -> non-ferrous 7,717; gold 591 -> precious metals 591; sulfur 3,726 -> industrial minerals 3,726. History levels unchanged: ferro-alloy 1,330 (155 entries), non-ferrous 1,026 (225 entries merged to 202), precious metals 304 (54), industrial minerals 759 (73), coal 1,969 (140), uranium 5 (4). Old keys left: none |
| 2 | urban_center | `tools/conv_urban_center.py` | 2026-11-24. Pristine Urban Center estimate (history levels x pristine group urbanization / 100): 10,381 levels in 697 states (check: Home Counties GBR 155 against 162 in game, 4% under; the game counts buildings not in history). `building_retail` added in 697 states, 10,381 levels, self-owned, `pm_open_air_markets`: retail jobs 62,286,000 and deposits 259,525 a week, equal to the Urban Center's at its 1946 levels. Nothing else in history changed (checked by stripping the Retail blocks and comparing) |

## Baselines and observer runs

| Purpose | Commit | Request or run id | Result |
|---|---|---|---|

## `[default]` choices

| Date | Phase | Choice | Why | Where it is recorded in the spec or FP |
|---|---|---|---|---|
| 2026-11-24 | 1 | Extraction tiers and techs: artisanal (none), mechanized `industrial_shaft_mining`, open pit `bucket_wheel_excavators`, block caving `tunnel_boring`, automated `programmable_industrial_robots`. `deep_subterranean_mining` unlocks no PM; it counts in the deposit-growth technology factor | Spec 5.4 has five PMs for four existing techs plus one new; FP 21.3 lists the four techs for the factor | `tools/gen_mines.py` TIERS |
| 2026-11-24 | 1 | Ore processing techs: gravity concentration `industrial_metallurgy`; pelletising `oxygen_steelmaking_process`; flotation and SX-EW `inorganic_synthesis`; heap leaching `advanced_chemical_synthesis`; beneficiation `intensive_fertilizer`; coal washing `mechanical_process_control`; advanced separation `computerized_heavy_industrial_processes`. Rare earths and uranium get no group step | Plan gives decades, not techs | `gen_mines.py` PROC, GROUP_STEP |
| 2026-11-24 | 1 | Output by tier: index 1, 2, 3, 5.3, 12 of a group base B (FP 20.2); ore processing adds 0.6, 1.0, 1.5 B. B from the 1946 model, supply 1.05 x converted demand: ferro-alloys 22.8, non-ferrous 12.3, industrial minerals 17.3; precious metals 15 gold (keeps today's 8,520 gold a week of mint income), precious_metals at equal value (x100/120). Coal's processing base 25 keeps 1946 coal supply | FP 22.4 | `gen_mines.py` |
| 2026-11-24 | 1 | Jobs per level at tiers 1-4: ferro-alloy 4,500, non-ferrous 3,000, precious metals 6,000, industrial minerals 3,500, split by FP 20.2's shares; automated 73% of that. Ore processing adds jobs (gravity +200 machinists, group step +300 engineers, advanced +400 engineers) instead of swapping them, so no pop type can go negative (the old coal PMs could: mechanized 600 machinists, bulk explosives -1,000) | Close to today's jobs per level (iron 4,750, copper/lead/bauxite about 2,700, gold 6,900, sulfur 3,600) | `gen_mines.py` NEW |
| 2026-11-24 | 1 | Automated mining uses `computers` 5; `digital_services` is added in phase 5 when the good exists | The good does not exist before phase 5 | `gen_mines.py` TIERS; phase 5 TODO |
| 2026-11-24 | 1 | No environmental law group exists. `law_regulatory_bodies` disallows Unregulated; `law_worker_protections` disallows Unregulated and Basic Safety. Tailings management unlocks with `clean_air_measures`, full reclamation with `urban_ecology`. Unregulated adds `state_mortality_mult` 0.0005 per level | Spec 5.4 says to ask if none exist; reversible, so decided under CLAUDE.md section 2 | `gen_mines.py` ENV |
| 2026-11-24 | 1 | New goods: `ferroalloys` (iron icon), `nonferrous_metals` (copper icon, traded quantity 9), `precious_metals` (jewelry icon, traded quantity 3), `industrial_minerals` (phosphorus icon). Rare earths cost 40 to 60, traded quantity 10 to 7. Icons reused until art exists | Spec 5.1 | `common/goods/00_goods.txt` |
| 2026-11-24 | 1 | Mining Royalties: Concessions (bg_mining tax x0.75, throughput +5%; disallowed under Command Economy), Royalty Regime (tax x1.5), State Mining Company (throughput +10%, nationalisation compensation -50% for all buildings, -20 relations with every country owning over 10% of any mine in the country, on activation). Icons reused: extraction_economy, interventionism, command_economy. Stances on one base ideology per IG: proletarian (Trade Unions), liberal (Intelligentsia), plutocratic (Industrialists), cwp_small_proprietors (Petty Bourgeoisie), cwp_commercial_landowners (Landowners), cwp_security_establishment (Armed Forces), statist (Bureaucrats); Devout and Rural Folk none (FP 37.2 "-"). Starting law: State Mining Company in the Soviet socialist republic, people's democracy and Chinese communist base area packages, Concessions in the other 22 | FP 23.2, 37.2; spec 5.5 | `common/laws/00_mining_policy.txt`, `tools/add_mining_policy.py` |
| 2026-11-24 | 1 | **Geological Survey is a journal entry (user's decision, replacing the decree design).** `je_cwp_geological_surveys` (every country with a possible survey) shows a widget (`gui/journal_entry_widgets/cwp_mine_widgets.gui`, container 3) listing its states where a survey is possible, with one button per mine type: a state-scoped scripted GUI `cwp_mine_survey_<group>_sgui`. Cost 5,000 + 1,000 x mine level (at least 10 levels) from the treasury (FP 21.5); one survey per state every 5 years from its start; the tooltip is the GUI's `ExecuteTooltip`. The list is rebuilt weekly into the country variable list `cwp_mine_survey_states`. AI: the JE's monthly pulse starts at most one survey per mine type a month by the FP 21.5 / 21.7 price rules (vanilla never uses `ai_*` on scripted GUIs) | Vanilla has no state-scoped scripted button; the list-plus-scripted-GUI pattern is assembled from Meiji's daimyo list (`ep2_japan_widgets.gui`) and the right-click menu's `Execute(GuiScope.SetRoot(<obj>.MakeScope).End)`, never combined in vanilla | `tools/gen_mine_growth.py` |
| 2026-11-24 | 1 | Maturity baseline is the mine's level when its deposit is first full (`cwp_mine_base_<group>`), not the 1946 cap | The cap is only readable as a comparison (`num_potential_resources`), not as a value | `gen_mine_growth.py` |
| 2026-11-24 | 1 | Prospectivity (FP 21.7): 2 for a state region whose strategic region has another state with that deposit, else none (0). 668 regions, 2,718 entries, set at game start | No resource design source in the repo | `gen_mine_growth.py` |
| 2026-11-24 | 1 | Every mine tier keeps at least 700 laborers, so the double-stack container PM (-600) never makes them negative | Review finding 4 | `gen_mines.py` MIN_LABORERS |
| 2026-11-24 | 1 | Basic Safety is allowed under every law; only Unregulated is disallowed by Regulatory Bodies and Worker Protections | Review finding 2: in 1946 no country has the techs of the higher steps, so Worker Protections countries had no valid PM | `gen_mines.py` ENV |
| 2026-11-24 | 1 | 26 vanilla mine state traits overridden with `REPLACE:` so their bonus goes to the group mines; Kongsberg (silver) to precious metals, not ferro-alloy as vanilla had it | Review finding 8, FP 24.3 step 1 | `tools/conv_state_traits.py` |
| 2026-11-24 | 1 | The AI rule "market output when precious_metals is 20% above base" (FP 22.3) is left to phase 10 with the other AI rules | Depends on V18 | phase 10 |
| 2026-11-24 | 1 | Precious metals from silver and platinum regions, and phosphate and potash regions for industrial minerals (FP 24.3 step 3, "from the resource design source"), are not added: no such source is in the repo. Caps come from gold and sulphur only | The source was not imported | Revisit in phase 7a (fertiliser needs phosphate) |
| 2026-11-24 | 2 | Building-group urbanization x100 and Urban Center `levels_per_mesh = 100` (V19, V20 passed). Urban Center jobs and outputs are per level, so phase 2 divides them by 100 (in the game they grew x100: 56.8M laborer vacancies in Home Counties) | V19 side effect | phase 2 |
| 2026-11-24 | 2, 3 | Every building the rebuild adds has jobs; no zero-employment or token-output buildings (V3, V20: a building with no jobs buys nothing and crashes a reloaded save) | Phase 0 tests | – |
| 2026-11-24 | 2, 7b | Funding steps and drainage are locked by law (`unlocking_laws` / `disallowing_laws` on the PMs) or set through a state button with `ai_chance`, never by `activate_production_method` alone (V18) | Spec 4.2 fallback | phase 2 design |
| 2026-11-24 | 2 | Retail jobs and deposits go to a new `building_retail` (group `bg_retail`, urbanization 0, no economy of scale, no infrastructure use, as in the Urban Center), not to extra Service Sector levels: a PM applies to every level, so per-state totals couldn't be kept there | **User's choice 2026-11-24** over R8-4's wording | – |
| 2026-11-24 | 2 | The Urban Center keeps a small staff: `pmg_urban_center_administration`, 5 clerks per level (FP 9.2 said no workers) | V3, V20: a building with no jobs buys nothing and crashes a reloaded save | phase 12 |
| 2026-11-24 | 2 | Funding input 0.25 x step per Urban Center level (spec 5.3, FP 9.2). FP 9.8 and 10.1 compute with 1.0 x step; the spec is followed. Cost per level at 100%: 0.25 x (50 + 40 + 35) = 31 a week | Spec over FP example | phase 12 |
| 2026-11-24 | 2 | Funding ranges set with `disallowing_laws` (the vanilla doc calls `unlocking_laws` a list of required laws, which may mean all of them) | Safe reading | – |
| 2026-11-24 | 2 | Health laws: No Public = existing `law_no_health_system` (most countries' law), Basic = existing `law_charitable_health_system` (text unchanged), Universal = `law_public_health_insurance`, Mixed = new `law_mixed_healthcare`, Private = `law_private_health_insurance`. Education: new `law_mixed_schools`. Policing: the four existing laws | The mod already had more laws than the plan's snapshot | phase 10 (IG stances, AI) |
| 2026-11-24 | 2 | The three institutions are kept as empty stubs that no law grants, instead of deleted: about 40 vanilla files that still load name them (journal entries, events, amendments, power bloc principles), four of them event files that would need new same-name overwrites. With stubs every such check reads 0 / false | Avoids new overwrites (CLAUDE.md 8) | – |
| 2026-11-24 | 2 | Urban Center level checks in triggers scaled x100 (39 in 16 files, comment on each); the Brazil button (several building types in one check) and the tsarpoints values (Victorian) left alone | C13 | – |

## Open questions for the user

| # | Question | Blocks | Options |
|---|---|---|---|
| Q1 (answered 2026-11-24: overwrite, swap the three mines) | **Vanilla event `law_events.5`** (mine owners resist new labour regulation; fires while enacting Regulatory Bodies or Worker Protections) names `building_iron_mine`, `building_lead_mine` and `building_sulfur_mine`, which the rebuild removed. Events take no `REPLACE:` keywords and the mod has no copy of `events/law_events/law_events.txt`. Fixing it needs a new same-name overwrite of that vanilla file (CLAUDE.md section 8 asks first). Until then the event's trigger names unknown buildings, which is expected to log errors | Clean error.log for phase 1 | (a) same-name overwrite of `events/law_events/law_events.txt`, copied from 1.15.2 with the three mines replaced by `building_ferroalloy_mine`, `building_nonferrous_mine`, `building_industrial_minerals_mine` (recommended: the event fits the new mines); (b) an earlier-loading file that defines `law_events.5` first (no overwrite, but the vanilla copy is still parsed; untested) |

## Removals made

The user's word is given for every removal that is part of the rebuild (R10-3, [`CLAUDE.md`](CLAUDE.md) §5.8). Record each one here.

| Phase | Keys removed | References before conversion (mod / vanilla) | Removed-key report after | Commit |
|---|---|---|---|---|
| 1 | Goods `iron`, `copper`, `lead`, `bauxite`, `sulfur`; their 10 goods modifier types and 24 loc lines; buildings `building_{iron,copper,lead,bauxite,gold,sulfur}_mine` with their PMGs and PMs; groups `bg_{...}_mining`; 5 building throughput modifier types; `pm_standard_process` and every old blasting PM (coal, rare earths and uranium included); the mine sections of the dev-ported yearly resource discovery (9 of 12 resources; oil and gas kept, FP 21.6); the loc file `localization/english/replace/buildings/cwp_buildings_mines_l_english.yml` (it held only the copper mine) | Inventory at `16f95f818`: goods 1,155 lines in 42 mod files and 12 live vanilla script lines; mines 2,777 lines in 57 files and 55 live vanilla lines | `conv_refs_report.py --set mine_buildings --set mine_pms --set mining_goods`: mod 2 (graphics entry names `iron = {`, `sulfur = {` in `cwp_railroad_vehicles.txt`, not goods: false positives); vanilla script 8 harmless (vanilla's own goods modifier type definitions, like those for dye) plus `law_events.5` (Q1); terrain `mining` and `gfx_mining_train_trigger` neutralised by `REPLACE:` | this step |

| 2 | Urban Center PMGs `pmg_amenities` (became `pmg_retail` on `building_retail`, PMs kept), `pmg_public_transport_urban_center`, `pmg_urban_churches`, the unused `pmg_public_transport`, and their 10 PMs (three tram/metro PMs, three church PMs, `pm_no_public_transport`, three unused transport PMs) with 13 loc lines. **What goes with them:** the Urban Center's transportation output from trams and metro (6-12 per level) and the metro's state infrastructure (+20 / +30 per level), and urban clergy jobs (200 per level under State Religion). Not replaced by the plan | Inventory: building PMG list and loc only; no history, script or GUI use | grep for every key: none left | `4a443e037` |
| 2 | Institutions `institution_health_system`, `institution_schools`, `institution_police` taken out of play (keys kept as stubs, see defaults). Removed: their modifiers (5 authority each; health +0.02 working adult ratio; schools +10 innovation, +10 innovation cap, +5 tech spread; police -10% turmoil effects); every law's `institution_modifier` in the three groups (public health -5% mortality, -15% pollution health, +0.5 SoL; charitable -3% mortality, +10% Devout strength, -10% pollution health, +2% food security; private health -0.002 wealth mortality, +0.5 upper-strata SoL, +10% Petty Bourgeoisie strength; public schools +12.5% education access, +12.5% assimilation, +5 education fervor; religious +10% access, +20% conversion, +10% Devout; private schools +0.005 wealth access, +10% Intelligentsia; local police -5% turmoil, +5% Landowners; dedicated -5% radicals from movements; militarized -5% radicals and three radicalism kinds, +10% Armed Forces, +0.004 turmoil mortality), 4 cost and 8 max-investment modifiers, 51 AI institution scores, 43 starting investment levels, 3 AI budget-cutting branches. Phase 4's outcome modifiers replace the mortality, education and policing effects; authority, innovation, tech spread, SoL, assimilation, conversion, fervor and the IG strength shifts are not replaced | Mod ~60 lines (inventory 2026-11-24); vanilla ~40 lines in loaded files, all triggers or modifiers that now read a stub | `remove_institutions.py` rerun finds nothing; remaining references are triggers on the stubs | `658ceb2aa` |

For the three institutions, also list what their removal takes away that the new public services don't replace.

## Shared files touched

| Phase | File | What changed |
|---|---|---|
| 1 | `gui/production_methods.gui` (new same-name overwrite, user's request 2026-11-24; generated by `tools/gen_browser_panel.py` from vanilla 1.15.2) | The Buildings list's default rows (types `buildings_production_method_item` and `_potential`): vanilla's method grid for four or fewer groups, the scrolling strip (200 px) for more, clear of the action buttons. The first fix had only changed the spreadsheet view in `building_browser_panel.gui`. Works in game (2026-11-24): mines show the strip with a scrollbar, farms and plantations keep vanilla's grid. Re-diff after each game update |
| 1 | `gui/building_browser_panel.gui` (new same-name overwrite, user's request 2026-11-24; generated by `tools/gen_browser_panel.py` from vanilla 1.15.2) | Building type rows and building rows show a horizontally scrolling strip of full-size method icons when a building has more than four groups (types in the new `gui/cwp_production_method_scroll_types.gui`, modelled on the Multi-line Production Methods Framework; user's choice over a compact grid), so the mines' fifth and sixth groups no longer run under the row buttons; four or fewer keep vanilla's grid. Untested: needs a screenshot. Re-diff after each game update |
| 1 | `gui/building_details_panel.gui` (new same-name overwrite, user's request 2026-11-24) | Vanilla 1.15.2 copy with `datamodel_wrap = 4` on the method grid (fifth attempt, after the user pointed to the Multi-line Production Methods Framework, Steam Workshop 3029908567, which uses it; vanilla uses it in `budget_panel.gui` and `building_browser_panel.gui`). Earlier attempts `maxhorizontalslots`, `flipdirection = no` and `maxverticalslots` did not wrap; the fourth (`flipdirection = no` + `maxverticalslots = 2`) was replaced untested on the building panel's production method grid, so mines with five or six groups wrap to a second row instead of hiding behind the employment and cash bars (crash-fix R9: minimal edit of the 1.15 file). Re-diff after each game update. Works in game (2026-11-24): five and six groups wrap to a second row clear of the bars |
| 1 | `events/law_events/law_events.txt` (new same-name overwrite, user's decision Q1) | Vanilla 1.15.2 copy; `law_events.5` names the ferro-alloy, non-ferrous and industrial minerals mines. Re-diff after each game update |
| 1 | `common/modifier_type_definitions/unwanted_modifier_types.txt` | 13 vanilla modifier types of the removed goods and mines made `script_only` (they logged "defined in script but not in code") |
| 1 | `common/scripted_triggers/zz_vanilla_scripted_triggers.txt` | Hand-written `REPLACE:gfx_mining_train_trigger` (new mines; `building_steel_mill` was vanilla-only, now `building_steelworks`) |
| 1 | `common/terrain/zz_vanilla_terrain.txt` (new) | `REPLACE:mining` with the group mines. The wiki lists `terrain` among folders that accept keywords [WIKI 1.13]: untested |
| 1 | `common/building_groups/00_building_groups.txt` | Mining child groups regenerated by `gen_mines.py` |
| 1 | `common/scripted_triggers/00_scripted_triggers.txt`, `00_victoria_scripted_triggers.txt`, `cwp_gfx_route_graphics_triggers.txt`, `common/scripted_effects/cwp_ai_effects.txt`, `common/ai_strategies/01_admin_strategies.txt`, `common/treaty_articles/13_goods_transfer.txt` and its `zz_vanilla_` file, `common/customizable_localization/99_fr_custom_loc.txt`, `common/journal_entries/06_economic_regeneration.txt`, `common/scripted_buttons/08_tsarpoints_buttons.txt`, `events/decree_events_02.txt`, `events/test_events.txt`, `gfx/map/city_data/city_types/*_mine.txt`, `gfx/map/spline_network/route_graphics/cwp_railroad_vehicles.txt` | Old mine and goods keys renamed by `conv_refs.py --set mining`, exact duplicates dropped |
| 1 | `common/ship_types/*`, `common/ship_modifications/*`, `common/mobilization_options/cwp_mobilization_options.txt` | Old goods inputs converted at equal value by `conv_inputs.py` |
| 2 | `common/goods/00_goods.txt`, `cwp_goods_modifier_types.txt`, `gui/cwp_goods_texticons.gui` | Three public-service goods |
| 2 | `common/building_groups/00_building_groups.txt` | `bg_service` government funded without economy of scale; `bg_retail`; every urbanization value x100 |
| 2 | `common/buildings/06_urban.txt`, PMG and PM `06_urban.txt` | Urban Center PMGs and `levels_per_mesh = 100`; `building_retail`; old Urban Center PMGs removed |
| 2 | `common/laws/00_health_system.txt`, `00_education_system.txt`, `00_policing.txt`, `00_childrens_rights.txt`, `common/technology/technologies/30_society.txt`, `common/institutions/00_institutions.txt`, `common/ai_strategies/00_default_strategy.txt`, `03_political_strategies.txt`, `common/scripted_effects/00_starting_law_packages.txt`, `cwp_ai_effects.txt` | Institutions out of play; two new laws |
| 2 | 16 files with Urban Center level checks (list in commit `1cf2822a1`) | Thresholds x100 |
| 2 | `docs/agents/areas/institutions.md`, `tools/econ_bench/capacity.py`, `.claude/rules/economy.md`, `politics.md` | Facts updated |

## Launches needed

This session had no Forge tools. Each item: what to run, what to look for.

1. **Phase 1 load test.** Debug launch of `full-economy-rebuild` at `c54f62722` or later; start a 1946 game; read `error.log` oldest first. Expect new lines only from `law_events.5` (Q1). Any line naming `ferroalloy`, `nonferrous`, `precious_metals`, `industrial_minerals`, `cwp_mine_`, `decree_cwp_mine_`, `lawgroup_mining_policy` or the terrain `mining` entry is a phase 1 bug.
2. **V8b.** In that game, open a precious metals mine (South Africa, Witwatersrand): with Bullion for Reserves it outputs gold only; switch to Refined Metals for Market: precious metals only.
3. **V0.** Done (2026-11-24).
4. **Phase 0 architecture tests.** First pack done (V1, V2, V7, V19 pass; V3, V18 fail; see the table). Second pack on `econ/arch-tests` `fe1315b2e`: V3b and V20, see "Architecture test pack".
5. **Building panel.** Open a precious metals mine (six production method groups) and a ferro-alloy mine (five): the groups should show as a row of four and a second row, none hidden behind the bars. Send a screenshot.
6. **Geological Surveys journal entry.** In a 1946 game as a country with mines (e.g. Chile or South Africa): the journal entry lists states with icon buttons per mine type; the tooltip shows the cost; a button greys out when reserves are short; pressing it charges the treasury and the state leaves the list for five years; a year later a toast may report a find. Screenshot the widget. Unconfirmed: `Scope.GetState` in the list item, `enabled = IsValid(...)` on a button.
7. **Deposit growth smoke test.** Console: fill a mine to its cap and advance years; a toast "New ... deposits" should appear in some years. 

## Architecture test pack (scratch branch `econ/arch-tests`, commit `d360c81f2`, never merged)

Check out `econ/arch-tests`, start a 1946 game as any country (South Africa was used before), open the journal entry "CWP engine tests (economy rebuild, phase 0)", which shows live values. Prior art: the user's branch `urbanization-revamp-testing` (`common/script_values/cwp_urbanization_values.txt`) already used `total_urbanization`, `sg:<good>.state_goods_consumption/production` as values and a monthly `state_urbanization_per_level_add = -1` modifier scaled by a script value; the tests confirm these on 1.15.2.

| Test | What to look at | Pass |
|---|---|---|
| V19 | Before unpausing: map size of the capital city compared with the same city on `full-economy-rebuild` (all building-group urbanization x100, Urban Center `levels_per_mesh = 100`) | City meshes about the same size; urban center levels about 100 times higher in the Buildings list |
| V1 | After month 2: the capital (threshold -50) and the state marked +100 (find it by its modifier "CWP test: urbanization threshold") | Capital's urban center levels about double their month-1 figure; the +100 state's about halve; no log errors |
| V2 | Capital's steel consumed/produced and electricity consumed | Non-zero numbers that match the capital's market panel |
| V3 | Capital's Buildings: "CWP test: funded building", 2 levels | Exists, buys paper, paid under Goods for Government Buildings; no errors |
| V7 | Capital's state panel: Arable Land just after start; save; reload; check again | Same figure after reload (it includes +10 from the test) |
| V18 | After 1 year: AI ferro-alloy mines set to Exploration Programme vs still on it; precious metals set to Market vs still on it | Decides whether scripted PM choices hold for the AI (spec C4) |
| V17 | Not in this pack: needs the public-service goods; moved to phase 3, first launch | – |

**Second pack** (`fe1315b2e`; V1, V18 and the V7 land removed, V19 scale kept):

| Test | What to look at | Pass |
|---|---|---|
| Repro | Before the new game: load `united kingdom_1946_03_01` (first pack) and unpause | Does it crash again at the next month? |
| V20 | New 1946 game, United Kingdom, run past 1 February | No crash once Home Counties exceeds 32,767 urban center levels (the journal entry shows the count); a crash at the first monthly update confirms a 16-bit level limit |
| V3b | Capital's three test buildings: 'funded, no workers' (control), 'funded, clerks' (100 clerks per level, no output), 'funded, token output' (no workers, 1 professional services per level) | Which ones buy paper and appear under Goods for Government Buildings after a month |

**Third pack** (`0d1c5c41f`): reload-crash isolation. (1) `full-economy-rebuild`, no tests: new 1946 game, play two months, save, reload, unpause. (2) `econ/arch-tests` third pack (x100 scale and V20, no test buildings): same. Crash in (1): the reload crash predates the tests. Crash only in (2): the x100 scale. Neither: the zero-worker test buildings.

The `Unknown combat unit group key 'combat_unit_group_infantry'` lines are on the ignore list (`.claude/rules/localization.md`: the user said to leave them).

## Untested in game

Review risk 7: `REPLACE:` hides vanilla entries from use, but the vanilla text of `mining` (terrain), `gfx_mining_train_trigger` and `ybycui_iron_works_button` is still parsed and names removed buildings; root CLAUDE.md says that can log "Failed to read key reference". If the first launch shows such lines, the cure is a same-name overwrite of those vanilla files (ask, like Q1). Everything in phase 1. In particular: V8b (precious metals Output PMG); `common/terrain/zz_vanilla_terrain.txt` (terrain keyword support is [WIKI 1.13]); decrees with a script-driven lifetime; `random = { chance = <script value> }`; `set_variable` with `months = <script value>`; the yearly growth maths; `on_game_started` appended from a new file; the State Mining Company relations effect.

## Facts in player-facing text not checked against a source

- `lawgroup_mining_policy_desc`: "Between 1945 and 1980 almost every developing mineral exporter renegotiated or nationalised foreign-owned mines" (from FP 23.1; general knowledge, not checked against a source).
- Goods descriptions of the four mining goods list member minerals (FP 19.3); not checked against a source.

## Session log

| Date | Done | Next |
|---|---|---|
| 2026-11-24 | Phase 2 built: goods, Urban Center funding (27 PMs + admin), `building_retail` with the history step, urbanization x100, laws, institutions out of play, docs. Static checks clean, no Module A keys | Independent review; user's launch (phase 2 load test) |
| 2026-11-24 | Reload crash isolated: zero-job test buildings (runs 1 and 2 clean). Phase 0 architecture tests done except V17 (phase 3). Pitfall added to modding guide ch. 15 | Phase 2 (core foundations) |
| 2026-11-24 | Second pack: V3 settled (funded buildings need staff), V20 no level limit; a save of this scale crashes on reload (3 of 3). Third pack `0d1c5c41f` to isolate it | User's reload tests on `full-economy-rebuild` and the third pack |
| 2026-11-24 | First test pack results: V1, V2, V7, V19 pass; V3 fails (a funded building with no workers and no output buys nothing); V18 fails (the AI switched 42 of 148 scripted exploration PMs in two months: lock by law); crash on unpausing a reloaded save, suspected 16-bit building levels (London at 32,474). Second pack `fe1315b2e`: V3b, V20 | User's launch of the second pack |
| 2026-11-24 | Architecture test pack written on the scratch branch `econ/arch-tests` (`d360c81f2`), using the user's `urbanization-revamp-testing` approach as prior art; V17 moved to phase 3 | User's test launch on `econ/arch-tests` |
| 2026-11-24 | Launch, log clean of rebuild lines: the Buildings list's scrolling strips work (all mine rows, including coal with five groups). All phase 1 GUI checks done | Phase 0 architecture test pack (V1, V2, V3, V7, V17, V18, V19), gating phase 2 |
| 2026-11-24 | Screenshot: the Buildings list's default rows were unchanged, because they come from `gui/production_methods.gui` (`buildings_production_method_item`), not the spreadsheet view edited before. Same strip applied there | Launch: Buildings list screenshot |
| 2026-11-24 | Buildings list: at the user's request the compact grid became a scrolling strip with full-size icons, as in the Multi-line Production Methods Framework | Launch: Buildings list screenshot |
| 2026-11-24 | User reported the Buildings list (building browser) hides the mines' fifth and sixth groups under the row buttons. Fix: compact grids for more than four groups (`gui/building_browser_panel.gui`); the rows have a fixed height, so wrapping is not possible there | Launch: Buildings list screenshot |
| 2026-11-24 | Fifth launch, clean of rebuild lines. **Confirmed in game:** the building panel wraps (`datamodel_wrap = 4`); pressing a survey button charges the treasury (gold reserves 2.24M to 2.22M) and the state's buttons disappear. Small fix: the list now refreshes when a survey starts (a surveyed state's empty row stayed until the weekly refresh). Phase 1 built, reviewed and launched clean: waiting only on its observer checkpoint (Forge) | Phase 0 architecture tests (V1, V2, V3, V7, V17, V18, V19), which gate phase 2 |
| 2026-11-24 | Building panel fifth attempt: `datamodel_wrap = 4` on vanilla's flipped grid (one added line), from the Multi-line Production Methods Framework the user pointed to; replaces the untested column layout | Launch: panel |
| 2026-11-24 | Fourth launch: the panel's third attempt (`maxverticalslots = 4` on the flipped grid) had no effect; log clean of rebuild lines. Fourth attempt (`d2e41e964`): `flipdirection = no` with `maxverticalslots = 2`, so groups fill columns of two on every building (4 groups become 2x2). If that fails or the user prefers it, the alternative is widening the panel | Fifth launch: panel |
| 2026-11-24 | Third launch: V8b confirmed both ways; V0 done; the panel's second attempt stacked the method groups in one column (unflipped, the grid fills top to bottom), so the third attempt keeps vanilla's `flipdirection = yes` and caps the row with `maxverticalslots = 4` (`c61e877de`). New log lines when a panel opened (one `combat_unit_group_infantry`, `combat_unit_type_mechanized_infantry`, royalist movement loc `GetCustom` errors) name nothing the rebuild touches | Fourth launch: panel |
| 2026-11-24 | User's second launch (South Africa, then observing the UK). **Confirmed in game:** Geological Surveys journal entry shows (Domestic Affairs), the collapsible list reads each row as a state (`Scope.GetState` works), per-type buttons render with goods icons, the tooltip shows mineral, cost ($15,000 at the 10-level minimum) and the five-year rule; Mining Royalties law group in the Economy column with stances and modifiers; mines run on Basic Safety; the UK AI runs a 40-level industrial minerals mine with an exploration PM (first sign for V18). **Not fixed:** the building panel still shows four method groups on one row; second attempt adds `flipdirection = no` beside `maxhorizontalslots = 4`. New log lines not from the rebuild (no rebuild file references them): about 1,000 `Unknown combat unit group key 'combat_unit_group_infantry'` (only vanilla `gui/texticons.gui:701` names the key; likely drawn by the army outliner while observing) and `FindChild('interest_group_top')` when a politics panel opened: confirm against a `CWP2` log | Third launch: building panel |
| 2026-11-24 | Geological Surveys journal entry built (`98f6798cd`) and reviewed independently. Fixed from the review: `group = je_group_internal_affairs` (country context) and `activation_description`; states on cooldown leave the list, so a shown button can only fail on money, which its tooltip now says; per-type tooltip naming the mineral with its cost (`ScriptValue`) and the five-year rule; owner check in the scripted GUIs; the list collapses behind a header like vanilla's daimyo list; AI at most one survey a month and only with reserves of twice the cost; the weekly list refresh runs for players only; `_goal` removed and `_reason` rewritten without mechanics. Accepted: a survey is lost if its state changes owner mid-year | A launch with screenshots (Launches needed 5, 6) |
| 2026-11-24 | User's launch of phase 1: new lines were the coal mine loc duplicate, `law_events.5` (Q1) and 13 vanilla modifier types of removed goods/mines; all fixed. Other lines (school laws of DAI, KUR, XIN, IDS; barracks caps; Syria ruler; rivalry; orphaned events) are not from phase 1: compare with a baseline log. User decisions: Geological Survey becomes a journal entry with a scripted GUI if possible; prospectivity rule accepted; law_events overwrite approved | Survey redesign as a journal entry |
| 2026-11-24 | Session 1, review: independent review of phase 1 found 5 errors (prospectivity parser read comments; no valid environment PM under Worker Protections; AI macro arguments still named removed goods; negative laborers with automated mining and double-stack containers; 20 PMs lost their text), risks and design gaps. All errors fixed; state traits overridden; Concessions blocked under Command Economy both ways; balance comments recomputed (CRLF bug); `num_potential_resources` quoted with `bt:`; base level >= 1 before a growth roll; survey cooldown from the start. 1946 model after phase 1: ferro-alloys supply 57,188 / demand 54,458 (1.05); non-ferrous 24,600 / 22,706 (1.08); industrial minerals 25,601 / 23,395 (1.09); coal 94,652 / 92,277 (1.03); gold 8,524 (was 8,520) | Launches (see "Launches needed"); then phase 2 |
| 2026-11-24 | Session 1, later: phase 1 built in full (commits to `c54f62722`); inventory written (`inventory/phase0-inventory.md`); independent review of phase 1 started; Q1 raised | Fix review findings; then phase 0 tests and phase 1 launch (need the user or Forge); phase 2 work that needs no architecture test |
| 2026-11-24 | Session 1 (Windows, no Forge tools). Plan committed (`16f95f818`). Phase 0: V0 assessed; inventory handed to a sub-agent (`docs/economy-rebuild/inventory/phase0-inventory.md`). Phase 1: `tools/gen_mines.py` written and run; goods, modifier types, text icons and text added (`5bcf355db`) | History and state-region conversion (`conv_mines`), input conversion, references, laws, script |
| 2026-11-24 | Plan imported; instructions (`CLAUDE.md`), kickoff prompt and this file written; round 10 recorded in the spec (§2.3, §8, §9) and the FP (§44, Appendix C.5): Module A built, optional modules Housing and Informal Economy, removals approved including the three institutions, the offline calibration ignored. A first draft of the instructions was reviewed independently; the round 10 corrections were made after that review | Phase 0, starting with committing this folder |
