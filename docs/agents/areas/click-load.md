# How much the player has to click

Jack, 26 Dec 2026: clicks per hour must not "hit critical mass" (production method upgrades, new technologies, any recurring task), ideally in line with vanilla; "too much clicking is just as big a flaw as not enough clicking". So vanilla's rate is the target, not zero.

## The check
`python3 .claude/tools/click_load.py --check` counts what each era's technologies ask of a player who keeps up. It fails when a change adds more than `CEILING` in the script, which holds the counts after the lines were compressed (below), or vanilla's rate where the mod is below it. Lower a ceiling when a change brings the count down. Raise one only when the clicks are worth it, and say so. Run it on any branch that touches technologies, production methods, their groups, buildings or units.

## What technologies ask for, per game year

| Era | Technologies | Method switches | New unit and ship types |
|---|---|---|---|
| Vanilla 1836-61 | 1.5 | 3.2 | 0.2 |
| Vanilla 1861-86 | 1.6 | 2.8 | 0.4 |
| Vanilla 1886-1911 | 1.5 | 2.1 | 0.6 |
| Vanilla 1911-36 | 0.9 | 1.0 | 0.4 |
| Mod 1946-49 | 8.2 | 15.8 | 4.0 |
| Mod 1950s | 3.3 | 5.5 | 0.8 |
| Mod 1960s | 3.0 | 7.6 | 1.0 |
| Mod 1970s | 2.4 | 6.6 | 0.4 |
| Mod 1980s | 2.2 | 6.1 | 0.5 |
| Mod 1990s | 2.1 | 4.9 | 0.4 |
| Mod 2000s to 2040s | 1.0 to 2.0 | 1.2 to 3.7 | 0.3 to 0.6 |

One switch is one building type and method group with something new; the building list changes a whole type at once, in about two clicks. The numbers are for a country with every building type. From saves: the USA of 1962 meets 71 to 102 switches in each decade from the 1950s to the 1980s, Egypt 40 to 54.

**Finding:** in 0.3.3 method switches ran at 7.7 to 10.6 a year from 1950 to 1990, about three times vanilla's rate; compressed lines (below) bring that to 5.5 to 7.6. Technologies run at up to twice the rate. The four years to 1949 count every technology of the 1940s, but countries start with some of them, so their real rate is lower. From the 2000s on both are near vanilla, so the late game's clicking comes from building orders ([automatic-building.md](automatic-building.md)).

The answer built for it is "Modernize our plants" in the Automatic Building panel (untested in game): with it on, 4 switches a year are left in the 1950s, 2 in the 1960s and under 1 later.

## Compressed lines
Jack, 26 Dec 2026: cut the steps that land close together in time, first in long groups and where little changes, so that a long line steps every other era or so; side groups with 2 or 3 methods stay. Rule used: in a group of four or more real methods ("none" doesn't count), steps after the 1940s are at least two eras apart, choosing the set that loses the least output over the campaign; of two close steps a landmark of its time stays (high-yield varieties, personal computers). 123 methods in 89 groups went.
- A kept step that also covers a cut one's years took the average of both over those years, in 35 cases, so an industry's output over the campaign stays about level. It comes earlier and stays flat longer. Not averaged: gains under 10%, mine blasting, jumps over 2.75 times (semiconductors excepted), and goods or jobs that only the cut step had. Steps cut before a kept one are not made up for: 10 years of a smaller gain, 20 for military jets and food automation (1940s to 1970s).
- Left whole: nuclear plants, shipyards (1946 yards already build bulk carriers), propulsion, aluminum refining (recycling depends on its steps).
- Technologies that lost their only method give 5% throughput to that industry instead (`tools/tech_tree/tree.csv`): assault rifles, float glass, home media, digital finance, paracetamol, 5G.
- `check_ladders.py` now allows a step of 2.75 times the value added (was 2).
- **Don't rerun the writers in `tools/mining` and `tools/labour_density`** without taking the cut methods out of their tables: they still list the old lines.
- `tools/round_pm.py`, `tools/econ_bench/longterm.py` and some notes in this folder also name cut methods.
- **Adding a method:** put it at least two eras from its neighbours, or replace one.
- **Untested in game.** Check: no error lines at load; a save from before the cut (what plants on a removed method do); prices of semiconductors, missiles, grain and explosives from 1950 to 1990 against a run without it.

## Orders players really gave
A save's `counters` block holds `fully_executed_non_ai_commands`. The engine itself adds 5 a day: observer saves show 5 times the day count, one below. The rest are orders by people. Opening panels and hovering are not in it, and whether one click for many levels counts once is unknown.

| Campaign | Span | Orders a year |
|---|---|---|
| Vanilla, Canada | 1836-72 | 48 |
| Vanilla, Canada | 1872-1914 | 96 |
| Vanilla, Canada | 1914-22 | 186 |
| Vanilla, Canada | 1922-29 | 110 |
| Vanilla, Ethiopia | 1836-63 | 114 |
| Mod, Iberia | 1946-2002 | 48 |

These are single campaigns, by different players. Iberia's low number does not show that the mod asks for less: in 2003 its newest unlocked method was not the main one in 74 groups. A mod campaign with saves from several decades would show how the number changes.

## Not measured yet
Popups a year in vanilla and the mod.
