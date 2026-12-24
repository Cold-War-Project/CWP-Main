# Area notes: election promises, "Election Promises" (`cwp_ep_`)

Sprint 2, piece 10b. Design: project files `sprint-2/democracies/judged.md`. **Untested in game.**

In every free campaign the strongest group in government makes one promise. The next campaign opens with the verdict. Players get a popup and a standing entry (`je_cwp_ep_mandate`, no bar; the status line is the promise and its live value); AI countries run the same effects hidden. Pattern: a standing record read from game values, model `je-design-patterns.md` pattern 1.

## A term, in order

1. `on_election_campaign_start`: a promise that never came into force lapses; a promise in force goes on trial (`cwp_ep_on_trial`): from now to the verdict, dropping the group from the cabinet does not void it; `cwp_ep.10` follows in 15 days (the engine rolls a random momentum on day one). `cwp_ep_due` makes two campaign starts close together give one verdict.
2. `cwp_ep.10` (hidden): verdict on `cwp_ep_live`, then the choice. Player: `cwp_ep.1`, up to three promises drawn by weight, or nothing. AI, or a player with the toggle on: one draw, 10% nothing.
3. The choice is `cwp_ep_pledge`. `on_election_campaign_end` starts a 7-month wait and the 36-month timer for `cwp_ep.2`.
4. First `on_government_reformed`, or the end of the wait: `cwp_ep_live` if the group governs (targets stored), otherwise it lapses.
5. Monthly (`cwp_ep_monthly`, only countries with `cwp_ep_on`): the 6 months after the group left (below); tax and default checks while it governs; `cwp_ep.2` if due; the entry is added for a human without one.

The group leaves the government: `cwp_ep_left` and a 6-month timer. A return in time restores the promise, a campaign that opens in time still judges the group (by its measure on that day, also in opposition), otherwise the promise lapses.

Lapse reasons (`cwp_ep_last_why`): 1 left the government 6 months ago, 2 did not enter it, 3 free vote ended (never shown: the last verdict goes with it), 4 new campaign before office, 5 snap election within 12 months of taking office with the promise not kept (a tax rise still counts as broken).

Human to AI and back: all state sits in country variables, so the promise survives. The entry closes for an AI (hidden outcome) and returns within a month for a human. After a revolution the stored group fails the `owner` check and the promise lapses. Emergency rule (`cwp_tmpl_er_active` without `cwp_tmpl_er_lifted`; the first stays set until the vote after lifting) or a single-party law ends the entry and wipes the last verdict; the next free campaign brings it back.

A verdict or lapse shows in one campaign only: `cwp_ep_last_new` marks it until that campaign has read it. A campaign with no live promise, no refusal and no new result forgets the older one.

## Promises

| No. | Promise | Offered | Kept | Half |
|---|---|---|---|---|
| 1 | Work for all | 3+ incorporated states at 10% unemployment | half as many, rounded down | three quarters, rounded down |
| 2 | Standard of living | always | average +1 | +0.5 |
| 3 | No new taxes | tax level below very high, and `scaled_debt` 0.25+ or `net_total_income` below 0 | never above the level at the choice (monthly, and on verdict day) | no |
| 4 | Peace | at war | at peace | no |
| 5 | Balance the books | `scaled_debt` 0.4+ | 0.1 lower, no default | 0.05 lower |
| 6, 7, 8 | Health, schools, social security | institution exists, below its maximum; one of the three at a time | one level above the level at the choice | no |
| 9 | Our law | the group's most wanted law it can start; not during a government petition | in force (or a variant) | under vote in its last phase, Voting (`enactment_phase` 2; it counts from 0) |
| 10 | Food and fuel | grain, groceries, meat, refined fuel 25% over base on average | under 10% | half way to 10% |

A group never gets the promise it made last time (`cwp_ep_ig_last` on the group). Targets for 1, 2, 5, 10 count from the day the promise comes into force, not from the campaign; the option texts say so.

## Verdict

| Result | Party momentum | Group leader's popularity, 24 months | Ledger `ep_mandate` | Target, % of cases |
|---|---|---|---|---|
| Kept | +0.2 (no new taxes: +0.1, it asks for no action) | +5 | `kept` | 35-50 |
| Half kept | 0 | 0 | `partly` | 10-25 |
| Broken | -0.3 | -10 | `broken` | 20-35 |
| Broken twice running, same group | -0.5 | -10 | `broken` | |
| Broken after leveling (`cwp_ep.2`) | -0.1 | 0 (it paid -5 then) | `broken` | |
| Nothing promised | -0.1 at once | 0 | `dodged` | 5-15 |
| Lapsed | 0 | 0 | `lapsed` | 10-25 |

The leader is the head of the group that promised, not the ruler: a crown must not pay for its cabinet. A leader's popularity also moves party momentum in the engine.

`cwp_ep.2` (player, once a term, 36 months after the vote, only off track, respects `cwp_dem_quiet`): rescue, level with the voters, or say nothing. Rescues last 12 months and cost `cwp_cost_m`: public works (construction +15%), allowances (living standard +0.5), service recruitment (institution growth +150%: a level takes 143 days instead of 357, and the warning leaves at most 6.5 months; the player must order the expansion), subsidies (agriculture +10%, light industry +5%), +15% on the promised bill while it is under vote, a tax refund that restores the promise once the rate is back down. The debt rescue saves `cwp_ep_economy_saving` (20% of weekly revenue) at bureaucracy -15% and living standard -0.5. Estimate: the credit limit is at least half of GDP, so with revenue at 20% of GDP a year 1 point of debt is about 1.3 weeks of revenue; 5% would move 1 point in 6 months, 20% moves 4 to 5 (less with large building reserves). If `cwp_dem_quiet` delays the warning, less time is left. Peace has no rescue.

## Text

`cwp_ep_custom_loc.txt` builds the verdict from phrase, measured result, judgment (by promise and result) and consequence. Texts read `GetPlayer`, because toasts have no root; only the player sees them.

## A launch must check

- No error.log lines naming `cwp_ep`; above all `market_goods_pricier` read as a value (`cwp_ep_val_prices`), `Var(...).GetInterestGroup` and `GetLaw`, and nested `GetCustom` in toasts.
- `on_government_reformed` fires for the first cabinet after a vote, and the momentum shows on the party in the election panel.
- `enactment_phase` 2 is the last phase in the law panel, and the text shows its local name (`enactment_phase_2`: Voting in most democracies).
- `investment` of an institution rises when the level is finished, not when it is ordered.
- Drop the promising group in the 15 days after campaign start: the verdict still comes. Drop it earlier: the status line says it left.
- Screens: `cwp_ep.1` (longest: a broken promise plus three options), `cwp_ep.2`, the entry, its outliner line, the three toasts.
- Console handles: `event cwp_ep.90` runs the campaign day at once (verdict, then choice; momentum moves only in a real campaign), `.91` puts the promise into force, `.92` opens the warning.
- AAR: shares per ending against the table. Levers: weights in `cwp_ep_draw`, the 10/90 in `cwp_ep_choose_hidden`, the thresholds.
