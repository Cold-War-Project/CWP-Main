# How much the player has to click

Jack, 26 Dec 2026: clicks per hour must not "hit critical mass" (production method upgrades, new technologies, any recurring task), ideally in line with vanilla; "too much clicking is just as big a flaw as not enough clicking". So vanilla's rate is the target, not zero.

## The check
`python3 .claude/tools/click_load.py --check` counts what each era's technologies ask of a player who keeps up. It fails when a change adds more than `CEILING` in the script, which holds the counts of 0.3.3, or vanilla's rate where the mod is below it. Lower a ceiling when a change brings the count down. Raise one only when the clicks are worth it, and say so. Run it on any branch that touches technologies, production methods, their groups, buildings or units.

## What technologies ask for, per game year

| Era | Technologies | Method switches | New unit and ship types |
|---|---|---|---|
| Vanilla 1836-61 | 1.5 | 3.2 | 0.2 |
| Vanilla 1861-86 | 1.6 | 2.8 | 0.4 |
| Vanilla 1886-1911 | 1.5 | 2.1 | 0.6 |
| Vanilla 1911-36 | 0.9 | 1.0 | 0.4 |
| Mod 1946-49 | 8.2 | 15.8 | 4.0 |
| Mod 1950s | 3.3 | 7.7 | 0.8 |
| Mod 1960s | 3.0 | 8.7 | 1.0 |
| Mod 1970s | 2.4 | 9.0 | 0.4 |
| Mod 1980s | 2.2 | 10.6 | 0.5 |
| Mod 1990s | 2.1 | 5.7 | 0.4 |
| Mod 2000s to 2040s | 1.0 to 2.0 | 1.2 to 3.8 | 0.3 to 0.6 |

One switch is one building type and method group with something new; the building list changes a whole type at once, in about two clicks. The numbers are for a country with every building type. From saves: the USA of 1962 meets 71 to 102 switches in each decade from the 1950s to the 1980s, Egypt 40 to 54.

**Finding:** method switches run at about three times vanilla's rate from 1950 to 1990. Technologies run at up to twice the rate. The four years to 1949 count every technology of the 1940s, but countries start with some of them, so their real rate is lower. From the 2000s on both are near vanilla, so the late game's clicking comes from building orders ([automatic-building.md](automatic-building.md)).

The answer built for it is "Modernize our plants" in the Automatic Building panel (untested in game): it leaves 4 switches a year in the 1950s, 2 in the 1960s and under 1 later.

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
