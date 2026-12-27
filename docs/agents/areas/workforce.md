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

Calculated on the pops of the 0.3.3 start: world 42.2%, USSR 50%, USA, France and Italy 46%, Britain and India 45%, Egypt, Nigeria and
Nationalist China 35%. Vanilla's own numbers would give 37% for the world and leave the USA short of 12 million workers, which is why ours stay
0.05 above. The USA and India remain high. India's law is women's suffrage because women voted; the start-law rule stands.

`law_women_in_the_fields` keeps vanilla's 0.30; nobody can pass it.

## The 1946 jobs

The start placed 81 million jobs in the USA, for 83 million workers, of whom 15 million were on farms of their own: 13 million places stood empty. With fewer workers
that gap would grow, so `python3 -m tools.start_history workforce` takes levels off where a state asks for more than 97% of its workforce. The rule
and its options are in the head of `tools/start_history/workforce.py`; its data is `tools/start_history/workforce_1946.tsv`.

- 1,420 blocks shrink. Filled jobs change by -11% in the USA (67.5 to 59.8 million; about 42% of the people), -5% in Britain, -15% in Argentina,
  -20% in Switzerland, -25% in New Zealand, and by half a percent in the world.
- Real output falls by 4 to 12% a good. World demand from pops falls by about 6%, because a dependent needs half of what a worker needs. Pharmaceuticals (-13%),
  natural gas and explosives (-11%) fall most.
- Peasants are 15 to 25% fewer in poor countries, so subsistence output (83% of the world's grain) falls more than demand. Expect dearer grain.
- Start companies keep their levels. Offices, armies, ports, railways, trade centers and construction are not touched.
- First-order budgets of March 1946: 19 of 122 countries of over 300,000 people in deficit instead of 13. The six new ones (SPA NZL SDN TUN SYR ADE) lose under 5,000 a week, and all
  have cash for two years or more.

**Merges.** On a branch that changes the 1946 buildings (the major update preview does), don't merge the levels by hand: take that branch's
buildings files, then run `workforce --measure SAVE --save-rev REV` on a 1 January save of that branch and `workforce --write`. The preview already has 0.01 for health.

## What a launch must check

1. error.log clean. A women's rights law and the health institution show the new Workforce Ratio.
2. 1 February to 1 July 1946, against the 0.3.3 saves: workforce shares above; states short of workers fewer than before; prices of grain, wood, steel, fabric and pharmaceuticals; countries in
   deficit; radicals in India, China, Egypt and Indonesia.
3. Migration: labor is scarcer in the rich countries, so watch pull into the USA.
4. A run to 1991: in the older long run every worker of France and Germany had a job by then, at 60% of the people. The ceiling is now about 50%, so late GDP in rich
   countries should be up to a fifth lower and automation worth more. Compare the USA with the USSR, whose workforce falls by a similar share.
