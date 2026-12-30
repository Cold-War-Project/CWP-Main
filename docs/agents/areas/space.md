# The space program

**Untested in game.** One system: Aerospace Works build missions in three assembly halls, a rocket carries them from one launch pad, and what flies needs lift every month. No country is named and no date decides anything: technology, money, lift and a country's own earlier flights do. Prefixes: `cwp_sp_` (engine, missions, window), `cwp_space_` (program, race, events), `cwp_orb_` (selling lift). Event namespace `cwp_space`.

## Where things are

| What | File |
|---|---|
| Tables: 44 missions, 8 places, recipes, building methods | `tools/space/*.tsv` |
| Generator: writes every `cwp_sp_gen_*` file and `gui/cwp_sp_gen_parts.gui` | `python3 tools/space/gen_space.py` (`--check`, `--stage n`) |
| Repeating parts of the window | `tools/space/window.py`, called by the generator |
| Pictures (own drawings, Blender and cairo) | `tools/space/art/`, `gfx/interface/cwp_space/` |
| Engine | `common/scripted_effects/cwp_sp_effects.txt`, triggers and values of the same name |
| Program, rivals, firsts | `cwp_space_effects.txt`, `cwp_space_triggers.txt` |
| Selling lift, political support | `cwp_sp_market_effects.txt`, `_triggers`, `_values` |
| Stories | `events/cwp_space_events*.txt`; `cwp_sp_{rescue,frontier,weapons,asteroid}_*` |
| Window | `gui/cwp_sp_window.gui`, opened by `cwp_ui_slot_space` in the bar of our own screens |

**The help screen** (`gui/cwp_sp_help.gui`, the question mark in the head): [screens.md](screens.md), "The help screen of a window". Its texts name what a Moon landing needs first, the two ways to complete the program and the months after which a station or base is lost, so they change with those rules.

**What the window shows by picture alone.** The icons of what flies stand in rows of four, centered under their place. An arrow between two halls lends the works of one hall to its neighbor, and it points toward the hall that receives them. In the designer the three chosen keys are bright, the others have an alpha of 0.4; the designer shows from the first works on. The money key (spare lift for sale) shows once we have launched a mission of our own into orbit. Without works a card names no months.

**To change a number or a text of a mission, edit the table and run the generator.** Never edit a `cwp_sp_gen_*` file.

## The pieces, one commit each

Leave one out only together with those after it. `--stage n` writes the generated files as they are after piece n; what a later piece would bring is an empty stub.

| Piece | Adds |
|---|---|
| 2 | Works, halls, pad, lift, 20 missions up to Mars, the window, the AI. Replaces the older orbits screen |
| 4 | Six science and utility missions, the stranded crew (`.60`, `.61`), removal of debris |
| 5 | 14 missions: mines on the Moon and in the asteroid belt, the cargo port, giant projects, the Mars colony, tech `space_resource_utilization` |
| 6 | Weapons in orbit, the strike, the Outer Space Treaty (`.62`, `.63`) |
| 7 | An asteroid on course, once at most in a game |
| 8 | Good `advanced_materials`, made in aircraft plants |

## Mission designer (this branch only)

Nine picture buttons in the head of the window: structure, engine, payload, three choices each (`cwp_sp_design_body`, `_engine`, `_payload` = 1 or 3; no variable means standard). A choice counts for every mission that starts after it, and the months on the cards change at once. Missions in the halls keep their numbers. The AI never chooses.

| Part | Less | More |
|---|---|---|
| Structure | light: weight -25%, work +25% | sturdy: weight +35%, odds +10 |
| Engine | proven: odds +5, weight +10% | advanced: weight -25%, odds -10; a routine flight becomes risky (80% before tests, red button, counts as a risky flight) unless the structure is sturdy |
| Payload | small: work -40%, half the bonus | large: work +50%, weight +50%, bonus +50% |

Payload counts only for the 15 missions whose bonus can be scaled (`PAYLOAD` in the generator). `cwp_sp_pay_<key>` remembers the size of a system. Files: `cwp_sp_design_*`, `design_*.dds`, `tools/space/art/design_icons.py`. To take the designer out, revert its commit.

## How a mission is built

1. A card starts it if technology, earlier missions, a hall and a way up are there (`cwp_sp_can_<key>`). `cwp_sp_fill` copies the table's numbers into the hall's variables `cwp_sp_s<S>_<name>`; from then on only these are read. S is 1, 2, 3 for halls, 0 for the pad, 9 while two rockets change places.
2. Each works has three method groups, one per hall. The game switches them to the recipe of the hall's mission, so all works buy its goods. Work a month = capacity (`country_cwp_sp_capacity_add`, by staff and method) / 3 for each hall. An empty hall can help another: that is the crash program. A good that is over a third short halves the hall. If the player switches a method by hand, the hall loses that month.
3. The finished rocket moves to the pad and loads: mass x the place's factor (1 low orbit to 10 asteroid belt), out of free lift.
4. A routine flight leaves by itself. A risky one waits for the red button. Odds = the mission's own, +5 a month of tests (30 at most), +2 for each risky flight before (20), probes 15, docking 5, tracking stations, -10 for a Moon flight that the armed forces run; 5 to 95. The dice roll the number shown (`cwp_sp_odds`).
5. It travels (Moon 1 month, Mars 9, belt 18, outer planets 36). The road to Mars is open 3 months in 26 (`cwp_sp_mars_month`).
6. Failure: the next attempt needs 40% less work. Crews: `cwp_sp_crew_fails`.

**Lift** is a capacity, never stored. Order each month: systems in service from the Earth outward, contracts, the pad, private customers. A system without lift goes dark; crewed ones are lost after 6 months (Mars 12), others after 24.

**Flight heritage.** Work already flown (`cwp_sp_flown`) teaches the next technology at fixed amounts (`HERITAGE` in the generator). This is how constant spending buys the future early: on paper a superpower that spends 10% from 1946 reaches the Moon in the 1950s and flies out of things to buy about 1995.

**Money.** Works and pads are state buildings; their goods and wages are the whole cost. On paper a busy works costs 13,000 a week in 1960 and 20,000 in 2020.

**Debris**: over 40, systems in low orbit need 1 more lift; over 80, one collision a year. 8% falls back each year.

**World limits**: 12 places in geostationary orbit, 3 bases at the lunar pole. They are checked when a mission starts, so two countries that build at once can both get the last place.

## AI

Spends 0.2 to 4.5% of the economy (`cwp_sp_ai_share`) and orders a works or pad level every six months. Mission lists by kind of country in the generator (`LISTS`). A leader of a camp *races* while political support is 60 or more, or after it promised the Moon. It launches at 70 to 80% odds, 15 less when a rival has the same goal, a little earlier under a government that can hide a failure, and after six months of tests at any odds. Over 0.5 scaled debt it starts nothing. Over 0.75, or when it has more than twice the works it wants (a race is over), it closes the works and starts again small, once in five years at most.

## Support, rivals, firsts

- `cwp_space_support` (0 to 100) comes from causes, listed in the program entry's tooltip: rival, being beaten, a close race, the same goal, weapons overhead; war, debt, thaw, dead crews. Counted once a month into a variable. 60: works do 10% more. Two years under 30: event `.14`.
- The rival is estimated twice a year with a random error, half as large with reconnaissance satellites or an intelligence agency.
- Firsts: `cwp_sp_first_<key>` holds the country. The six great goals also go through `cwp_space_reach`.

## For other systems

Triggers `cwp_space_has_reconnaissance`, `cwp_space_has_navigation`, `cwp_space_has_satellites`; from piece 2 `cwp_sp_has_warning`, from 5 `cwp_sp_guards_earth`, from 6 `cwp_sp_sees_tests`, `cwp_sp_has_shield`, `cwp_sp_has_bombardment`, `cwp_sp_has_interceptors` and the value `cwp_sp_shield_percent`. Nuclear strikes read the warning and the shield (`nuclear-forces.md`).

Reactor accidents: replace `cwp_space_land_clean` and `cwp_space_land_dead` in `cwp_space_triggers.txt` as their comment says.

## Running cost

- A country without a program costs one trigger of cheap checks a month.
- Once a month `cwp_sp_find_works` goes through the states of a country with a program and lists those with works (`cwp_sp_works_in`). Everything else goes through that list. Never walk all buildings of a country: the countries with programs have the most.
- **The window asks nothing of the world.** `cwp_sp_see` stores what it shows in variables `cwp_sp_v_*`: when a player opens it, after each click, and then monthly for that player; the variables go by themselves three months after an AI takes over. `SEEN` and `FLAGS` in `tools/space/window.py` name them. A new number in the window goes through `value()` or `flag()` there, never through `ScriptValue` or `IsValid`.
- One works building per country as a rule (levels are added to it), one launch complex, one cargo port: at most three buildings with workers of their own in a few dozen countries.
- The lamp in the sidebar changes monthly and after a click.
- Works on dead land (reactor accidents) do not count, and new ones go elsewhere.

## Tuning, in this order

AI share while racing; `work` of `moon` (15,000) and `orbit` (60); command economy share (4.5%) and `min_months` of `moon` for the Soviet Moon; the thresholds of flight heritage; capacity per level in `buildings.tsv`; goods of the cargo port; lift of the refueled ship. Targets are in `outcome-targets.tsv` (`space_program`, `space_station`, `space_return`, `space_orbits`). On paper someone lands on the Moon before 1980 in 85 to 95% of runs, and the command economy is first in 4% (wanted: 10 to 20%).

## Check in game

1. `error.log`, and a **new campaign**: a save with the old orbits system loses its program.
2. The number of works, their method groups a week after a mission starts, and the goods they buy.
3. `create_building` of the cargo port with `add_ownership`: who owns it, who gets the income. Fallback: `level = 1`.
4. `add_technology_researched` from heritage without its prerequisites.
5. Rockets and fuel that grow in ten slices; the ship on its track; flags at each place; both looks.
6. Tooltips on dead cards and on the pictures that lie over buttons.
7. `market_goods_shortage_ratio` from country scope (`cwp_sp_short_<recipe>`).
8. Does `goods_output_electricity_mult` on a country reach power plants (Solar Power Satellite)?
9. AI over 20 years: works, methods, launches, debt; how many countries have a program, and the time a month takes in 2000.
10. Whether aircraft plants of the AI make advanced materials, and the price.
11. `can_construct_building` on a full launch site; `remove_building` when the AI closes its works.

## Not built

A resolution of the United Nations about the treaty. Warnings to the target of an orbital bombardment. Income for the state from spaceports that private firms own.
