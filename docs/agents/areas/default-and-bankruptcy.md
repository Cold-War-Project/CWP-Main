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
  once (not confirmed). They may also hold unused variables `cwp_def_*`.
