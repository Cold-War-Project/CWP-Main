# Money: prices, the central bank, banks, exchange rates and gold

Status: built 24 December 2026, replaces the four-stage draft of early December (its spec and flags are gone). Never run in game. Nothing here lands before Jack has seen it. The rules are always on; there is no switch.

The player's whole view is the **Currency tab** of the budget panel. The tab holds no words, only the interest rate and the months left in a run; every picture has a tooltip with exact numbers.

The last row shows the key currency's flag and the flags of all countries whose money is tied to it (global list `cwp_fx_area`), for the key currency country and for those countries only (`cwp_fx_in_key_area`). `cwp_fx_gold_year` refills the list each January in the loop that adds up their economies, and `cwp_fx_start_countries` fills it at the start, so a country that changes its peg shows up or leaves the next January.

Opening the tab calls `cwp_fx_fill_view`: it fills the list if nobody is on it, then stores the country's view afresh, so a save from an older build and a country taken over (or taken up again) show what is true now. The list must come first: `cwp_fx_in_key_area` asks for it. It runs on every machine of a multiplayer game and reads script state only.

## The rules in short

| Part | What happens |
|---|---|
| Interest | A sum of named terms: world base 2%, income level, rank, regime, key currency, membership of the par value system, and the terms below. See [interest-rates.md](interest-rates.md) if your branch has it: no new permanent cut below zero. |
| Prices | Causes give points: printing money 2 or 3, earlier printing up to 2, a war year 1, dear staples 1 or 2, easy money 1 (2 in its second year running), tight money -1. 2 points make inflation moderate, 4 high, 6 (with printing or a revolution) hyper. One step each January. |
| Inflation | Hurts savers, wage earners and interest; wears away 3, 8 or 25% of the home debt a year. In a planned economy it is shortages instead: no debt relief, less throughput. |
| Central bank | Tight (interest +1.5, construction -2.5%), neutral, easy (-1, +2.5%), printing press (10% of revenue). Gold, hard pegs and Fund programmes rule out the last two. |
| Emergencies | A price freeze at high inflation (24 months, once in ten years; two steps back if the government prints or borrows in its last six). A new currency at hyperinflation (needs peace and six months of tight money). |
| Banks | Laws: regulated (start of market economies), liberalized (`consumer_credit`), state banking (start of planned economies). A central bank policy stands for six months. Liberalized banks gain fragility from easy money and from more than five calm years; at 3 a shock breaks them (a run, nine months of tight money, a crisis in a great power; not a default at home, which costs what it does in vanilla), at 5 they break alone. Calm years alone stop at 4. Regulated and state banks have no crises. |
| Exchange rates | A parity or managed float drifts by the difference in inflation (0, 3, 8, 20 a year). At 40% too dear, or 25% while borrowing, a run begins: 12 months to devalue, defend or float. A devaluation may shake others with the same anchor. |
| Gold | The key currency's cover, 0 to 100. War, inflation, debt and the growth of the economies pegged to it wear it down. Under 50 the government may close the gold window; under 25 a run gives it 24 months. That ends the par value system. |

A subject inside its overlord's market uses the overlord's money and has no controls.

## Files

| What | Where |
|---|---|
| Regimes, key currency, anchors, start rule | `common/scripted_effects/cwp_fx_effects.txt`, `common/laws/cwp_monetary_regime.txt` |
| Inflation, central bank, pulses, AI, `cwp_fx_sync` (every lasting modifier) | `common/scripted_effects/cwp_fx_money_effects.txt` |
| Banks | `common/scripted_effects/cwp_fx_bank_effects.txt`, `common/laws/cwp_banking.txt` |
| Runs, devaluation, defense | `common/scripted_effects/cwp_fx_rate_effects.txt` |
| Gold | `common/scripted_effects/cwp_fx_gold_effects.txt` |
| Numbers | `common/script_values/cwp_fx_values.txt`, `common/static_modifiers/cwp_fx_modifiers.txt`; what the tab reads: `cwp_fx_gui_values.txt`, stored by `cwp_fx_store_view` |
| Tab | `tools/currency_desk/make_tab.py` writes `gui/cwp_fx_currency_tab.gui`; `draw.py` draws the pictures in `gfx/interface/cwp_currency_desk/`; `preview.py` shows the tab without the game |
| Its place in the budget panel | `gui/budget_panel.gui`, written by `.claude/tools/make_budget_tab_override.py`, which adds 13 lines to the vanilla file and puts the country's sign ([money-signs.md](money-signs.md)) in place of `@money!`: run it again after a game update |

Other content may read `cwp_fx_high_inflation` and `cwp_fx_hyperinflation`, `cwp_fx_in_banking_crisis`, `cwp_fx_in_run`. Do not write `cwp_fx_` variables from elsewhere.

`draw.py --look war_room` draws the same pictures in gunmetal for the war room skin. The 53 that differ are in `gfx/skins/cwp_war_room/cwp_currency_desk/`; without the war room theme they do nothing. The tab names no skin path. A skin picture whose original is missing logs an error, so a picture that leaves `gfx/interface/cwp_currency_desk/` leaves the skin folder too.

## Running cost

- **Each month** a country takes a step only if something can move there (`cwp_fx_month_matters`: at war, a policy other than neutral, a run, a freeze, a bank crisis, a currency 20% too dear, hyperinflation, the key currency, a player). The question itself is a handful of `has_variable`.
- **Twice a year** every country looks for what changed without its own doing: its overlord's money, its anchor's policy, a law that script enacted, a planned economy adopted or given up, the Fund joined or left. So these may show in its modifiers up to six months late.
- **Modifiers** change only when `cwp_fx_state_code` changes. Anything that a lasting modifier depends on must be part of that number. `cwp_fx_resync` (January) goes through all of them. The four weekly sums that follow the revenue are priced each month, only for the countries that have one.
- **The tab** reads variables `cwp_fx_v_*`, written for a player's country by `cwp_fx_store_view` at each `cwp_fx_sync`. Opening the tab writes them again. Only the buttons ask their own questions.

## Not certain until a launch

1. The fourth tab of the budget panel opens (`InformationPanel.SelectTab('cwp_currency')`, a tab name vanilla never uses), and `open_panel = budget|cwp_currency` opens it from an alert.
2. A stored value inside `EqualTo_CFixedPoint` with a negative literal (`'(CFixedPoint)-1'`).
3. The anchor's flag: `GetPlayer.MakeScope.Var('cwp_fx_anchor').GetCountry` as a datacontext. If it stays empty, show the anchor's currency sign.
4. `market = { mg:grain = { market_goods_pricier >= 0.25 } }` from country scope.
5. `principal` as a script value, and `add_treasury` lowering the debt of a country that owes money.
6. `on_activate` of a law when script enacts it; the monthly step repairs it if not.
7. `confirm_title` and `confirm_text` open a confirmation window.
8. Tooltips on the clear areas over the dial: upper half, lower half and coin each show their own.
9. The start: laws on day one, key currency and money by 1 February 1946.
10. The tab reads `GetPlayer.MakeScope.Var('cwp_fx_v_inf').GetValue` as a fixed point number.

## Numbers to watch in an observer run

- Countries at high inflation: about 5 to 15 at any time, more in 1946-50 and 1973-85. Hyperinflation: a handful of countries in a century, after lost wars and civil wars.
- Devaluations: a wave between 1948 and 1952 among the war-damaged pegs, then a few a year.
- The gold window: closes in most runs between 1960 and 1985, later or never if the key currency country keeps the peace. Never by date.
- Banking crises: hardly any before liberalized banking spreads; afterwards one for each liberalized country every 10 to 20 years.

## Foreign debts

The last commit joins this with `feat/foreign-debt` (foreign-debt.md); without that branch it is left out.

- A currency that falls from 10% too dear or more raises everything owed abroad by a tenth (`cwp_fx_debt_effects.txt`). The lender receives
  the higher sum too; the game has one money, so this is the nearest thing to a debt in dollars.
- Foreign bank loans need Liberalized Banking in the lender's country. In 1946 no major lender has it, so they start when a
  government frees its banks.
- Unpaid foreign bank loans add a point of fragility each January. The Fund also lends in a run or a banking crisis.
- The price freeze of the debt crisis entry and the one in the tab are one act; the tab hides its button while the entry's
  freeze runs. The entry's hyperinflation ending sets inflation to its highest step.
- The tab shows no list of lenders: `je_cwp_foreign_debt` already has it.
