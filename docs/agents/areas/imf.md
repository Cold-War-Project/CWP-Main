# The International Monetary Fund

Rebuilt 24 December 2026 from what the 2024 version could do, untested in game. Organization key `imf`. Files `cwp_imf_*` (values, triggers, effects, static modifiers, customizable localization), `cwp_intl_org_imf*` (entries, buttons, decision, events), `cwp_intl_orgs_imf_l_english.yml`. Template and window: [intl-orgs.md](intl-orgs.md).

**Idea.** The quota is the one lever. It sets the votes, the limit on borrowing, the share of the interest and the subscription, and the Fund can lend only a quarter of all quotas together.

## Rules

| Thing | Rule |
|---|---|
| Joining | Every application is a ballot of its own (`cwp_io_app_effects.txt`, `APP = imf`). No member with poor relations: member at the next weekly pulse, no vote. Otherwise four weeks, eight while a player has not voted, more than half of the votes cast. Turned down: one year. |
| Quota | 1%, 2% or 3% of GDP, two significant figures (`cwp_imf_quota_level` 1 to 3). A change stays for two years. No lowering while in debt. |
| Votes | One for each 100,000 of quota and one basic vote (`cwp_imf_votes`). |
| Subscription | 0.25% of weekly revenue for each level, set again every quarter. Nothing in default. |
| Reserves | A quarter of all quotas, less what is owed, asked for or promised. Counted monthly, never accumulated, so an annexed debtor's loan is simply gone. |
| Draw | Half a quota, no vote, no program. Only with no other debt to the Fund. |
| Stand-by | One quota, vote (`APP = imf_loan`), program. Needs default, debt at 50% of the limit, or a deficit covered by loans and bankruptcy within a year. |
| Larger stand-by | Up to two quotas owed. Adds austerity (welfare -25%, legitimacy -5). Half at once, half after a year, once the country is not in default and does not borrow at home. |
| Terms | One ledger: a new loan gives the whole debt new terms. One year's grace, five years, 20% interest on top. GDP per capita under 10% of the World Bank's largest shareholder's: three years' grace, ten years, no interest. |
| Payment | A weekly expense, never above 10% of revenue; the term grows instead. |
| More time | Once per loan: 10% more owed, half the installment. |
| Repaying early | One payment of what is owed; no further interest. A running program ends without a reward. |
| Rest | No new loan of any size for two years after a program ends, however it ends, or after repaying early (`cwp_imf_rest`). Otherwise the AI went from program to program, and a draw repaid within its year of grace was free credit every year. |
| Default | No payments. After three months `cwp_intl_org_imf.5`: a program and new terms (once), or arrears. Six months without either: arrears. |
| Arrears | No votes (and no ballot waits for the member), no loans, interest +10%, prestige -5%, until the country has paid for twelve months or repaid everything. |
| Bankruptcy | The debt to the Fund stays and its term begins again. |
| Interest | Goes to members that owe nothing, by quota (`cwp_imf_return_modifier`). |

`je_cwp_imf_admission` and `je_cwp_imf_loan` are for playing without the window: active while a player can vote on an application or has its own open, one application at a time (`cwp_app_imf_next`, `cwp_app_imf_loan_next`).

## Arithmetic (on paper)

| Country | GDP | Quota | Loan | Payment a week | Revenue a week, about |
|---|---|---|---|---|---|
| Poor new state | 3M | 60,000 | draw 30,000 | 58 | 8,600 |
| The same, stand-by, normal terms | 3M | 60,000 | 60,000 | 277 | 8,600 |
| The same, high quota, larger stand-by | 3M | 90,000 | 180,000 | 831 | 8,600 |
| USA 1946, high quota | 650M | 19.5M | none | subscription 0.75% of revenue | 2.5M |

Quotas of the 1946 members come to about 35M, so the Fund can lend about 9M.

## AI

Members vote in script: against applicants with poor relations; on loans also by friendship and by a suspended program. Nobody votes against without one of these reasons, and a member does not reconsider its vote. A major power with little debt wants a high quota, a command economy or a member of the Eastern camp a low one, everyone else the standard one. It draws at 25% debt if it runs a deficit or is poor, asks for a stand-by in difficulty, for the larger one at 75% debt with 40 legitimacy, and repays early with three times the debt in the treasury. The first levels are set before a player is assigned, so a player starts with what the AI would choose.

## Older saves

The first weekly pulse closes votes of the old scheme (`cwp_imf_close_old_votes`); applicants get their own ballots. Members get a level at the first count. A program from before has no debt (`cwp_imf_programme_kind` is missing) and ends by its old rules. Loans paid out before are not repaid.

## Seams

- **`feat/foreign-debt`** has its own Fund loan (`cwp_fd_fund_*`: four parts, repaid at 3% over five years, a welfare cut of 50% in every program). Keep one ledger, this one: drop `cwp_fd_fund_start`, `_review`, `_pay_part`, `_stop_parts`, `_month`, `_due`, `_part`; let `cwp_fd_due_week` add `cwp_imf_weekly`; keep its wider test for difficulty in `cwp_imf_in_difficulty` and `je_cwp_fd_stabilization` in `cwp_imf_may_ask`. Its welfare cut and `cwp_imf_austerity_modifier` would add up to -75%, and with a bankruptcy pass -100%. Its outcome of two missed reviews goes with the parts. `global_var:cwp_imf_loan_target` in its decision becomes `has_variable = cwp_app_imf_loan_open`.
- **Economy branch `2q9vza`** changes nothing in the Fund.
- **World Bank:** members are the Fund's; `cwp_imf_is_poor` reads `cwp_wb_income_share`; no new project loan during a program.
- **Latin America, bureaucratic authoritarianism, ideology shifts** read `has_journal_entry = je_cwp_imf_programme`, unchanged. A draw opens no program, so it does not count as stabilization there.

## Check in a launch

1. 1946.2 as the USA: the entry shows quota, votes, subscription; raising and lowering is locked for two years.
2. A poor member: draw, three years without payments, then `IMF Loan Repayments`, gone after ten years.
3. A stand-by: vote, program, payments a year later; early repayment ends the program.
4. Default while in debt: the event after three months; both answers.
5. A 0.3.0 save with an admission vote, a loan vote and a program running.
6. Weekly and monthly pulses with 100 members: no error lines, no pause.
7. Observer run to 1965: 3 to 25 debtors at once, few in arrears, reserves not at 0 for years.
