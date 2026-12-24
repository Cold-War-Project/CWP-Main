# Area notes: women's rights and family law (`cwp_wr_`)

Sprint 2, piece 10c-2. Design: project files `sprint-2/democracies/judged.md`. **Untested in game.**

One journal entry, `je_cwp_wr_rights`, for any democracy. Pattern 2 (competing checklists), no bar, no buttons. Twist: the free vote, a decision the government allows and does not control, with its odds and their reasons on screen. AI countries play the same entry and answer the events by weight.

## Mechanic

- **Opens** with a free vote (no single-party state, no `cwp_tmpl_er_active`), `law_women_in_the_workplace` or `law_womens_suffrage`, and one question ripe, or a repeal campaign due (below). Never on the rebel side of a civil war.
- **Ripe:**
  - Equal pay (`cwp_wr.1`): Organized Labor clout 15% or a mine or rail strike (vanilla strike modifiers), and either `shopping_malls` with clerks at 5% of the population, or movement support 10%.
  - Family law (`cwp_wr.2`): `mass_higher_education`, and Religious Groups not powerful or movement 5%.
  - Contraception and abortion (`cwp_wr.3`): `valium`, and movement 5%, an independent judiciary or `mass_higher_education`.
- **Answers:** a government bill (offered at legitimacy 50; passes 6 months later if legitimacy is still 50; the main opponent -2 approval for 24 months), a free vote (6 months, odds), or refusal (closed 60 months; movement +25% attraction, or Educated Professionals -2 where there is no movement). A lost vote also closes the question for 60 months. Each refusal starts the movement modifier anew. At most one question a year, and none in a month in which an ending falls due.
- **Odds** = 50 + each group's clout x its lean + movement support, 10 to 90 (`cwp_wr_odds_*`):

| Lean | Labor | Educated | Apparatus | Business | Petty B. | Landowners | Agrarian | Religious |
|---|---|---|---|---|---|---|---|---|
| Pay | 1 | 1 | 0.5 | -1 | -0.25 | -0.5 | 0 | 0 |
| Family | 0.5 | 1 | 0.5 | 0.5 | 0 | -0.5 | -0.5 | -1 |
| Contraception, abortion | 0.5 | 1 | 0.5 | 0.5 | -0.5 | -0.5 | -1 | -1.5 |

- **A reform** is an amendment on the women's rights law. Script names Organized Labor (pay) or Educated Professionals as its sponsor; no group offers it in a negotiation. Equal pay: working adults +0.02, Business Interests -1. Family law: legitimacy +3, Religious Groups -1. Contraception and abortion: births -3%, working adults +0.01, Religious Groups -2.
- **Repeal in the law panel is unverified.** Vanilla's panel text asks for a governing group that opposes the amendment's parent law. Ours have no parent, so the button may never open, and `ai_will_revoke` may never act. If it works, the question closes for 72 months, longer than the 60 that end the entry as `rolled_back`. Only contraception and abortion have a road to `rolled_back` without the panel.
- `cwp_wr.4` the test case for reform: accept, appeal (50/50), or a free vote.
- `cwp_wr.5` the women's strike: a closed question, movement 7%, once per entry; reopen it with +10 odds (the option shows them), or legitimacy -5 for 24 months.
- `cwp_wr.6` the repeal campaign (`cwp_wr_repeal_ready`): contraception and abortion legal, Religious Groups govern with 10% clout, 10% a month, 120 months apart at least. Hold (Religious Groups -2 for 24 months), repeal (Religious Groups +2, Educated Professionals -2, 24 months), or a referendum (parliamentary countries). It also opens the entry again, once the 120 months after an ending are over.
- `cwp_wr.7` the test case for repeal, the mirror of `cwp_wr.4`.
- **Change of law.** `on_law_enactment_pass` and `on_law_activated` mark the takeover (`cwp_wr_carrying`), so amendments the engine drops do not count as repealed. `cwp_wr.20` puts back what is missing, a day or two later. If script changes the law without an enactment, `cwp_wr_undo_fall` takes back losses reported on the same day. A law below the two above loses the reforms and ends the entry as `void`.
- A reform on the law that our variables do not know (inherited) is written down in the pulse (`cwp_wr_sync_won`).

### The two sides are treated alike

Keep these pairs in step when tuning:

| | Old law stands | Reform stands |
|---|---|---|
| Vote | odds `cwp_wr_odds_body` to pass the reform | the same value is the chance to keep it; the standing law has no bonus in either |
| Test case | failed twice, closed, independent judiciary, Educated Professionals 10% clout | repeal failed twice, independent judiciary, Religious Groups 10% clout |
| Test case, chance and costs | 5% a month, one case per entry; accepting costs Religious Groups -2, a lost appeal legitimacy -3 | the same; accepting costs Educated Professionals -2 |
| AI in the test case | Educated Professionals in government accept, Religious Groups appeal | the reverse, same weights |

The counts of failed attempts outlive the entry and end when the law changes. Every visible ending gives legitimacy +3 for 60 months (`cwp_wr_settled`). `rolled_back` also gives +2 and -2 approval for 60 months: Business Interests and Organized Labor for equal pay; Religious Groups and Educated Professionals for the other two, unless the government itself repealed the law or accepted the ruling.

One difference remains: a refused question closes for 60 months, while a failed repeal campaign and a repealed law both close it for 120.

| Ending (ledger `womens_rights`) | Conditions | Target, % of cases |
|---|---|---|
| `equal` | three reforms for 60 months | 45-60 |
| `partial` | two for 120 months, the third turned down and closed | 15-30 |
| `rolled_back` | a reform gone for 60 months (its question is then still closed) | 8-15 |
| `void` (hidden) | franchise lost, or a women's rights law below the two above | 0-5 |

The entry can open again 120 months after an ending (added by `cwp_wr_reopen`; the engine never reopens it by itself), for a ripe question not in force or for a repeal campaign, so one country can record several endings. A country that keeps all three through a second campaign records `equal` again.

## Text rule

The text states each side's case as its own supporters would, and the endings carry no good or bad color. Keep it that way: "contraception and abortion", never one side's name for the question. Descriptions name no country's law and no year.

## Numbers from saves

- Schools (design opener) stand at level 4-5 in nearly every democracy in July 1946, so they are not used. `shopping_malls` arrives 1950-70, `mass_higher_education` and `valium` 1962-80.
- The feminist movement exists in about half of the democracies. Support is 5-15% in July 1946 and 4-10% after that. France, Italy, Japan, the Netherlands and Greece have none for decades: every question needs a road without it.
- In July 1946 only Britain, France, Sweden, Ireland and Finland meet the pay test (movement at 10%, labor at 15%).
- A rough simulation on clout and cabinets from saves of 1958 to 1991, run to 2046: equal 53-55%, partial 16-17, rolled back 10-11, still open 19. Median first opening about 1960. It does not model coups, so `void` is unknown. It was run before the repeal campaign could recur, before the test case for repeal, and with a +10 bonus for the standing law in the referendum: `rolled_back` should now come out higher. Run it again, or read the ledger of observer runs, before tuning.

**Levers:** leans in `common/script_values/cwp_wr_values.txt`, `ai_chance` in the events, month counts in the outcomes.

## A launch must check

- Amendments without a parent law attach and show their modifiers in the law panel. Can the panel repeal them at all?
- Enacting `law_womens_suffrage` with a reform on `law_women_in_the_workplace`: exactly one copy afterwards, no entry line "closed", no `rolled_back` count running.
- If the panel repeals: `on_amendment_repealed` fires and the entry shows the question closed for 72 months.
- The panel text for `rolled_back` before anything is lost names both pairs of groups.
- Hovers in the description, the status line and the options show the odds with one line per group. `cwp_wr.5` shows them with "The women's strike +10".
- Status lines "Repeal referendum in ..." and "Repeal vote in ..." fit on one line.
- A civil war: which variables and amendments the rebel country and the winner carry. The entry clears leftovers when it opens.
