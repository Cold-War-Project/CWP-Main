# Military area notes

Units, ships, mobilization, commanders, and the AI's army and navy sizing. The house rules are in `.claude/rules/military.md`.

## What is on CWP2 (2026-11-18)

- **Navy AI.** The mod's `common/ai_strategies/00_default_strategy.txt` predated 1.15 and had no navy keys, so the AI built no warships. That file now has `ai_ship_category_weights`, `fleet_compositions`, `wanted_num_supply_ships`, `max_ship_design_complexity`, `ship_construction_output_multiplier`, `target_marine_formation_size` and `wanted_naval_fortification_levels`, adapted to the CWP ship categories (the CWP has no naval doctrine laws).
- **Power projection.** Every ship type has `ship_power_projection_add` on vanilla's scale (multiples of 5): battleship 450, battlecruiser 400, arsenal ship 300; ultracarrier/supercarrier/fleet/aviation cruiser/escort carrier 500/475/425/300/280; cruisers 275-325, destroyers 200-240, frigates 150-180, corvettes 100-120, submarines 25-60, auxiliaries 10-25. Before this navies gave no naval interest involvement and no navy prestige. Prestige scales power projection by max hit points / 1150 (`PRESTIGE_FROM_NAVY_POWER_PROJECTION_HIT_POINTS_REFERENCE`), so carriers carry extra power projection to stay above the large-hulled cruisers of their era. A new ship type needs a value too.
- **Upkeep.** Land unit upkeep goods are 3x the original values (irregulars 2x). `common/defines/cwp_NMilitary.txt` sets `SHIP_UPKEEP_GOODS_TO_CONSTRUCTION_GOODS_FACTOR = 0.006` (vanilla 0.002) and `SHIP_UPKEEP_GOODS_DOCKED_MULT = -0.5` (vanilla -0.8).
- **AI army target** (`wanted_army_size_script_value` in `common/script_values/zz_vanilla_script_values.txt`). The economy drives it linearly: one barracks level per 2.5M GDP (the old concave terms saturated above 5M GDP and over-armed mid-sized economies). A capped population term adds to it (pop/4M, max 8). Multipliers: x1.5 at war, x2 under law_mass_conscription, x0.33 under national militia, x0.5 in default (peacetime only). The target is floored at 1, capped by population, and finally capped at 1 level per 1.5M GDP (peacetime only, so microstates can go below 1).
- **Military cost tiers** (`common/scripted_effects/cwp_military_effects.txt`, applied at game start and yearly from `common/on_actions/cwp_military_on_actions.txt`; modifiers in `common/static_modifiers/cwp_military_cost_modifiers.txt`). Military goods cost: the largest economy (`gdp_ranking = 1`) *Global Power Projection* +150%, ranks 2-5 *Overseas Commitments* +50%, `gdp_per_capita_ranking > 90` *Labour-Intensive Forces* -40%. With land upkeep at 3x the original values, poor countries such as India (9% of GDP and 59% of income in 1946) were paying industrial-power prices.
- **Start-force floor** (start audit H1/H2; `cwp_military_store_start_forces` at game start, trigger `cwp_military_start_floor_valid` in `common/scripted_triggers/cwp_military_triggers.txt`). `wanted_army_size_script_value` keeps at least 0.8x the 1946 battalions (`army_size`), and `wanted_navy_size_script_value` keeps naval bases for 0.8x the 1946 ships (0.52 levels a ship). Both apply after the peacetime ceiling. The floor lapses in default, after an army-law change, below half the 1946 population, or when the estimated force cost (`cwp_military_force_cost_estimate`: 1,000 a week a regular battalion and 800 a ship, times the cost tier) passes 30% of income; countries with `cwp_guerrilla_war`, and the PRC while `cwp_ccw_war_running`, are exempt from that spending test. Subjects with a garrison subsidy (`cwp_has_garrison_subsidy`) get no army floor at all.
- **Military production methods.** Ammunition, missile, artillery and military aircraft methods are gated by CWP techs. The 1946 history uses the best method each country's starting military tech tier allows.
- **Military add-ons are conversions with their own workers** (rule P1-2, 2026-12-03; the general rule and its checker are in `economy.md`). The artillery group of small arms manufactories and the military aircraft group of aircraft manufactories used to make output with no workers (1946 supply 29x and 23x the demand from history units and ships; the artillery price sat at 0.27-0.52 for 20 years). Now:
  - Military aircraft convert part of the plant's base airframe output (`goods_output_commercial_aircraft_add` negative) plus engines and avionics into military aircraft. Towed artillery is made from steel and tools; self-propelled and rocket artillery buy automobiles as chassis (an input: the small-arms base makes no vehicles). Tanks are a separate factory with their own base methods. Converted output and bought inputs are 60% of the military output value (for aircraft, 40% converted airframes and 20% extra inputs).
  - Workers per level follow the add-on rule in `economy.md`: sized against the best base and automation combination each rung meets while it is the newest rung of its group, so the add-on raises the plant's value added per worker at base prices on every such base, and each rung is a forward rung. Outside that window (a rung left running beside much later base methods) the AI may drop it.
  - **1946 history rule:** every aircraft manufactory and small arms manufactory in `common/history/buildings` names its military add-on explicitly and runs the best rung its owner's starting techs allow (techs as `tools/start_history/gamedata.py` `country_techs` reads them), including plants that had no add-on PM or an explicit "none". 293 aircraft levels: 28 propeller, 265 transonic (the USA's 199 levels named none and would otherwise start on the engine's default). 333 artillery levels: 44 post-war, 289 self-propelled. `tools/start_history` does not encode this rule yet; a regeneration of those rows must keep it.
  - Output per level is sized from that history: (levels running each rung x output) is about 1.3x the start demand from `military_formations` units and ships (`upkeep_modifier`, `materiel_goods`). In game, measured supply runs about 1.2x this static figure (throughput) and measured demand about 1.5x (ship modifications, fortifications, early recruitment), so the start market lands near 1.0-1.1. Later rungs keep the old ladder's ratios (aircraft 1:2.5:3.5:5.5:8.5:10:12; artillery 1:2:4:5.5, rocket artillery now above self-propelled instead of below). Per level that is small: 0.29 military aircraft and 0.64 artillery in era 1, with 50 and 10 workers.
  - 1946 estimate (full staffing, history levels x PM values): artillery 796 made vs 612 used (was 17,660); military aircraft 199 vs 154 (was 3,545, or 87 from the history as it stood). The add-ons stop buying about 5,700 steel, 1,600 aluminum, 1,400 engines and 3,500 fuel a week at the start; the start steel ratio goes from 0.88 to 0.95.
  - Tanks (base methods of the tank factory, 5.9x the start demand) and commercial aircraft (7.6x net of conversion) are oversupplied by history building levels, not by add-ons; they are left to the start-history thread. A new aircraft level adds only about 0.72 military aircraft (transonic) against about 9.7 commercial, so military supply responds weakly to demand until history aircraft levels are right-sized.
- **Start fleets (slice S3).** 1946 fleets for 34 navies (39 planned; five fail the surplus cap) are generated into
  `common/history/military_formations/cwp_1946_fleets_*.txt`, and naval administration is sized to their crews at
  coastal bases; rules in `docs/agents/areas/start-situation.md` ("Fleets").
- `common/naval_battle_conditions/00_naval_battle_conditions.txt` is a same-name overwrite: its fixed_range intensities were replaced by their midpoints.

## AI armies stay up to date (24 December 2026, not launched)

**What the saves show** (observer saves of 1948, 1950, 1956, 1958, 1970, 1980 and 1991, two builds; battalions in barracks):

| | 1956 | 1970 | 1980 | 1991 |
|---|---|---|---|---|
| USA: all / armor / artillery / aircraft | 668 / 29 / 22 / 7 | 961 / 29 / 22 / 7 | 1,238 / 29 / 22 / 7 | 1,558 / 29 / 22 / 7 |
| USSR | 679 / 111 / 84 / 28 | 1,098 / 111 / 84 / 28 | 1,465 / 111 / 84 / 28 | 2,173 / 111 / 84 / 28 |
| West Germany | 165 / 0 / 0 / 0 | 295 / 0 / 0 / 0 | 578 / 0 / 0 / 0 | 578 / 0 / 0 / 0 |

- **Mix.** The AI never raised one battalion that was not infantry. Armor, artillery and aircraft are those of the 1946 history. Neither technology nor money explains it: West Germany had both. The likely cause: `combat_unit_group_weights` still gave the three old ship groups weights (escort ships 100, as much as infantry). They have no battalions since ships became their own database, so the group furthest below its share was always one that cannot be raised, and the AI fell back on the default group. The engine's choice is not documented, so this is a deduction. Vanilla has no such groups. The weights and the groups are gone.
- **Safety net** (`cwp_army_*`, own commit): once a year an AI great or major power at peace, with 20 battalions or more and fewer than it wants, raises one arm that is below its floor (armor 7%, artillery 10%, aircraft 2%; the weights aim at 12%, 17% and 3% in 1946; more during a superpower rearmament, see below): 2, 5 or 10 battalions of its newest type, by army size. They go to the most populous incorporated state whose barracks can still grow, and to the capital only if there is none. The battalions are free to raise, but cost upkeep and count toward `wanted_army_size_script_value`. If the weights work, it hardly ever acts.
- **Upgrades of unit types.** The engine does this: a formation holds a list of types to upgrade (`regular_unit_types_to_upgrade` in a save), and up to 10% of it changes a week. It works: 4,653 infantry battalions had become air mobile by 1980. No script effect starts an upgrade. Two gaps in our `upgrades` lists are closed: rocket artillery could not become ballistic missile launchers, and no aircraft could become stealth aircraft, though the AI had both as its default (111 rocket battalions stood still from 1970 to 1991).
- **Not repaired: formations the engine passes over.** 30% of the larger formations in 1970 and 9% in 1991 were still mostly 1946 infantry in countries with airmobile warfare (seven of the USA's, some 300 battalions, the same ones for 20 years). They stand at home at full supply; neither place, age nor supply explains it.
- **Training methods.** The AI moves barracks to NCO Instruction. It hardly ever takes the last one, Combat Schooling (7 of 623 barracks in 1991, though 80 countries had the technology). It gives 22 training against 19; left alone.
- **Mobilization options.** Weight 1 was too low for First Aid, Field Hospitals, Cyber and Electronic Warfare, Space ISR, AI Battle Management and Protected Mobility: value over cost was 0.2 to 0.7, and the AI takes an option from about 1.1 ([arms-and-doctrine.md](arms-and-doctrine.md)). Now 1.25 to 1.6. First Aid counts only until `utility_helicopters`, because it excludes Field Hospitals. Theater and Layered Missile Defense, Loitering Munitions, Drone Swarms and Armed Drone Support stood at 0.42 to 0.62 and are now at 1.4, the two missile defenses only at war with a country that has an air force (`cwp_doctrine_has_air_force`, as the SAM Belt). Still never taken: the two reconnaissance options whose modifiers have no `ai_value`.
- **Ships.** No ship type had `is_obsolete`, so the AI spread new ships evenly over all types it knew: the USA had 63 destroyers of 1946 in 1991 and went from 4 to 9 battleships. Twelve types now have it: the gun ships at the first missile ship of their kind, and very obsolete, which lets the AI scrap down to half the wanted number, at `cruise_missiles` (corvettes at `network_centric_warfare`). The missile generation becomes obsolete with the modern one. Battle line weight is 0 between `guided_missiles` and `network_centric_warfare`.

**Target shares.** What the weights aim at (great or major power, professional army; with mass conscription armor is about 3 points higher):

| Technology | Armor | Artillery | Aircraft | Infantry |
|---|---|---|---|---|
| 1946 to 1950s | 12% | 17% | 3% | 68% |
| Main battle tanks, heavy jets | 17% | 16% | 5% | 62% |
| Composite armor, stealth | 19% | 15% | 7% | 59% |

History to compare with: about a quarter of the Soviet Army's 210 divisions in the mid-1980s were tank divisions and the rest motor rifle ([Soviet Army](https://en.wikipedia.org/wiki/Soviet_Army)); the US Army has 16 armored brigade combat teams of 59, each with one artillery battalion beside three maneuver battalions and a cavalry squadron, so artillery is about a fifth of its combat battalions ([CRS IF10571](https://www.everycrsreport.com/reports/IF10571.html)). The aircraft share has no direct counterpart, because air forces are not counted in battalions; it is set by supply. Rich smaller countries get about 7% armor, minor powers 3 to 4%.

**Cost.** Upkeep at base prices: infantry 510 a week, towed artillery 510, rocket artillery 1,020, main battle tank 1,610, tactical bombers 1,680, stealth aircraft 3,810. At the 1950s shares a battalion costs about 800 on average, 60% more than infantry alone. For the USA of 1958, 195 new battalions of the scarce arms instead of infantry cost about 175,000 a week more, under 1% of GDP. The USSR starts near its share, so its bill stops falling instead of rising. A country in default wants infantry only. Aircraft: 3% of about 2,500 battalions is 30 wings more than today, some 180 military aircraft a week, nearly as much as the 1946 plants make (199), so watch that price. The old weights would have asked for 30% artillery and 16% aircraft had they worked.

| # | Test | If it fails |
|---|---|---|
| A1 | Observer save of 1956: do the USA, West Germany and the USSR have more armor and artillery battalions than in 1946? Compare the row above. | The weights do nothing: the safety net should still show 7%, 10% and 2% |
| A2 | Do the safety net's battalions arrive with barracks, and does the AI merge the small formations? | Remove `cwp_army_on_actions.txt` |
| A3 | Military share of GDP in 1956: at most a point above the values under "Measured" | Lower armor 18 and 10 |
| A4 | Price of artillery, tanks and military aircraft in the US and Soviet markets, 1950 and 1956 | Lower that arm's weight |
| A5 | Fleets: old types shrink from about 1970, and total ships do not collapse | Drop the `is_very_obsolete` lines |
| A6 | Do Korea, China, Indochina and Algeria stay inside their target shares? | Lower armor for major powers |

## Measured (econ_bench observer runs, 1946-58)

- Military share of GDP (run cdd41d8c2, 1946-58): USSR 10-13%, UK 6-11%, France 5-11%, Italy 4-5%, USA 4-5% to 1950, then 3-3.7%. US barracks grow 219 -> 316 from 1952, but slower than its GDP. With the GDP ceiling last, 1-4 countries overspend (SRI, MYM, ADE, PPN), against 17-31 before the microstate fix.

## Open

- The USA's AI builds barracks slowly (about 15 levels a year from 1952), well below its target, so its share of GDP falls as GDP doubles. Historical 1951-55 spending of 10-14% came from the Korean War, which the x1.5 at-war multiplier only covers if the USA is actually at war. Options: a larger US start army (history thread), or faster AI military construction.
- Artillery and aircraft units come from the 1946 history, and with new barracks levels only if the weights below work: the start-situation slice S4 gives every tier 1-3 army typed artillery (and tier 1-2 armor and aircraft) through `common/history/military_formations/cwp_1946_armies_*.txt` (`docs/agents/areas/start-situation.md`, "Armies").
- The start-force floor's flat estimate (1,500 a week per battalion) is above 30% of income at start for 22 countries whose measured army cost passes S4's cap (cheap tier-0.6 infantry armies: HND, YUG, PER, EGY...), so the floor lapses for them from day one. An estimate from the unit mix and cost tier would keep it.
- Protectors paying for their protectorates' defence (the Gulf states, Djibouti, Greenland) has been proposed by the AI thread.
- STATE_PANAMA's city and port hubs must stay swapped against vanilla (see `.claude/rules/map.md`).

## The AI's forces against the real balance (25 December 2026, not launched)

**What the saves show** (observer saves without the branch; regular battalions, defense without nuclear programs):

| | USA | USSR | China |
|---|---|---|---|
| 1950 | 366,000 men, 4.3% of GDP | 559,000, 15.3% | two countries, in civil war |
| 1958 | 563,000, 4.5% | 448,000, 10.5% | 36,000 for 704M people |
| 1991 | 1,558,000, 2.6% | 2,171,000, 8.4% | 154,000 |

Real: USA 2.60M men in 1958 and 1.99M in 1991, defense and foreign affairs 10.9% of GDP in 1958; USSR 3.62M on 1 January 1960, 14% of GDP in 1959 (CIA); China 3.2M in 1990. Real shares include nuclear weapons, so compare them with the game's army, navy, nuclear forces and bomb programs together: USSR 23.8% in February 1958 (10.5 + 5.8 + three bomb programs of 2.5), USA 6.8% (4.5 + 2.3). The American gap is one of size: an American soldier costs 14 times GDP per head in the game and, by estimate, about 6 times in 1955. Large carriers in 1958: USSR 21, really none.

- **Superpower rearmament** (`cwp_buildup_*`). Once a year each AI superpower sets `var:cwp_buildup`, 0 to 1, half way from last year's value to the product of four factors: tension with rivals of great power rank or more, added up (one is enough at relations of -50; nothing at 0), burden (full while the estimated cost is under 8% of GDP, nothing from 12%; the estimate read 1.2 times too high for the USA in 1958, up to 1.9 for the USSR), debt (nothing from 30% of the limit) and programs (full under 20% of income, nothing from 40%). The programs' factor reads `modifier:country_expenses_add`, as `cwp_cost_ai_room` of the growth branch does, so cheaper programs leave more for the army. Nothing depends on a date or a country tag. The USSR's army is too dear for it in the 1950s.
- **What it does at 1:** army target +10%; weights armor +60, artillery +25, aircraft +10; floors of the yearly program 25%, 16% and 5%, and that program raises 8 battalions of every arm below its floor each year instead of 10 of one arm; and the modifier Rearmament: military goods cost a quarter of the basic price more (+10% on the American tier), units +5% offense and defense. The modifier is there because an existing battalion never changes its arm: the weights only steer new ones, and more battalions slow the game.
- **Population floor** (`cwp_army_population_floor`). Countries of 100M incorporated people or more, independent, solvent and not disarmed, keep at least one level per 6M people, at most one per 0.9M GDP, less with debt. China 1958: about 89 instead of 36; India about 67 less debt. Off for both Chinas while their civil war runs, because its endings are tuned.
- **Sea denial** (`cwp_navy_is_sea_denial`). An AI command economy without colonies has carrier weight 0 until `multi_role_jets`, a tenth after, and twice the submarine weight. Carriers it already has stay. `cached_ai_overseas_subject_population` is no test for colonies: it counts every subject without a common border.

The first estimate for 1958 (USA about 620 battalions and 6.5 to 7.5% of GDP) was too low: see the first run below.

| # | Test | If it fails |
|---|---|---|
| B1 | Observer save of 1958 or 1960: `cwp_buildup` on the USA above 0.3, army and navy 7 to 8.5% of its GDP (4.5% before the build-up, 9.8% in the first run) | Too low: read the four factors. Too high: lower the +10% and the floors 25%, 16% and 5% |
| B2 | American `principal` 0 or under a tenth of its credit; its GDP not below the last run by more than 3% | Drop `country_military_goods_cost_mult` |
| B3 | USA: armor above 10% of its regular battalions, aircraft above 20 wings; tanks and military aircraft not at the highest price | Lower aircraft +10 |
| B4 | USSR: `cwp_buildup` 0 and no Rearmament; defense at most a point from the last run; no carrier newer than the last run's 1950 | Check the burden estimate, or the trigger |
| B5 | China, once unified: more than 60 regular battalions, not in default | Raise the 0.9M |
| B7 | New one-arm formations: does the AI merge them (as A2)? Up to three a year now | Raise all arms in one formation |
| B6 | Battalions with reserves in 1958: about 6,800 if everything but West Germany stays as in the run below (7,651) and no country overshoots by a state; West Germany under 600, without repeated rises | The ratio of 0 does not stop the AI: lower the 100 reserve levels a state of `law_mass_conscription` for AI countries, a hard limit |

### First run (build 3618f1d19, observer, 1946 to January 1960)

7,651 battalions on 1 January 1958, against 5,469 in run 5a096d598. Both count barracks and conscription centers, and a reserve battalion has no men until it is raised. The two builds differ by far more than this section.

| Country | Regular, reserve before | Regular, reserve now | Cause |
|---|---|---|---|
| West Germany | 143, 99 | 198, 1,126 | Reserves in whole states, one per arm (below) |
| India | 49, 150 | 235, 459 | Budget floor (`cwp_ai_affordable_army_floor`): income tripled from 1952 to 1957; militia law gives three reserves per regular. Not the population floor, which asks for 67 |
| USSR | 448, 450 | 655, 521 | Not the build-up (0). Not settled: a war multiplier or the cash floor of 2.1 times the 1946 army in a war |
| USA | 563, 313 | 694, 381 | Partly the build-up; 620 expected |
| UK | 93, 113 | 220, 114 | Not settled; the same cash floor is possible |

- **Reserves.** The AI signs up the reserves of a whole state at once. Until f9aa88807 all of them were infantry; since then armor and artillery fetch states of their own. West Germany took 242 after its army law of December 1951, and about 900 more in one go when it had few regular battalions (about 45 by their numbering). It already had about five reserves per regular then, while `conscript_battalion_ratio` asks for 1 under its law. The ratio is now 0 while a country at peace, without a militia law, has more than `cwp_army_with_reserves_limit`. That 0 stops the AI is untested, and the ratio it ignored speaks against it; the largest intake went to a formation without reserves, which speaks for it. The limit is no cap: a state brings up to 100 at once. The AI also sheds reserves by itself: West Germany fell to 898 by January 1960.
- **American spending** was 7.1% of GDP in 1950, 9.8% in 1958 and 9.2% in 1960, above the 6 to 8% aimed at, at a `cwp_buildup` of 0.69. A battalion cost twice as much as before, mostly for its tanks, guns and aircraft. Rearmament's price is therefore 0.25 instead of 1: about 8.5% by hand at the same `cwp_buildup`. The cheaper price also lowers the burden estimate, which would let the build-up grow, so its burden limits went from 11 and 15% to 8 and 12%.
- **Arms** in 1958: USA 243 armor, 221 artillery and 72 air battalions of 694. World prices against the base: tanks -30%, military aircraft +54%, artillery +28%, ammunition +23%, small arms +28%; none at its limit.
- **China** stayed at 36 regular battalions: in debt for a third of its limit, with no cash. B5 failed.
