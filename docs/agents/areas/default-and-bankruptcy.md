# Default and bankruptcy at home

Prefix `cwp_def_`. Static checks only, not run in game. Stands alone: it needs neither the currency tab nor foreign debts.

Vanilla halves a country's output and army when it cannot pay. In a mod where many states start in debt and AI governments
default often, one bad year became a spiral: less output, less tax, more debt. Real defaults of the period cost output,
credit and reputation, but factories and armies went on.

| | Vanilla | Here |
|---|---|---|
| In default (grows over a year): throughput / army | -50% / -50% | -15% / -10% |
| Bankruptcy: prestige | -75% | -25% |
| army | -75% | -10% |
| welfare payments | -100% | -50% |
| institutions grow and shrink | -95% speed | -50% speed |
| migration pull | -75% | -25% |
| fades over | 10 years | 6 years |

Unchanged: interest +50%, leverage -75%, forced privatization, the radicals of a bankruptcy, the stop to construction in
default. New: a second bankruptcy within 20 years adds another +50% interest for 6 years (`cwp_def_second_bankruptcy`).

- Files: `common/static_modifiers/zz_vanilla_cwp_default_modifiers.txt`, `common/defines/cwp_default.txt`,
  `common/on_actions/cwp_def_on_actions.txt`, `common/scripted_effects/cwp_def_effects.txt`, two text files.
- There is no on_action for a bankruptcy. A monthly check sees the modifier appear, or, while it still runs, the debt of a
  country in default shrink by half or more. It can miss a country that defaults and goes bankrupt again within one month.
- A launch must check: the tooltips of default and bankruptcy show the values above and 6 years; the AI does not go bankrupt
  on purpose now that it costs less (count bankruptcies in an observer run against a run without this).

## Institutions after a bankruptcy

The engine cuts every institution to level 1 within a few days ([institutions.md](institutions.md)), but the running game goes on
using the old level's effects until a save is loaded or a law changes.

- Evidence: Antitrust Legislation gives +2% throughput a level (`building_throughput_add`). Japan went bankrupt in August 1991
  and its barracks still ran at 110% in January 1994 with level 1 in the save. Loaded in January 1993, they ran at 102%.
- The same load took away its level 5 pensions and worker protections: wages 2,381 to 171 and GDP -29% in a year. Greece,
  bankrupt in February 1990, did the same after its January 1991 save was loaded.
- So a load changes a bankrupt country. Joining a multiplayer game loads a save too, so it should do the same (inferred).
- What recounts the effects (test launch, 29 December 2026): setting the levels anew does nothing. Taking Antitrust Legislation
  away and bringing it back in one tick recounts the whole country: barracks 102%, and welfare payments 8.0M to 1.1M a week. But
  it left Japan with two Corporate Affairs institutions, so **never do this with a law that has an institution**.

`cwp_def_recount_institutions` does it in the month a bankruptcy is noticed, with the country's Children's Rights law, which has
no institution and no script of its own. The drop comes with the bankruptcy, in every bankrupt country, and not with the next
load. It is no smaller.

Test launch of the fix (29 December 2026, August 1991 to January 1993):

- Japan's barracks went from 110% to 102% in the month after its bankruptcy, and stayed there after a load. That swap was the only
  change to Japan's laws, and no institution was made, so a law change alone makes the engine recount.
- Twelve countries went bankrupt, and only their Children's Rights law was swapped. All kept the same law. The other eleven were
  at level 1 or close to it already, so Japan alone shows the recount.
- The law's activation date changes, and its `was_enacted` mark is lost (Rwanda). No script reads either.
- Japan's pay fell from 4,309 to 125 and its GDP from 2.86B to 1.99B. Without the fix and without a load they were 2,459 and
  3.08B in January 1993.
