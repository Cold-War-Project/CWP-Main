# Economy overhaul: builders and their work (24 December 2026)

Construction sectors that stand idle (Turkey, Egypt, Indonesia), and treasuries that pile up for want of them (India, China). **Nothing here has run in game.** Overview: [economy-overhaul.md](economy-overhaul.md). Evidence: the saves of January 1950, 1955, 1958 and 1962 from the AI-only run of the combined build 60269e37e. The USA had no AI in that run.

**The measure.** One project takes at most 20 to 45 points a week (`country_max_weekly_construction_progress_add`, by technology and law). So the queue can use at most its levels times that limit, its "room". The rules compare room with the points the country makes (`modifier:country_construction_add`).

## A. Idle builders

| Turkey | Sector levels | Points made | Points used | Room | Target of the AI strategy | Treasury / limit |
|---|---|---|---|---|---|---|
| 1950 | 16 | 174 | 153 | 525 | 104 (260 with the floor for idle treasuries) | 2.8 |
| 1955 | 234 | 2,808 | 207 | 270 | 149 | 0.6 |
| 1958 | 339 | 4,079 | 248 | 360 | 168 | 0.2 |
| 1962 | 353 | 3,985 | 341 | 525 | 278 | 0.3 |

- **Who built them: by all signs the engine's own AI, far above the target.** Our rules order in the most populous states only. Turkey's sectors stand evenly in all twelve states, 24 levels in the smallest (Kars, 0.6 million people) and 25 in the largest. The rule and the floor for idle treasuries work only above the reserve limit, and 105 levels came after January 1955, when the treasury held 0.6 of it. The floor may have started the boom before 1953.
- **The target is not the cause.** Recomputed by hand for 1958: 10 free points, 97 for the investors' weekly savings, 28 for the budget (capped by income at 116 and by GDP at 65, neither binds), times 1.25 for the strategy. The engine seems to treat sectors above the target as nice to have, not as unwanted. A level costs 25 points, so a country with some money and room in its queue keeps adding them. A lower target can't stop that.
- **Why they stand idle: nothing to build.** All are state-owned, fully staffed, in incorporated states, without a goods shortage and with infrastructure to spare. Turkey had 12 projects at 30 points each and a budget that broke even.
- **Cost:** 339,000 workers in 1958, but only 11,000 a week in wages. Building goods are bought only for points used.
- **Older than this branch.** A run without it (a8a767bc6) gave Turkey 647 levels in 1970, Argentina 394 and Poland 476. Points used per level: 0.9, 6.9 and 0.1.

**Rules** (`cwp_builders_*`, monthly, AI only):

1. **Stop.** Builders are idle when a country makes more than twice its room, over 50 points and over 2.5 points per million of GDP. After three idle months it can queue no more sectors (`can_build_government` in `common/buildings/13_construction.txt`). A month with enough work takes three months off the count. Countries that used their builders made 0.5 to 5.8 points per million in 1958, Turkey 80.
2. **Give up.** After 24 idle months a market economy closes the sectors of its smallest state (`remove_building`, as in `cwp_ai_empty_building_cleanup`), at most one state in six months. It keeps three times its room and 5 points per million of GDP. Command economies keep theirs, because the planner's orders grow with them.

**Replayed on the saves** (idle countries with at least 10 levels; in brackets the levels rule 2 may still close, once the 24 months have passed):

| Save | Idle |
|---|---|
| 1950 | Brazil 83 (5), Egypt 11 (3) |
| 1955 | Turkey 234 (133), Brazil 131 (11), Indonesia 108 (33), Poland 78, France 62 (0), Egypt 50 (6), Czechoslovakia 45 (0), Persia 10, Burma 10 (1) |
| 1958 | Turkey 339 (199), Brazil 133 (0), Indonesia 126 (49), Egypt 92 (43), Poland 78, South Korea 22 (0), Persia 14, Peru 10 (1) |
| 1962 | Turkey 353 (160), Indonesia 158 (0), Brazil 133 (0), Egypt 94 (38), East Germany 81, Poland 78, South Korea 42 (18), Sudan 19 (12), Burma 12 (6), Malaya 10 (4), Peru 10 (1) |

With rule 1 Turkey should stop near twice its room: 600 to 1,000 points, 50 to 90 levels.

**Rich countries in 1958:** no effect on the USA (644 points, room 960), Britain (418, 350), West Germany (286, 1,050), Japan (671, 1,610) or Canada (137, 180). France is blocked in 1955, but had 62 levels in 1955, 1958 and 1962 anyway.

- **Pass:** by 1962 Turkey under 120 levels, Egypt under 40, Indonesia under 80; the five rich countries above within 5% of the run without these rules.
- **Launch check:** no error lines naming `cwp_builders`, `can_build_government` or `remove_building`. In an observer run a country with `cwp_idle_builders_var` of 3 or more gains no sector level (checks that the AI obeys the block), and one at 24 loses the sectors of its smallest state.
- **Not confirmed:** that the engine's AI ignores its target, and that `construction_queue_num_queued_levels` works as a value (documented as a comparison). If it reads 0, rule 2 still keeps 5 points per million of GDP.

## B. Idle treasuries

India and China had the opposite problem: every builder at work, 15 to 55 projects waiting, and money piling up. Every condition of the old rule, read from the saves:

| | India 1950 | India 1955 | India 1958 | India 1962 | China 1955 | China 1958 | China 1962 |
|---|---|---|---|---|---|---|---|
| Treasury / GDP | 37% | 55% | 58% | 69% | 16% | 53% | 66% |
| Treasury / limit (1.5 needed) | 1.8 | 2.7 | 2.9 | 3.4 | **0.8** | 2.7 | 3.3 |
| Left over / fixed income (10% needed) | **9.7%** | 40% | 37% | 48% | 60% | 45% | 44% |
| Government levels queued (under 60 needed) | 47 | 57 | **68** | **72** | 18 | 30 | 37 |
| Points made / used | 485 / 485 | 563 / 562 | 671 / 659 | 709 / 717 | 187 / 188 | 277 / 271 | 349 / 354 |
| Sectors under way (under 3 needed) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Projects waiting for builders | 26 | 34 | 41 | 55 | 15 | 20 | 27 |
| Sector levels | 63 | 70 | 78 | 97 | 30 | 39 | 48 |

Both had interventionism in 1958, no debt, no patrimonial elite and 24 or more incorporated states with over 250,000 people (China 32).

- **India, 1958 and 1962:** the limit of 60 queued levels blocks. It was meant for planners, but in India a long queue is the sign that builders are missing.
- **China, and India in 1955:** everything readable passes, yet the most populous states gained 1 to 3 levels in years, where a sector a month was due. By elimination `has_wasted_construction` blocks: it seems to be true even while projects wait. It can't be read from a save. The same test switched off the floor under the AI's target.
- **The AI's own queue** was full (68 government levels in India against 1 + 5% of its points = 35), so it added no sectors either.
- **Later pieces of this branch don't solve it.** Investors' savings (`cwp_takeoff_savings_idle`) need a pool of a tenth of GDP; India's and China's held 0 to 4%. Development planning adds projects to a queue that is too long already. China had left Traditionalism by itself in this run. Turkey is no poor farming country, so none of these reach it.

**Rule** (`cwp_builders_spend_idle_treasury`, monthly, AI market economies; replaces the market half of `cwp_ai_idle_treasury_construction_backstop`): from 1.5 times the reserve limit, with a tenth of the income left over and room for half as many points again, the country orders a batch of sectors. Its size is what the surplus above that tenth pays for (22,500 a week for each sector), at most a tenth more points and 20 sectors, one for each state, the most populous first. The next batch waits until this one stands, and at least six months. The floor under the target and `cwp_takeoff_savings_idle` use the same test of room instead of `has_wasted_construction`.

**Replayed on the saves** (sectors ordered):

| Save | Orders |
|---|---|
| 1950 | Turkey 4 |
| 1955 | India 12 |
| 1958 | India 14, China 6 |
| 1962 | India 15, China 7 (USA 13, if an AI ran it) |

Nobody else qualifies: Britain, West Germany, Japan, Canada and France held under half their limit in 1958. In 1958 India's surplus above the tenth would pay for about 400 points, four to five batches, so two to three years. Then the hoard shrinks by itself: in these saves the money above the limit decayed by nearly its own size each year, so with a tenth of income left over India settles near 30% of GDP and China near 29%.

- **Pass:** India and China under 40% of GDP in the treasury by five years after they first pass 1.5 times the limit, with under 15% of income left over; India at least 150 sector levels in 1962 and China 80, over 80% used; neither in default.
- **Launch check:** within a month of passing 1.5 times its limit India has several sectors in its government queue, in different states, and gets no second batch while they wait.
- **Watch:** construction goods. India would buy half as much again; if a point costs over 3,000 a week, the batches are too large.
- **Not confirmed:** `max` in `ordered_scope_state` with a computed number (documented, not used elsewhere in the mod), and that `is_under_construction` counts a sector that still waits in the queue. If it doesn't, the six months are the only brake.
- **Left as it was:** `has_wasted_construction` in the planner of command economies, in `cwp_ai_construction_backstop` (a change would speed up Japan) and in `cwp_takeoff_plan_points`. There it gives India's planning commission all of the construction instead of its share if the trigger is true too often; a year of work in the queue still stops it.

## C. The Soviet Union hardly grew

Two runs of the combined test build, before any of this branch's work of 24 December. Real Soviet GDP grew by about 45 to 50% from 1950 to 1958.

| Run, year | GDP | Sector levels | Points made / used a week | Planner's monthly cap | Construction, share of income | Fixed program costs, share of income |
|---|---|---|---|---|---|---|
| 60269e37e, 1950 | 334M | 28 | 353 / 275 | 2 | 14% | 25% |
| 60269e37e, 1955 | 356M | 22 | 263 / 105 | 2 | 5% | 34% |
| 60269e37e, 1958 | 345M | 30 | 303 / 210 | 2 | 7% | 21% |
| 60269e37e, 1962 | 385M | 36 | 516 / 554 | 2 | 18% | 21% |
| 5a096d598, 1950 | 347M | 64 | 847 / 877 | 12 | 34% | 24% |
| 5a096d598, 1958 | 397M | 18 | 291 / 312 | 2 | 9% | 36% |
| power bloc branch, 1956 | 408M | 153 | not read / 1160 | not read | 33% | 21% |

1. **The planner ordered two factories a month.** Its cap rose from 2 to 12 at 50 sector levels. That line was drawn when a level made 1 to 4 points; since 2 December 2026 a level makes 5 to 15. The USSR stood at 22 to 36 levels, so it stayed under the line for sixteen years, with one to four weeks of work in the queue in 1950, 1955 and 1958. The line is now 150 points, which is what 50 levels made. The upper lines (300 and 800 levels) are as stale but were left: the runs that grew did so at 12, at about the real pace.
2. **Three hydrogen bomb programs at once.** Every rival's first test offered one, each 5% of revenue for five years: 570,000 a week in February 1958, 13% of income, and 15% in a power bloc run in 1956. A country with a running program is no longer asked again (`cwp_rx_fire_bomb`).
3. **Many programs together.** Each feature charges 2 to 10% of revenue and none looks at the others: nuclear forces (10%), sport, intelligence, space, aid, public works. They come before construction. Not changed here. Nuclear forces cost half as much in later builds.
4. **Lower profits of state firms.** 1.9M a week in 1950 with the living standards branch, 3.5M without. Its wage patch (economy-overhaul-living-standards.md) covers that. The first corruption feature took another 7 to 8%; it has been replaced.

- **Pass (observer run to 1962):** `cwp_ai_plan_cap_final` is 12 (1200000 in the save) for the USSR from 1946; at least 80% of its points used in 1950 and 1955; construction at 25% of income or more; GDP up 30 to 60% from 1950 to 1958.
- **Watch:** program costs (first number of the weekly expenses) under 20% of income; East Germany, Poland and Korea, which also cross the line: no default, debt under a quarter of the limit.
