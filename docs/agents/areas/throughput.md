# Output per worker: Learning Curve and Overtime (`cwp_prod_`)

Jack, 2 January 2027, on a proposal to cut jobs per building level by 8 to 10%: "Use throughput bonuses. Figure out a way to put them where it makes sense. Dynamic though, not just flat." Jobs per level stay as they are. He kept Overtime and, from four options, chose the Learning Curve in place of a first version's Mass Production (a bonus from the size of the market). **Overtime ran cleanly to February 1950 in e5ddabe67. The Learning Curve passed a hand check in 9ddf39b86 with four steps of 5% and a start at +15%; its ten steps of 2% have not run in the game.**

## What it does

| | Learning Curve | Overtime |
|---|---|---|
| Where | single factories (`bg_manufacturing`) | single factories, mines, oil and gas wells |
| Follows | practice, looked at once a year: +2% at 90% staff or more, -2% under 75%; up to -10% at once when a production method changes, and no gain for 180 days | the price: 0.5 points for each percent above base, from 3% up; a plant that makes two goods goes by the dearer one |
| Limit | +20% | +30%, and only at 80% staff or more |
| Renewed | once a year, and at once when a method changes | twice a year, lasts 190 days |
| Player acts by | keeping plants staffed, and weighing a new method against the practice it costs | nothing: it softens shortages, in war most of all |

- **Start.** Factories begin 1946 at +10%, practised from war work, except in states that history damages, which begin at nothing (`devastation < 0.05`: the trigger reads 0 to 1). New factories begin at nothing; new levels join at their factory's step, and can hold it back for a year while they hire.
- **Changes of method** within 180 days of the first count as one (`cwp_prod_new_methods`), so switching three method groups together costs 10%, not 20%. The AI and Auto-modernize pay the same price as a player.
- **Slow on purpose.** With steps of 5% and a start at +15%, an American factory reached the limit at its first yearly pulse (seen in March 1946), and about 84% of American factory levels would have stood there in 1950: nearly a flat bonus. At 2% a year a changed method costs five years of practice. By the replay, American factories average +12.5% in 1950, British +11%, Soviet +7%, Italian and Japanese +5%. In the long run about half stand at the limit if 10% change a method each year, and 17% if 20% do.
- **Ten modifiers, not one with a multiplier:** script can't read a modifier's multiplier, and buildings can't hold variables.
- **On the building, not the state:** the game shows a state's modifier in the throughput breakdown only as "+20% from Michigan" (seen in e5ddabe67).
- Learning by doing in wartime plants is well documented (Wright 1936 on aircraft; the Liberty ships). From memory, not checked against the texts.
- **Overtime at half a point a percent.** The bonus lowers the price it follows. A full point from 10% up would switch on and off every half year.

No country modifiers, no loops over pops. `running_cost.py cwp_prod` puts the whole at under 0.4 million statements a year, 0.25 of it the one-time start, which the tool counts as if it ran every month. It knows 15 buildings a country where history has about 60, so the yearly pass is several times dearer than it says, and it leaves out changes of method.

## The gap it closes

GDP in the run of 21fc57bcc, February 1950, against Maddison's average for 1950 (so a year of growth too strict): USA 0.84, France 0.84, Canada 0.86, Brazil 0.87, Australia 1.00, Japan 1.11, Britain 1.16, USSR 0.64, Italy 0.62, Poland 0.66, Spain 0.62, Argentina 0.68, Mexico 0.68. Against 1949 the USA is 9% short.

Calculated gain in real output, both bonuses together (value added at base prices; staffing, trade, new building and AI choices stand still). **Halve it:** the same calculation gave +9 to 10% for the USA with Mass Production, and the run gave +4.7% GDP.

| Save | USA | Britain | USSR | France | W. Germany | Italy | Japan | Canada |
|---|---|---|---|---|---|---|---|---|
| February 1950 | +6% | +6% | +5% | +4% | +5% | +4% | +3% | +10% |
| 1962 (older branch) | +8% | +6% | +8% | +9% | +6% | +8% | +7% | +9% |
| 1991 (same run) | +10% | +6% | +9% | +7% | +4% | +7% | +8% | +4% |

1950 replays the real changes of method and staffing from the half-yearly saves of e5ddabe67 (5 to 27% of American factory levels changed a method in a half year). 1962 and 1991 assume staffed factories at 90% of the limit, which the slower steps should no longer reach, so those two rows are upper bounds.

It lifts undamaged countries more in the first years and all about equally later, so it doesn't narrow the gaps of Italy or the USSR, and it may not fade by 1991. If the USA passes 1.25 times real GDP there, let plants with computer control or robots learn only half as much: that takes about a third off in 1991 and nothing before 1962. The scripts are in the project files, `throughput/`.

## Looked at and not used

- **Mass Production** (built, in e5ddabe67, taken out): Jack was "not jazzed". Nearly the same number in all of a country's states.
- **Economy of scale.** Vanilla raises the cap from 20 to 50 levels with two technologies that our tree doesn't have. Cap 50 would give the USA about 3% of GDP in 1950 and 10% in 1991.
- **Bonuses from schooling, power or institution levels.** They grow in every rich country until 1990.
- **State-wide throughput from production methods:** grows with each level (economy.md, "State modifiers on production methods").

## What a launch must check

1. error.log: no lines from `cwp_prod_*` files.
2. After 1 February 1946, an American factory's throughput breakdown names Learning Curve at +10% (+12% if the country's yearly pulse has passed: each country has its own day), and one in Poland or the Ruhr has none, or +2%. Its text fits the tooltip, and the building panel's row holds the icons of Learning Curve, New Methods and Overtime together.
3. Change a method of that factory: Learning Curve drops to nothing or +2%, and New Methods appears for 180 days. Change a second method: nothing more is lost.
4. By February 1947 a fully staffed American factory that kept its methods shows +12%. A factory in a state that changed hands still has its step, and a law or technology that forces a method out doesn't set factories back more than a change by hand.
5. Spread, from a save: how many factory levels stand at each step in 1950, 1970 and 1991. If more than two thirds stand at +20%, it is a flat bonus again.
6. Run to 1950: US GDP (1,170B in January 1947 and 1,277B in February 1950 with Mass Production; 1,125 and 1,220 without either; real 1,286 and about 1,340), and the countries above.
7. Run to 1991: USA at most 1.25 times real GDP (1.15 before); Britain, France and Italy no further up than without.
8. Time per year against the same build with `cwp_prod_half_yearly`, `cwp_prod_yearly` and `cwp_prod_method_changed` switched off. Start both from a new campaign's save: saves of e5ddabe67 still carry Mass Production.

Levers: the steps in `cwp_prod_modifiers.txt`, the starting step in `cwp_prod_start_learning`, `multiply = 50` in `cwp_prod_work_overtime`.
