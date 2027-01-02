# Output per worker that follows the market (`cwp_prod_`)

Jack, 2 January 2027, on a proposal to cut jobs per building level by 8 to 10%: "Use throughput bonuses. Figure out a way to put them where it makes sense. Dynamic though, not just flat." Jobs per level stay as they are. **Built, reviewed once, not run in game.**

## What it does

| | Mass Production | Overtime |
|---|---|---|
| Where | a state's factories (`bg_manufacturing`) | single factories, mines, oil and gas wells |
| Follows | the size of the market: 0.6 points for each percent of world GDP the country makes, 0.3 for each percent the other countries in its market make, times the state's market access | the price: 0.5 points for each percent above base, from 3% up; a plant that makes two goods goes by the dearer one |
| Limit | +30% | +30%, and only at 80% staff or more |
| Renewed | twice a year, only when the value changes | twice a year, lasts 190 days |
| Player acts by | joining or leading a market, growing, building roads and rails | nothing: it softens shortages, in war most of all |

Why these two:
- **Mass production** is the usual explanation of America's lead in output per worker around 1950: a large home market for standard goods (Rothbarth 1946; the Anglo-American Council on Productivity, 1948 to 1952; Nelson and Wright 1992). From memory, not checked against the texts. The lead shrinks as others recover, and so does the bonus. Partners count half, because borders stay between them. A common market is worth something to its members.
- **Overtime** reaches only goods that are short. Extra output of a good in glut lowers its price and adds little.

No country modifiers, no loops over pops. `running_cost.py cwp_prod` puts it at 0.2 million statements a year (0.3% of all pulses). `cwp_prod_first_month` starts it in the first months of 1946 and then asks one question a month; the tool counts it as if it ran every month. A state that changes hands keeps the old owner's Mass Production for up to half a year, so that a union or an annexation doesn't stop its factories.

**Why half a point a percent.** The bonus lowers the price it follows. A first version gave a full point, from 10% up: a good at +12% would have lost its bonus and won it back every half year. With half a point from 3% up, each pass moves the price by about half of what the last one did, so it settles.

## The gap it closes

GDP in the run of 21fc57bcc, February 1950, against Maddison's average for 1950 (so a year of growth too strict): USA 0.84, France 0.84, Canada 0.86, Brazil 0.87, Australia 1.00, Japan 1.11, Britain 1.16, USSR 0.64, Italy 0.62, Poland 0.66, Spain 0.62, Argentina 0.68, Mexico 0.68. Against 1949 the USA is 9% short.

Expected effect, **calculated** from saves and not seen in a run. Real output means value added at base prices; households buy more as output grows; staffing, trade, new building and AI choices stand still:

| Save | USA | Britain | USSR | France | W. Germany | Italy | Japan | Canada |
|---|---|---|---|---|---|---|---|---|
| January 1947 | +9% | +5% | +3% | +4% | | +3% | +6% | +7% |
| February 1950 | +10% | +5% | +4% | +3% | +8% | +3% | +6% | +7% |
| 1962 (older branch) | +7% | +4% | +3% | +3% | +2% | +2% | +2% | +5% |
| 1991 (same run) | +7% | +2% | +2% | +2% | +1% | +2% | +3% | +2% |

Average American factory: about +21 points of Mass Production in 1950 and +11 in 1991. A point is less than 1% more output, because all throughput bonuses add up and American factories already stood at 183% in 1950. At market prices, which GDP uses, the calculation gives about +11% for the USA in 1950. So the bonus shrinks by 1991 but doesn't vanish. The scripts are in the project files, `throughput/`.

It does not close the gap of Italy, the USSR, Poland, Spain or Mexico, and it lifts Britain and Japan, which were already above.

## Looked at and not used

- **Economy of scale.** Vanilla raises the cap from 20 to 50 levels with two technologies that our tree doesn't have. Cap 50 would give the USA about 3% of GDP in 1950 and 10% in 1991, and doubling the bonus per level 9% and 14%: both grow where GDP is already too high.
- **Bonuses from schooling, power or institution levels.** They grow in every rich country until 1990.
- **State-wide throughput from production methods:** grows with each level (economy.md, "State modifiers on production methods").

## What a launch must check

1. error.log: no lines from `cwp_prod_*` files (`market.gdp`, `global_gdp`, `mg:x ?=` inside a script value, `b:x ?=`).
2. After 1 February 1946, an American factory's throughput tooltip names Mass Production at about +20%, and a state with poor market access less. A car plant names Overtime while cars sell above base. Neither text runs out of its tooltip.
3. Overtime settles: prices and output of cars and small arms over four half-years in a row don't swing.
4. Run to 1950: US GDP (earlier 1,125B in January 1947, 1,220B in February 1950; real 1,286 and about 1,340), the other countries above, prices of radios, glass, iron, ferroalloys, bauxite. The calculation pushes ferroalloys and bauxite to the highest price, because it lets no one build mines or import.
5. Do investors still build plants for short goods? Softer prices may take that reason away, as with the national grid (power-grid.md).
6. Run to 1991: USA at most 1.25 times real GDP (1.15 before); Britain, France and Italy no further up than without.
7. Time per year against the build before.

Levers: `0.6` and `0.3` in `cwp_prod_market_size_points` (`multiply = 60` and `0.5`), the limits of 30, `multiply = 50` in `cwp_prod_work_overtime`.
