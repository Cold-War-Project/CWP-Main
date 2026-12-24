# Area notes: civil rights as chapters (`je_cwp_usa_civil_rights`, prefix `cwp_cr_`)

Rebuilt 24 December 2026 on the chapter tools ([chapter-tools.md](chapter-tools.md), `SIT = cr`). **Untested in game.** The entry keeps its key and its place in `common/journal_entries/cwp_usa_journal_entries.txt`; events `cwp_usa.10` (boycott) and `.12` (march), the ending modifiers and the `je_*` texts stay in the `cwp_usa_` files. Everything else is in `cwp_cr_*` files and `events/cwp_democracies/cwp_cr_events.txt`.

## What it is

Any independent country with a free vote, an open society, the segregation law, primary cultures between half and 95% of the population and no minority-rule entry. It opens on the law, not on the movement, so the USA has it from January 1946. No tags or dates; the USA is named only for quotations.

**Pattern and twist:** three locks and the map. The courts rule without being asked; passing the law is not the end.

| Chapter | Leaves when |
|---|---|
| `jim_crow` | first court ruling, or movement at 5% for 3 months, or a law ends segregation: Movement |
| `movement` (defying states: turmoil effects +10%, a modifier of two months that the pulse renews) | segregation still law, movement under 3%, no enforcement policy, no state under order, 60 months in the chapter, all held 24 (a miss takes one month off): back to `jim_crow`, and the registrars go home |

| Ending (ledger `usa_civil_rights`) | Condition |
|---|---|
| `civil_rights_act` "equal citizenship" | cultural exclusion or multicultural law; universal suffrage without `amendment_voter_suppression_policies` (the USA starts with it; the player repeals it in the law panel); at most 2 marked states not yet complied (defying **or** under order) and no civil war under way; independent judiciary. The head of government gains popularity 10 for 24 months (`cwp_pm_civil_rights_won`) |
| `equal_on_paper` (new) | the law has changed and something else is **stuck** for 36 months (a miss takes one month off): the vote restricted, the courts not independent, or more than 2 states that defy or have had no support for 6 months. No month counts while a filibuster deal restricts the vote. Legitimacy -2 for 10 years |
| `caste_order` (replaces `massive_resistance`) | ethnostate |
| `void` (hidden) | free vote lost; primary cultures under half for 6 months; segregation replaced by another unequal law (national supremacy, subjecthood) for 12 months |

"Massive resistance" is now a status line and a state modifier, not an ending.

Passing the law puts every defying state under order, so the good ending cannot come the same day unless ten of the twelve had already complied.

## States

Marked once, at the opening (`cwp_cr_open`): incorporated states where people whose **heritage group** no primary culture shares are 15% or more, at most 12, highest share first. If there is none, up to 4 states at 5% or more.

**The USA at the start** (computed from `common/history/pops`, 1946): share, then months of support needed.

| State | % | Months | State | % | Months |
|---|---|---|---|---|---|
| Mississippi | 45.9 | 39 | North Carolina | 30.3 | 32 |
| South Carolina | 39.1 | 36 | Arkansas | 22.1 | 28 |
| District of Columbia | 35.1 | 34 | Florida | 21.8 | 27 |
| Louisiana | 33.0 | 33 | Maryland | 20.6 | 27 |
| Alabama | 32.0 | 33 | Delaware | 20.6 | 27 |
| Georgia | 30.9 | 32 | Virginia | 16.0 | 24 |

Next in line and not marked: Texas 12.8%, Arizona 12.6%, Missouri 12.4%, Tennessee and Kentucky 11.7%.

Why heritage group and not "primary cultures at most 85%" (the design): that rule put New Mexico (2nd) and Arizona on the list for their Mexican population and pushed Virginia, Maryland and Delaware off it. The segregation law itself works by heritage, so the new test is also the truer one. Texas is the one real omission.

A state is defying (red), under court order (yellow) or has complied (green). Under order it needs 24 months of support plus one for every 2 points of share above 15% (cap 48). A support counts one month a month; two count double **if at least one is in the state itself**.

| Support | Reaches | Price |
|---|---|---|
| Enforcement policy | every state | authority -5% for every 3 states under order or part of them (-20% for 12, -5% for 3) |
| National registrars (after the third ruling, or once segregation is not law; universal suffrage; no filibuster deal) | every state | bureaucracy -3% per step of the same size; legitimacy +3 |
| Schools level 3 with Educated Professionals or Organized Labor in government **and Rural Landowners out of it** | every state | none (the USA starts at level 5, so level alone would be a permanent free support) |
| `decree_cwp_cr_court_orders` "Court Order Enforcement" (`common/decrees/cwp_cr_decrees.txt`) | its state | authority 75 before rank scaling; turmoil effects -10% |
| Troops (24 months) or a bargain (12) from `cwp_cr.2` | its state | see the event |

- The decree is offered only in a state under order while the Movement chapter runs, and the engine's weekly check ends it. The name is neutral, because no working case of a country-dependent decree name was found. Other decrees (nation-building, literacy, emergency, hearts and minds) no longer count.
- 24 months in a row without support: back to defying, as often as it happens. So a neglected state never hangs under order for ever, and the way back to Jim Crow stays open.
- Once segregation is not law, the enforcement policy also puts defying states under order. No state is ever out of reach.
- Every mark carries the country that set it (`cwp_cr_by`). A state that changes hands is cleared by its new owner's entry if it has one; the modifier runs out by itself. `cwp_cr_state_clear` is the one cleanup.

**Months to compliance for the USA, all twelve under order on the same day** (computed from the table):

| Support | Ten complied (States lock opens) | All twelve |
|---|---|---|
| one national support | 34 | 39 |
| national, and the decree in the six states with the highest share | 27 | 32 |
| national, and the decree in all twelve | 17 | 20 |
| none | never: defiance again at 24, equal on paper at about 42 if segregation is gone | |

## Courts

Only with an independent judiciary. Chance per month in thousandths (`cwp_cr_ruling_permille`): 4, +1 per judiciary level, +4 at 5% movement support, x1.5 / x0.5 for a court with a reformer / defender of states' rights, x0.5 for 5 years after "The judges have overstepped", x2 while our lawyers argue for the plaintiffs. Three rulings at most, 24 months apart, and only when one would change something: the law not yet struck down, or a marked state that has not complied. A ruling does not wait for the player's quiet months, so the chance shown is the true one.

USA at the start: 9 in a thousand, so a first ruling by 1954 in about 60% of runs and by 1960 in 78% (target for the Movement by 1960: 70-85%). With the design's +2 per level the USA's level 5 judiciary gave 91% by 1960, and 99% with the plaintiffs' policy.

Later rulings confirm earlier orders: states already under order come 6 months closer (option a) or 3 (option b). The third, on the vote, gives the registrars their legal basis.

The first ruling adds `amendment_cwp_cr_unconstitutional` to the segregation law (legitimacy -3; no one sponsors or repeals it; it goes with the law).

| Event | When | Options |
|---|---|---|
| `cwp_cr.1` | a ruling (schools, transport, the vote) | all defying states under order / the milder half / none and fewer rulings, to the liking of Rural Landowners |
| `cwp_cr.2` | a state under order without support for 6 months, once per entry | troops / bargain / withdraw |
| `cwp_cr.3` | 1% a month, once per chapter | reformer / moderate / defender, 15 years |
| `cwp_cr.4` | a stall on a bill that ends segregation, once per bill | break it (legitimacy 50; +0.15) / cut the voting title (+0.25, no legitimacy needed; voter suppression locked 60 months, so no good ending, no registrars and no count toward equal on paper until then) / let them talk |

`cwp_usa.12` option a adds +0.10 to such a bill.

Popups keep six months' distance for the player through the shared variable `cwp_dem_quiet`. Rulings, the filibuster and the boycott do not wait for it, but set it.

## Policies (buttons)

Three toggles without a duration: argue for the plaintiffs (authority -5%), enforce the rulings (Rural Landowners' political strength -10%), send registrars (legitimacy +3). The prices of the last two are modifiers of their own, renewed each month with `cwp_cr_order_steps` as multiplier. A policy that ends by itself says so in a toast. No button starts a law: the game has one.

## AI

Events by weight, no popups. Policies when Educated Professionals or Organized Labor govern (the plaintiffs' one only with a movement at 5%), dropped when only Rural Landowners do. The law push (`cwp_ai_has_movement_enactment_je`) counts civil rights only in the Movement chapter. The decree has an AI weight of 150 to 300 in states under order when reformers govern; vanilla's nation-building weight in the same states is 300.

**The vote for the AI is vanilla's:** `ai_will_revoke` lets the AI repeal the voter suppression amendment as soon as legitimacy allows it and any governing group favors universal suffrage. That can be years before the law, so for an AI country the Vote lock usually opens early and the states decide. Our own yearly repeal was redundant and is gone.

## Rough shares (a script, not the game)

540 months, 6,000 runs a case, the USA's twelve states, no decrees, governments drawn every four years, segregation repealed at an assumed 1 to 3% a month under reformers in the Movement chapter (0.4 of that in a mixed government, 0.15 under defenders), a fifth of the bills through the filibuster deal. The repeal chance and the share of reform governments are guesses, and they decide the result:

| Reform governments | Equal by 1970 | Equal by 1991 | On paper | Open |
|---|---|---|---|---|
| 35% (and 20% mixed) | 43-61% | 67-73% | 19-28% | 1-14% |
| 50% | 55-74% | 78-83% | 13-17% | 0-9% |
| 65% | 66-85% | 88-91% | 7-10% | 0-5% |

Targets: equal 75-90%, on paper 8-18%, open 3-12%. Movement by 1960 in about 85% (the courts alone 78%); from the law to equal citizenship about 30 months. Levers: the 36 months, the 6 months without support, the price steps. Voids and ethnostates are not in the script.

## A launch must check

- The USA entry opens in January 1946 with no popup; 12 red states on its map, those of the table; map tooltip text and numbers.
- No `position`/`max` error; exactly 12 states marked (the lists use `min = 0`, `max = N`).
- The law passes with states under order: the entry stays open. With enforcement on, ten states comply in 34 months or less, the paper counter stays at 0 and the ending comes.
- The decree appears only in yellow states, doubles the months with a national support, and disappears when the state turns green. The AI uses it and still pays for it.
- The prices of enforcement and registrars fall as states comply.
- Status line under the title fits, its hover tooltip shows counters.
- `event cwp_cr.1 USA` in Jim Crow: chapter, amendment on the law, states yellow. `cwp_cr.2` needs a state without support for 6 months.
- Turn a state over to another country and watch its color, modifier and marks go.
- When the AI repeals the voter suppression amendment (vanilla's rule, above).
- `remove_amendment` followed by `add_amendment` with `cooldown = 60` in one effect (`cwp_cr.4` option b).
- Which ruling groups actually sit in the US government over time (schools support, AI policies).
- Observer: year of the Movement chapter, year segregation falls, ending shares in [outcome-targets.tsv](outcome-targets.tsv).
- A save from before this change: the first pulse marks the states and starts in Jim Crow.
