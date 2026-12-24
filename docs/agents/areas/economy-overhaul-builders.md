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
