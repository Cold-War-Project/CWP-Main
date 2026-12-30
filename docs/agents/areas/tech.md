# Technology area: port notes

Area: `common/technology` (eras, technologies), tech localization and icons, and every reference to a tech from other databases and script. Area rules for writing tech content are in `.claude/rules/technology.md`; porting rules are in `docs/agents/rebuild-crash-fix.md`.

## The 1946-2046 tree (Jack, 2 Dec 2026: "build it, ship it")

Twelve decade eras and 278 researchable techs (plus the engine dummies `nationalism` and `pan-nationalism` in `00_engine_compatibility.txt`). Design, dating evidence and the merge and re-point tables are in the tech-tree audit notes (v2); this section is what the repo holds.

| era | decade | cost | techs (prod / mil / soc) |
|---|---|---|---|
| 1 | before 1940 | 5,000 | 42 (23 / 2 / 17) |
| 2 | 1940s, the 1946 start | 7,500 | 32 (10 / 12 / 10) |
| 3 | 1950s | 10,000 | 32 (14 / 7 / 11) |
| 4 | 1960s | 12,000 | 28 (14 / 5 / 9) |
| 5 | 1970s | 15,000 | 24 (12 / 4 / 8) |
| 6 | 1980s | 18,500 | 21 (10 / 4 / 7) |
| 7 | 1990s | 22,000 | 20 (8 / 5 / 7) |
| 8 | 2000s | 25,000 | 18 (7 / 4 / 7) |
| 9 | 2010s | 27,500 | 18 (7 / 4 / 7) |
| 10 | 2020s | 34,000 | 16 (6 / 4 / 6) |
| 11 | 2030s | 42,500 | 18 (9 / 3 / 6) |
| 12 | 2040s | 65,000 | 9 (3 / 3 / 3) |

Costs are sized so a research leader (about 28k tech points a year in 1946-90, half of it from spread) finishes each era near the end of its decade. Prerequisites follow vanilla: one or two, same category, same or previous era.

### Generator and checks

- `tools/tech_tree/tree.csv` is the source of truth: era, category, key, prereqs, texture, modifiers (`type = value; ...`), ai_weight, ai_profile (AI research priorities: [ai.md](ai.md) item 29), name, description and `pm_to_create` (a note, not read by the game). Edit it, then run `python3 tools/tech_tree/gen.py`; it validates prereqs, eras, textures and modifier types and writes `10_production.txt`, `20_military.txt`, `30_society.txt`, `common/script_values/cwp_ai_tech_pace_values.txt` and `localization/english/cwp/technology/cwp_technologies_l_english.yml`. `--check` fails when a generated file is stale. Other files in the folder (engine dummies, `cwp_mining_technologies.txt`) are left alone and read only for prereqs and for the era counts of the pace values.
- `python3 tools/tech_tree/check.py`: no live reference to a removed key (`removed.txt` lists the 36 merged keys and their survivors), PM rung eras never decrease within a group, every building has a PM in each group at its own era, no unknown or duplicate unlock tech, and no tech that does nothing. Check F (econ/p0-parity): every PM group a building uses offers a PM under every combination of the laws its PMs name (`unlocking_laws` exact match; company-category gates count as met; identity/religion/principle/PM gates as unmet).
- `python3 tools/tech_tree/start.py`: every building and PM in `common/history/buildings` is available to its owner at start (tier effects plus grants). `--stepdown` lists, and `--write` applies, a step-down to the highest earlier rung the owner has; a step-down never lowers a slot's start bureaucracy (the slot's bureaucracy PM goes to the owner's highest rung, then levels rise by the lost share; `--restore <rev>` re-applies this to step-downs already written, see [economy-ladders.md](economy-ladders.md)). It also checks the start closure rules (CLOSE lines: baseline, prerequisites, a producer for every consumed good; see "Start (1946)"), and `--close` writes the grants they ask for into the country history files (idempotent). No conflict is accepted any more: the 7 pharmaceutical buildings (CUB, MEX, POR, SPA, TUR) now get `chemical_synthesis` with its prerequisite.
- Run `python3 -I .claude/tools/tech_refs.py` as well.

### Research capacity and spread

- **Cap line**, one society tech per era 3-11 (`country_weekly_innovation_max_add`): `big_science` +30 (and +15 flat innovation), `mass_higher_education` +40 (+15), `science_parks` +50 (+10), `university_industry_partnerships` +60, `international_research_collaboration` +70, `research_cyberinfrastructure` +80, `big_data_science` +90, `ai_assisted_research` +100, `autonomous_laboratories` +110. Leaders sit below the cap until about 1970, so flat innovation is only on eras 3-5; later cap techs pair with a university rung. `fault_tolerant_quantum_computers` (era 12) adds `country_weekly_innovation_mult` +0.05.
- **University rungs** for eras 8-12: `pm_research_grid_computing` (telecom group), `pm_high_performance_research_computing` and `pm_ai_assisted_research` (base group), `pm_autonomous_laboratories` (outsourcing group), `pm_quantum_research_computing` (base group, era 12).
- **Diffusion techs**, +10 `country_tech_spread_add` each: `technical_assistance` (1940s), `standardized_global_exchange` (1960s), `technology_transfer_agreements` (1980s), `open_science` (2010s).
- **Base spread**: `REPLACE:base_values` spread 25 -> 45 and `REPLACE:country_literacy_rate` spread 75 -> 55 in `common/static_modifiers/zz_vanilla_static_modifiers.txt`: +20 per slot at literacy 0, +2 at literacy 0.9. Spread runs in three slots (one per category) and only delivers techs some country already holds, so laggards converge on the pack but do not pass it. A fixed buff cannot stop the gap growing as costs rise; a spread that rises each decade is the lever if laggards fall too far behind.

- **Ahead-of-time penalty** (Dec 2026): `TECH_AHEAD_OF_TIME_PENALTY_FACTOR` 0.25 -> 0.1 in `common/defines/cwp_defines.txt`. The engine adds the factor x cost for every unresearched earlier-era tech in the same category, times the eras between. Vanilla's 0.25 is sized for ~25-year eras; CWP eras are decades, so it is scaled by 10/25. Reason: in observer run b66e35e3d (1991 save) leaders held 60-100% of era 5 and 20-50% of era 6, about a decade behind the design, while already holding scattered era 7-9 techs at a large markup; innovation was at or above the cap, so research itself was not short. An A/B to 1991 measures techs held per era by leaders.

### Pipelines in the 1940s (Jack, 23 Dec 2026, issue 863)

`long_distance_pipelines` moved from era_3 behind `hydraulic_fracking` to era_2 behind `mechanized_oil_and_gas_extraction`: trunk
lines came before 1946 (Kirkuk to Haifa 1934, the Big Inch 1943) and owe nothing to fracking. Oil and gas wells can swap
automobiles for steel and engines (`pm_pipelines`) from then on; `pm_dense_natural_gas_pumping` and the bonuses of 11 state
traits come forward with it, for everyone. The Middle Eastern exporters of 1946 start with it: IRQ, PER, NEJ, KUW, BHN, and
their wells use pipelines (Bahrain has none at the start). Kuwait and Bahrain also get its prerequisite. Not Qatar (first export 1949), the Trucial States and Oman (no oil yet) or Egypt (not counted as
an exporter). The USA and other producers elsewhere research it. Side effects: `cwp_mining_tier_natural_gas` counts the technology, so gas discovery and the regional gas ceiling
(0.5 to 1.0) start a decade earlier for whoever holds it; a well level on pipelines employs 500 fewer labourers (7,000 fewer
jobs over the 14 start levels). Untested in game.

### Gas wells

`pm_natural_gas_fracking` sits on `shale_gas_fracturing` (2000s) and `pm_dense_natural_gas_pumping` on `long_distance_pipelines` (1940s), so the gas-well group stays in order; `hydraulic_fracking` (1950s) keeps `pm_waterflooding_recovery`. Agreed with the mining rework, which lands after this tree and keeps its own new PMs and techs.

### Merges and stacked modifiers

36 keys merged into survivors (`removed.txt`). Where both had modifiers: `clean_air_measures` keeps -0.1 pollution health and takes the car-factory throughput -0.05 from `catalytic_convertors`; `immunosuppressants` takes +0.01 birth rate from IVF (not +0.05); `international_institutions` gets influence +0.2 (0.15 + 0.15 summed down) and authority +0.1 from `political_internationalism`; `modern_multinational_structure` gets 3 company slots and 1 free charter (with `horizontal_organization`); `universal_barcode_system` carries groceries output +0.25 from `universal_product_code`; the services output -0.25 of `digitized_point_of_sale` was dropped (a nationwide services cut in the 1980s had no basis).

### Late-tech PMs (layer 1, 2 Dec 2026)

29 PMs give the 2010s-2040s techs real rungs; each is appended to the end of its group, and the interim modifier was removed where the PM replaces it. Spec, numbers and rationale are in the late-tech PM audit notes (`latepms/final` in the tech-tree audit notes on Forge, outside the repo). Rules used: each civil base rung adds 10-29% value added per level, value added per worker rises, headcount stays flat or falls, era order holds in every group. The every-combination headcount check (`.claude/tools/check_headcount.py` on the econ automation-rule branches, not yet on this one) finds no new negative total.

| era | tech | PM (building, group) |
|---|---|---|
| 9 | `biologics_manufacturing` | `pm_biologics_manufacturing` (pharmaceuticals, base) |
| 9 | `cloud_computing` | `pm_cloud_services_skyscraper` (skyscraper, telecom); `pm_government_cloud` (government administration, telecom) |
| 9 | `additive_manufacturing` | `pm_additive_manufacturing` (tools, base) |
| 9 | `machine_learning` | `pm_predictive_analytics_administration` (government administration, base) |
| 9 | `fifth_generation_fighters` | `pm_fifth_generation_fighters` (aircraft, military aircraft) |
| 9 | `active_protection_systems` | `pm_active_protection_mbt` (tank factory, base) |
| 10 | `gene_edited_crops` | `pm_gene_edited_crops_<crop>_farm` for wheat, maize, rice, rye, millet (base) |
| 10 | `synthetic_biology` | `pm_biomanufacturing` (chemical plants, base) |
| 10 | `ai_accelerators` | `pm_ai_accelerator_servers` (computers, base); `pm_euv_lithography` (semiconductor fabs, base) |
| 10 | `generative_ai` | `pm_generative_ai_assistants` (skyscraper, base) |
| 10 | `fifth_generation_networks` | `pm_fifth_generation_networks` (telecommunications, base) |
| 10 | `satellite_internet_constellations` | `pm_satellite_internet_constellations` (telecommunications, switching group after `pm_internet_servers`) |
| 10 | `hypersonic_missiles` | `pm_hypersonic_glide_vehicles` (munitions, missiles) |
| 11 | `angstrom_scale_chips` | `pm_high_na_euv_lithography` (semiconductor fabs, base) |
| 11 | `sixth_generation_networks` | `pm_sixth_generation_networks` (telecommunications, base) |
| 11 | `solid_state_batteries` | `pm_solid_state_battery_propulsion` (automobiles, propulsion; not the shipyard propulsion group) |
| 11 | `small_modular_reactors` | `pm_small_modular_reactors` (nuclear power plant, base) |
| 11 | `hydrogen_direct_reduction` | `pm_hydrogen_direct_reduction` (steelworks, base) |
| 11 | `autonomous_vehicles` | `pm_autonomous_vehicles` (automobiles, base); `pm_autonomous_transit_for_urban_center` (urban center, public transport; `ai_value = 30000`) |
| 11 | `autonomous_ai_agents` | `pm_ai_agent_services` (service sectors, base) |
| 12 | `fault_tolerant_quantum_computers` | `pm_quantum_research_computing` (university, base; `ai_value = 60000`) |
| 12 | `sixth_generation_fighters` | `pm_sixth_generation_fighters` (aircraft, military aircraft) |

Interim modifiers kept: `fault_tolerant_quantum_computers` innovation +5%. The military techs' unit placeholders went with the tech-gates build ("Late military unlocks"). `pm_autonomous_transit_for_urban_center` and `pm_quantum_research_computing` carry an `ai_value` above the rest of their group's ladder, or the AI stays on the older rung.

### Late rungs, second set (Dec 2026)

12 production methods in their own file, `common/production_methods/cwp_late_tech_pms.txt`, and two decrees give the late technologies that only carried a modifier a use, and seven new technologies fill eras 11 and 12. Same rule as layer 1 (10-29% more value added a level at base prices, value added a worker rises, headcount flat or falling); each method is the last entry of its group. Untested in game.

| era | tech | PM (building, group) | value added a level, previous rung to this | jobs |
|---|---|---|---|---|
| 8 | `hyperdense_urbanism` | `pm_transit_oriented_development` (urban center, amenities) | 213 to 259 (+22%) | 480 to 480 |
| 9 | `stem_cell_therapy` | `pm_cell_therapies` (pharmaceuticals, delivery add-on, rule P1-2) | 770 to 1,280 | 145 to 110 |
| 9 | `equity_crowdfunding` | `pm_online_investment_platforms` (banks) | 6,825 to 7,875 (+15%) | 5,000 to 4,750 |
| 10 | `instant_digital_payments` | `pm_instant_payment_systems` (banks) | 7,875 to 9,250 (+17%) | 4,750 to 4,500 |
| 10 | `mrna_therapeutics` | `pm_mrna_platforms` (pharmaceuticals, base) | 6,110 to 7,070 (+16%) | 3,000 to 3,000 |
| 11 | `gene_therapies` | `pm_gene_therapies` (pharmaceuticals, base) | 7,070 to 8,300 (+17%) | 3,000 to 2,750 |
| 12 | `precision_preventive_medicine` | `pm_precision_medicine` (pharmaceuticals, base) | 8,300 to 9,320 (+12%) | 2,750 to 2,500 |
| 11 | `precision_fermentation` (new) | `pm_precision_fermentation` (food industry, base) | 4,400 to 5,100 (+16%) | 10,000 to 9,500 |
| 12 | `fusion_power` (new) | `pm_fusion_power` (nuclear power plant, base) | 2,760 to 3,240 (+17%) | 2,000 to 1,750 |
| 12 | `cognitive_automation` (new) | `pm_cognitive_automation` (service sectors, base) | 3,400 to 3,850 (+13%) | 7,000 to 6,000 |
| 11 | `construction_robotics` (new) | `pm_construction_robotics` (construction sector, base; `ai_value = 10000`) | 15 to 20 points; goods a point 1,571 to 1,530 | 1,000 to 800 |
| 11 | `algorithmic_administration` (new) | `pm_algorithmic_administration` (government administration, base; `ai_value = 20000`) | bureaucracy 750 to 900, tax capacity 400 to 475; goods 2,550 to 3,300 | 750 to 600 |

- **Decrees** (`decrees.md`): `carbon_capture_and_storage` unlocks the Carbon Capture Program, `social_media` the Network Shutdown.
- **No method:** `climate_engineering` (era 11, new; -5% impact of drought, heatwave and extreme winds, its decision comes with the late-game content) and `healthy_longevity` (era 12, new; mortality -3%, workforce ratio +2 points).
- **Modifiers kept** on the technologies that now unlock a method or decree, except the +5% pharmaceutical throughput of `stem_cell_therapy`, a placeholder that `pm_cell_therapies` replaces.
- **Urban center:** deposits stay at 10 a level, so bank funding does not move; the gain is 2 services a level.
- **Fusion burns no uranium**, so where it spreads uranium demand from power plants ends; it buys 2 lithium a level instead.
- **Technologies with a modifier only:** 20 of 278 (27 of 271 before). Counted as: named by no unlock list and no `has_technology_researched` outside `common/technology` and `common/history`. From era 6 on they are the research cap and spread technologies, `immunosuppressants`, `supernational_unions`, `sovereign_wealth_fund`, `reusable_launch_vehicles`, `climate_engineering` and `healthy_longevity`.
- **Icons:** `precision_fermentation` and `climate_engineering` use `invention_placeholder.dds`; the other five new technologies use existing icon files that nothing else used. Most of the methods share the previous rung's icon.

### Civil nuclear power (Dec 2026)

Branch `econ/civil-nuclear`. `bg_nuclear_power` had no `always_possible` and no state listed it, so no plant could be placed. The group now copies `bg_combustion_power` (`always_possible = yes`), and the plant drops its government-only block: who builds it follows the economic system law, as for every other power plant. Fuel comes through the market; there is no uranium-access gate, because the mines only grow once reactors buy.

Two techs were added for the reactor ladder: `light_water_reactors` (1960s, after `civil_nuclear_power`) and `advanced_light_water_reactors` (1990s, after `computerized_heavy_industrial_processes`).

| era | tech | PM | uranium | electricity | value added | jobs |
|---|---|---|---|---|---|---|
| 3 | `civil_nuclear_power` | `pm_first_generation_reactors` | 20 | 185 | 3,400 | 5,000 |
| 4 | `light_water_reactors` | `pm_light_water_reactors` | 20 | 210 | 4,150 | 5,000 |
| 7 | `advanced_light_water_reactors` | `pm_advanced_light_water_reactors` | 15 | 240 | 4,950 | 4,500 |
| 11 | `small_modular_reactors` | `pm_small_modular_reactors` | 16 | 260 | 5,510 | 4,000 |

Rules: each rung adds 10-29% value added per level, headcount stays flat or falls, uranium is 8-14% of output value. A level costs `construction_cost_monument` (2,500, about three combustion plants) and burns no coal, oil or gas, so it pays where fossil fuel is dear or wages are high and loses to coal where both are cheap. The SMR rung kept its key, tech and jobs; its uranium went from 5 to 16 and its output from 240 to 260 so the last rung does not cut uranium demand by two thirds. The placement rule itself is in [energy-crisis.md](energy-crisis.md), "Power plants: where they can be built". Untested in game: the numbers are from base prices, and the 2,500 cost waits for a long run before any tuning.

### Late-tech automation rungs (layer 2)

20 automation rungs, each appended to the end of its building's automation ladder, with numbers from the landed automation rule (generator `gen/apply_rule.py` in the econ-audit automation notes on Forge, outside the repo; `gen/add_late_rungs.py` adds the skeletons): break-even 1.5, level a = 1 + 0.5 x (era - 1), job cuts to the every-combination floors, no `ai_value`, no goods outputs.

| era | tech | PM (ladders) | a, throughput | bundle mix by value |
|---|---|---|---|---|
| 9 | `industrial_internet_of_things` | `pm_industrial_internet_of_things[_for_<building>]` after advanced process control on the 10 heavy-industry ladders: pharmaceuticals, aircraft, automobiles, cement, consumer electronics, explosives, motor, oil refineries, synthetics, tanks | 5, +0.50 | tools 15, electricity 30, electronics 10, telecommunications 5, computers 40 |
| 12 | `general_purpose_robots` | `pm_general_purpose_robots[_for_<building>]` after autonomous robotic automation on the 10 light-industry ladders: computers, biofuel, chemicals, electronic components, furniture, glass, munitions, paper, small arms, tools | 6.5, +0.65 | tools 10, electricity 30, electronics 15, computers 35, rare earths 10 |

`general_purpose_robots`' interim manufacturing throughput +5% is removed. `industrial_internet_of_things` also still unlocks `pm_automated_terminal`.

### Techs still without their PMs

| era | tech | what is missing | interim modifier |
|---|---|---|---|
| 10 | `reusable_launch_vehicles` | `pm_space_reusable_launcher` and `building_commercial_spaceport` ([space.md](space.md)) | none |
| 11 | `carbon_capture_and_storage` | no PM: real CCS does not pay without a carbon price, so the AI would never pick one; a player-only gas-plant CCS PM is an open question | pollution health effect -5% |
| 10 | `reusable_launch_vehicles` | no PM: no building launches satellites; a space-launch building would be a new building (Jack's call) | aircraft manufactories throughput +5% (placeholder) |
`carbon_capture_and_storage` has no PM on purpose: real CCS does not pay without a carbon price, so the AI would never pick one. It unlocks a state decree instead and keeps its pollution health effect -5%.

Military techs from the 2000s on now unlock unit types, mobilization options, ship-mod tiers or PMs (see "Late military unlocks" below); none keeps a +0.05 placeholder.

### Start (1946)

Rules (start-audit round 2, Dec 2026: Jack's Indonesia playtest found automobiles without combustion engines and techs every 1946 state had missing). Checked by `tools/tech_tree/start.py`, applied by `--close`:

- **Baseline.** Tier 5 of each category is the baseline and every tier holds every tech of the tier below it. Production: `industrial_revolution`, `industrial_chemistry`, `machine_tooling`, `railway_system`, `petroleum_refining`, `mass_electrification`, `combustion_engine`, `automobiles`, `industrial_metallurgy`. Society: `modern_urbanism`, `academia`, `economic_science`, `telephone`, `medical_science`, `early_highrises`. Military: `industrial_warfare`, `naval_warfare`. Reasons are in the comment at the top of `00_starting_inventions.txt`; two are mechanical: `automobiles` gates every shipyard (oil-fired propulsion) and oil well (tanker trucks), `early_highrises` gates the only producer of professional services, which every financial district consumes; `industrial_metallurgy` is there because the steel-framed method every construction sector can pick consumes steel, so the producer rule would grant it everywhere anyway. Tier lists stay flat (no nested effect call) because `tools/start_history` reads them with a regex.
- **Prerequisites closed.** A start tech brings its prerequisites. A grant whose prerequisites include a tech of era 3 or later is dropped instead and its PMs stepped down (`elevated_track` for FRA, one French Guiana railway slot; `synthetic_food_additives` for GBR, unused). The same goes for an era 1-2 chain that did not exist in the country in 1946: `unified_public_transport_networks` needs `subterranean_railways`, and São Paulo, Santiago and Seoul had no metro before the 1970s, so BRZ, CHL and STK lost the grant and 18 railway slots went from improved to basic rolling stock. Prerequisites reached only through a dropped late tech are not granted. `industrial_kraft_pulping` now needs `industrial_chemistry` (was `chemical_synthesis`): the sulfate process is alkali chemistry, and tiers 2-3 granted kraft without the old prerequisite.
- **A producer for every consumed good.** Every good that a country's start buildings consume (listed PMs and any PM of the same group the owner can switch to, plus the financial district and construction sector every country has) has a producer the owner can run; otherwise the techs of the cheapest era 1-2 producer are granted. The techs of each start building and its listed PMs are granted the same way (this cleared the 7 pharmaceutical conflicts). PM availability is judged on techs only, not on `unlocking_laws`. The grants sit under a `# Closure (tools/tech_tree/start.py --close)` comment in each country file.
- Countries without a history file get no techs at all: `EWE` (French Togoland) had none in the 1946.12 save; it now has a file with WAU's tiers (laws and state capacity still to set, politics and institutions owners).

Military tier 1 grants `aerial_napalm` instead of `assault_rifle` and `main_battle_tanks` (both 1950s). 866 history PM slots that the tree gates later were stepped down (trade centers to `pm_regular_trading`, shuttleless looms, battle and assault rifles, ANFO blasting, HYV seeds, polyester, robotic textiles and a few others). Some countries still hold a 1950s tech at start because a start building uses its PMs (`gantry_cranes`, `mechanized_forestry`, `undersea_galvanic_cables`, `modern_food_packaging`, `intensive_fertilizer` for PRG). `tools/start_history/rules.py` `MAX_LEVEL_TECHS` still matches the construction-sector modifiers of the tree.

### Late military unlocks (tech-gates proposal, Dec 2026)

Branch `feat/tgb-military`. Every 2000s-2040s military tech now unlocks a unit type or a mobilization option, and the +0.05 `unit_*` placeholder was removed from 16 of them (and from `cruise_missiles`) in `tree.csv`. `sixth_generation_fighters` lost its placeholder once `pm_sixth_generation_fighters` landed; `fifth_generation_fighters` unlocks carrier air wing tier 6 ship mods and `pm_fifth_generation_fighters`. `cruise_missiles` lost its placeholder too: it unlocks the modern cruiser, destroyer and frigate and the tier 5 weapons ship mods.

| tech | unlock |
|---|---|
| `main_battle_tanks` (3) | unit `mbt_brigade` (armor, 65) |
| `depleted_uranium_rounds` (6) | unit `heavy_armored_brigade` (armor, 80) |
| `mine_resistant_vehicles` (8) | option `protected_mobility` |
| `network_centric_warfare` (8) | unit `networked_brigade` (frontline, 70) |
| `armed_drones` (8) | option `armed_drone_support` |
| `ballistic_missile_defense` (8) | option `theater_missile_defense` |
| `active_protection_systems` (9) | unit `networked_armored_brigade` (armor, 95) |
| `cyber_warfare` (9) | option `cyber_electronic_warfare` |
| `loitering_munitions` (9) | option `loitering_munitions` |
| `space_based_sensor_networks` (10) | option `space_isr` |
| `counter_drone_systems` (10) | option `counter_drone_screen` |
| `hypersonic_missiles` (10) | unit `long_range_strike_battery` (fire support, 125) |
| `collaborative_combat_aircraft` (11) | unit `crewed_uncrewed_wing` (aviation, 120) |
| `ai_battle_management` (11) | option `ai_battle_management` |
| `directed_energy_weapons` (11) | option `directed_energy_air_defense` |
| `autonomous_swarms` (12) | option `drone_swarms` (needs Combat Drones active) |
| `glide_phase_interception` (12) | option `layered_missile_defense` (needs Theater Missile Defense active) |

Unit power is offense plus defense. `tactical_bombers` went from 40 to 50 (38/12) so it no longer sits below the 1940s fighters. Rebased onto CWP2 after `feat/late-tech-pms` landed (tree.csv merged row by row).

## Checking tech references

```
python3 -I .claude/tools/tech_refs.py            # from the worktree root
```

The script simulates load order (vanilla plus mod, `replace_paths`, same-name overwrites, `REPLACE:` keys) and lists every live block that names a tech CWP does not define. Empty output means clean. A raw `grep` overcounts by more than 10x, because most vanilla-named mod files are dead under a `REPLACE:` in the folder's `zz_vanilla_*.txt`.

Its limits: it reads `common/`, `events/` and `gfx/portraits/`; it does not resolve `INJECT:`; and it skips quoted names such as `"medical_science"`, which are valid. The in-game check is still `cwp-vic errors | grep -i 'Invalid Technology'`. An error.log full of vanilla tech names usually means `replace_paths` did not apply in that launch.

## Remapping a vanilla tech

Use the table in `git show 083fd12af:_proposed_fixes/_notes/00_mapping.md` (section 1). Keep the shape of the check. Where two vanilla techs in one "has A and not B" gate map to the same CWP tech, choose distinct era-matched techs instead (for example `industrial_warfare` (era 1) before `divisional_organization` (era 2)), or the gate becomes impossible.

## Open items

- The first view of the three trees (zoom 0.45, positions) is set in `common/defines/cwp_interface.txt`, worked out from pictures and not yet seen in the game. A tree whose first row moves needs a new position there.
- Tech balance beyond the cap and spread line is untested in observer runs (paused). Watch: whether leaders finish eras on their decade, laggard lag, the 866 start step-downs (trade capacity, mine output, plantation labor), and whether the military +0.05 stack (eras 6-12: +0.30 offense, +0.40 defense at most) is too strong.
- The reusable-launch question above, and late military unit types.
- `modern_multinational_structure` only gives company slots; `terrestrial_broadcasting` keeps its PM only because start history uses it.
- Era 12 has 6 techs; a grounded 2040s society tech could be added.
- Icons: every tech has its own icon; the ones added in December 2026 are cut-outs of openly licensed photos (how: `tools/icon_art/README.md`; sources: `gfx/interface/icons/icon_sources.csv`).
- AI research priorities (2026-12-23, [ai.md](ai.md) item 29) are untested in observer runs.
- Icons: every tech has its own icon but `precision_fermentation` and `climate_engineering` (placeholder); the ones added in December 2026 are cut-outs of openly licensed photos (sources: `gfx/interface/icons/icon_sources.csv`).
- AI weights are all `value = 1`.
