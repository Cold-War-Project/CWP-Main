# Wages at full employment

Status: TEST BRANCH, five arms, one commit each; arm 5 at 75 points is the recommendation. Nothing lands until Jack has seen the result.

## Why wages stay low

- The engine hardly prices scarcity. By the comment in vanilla's defines, a building raises pay to win workers only while it is at most half staffed (`BUILDING_MAX_EMPLOYMENT_FRACTION_TO_RAISE_WAGES`). About 99% of private jobs in Japan in 1991 are above that. Untested: no save confirms the rule yet.
- Otherwise a building raises pay when a worker group's wealth is under 0.9 x `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` (0.85 here) x expected SoL x (1 + `building_minimum_wage_mult`). Expected SoL of a literate laborer is 10 in every year: vanilla's five society techs with `state_expected_sol_from_literacy` have no counterpart in our tree.
- Pensions (+0.15 a level), wage subsidies (+0.10) and worker protections (+0.10) lift that target; pensions and protections together by 125% at level 5. Poor Laws add nothing.
- The step from there to wages ten times higher fits the pension payments (150% of the normal wage at level 5). They reach employed workers too, and the engine discounts wealth that comes from welfare (`BUILDING_WAGES_WELFARE_INCOME_FACTOR`), so employers aim higher still. Inferred, not proven.

## The arms

| Arm | Commit subject | What it does |
|---|---|---|
| 1 | "Wage test, arm 1" | Define 0.5 to 0.95: buildings bid for workers until 95% staffed |
| 2 | "Wage test, arm 2" | +1 `state_expected_sol_from_literacy` on five techs (eras 3, 4, 5, 7, 9), vanilla's way |
| 3 | "Wage test, arm 3" | Labor shortage bonus, up to +125% on the wage target |
| 4 | "Wage test, arm 4" | The same bonus, up to +200% |
| 5 | "Wage test, arm 5" | The bonus reworked after the first test: up to +75%, laws count against it, slow fall |

**The bonus in arm 5:** strength (75) x (GDP per head 8 to 15) x (unemployment 6% down to 2%), minus the points the laws already add, in steps of 25 (law points rounded up). So laws take its place and stack with it only while it is being phased out. It may jump up in one year but falls at most 25 points a year, also when the country turns poor. Each country works it out once a year on its own yearly pulse; countries under 8 GDP per head without the bonus stop at the first check, and the modifier is swapped only when the step changes. No fading modifier. `cwp_labor_idle` keeps its last value in countries that stop at the first check, so don't read it there.

Arms 3 and 4 had GDP per head 2.5 to 12.5, scaled the bonus by what the laws leave of 125%, and dropped it at once.

**Strength in a running game (test only, remove before it ships):** the console has no `effect` command, so `events/cwp_labor_test_events.txt` does it. `tag MEX`, then `event cwp_labor_test.1` (off), `.2` (75), `.3` (100) or `.4` (update every country now). Each writes a line to debug.log.

## First test (1991 to January 1993, one run an arm, so small differences may be chance)

Wages in the table are staging's averages; figures under it are the saves' `base_wage`, which differs a little.

| | 0.3.3 | Arm 1 | Arm 2 | Arm 3 | Arm 4 |
|---|---|---|---|---|---|
| Wage, Mexico | 403 | 415 | 512 | 1,366 | 2,294 |
| Wage, Argentina | 340 | 359 | 545 | 1,305 | 2,063 |
| Wage, Hong Kong | 430 | 444 | 722 | 2,426 | 3,335 |
| Wage, USA | 2,276 | 2,238 | 3,739 | 2,239 | 2,247 |

- Arm 1 does almost nothing. Arm 2 mostly raises countries that already pay well, and Japan's unemployment from 16% to 24%.
- Arm 3 brings private wages from about 8% of value added in Mexico and Argentina to 30 to 33% (USA 34%), profits down 22 to 34%, unemployment still under 2.3%. Arm 4 goes past the American share.
- In both, countries with some wage law got the bonus on top: Canada (law +75) went from 1,999 to 4,024 in arm 3. In arm 4 the USA had 50 points in July 1946.
- **Wage crashes.** Arm 3's save went on for a year without the bonus: all eight countries whose workers' wealth was over 2.2 times the target crashed, often below where they began (Argentina 1,363 to 183). Japan crashed with them (2,652 to 204) though it never had the bonus: its bankruptcy in August 1991 had cut its institutions from level 5 to 1. Greece did the same in plain 0.3.3. Whether loading a save sets it off is open. Hence the slow fall and the lower strength.

By the countries' figures in the saves, arm 5 gives 75 points in 1991 to Mexico, Argentina, Hong Kong and three small countries (MTB, GNB, WPP), 50 to Ecuador, 25 to South Africa, none to Canada, and nobody anything in 1946 or 1962. Interpolated from arms 0 and 3, that should about double pay in the first three.

## Second test: arm 5 at 75 and 100 points (from January 1991, one run each, against plain 0.3.3)

**75 points is the recommended strength.** Shares are wages as a part of private value added; the USA is at about 50% throughout.

| January 1996 | 0.3.3: pay, share | 75: pay, share | 100: pay, share |
|---|---|---|---|
| Mexico | 393, 12% | 888, 32% | 1,154, 38% |
| Argentina | 345, 24% | 1,013, 50% | 1,513, 76% |
| Hong Kong | 395, 8% | 1,646, 30% | 2,305, 44% |
| Canada | 1,876, 36% | no points (own law change) | 2,660, 45% |

- At 100 Argentina's wages take a larger share than America's, and Canada, which has pensions, gets 25 points: pay +60% in 1993.
- Unemployment stayed under 2% at 75. GDP of the seven countries with the most points was level with 0.3.3 in 1996 (3.04B against 3.03B).
- Better-off people have fewer children: in January 2000 Mexico had 71M people against 80M and Argentina 63M against 72M. That is
  most of why their GDP was 18% and 10% lower by then. The bonus had been switched off in 1996 and was gone by January 1999.
- After the switch-off pay went back to about where 0.3.3 has it (Mexico 10% below), without the crash that arm 3 had.
- Canada enacted Worker Protections itself in July 1994 in the 75 run. That law, not the bonus, took its pay to 4,223.
- Nobody had the bonus in July 1946, even at strength 100. No new error lines from it; the measured slowdown of 3 to 4% is within noise.

Before it ships: take arms 1 and 2 out, fix the strength at 75, and delete `cwp_labor_strength` and the test events.

## Static forecast for arms 2 to 4 (from saves, before the first test)

It proved too low for the bonus: pay in Mexico rose 3.4 times in arm 3, not 2.5, and profits fell about twice as much as forecast.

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

## Files (arms 3 to 5)

`common/script_values/cwp_labor_shortage_values.txt` (all knobs), `common/scripted_effects/cwp_labor_shortage_effects.txt`, `common/on_actions/cwp_labor_shortage_on_actions.txt`, `common/static_modifiers/cwp_labor_shortage_modifiers.txt`, `events/cwp_labor_test_events.txt` (arm 5, test only), `localization/english/cwp/economy/cwp_labor_shortage_l_english.yml`. A change to the laws' wage bonus must be copied into `cwp_labor_shortage_law_points`.
