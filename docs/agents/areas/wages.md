# Wages at full employment

Status: TEST BRANCH, four arms, one commit each. Nothing lands until Jack has seen the result.

## Why wages stay low

- The engine hardly prices scarcity. By the comment in vanilla's defines, a building raises pay to win workers only while it is at most half staffed (`BUILDING_MAX_EMPLOYMENT_FRACTION_TO_RAISE_WAGES`). About 99% of private jobs in Japan in 1991 are above that. Untested: no save confirms the rule yet.
- Otherwise a building raises pay when a worker group's wealth is under 0.9 x `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` (0.85 here) x expected SoL x (1 + `building_minimum_wage_mult`). Expected SoL of a literate laborer is 10 in every year: vanilla's five society techs with `state_expected_sol_from_literacy` have no counterpart in our tree.
- Pensions (+0.15 a level) and worker protections (+0.10) lift that target, by 125% together at level 5. Poor Laws add nothing.
- The step from there to wages ten times higher fits the pension payments (150% of the normal wage at level 5). They reach employed workers too, and the engine discounts wealth that comes from welfare (`BUILDING_WAGES_WELFARE_INCOME_FACTOR`), so employers aim higher still. Inferred, not proven.

## The arms

| Arm | Commit subject | What it does |
|---|---|---|
| 1 | "Wage test, arm 1" | Define 0.5 to 0.95: buildings bid for workers until 95% staffed |
| 2 | "Wage test, arm 2" | +1 `state_expected_sol_from_literacy` on five techs (eras 3, 4, 5, 7, 9), vanilla's way |
| 3 | "Wage test, arm 3" | Labor shortage bonus, up to +125% on the wage target |
| 4 | "Wage test, arm 4" | The same bonus, up to +200% |

The bonus: strength x (GDP per head 2.5 to 12.5) x (unemployment 6% down to 2%) x (what the laws leave of 125%), in steps of 25. Each country works it out once a year on its own yearly pulse; countries under 2.5 GDP per head stop at the first check, and the modifier is swapped only when the step changes. No fading modifier.

Arm 4 only measures strength: above 125 points, scaling by what the laws leave means that passing pensions would lower the target. If a strength over 125 wins, subtract the law points instead before it ships, and decide then whether high-wage countries may climb too. Below 2.5 GDP per head `cwp_labor_idle` keeps its last value, so don't read it there.

## Static forecast (from saves, no game run)

Each worker group's wealth is raised to the new threshold with the spending curve of laborers in the 1991 save, and pay stops where the margin would fall under 20%. First round only: no price, demand or welfare feedback. Wage bill, then private profits, as a multiple of today:

| 1991 | Arm 2 (three techs known) | Arm 2 (all five) | Arm 3 | Arm 4 |
|---|---|---|---|---|
| Mexico, 0.3.3 | 1.04 / 1.00 | 1.10 / 0.99 | 2.5 / 0.84 | 4.1 / 0.67 |
| Argentina, 0.3.3 | 1.04 / 0.99 | 1.08 / 0.99 | 1.7 / 0.91 | 3.2 / 0.73 |
| Hong Kong, 0.3.3 | 1.00 / 1.00 | 1.00 / 1.00 | 2.1 / 0.88 | 4.9 / 0.58 |
| Japan, smaller workforce run | 1.01 / 1.00 | 1.04 / 1.00 | 1.8 / 0.93 | 3.7 / 0.78 |
| Italy, 0.3.3 (has both laws) | 1.23 / 0.96 | 1.48 / 0.91 | 1.0 / 1.00 | 1.0 / 1.00 |
| USA, 0.3.3 (has both laws) | 1.03 / 0.98 | 1.12 / 0.93 | 1.0 / 1.00 | 1.0 / 1.00 |
| Colombia, Brazil, 0.3.3 (idle workers) | 1.01-1.02 / 1.00 | 1.05-1.06 / 1.00 | 1.0 / 1.00 | 1.0 / 1.00 |

- **1946 start:** arm 2 changes nothing (no country starts with any of the five); arms 3 and 4 raise the wage bill by at most 1% and 5% (the USA), because rich countries hold the laws and the others are poor.
- **Arm 1** can't be forecast this way: it depends on how the engine bids. In 1991 it reaches 17% of private jobs in Japan (smaller workforce run), but 21% in Germany and 47% in Britain (0.3.3), which already pay well.
- **Investment** follows profits, since owners pay for most of the pool. **Prices** of consumer goods should rise first where pay rises. **Unemployment** may rise if thin-margin buildings lay people off; the bonus shrinks when it does.

## Files (arms 3 and 4)

`common/script_values/cwp_labor_shortage_values.txt` (all knobs), `common/scripted_effects/cwp_labor_shortage_effects.txt`, `common/on_actions/cwp_labor_shortage_on_actions.txt`, `common/static_modifiers/cwp_labor_shortage_modifiers.txt`, `localization/english/cwp/economy/cwp_labor_shortage_l_english.yml`. A change to the laws' wage bonus must be copied into `cwp_labor_shortage_law_points`.
