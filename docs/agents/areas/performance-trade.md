# Late-game speed: trade centers and refresh intervals

Second part of the speed work ([pop-count.md](pop-count.md) is the first). Target: the late game, about 40 years before the end, runs
at least as fast as vanilla in 1929. **Built on 25 and 26 Dec 2026. Earlier versions were timed (below).** The version on the branch has not been run: it is the fastest one timed,
plus batches for players and without the weekly trades change.

## Trade centers

- World trade is worked out between trade centers, so its cost rises with about the square of their number. In saves: 453 states had
  one in 1946, 632 of 763 in 2004; vanilla has at most 357 in 1929. The weekly `UpdateWorldMarket` step takes 382 ms against vanilla's 105.
- Cause: the AI opens a trade center where a state's yearly GDP passes `TRADE_CENTER_MINIMUM_GDP_*`. Our GDPs are about 100 times
  vanilla's, so nearly every state passes.
- The rule: an AI country with trade centers in a third of its states, rounded up, and in at least three opens no new ones
  (`cwp_ai_can_open_trade_center`; the variable `cwp_trade_centers_full` is refreshed once a year). The capital, the market capital and treaty
  ports may always open one. Standing centers stay, so an old save is hardly affected. Player countries are exempt. Because the count
  is yearly and leaves out centers under construction, a country can pass the limit within a year, and a new country is free until its first yearly update.
- **Merging surplus centers was tried and taken out** (a0286d082 has the working script). In the 2002 save 629 centers became 363 with all
  levels kept. `UpdateWorldMarket` fell from 15 to 8 ms a tick and migration from 11 to 6.5, but `UpdateStateTrades` rose from 15 to 29 and
  `RecalculateModifierNodes` from 9 to 16. Three quarters of a year's industrial growth remained: 9,500 productive levels against
  12,500 (11,900 without the mergers). The moved levels became state-owned, so companies lost 23,000 of their 294,000 levels in three
  months, and a tenth of the staffed trade capacity was still missing a year later.
- Not known: whether fewer centers save time once staffing has settled. To be timed from the November 2003 saves of the two runs.
- **What `create_building` does to a building that stands**: if the scripted level is above the building's own level, the share held by the
  state's owner is SET to the scripted level and other owners keep theirs; if it is lower, nothing happens (ownership records in four saves).

## Weekly trades: tried and taken out

`UpdateStateTrades` takes 16 to 17 ms a tick, vanilla 7. Giving large trade centers far fewer adjustments a week (8 for each center plus 0.15 a level,
vanilla 1 a level) and a higher bar for swapping goods (`AUTONOMOUS_TRADE_STICKYNESS` 3) gave 17.3 against 17.5 (16f84d415,
timed 26 Dec 2026), so it was taken out. A second run with the same change and the 20 million divisor showed 10.7. Not explained: one more
comparison with and without the change is planned.

## Refresh intervals

`common/defines/cwp_performance.txt` makes the game repeat some work less often: government spending plans, investors with nothing to
build, trade prospects of states without a trade center, map markers, flags and alerts. One setting changes play: people inside a
market move only to states at least 90% as attractive as the best one (vanilla 75%). A launch must check that poor states don't empty
(a state that loses its trade center also loses that building's +25% migration pull, which adds to this), that AI governments still
react to deficits and wars in time, and that alerts and map markers don't lag noticeably.

## Batches of private construction

- Each private level the AI queues makes it weigh every building in every state again, about half of what
  `HandleAutonomousInvestment` costs (59 ms a tick before the higher divisor, vanilla 6). When investors queue a level in a profitable, staffed building of 10 or
  more levels, `cwp_invest_batch_effect` queues more with it: 5 in all from 10 levels, 10 from 20, 20 from 100
  (timed so far with 3, 5 and 10). The pool pays as usual.
  The game does not say who ordered a level, so the chance is the private share of the queue, and government orders set it off at times.
- An earlier version (5, 10 and 20 levels, no stop, divisor 5 million) made the queues longer and its task only 7% cheaper, but investors
  gained 12,200 levels in nine months against 10,000 without it. This one stops while the private queue holds `cwp_invest_queue_weeks` (20) of work.
- **Timed 26 Dec 2026** (05d55c57d, so with the weekly trades change that has since been taken out; one session, November 2002 to January 2003; vanilla's pace is 98.1 seconds):

| | Seconds | Tasks, ms a tick | Investment, ms | Growth in a year, levels without companies and trade centers |
|---|---|---|---|---|
| Control (d0309a116) | 115.7 | 199 | 59.8 | 23,985 |
| Divisor 5 million with these batches | 106.8 and 107.8 | 188 | 59.4 | 24,397 |
| Divisor 20 million with these batches | 102.7 and 103.0 | 160 | 34.6 | 25,757 |

  Investment pools ended the year no fuller than in the control (21.0 billion against 21.4). The private queues of a few rich countries
  were short in November 2003 (Japan 4 levels against 134, Germany 177 against 321), so watch those.
- **What the investment task spends its time on** (call stacks of the 20 million run; shares of the simulation thread, so rough): 6.7% is
  weighing every building in every state, 3.3% queueing the levels the game orders, and 4.3% queueing the batches' levels. After each queued
  level the game checks the country's whole queue again, so a level costs the same whether the game or a batch orders it. A batch saves
  only the weighing. An earlier version of this page said larger batches make the task much cheaper; that was wrong.
- **A still higher divisor gives little.** Every country with an investment pool decides at least once a tick. Worked out from the save, at 20
  million only Iberia, the USA and Brazil decide more than once; 40 million brings those to once, about an eighth less weighing.
- Two more limits of the batches: nearly half of the separate orders are abroad, where script would charge the host country's
  pool, so they stay single; and the largest queues (USA, Italy) already hold about 20 weeks of work, where batches stop.
- **Player countries have batches too** (not run yet), because the divisor also applies to them. The game does not say who ordered a level,
  so for a player the effect remembers the number of government levels in the queue; an order that raised it was the player's own, and
  no batch follows for a day. The first order after the start, or after government levels were finished, can slip through; then the usual
  chance applies. The same goes for orders that other countries place in a player's country.
- **The whole branch at 05d55c57d:** 7% faster than the control with 5 million, 11% with 20 million, with the same growth. Besides investment,
  spending plans took 5 ms a tick less, migration 4 and `UpdateAI` 2.
- A launch must check: queue sizes against a run without it, especially in small countries, and growth.
- What the benchmark save (November 2002) shows: private investment takes 60 ms a tick, 19% of all time, more than any other task. It
  runs at about 150 ms a tick for the first ten ticks after each Monday and settles near 25. The private queues hold 6,292 levels but only
  1,886 different sites (USA: 1,259 levels, 213 sites), so most decisions repeat an earlier one: work for a batch. At 5 million the USA decides 7 to 8
  times a tick and needs roughly 60 levels a week. A divisor of 10 million alone built a fifth fewer levels.
- **Timed twice** with a divisor of 20 million, batches of 3, 5 and 10, and no trade center closed: 105.9 and 113.1 seconds for November 2002 to January 2003, against 113.6, 116.4 and 118.0
  before. On average 5 to 6% faster, but one timing can be off by about 4 seconds either way. The task dump is steadier: 165.0 and 168.5
  ms a tick against 199.1. Vanilla's pace is 98.1 seconds. Repeat each arm at least three times before believing a difference of 5 seconds.
- Growth, November 2002 to November 2003, per 365 days: 11,900 productive levels against 12,500 without the change, 5% less, one run each and
  within what separates two runs. All building levels: 24,800 against 35,900, but half of that count is not construction by investors:
  trade centers (the fault above), army logistics (Brazil and France armed in one run only) and ownership levels of companies.

## What is left, and what the big changes could give

A benchmark tick (November 2002 to January 2003) took 199 ms in listed tasks on the control and 165 to 168 with the first investment
settings; vanilla's 1929 tick takes 115. Time outside the tasks is already no longer than vanilla's. All savings below are estimates from
task times and saves, not timings. 10 ms a tick is about 3.7 seconds of the benchmark's 113 to 118.

| Change | At most | Why |
|---|---|---|
| Private investors deciding less often (divisor 20 million) | already in | 35 against 59, timed; growth held |
| Trade centers limited from 1946 | 12 ms | world market 8 and migration 4, as with the merged centers. Only in campaigns started with the rule |
| Industrial sites steered from 1946 | 8 ms | 9 to 16% fewer pops. Only in campaigns started with the rule |
| Stricter steering (100 levels first) | under 1 ms | 1% fewer pops |
| Fewer states, 10% or 18% | 6 or 11 ms | investment, spending plans, migration and shortages (62 ms) taken as proportional to states |
| Larger building levels, twice the size | not on top | fewer orders did not make the task cheaper (above); the whole economy would need new numbers |

- **Sites in January 1962**, one run each and different builds, so only a hint: 1,925 industrial sites in closed states with the site rule against
  2,118 without it, and 6% fewer pops in industry although it has 17% more levels. The rule works, but slowly. India with Pakistan had 800
  productive levels against 1,300, China 670 against 810, so poor giants need watching.
- An old campaign can't show the two rules that work from 1946, so the benchmark save understates a new campaign on the same build.
- **The test that removed small sites** (`arm-cutsites`, about 30% of all buildings) took listed tasks from 235 to 206 ms a tick. 12 of those 29 ms
  were private investment, which a higher divisor also goes after, and 8 were employment, which had been unusually dear in the comparison run.
  About 10 to 15 ms are the sites' own.
