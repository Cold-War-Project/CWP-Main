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

- A game year takes 9.8 minutes. The date stands still for about 5.4 seconds every Monday, the weekly update (4.4 to 7.3 seconds, 19
  Mondays). Other days take about 1.1 seconds. Mondays are 44% of the time.
- The first of the month shows no such stall, so the monthly script is not what freezes the game. A 1 January was not recorded.
- Over 30 saves from 1991 (115,000 to 169,000 pops), 10,000 more pops go with 0.8 more minutes a year. Buildings, ownership records
  and units explain nothing more once pops are counted.
- Five months of merging took live pops from 143,200 to 138,300 (3.4%), far below the ceiling.

## Drawing the cities

`common/defines/cwp_graphics.txt` had switched off the limit on city buildings drawn from far away, on top of a denser city grid
(`GRID_SCALE` 0.6, vanilla 1.1). Vanilla hides 70% of a city's buildings at a camera distance of 400 and 95% from 600; we now use its
values again. Cities grow through the campaign, so this may weigh most on late years and weak graphics cards. Not timed yet.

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
  that. A higher base is the next thing to time.
