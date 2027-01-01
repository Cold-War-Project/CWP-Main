# Workforce: how many people can work

Jack, 27 December 2026, after a player's report that 45-60% of the population can be hired from the start: bring the women's rights
bonuses near vanilla's. First built and run on 0.3.3 (`claude/project-thread-jqh0oh`: two launches to July 1946, one run to 1991).
**This branch carries the refit made for the multiplayer test build (base b01685dc5, 1 January 2027); it is not launched yet.** Its
numbers are in the next section. Everything after it was measured or calculated on 0.3.3, unless it says otherwise.

## The refit on the test build (b01685dc5)

Measured on a save of 1 January 1946 of that build; health was already at 0.01 a level there, so only the women's rights laws change.

- Workforce: world 50.0% to 42.1%, USA 55 to 45%, USSR 60 to 50%, Britain and France 55 to 45%.
- 1,064 blocks change (919 smaller, 145 larger). Filled jobs, calculated: world -3.2%, USA -8.0%, Britain -5.1%, Argentina -12.7%,
  Switzerland -11.2%, Australia -10.4%, New Zealand -20.8%. Recipe value of the movable buildings at base prices, against the same methods
  before the cut: USA -7.6%, Britain -5.7%, Argentina -14.2%.
- **Which jobs go** (second version, `feat/american-output-1946`). The first one, 1d5c23da2, took the same share from every ordinary building
  in a state. That left American wood at a predicted 1.31 of the base price and cars at 1.50. Now a building loses less when its good
  is short in the owner's market or when it makes much per worker, and more when the market is glutted (clothes stood at 0.71,
  tobacco at 0.58). No ordinary block loses over 65%, but where that frees too little (about two in five of the cut states)
  all go beyond it together, and the state's largest ordinary block keeps at least a fifth (Hawaii's sugar, Oregon's logging).
  Hardest hit, for lack of workers: Maine, New Hampshire, New Zealand's North Island, La Pampa. Prices, supply and industry demand are in
  `tools/start_history/workforce_markets_1946.tsv`, from the save of 1 February. Measure only on the history that the save was made with.
- Local services fall by about half, as in the first version, in Nejd, Vermont, South Australia, the Azores, Madeira, Cape Verde and Gabon (one
  level of two), and by 30 to 45% in Syria, Basra and Maine. None goes to zero.
- The country's largest block of a type keeps 5 levels, because the engine founds a company only on 5 in one state.
- The offices of this build carry hospital staff that script adds on the first day, 12 to 15% above the history's methods in rich
  countries, and the barracks hold 2,000 a level instead of the 1,000 that the methods give. `--measure` counts both as fixed jobs (column
  `soldiers`). The other large building types match the save.
- **Don't run `ownership --write` after this pass.** It would shift a few levels in 1,000 between owners, and `workforce` would then want
  to change some blocks again, because its minimum depends on how many owners a block has. `--undo` gives back every level, but
  leaves some blocks with a slightly different split between owners. For the exact old files take `common/history/buildings` of b01685dc5
  from git, change the ownership there, then run `methods --write` and `workforce --write`, in that order.

### American output

In the two long runs of the test build before this change US GDP was 1,255 and 1,265 billion in 1950, 0.87 of the real 1,456 (Maddison); the
smaller workforce alone would bring it to roughly 0.8. The cause is at the start: American blocks ran older methods than those of
Britain, France, Italy or Canada, and some named no method at all, so they ran the oldest. `python3 -m tools.start_history methods`
puts that right from `methods_1946.tsv`, one row a fact with its source:

- **Logging.** The save had 4 million Americans in logging camps; logging camps and sawmills really had about 0.6 million production workers in 1947
  ([BLS](https://fraser.stlouisfed.org/files/docs/publications/emplpayr/1940s/emplpayr_194807.pdf)). Oregon alone had more logging jobs (1.3 million) than workers (0.6 million). Western camps now yard and haul by
  machine, the rest haul by truck, all still fell by axe and saw, as the
  [BLS described it in 1944](https://fraser.stlouisfed.org/title/wages-basic-lumber-industry-1944-4320/fulltext). France, Italy, Brazil and
  Chile had the machines already.
- **Kraft** pulp in the southern and Washington mills, **pipelines** at oil and gas wells instead of tanker trucks, blasting in Michigan's iron mines.
- **Blocks without methods** (tools, food, furniture, broadcasting, drinks, telephones in the Northeast) run what the other American blocks run.
- **Technologies** the USA lacked and others had: automotive industry, mechanical process control (Britain), high-octane blending (Italy, France),
  long-distance pipelines (the Gulf), mechanized forestry (era 3; France, Italy). Car, engine and refinery plants keep the old methods, so their
  owners modernize them in the first years, as after the war. Diesel engines had 10.7% of the railroads' tractive effort at the
  end of 1946 ([NBER](https://www.nber.org/chapters/c3190.pdf)); left out, because railroad capacity is already in glut.

Calculated, against the first version: American value added +4% at base prices and +11% at predicted prices; against the build without the smaller
workforce, -11% and -14%. Predicted prices on the American market (save / first version / now): wood 1.12 / 1.31 / 0.96, cars 1.25 / 1.50 / 1.25, iron 1.23 /
1.20 / 1.18, coal 1.19 / 1.25 / 1.22, electronics 1.17 / 1.14 / 1.14, paper 1.04 / 1.21 / 1.16, chemicals 0.92 / 1.19 / 1.12, engines 0.89 / 1.10 / 1.11,
tools 1.03 / 1.16 / 1.06, clothes 0.71 / 1.10 / 1.06. Clothes, sugar
and tobacco lose the glut they had. Newly above base, each by less than a fifth: paper, chemicals, engines and consumer electronics (1.07). American
logging still asks for some four times the real number of loggers. 

Short in the game of 549ab5276 (July 1946): cars +45%, small arms +48%, radios and TVs +20%. Small arms were at +41% before the smaller workforce too.
The `add` column of `methods_1946.tsv` puts 30 levels on the radio makers of
Illinois, New Jersey and Pennsylvania: predicted 1.07 (the 24 for New York's arms plants are gone, see the run of fff9d5eec). Cars stay short on purpose, at about the +26% they had before: 1946 was a seller's
market with waiting lists.

**Run of 6f6c5e59f to January 1950** (1 Jan 2027): US GDP 945 billion in February 1946, 1,120 in December, 1,168 in January 1950 (real 1,456; 1,255 in e7a6b0dcc without the smaller
workforce). So the smaller workforce costs about 7%, close to its first-year 8.5%. The stall after 1947 is older: in both runs almost no factories were added. The likely cause: investors' batches piled onto a few
glutted goods (performance-trade.md, "Batches of private construction"). Peasants grew from 4.9 to 11.5 million for want of new workplaces; factories were fully staffed.

Small arms stayed at +45 to +61% although New York got 24 levels: households split their luxury spending by what is on offer, so more guns meant more buyers. Their weight in
`popneed_luxury_items` went from 0.75 to 0.4, which did little (see the next run). The log line about Arkansas's oil rigs is the game's own depletion of oil fields.

**Run of fff9d5eec to February 1950** (1 Jan 2027, with the investor change of performance-trade.md): US GDP 1,191 billion, cars from 164 to 349 levels (+23% of base to -9%), paid jobs still flat at 58.4 million.
- **Flat jobs are history, not a fault.** Real civilian employment was 57.0 million in 1947 and 58.9 in 1950, farms included (BLS, CPS table 1). The people who stay on farms of their own are what is above history.
- **Compare with the right year.** Real GDP (Maddison, 1990 dollars): 1,305 in 1946, 1,286 in 1947, 1,340 in 1949, 1,456 as the average of 1950. February 1950 is thus about 11% under 1949, not 18%.
- **What is missing is output per worker, from the first day.** January 1947 was already 14% low. Moving jobs from glutted to dear industries at the start was calculated and brings nothing at market prices. More output per worker means
  other recipes or jobs per level, and those are Jack's approved classes (labour-density.md), so nothing was changed there.
- **Small arms: an obsession.** American culture was obsessed with guns, and in the saves an obsession weighs at least 0.25 in its need whatever the supply, weight or share (without it: about 0.02 to 0.06). So
  Americans spent about a fifth of their luxury money on guns, and neither more plants nor a lower weight helped. The obsession is gone from the American culture (cars stay one); the household weight is back at 0.75 and New York's 24
  extra levels are out again. The Second Amendment, in force from 1946, no longer adds the obsession back. The next run
  settled how many arms plants America needs without that demand (below). The Pashtuns keep their obsession with guns.
- The log line "Scoped object of type 'building' is not valid" at cwp_invest_on_actions.txt appears twice, once right after the game's own failure to create a skyscraper. It was in e7a6b0dcc's log too and stops nothing.

**Run of 21fc57bcc to February 1950** (1 Jan 2027, with the fix for small arms and restaurants in all American service sectors at 0.55 times the levels): US GDP 1,125 billion in January 1947, 1,220 in February 1950; paid jobs 58.0 million.
- **Restaurants don't last.** By January 1947 the AI had switched them off in 203 of 266 levels, so services stood at 24,000 a week and 1.14 of base there (1.26 in 1950), against 36,000 and 0.81 in fff9d5eec's January 1947. The row is out again.
- **Services are a local good, sold only in their own state, and the 1946 start had them in the wrong states.** In February 1946 (6f6c5e59f) New Jersey, Massachusetts, Connecticut, Pennsylvania and Puerto Rico got the lowest possible price (0.25)
  for nearly half of all American services, while Ohio, Texas, Missouri, Florida and six more states paid the highest (1.75). `methods_1946.tsv` now moves levels between states by what each one bought in four saves (about 200 to 320 services a week per
  million people; 190 to 250 where the price stood at its limit, a guess): New Jersey 48 to 18, Massachusetts 48 to 19, New York 34 to 57, Ohio 7 to 26, California 19 to 34, Texas 9 to 19. 481 levels in all, 465 before 21fc57bcc.
  New Jersey, Massachusetts and Connecticut were set by hand above their need, to spare jobs: expected 0.5 to 0.7 of base. When New Jersey went from 48 to 27 nobody ended up unemployed, but peasants rose from about 6 to 10% of its workforce.
  The workforce pass takes the added jobs from others in the same state, mostly in goods that are cheap (shipyards 152 to about 134, textiles 341 to about 318 against 21fc57bcc): watch ships and clothes.
- **Small arms: +25% in February 1950.** 42 plants made 1,790 a week with Japan's and Germany's; the army and forts took 1,412 (756 in January 1947), households about 1,000. Nobody builds arms plants, so the start now has 50 (row `x0.65`):
  expected about 5% over base in 1947 and 10% in 1950. Artillery: 206 made, 291 needed in 1950, so about +10%; but near the lowest price in 1947 (about 245 made, 123 needed), so check that the plants keep making it.
- Car plants: 169 to 206 levels (164 to 349 in fff9d5eec), price +12%. Which industry investors pick is partly chance.

- Late game: in those runs only 57 to 73% of Americans in the workforce had a paid job in 1991, so the smaller workforce should first
  take away farmers on their own land, and cost the USA less late output than on 0.3.3. A guess until a run shows it.

## What was wrong

The share of people in the workforce is 0.25 (`WORKING_ADULT_RATIO_BASE`) plus the rights-of-women law plus the health
institution, less 0.01 a level of pensions. Our laws gave two to three times vanilla's bonus, and the health bonus isn't in vanilla. Measured in 0.3.3 saves of 1950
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

The start placed 76 million jobs in the USA, for 83 million workers, of whom 15 million were on farms of their own: 8 million places
stood empty. With fewer workers that gap would grow, so `python3 -m tools.start_history workforce` refits the levels. The rule and its
options are in the head of `tools/start_history/workforce.py`; its data is `tools/start_history/workforce_1946.tsv`; `--report FILE`
writes jobs and value added by country, and output by good for the world.

- A state that asks for more than 97% of its workforce loses levels. Mines, oil, gas, military goods, explosives, medicines, services
  and telecommunications lose a third as much as the rest, and never more than half. Power plants lose nothing.
- Where a country would lose over a tenth of a building type, levels move to its other states, as far as
  those have spare workers, infrastructure and land. Where they don't, big losses stay: levels of American logging camps 528 to 292
  (many stood empty; real output -26%), Argentina's food industry 87 to 50, New Zealand's food industry 26 to 8.
- 1,055 blocks shrink, 147 grow. Start companies keep their levels, and the largest block of a type keeps the level that a company type
  asks for. Offices, armies, ports, railways, trade centers and construction are not touched.
- Calculated, not measured: filled jobs -4% in the world, -8.5% in the USA (67.5 to 61.8 million), -6% in Britain, -15% in Argentina,
  -19% in Switzerland, -25% in New Zealand, about 0 in the USSR and France.
- **The 1946 balance moves.** Value added of these buildings falls about 9% in the USA, 7% in Britain, 17% in Argentina and 0.5% in
  the USSR. "The USA anchor holds (predicted 1.01)" in start-situation.md was predicted before this pass.
- Output in the world falls by up to 12% a good (consumer electronics and engines most; wood 9%, steel 6%, grain from farms 5%).
  Demand from pops falls by about 6%, because a dependent needs half of what a worker needs. The USA makes 26% less wood.
- **Peasants are the buffer.** Workers outside these jobs fall by 23% in the world: USSR -29%, Japan -29%, Italy -31%, France -35%,
  Britain -67%, USA -79% (16 to 3.3 million), Nationalist China -13%, Egypt -17%. Subsistence farms grow most of the world's grain, so
  grain gets scarcer, and the same farms make some services, fabric and wood.
- About 45 state shares still have more jobs than workers, nearly all small and overfull before too. The largest: Maine 124k, Dutch
  West Indies 120k, South Australia 66k, British Indian Ocean Territory 60k. The report lists them.

**Merges.** On a branch that changes the 1946 buildings (the major update preview does), don't merge the levels by hand: take that branch's
buildings files, then run `workforce --measure SAVE --save-rev REV` on a 1 January save of that branch (`--prices` takes a 1 February save), `methods --write` and `workforce --write`.

## The first launch (67ba103f0 against 0.3.3, to 2 July 1946)

The log was clean and the workforce shares matched. What else came out:

- **Fault, fixed since:** jobs were cut too hard. `refill.Recipes.eff` takes the first production method of a group that the history
  doesn't name, and in the staffing and automation groups that is the labour-intensive one, not the default. A logging camp counted as
  15,000 workers instead of 10,000. The USA got 57 million jobs instead of the 61.5 million planned, and its GDP was 15% under 0.3.3's.
  `workforce.py` now takes the default; its jobs match that save within 0.3% (283.7 against 283.0 million). **`refill.py` still has the
  fault**, left alone because its levels are already in the history: fix it before refill runs again.
- **Deficits** are construction: 62 countries against 46 (weekly income over 3,000), and without construction spending 1 in each run.
  Nearly all pay from cash. Nationalist China's taxes on its peasants fell 14% in February, like its peasants. By July it had half of 0.3.3's, because
  its civil war went another way (its eastern states paid a quarter).
- **French radicals** (3.8% against 0.2%): people live worse than at the start they were given, because each worker keeps more
  dependents (standard of living 18.8 against 21.2). It comes with the smaller workforce.
- **Migration to the USA** (none against 200,000 in five months): probably because 0.3.3 left millions of American jobs open, and the
  refit leaves none.
- Standard of living is 1 to 2.5 points lower in most countries, and higher in Argentina.

## The second launch (ae8fe5be5, refitted jobs)

- US jobs filled: 60.1 million in February and 59.4 in July, against 57 in the first launch. The history asks for 60.2 million, and 2
  million more sit in buildings that it doesn't place, so 97% and 96% are filled. The "62 million" was every place filled. 0.3.3 fills 90%.
- What stays empty is not a workforce problem: American power plants stood at 55% in July in both builds (more capacity than demand),
  and banks, telecommunications and explosives plants are also partly idle. Iowa, Oklahoma and the Ryukyus have more people than jobs.
- US GDP: 7% under 0.3.3 in February, 11% in July. Deficits without construction spending: 1 country in each build.
- Standard of living in Japan 21.2 against 24.8, France 19.8 against 21.2.

## The run to 1991 (ae8fe5be5 against 0.3.3, one campaign each)

| GDP against the real figure (Maddison, game GDP x1000) | 1950, new | 0.3.3 | 1990, new | 0.3.3 |
|---|---|---|---|---|
| USA | 0.80 | 0.90 | 1.15 | 1.62 |
| USSR | 0.63 | 0.71 | 1.10 | 0.78 |
| Britain | 1.07 | 1.19 | 2.57 | 3.71 |
| France | 0.87 | 0.85 | 2.39 | 3.27 |
| Japan | 1.16 | 1.14 | 1.44 | 1.18 |

- **From the change:** the USA and Britain are 24-27% under 0.3.3 in 1962 and 29-41% from 1970, not "up to a fifth". They run out of workers, so
  GDP follows the workforce (46-49% against 59-65%) and compounds. The USA is too poor until the 1970s, then closer to history than 0.3.3.
- **USSR against the USA:** the USA is 3.0 times the USSR in 1991, 6.0 in 0.3.3 and 2.9 in reality. The USSR still has peasants to hire, so
  it loses less. How much it gains is partly chance: by GDP and people per head, the control's USSR held 312 million people in 1962, another 0.3.3 run's 238 and
  this run's 251, and its GDP in that other run (0.646B) beat this one's (0.577B).
- **France's radicals:** mostly the war in Vietnam. This France conquered Tonkin around 1961 and still held it in 1991 (14.6, then 17.9 million
  people, not incorporated); neither 0.3.3 save has it. In 1962 42% of Tonkin was radical, and the French themselves were 10%
  radical. Lower living standards add to it. By 1991 41% of the French were radical in every class; that rise isn't explained.
- **Japan: a wage trap that 0.3.3 has too.** Every Japanese had a job in 1991, but the base wage was 377 a year against 4,255 in the control
  (GDP per head is the same); the difference stays with the owners. Japan kept Poor Laws and Regulatory Bodies here, and had Old Age
  Pensions and Worker Protections there. In both 1991 saves the 26 richest countries split the same way: 200 to 520 with Poor Laws and
  Regulatory Bodies or no workers' rights (Mexico, Colombia, Cuba, Portugal, Turkey), 680 to 7,100 with pensions. Both good laws raise the minimum
  wage per institution level, so the gap probably feeds on itself. A country on Poor Laws stays poor however much it produces.
  Not caused by the smaller workforce; it needs its own fix.

## What a launch must check

On the test build, compare with b01685dc5's saves of 1 January and 1 February 1946 (US GDP 944.7 on 1 February), not with the 0.3.3 figures below.

1. error.log clean. A women's rights law and the health institution show the new Workforce Ratio.
2. 1 February to 1 July 1946 (the targets here are 0.3.3's): filled jobs in the USA near 60 million and US GDP 7 to 11% under 0.3.3; workforce shares above; fewer states short of workers; GDP of the USA, Britain
   and Argentina against their 1946 targets; prices of grain, wood, engines, steel and fabric; countries in deficit; radicals and
   standard of living in the USSR, Japan, France, Italy, India, China, Egypt and Indonesia; unemployment in Britain.
3. Migration: labor is scarcer in the rich countries, so watch pull into the USA.
4. A run to 1991: in the older long run every worker of France and Germany had a job by then, at 60% of the people. The ceiling is now about 50%, so late GDP in rich
   countries is a quarter to two fifths lower and automation worth more. Compare the USA with the USSR, whose workforce falls by a similar share.
