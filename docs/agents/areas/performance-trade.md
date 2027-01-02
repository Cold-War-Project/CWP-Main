# Late-game speed: trade centers and refresh intervals

Second part of the speed work ([pop-count.md](pop-count.md) is the first). Target: the late game, about 40 years before the end, runs
at least as fast as vanilla in 1929. **State on 26 Dec 2026, after round 6:** with `MinLockTime 100` (set by the mod itself) the benchmark takes 96.3 and 96.4 seconds, without it 101.3 and 101.6 in the same session; the control took 115.7 in an earlier one. Vanilla's pace is 98.1
as first timed (130.1 seconds for 122 days). Vanilla ran 4 to 5% faster in rounds 4 and 6 (30.4 seconds for the month that first took 31.8), which makes its pace about 93.8, scaling that one month to the quarter.
So the mark as first set is beaten by 2%, and **like for like we are about 2.5 seconds, 3%, behind**; 4% if vanilla used the setting too. What is left and why settings alone won't close it: the sections near the end.

## Trade centers

- World trade is worked out between trade centers, so its cost rises with about the square of their number. In saves: 453 states had
  one in 1946, 632 of 763 in 2004; vanilla has at most 357 in 1929. The weekly `UpdateWorldMarket` step takes 382 ms against vanilla's 105.
- Cause: the AI opens a trade center where a state's yearly GDP passes `TRADE_CENTER_MINIMUM_GDP_*`. Our GDPs are about 100 times
  vanilla's, so nearly every state passes.
- The rule: an AI country with trade centers in a third of its states, rounded up, and in at least three opens no new ones
  (`cwp_ai_can_open_trade_center`; the variable `cwp_trade_centers_full` is refreshed once a year). The capital, the market capital and treaty
  ports may always open one. Standing centers stay, except the small ones the next point closes. Player countries are exempt. Because the count
  is yearly and leaves out centers under construction, a country can pass the limit within a year, and a new country is free until its first yearly update.
- **Merging surplus centers was tried and taken out** (a0286d082 has the working script). In the 2002 save 629 centers became 363 with all
  levels kept. `UpdateWorldMarket` fell from 15 to 8 ms a tick and migration from 11 to 6.5, but `UpdateStateTrades` rose from 15 to 29 and
  `RecalculateModifierNodes` from 9 to 16. Three quarters of a year's industrial growth remained: 9,500 productive levels against
  12,500 (11,900 without the mergers). The moved levels became state-owned, so companies lost 23,000 of their 294,000 levels in three
  months, and a tenth of the staffed trade capacity was still missing a year later.
- Not known: whether fewer centers save time once staffing has settled. To be timed from the November 2003 saves of the two runs.
- **What `create_building` does to a building that stands**: if the scripted level is above the building's own level, the share held by the
  state's owner is SET to the scripted level and other owners keep theirs; if it is lower, nothing happens (ownership records in four saves).

- **Small surplus centers close** (new, untested in game): a country above its limit closes up to 5 a year, smallest first, but only those with less than
  half its average levels (`cwp_trade_centers_close_small`). In the combined test build, a country that got its centers at independence closes none for ten years. Nothing moves elsewhere, which is what went wrong with the mergers. In the November 2002
  save this would close about 200 of 629 centers holding 6.5% of the levels and of the staffed capacity, so the pairs fall to about half. (Counted
  from the save without the exceptions for capitals and treaty ports.) In July 1946 one pass would close about 105 of 452, with 5% of the capacity.

## Fading country modifiers

**Never let a modifier fade (`is_decaying = yes`) on a country.** It changes a little every day, and each day the game works out the country's modifiers again,
with those of its states and buildings. Give it full strength for half the time instead: the sum is the same. Fading on a state, character, movement
or interest group is cheap. `python3 .claude/tools/check_fading.py` lists the ones on countries.

| Month timed | Buildings in countries with a fading modifier | `RecalculateModifierNodes`, first tick of a normal day |
|---|---|---|
| December 2002 | 22% (save of 1 November) | 11 to 14 ms (10 dumps; 21 in the 2 with merged trade centers) |
| December 2003 | 53 to 55% (two saves of November 2003 and 2004) | 33 to 37 ms (7 dumps) |
| All buildings, for scale: each Monday | | 72 to 103 ms |

- The step in between came from two reaction events (a peace campaign, international control) that gave most large countries a modifier fading over 2.5 or 5 years.
  In August 2002 the figure was 35 to 43 ms, and it dropped on the last day of the month, which would fit an older one running out; not checked.
- The end of the Cold War gave **every** country one that faded over 20 years. By this table that costs about 60 ms a day, 15 ms a tick, a tenth of all listed tasks, for 20 years.
- Changed: nearly all of ours that can come after about 1960 (not the Carnation Revolution's, Portugal only, which other script checks), and vanilla's coups, assassinations, rejected petitions, repudiated debts and flagship battles. Left: the Chinese civil war
  and Indochina (short and early), new nations (`cwp_new_nation`, ten years, checked by other script), Victorian leftovers, and the ten years after a bankruptcy, which the game itself applies.
- In the combined test build 86 more were converted the same way, from the features built in the sprints of December 2026. Left there: `cwp_new_nation`, the Chinese civil war, Indochina,
  the Carnation Revolution, and the ones on states (`cwp_mig_refugee_housing`, `cwp_nw_forces_wrecked`, `cwp_nw_industry_wrecked`, `cwp_space_contamination`), which the tool lists by mistake.
- Two journal entries come from vanilla's own files and are replaced in `zz_vanilla_unfading_journal_entries.txt`: a met petition (20 countries in the 2002 save; half the legitimacy for the
  same ten years, because its time also holds off the next petition) and an imposed law. The checking tool reads only the mod's files, so look through vanilla's journal entries after a game update.
- **Proven, 26 Dec 2026 (round 11):** one save of 1 November 2004, with and without the fading on its 132 country modifiers, three months each, twice:
  105.2 and 105.7 s against 102.2 and 103.1, so 2.6% faster. `RecalculateModifierNodes` fell from 15.1 to 10.0 ms a tick (December dumps), other listed tasks
  moved by less than 1 ms. Hardly anything is gained in years when few countries have such a modifier, such as the 2002 test quarter.
- To watch: the communist appeal after the Cold War now ends at once after ten years instead of fading out.

## Weekly trades in large trade centers

`UpdateStateTrades` takes 15 to 19 ms a tick in the December dumps, vanilla 7. Large trade centers get far fewer adjustments a week (8 for each
center plus 0.15 a level, vanilla 1 a level), and swapping one good for another needs a better trade (`AUTONOMOUS_TRADE_STICKYNESS` 3).

| December dumps | ms a tick |
|---|---|
| Without the change | 15.5 and 15.9 (first timings of 20 million), 17.5 (control), 18.2 and 18.8 (U) |
| With it | 17.3 (T), 13.1 (THIN), 10.7 (T20), 11.2 and 11.5 (arm B) |

It was taken out after T's reading and is back since round 3. It probably saves 4 to 7 ms: single dumps scatter a lot, T shows no gain, unexplained, and arm B
had four other changes.
T and T20, which had it, grew as much as the control. In seconds it is small: T20 (with it) and U (without it, but with player batches) are 1 second apart.

## Refresh intervals

`common/defines/cwp_performance.txt` makes the game repeat some work less often: government spending plans, investors with nothing to
build, trade prospects of states without a trade center, map markers, flags and alerts. One setting changes play: people inside a
market move only to states at least 90% as attractive as the best one (vanilla 75%). A launch must check that poor states don't empty
(a state that loses its trade center also loses that building's +25% migration pull, which adds to this), that AI governments still
react to deficits and wars in time, and that alerts and map markers don't lag noticeably.

## Batches of private construction

- **Open fault, found 26 Dec 2026: the batches starve companies.** A level ordered by script always goes to a financial district or manor house, never to a company. Two years from
  November 2002, companies' productive levels grew by 11,949 on this branch and 16,200 in the control (26% less; the USA at home 1,892 against 3,432). Total growth is the same, so
  the counts below missed it. To be solved, or told to Jack as a price, before this branch is offered. The planned script investor has the same problem.
  Caution: the control ran at an investment divisor of 5 million and the branch at 20 million, so the 26% isn't proven to come from the batches
  alone; growth at 20 million without batches is unmeasured.
- **Who calls the functions that stand out against vanilla** (28 Dec 2026, call chains of the simulation thread, November and December 2003, shares with everything below them). None leads to a change worth making:
  - Every single order recomputes the construction efficiency of the states (1.26%) and the free farmland (0.45% of 0.83%), so the cost follows the number of levels ordered. An order can't hold several levels in
    script, and fewer orders mean less building.
  - Embargo checks, 1.96%, in the world market and the states' trade advantage: they fall with the number of trade centers, which the yearly closing already lowers.
  - A logarithm, 1.87%, in the limit on groups of workers for each job (`CalculateMaxPopsPerProfession`). It runs for every job whatever the limit is.
- **What the batches cost companies, measured 27 Dec 2026** (a quarter from November 2003, both at the divisor of 20 million): 97.4 s with batches, 98.2 without, inside the usual scatter; levels gained 2,098 against
  2,054; companies' share of that 1,019 against 1,185. Without batches investors ordered about 28% less (rough count), which the old queue hid in that quarter. So the batches stay at 20 million.
- **No batches at a divisor of 8 million: tried 28 Dec 2026 and dropped** (round 14, November 2002 to February 2005): 3.3 to 3.6% slower, 33,380 levels gained against 36,326 (92%), companies 16,241 against 14,364.
  So the price of the batches is known: companies grow 12% less over these 27 months and hold 0.8% fewer levels at the end, for 3% speed and 9% more building.
- **Tried by the AI investment script thread and dropped. Don't try again** (`claude/project-thread-270pps`, retired, never merge it; its version of this page has the details):
  - Closing building places that don't pay to AI investors (`unset_available_for_autonomous_investment`): 0.4% slower with only paying places open, 0.8% faster with only large ones. Only closing everything saves
    time (18%), and then companies stop growing.
  - A script ordering all private levels: 11.6% faster over a year, but companies shrink, because a script can't name them as owners.
  - Script orders as the state, sold to investors when finished: 2.3% faster, under half of the levels sold, companies gained 476 levels against 1,019.
- Each private level the AI queues makes it weigh every building in every state again, about half of what
  `HandleAutonomousInvestment` costs (59 ms a tick before the higher divisor, vanilla 6). When investors queue a level in a profitable, staffed building of 10 or
  more levels, `cwp_invest_batch_effect` queues more with it: 5 in all from 10 levels, 10 from 20, 20 from 100 (limits since 1 Jan 2027: next point)
  (timed so far with 3, 5 and 10). The pool pays as usual.
  The game does not say who ordered a level, so the chance is the private share of the queue, and government orders set it off at times.
- **Batches follow profits since 1 Jan 2027.** It works in fff9d5eec (run to February 1950): American car plants 164 to 349 levels from January 1947, electronics 59 to 58. Late-game pools are not checked yet. In the run of 6f6c5e59f the batches copied whatever the AI ordered first, the government's orders too. American electronics went
  from 45 to 118 levels while their price fell from 1.15 to 0.55 of base, steel gained 63 levels for less value added, and 49 aircraft levels (535 profit a level) took two thirds of the private
  building work in January 1950. Glass (+42%), cement (+36%), cars and radios got next to nothing. In e7a6b0dcc American factories and mines went from 6,328 to 6,379 levels in three years. Now:
  - a batch needs 400 weekly profit a level and a price of at least 90% of base for the main product (power plants and railways have no market price and skip that). Steel, engines and aircraft in the USA of January 1950 fail on price;
  - otherwise, at most once a week per country, a random factory, mine or well that makes 1,000 a level and passes the same price test gets the batch. In a player's country too: it is the investors' own money;
  - the second and third steps of a batch need 90 and 190 levels of the industry in the country, and an industry under 500 levels waits 60 days for its next batch.
  The numbers are in `cwp_invest_values.txt`. In e7-1991 about a third of the world's levels in eligible buildings pass profit and price (42% at a limit of 85%, 29% at 95%), so a long run must show that rich countries don't pile up
  idle pools; if they do, raise `cwp_invest_glut` or lower `cwp_invest_wait_days` first (watch Britain, Italy and France). Script orders still never belong to companies. Also check electronics and steel prices, and speed.
- **Short goods first since 2 Jan 2027.** In the run of 52f082ad3 American glass went from base price (July 1946) to +44% (March 1950) and iron ore from +6 to +22%. Construction sectors tripled (61 to 188) and with them their glass
  (6,100 to 17,600 a week, of 30,500 that buildings in the market used), but glassworks went only from 117 to 120 levels and iron mines from 185 to 186 (9 iron and 4 glass levels were being built or waiting in March 1950).
  They earned well over 1,000 a level and were fully staffed. **Likely cause:** the American private queue held an estimated 26 to 50 weeks of work in all five saves, over the limit of 20, so batches were rare, and the AI's own picks
  were radio makers (337 to 444 levels). The engine's own figure for the queue isn't in the save. Now:
  - once a week the search runs first, only for goods more than 15% over base (`cwp_invest_short`), and may join a queue of up to 52 weeks (`cwp_invest_short_queue_weeks`);
  - a hit gets 9 levels from 10 levels up if the country has 90 levels of the industry, else 4, with the same 60 days until its next batch;
  - then, with a queue under 20 weeks as before, the AI's own pick and the weekly search for any other that pays.
  Up to six random picks a week per country instead of four, and in more countries, because the gate is wider: watch speed. By those saves a search finds an American glassworks about one time in five, so expect 25 to 45 new levels a year against about 95 missing:
  the shortage should shrink, not vanish. Check glass, iron ore and radio prices, idle pools and queue length. The 1946 start is left alone: glass and iron were at or near base then.
  **Run of fe3400146 to March 1950:** the search works but is slow. American glassworks went from 117 to 137 levels, all staffed (9 each in Minnesota and Oklahoma), with 18 more in the queue (9 being built in California, 9 waiting in Texas): four orders in three years.
  A level needs 800 points at no more than 25 a week, so 32 weeks after it starts. Meanwhile construction's own glass rose from 5,600 to 20,400 a week, so glass stood at +43%. Iron ore +14% (206 mines instead of 186), no measurable cost in speed.
  The 46 extra glassworks at the 1946 start (start-situation.md, "American construction") make about 5,800 a week: calculated, glass near +10% in 1947 and +15 to 25% in 1950. So nothing more was added. **Run of ee82ac86e, which has them:** glass +7% in February 1947, +17% in March 1950, +26% in January 1956.
  **The search fades by itself:** in 1991 only 16 of 164 well-paying American plants made goods that were short, all of them mines, and 0 to 8 in Britain, France, Germany, Italy, Japan and Canada. American GDP stood 11% above 52f082ad3 in 1956, then 6, 11, 8 and 10% in 1962, 1970, 1980 and 1991: a lead that doesn't grow.
  In 1991 the USA, Canada and Italy lie inside the spread of seven runs of older builds (Canada 505 to 1,783B, so 1,248B is nothing new). Germany, 3,466B, is above all of them (1,460 to 2,660B) and 52f082ad3 (2,882B): look at it in the next long run.
- An earlier version (5, 10 and 20 levels, no stop, divisor 5 million) made the queues longer and its task only 7% cheaper, but investors
  gained 12,200 levels in nine months against 10,000 without it. This one stops while the private queue holds `cwp_invest_queue_weeks` (20) of work.
- **Timed 26 Dec 2026** (05d55c57d; one session, November 2002 to January 2003; vanilla's pace is 98.1 seconds):

| | Seconds | Tasks, ms a tick | Investment, ms | Growth in a year, levels without companies and trade centers |
|---|---|---|---|---|
| Control (d0309a116) | 115.7 | 199 | 59.8 | 23,985 |
| Divisor 5 million with these batches | 106.8 and 107.8 | 188 | 59.4 | 24,397 |
| Divisor 20 million with these batches | 102.7 and 103.0 | 160 | 34.6 | 25,757 |

  THIN, the 5 million version on a save with about 2,000 small sites removed by script, took 104.8 and 105.0 seconds at 185 ms: 2.4 seconds less for 8% fewer
  pops and 1.2% fewer levels. Its growth was not run.

  Investment pools ended the year no fuller than in the control (21.0 billion against 21.4). The private queues of a few rich countries
  were short in November 2003 (Japan 4 levels against 134, Germany 177 against 321), so watch those.
- **Short queues in rich countries, checked over a second year.** A level under construction is built at a fixed top speed, so where nothing waits, a country builds no faster than its queue is long, and
  the rest of its construction capacity stands idle while the pool fills. In November 2003, 20 million against the control: Japan 4 private levels against 134, Germany 177 against
  321, France 93 against 178, with pools of 1.4 to 2.3 billion. The world had 11% fewer private levels queued (3,907 against 4,396), after a year of equal growth. Japan's private queue
  was nearly empty in all three runs at 20 million or more.
- **Year two is fine** (round 5, November 2003 to November 2004, a774528ef, one run each):

| | All building levels | Productive levels | Levels gained by private investors |
|---|---|---|---|
| Control | 26,711 | 11,274 | 9,910 |
| This branch | 25,876 (97%) | 11,083 (98%) | 9,425 (95%) |
| This branch, larger batches where money lies idle | 24,271 (91%) | 10,566 (94%) | 8,797 (89%) |

  Japan's queue refilled by itself (86 levels in February 2004), and Germany's ended level with the control's. Larger batches doubled the private queues of Germany and France
  without more growth, so they were dropped. Rich countries' investors still gained less than in the control (Germany 63 levels against 634, France 435 against 916) and
  their pools ended fuller, so watch those two in longer runs; single countries vary a lot between runs.
- When reading a save, a country can stand in it twice: in all three runs Japan had a civil war from early 2004, and the rebels carry the tag JAP with a pool near zero.
- Known log line, about once a year: "Scoped object of type 'building' is not valid" at cwp_invest_on_actions.txt:9, after the game itself failed to create a building. Harmless.
- **Player's investors:** Germany's gained 392 levels a year when played (passively), against 642 (20 million), 641 (arm B) and 523 (control) under the AI, and its pool grew by 575M
  against 312M to 422M. The AI's Japan and France fell behind T20 by as much in the same run, so this is mostly the short queues, not the rules for players. One run each.
- **What the investment task spends its time on** (call stacks of the 20 million run; shares of the simulation thread, so rough): 6.7% is
  weighing every building in every state, 3.3% queueing the levels the game orders, and 4.3% queueing the batches' levels. After each queued
  level the game checks the country's whole queue again, so a level costs the same whether the game or a batch orders it. A batch saves
  only the weighing. An earlier version of this page said larger batches make the task much cheaper; that was wrong.
- **A still higher divisor gives little.** Every country with an investment pool decides at least once a tick. Worked out from the save, at 20
  million only Iberia, the USA and Brazil decide more than once; 40 million brings those to once, about an eighth less weighing.
- Two more limits of the batches: nearly half of the separate orders are abroad, where script would charge the host country's
  pool, so they stay single; and the largest queues (USA, Italy) already hold about 20 weeks of work, where batches stop.
- **Player countries have batches too** (checked as Germany, 26 Dec: no batch after any of the player's three orders, batches elsewhere), because the divisor also applies to them. The game does not say who ordered a level,
  so for a player the effect remembers the number of government levels in the queue; an order that raised it was the player's own, and
  no batch follows for a day. The first order after the start, or after government levels were finished, can slip through; then the usual
  chance applies. The same goes for orders that other countries place in a player's country.
- **The whole branch at 05d55c57d:** 7% faster than the control with 5 million, 11% with 20 million, with the same growth. Besides investment,
  spending plans took 5 ms a tick less, migration 4 and `UpdateAI` 2.
- **Round 3: going further on investment and plans costs growth and saves nothing.** U is this branch without the weekly trades change. Arm B is U with it, a
  divisor of 40 million, investors waiting for a pool of 5 projects, building plans refreshed half as often again, and migrants moving in groups of 3,000:

| | Seconds | Tasks, ms a tick (two dumps) | Investment | Plans, stage 2 | Growth in a year: all levels / without companies and trade centers |
|---|---|---|---|---|---|
| T20 | 102.7 and 103.0 | 160 (one dump) | 34.6 | 8.9 | 34,492 / 25,757 |
| U | 103.5 and 104.5 | 165 and 170 | 34.0 and 34.9 | 9.0 and 9.3 | not run |
| B | 105.1 and 105.9 | 160 and 164 | 30.6 and 31.6 | 12.2 and 12.5 | 30,063 / 22,874 |

  B's plans got dearer, not cheaper, its private queues longer (6,300 levels in November 2002 against 4,700, though no more of them under construction), and it built 11 to 13% less than T20 (6% less in farms,
  mines, factories and services alone). None of B's other four changes is kept. They ran together, so each one's part is not known.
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

## Where a tick's time goes, and what a saving is worth

This section and the estimates in the next are from before `MinLockTime 100`, which takes another 5 seconds off.

- At 103 seconds a tick takes 280 ms. The mark is 267 ms. **About 13 ms a tick of real time are missing.**
- **A millisecond saved in the task list is worth roughly half a millisecond of real time, between a quarter and three quarters.** From 5 to 20 million the list fell by
  28 ms and the tick by 12. Over all versions the slope is 0.5 with a lot of scatter (correlation 0.6; several sessions); it is 0.76 over round 2 alone and 0.24 without the
  control. The control against 5 million went the other way: 11 ms listed, 23 real. Older versions of this page counted 10 ms as 3.7 seconds, full value; count about 1 to 3.
  A likely reason, not proven: the game draws frames between the steps of long tasks, so part of the listed time is waiting.
- The December dump has 5 Mondays in 31 days, the benchmark 13 in 92, so it overstates weekly tasks by about an eighth. Weighted to the benchmark: T20 153 ms, U 157 and 162,
  B 153 and 156, vanilla 120.
- **Outside the listed tasks** pass about 125 ms a tick (280 less 153; vanilla about 147). From call stacks of T20's simulation thread and the timed launch option:

| What | ms a tick, rough | Can the mod change it? |
|---|---|---|
| Waiting while frames are drawn | 50 to 65, some of it perhaps inside the listed tasks | Only by drawing fewer frames: the game's own switch, below |
| Refreshing prices, budgets, buildings and legitimacy after orders (`RunCounterBasedUpdates`) | 35 | No setting found |
| The rest | 25 to 40 | Not broken down |

- The frames: `-disable_renderframeifneeded` took August 2002 from 43.70 to 35.64 seconds on the paper map (d0309a116, one month each), 124 ticks. At that share of a 280 ms tick it is 52.
- On the paper map things to draw are not a lever: the benchmark over the empty Pacific took 114.9 seconds, against 115.7 to 118.0 over Europe, though our map's moving objects cost the main thread
  more than vanilla's (17.5% of its time against 10.6%).

## What is left

All are estimates; seconds are of the benchmark's 103, at half the listed time, so each can be half as much again or half as little. 4.8 seconds were needed then, about 2.5 now.

| Change | Old saves too? | Listed ms a tick | Seconds, about | Why |
|---|---|---|---|---|
| Cheaper `possible` checks of buildings in the queue | yes | 2 to 3 | 0.5 | all building checks take 2.4% of the simulation thread, half could perhaps go |
| Trade centers limited from 1946 (on the branch) | no | 12 | 2 | world market 8 and migration 4, as with the merged centers |
| Industrial sites steered from 1946 (on the branch) | no | 8 | 1.5 to 2.4 | 9 to 16% fewer pops; THIN is the timed hint |
| Fewer states, 10% or 18% | no, breaks saves | 6 or 11 | 1 or 2 | investment, plans, migration and shortages taken as proportional to states |
| Larger building levels, twice the size | no | not on top | | the whole economy would need new numbers |

Shorter construction queues save nothing (half the queue: investment 51.6 ms against 48.5), and Jack wants them left alone.

So **ordinary settings can find perhaps half a second to 1 second of the 4.8 in Jack's old save.** A new campaign started on the branch would come close: its two rules are worth
3.5 to 4.4 seconds on paper, just short of the 4.8 and more than the 2.5 needed now. Only a run to 2002 can show it.

**Fewer frames.** The game stops the simulation between steps to draw. The console variable `GameStateTick.RenderFrameIfNeeded` turns that off, the same as the launch option, and mods for
Europa Universalis V, on the same engine, switch it with a button. Round 4 timed it (9510821e6, one session, 26 Dec 2026):

| Setting | Quarter, seconds | Frames a second |
|---|---|---|
| Normal | 98.6 and 100.9 | 41 to 62 |
| `GameStateTick.MinLockTime 100` (default 1) | 94.9 (one run) | 43 to 63 |
| `GameStateTick.RenderFrameIfNeeded 0` | 83.4 and 82.2 | 6 to 14 |

- The switch works during play, in both directions, and from a button without debug mode (`ExecuteConsoleCommand`). A load keeps the last value; the settings file doesn't store it.
- Building levels at the end differ by 8 in a million, with the ends half a day apart, so the simulation seems unaffected.
- With the switch off the map pans in jerks, usually half a second to a second behind the key, and menus open late.
- Vanilla gains as much: a month of 1929 went from 30.5 to 24.6 seconds. So the switch makes the game faster but doesn't close the gap to vanilla.
- `Graphics.CapFramerate` 20 and 30 and `MinLockTime 0` gave nothing.

**`MinLockTime 100`** (round 6, a774528ef, one session): the quarter took 96.28 and 96.41 seconds, against 101.33 and 101.64 at 1. That is 5% faster at 39 to 61 frames a second
and without any lag that could be measured. 200, 400 and 1000 save no more. Vanilla gains next to nothing (30.03 seconds a month against 30.26 and 30.55). The mod sets it through an
invisible widget (`gui/cwp_simulation_speed.gui`, created by `gui/scripted_widgets/`) each time a campaign opens. Round 7 (a4b4596f5) checked this on a first load, a reload and a
new 1946 campaign, without log lines. Played as Germany without debug mode, the quarter took 112.4 and 111.9 seconds with the widget and 121.1 and 121.4 without: 7.5% faster. Round 8
(945d88468, one session, setting on) explains why playing took longer: Germany in the 3D view 113.4 and 113.2, on the paper map 101.3 and 100.6; in debug mode on the paper map, Germany 101.0
and an observer 97.1 (one run each). So the 3D view costs 12 seconds and playing about 4. What the 3D view costs in vanilla has not been timed. It overrides a value the player typed. Decided by Jack, 26 Dec 2026: on for
everyone, no button for the faster, jerky mode. A multiplayer test comes before it ships. On one PC, saves
after a month with and without it were identical byte for byte apart from the header, so it doesn't change the simulation. Timed on one
fast PC only: slow PCs and multiplayer are untested.

## Older measurements

- **Sites in January 1962**, one run each and different builds, so only a hint: 1,925 industrial sites in closed states with the site rule against
  2,118 without it, and 6% fewer pops in industry although it has 17% more levels. The rule works, but slowly. India with Pakistan had 800
  productive levels against 1,300, China 670 against 810, so poor giants need watching.
- An old campaign can't show the two rules that work from 1946, so the benchmark save understates a new campaign on the same build.
- **The test that removed small sites** (`arm-cutsites`, about 30% of all buildings) took listed tasks from 235 to 206 ms a tick. 12 of those 29 ms
  were private investment, which a higher divisor also goes after, and 8 were employment, which had been unusually dear in the comparison run.
  About 10 to 15 ms are the sites' own.
