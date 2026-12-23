# Area notes: foreign debt

Government loans between countries. Design draft and history figures are outside the repo; this note holds what the
script does. **Nothing here has run in the game yet** (23 December 2026). Prefix `cwp_fd_`.

One commit per part, so a part can be left out. Later parts need part 1.

## Part 1: loans between governments

| Piece | Where |
|---|---|
| Treaty article `cwp_development_loan` (quantity = percent of the borrower's GDP) | `common/treaty_articles/cwp_development_loan.txt` |
| The debt: three slots of variables on the borrower | `common/script_values/cwp_foreign_debt_values.txt` (list at the top) |
| Monthly pass, stopping, resuming, AI offers | `common/scripted_effects/cwp_foreign_debt_effects.txt` |
| Account and buttons | `je_cwp_foreign_debt`, `common/scripted_buttons/cwp_foreign_debt_buttons.txt` |
| Lender and borrower events | `events/cwp_foreign_debt_events.txt` |

- **The treaty signs the loan, the slot is the debt.** The monthly pass reads the borrower's treaties in force and books any
  loan article whose lender is not in the list `cwp_fd_known`. It never reads a treaty while it is being signed, because
  nobody has checked in game which inputs can be read then. The debt outlives the treaty.
- **Terms:** 24 monthly pay-outs, then 144 monthly payments of principal plus 2.5% a year. At most 10% of the borrower's
  GDP, 2% of the lender's, 20% of GDP owed abroad, three lenders, one loan per lender.
- **Money** follows the garrison subsidy: `add_treasury` for the receiver, a weekly `country_expenses_add` for the payer.
- **Stopping payment** is per side: the Eastern camp, or everyone else. The costs (`cwp_fd_suspended`) and the closed door last
  while a slot is stopped. A default at home stops everything. A second stop within twenty years closes both sides.
  A country can stop once in two years. A lender eases the terms of one loan once. After fifteen years unpaid the claim is
  written off, and nobody lends to the debtor for ten years.
- **The limits on new loans leave out stopped debt** (`cwp_fd_running_share`), so the other side can step in.
- The articles are `is_one_time`: an AI lender leaves after the five binding years and stops paying influence.
- **AI:** a major power that can lend makes at most one offer a year (`cwp_fd_ai_offer`); a player gets it as an event.
  Borrowers with a default in the last five years or steady home borrowing are left out.
- `cwp_in_foreign_debt_crisis` is the trigger for other systems. It does not cover home debt: test `in_default` too.
- **Known gaps:** a claim of an annexed lender lapses instead of passing to the annexer. What happens to the slots when a
  revolution wins is not checked.

## Part 2: project aid

- Article `cwp_project_aid`: the lender chooses a building type and a state of the borrower (inputs), the quantity is the number
  of levels at a fixed price (`cwp_fd_level_cost`). Types: hydro and combustion plants, steelworks, chemical and cement works,
  railways. All cost the same construction, so one price fits; ports do not and are left out.
- Levels are queued in the borrower's own construction with `start_building_construction` as the money arrives, with extra
  construction from `cwp_fd_foreign_engineers` meanwhile.
- **Unfinished projects:** if the lender leaves, the levels not begun are remembered on the borrower for another lender to
  finish (the Aswan and Bokaro pattern, reached only through relations and camps).
- **Aid dependence** reads money received by treaty (`transfer_money_net_income`, not loans): above a tenth of revenue it gives
  legitimacy while it lasts and costs more of it for a year when it ends. Great powers are left out. **Food aid:** a major power
  whose grain is cheap may send grain to a hungry country of its own side or a neutral, for three years, at most once in five.

## Part 3: creditors and the Fund

- `cwp_fd_crisis_due` (six months of payments at 30% of revenue, or six months unpaid) opens `je_cwp_latam_debt_crisis`, for
  command economies too. Its good endings also need `cwp_fd_foreign_debt_settled`.
- The crisis entry's moratorium is now the same act as stopping payments to every lender (`cwp_fd_stop_east/other`), and is shown
  only to a country that owes abroad. The +50% interest for ten years is gone. In a command economy, austerity means rationing
  (`cwp_fd_rationing`) and doubles the principal paid each month.
- **Terms:** "Ask for a Rescheduling" (term doubled) or "Ask for a Debt Reduction" (35% off, term doubled). Needs a running Fund
  programme, or no home borrowing for a non-member. Each lender answers (`cwp_fd_v1..3`), players by event; two thirds by value
  bind all. The AI agrees to a cut only after a rescheduling or for its own camp.
- **The Fund:** a stand-by is paid in four half-yearly parts (`cwp_fd_fund_review`; more than two months of borrowing or default
  in six withholds the part, two misses in a row suspend the programme), then repaid over five years at 3%. It is granted in the
  third month unless one of the five largest members votes no; then the weighted vote decides after six.
