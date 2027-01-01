# How much the player has to click

Jack, 26 Dec 2026: clicks per hour must not "hit critical mass" (production method upgrades, new technologies, any recurring task), ideally in line with vanilla; "too much clicking is just as big a flaw as not enough clicking". So vanilla's rate is the target, not zero.

## The check
`python3 .claude/tools/click_load.py --check` counts what each era's technologies ask of a player who keeps up. It fails when a change adds more than `CEILING` in the script, which holds the counts after the long lines were compressed (below), or vanilla's rate where the mod is below it. Lower a ceiling when a change brings the count down. Raise one only when the clicks are worth it, and say so. Run it on any branch that touches technologies, production methods, their groups, buildings or units.

## What technologies ask for, per game year

| Era | Technologies | Method switches | New unit and ship types |
|---|---|---|---|
| Vanilla 1836-61 | 1.5 | 3.2 | 0.2 |
| Vanilla 1861-86 | 1.6 | 2.8 | 0.4 |
| Vanilla 1886-1911 | 1.5 | 2.1 | 0.6 |
| Vanilla 1911-36 | 0.9 | 1.0 | 0.4 |
| Mod 1946-49 | 8.2 | 16.8 | 4.5 |
| Mod 1950s | 3.5 | 6.5 | 0.9 |
| Mod 1960s | 3.2 | 8.2 | 1.0 |
| Mod 1970s | 2.5 | 6.9 | 0.4 |
| Mod 1980s | 2.3 | 6.6 | 0.5 |
| Mod 1990s | 2.1 | 4.9 | 0.4 |
| Mod 2000s to 2040s | 1.5 to 2.0 | 1.7 to 4.3 | 0.3 to 0.6 |

One switch is one building type and method group with something new; the building list changes a whole type at once, in about two clicks. The numbers are for a country with every building type. From saves: the USA of 1962 meets 71 to 102 switches in each decade from the 1950s to the 1980s, Egypt 40 to 54.

**Finding:** method switches ran at 8.7 to 11.1 a year from 1950 to 1990 in this build, about three times vanilla's rate; compressed lines (below) bring that to 6.5 to 8.2. Technologies run at up to twice the rate. The four years to 1949 count every technology of the 1940s, but countries start with some of them, so their real rate is lower. From the 2000s on both are near vanilla, so the late game's clicking comes from building orders ([automatic-building.md](automatic-building.md)).

The answer built for it is "Modernize our plants" in the Automatic Building panel (untested in game): with it on, it leaves 4 switches a year in the 1950s, 2 in the 1960s and under 1 later.

## Compressed lines
Jack, 26 Dec 2026: cut the steps that land close together in time, first in long groups and where little changes, so that a long line steps every other era or so; side groups with 2 or 3 methods stay. Rule used: in a group of four or more real methods ("none" doesn't count), steps after the 1940s are at least two eras apart, choosing the set that loses the least output over the campaign. Carried out on the major update's own files on 1 January 2027: 127 methods in 91 groups went.

- A kept step that also covers a cut one's years took the average of both over those years (goods and jobs), in 35 cases, so an industry's output over the campaign stays about level. It comes earlier and stays flat longer. Steps cut before a kept one are not made up for.
- Left whole: nuclear plants, shipyards, propulsion, aluminum refining, power plants, the airliners (two are world firsts), and the lines of features whose script reads the methods (air bases, intelligence, space).
- Technologies that lost their only method give 5% throughput to that industry instead (`tools/tech_tree/tree.csv`, and `cwp_mining_technologies.txt`): assault rifles, solid-state electronics, float glass, carbon fibers, home media, deep mining, digital finance, driverless haulage, shale gas, 5G, AI agents.
- `check_ladders.py` allows a step of 2.75 times the value added (was 2).
- **Don't rerun the writers in `tools/mining` and `tools/labour_density`** without taking the cut methods out of their tables: they still list the old lines.
- **Adding a method:** put it at least two eras from its neighbours, or replace one.
- **Untested in game.** Check: no error lines at load; prices of semiconductors, missiles, grain and explosives from 1950 to 1990 against a run without it.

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
