# Area notes: Industrial Relations (`cwp_ir_`)

Sprint 2, piece 10c-1. Design: project files `sprint-2/democracies/judged.md`. **Untested in game.**

One journal entry, `je_cwp_ir_relations`, for any rich democracy with free unions. Pattern 2 (competing checklists), no bar and no buttons. Twist: the two sides' strength is a number with its reasons, so the player reads the next wage round months ahead and moves it through laws, jobs, prices and the cabinet.

## Mechanic

- **Opens** with a free vote (no single-party state, no `cwp_tmpl_er_active`), legal unions (not combination acts or corporatized unions), top 50 GDP per capita, Organized Labor clout 15%, no command economy. AI countries get it too and answer the events by weight.
- **Wage round** after 12 months, then every 30. The clock stands still during a strike and while `je_cwp_new_left` is open.
- **Labor's hand:** clout; +5 in government; +5 unemployment below 3%; +5 groceries or clothes 25% over base; +5 worker protections; +5 for 24 months after a social contract lapses.
- **Employers' hand:** Business Interests plus Petty Bourgeoisie clout; +5 if either governs; +5 / +10 at 5% / 10% unemployment; +10 anti-strike laws; +5 statutory pay policy.
- **Unemployment** is `cwp_ir_unemployment`: the average over the people of the incorporated states. Counting states favored employers in big countries (the USA had three states at 10% and 0.2% nationally).
- **Result:** within 5, agreement (legitimacy +2); labor ahead, wages rise; employers ahead, wages held.
- **Strike** instead, if an industry can stage one (`cwp_ir_can_strike`, same tests as the strike itself), when labor leads by the bar (15; +10 social partnership law; +10 incomes policy; +5 public health insurance with social security 4), or its approval is -5 or lower, or it has 2 of 3 grievances (approval below 0, living standards below expectations, out of government; 3 needed with the partnership law or an incomes policy).
- **A strike** hits an industry the country has, in up to three of its largest states that reach the level, for 6 months: coal (5 levels in a state), iron where there is no such coal, rail (3), power, steel, cars (2 each). Output -50% there, -25% under an incomes policy. State variable `cwp_ir_struck` colors the map.
- `cwp_ir.1`: settle (`cwp_cost_m`, 24 months, counts as lost), hold out (odds 50 minus twice the gap, 15 to 85), court of inquiry (`cwp_cost_s` 12 months; ends in 3 months, neither won nor lost, but wages rise for the round; once in 60).
- `cwp_ir.2`, the three-day week: coal or electricity 25% over base during a coal or power strike, once in 10 years, throughput -5% until the strike ends. It waits until `cwp_ir.1` is answered (`cwp_ir_unanswered`). Ration (+10 odds), "who governs?" (`call_election`), or give in.
- The verdict on "who governs?" is hidden `cwp_ir.20` after 7 months. It judges only if a campaign ended since (`cwp_ir_vote_held`, set in `cwp_ir_on_actions.txt`) and the vote is still free; otherwise it only clears its variables.
- An option picked after its strike ended does nothing: the effects sit inside `has_variable = cwp_ir_strike`. Only the grievance of "hold out" always applies.
- `cwp_ir.3`, the social contract: offered when labor governs at approval 5, a round is due within 6 months, asked once in 60 months. It lasts 36 months, costs `cwp_cost_s` a week and 2 approval, so partnership needs only approval 0. Labor leaving the government or `cwp_usa_sf_price_freeze` ends it early, and the spending with it.

| Ending (ledger `ir_relations`) | Conditions | Target, % of cases |
|---|---|---|
| `partnership` | the law, or a signed contract with labor governing at approval 0; 60 months, no strike | 25-35 |
| `free_bargaining` | right to associate, two rounds without a strike, 240 months open | 15-25 |
| `curbed` | labor out of government, and anti-strike laws or the last held-out strike defeated and the employers ahead; 24 months | 25-40 |
| `ungovernable` | three strikes ended in 144 months, two of them lost or bought off, none defeated since the last loss | 5-12 |
| `void` (hidden) | franchise, free unions or private economy gone | 0-5 |

An ending removes wage-round modifiers, contract and pay policies, and closes the entry for 60 months. It opens again only when that settlement breaks (`cwp_ir_settlement_broken`), so one country can record several endings.

## Numbers computed from saves

Hands from three project saves (clout, cabinet, laws, unemployment and industry are read from the save; prices and living standards are not, so staples and one grievance are missing):

| | Jul 1946 | Sep 1948 | Feb 1958 |
|---|---|---|---|
| USA | 51 to 36, strike | 46 to 41, agreement | 40 to 42, agreement |
| Britain | 42 to 33, raise | 38 to 41, agreement | 37 to 51, held |
| Canada | 37 to 31, raise | 27 to 41, held | 42 to 29, raise |
| Australia | 42 to 32, raise | 33 to 41, strike (grievances) | 42 to 25, raise |
| Sweden | 48 to 35, raise (bar 25) | 54 to 32, raise (bar 25) | 43 to 44, agreement |

Of the 16 rich democracies read, 14 or 15 could open the entry on those dates; a round then gives 3, 3 and 1 strikes. All of them have an industry that can strike.

Ending shares, estimated outside the game: 100 years, 300 runs for each of 21 countries, hands drawn from six saves of 1946 to 1962. Guessed inputs: staples dear 15% of years, power short 25%, law changes, and living standards below expectations in the share of years shown.

| Below expectations | partnership | free | curbed | ungovernable | void | open |
|---|---|---|---|---|---|---|
| 20% | 47 | 11 | 20 | 7 | 10 | 6 |
| 40% | 44 | 7 | 24 | 9 | 10 | 6 |
| 60% | 42 | 5 | 26 | 11 | 9 | 6 |
| 40%, rules before the repair | 45 | 10 | 27 | 2 | 11 | 6 |

A strike's answers at 40%: hold out 45%, settle 29%, court 26%. `ungovernable` is inside its range. `partnership` is above and `free_bargaining` below in every row, because countries with the partnership law settle again and again; tune them on observer runs, not on this estimate.

**Levers:** the bar in `cwp_ir_strike_bar`, the odds in `cwp_ir_hold_odds`, the strike slots in `cwp_ir_count_strike`, the AI weights in `cwp_ir.1` and `.3`, the month counts in the outcomes.

## A launch must check

- "Average unemployment" in the status hover against the game's own figure: vanilla script notes that `state_unemployment_rate` can read too low.
- Leave `cwp_ir.1` open during a coal strike: `cwp_ir.2` must wait. Answer either event after the strike has ended: nothing may change except the grievance of "hold out".
- The contract's weekly cost appears in the budget and goes when labor leaves the government.
- The curbed and ungovernable conditions, and the rule text in a country without a large industry, fit the panel.
- The hover on the status line shows both hands with one line per reason (`GetScriptValueDesc`); the same tooltips in the description.
- The strike modifier sits on up to three states, the map mode colors them, and both go when the strike ends.
- Toasts, the event titles, and that a concluded entry opens again after its cooldown (`cwp_ir_reopen`: the engine never reopens it by itself).
- `state_lower_strata_standard_of_living_add` -0.3 and the minimum wage lines read well in tooltips.
