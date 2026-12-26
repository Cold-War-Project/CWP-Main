# Late-game speed: trade centers and refresh intervals

Second part of the speed work ([pop-count.md](pop-count.md) is the first). Target: the late game, about 40 years before the end, runs
at least as fast as vanilla in 1929. **Built on 25 Dec 2026. Run once with a fault (below); the corrected version has not been run.**

## Trade centers

- World trade is worked out between trade centers, so its cost rises with about the square of their number. In saves: 453 states had
  one in 1946, 632 of 763 in 2004; vanilla has at most 357 in 1929. The weekly `UpdateWorldMarket` step takes 382 ms against vanilla's 105.
- Cause: the AI opens a trade center where a state's yearly GDP passes `TRADE_CENTER_MINIMUM_GDP_*`. Our GDPs are about 100 times
  vanilla's, so nearly every state passes.
- The rule: an AI country has trade centers in at most a third of its states, rounded up, and never fewer than three are allowed.
  `cwp_ai_can_open_trade_center` stops new ones once the country is full. Once a year the smallest surplus centers merge in pairs, at most
  two mergers per country, so no level is lost (two of equal size gain one), but a moved level trades only once its jobs are filled. The capital, the market capital
  and treaty ports keep theirs and may always open one. Player countries are exempt. Numbers: `common/script_values/cwp_trade_center_values.txt`.
- The limit is checked once a year, so a country just below it can pass it in between; the next years close the surplus.
- On paper: 344 centers instead of 632 in 2004. The largest countries take about ten years to get there from 1946.
- **What `create_building` does to a building that stands** (ownership records in four saves, 25 and 26 Dec): if the scripted level is above the
  building's own level, the share held by the state's owner is SET to the scripted level and other owners keep theirs (183 private levels
  and a scripted 249 gave 432; a scripted 532 after that gave 715, not 964). If it is lower, nothing happens. The reference says the larger
  of the two levels counts. Hence the mergers: the larger center of a pair moves into the smaller, scripted as the state's share
  there plus the levels that move in.
- Side effect: moved levels become state-owned, whoever held them. AI governments can sell them again. In a campaign from 1946 this
  concerns the smallest centers only; in a late save about a fifth of all levels.
- Runs so far: f5173e6ae closed 268 centers but doubled the rest (73,000 to 115,000 levels), so its speed says nothing about the rule;
  its `UpdateWorldMarket` halved. e73aa3342 lost 1,800 levels in a year. eddbe25ef closed 267 and lost 5% of the levels in the second
  and third pass; corrected since, not run.
- **To test at once in a late save** (the console has no `effect` command), fire a hidden test event, in the test copy only, with the
  line below, on two or three days in a row, since one pass closes at most half of a country's centers:
  `every_country = { limit = { is_player = no } cwp_trade_centers_move = { COUNT = 100 } cwp_trade_centers_mark = yes }`
- A launch must check: the world's total levels stay nearly the same when centers merge, whether AI governments sell the moved levels, whether the smaller state can staff them, exports, shortages, and the build tooltip.

## Refresh intervals

`common/defines/cwp_performance.txt` makes the game repeat some work less often: government spending plans, investors with nothing to
build, trade prospects of states without a trade center, map markers, flags and alerts. One setting changes play: people inside a
market move only to states at least 90% as attractive as the best one (vanilla 75%). A launch must check that poor states don't empty
(a state that loses its trade center also loses that building's +25% migration pull, which adds to this), that AI governments still
react to deficits and wars in time, and that alerts and map markers don't lag noticeably.

## Batches of private construction

- Each private level the AI queues makes it weigh every building in every state again, about two thirds of what
  `HandleAutonomousInvestment` costs (37 ms a tick, vanilla 6). When investors queue a level in a profitable, staffed building of 10 or
  more levels, `cwp_invest_batch_effect` queues more with it: 3 in all from 10 levels, 5 from 20, 10 from 100. The pool pays as usual.
  The game does not say who ordered a level, so the chance is the private share of the queue, and government orders set it off at times.
- An earlier version (5, 10 and 20 levels) gained nothing, because the queues doubled and every new entry checks the whole queue. This
  one stops while the private queue holds `cwp_invest_queue_weeks` (20) of work.
- A launch must check: queue sizes against a run without it, especially in small countries, and growth.
- What the benchmark save (November 2002) shows: private investment takes 60 ms a tick, 19% of all time, more than any other task. It
  runs at about 150 ms a tick for the first ten ticks after each Monday and settles near 25. The private queues hold 6,292 levels but only
  1,886 different sites (USA: 1,259 levels, 213 sites), so most decisions repeat an earlier one: work for a batch. At 5 million the USA decides 7 to 8
  times a tick and needs roughly 60 levels a week, so the divisor goes to 20 million together with the batches. Test growth: a divisor of 10
  million alone built a fifth fewer levels.
- **Timed twice** without any trade center closed: 105.9 and 113.1 seconds for November 2002 to January 2003, against 113.6, 116.4 and 118.0
  before. On average 5 to 6% faster, but one timing can be off by about 4 seconds either way. The task dump is steadier: 165.0 and 168.5
  ms a tick against 199.1. Vanilla's pace is 98.1 seconds. Repeat each arm at least three times before believing a difference of 5 seconds.
- Growth, November 2002 to November 2003, per 365 days: 11,900 productive levels against 12,500 without the change, 5% less, one run each and
  within what separates two runs. All building levels: 24,800 against 35,900, but half of that count is not construction by investors:
  trade centers (the fault above), army logistics (Brazil and France armed in one run only) and ownership levels of companies.
