# Default and bankruptcy at home

**Rule (maintainer decision, 29 December 2026): the penalties for default and bankruptcy are vanilla's.** Don't soften
`in_default`, `declared_bankruptcy` or `DECLARE_BANKRUPTCY_PENALTY_DURATION_YEARS`.

Version 0.3.3 had softer ones (commit `8fd8bd53f`, 24 December 2026), taken out again by this decision:

| | Vanilla, now | 0.3.3 |
|---|---|---|
| In default: throughput / army | -50% / -50% | -15% / -10% |
| Bankruptcy: prestige | -75% | -25% |
| army | -75% | -10% |
| welfare payments | -100% | -50% |
| institutions grow and shrink | -95% speed | -50% speed |
| migration pull | -75% | -25% |
| fades over | 10 years | 6 years |
| second bankruptcy within 20 years | nothing extra | another +50% interest for 6 years |

The reason for the softer version still matters: many states start in debt and AI governments default often, and less output
means less tax and more debt. If a run shows such spirals, look at the budgets that lead into default, not at the penalties.

- The definition and texts of `cwp_def_second_bankruptcy` stay, because countries in saves from 0.3.3 can still carry it.
- Saves from 0.3.3 keep a running bankruptcy; it probably still ends after its old 6 years, while the harsher values apply at
  once (not confirmed). They may also hold unused variables (`cwp_def_record` and others).

## Institutions after a bankruptcy

The engine cuts every institution to level 1 within a few days ([institutions.md](institutions.md)), but the running game goes on
using the old level's effects until a save is loaded or a law changes. Japan, bankrupt in August 1991, kept level 5 pensions until
its January 1993 save was loaded; then its wages fell from 2,381 to 171 and its GDP by 29% in a year. Joining a multiplayer game
should do the same (inferred).

So `cwp_def_month` makes the drop come with the bankruptcy. It is no smaller, and no penalty changes. In the month after a
bankruptcy is noticed, `cwp_def_recount_institutions` takes the country's Children's Rights law away and brings it back in one
tick, and that makes the engine recount.

- **Never do this with a law that has an institution**: swapping Antitrust Legislation left Japan with two Corporate Affairs
  institutions. Setting the institution levels anew by script does nothing.
- Cost: one check a month in each country (a modifier or a variable); the rest runs only for bankrupt countries.
- This version, which waits a month, has not run in game yet. An earlier version was tested (29 December 2026, August 1991 to January 1993); it swapped in the first month: twelve countries
  went bankrupt, only their Children's Rights law was swapped, all kept the same law, and Japan's barracks went from 110% to 102%
  throughput and stayed there after a load. Japan alone had levels to lose. The law's activation date changes, and its
  `was_enacted` mark is lost; no script reads either.
- A default and a new bankruptcy between two monthly checks, while an older bankruptcy still runs, is missed. A country that pays
  its way out of default while bankrupt gets one needless recount.
