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
