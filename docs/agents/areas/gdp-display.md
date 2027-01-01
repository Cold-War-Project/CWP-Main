# GDP in real-life dollars

Every GDP on screen is shown a thousand times larger than the number in the game: the USA starts 1946 at about 990B instead of 990M and passes 1T within two months (played 25 Dec 2026; real 1946 GDP in 1990 dollars was about 1.3T). Its GDP per head reads about 7,000 instead of 7. The game's GDP times a thousand is close to real GDP in 1990 dollars for the USA (within about a third in most years) and 10 to 40 percent short for the world. Nothing in the simulation changes, so saves, the AI and script thresholds are untouched.

**Script is written in game numbers, text in dollars.** `gdp >= 5000000` in a trigger is "a GDP of 5B" in the text beside it.

## How it is made

`python3 tools/gdp_display/make.py <game dir>` writes everything; `--check` tells whether a run would change a file. Never edit its output by hand. Run it again after a game update, after `gui/topbar.gui` or another of its interface files was rewritten by another script, and after merging a branch that shows GDP. If the branch with the currency signs is merged, take its `gui/topbar.gui` and then run this script, which adds the GDP change to it. It stops when it meets a GDP function, a GDP script value or a typed amount beside GDP that it doesn't know. A script value or variable without "gdp" in its name passes unseen: look for those by hand. The lists at its top say which are amounts and which are shares, and hold the amounts typed into our own texts.

| Output | Holds |
|---|---|
| `gui/topbar.gui`, `map_list_panel.gui`, `power_bloc_panel.gui`, `strategic_region_panel.gui`, `market_states_panel.gui`, `politics_panel_types.gui` (the GDP graph) | Same-name overwrites of the vanilla files; only the lines that show GDP differ, and in `map_list_panel.gui` one `CWP-BEGIN` block ([window-speed.md](window-speed.md)), so after a game patch take that file from vanilla by hand first |
| `localization/english/replace/interface/cwp_gdp_dollars_l_english.yml` | Vanilla texts that call a data function |
| `localization/english/replace/interface/cwp_gdp_dollars_engine_l_english.yml` | Vanilla texts the engine fills in (rankings, breakdowns, trigger tooltips): `$VAL$` is turned back into a number with `'(CFixedPoint)$VAL\|q$'` |
| Our own texts | Changed where they stand (the Cold War entry, ideology drift) |

The number is divided by a billion with a hand-written T from a trillion up, and multiplied by a thousand below that. The engine's format has no letter above B, and its numbers end at about 92 trillion.

The bar text of journal entries is shared by all entries, so the three objectives whose bar counts GDP are picked by key (`JE_BARS`). The two bar texts stand in `localization/english/replace/cwp_fewer_words_l_english.yml` (without the word "Progress"), and the script leaves keys alone that another file of the mod defines, so a new entry must be added there by hand too. A new entry with GDP in its bar goes on that list.

## Not scaled

- Treasury, debt, budget, prices, wages, loans and quotas stay in game money. A quota of "1% of GDP" therefore looks a thousand times too small beside GDP. The GDP concept tooltip says so in one line.
- One exception the other way: the consumption dependence tooltip compares a sum of goods with weekly GDP, so that sum and its goods are scaled too.
- Vanilla texts of Victorian content that is switched off (`UNUSED` in the script).

## What a launch must check (nothing here has run in game)

1. Numbers print as 1.34T, 912.34B, 5.00M: `Select_CFixedPoint`, `AddTextIf` with a plain letter, and `2*` on large numbers.
2. The engine-filled texts show a number and not 0 or an error: a GDP ranking, the power bloc's GDP list, a trigger with a GDP threshold. If they fail, revert the commit that adds the `_engine_` file and empty `ENGINE` and `ENGINE_FAMILIES`.
3. The bar text of an ordinary journal entry is unchanged, and an objective such as Postwar Reconstruction shows dollars.
4. The numbers fit: top bar, the country list (80 pixels) and the state lists.
