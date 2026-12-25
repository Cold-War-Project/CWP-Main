# Late-game speed: pops, buildings and investment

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

**Every time in this section and the next was taken in the 3D view, zoomed in on Iberia**, unless it says paper map. That view costs
about 9 to 10% of the running time. These times can be compared with each other, but not with the ones under "Measured against vanilla",
which were all on the paper map. Time all future runs on the paper map (loading a save resets the view).

- A game year takes 9.8 minutes (before any change on this page, with all city buildings drawn). The date stands still for about 5.4
  seconds every Monday, the weekly update (4.4 to 7.3 seconds, 19 Mondays). Other days take about 1.1 seconds. Mondays are 44% of the time.
- The first of the month shows no such stall, so the monthly script is not what freezes the game. A 1 January was not recorded.
- Over 30 runs to 1991 of about 15 builds (115,000 to 169,000 pops), 10,000 more pops go with 0.8 more minutes a year. Pops explain
  about two thirds of the differences (R² 0.66); buildings, ownership records and units add nothing once pops are counted. It is a
  correlation, so estimates in minutes on this page are rough.
- Merging, timed: 7.23 minutes against 7.37 for 1 April to 1 January, 1.8% faster and inside the noise. Mondays were no faster. Live
  pops were 138,300 with merging against 143,200 without it (3.4% fewer), far below the ceiling. Merging is not the answer and is no longer in.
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
  pops as before. In its end save, 13 months later, the world had gained 16,900 productive levels a year, against 21,250 in the plain
  run and 19,400 in the hiring limit's run (one count for every run on this page: farms, mines, factories, power and services; no
  government, military, trade, port or ownership buildings). World GDP grew 2.7% a year against 3.1% and 4.7%. GDP differs that much
  between runs anyway, but the missing levels are probably real. We therefore use 5 million (about 160 decisions a tick), which keeps
  nearly all of the drop and lets rich countries decide twice as often. It also applies to a player's private investors: to check, a
  rich player country's investment pool and private queue over a few years.
- **Nine months with everything on this page (c20136193): 6.38 minutes against 7.37, 13.5% faster**, about 8.5 minutes a game year. Of a
  tick's 353 ms, about 40% passes outside the simulation steps the game lists, as before. Over the year from January 2003 the world
  gained 21,900 productive levels (plain hotfix 21,250), GDP grew 3.0% (3.1%) and the investment pools ended at 22.4
  billion (21.6). Pops fell to 120,600 (145,700). Joblessness among
  groups under 2% of their state was 23.8% (21.7%). This still included the pop merging, so expect a little less without it. A year
  is too short to show what the rule on new industrial sites does; that needs a run from 1946.
- **Shorter construction queues, tried and taken out** (revert 63fa32361 to get them back). Each investment decision looks through its
  country's queue, so the AI was allowed about a third as many projects (`CONSTRUCTION_MAX_NUM_*_CONSTRUCTIONS_SCALED` 0.015, upper
  limits 300 and 30), with every source of `country_max_weekly_construction_progress_add` four times as high so that the same output
  could be used. Nine months took 6.30 minutes: 1.3% less, within the reading error. Queues held 2,900 projects instead of 6,000,
  22,800 levels were gained, and GDP grew 4.2%, though GDP differs that much between runs anyway. As a gameplay change it finishes a
  project up to four times sooner when the country has the output, with fewer under way at once.
- **Don't trust one-month tests when a limit is lowered.** August 2002 took 55.1 seconds on the hotfix, 49.0 on c20136193 and 42.0 with
  the shorter queues. The save's queues were far above the new limit, so the AI made no investment decisions until they had drained.
- **The launch option `-disable_renderframeifneeded` works.** August 2002 on the hotfix took 40.1 seconds with it against 55.1 (27% faster;
  an earlier, looser run gave 25%). It stops the game from drawing between the steps of a tick. The price is about 16 frames a second
  while time runs at speed 5 and slow menus; a paused game is normal. Only the player can set it. On
  this branch without the pop merging (a3ae9a203) the month took 49.5 seconds, and 38.5 with the option: 30% under the plain hotfix.
- Zoomed out to the paper map the same month took 49.7 seconds, 10% faster. With the closer update (d0309a116) a quarter of
  the same campaign took 118.0 seconds there, against 129.4 and 131.8 zoomed in on Iberia. On the paper map the
  launch option saves 18%: August 2002 took 35.6 seconds with it and 43.7 without (d0309a116, one run each), at 6 to 13 frames a second
  against 47 to 59.
- **Time outside the listed steps** was 158 ms a tick in August 2002, 55 in October 1947 (October 1947 took 13.5 seconds in all), 154 on
  the paper map and 100 with the launch option. So it grows with the world, but not with pops, queues or 3D objects on the map.
- Playing a country costs nothing extra: August 2002 took 55.1 seconds as Iberia, 52.8 as the USA and 55.1 as an observer.
- Tried on top and dropped, no clear gain: 5 to 10 levels per investment decision (48.0), following a finished level with another (49.3),
  and slower wage changes, hiring retries, trade, politics and migration together (49.2). Frame caps, vsync off and the lowest graphics
  preset did not help either.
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
- **Checked in a run from 1946 to January 1960** (combined test build 3618f1d19, observer; it holds many other changes, so it can clear
  the rule but not measure it). The rule holds for government and investors alike: 19 of 623 new industrial sites (3%) stood in states
  that would be closed, against 17 to 18% in two runs without it.
- India kept up. Its industry rose from 312 levels in 1950 to 512 in 1960. Three older runs had 351 to 387 by 1962, a fourth 752. Its
  GDP grew 5.0% a year, against 3.6 and 5.1% in two of them. World industry was 14% above the fourth run in January 1958.
  If India ever lags, lower `cwp_site_population_cap` first; 15 million opens more states in India and China.
- The USSR had 2,276 levels in 1960. Three older runs had 2,769 to 3,197 around 1962, the fourth 1,963. In the test run and in the fourth
  run, which had no rule, it was in debt with an empty treasury by 1958 and had 13 and 5 building projects; the richer runs had 119 and
  158 in 1956. So lack of money is the likely brake, not the rule. `cwp_ai_plan_industry` builds one project per state and type; look
  again once Soviet finances are fixed.
- Chinese industry stood still from 1957 to 1960 (197 to 199 levels), also in debt. Not explained.
- Not known: what happens to a queued site when its state drops below the threshold.
- The other AI knobs (`PRODUCTION_BUILDING_STATE_RANDOM_FACTOR`, `economy_of_scale_ai_factor`) only shift odds and were left alone.

## Drawing the cities

`common/defines/cwp_graphics.txt` had switched off the limit on city buildings drawn from far away, on top of a denser city grid
(`GRID_SCALE` 0.6, vanilla 1.1). Vanilla hides 70% of a city's buildings at a camera distance of 400 and 95% from 600; we now use its
values again. Cities grow through the campaign, so this may weigh most on late years and weak graphics cards. On the test
machine it saved no game time (7.33 minutes against 7.37). To check
in game: a big late city at camera distances of about 300, 400 and beyond 600, by day and night, for emptiness, popping and lights.

## Stronger pop merging: tried and taken out

Vanilla merges a pop into another of its profession in the same building under 30 to 50 workers, if the building has 3 or 4 such pops.
We tried under 100 workers, climbing to 250 when the world has 100,000 pops, from 2 such pops up (`POP_MERGE_*`, commit 25c5e0e86). It
saved 1.8%, inside the reading error, and small peoples would have paid for it, so vanilla's values are back. What we knew about it:

- **At most 19% of late pops qualify** (25,900 of 134,800 in 1991, 26,700 of 143,100 in 2002). Expect less: about 6,000 pops that
  already meet vanilla's own limits are still there in both saves, because the clean-up is slow, tiny pops keep forming, or the rule
  has conditions we don't know.
- **Small peoples lose the most.** If the largest pop of a group absorbs the rest, 0.04% of the world changes culture in one pass, and
  about as many change religion. The two worst cases lose 11% (25,000 people) and 3% (106,000) in 1991, 5% and 4% in 2002. At a
  limit of 500 it is 24% and 4% in 1991, 13% and 11% in 2002. Merging repeats, so a long run must compare small peoples' totals.
- **It also acts early.** 11% of pops qualified in January 1947.
- The workforce limit also applies to unemployed pops, which the counts above leave out.

## Two neighbouring settings

- `POP_DISSOLVE_MAX_TOTAL_SIZE` (vanilla 100 people) clearly works: the number of employed pops per size nearly doubles just above it.
  Don't raise it. It turns workers into dependents, so professions with about 100 jobs a level might never stay staffed.
- `POPS_PER_PROFESSION_LOG_BASE` (vanilla 10) caps how many pops of a profession a building hires, and group sizes in the saves fit
  that. We use base 100 with `MIN_POPS_PER_PROFESSION` 2, so nearly all jobs in a building go to at most three different pops. After
  thirteen months in the 2002 save, joblessness was 17.1% against 17.0% without the limit, and staffing was unchanged. Among groups
  under 2% of their state it was 24.8% against 21.7%, and a few small peoples were hit harder (Sephardic Jews 29% against 20%). One
  run each, so single peoples' numbers are uncertain. From 1946 to 1960 (3618f1d19) small peoples did not suffer: 1.7% of the workers
  in groups under 2% of their state were jobless, against 0.8 to 4.9% in three older runs in 1962, and peoples under 2 million grew at
  the same median rate as before (7% from 1950 to 1958). Subsistence farms are not bound by the limit. If a later run shows harm, try a
  minimum of 3 first.

## Measured against vanilla (25 Dec 2026)

An unmodded vanilla 1.15.2 campaign in August 1929, loaded fresh on the same machine as observer, took 32 s for September and 130 s
for September to December: 1.07 s a day, or 6.5 minutes a year. Ours, all loaded fresh from one save of January 2003 and timed from
1 April 2003 to 1 January 2004:

| Build | Minutes | Seconds a day | Against vanilla |
|---|---|---|---|
| hotfix 0.3.2 (cd2405ae3) | 5.78 | 1.26 | 18% slower |
| closer update with these changes (ce855fc47) | 5.31 | 1.16 | 9% slower |
| these changes alone (a3ae9a203) | 5.28 | 1.15 | 8% slower |

**Read the 9% with care.** The January 2003 save had already run for months with these changes and with pop merging: it holds 123,100
live pops, against 143,100 in the original save of August 2002. On that original campaign, also on the paper map:

| Build | Timed | Seconds a day | Against vanilla |
|---|---|---|---|
| hotfix (3a812e788) | August 2002: 49.7 s | 1.60 | 50% slower |
| closer update (d0309a116) | 1 November 2002 to 1 February 2003: 118.0 s | 1.28 | 20% slower |

The two cover different months, so their difference is not a clean measure of the update's gain. That is 8% on the lighter save, and
13.5% for c20136193, which also merged pops, over nine months of the original campaign (both runs in the 3D view).

**Long sessions do not slow the game.** We suspected it, because runs that never reloaded were 15 to 19% slower than fresh loads. But those
runs were in the 3D view, and a load opens on the paper map. On the paper map (1962 save run to 1966, d0309a116) half a year took 96.5
seconds before a save and reload and 95.1 after. The view explains 9 to 10 of those 15 to 19%; the rest is unexplained.

Vanilla's world of 1929 has 126,500 pops, 16,400 buildings and 11,600 army units; ours of 2002 has 143,100, 24,700 and 22,000. Time
in tasks, in ms a tick (vanilla September 1929, ours December 2003):

| Task | Vanilla | 0.3.2 | These changes |
|---|---|---|---|
| All tasks | 115 | 205 | 169 |
| HandleAutonomousInvestment | 6 | 64 | 37 |
| UpdateWorldMarket | 3 | 15 | 15 |
| UpdateBuildingSpendingPriorities, both stages | 3 | 11 | 14 |
| ProcessEconomicMigration | 7 | 15 | 14 |
| UpdateStateTrades | 7 | 23 | 13 |
| RecalculateModifierNodes | 9 | 13 | 14 |

Private investment is the only large gap. A call stack profile (2 to 16 September 2002) puts 17% of the simulation thread there, most of it
in scoring every state for every building type again, the rest in checks each time something is queued. Each other gap is worth 4% or less
of the running time even if it closed completely.

Tried on that step and dropped, both over the same nine months:

- **5 to 20 levels a decision** (script on `on_start_expanding_building`): 5.17 minutes against 5.28, inside the reading error. Small countries
  ended up with years of queued work (Iraq 306 levels, 630 weeks).
- **Keeping the chosen state four times longer** (`MIN_`/`MAX_TICKS_TO_UPDATE_BUILDING_SPENDING_STATE` 400/800): 5.12 minutes, but the same
  task time (169.4 ms a tick against 169.1). Investment itself got no cheaper.
