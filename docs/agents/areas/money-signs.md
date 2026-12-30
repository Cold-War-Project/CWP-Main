# The sign of a country's money

The player's money carries the country's own sign ($, £, ₽, F, DM, ¥ ...) in the top bar, in the texts about the player's
own money, and in the budget window and the Currency tab where the branch has them. Built 24 December 2026, not yet seen
in the game.

The older mod (2023 to 2024) did the same in every window: it replaced `@money!` by the text of a flag variable in
vanilla's windows and texts. The rebuild went back to vanilla's 1.15 windows and texts, so only the pictures survived,
and every country showed the dollar.

- **Table**: `tools/money_signs/signs.json`, sign by sign with its countries. `python3 tools/money_signs/make.py GAME_DIR`
  writes the effect, the text icons, the texts and `gui/topbar.gui` from it; `--draw` also the pictures. Never edit
  those files by hand, and run it again after a game update.
- **State**: the variable `cwp_money_sign` holds `flag:cwp_sign_<key>`. The flag's text is the picture, read with
  `[GetPlayer.MakeScope.Var('cwp_money_sign').GetFlagName]`. A country without a sign of its own shows its ruler's while it
  is a subject in that ruler's market, else the general `@money!`.
- **Approximations**: signs do not change with the date: the Australian dollar came in 1966, the rand in 1961, the cedi in 1965,
  and ₺ and ₹ are signs of the 2010s. A country marked
  `own_money_only` shows the ruler's sign until it leaves the ruler's market.
- **Euro**: the country `EUR` has it, and every country for which `cwp_money_sign_has_euro` is true. It reads
  `cwp_sh_eu_in_currency`, the common currency of the second half.
- **Currency zones**: a new state without a sign of its own that keeps its former ruler's currency
  (`cwp_emp_currency_zone`) shows the former ruler's.
- **Not covered**: prices, wages, GDP and building sums keep `@money!`. They would need about 500 more vanilla texts and
  a copy of about 25 more vanilla windows. The foreign debt texts name other countries' sums and keep it too.
- **Euro**: the country `EUR` has it, and every country for which `cwp_money_sign_has_euro` is true. Where the common
  currency of the second half exists, that trigger's line becomes `cwp_sh_eu_in_currency = yes`.
- **Prices, wages, buildings, companies, trade**: `python3 tools/money_signs/prices.py GAME_DIR`, run after `make.py`,
  writes the other 450 or so vanilla texts and copies of 23 vanilla windows in which only the sign differs, and replaces
  `@money!` in the mod's own texts. It is a commit of its own. After a game update run it again; it names any new window
  that shows money. Merging a branch that adds texts with `@money!`: run it once more.
  `states_panel.gui` and `world_market_panel.gui` have further changes of ours (marked "CWP:"), so the script no longer takes
  them from vanilla; compare those two with vanilla by hand after a game update.
- **Not covered, on purpose**: GDP keeps the general dollar, because its figures are in dollars for every country. Texts that
  mention GDP keep it whole, so the market's balance and a state's tax revenue in two mixed tooltips, and the goods
  dependence texts, still show the dollar; so do the breakdowns of a building's income and poll tax. The
  price tags on the map (`map_markers.gui`) keep it too: there is one per state and the map reads them all the time. So does
  one column of the building list in the map list, a window that is otherwise about GDP.
- **War room look**: the signs look the same in every look. A theme swaps only pictures that a `.gui` file names in plain
  text, and these are text icons.

**Running cost**: one pass over all countries on the first day, then once a month for players' countries and those without
a sign yet; one question a month for the others. The top bar
reads one stored variable more than vanilla's. In a window every visible amount of money reads the same variable once, so
it costs nothing while the window is closed. The outliner is always open: one read for each pinned good, building or company.

**A launch must check**: with the building list, the market and a building open, the frame rate with and without the prices
commit; the sign in the top bar sits where the dollar sat and has its size; the treasury tooltip shows
the picture, not `cwp_sign_usd` or `@cwp_sign_usd!`; a country with a two- or three-letter sign (Finland, Czechoslovakia,
New Zealand) does not push into the number; a colony shows its ruler's sign; in observer mode and while picking a country
`GetPlayer` may be empty: amounts then show no sign, and no error line may repeat. **First of all**: that
`GetFlagName` still returns the flag's text and the game draws the picture in it (it did in 2024). Also the loan buttons and
the tax level tooltip, whose vanilla texts had no function in them.
