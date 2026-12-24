# The space race

Branch `claude/project-thread-r9je0s` (Dec 2026). **Untested in game.** A race a country can lead, lose, quit or skip. No country is named, no date decides anything: goals are gated by technology, the lift of a real building and the country's own earlier flights. Prefix `cwp_space_`, event namespace `cwp_space`.

## Parts

One commit each, stacked: leaving a part out means leaving out the later ones.

| Part | Adds |
|---|---|
| 1 First into orbit | Techs `intercontinental_missiles`, `space_launch_vehicles`; `building_space_launch_complex`; program and board journal entries; review event; estimate of the rival; AI |
| 2 Crews and the Moon | Techs `crewed_spaceflight`, `heavy_lift_rockets`; crewed and Moon goals, commitment, crew loss, bureaus, probe, doubts |
| 3 Allies and spy satellites | Pact `cwp_launch_services`, treaty article `cwp_tracking_station`, reconnaissance and navigation modifiers; trigger `cwp_space_has_reconnaissance` for other content |
| 4 Stations | Tech `orbital_stations`; station goal, `je_cwp_space_station`, guest crews, joint mission |
| 5 Reusable and private launch | Reusable method (replaces the placeholder +5% on `reusable_launch_vehicles`), `building_commercial_spaceport` |
| 6 Return to the Moon | Techs `orbital_refueling`, `nuclear_thermal_propulsion`; base and Mars goals, `je_cwp_space_return`, debris, anti-satellite test, falling satellite |
| 7 Lift and orbits | Lift capacity, six satellite systems in five orbits, the orbits window |
| 8 Selling lift | World launch market, treaty article `cwp_lift_contract`, navigation customers |
| 9 The race runs on | Political support, base and Mars without a pause of decades, lunar propellant, Mars base, event `.50` |
| 10 Commercial space | Spaceport lift, satellite internet, orbital manufacturing, event `.51` (who launches for the state) |

## How it works

- **Program** (`je_cwp_space_program`): opened by a decision (player) or `cwp_space_ai_yearly`. Costs 2% of weekly revenue (`cwp_space_program_cost`, renewed monthly), 5% as a national priority; floors 30K and 75K.
- **Site**: event `.1` offers a coastal, an interior and an industrial state. The site modifier raises `state_building_space_launch_complex_max_level_add` by 10; the state variable `cwp_space_site_var` is the build gate. Hidden event `.9` starts the first level a day later, once the cap has risen.
- **Readiness** (`cwp_space_readiness`, 0-100) grows by `cwp_space_gain` a month while `cwp_space_goal_running`: 3.0 satellite, 2.4 crew, 1.2 Moon, 2.0 station, 1.2 base, 0.8 Mars; multiplied by the share of its lift the goal receives, and nothing under half.
- **Odds** (`cwp_space_odds`) = readiness - 15 + 2 per flight (max 20) - difficulty (0, 5, 15, 5, 10, 25), 5 to 95. Event `.4` stores them in `cwp_space_shown_odds` and `cwp_space_launch` rolls that number.
- **AI**: founds only with an orbital rocket known (camp leaders from `guided_missiles`) and if 30K a week is at most 5% of revenue; eight idle years end a program (`cwp_space_stalled`). Its launcher is held monthly by `cwp_space_ai_pick_method`; `ai_value` of heavy lift lies between the two launchers so that the engine should keep whichever runs (unproven: watch for monthly flips and occupancy under 0.5).
- **Lost site**: the program closes; a new one starts with a satellite again (`cwp_space_needs_first_flight`).
- **Contaminated land** (joint with `areas/reactor-accidents.md` on its own branch): sites and spaceports ask `cwp_space_land_clean`, the loss of the site asks `cwp_space_land_dead`. Here both are constants; a build with the reactor accidents replaces the two lines as their comment says. A ruined site is given up monthly when no program runs, and by the program's closing otherwise. Satellite systems need no land of their own: without the site there is no lift and they go dark.
- **Failure**: readiness -30, pads closed three months; 30% of failures on goals 2 and 3 kill the crew.
- **Firsts**: globals `cwp_space_first_<orbit|crew|moon|station|base|mars>` hold the country. `cwp_space_reach` rewards the first and calls `cwp_space_is_beaten` for camp leaders on bad terms with the winner and for anyone on the same goal.
- **Capabilities** last only while the complex is staffed (`cwp_space_check_capabilities`, monthly, countries that reached orbit). From part 7 `cwp_space_has_reconnaissance` and navigation need the satellite system from the orbits window, about a year after the first satellite.
- **Estimate** of the main rival: every six months, with a random error that intelligence laws and satellites halve and an interior launch site widens.

## Lift and orbits

All from one table (generator), so script, window and text agree: `cwp_orbit_*.txt`, `gui/cwp_orbits_window.gui`, prefix `cwp_orb_`.

- **Lift** (`cwp_orb_lift`, recounted by `cwp_orb_monthly`) is a capacity, not a stockpile. A level of the complex: converted missile 1, civilian launcher 2, heavy 5, reusable 10; under half staff none, goods shortage half.
- **Order each month**: systems at work, station, base; sales; `recon` in preparation (or a Moon program would hold it up for years); the goal; other preparation. What does not fit waits. An unserved system goes dark (bonus off) and is lost after 24 months.
- **Goals need**: satellite 1, crew 4, Moon 20, station 6, base 25, Mars 40; Moon, base and Mars also a heavy or reusable rocket. `orbital_refueling` takes 10 off base and Mars.
- **Upkeep**: station 3, base 10, a month.
- **Systems** (`cwp_orb_can_<key>`, preparation lift / upkeep, months): `recon` 2/1 12, `weather` 2/1 12, `telecom` 6/2 24, `warning` 6/2 24 (nuclear powers), `nav` 10/3 36, `broadcast` 6/2 24. Two at most in preparation, 1% of revenue a week each, 15K at least. No dice.
- **Orbits**: low is crowded (debris over 40 costs 1 more), geostationary has 12 places in the world, counted from the global lists `cwp_orb_fly_<key>` (rebuilt yearly) and rechecked at completion.
- **AI** (`cwp_orb_ai`, every six months): the first system that fits free lift, a quarter of the time the second; builds levels, up to 3, 6 or 10 by rank, until the next system it could start fits, at low debt and with a staffed complex. It keeps heavy rockets while civilian ones could not carry what it holds (`cwp_orb_civilian_spare`).
- **Selling**: spare lift is pledged to the world market for a year (stance `cwp_stance_orb_market`); price per lift a week `cwp_orb_market_price` = 3,000 x countries that want satellites / lift on offer, 500 to 6,000, set yearly. Command economies need reusable rockets. The treaty article supplies a fixed amount; the price is a money transfer in the same treaty; a customer needs no rocket, and stops paying after three months without delivery. A supplier signs one contract a month; to raise an amount, end the contract and sign a new one. Each customer adds 1% influence (5 at most) while `nav` runs.
- **Support** (`cwp_space_support`, 0-100, causes `cwp_space_cause_*` with their weights in the tooltip): at 60 readiness grows 25% faster, research 5% faster, the AI goes for the base and Mars, and the board names the two racers. Two years under 30 bring the doubts event to a Moon program.
- **No pause of decades**: `nuclear_thermal_propulsion` is era 6 (reactor rocket engines ran on test stands in the 1960s), the base needs `orbital_stations`, Mars either nuclear engines or refueling. A second landing by a rival asks the first country what comes next (`.50`).
- `ice` 10/3 36 on the Moon (supplied base; 10 lift off base and Mars goals and off the Mars base), `marsbase` 40/20 60 (own landing).
- Paper targets, AI only: base before 1990 in 20% of runs, Mars landing before 2000 in 7%, Mars base before 2010 in 5%.
- **Commercial**: a spaceport level gives 2 lift, 20 at most; 4 and 60 for a state that buys its launches (`.51`), which pays half to prepare systems and whose own complex gives half. `factory` 15/5 36 (supplied station), `netsat` 30/10 36 (debris 1 a year, against 8% yearly decay: about four such countries crowd the low orbit; replaces the infrastructure bonus on its technology).

## Patterns

Program: build it, then a decision under uncertainty (patterns 5 and 3); one bar, because readiness has no game value; its right end names the goal (`cwp_space_goal_line`), the numbers are in its tooltip. Board: contextless race (10). Station: checklist (1). Return: competing lists (2).

## Tuning

Paper model, 700 runs on the measured `guided_missiles` dates of 14 observer runs: Soviet-type leader first in orbit 66%, first crew 67%; American-type landing by 1970 48%; first landing Soviet-type 29% (too high, research suggests 5-12%). Levers: `cwp_space_ai_threshold`, `cwp_space_gain`, the odds in event `.10` and `cwp_space_ai_yearly`, bureau split (`.13`).
Not in the model: how long the new techs take, and whether both camp leaders make enough aluminum, engines, electronics, refined fuel and computers.

## Check in game

1. `error.log`; the building's level cap and `can_build_government` gate; `start_building_construction` from script on the site.
2. `occupancy` and `building_has_goods_shortage` on a building with no output.
3. The JE panel, readiness bar tooltip, status line, review event (all text on screen), building panel, board map colors, pact and treaty article in the diplomacy panel.
4. AI: do the camp leaders found a program, build levels, keep the method, launch?
5. `state_building_..._max_level_add` cannot be lowered below built levels by anything here; if the site changes hands the program closes (hidden ending) and the building stays.
6. Prices of aluminum, engines and electronics once two level-5 complexes run.

7. A country with only a level under construction: does the AI queue a second one? Does the launch complex appear in the construction queue a day after the site is chosen (`cwp_space.9`)? In the launch of 24 Dec 2026 the cap still read 0 in the effect that added the site modifier, and the building didn't start.
8. AI aims for the Moon: does the complex stay on heavy lift from month to month?

9. **The orbits window** (screenshots of all five orbits, the lift bar with every color, a disabled Prepare button's tooltip): the drawing and icons load, nothing overflows, flags show, the window closes when a panel of the game opens, the round button at { 2 908 } is free on small screens.
10. The tooltips of the window's buttons show the effect and, on a disabled button, the missing conditions. They use `ExecuteTooltip`, as vanilla does; `BuildTooltip` showed nothing in the launch of 24 Dec 2026. The missing conditions are text in the effect (`cwp_orb_say_missing`), so a new condition needs a line there too.
11. Lift adds up: bar parts plus free equal the total; a system goes dark when levels are lost and returns.
12. The lift contract: quantity field, AI acceptance, the buyer's lift next month, the money transfer beside it. The market's weekly income and the yearly price.
13. Does support move between hot and cool in an observer run? How many countries stand at 60, and when is the first base and Mars landing?
14. Spaceport levels and the lift they add; whether `netsat` makes debris run away.
Fallback if the window fails: one scripted button per system in the program's journal entry, calling the same `cwp_orb_start`.

## Not built

Tracking stations have no camp condition once the treaty runs. Launch site rent after independence, rescue of a stranded crew, cost sharing in joint programs. The pact `cwp_launch_services` costs the supplier no lift; it passes on only what the supplier's own satellites do. No company owns the spaceport yet. Icons are borrowed (military research facility, telecommunications, satellite method icon), most techs use the placeholder.
