# Technology area: port notes

Area: `common/technology` (eras, technologies), tech localization and icons, and every reference to a tech from other databases and script. Area rules for writing tech content are in `.claude/rules/technology.md`; porting rules are in `docs/agents/rebuild-crash-fix.md`.

## The 1946-2046 tree (Jack, 2 Dec 2026: "build it, ship it")

Twelve decade eras and 269 researchable techs (plus the engine dummies `nationalism` and `pan-nationalism` in `00_engine_compatibility.txt`). Design, dating evidence and the merge and re-point tables are in the tech-tree audit notes (v2); this section is what the repo holds.

| era | decade | cost | techs (prod / mil / soc) |
|---|---|---|---|
| 1 | before 1940 | 5,000 | 42 (23 / 2 / 17) |
| 2 | 1940s, the 1946 start | 7,500 | 32 (10 / 12 / 10) |
| 3 | 1950s | 10,000 | 32 (14 / 7 / 11) |
| 4 | 1960s | 12,000 | 27 (13 / 5 / 9) |
| 5 | 1970s | 15,000 | 24 (12 / 4 / 8) |
| 6 | 1980s | 18,500 | 21 (10 / 4 / 7) |
| 7 | 1990s | 22,000 | 19 (7 / 5 / 7) |
| 8 | 2000s | 25,000 | 18 (7 / 4 / 7) |
| 9 | 2010s | 27,500 | 18 (7 / 4 / 7) |
| 10 | 2020s | 34,000 | 16 (6 / 4 / 6) |
| 11 | 2030s | 42,500 | 14 (7 / 3 / 4) |
| 12 | 2040s | 65,000 | 6 (2 / 3 / 1) |

Costs are sized so a research leader (about 28k tech points a year in 1946-90, half of it from spread) finishes each era near the end of its decade. Prerequisites follow vanilla: one or two, same category, same or previous era.

### Generator and checks

- `tools/tech_tree/tree.csv` is the source of truth: era, category, key, prereqs, texture, modifiers (`type = value; ...`), ai_weight, name, description and `pm_to_create` (a note, not read by the game). Edit it, then run `python3 tools/tech_tree/gen.py`; it validates prereqs, eras, textures and modifier types and writes `10_production.txt`, `20_military.txt`, `30_society.txt` and `localization/english/cwp/technology/cwp_technologies_l_english.yml`. `--check` fails when a generated file is stale. Other files in the folder (engine dummies, a future `cwp_mining_technologies.txt`) are left alone and read only for prereqs.
- `python3 tools/tech_tree/check.py`: no live reference to a removed key (`removed.txt` lists the 36 merged keys and their survivors), PM rung eras never decrease within a group, every building has a PM in each group at its own era, no unknown or duplicate unlock tech, and no tech that does nothing.
- `python3 tools/tech_tree/start.py`: every building and PM in `common/history/buildings` is available to its owner at start (tier effects plus grants). `--stepdown` lists, and `--write` applies, a step-down to the highest earlier rung the owner has. The only accepted conflicts are the 7 pharmaceutical buildings in CUB, MEX, POR (3), SPA and TUR that lacked `chemical_synthesis` before this tree.
- Run `python3 -I .claude/tools/tech_refs.py` as well.

### Research capacity and spread

- **Cap line**, one society tech per era 3-11 (`country_weekly_innovation_max_add`): `big_science` +30 (and +15 flat innovation), `mass_higher_education` +40 (+15), `science_parks` +50 (+10), `university_industry_partnerships` +60, `international_research_collaboration` +70, `research_cyberinfrastructure` +80, `big_data_science` +90, `ai_assisted_research` +100, `autonomous_laboratories` +110. Leaders sit below the cap until about 1970, so flat innovation is only on eras 3-5; later cap techs pair with a university rung. `fault_tolerant_quantum_computers` (era 12) adds `country_weekly_innovation_mult` +0.05.
- **University rungs** for eras 8-11: `pm_research_grid_computing` (telecom group), `pm_high_performance_research_computing` and `pm_ai_assisted_research` (base group), `pm_autonomous_laboratories` (outsourcing group).
- **Diffusion techs**, +10 `country_tech_spread_add` each: `technical_assistance` (1940s), `standardized_global_exchange` (1960s), `technology_transfer_agreements` (1980s), `open_science` (2010s).
- **Base spread**: `REPLACE:base_values` spread 25 -> 45 and `REPLACE:country_literacy_rate` spread 75 -> 55 in `common/static_modifiers/zz_vanilla_static_modifiers.txt`: +20 per slot at literacy 0, +2 at literacy 0.9. Spread runs in three slots (one per category) and only delivers techs some country already holds, so laggards converge on the pack but do not pass it. A fixed buff cannot stop the gap growing as costs rise; a spread that rises each decade is the lever if laggards fall too far behind.

### Gas wells

`pm_natural_gas_fracking` and `pm_dense_natural_gas_pumping` both sit on `shale_gas_fracturing` (2000s), so the gas-well group stays in order; `hydraulic_fracking` (1950s) keeps `pm_waterflooding_recovery`. Agreed with the mining rework, which lands after this tree and keeps its own new PMs and techs.

### Merges and stacked modifiers

36 keys merged into survivors (`removed.txt`). Where both had modifiers: `clean_air_measures` keeps -0.1 pollution health and takes the car-factory throughput -0.05 from `catalytic_convertors`; `immunosuppressants` takes +0.01 birth rate from IVF (not +0.05); `international_institutions` gets influence +0.2 (0.15 + 0.15 summed down) and authority +0.1 from `political_internationalism`; `modern_multinational_structure` gets 3 company slots and 1 free charter (with `horizontal_organization`); `universal_barcode_system` carries groceries output +0.25 from `universal_product_code`; the services output -0.25 of `digitized_point_of_sale` was dropped (a nationwide services cut in the 1980s had no basis).

### Techs whose PM family is still to be written

These techs carry an interim modifier (shown) so they never do nothing. Each needs its PMs authored and the interim modifier removed:

| era | tech | PM to create | interim modifier |
|---|---|---|---|
| 9 | `industrial_internet_of_things` | process-control rung after `pm_advanced_process_control` | (unlocks `pm_automated_terminal`) |
| 9 | `biologics_manufacturing` | pharmaceutical PM | (unlocks the enzymatic-hydrolysis PMs) |
| 9 | `cloud_computing` | service/IT PM | service sectors throughput +5% |
| 9 | `additive_manufacturing` | tooling/industry PM | tool manufactories throughput +5% |
| 9 | `machine_learning` | service PM | bureaucracy cost per level -0.05 |
| 10 | `gene_edited_crops` | farm rung after early genetic modification | agriculture throughput +5% |
| 10 | `synthetic_biology` | chemical/food PM | chemical plants throughput +5% |
| 10 | `ai_accelerators` | semiconductor/computer rung | computer manufactories throughput +5% |
| 10 | `reusable_launch_vehicles` | launch PM | aircraft manufactories throughput +5% |
| 10 | `generative_ai` | service-sector PM | service sectors throughput +5% |
| 10 | `fifth_generation_networks` | telecom rung | telecommunications throughput +5% |
| 10 | `satellite_internet_constellations` | telecom PM | infrastructure from population +1 |
| 11 | `solid_state_batteries` | battery/automobile PM | automobile manufactories throughput +5% |
| 11 | `angstrom_scale_chips` | semiconductor rung | semiconductor fabs throughput +5% |
| 11 | `carbon_capture_and_storage` | power/industry PM with lower pollution | pollution health effect -5% |
| 11 | `small_modular_reactors` | nuclear plant PM | nuclear power plant throughput +5% |
| 11 | `hydrogen_direct_reduction` | steelworks PM | (unlocks `pm_electrolytic_aluminum_recycling`) |
| 11 | `autonomous_vehicles` | automobile and transport PMs | transportation output +5% |
| 11 | `autonomous_ai_agents` | service rung after `pm_digital_service_sectors` | service sectors throughput +5% |
| 11 | `sixth_generation_networks` | telecom rung | telecommunications throughput +5% |
| 12 | `fault_tolerant_quantum_computers` | PM to be chosen | innovation +5% |
| 12 | `general_purpose_robots` | automation rung after autonomous robots | manufacturing throughput +5% |

Military techs from the 2000s on (and `cruise_missiles`, 1980s) are modifier-only (+0.05 army offense or defense, kill rate or morale loss): the tank, missile, aircraft and training ladders end in the 1990s. They need unit types or PM rungs.

### Start (1946)

Military tier 1 grants `aerial_napalm` instead of `assault_rifle` and `main_battle_tanks` (both 1950s). 866 history PM slots that the tree gates later were stepped down (trade centers to `pm_regular_trading`, shuttleless looms, battle and assault rifles, ANFO blasting, HYV seeds, polyester, robotic textiles and a few others). Some countries still hold a 1950s tech at start because a start building uses its PMs (`gantry_cranes`, `mechanized_forestry`, `undersea_galvanic_cables`, `modern_food_packaging`, `synthetic_food_additives`, `intensive_fertilizer` for PRG, `elevated_track` for FRA). `tools/start_history/rules.py` `MAX_LEVEL_TECHS` still matches the construction-sector modifiers of the tree.

## Checking tech references

```
python3 -I .claude/tools/tech_refs.py            # from the worktree root
```

The script simulates load order (vanilla plus mod, `replace_paths`, same-name overwrites, `REPLACE:` keys) and lists every live block that names a tech CWP does not define. Empty output means clean. A raw `grep` overcounts by more than 10x, because most vanilla-named mod files are dead under a `REPLACE:` in the folder's `zz_vanilla_*.txt`.

Its limits: it reads `common/`, `events/` and `gfx/portraits/`; it does not resolve `INJECT:`; and it skips quoted names such as `"medical_science"`, which are valid. The in-game check is still `cwp-vic errors | grep -i 'Invalid Technology'`. An error.log full of vanilla tech names usually means `replace_paths` did not apply in that launch.

## Remapping a vanilla tech

Use the table in `git show 083fd12af:_proposed_fixes/_notes/00_mapping.md` (section 1). Keep the shape of the check. Where two vanilla techs in one "has A and not B" gate map to the same CWP tech, choose distinct era-matched techs instead (for example `industrial_warfare` (era 1) before `divisional_organization` (era 2)), or the gate becomes impossible.

## Open items

- Tech balance beyond the cap and spread line is untested in observer runs (paused). Watch: whether leaders finish eras on their decade, laggard lag, the 866 start step-downs (trade capacity, mine output, plantation labor), and whether the military +0.05 stack (eras 6-12: +0.30 offense, +0.40 defense at most) is too strong.
- The PM families in the table above, and late military unit types.
- `modern_multinational_structure` only gives company slots; `terrestrial_broadcasting` keeps its PM only because start history uses it.
- Era 12 has 6 techs; a grounded 2040s society tech could be added.
- Icons: 80 techs have their own icon; the rest use the placeholder.
- AI weights are all `value = 1`.
