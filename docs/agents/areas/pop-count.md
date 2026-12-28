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
  between runs anyway, but the missing levels are probably real. We therefore used 5 million (about 160 decisions a tick), until investors
  were made to order several levels at once: with that, 20 million holds the growth ([performance-trade.md](performance-trade.md)).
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
- Playing as Iberia instead of observing took the same time (55.1 seconds for August 2002).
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
largest incorporated states, and at least a quarter of all, always pass this bar (a second, stricter step follows below). Existing sites always expand. The rural states and coalfields marked by their journal entries (`cwp_cs_mark`, `cwp_coal_mark`) also stay open, because the entries wait for new factories there. Player countries and countries with fewer
than 4 states are exempt. The numbers are in `common/script_values/cwp_site_values.txt`; `cwp_site_update` refreshes the threshold once
a year and at the start, so new countries and old saves are exempt until their next yearly update. In 2002, 15 of 58 American, 28 of 96
Soviet and 18 of 34 Chinese states would be open.

- **Stricter since 26 Dec 2026, untested in game, own commit:** until the country has 100 levels of a kind (`cwp_site_spread_levels`), only its three largest incorporated
  states and states of 50 million people or more may open it; then the other states above the bar may too. It adds little: of the
  2002 save's 45,000 pops in these kinds, at most 1,300 (1% of all pops) sit in sites it would have stopped, against 18,000 (16%) in
  states the first rule closes. The first rule is what matters, and no old save shows it.
- **Tiny sites close** (`cwp_site_close_tiny`, new form of 27 Dec 2026, tested 28 Dec): from 1965, once a year, an AI country of 4 states or more gives up about a quarter of its industrial
  sites of 4 levels or fewer that haven't grown for a year, if it has 40 levels of the kind, a larger site stands elsewhere and the site is owned wholly at home. The AI may not open that
  industry there again for ten years, except the country's first. Farms and mines stay: land and deposits keep them small, and nothing stops them from reopening. Homes of regional specialities that need so few
  levels, such as Scotch whisky, are exempt; add new ones to `cwp_site_has_speciality`. The size a year ago is kept on the state (`cwp_site_tiny_<type>`), so a new site gets time to grow.
  - **Tested form** (round 13, Nov 2002 to Nov 2003, everything closed at once, no wait for growth): the year took 373.2 s against 398.4, **6.3% faster**. The same save and files give the same
    world, and repeated years differed by 0.6% at most. 1,300 more sites closed than in the base run, pops 4% fewer. Workforce in jobs 83.0% against 83.2%, small peoples (under 2% of their
    state) 75.8% against 75.7%. A year's growth 12,300 levels against 16,800, of which 2,400 are the closed levels. World GDP 0.2% lower, 529 companies against 532.
    It also closed farms, mines and rigs, about a fifth of the sites, so today's rule saves a little less, and only after about five years.
  - **Today's rule** (round 14, all due sites closed in January 2004 instead of a quarter a year): the year from February 2004 took 365.7 s against 382.9 with the rule off, **4.5% faster**. About 1,000
    industrial sites fewer. After that year: levels 0.3% lower, GDP 2% higher, 542 companies in both, workforce in jobs 82.5% in both, small peoples (under 2% of their state) 72.8 against 73.5%. Of 194 sites
    closed in the first fifteen months, one had reopened by February 2005. No country above 800 levels ended more than 4% behind. No new error lines.
  - To check in a long run: that poor countries still industrialize.
  Capitals, treaty ports, homes of a regional speciality and, in the combined test build, states marked by the countryside and coalfield
  journal entries (`cwp_cs_mark`, `cwp_coal_mark`) are left out. The figures come from the speed branch, before those marks.
- **Two other cuts from round 13, not on the branch:** all surplus trade centers closed at once, 5.3% faster, but world GDP 6% and a year's growth 17% lower (the slow closing already on the
  branch gets there with less harm, and a new campaign never opens them); a stricter hiring limit (`POPS_PER_PROFESSION_LOG_BASE` 10,000), 2.6% faster, but small peoples' workforce in jobs
  falls from 75.7 to 71.2%, about 2.3 million people. All cuts together: 13.9% faster over the year, 68.9% of small peoples' workforce in jobs.
- **Work for poor countries:** India's and China's largest states stay open through the 50 million line. In the 2002 save, before either rule could act, people without
  work were 12% in closed states, 20% in the states that now wait for the 100 levels, 14% in the three largest and 24% in countries of under 4 states (exempt).
  Farms, mines, services, power and government buildings open anywhere as before.
  A small poor economy may never reach 100 levels of a kind, so there the three largest states is the lasting rule. With up to 12 states
  that is what the first rule mostly gave already. Compare Pakistan, Egypt and Congo in a run, and lower the 100 if they fall behind.
- **To time:** the new check adds up a country's levels inside `possible`, only for states between the two bars. If the spending and
  investment tasks get dearer, store the answer once a year instead.
- Local goods (power, telecommunications, services), farms, mines, transport and government buildings are left alone.
- On paper, about 1,900 sites opened between 1947 and 2002 would have been stopped, with 7% of the pops. That is an upper bound:
  their levels and workers go elsewhere. Of the sites already standing, only the tiny ones close (above).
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
  run each, so single peoples' numbers are uncertain. From 1946 it is untested: compare small groups' joblessness and numbers in
  1962. If they suffer, try a minimum of 3 first.
