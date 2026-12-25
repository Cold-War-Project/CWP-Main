# The number of pops, and merging the tiny ones

Part of the performance work Jack asked for on 2026-12-24 (players call the game unplayable after 2000). Script cost is a separate
subject.

## What was measured, from saves (24 Dec 2026)

`python3 -I tools/perf/census.py <save.v3> ...` prints one line per save.

| | 1947 (60269e37e) | 1962 (60269e37e) | 1991 (a8a767bc6) | 2002 (a player's Iberia game, build unknown) |
|---|---|---|---|---|
| Pops with people in them | 51,000 | 70,000 | 135,000 | 143,000 |
| of them under 1,000 people | 19,000 | 28,000 | 56,000 | 58,000 |
| Buildings | 15,600 | 17,300 | 22,300 | 24,700 |
| Ownership records | 17,300 | 21,100 | 46,700 | 46,500 |
| Army and air units | 4,100 | 5,200 | 16,500 | 22,000 |
| Political movements | 830 | 1,140 | 1,280 | 1,260 |
| Journal entries | 7,500 | 6,900 | 6,300 | 6,100 |

Observer runs of another build (ace92bc98) took about 2.8 minutes a game year in 1946-55, 3.7 in 1956-65 and 7.9 in 1986-91. That
rises about as fast as the pops, but units and ownership records grow too, so it does not prove the cause. No run after 1991 has been
timed.

## Timed on the test machine (24 Dec 2026, hotfix build, the 2002 save, observer, speed 5)

- A game year takes 9.8 minutes (before any change on this page, with all city buildings drawn). The date stands still for about 5.4
  seconds every Monday, the weekly update (4.4 to 7.3 seconds, 19 Mondays). Other days take about 1.1 seconds. Mondays are 44% of the time.
- The first of the month shows no such stall, so the monthly script is not what freezes the game. A 1 January was not recorded.
- Over 30 runs to 1991 of about 15 builds (115,000 to 169,000 pops), 10,000 more pops go with 0.8 more minutes a year. Pops explain
  about two thirds of the differences (R² 0.66); buildings, ownership records and units add nothing once pops are counted. It is a
  correlation, so estimates in minutes on this page are rough.
- Merging, timed: 7.23 minutes against 7.37 for 1 April to 1 January, 1.8% faster and inside the noise. Mondays were no faster. Live
  pops were 138,300 with merging against 143,200 without it (3.4% fewer), far below the ceiling. Merging is not the answer.
- The mod's monthly to yearly pulse scripts, switched off: 7.20 minutes for the same nine months, 2.3% under the 7.37 of the plain
  build and inside the reading error of about 2.5%. Mondays took 5.5 seconds on average, against 5.4. Pulse script of the hotfix is
  not the cause. Scripts the engine evaluates outside the pulses (AI weights, journal entries, `possible` blocks) were not switched off.
- The hiring limit below: 6.93 minutes against 7.37, 6% faster, with 15% fewer live pops (122,200 against 143,200). Mondays were no
  shorter (5.5 seconds). So 10,000 pops are worth about 0.25 minutes a year (0.15 to 0.4 with the reading error), a third of what the
  30 runs suggest. Those runs differ in more than pops. Use 0.25 for estimates.

## What fills the time (profile of the 2002 save, 24 Dec 2026)

90 seconds of samples; the reports list only the larger functions, so shares are rough.

- About 44% of the processor time is drawing (main thread, render thread, four render workers), 56% is simulation. The test machine
  has 4 cores, so drawing and simulation compete.
- The simulation thread ("Network/Session") is busy about 80% of the time while its helpers are busy 35 to 40%, so much of a tick
  runs one step after another. It spends about 4% of its samples waiting for its helpers.
- Of what the report shows of that thread, goods and markets take 18% and choosing what to build at least 13%.
- **Investment decisions multiply with money.** The game makes one private investment decision per tick for every 500,000 of weekly
  investment (`AUTONOMOUS_INVESTMENT_UPDATE_COUNT_DIVISOR`; vanilla warns that a low value costs performance), at least one per
  country. Our budgets are about 100 times vanilla's. Worked out from the saves that is 138 a tick worldwide in 1947, 131 in 1962,
  288 in 1991 and 476 in 2002. The construction queues each decision may look through grew from 680 entries (1947) to 4,850 (1991) and
  6,770 (2002). A divisor of 10 million brings 2002 back to about 140. **Timed: 6.75 minutes against 7.37, 8% faster**, with as many
  pops as before. In the end save, 13 months later, the world had gained about 21,500 productive levels a year, against 26,300 in the
  plain run and 24,500 in the hiring limit's run; world GDP grew 2.7% a year against 3.1% and 4.7%. GDP differs that much between runs
  anyway, but the missing levels are probably real. We therefore use 5 million (about 160 decisions a tick), which keeps nearly all of
  the drop and lets rich countries decide twice as often. That value has not been timed.
- **Shorter construction queues.** Each investment decision looks through its country's queue. The AI may now queue about a third as many
  projects (`CONSTRUCTION_MAX_NUM_*_CONSTRUCTIONS_SCALED` 0.015, vanilla 0.05; upper limits 300 and 30, vanilla 999 and 99), and every source of
  `country_max_weekly_construction_progress_add` (base values, five technologies, command economy, interstate highways) is four times
  what it was, so on paper the same construction output can be used at every date. Change the two together. Two AI backstops that count queued
  levels were lowered with it (`cwp_ai_effects.txt`). For players: a project finishes up to four times sooner if the country has the
  construction output, and fewer run at once. Monuments, canals and wartime
  barracks are quicker too.
- **Nine months with everything on this page (550a04462): 6.30 minutes against 7.37, 14.5% faster**, about 8.4 minutes a game year.
  Part of the game's memory was swapped out in that run, which may have cost a little. Between January 2003 and January 2004 the world
  gained about 22,800 productive levels a year (hotfix 21,250 on the same count), GDP grew 4.2% (3.1%), the investment pools ended at
  21.8 billion (21.6), and queues held 2,900 projects (6,600). All of the gain is in the simulation steps; about 143 ms a tick passes
  outside them, as before.
- **Don't trust one-month tests of the queues.** August 2002 took 55.1 seconds on the hotfix, 49.0 with everything before the queues and
  42.0 with them. But the save's queues were far above the new limits, so the AI made no investment decisions until they had drained.
  By December 2003 the queues stood at their limits and investment took 52 ms a tick again, against 59 before the shorter queues in
  that August. So the queues' lasting effect on speed is probably small. A nine-month run without them is still to be timed.
- Tried on top and dropped, no clear gain: 5 to 10 levels per investment decision (48.0), following a finished level with another (49.3),
  and slower wage changes, hiring retries, trade, politics and migration together (49.2). Frame caps, vsync off and the lowest graphics
  preset did not help either. The launch option `-disable_renderframeifneeded` cut a tick from 414 to 312 ms once, with a choppy picture.
- A profile of a 1947 save (another build, 534ce2ec7) fits this. The functions that value a possible building, count the construction
  queue and work out free arable land are among the largest of the simulation thread in 2002 and missing from the 1947 list.
  Everything else shown there grew two to seven times per game week.
- The drawing share depends on the view: 2002 was recorded zoomed in over France and Iberia, 1947 on the zoomed-out paper map, where
  drawing took about 31%. All timed runs had vsync on and no frame cap.
- Used trade capacity grew from 47,000 (1947) to 793,000 (2002). To be timed as well.

## What the pops are made of

Pops with a job = buildings x professions per building x cultures per job x religions per culture. In January 1947: 14,981 x 2.36 x
1.16 x 1.16 = 47,000. In the 2002 save: 23,827 x 2.44 x 1.75 x 1.29 = 132,000, plus 11,000 without a job. What goes if one factor
alone is cut by a fifth (paper estimates on the 2002 save):

| Cut | Pops gone | What moves |
|---|---|---|
| Buildings: the smallest fifth moved to the same type elsewhere in the country | 13% | 0.6% of levels |
| The smallest half of the buildings | 38% | 6.6% of levels |
| The smallest fifth of the states merged into another of the country | 4.6% | |
| The smallest fifth of the cultures in each state | 2.3% | 0.16% of people |
| The smallest fifth of the religions in each state | 1.3% | 0.02% of people |

**Faster assimilation does not pay.** If every minority that is neither at home nor primary in its state were gone, 14% of pops would
go. But assimilating pops only disappear below 100 people, and they first create pops of the new culture where none exists. Tripled
assimilation for 27 years removes about 4,000 pops, creates up to 6,700, and leaves a quarter of today's assimilating minorities.

## AI industry is stacked in populous states

`cwp_ai_can_open_site` (`common/scripted_triggers/cwp_site_triggers.txt`) is in the `possible` block of all industry and of banks,
hotels, media and skyscrapers. In an AI country, government and investors open a kind of industry that a state lacks only if the state
has at least 1.25 times the country's average state population, or 50 million people, or the country has none of it yet. The three
largest incorporated states, and at least a quarter of all, always qualify. Existing sites always expand. Player countries and countries with fewer
than 4 states are exempt. The numbers are in `common/script_values/cwp_site_values.txt`; `cwp_site_update` refreshes the threshold once
a year and at the start, so new countries and old saves are exempt until their next yearly update. In 2002, 15 of 58 American, 28 of 96
Soviet and 18 of 34 Chinese states would be open.

- Local goods (power, telecommunications, services), farms, mines, transport and government buildings are left alone.
- On paper, about 1,900 sites opened between 1947 and 2002 would have been stopped, with 7% of the pops. That is an upper bound:
  their levels and workers go elsewhere. Nothing happens to sites already standing.
- Side effects to watch: smaller states of large countries industrialize less and may have more unemployed or emigrants, big states run
  out of workers and infrastructure sooner, a company tied to a small state is formed less often by the AI, and a player investing
  abroad meets the same limit (the build tooltip says why).
- `cwp_ai_plan_industry` (planned economies) builds one project per state and type, so fewer open states mean fewer projects at once.
  Compare unused Soviet construction with a run without the rule.
- India is the country to compare with and without the rule (industry levels, peasants in the closed states, GDP by 1962): 16 of the 17
  sites it opened from 1950 to 1962 in an older run stood in states the rule closes. If it falls behind, lower
  `cwp_site_population_cap` first; 15 million opens more states in India and China and hardly touches smaller countries.
- Not known: whether `possible` binds private and foreign investors, and what happens to a queued site when its state drops below the
  threshold. A launch must check both.
- The other AI knobs (`PRODUCTION_BUILDING_STATE_RANDOM_FACTOR`, `economy_of_scale_ai_factor`) only shift odds and were left alone.

## Drawing the cities

`common/defines/cwp_graphics.txt` had switched off the limit on city buildings drawn from far away, on top of a denser city grid
(`GRID_SCALE` 0.6, vanilla 1.1). Vanilla hides 70% of a city's buildings at a camera distance of 400 and 95% from 600; we now use its
values again. Cities grow through the campaign, so this may weigh most on late years and weak graphics cards. Not timed yet. To check
in game: a big late city at camera distances of about 300, 400 and beyond 600, by day and night, for emptiness, popping and lights.

## The settings (`common/defines/cwp_defines.txt`)

Vanilla merges a pop into another of its profession in the same building under 30 to 50 workers, if the building has 3 or 4 such pops.
We merge under 100 workers, climbing to 250 when the world has 100,000 pops, from 2 such pops up.

- **At most 19% of late pops qualify** (25,900 of 134,800 in 1991, 26,700 of 143,100 in 2002). Expect less: about 6,000 pops that
  already meet vanilla's own limits are still there in both saves, because the clean-up is slow, tiny pops keep forming, or the rule
  has conditions we don't know.
- **Small peoples lose the most.** If the largest pop of a group absorbs the rest, 0.04% of the world changes culture in one pass, and
  about as many change religion. The two worst cases lose 11% (25,000 people) and 3% (106,000) in 1991, 5% and 4% in 2002. At a
  limit of 500 it is 24% and 4% in 1991, 13% and 11% in 2002. Merging repeats, so a long run must compare small peoples' totals.
- **It also acts early.** 11% of pops qualify in January 1947, so balance baselines from older builds can move.
- **Other game rules move too:** the minor rule climbs to 100 workers, and the aggressive one goes from 250 to 500.
- The workforce limit also applies to unemployed pops, which the counts above leave out.

## Two neighbours of these settings

- `POP_DISSOLVE_MAX_TOTAL_SIZE` (vanilla 100 people) clearly works: the number of employed pops per size nearly doubles just above it.
  Don't raise it. It turns workers into dependents, so professions with about 100 jobs a level might never stay staffed.
- `POPS_PER_PROFESSION_LOG_BASE` (vanilla 10) caps how many pops of a profession a building hires, and group sizes in the saves fit
  that. We use base 100 with `MIN_POPS_PER_PROFESSION` 2, so nearly all jobs in a building go to at most three different pops. After
  thirteen months in the 2002 save, joblessness was 17.1% against 17.0% without the limit, and staffing was unchanged. Among groups
  under 2% of their state it was 24.8% against 21.7%, and a few small peoples were hit harder (Sephardic Jews 29% against 20%). One
  run each, so single peoples' numbers are uncertain.
