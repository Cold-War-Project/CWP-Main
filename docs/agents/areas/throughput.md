# Output per worker: Learning Curve and Overtime (`cwp_prod_`)

Jack, 2 January 2027, on a proposal to cut jobs per building level by 8 to 10%: "Use throughput bonuses. Figure out a way to put them where it makes sense. Dynamic though, not just flat." Jobs per level stay as they are. He kept Overtime and, from four options, chose the Learning Curve in place of a first version's Mass Production (a bonus from the size of the market). **Run twice to March 1950 and once to 1991 in 52f082ad3, with a clean log. Kept as it is: no measurable cost, and no visible effect on GDP in 1950.**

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

## What it did in the game

**The early American gap did not close.** US GDP in billions, with real figures from Maddison (1990 dollars):

| | February 1947 | 1 March 1950 |
|---|---|---|
| 52f082ad3, run 1 and run 2 | 1,121 and 1,155 | 1,231 and 1,240 |
| 21fc57bcc, neither bonus (January 1947, February 1950) | 1,125 | 1,220 |
| e5ddabe67, Overtime and Mass Production (same dates) | 1,170 | 1,277 |
| Real | 1,286 | about 1,340 |

- **Within chance.** 1.3% above the run without the bonuses, and two runs of the same commit differ by up to 3% for the USA and about 10% for mid-size countries. One run can't show an effect of 3%.
- **Why so little:** American factories had 194% throughput against 179% without, and made 4% more at base prices, but earned 2% less at market prices. Cheaper goods probably eat the gain.
- **Calculations from a save overstate it.** `sim.py` gave +6% real output for the USA with these numbers, and +9 to 10% with Mass Production, where the run gave 4.7% GDP.
- **The USA against real GDP:** 0.88 in 1947, 0.92 in 1950, 0.86 in 1956, 0.99 in 1962, 0.96 in 1970, 1.07 in 1980 and in 1991. In 1991 Britain stands at 2.3, France at 1.85 and Italy at 1.4; earlier builds without the bonuses were as far over or further.
- **Practice.** American factories averaged +12.1% in 1950, British +6.5%, Soviet +3.5%. By July 1946 about 44% of American levels had lost their starting practice, because the AI changes many starting methods in the first months.
- **How flat it gets.** Share of all factory levels at +20%: 32% in 1956, 56% in 1962, 58% in 1970, 53% in 1980, 33% in 1991; in the USA 76% in 1962. It falls again when new methods arrive in the 1980s.
- **Speed.** July to December 1949: 72.0 seconds with the scripts, 70.9 with their effects emptied.

**Don't raise it to close the gap:** what lifts the early years makes it flat. Sparing factories from the setback during 1946 would put about two thirds of American levels at the limit by 1950 (estimated) for perhaps 1% of GDP. Gains of 1% a year, or a limit of +30%, would leave 41 to 45% at the limit in 1970 (estimated).

Japan's GDP falls around 1950 (from 167 to 125 billion between February 1949 and March 1950 in run 1) when it leaves the American market on regaining sovereignty. It recovers, and the bonuses are not the cause. The scripts are in the project files, `throughput/`.

## Looked at and not used

- **Mass Production** (built, in e5ddabe67, taken out): Jack was "not jazzed". Nearly the same number in all of a country's states.
- **Economy of scale.** Vanilla raises the cap from 20 to 50 levels with two technologies that our tree doesn't have. Cap 50 would give the USA about 3% of GDP in 1950 and 10% in 1991.
- **Bonuses from schooling, power or institution levels.** They grow in every rich country until 1990.
- **State-wide throughput from production methods:** grows with each level (economy.md, "State modifiers on production methods").

## Checks

Seen in the game (9ddf39b86 and 52f082ad3): Learning Curve, New Methods and Overtime are named in the breakdown and fit; a changed method costs 10% and a second change nothing; war-damaged factories start at nothing.

Not checked: whether a factory keeps its step when its state changes hands, and whether a law or technology that forces a method out sets factories back.

Levers: the steps in `cwp_prod_modifiers.txt`, the starting step in `cwp_prod_start_learning`, `multiply = 50` in `cwp_prod_work_overtime`.
