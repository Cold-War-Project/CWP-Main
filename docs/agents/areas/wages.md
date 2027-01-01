# Wages: labor laws set pay

Status: built on 0.3.3, NOT RUN in game. Maintainer decision of 29 December 2026, over a pay decree; an automatic "labor shortage"
country modifier was tested and rejected.

## Why wages stayed low

A building raises pay when a worker group's wealth is under 0.9 x `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` (0.85 here) x
expected standard of living x (1 + `building_minimum_wage_mult`), if its margin is over 20%. Scarcity of labor hardly counts.
In 0.3.3 only State Pension, Wage Subsidies and Workers' Protections lifted that target, so fully employed countries without
them (Mexico, Argentina and Hong Kong in 1991) paid a sixth of American wages.

## The rule: `building_minimum_wage_mult` in points (0.01 each)

| Law | 0.3.3 | Now |
|---|---|---|
| Right to Associate, Social Partnership, Workers' Self-Management | 0 | 40 |
| State-Controlled Unions | 0 | 20 |
| Anti-Strike Laws, Combination Acts | 0 | 0 |
| Regulatory Bodies, per institution level | 0 | 6 |
| Workers' Protections, per level | 10 | 9 |
| State Pension, per level | 15 | 7 |
| `law_wage_subsidies` (named Minimum Wage in the game), per level | 10 | 8 |

The most a country can have is 125 points (free unions, protections, minimum wage), or 120 with pensions; before it was 125
with pensions. The Soviet Union goes from 100 to 105. Keep it near that: at 100 points, all from a test bonus, Argentina's wages
took 76% of private value added, against about 50% in the USA. New content that raises pay should go through these laws.

## What to expect and to watch

- Pay against 0.3.3 after some years, a rough guess: Argentina 1.2 to 2.7 times; Mexico 1.1 to 1.4 and Hong Kong 1.0 to 1.8
  while they ban strikes, up to 2.1 and 3.8 with free unions.
- It does not look at unemployment: Brazil, Colombia and Peru gain 70 points too. Watch their unemployment.
- Canada and the Netherlands go from 75 to 105 points; Canada paid 60% more in 1993 in a test at 100.
- Pensions weigh less: the target falls by more than 10% in 6 of about 120 countries in 1991 (Libya and Madagascar most).
- A sudden fall of the target can crash pay: a country that bans strikes again loses 40 points at once.
- Major update: `cwp_rising_expectations_wages` takes 10 points off for each point of extra expected standard of living (60 at
  most). It undoes what the extra expectation itself adds to the target, so it was left as it is when these laws joined. The
  target factor there is 0.75, not 0.85. Without labor laws and at six points the target is at its lowest, as before.
