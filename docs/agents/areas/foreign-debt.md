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
