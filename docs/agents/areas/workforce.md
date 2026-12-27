# Workforce: how many people can work

Jack, 27 December 2026, after a player's report that 45-60% of the population can be hired from the start: bring the women's rights
bonuses near vanilla's. Built on 0.3.3 (`dev`). **Not launched yet.**

## What was wrong

The share of people in the workforce is 0.25 (`WORKING_ADULT_RATIO_BASE`) plus the rights-of-women law plus the health
institution. Our laws gave two to three times vanilla's bonus, and the health bonus isn't in vanilla. Measured in 0.3.3 saves of 1950
against the ILO's activity rates for 1950 ([International Labour Review 98/4, 1968, table I](https://webapps.ilo.org/public/libdoc/ilo/P/09602/09602(1968-98-4)311-336.pdf)):

| | 0.3.3 | ILO, 1950 |
|---|---|---|
| World | 51.5% | 42.2% |
| USSR | 65% | 52.2% |
| Britain; Europe without the USSR | 59% | 46.0% |
| USA; North America | 59% | 39.7% |
| India; South and East Asia | 55% | 37.9% |

## The bonuses now

| | Before | Now | Vanilla |
|---|---|---|---|
| No women's rights | 0 | 0 | 0 |
| Women own property | 0.15 | **0.10** | 0.05 |
| Women in the workplace | 0.20 | **0.15** | 0.10 |
| Women's suffrage | 0.30 | **0.20** | 0.15 |
| Health system, each level | 0.02 | **0.01** | none |

Calculated on the pops of the 0.3.3 start: world 42.2%, USSR 50%, USA, France and Italy 46%, Britain and India 45%, Egypt, Nigeria
and Nationalist China 35%. Vanilla's three laws with our health bonus would give 37% for the world and leave American states short of
12 million workers, which is why ours stay 0.05 above. The USA and India remain high. India's law is women's suffrage because women
voted; the start-law rule stands.

`law_women_in_the_fields` keeps vanilla's 0.30; nobody can pass it.

## The 1946 jobs

The start placed 81 million jobs in the USA, for 83 million workers, of whom 15 million were on farms of their own: 13 million places
stood empty. With fewer workers that gap would grow, so `python3 -m tools.start_history workforce` refits the levels. The rule and its
options are in the head of `tools/start_history/workforce.py`; its data is `tools/start_history/workforce_1946.tsv`; `--report FILE`
writes jobs and value added by country, and output by good for the world.

- A state that asks for more than 97% of its workforce loses levels. Mines, oil, gas, military goods, explosives, medicines, services
  and telecommunications lose a third as much as the rest, and never more than half. Power plants lose nothing.
- Where a country would lose over a tenth of a building type, levels move to its other states, as far as
  those have spare workers, infrastructure and land. Where they don't, big losses stay: levels of American logging camps 528 to 244
  (many stood empty; real output -29%), Argentina's food industry 87 to 45, New Zealand's food industry 26 to 5.
- 1,213 blocks shrink, 159 grow. Start companies keep their levels, and the largest block of a type keeps the level that a company type
  asks for. Offices, armies, ports, railways, trade centers and construction are not touched.
- Calculated, not measured: filled jobs -3.5% in the world, -9% in the USA (67.5 to 61.5 million), -4% in Britain, -15% in Argentina,
  -19% in Switzerland, -25% in New Zealand, about 0 in the USSR and France.
- **The 1946 balance moves.** Value added of these buildings falls about 9.5% in the USA, 5% in Britain, 17% in Argentina and 0.5% in
  the USSR. "The USA anchor holds (predicted 1.01)" in start-situation.md was predicted before this pass.
- Output in the world falls by up to 12% a good (consumer electronics and engines most; wood 10%, steel 5%, grain from farms 4%).
  Demand from pops falls by about 6%, because a dependent needs half of what a worker needs. The USA makes 29% less wood.
- **Peasants are the buffer.** Workers outside these jobs fall by 23% in the world: USSR -29%, Japan -29%, Italy -31%, France -35%,
  Britain -72%, USA -77% (16 to 3.6 million), Nationalist China -13%, Egypt -17%. Subsistence farms grow most of the world's grain, so
  grain gets scarcer, and the same farms make some services, fabric and wood.
- Rough budget estimate for March 1946 (from income and peasants in a 0.3.3 save, no script kept): 19 of 122 countries of over 300,000
  people in deficit instead of 13; the new ones (SPA NZL SDN TUN SYR ADE) small.
- About 45 state shares still have more jobs than workers, nearly all small and overfull before too. The largest: Maine 151k, Dutch
  West Indies 125k, South Australia 74k, British Indian Ocean Territory 65k, Syria 42k. The report lists them.

**Merges.** On a branch that changes the 1946 buildings (the major update preview does), don't merge the levels by hand: take that branch's
buildings files, then run `workforce --measure SAVE --save-rev REV` on a 1 January save of that branch and `workforce --write`. The preview already has 0.01 for health.

## What a launch must check

1. error.log clean. A women's rights law and the health institution show the new Workforce Ratio.
2. 1 February to 1 July 1946, against the 0.3.3 saves: workforce shares above; fewer states short of workers; GDP of the USA, Britain
   and Argentina against their 1946 targets; prices of grain, wood, engines, steel and fabric; countries in deficit; radicals and
   standard of living in the USSR, Japan, France, Italy, India, China, Egypt and Indonesia; unemployment in Britain.
3. Migration: labor is scarcer in the rich countries, so watch pull into the USA.
4. A run to 1991: in the older long run every worker of France and Germany had a job by then, at 60% of the people. The ceiling is now about 50%, so late GDP in rich
   countries should be up to a fifth lower and automation worth more. Compare the USA with the USSR, whose workforce falls by a similar share.
