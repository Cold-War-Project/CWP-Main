# Economy overhaul: builders and their work (24 December 2026)

Construction sectors that stand idle (Turkey, Egypt, Indonesia), and treasuries that pile up for want of them (India, China). **Nothing here has run in game.** Overview: [economy-overhaul.md](economy-overhaul.md). Evidence: the saves of January 1950, 1955, 1958 and 1962 from the AI-only run of the combined build 60269e37e. The USA had no AI in that run.

**The measure.** One project takes at most 20 to 45 points a week (`country_max_weekly_construction_progress_add`, by technology and law). So the queue can use at most its levels times that limit, its "room". The rules compare room with the points the country makes (`modifier:country_construction_add`).

## A. Idle builders

| Turkey | Sector levels | Points made | Points used | Room | Target of the AI strategy | Treasury / limit |
|---|---|---|---|---|---|---|
| 1950 | 16 | 174 | 153 | 525 | 104 (260 with the floor for idle treasuries) | 2.8 |
| 1955 | 234 | 2,808 | 207 | 270 | 149 | 0.6 |
| 1958 | 339 | 4,079 | 248 | 360 | 168 | 0.2 |
| 1962 | 353 | 3,985 | 341 | 525 | 278 | 0.3 |

- **Who built them: by all signs the engine's own AI, far above the target.** Our rules order in the most populous states only. Turkey's sectors stand evenly in all twelve states, 24 levels in the smallest (Kars, 0.6 million people) and 25 in the largest. The rule and the floor for idle treasuries work only above the reserve limit, and 105 levels came after January 1955, when the treasury held 0.6 of it. The floor may have started the boom before 1953.
- **The target is not the cause.** Recomputed by hand for 1958: 10 free points, 97 for the investors' weekly savings, 28 for the budget (capped by income at 116 and by GDP at 65, neither binds), times 1.25 for the strategy. The engine seems to treat sectors above the target as nice to have, not as unwanted. A level costs 25 points, so a country with some money and room in its queue keeps adding them. A lower target can't stop that.
- **Why they stand idle: nothing to build.** All are state-owned, fully staffed, in incorporated states, without a goods shortage and with infrastructure to spare. Turkey had 12 projects at 30 points each and a budget that broke even.
- **Cost:** 339,000 workers in 1958, but only 11,000 a week in wages. Building goods are bought only for points used.
- **Older than this branch.** A run without it (a8a767bc6) gave Turkey 647 levels in 1970, Argentina 394 and Poland 476. Points used per level: 0.9, 6.9 and 0.1.

**Rules** (`cwp_builders_*`, monthly, AI only):

1. **Stop.** Builders are idle when a country makes more than twice its room, over 50 points and over 2.5 points per million of GDP. After three idle months it can queue no more sectors (`can_build_government` in `common/buildings/13_construction.txt`). A month with enough work takes three months off the count. Countries that used their builders made 0.5 to 5.8 points per million in 1958, Turkey 80.
2. **Give up.** After 24 idle months a market economy closes the sectors of its smallest state (`remove_building`, as in `cwp_ai_empty_building_cleanup`), at most one state in six months. It keeps three times its room and 5 points per million of GDP. Command economies keep theirs, because the planner's orders grow with them.

**Replayed on the saves** (idle countries with at least 10 levels; in brackets the levels rule 2 may still close, once the 24 months have passed):

| Save | Idle |
|---|---|
| 1950 | Brazil 83 (5), Egypt 11 (3) |
| 1955 | Turkey 234 (133), Brazil 131 (11), Indonesia 108 (33), Poland 78, France 62 (0), Egypt 50 (6), Czechoslovakia 45 (0), Persia 10, Burma 10 (1) |
| 1958 | Turkey 339 (199), Brazil 133 (0), Indonesia 126 (49), Egypt 92 (43), Poland 78, South Korea 22 (0), Persia 14, Peru 10 (1) |
| 1962 | Turkey 353 (160), Indonesia 158 (0), Brazil 133 (0), Egypt 94 (38), East Germany 81, Poland 78, South Korea 42 (18), Sudan 19 (12), Burma 12 (6), Malaya 10 (4), Peru 10 (1) |

With rule 1 Turkey should stop near twice its room: 600 to 1,000 points, 50 to 90 levels.

**Rich countries in 1958:** no effect on the USA (644 points, room 960), Britain (418, 350), West Germany (286, 1,050), Japan (671, 1,610) or Canada (137, 180). France is blocked in 1955, but had 62 levels in 1955, 1958 and 1962 anyway.

- **Pass:** by 1962 Turkey under 120 levels, Egypt under 40, Indonesia under 80; the five rich countries above within 5% of the run without these rules.
- **Launch check:** no error lines naming `cwp_builders`, `can_build_government` or `remove_building`. In an observer run a country with `cwp_idle_builders_var` of 3 or more gains no sector level (checks that the AI obeys the block), and one at 24 loses the sectors of its smallest state.
- **Not confirmed:** that the engine's AI ignores its target, and that `construction_queue_num_queued_levels` works as a value (documented as a comparison). If it reads 0, rule 2 still keeps 5 points per million of GDP.

## B. Idle treasuries

India and China had the opposite problem: every builder at work, 15 to 55 projects waiting, and money piling up. Every condition of the old rule, read from the saves:

| | India 1950 | India 1955 | India 1958 | India 1962 | China 1955 | China 1958 | China 1962 |
|---|---|---|---|---|---|---|---|
| Treasury / GDP | 37% | 55% | 58% | 69% | 16% | 53% | 66% |
| Treasury / limit (1.5 needed) | 1.8 | 2.7 | 2.9 | 3.4 | **0.8** | 2.7 | 3.3 |
| Left over / fixed income (10% needed) | **9.7%** | 40% | 37% | 48% | 60% | 45% | 44% |
| Government levels queued (under 60 needed) | 47 | 57 | **68** | **72** | 18 | 30 | 37 |
| Points made / used | 485 / 485 | 563 / 562 | 671 / 659 | 709 / 717 | 187 / 188 | 277 / 271 | 349 / 354 |
| Sectors under way (under 3 needed) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Projects waiting for builders | 26 | 34 | 41 | 55 | 15 | 20 | 27 |
| Sector levels | 63 | 70 | 78 | 97 | 30 | 39 | 48 |

Both had interventionism in 1958, no debt, no patrimonial elite and 24 or more incorporated states with over 250,000 people (China 32).

- **India, 1958 and 1962:** the limit of 60 queued levels blocks. It was meant for planners, but in India a long queue is the sign that builders are missing.
- **China, and India in 1955:** everything readable passes, yet the most populous states gained 1 to 3 levels in years, where a sector a month was due. By elimination `has_wasted_construction` blocks: it seems to be true even while projects wait. It can't be read from a save. The same test switched off the floor under the AI's target.
- **The AI's own queue** was full (68 government levels in India against 1 + 5% of its points = 35), so it added no sectors either.
- **Later pieces of this branch don't solve it.** Investors' savings (`cwp_takeoff_savings_idle`) need a pool of a tenth of GDP; India's and China's held 0 to 4%. Development planning adds projects to a queue that is too long already. China had left Traditionalism by itself in this run. Turkey is no poor farming country, so none of these reach it.

**Rule** (`cwp_builders_spend_idle_treasury`, monthly, AI market economies (since 2 January 2027 planned ones too, section E); replaces the market half of `cwp_ai_idle_treasury_construction_backstop`): from 1.5 times the reserve limit, with a tenth of the income left over and room for half as many points again, the country orders a batch of sectors. Its size is what the surplus above that tenth pays for (22,500 a week for each sector), at most a tenth more points and 20 sectors, one for each state, the most populous first. The next batch waits until this one stands, and at least six months. The floor under the target and `cwp_takeoff_savings_idle` use the same test of room instead of `has_wasted_construction`.

**Replayed on the saves** (sectors ordered):

| Save | Orders |
|---|---|
| 1950 | Turkey 4 |
| 1955 | India 12 |
| 1958 | India 14, China 6 |
| 1962 | India 15, China 7 (USA 13, if an AI ran it) |

Nobody else qualifies: Britain, West Germany, Japan, Canada and France held under half their limit in 1958. In 1958 India's surplus above the tenth would pay for about 400 points, four to five batches, so two to three years. Then the hoard shrinks by itself: in these saves the money above the limit decayed by nearly its own size each year, so with a tenth of income left over India settles near 30% of GDP and China near 29%.

- **Pass:** India and China under 40% of GDP in the treasury by five years after they first pass 1.5 times the limit, with under 15% of income left over; India at least 150 sector levels in 1962 and China 80, over 80% used; neither in default.
- **Launch check:** within a month of passing 1.5 times its limit India has several sectors in its government queue, in different states, and gets no second batch while they wait.
- **Watch:** construction goods. India would buy half as much again; if a point costs over 3,000 a week, the batches are too large.
- **Not confirmed:** `max` in `ordered_scope_state` with a computed number (documented, not used elsewhere in the mod), and that `is_under_construction` counts a sector that still waits in the queue. If it doesn't, the six months are the only brake.
- **Left as it was:** `has_wasted_construction` in the planner of command economies, in `cwp_ai_construction_backstop` (a change would speed up Japan) and in `cwp_takeoff_plan_points`. There it gives India's planning commission all of the construction instead of its share if the trigger is true too often; a year of work in the queue still stops it.

### Idle investment pools and joblessness are two different things (read 2 January 2027 from 52f082ad3, 1970 and 1991; nothing changed)

- **Pools wait for builders** where private projects stand in line and the budget, which pays half under Interventionism, is about even: Japan (1970: 129 weeks of spending, 53 of 101 private projects under way), Brazil, France, Mexico, Spain,
  Hungary. Japan's shrank to 15 weeks by 1991 by itself. The USA of 1946 was the same case (start-situation.md, "American construction"). There `cwp_ai_construction_backstop` also never ran: it stops at 25 queued government
  levels, and the USA had 32 to 111 in the saves of 1946 to 1949.
- **Pools wait for workers** where nobody is left to hire: South Africa in 1991 (1 billion, no peasants, no jobless, all 13 private projects under way), Turkey.
- **Joblessness sits where the pools are empty:** China, Indonesia, Sri Lanka, East Bengal, Portugal and the Philippines held 0 to 5 weeks (the Philippines 32). In the worst states (Henan, Shandong, West Java, Luzon, Ceylon) every subsistence farm is full, so
  people beyond what the land holds become jobless laborers. They need factories or emigration, not freer spending of pools. Argentina differs: its subsistence farms stand empty beside jobless people; not explained.
- **The American pool of 1991 in ee82ac86e: 6,251 million, 92% of GDP (91 million in 1980). No fault, nothing changed.** In 52f082ad3 it held 172 million and spent the same 9.4 million a week. Two things differ from 1980:
  - *More comes in.* By 1980 America had banned strikes and dropped pensions (52f082ad3: social partnership and pensions). Average pay was 1,723 a year in 1991 against 3,446, and buildings' profits 170 million a week against 66 (72 in 1980). That is what "labor laws set pay" is meant to do ([wages.md](wages.md)).
  - *Less goes out.* Investors had 315 projects open, each at its limit of 50 points a week, and used 15,750 points, about as many as in 1980. Cheap glass, cement, steel and tools brought a point from about 1,040 down to 590 a week. Builders weren't missing: 2,007 sectors, most of them idle. Of 164 American plants that pay well, 112 make goods in glut, so they get no batch, and 16 (all mines) goods that are short.
  - Workers were scarce (0.5 million unemployed) but 12.8 million still lived off the land. A player isn't hurt: the money isn't theirs and nothing breaks. Making investors spend it would only lift a country that is already too rich.
  - Japan (1,277 million; poor laws, low pay) and a USSR on cooperative ownership (4,260 million) look the same.
- Left alone on purpose: draining the pools of Japan, France or Britain faster would lift countries whose GDP in 1991 is already about twice history.

## C. The Soviet Union hardly grew

Two runs of the combined test build, before any of this branch's work of 24 December. Real Soviet output grew 5.2% a year in the 1950s by the CIA's estimate ([Harrison 2002, table 1](https://warwick.ac.uk/fac/soc/economics/staff/mharrison/public/brezhnev2002.pdf)) and 5.7% by [Ofer's](https://apps.dtic.mil/sti/pdfs/ADA220336.pdf), which makes about 50 to 56% from 1950 to 1958; Khanin's 7.2% would make about 75%.

| Run, year | GDP | Sector levels | Points made / used a week | Planner's monthly cap | Construction, share of income | Fixed program costs, share of income |
|---|---|---|---|---|---|---|
| 60269e37e, 1950 | 334M | 28 | 353 / 275 | 2 | 14% | 25% |
| 60269e37e, 1955 | 356M | 22 | 263 / 105 | 2 | 5% | 34% |
| 60269e37e, 1958 | 345M | 30 | 303 / 210 | 2 | 7% | 21% |
| 60269e37e, 1962 | 385M | 36 | 516 / 554 | 2 | 18% | 21% |
| 5a096d598, 1950 | 347M | 64 | 847 / 877 | 12 | 34% | 24% |
| 5a096d598, 1958 | 397M | 18 | 291 / 312 | 2 | 9% | 36% |
| power bloc branch, 1956 | 408M | 153 | not read / 1160 | not read | 33% | 21% |

The combined runs had no growth work of 24 December in them. What binds, in order:

1. **Programs take the money first.** Every feature charges 2 to 10% of revenue and none looks at the others: nuclear forces (10%, half as much in later builds), hydrogen bomb, sport, intelligence, space, aid, public works (prices since lowered, see below). Then the treasury stays empty, some debt builds up, and the AI's target for construction (made of income, idle reserves and debt) stays at about 240 to 310 points, which is what the USSR had. In 1955 it was borrowing, so its planner stood still. The great powers carry most of this: in 1958 the USA paid 28% and Britain 27%, nobody else over 17%.
   **Rule** (`cwp_cost_ai_room`, `common/script_values/cwp_cost_values.txt`): for an AI country each further program costs a smaller share: the price is divided by 1 + 8 times the load it already carries. Shares that add up to 36% cost about 20%, 21% about 14%, 60% about 28%. A player's programs cost the full share. Money received or saved, penalties, and sums that two countries agree on or a text states use `cwp_sum_s|m|l`, the full share for everybody. No loop, no change to what a program does. A hard ceiling was tried first: a bill that is renewed every month counts itself and jumped between 26% and 3%.
2. **Weak profits of state firms.** 1.9M a week in 1950 with the living standards branch, 3.5M without. Its wage patch (economy-overhaul-living-standards.md) covers that. The first corruption feature took another 7 to 8%; it has been replaced. Neither repair was in these runs.
3. **The planner's order limit was out of date.** It rose from 2 to 12 units a month at 50 sector levels, a line drawn when a level made 1 to 4 points; since 2 December 2026 a level makes 5 to 15. It is now 150 points. In 1950, 1955 and 1958 the USSR left 20 to 60% of its points unused; in 1962 it used them all at the low limit, so this alone would add little. The upper lines (300 and 800 levels) are as stale but were left.
4. **Three hydrogen bomb programs at once.** Every rival's first test offered one, 5% of revenue for five years: 570,000 a week in February 1958, 13% of income, and 14% in two power bloc runs in 1956. A country with a running program is no longer asked (`cwp_rx_fire_bomb`, `cwp_rx.1`); it also gets no fear of Communism from that later test.

### What the programs should cost: prices against real budgets (25 December)

Two different shares: a price in the game is a share of **government income**; histories mostly quote shares of **GDP**. In the 1955 save Soviet income is 45% of GDP (47% to 67% in others); the real Soviet state budget was 539.5 of 1,143 billion rubles, 47%. The American state is smaller: 22 to 36% in the saves, 16 to 19% in reality.

| | Real USSR | Game USSR (runs 60269e37e, 5a096d598) | Real USA |
|---|---|---|---|
| Whole defense, share of GDP | 24% in 1951, 14% in 1959 (CIA, 1982 prices); 9% in 1955 in the prices of the day, official budget | army, nuclear forces and bomb programs 22% in 1950, 19% in 1955, 15% in 1958; 24% in February 1958 in the other run | 5% in 1950, 11% in 1955, 10% in 1958 |
| Atomic industry (bombs, not bombers and missiles) | about 100 billion rubles to mid-1960, under 1% of GDP a year; 1.1% in the mid-1960s | nuclear forces (bombs, bombers and missiles together) 4.4 to 6.6%, each bomb program 2.3 to 2.5% more, up to three at once | 4.1 billion voted for 1953, 1% of GDP; less was spent in the year |
| Space | up to 1.5% (1980s) | 0.9 to 2.9% in 1955 and 1958 | 0.03% in 1958, 0.3% in 1962 (all science and space) |
| Sport | no separate figure found; all health care and sport together 5 to 6% of the budget | 2% of income, 0.9 to 1.3% of GDP | no federal program |
| Foreign intelligence and covert action | no figure found; police, camps, border troops and state security together 5% of the budget in 1950, 2.5% in 1955 | 2% of income, 1% of GDP | covert action 82 million in 1952, 0.1% of the budget |
| Foreign aid | net aid to developing countries 0.03% of GDP in 1968; no share found for loans to China and Eastern Europe in the 1950s | 2 to 8.5% of income, 1 to 5.6% of GDP | 11% of the budget in 1950 with the Marshall Plan (1.7% of GDP), 4% in 1958 (0.7%) |

Sources: Soviet budget [istmat.org](https://istmat.org/node/18453); Soviet GDP 1955 [Bornstein, NBER](https://www.nber.org/chapters/c5095.pdf); defense share [CIA, Watching the Bear, ch. 2](https://www.cia.gov/resources/csi/static/Watching-the-Bear-2-Chap2-TheEconomy.pdf); atomic industry [CIA, Costing Nuclear Programs](https://www.cia.gov/resources/csi/static/Costing-Nuclear-Programs.pdf); space [GlobalSecurity](https://www.globalsecurity.org/space/world/russia/1981_1987_resource_burden_of_the_soviet_space_programs.htm); aid [NATO economic committee 1969](https://mfa.bg/upload/77818/AC_89-WP_287_ENG_NHQL600606.pdf); USA [Historical Tables 3.1](https://www.govinfo.gov/content/pkg/BUDGET-2009-TAB/html/BUDGET-2009-TAB-5-1.htm), [Atomic Energy Commission history](https://www.energy.gov/sites/default/files/2013/08/f2/HewlettandHollAtomsforPeaceandWarComplete.pdf), [Church Committee, book IV](https://www.aarclibrary.org/publib/church/reports/book4/pdf/ChurchB4_1_CIA.pdf). Shares not quoted there are worked out from their amounts.

Against the CIA's figures total Soviet defense is about right, against the official budget it is high; after these cuts it is about 14% in 1955 and 12% in 1958. The smaller programs are far too dear, and the bomb is paid for twice. New prices, for everyone, players included (share of income):

| Program | Was | Now | Where |
|---|---|---|---|
| Hydrogen bomb program | 5% | 2% | this branch |
| Money for a friendly party abroad (`cwp_eur_cwe`), aid to one side of a divided nation (`cwp_tmpl_dn.4`) | 2% | 0.5% | this branch |
| First bomb program, and the crash program on top of it, GDP of 200 million or more | 5% each | 2% each | patch |
| Hydrogen bomb test at a remote site, one year | 5% | 2% | patch |
| State sport, hosting the Games, training center, trainers | 2% | 0.5% | patch |
| Aid to a side in China, Korea, Vietnam or Latin America | 5% or 2% | 2% or 0.5% | patch |
| Rebuilding aid after those wars | 5% or 2% | 2% or 0.5% | patch |
| Aid in a civil war: to the government, to the rebels | 5%, 2% | 2%, 0.5% | patch |

"Patch" is work on features of other branches, against the combined test build. Left alone: nuclear forces (already halved in the build, at most 5%), rearmament 5% (the real USA went from 5% to 13% of GDP), the Marshall Plan 10% (real: about 8% of the budget), public works 2% (they give 15% more construction). Space and intelligence are buildings in the build, paid in goods and wages; not measured yet.

The same Soviet programs at the new prices, before the AI's discount: 1950 25% of income to about 11%, 1955 34% to about 15%, 1958 21% to about 7%, February 1958 in the other run 36% to about 12%. Not all of that is this change: nuclear forces were halved before it, only one hydrogen bomb program runs at a time (that run had three), and the build no longer charges space and intelligence this way (their goods and wages come on top). In 1958 those make up about two thirds of the drop.

- **Pass (observer run to 1962):** the USSR's program costs (first number of `weekly_expenses`) under 15% of income in 1950, 1955 and 1958; `cwp_ai_plan_cap_final` at 12 (1200000 in the save); at least 80% of its points used while it isn't borrowing; construction above 15% of income in 1955 and rising; GDP up 25 to 60% from 1950 to 1958.
- **Watch:** East Germany, which now orders 6 units a month instead of 1 and already spent over three quarters of its income on construction, and Korea and Portugal under a planned economy: no default. The USA and Britain also gain money: their construction and debt.
- **If the USSR still builds under 15% of income without debt:** the income term for command economies in `wanted_construction_output` is next.
- **Not confirmed:** that `modifier:country_expenses_add` counts a program from the day it starts. If it counts a day later, programs started on the same day don't see each other. The AI's target can't be read from a save; the numbers above are worked out.

## D. The Soviet and Chinese treasuries, run to 1960 (25 December 2026, not run in game)

Observer run of the combined build 3618f1d19, with the Soviet repair of section C and the lower prices. All shares are of government income without the investment pool, unless noted.

**USSR.** It earned 1.6 million a week less than it spent in 1955, went from 80 million in the treasury (1953) to 43 million in debt (January 1956), and then broke even without paying much back.

| | 1952 | 1957 | 1958 | 1960 | Real |
|---|---|---|---|---|---|
| Construction sectors, points made | 55, 650 | 141, 1,915 | 141, 1,971 | 141, 1,970 | |
| Points the budget can keep at work (rule 1) | 866 | 554 | about 520 | 1,210 | |
| Spent on construction | 27% | 24% | 16% | 22% | |
| Army and navy, goods and wages, share of GDP | 16.4% | about 17.7% | 17.8% | 14.9% | 24% in 1951, 14% in 1959 (section C) |
| Offices, health and universities, goods and wages | 29% | 31% | 33% | 23% | about a fifth of the budget for administration, schools and health (from memory, not checked) |
| Programs | 14% | 17% | 17% | 17% | a few percent (table in section C) |
| of that, losses of state farms | 6% | 6% | 6% | 4% | a small part of the farms (from memory, not checked) |
| The black site alone | 1% | 3% | 5% | 1% | |

The army is in line with the CIA's figures, so it isn't cut. The rest of the gap has four causes, and all four count for every AI country:

1. **Builders beyond the budget.** The game's own AI put one to three sectors into every state while the treasury was full (the pattern of Turkey, section A). A command economy has no investors, so the budget pays for them all.
   **Rule** (`cwp_builders_outgrow_budget`): an AI planned economy orders no more sectors once it makes as many points as its budget can keep at work: what is left of its regular income before construction, plus the reserves above half their limit over two years, at 2,000 a week for a point (`cwp_builders_affordable_points`). Because that counts finished sectors only and the AI orders in waves, it also waits while three states are building sectors (`cwp_builders_growing_var`, set monthly). The planner also skips a month with a deficit over 2% of income and under a quarter of the reserve limit left.
2. **Every farm a state farm.** The yearly rule for the AI turns one state at a time, but the game's AI chooses methods itself and had turned all of them by 1950: 290,000 a week in losses and 48,000 in lost deliveries. In Yugoslavia it was about 30% of income and the country was 45% of the way to its credit limit. **Repair:** `ai_value = -100000000` on both state farm methods ([collective-farms.md](collective-farms.md)).
3. **Methods counted many times.** Activating a production method that a building already uses adds a second copy with all its costs. The Soviet black site had 97 copies of one method in 1958 (275,000 a week), Canada's 70 in 1960 (168,000). Air bases had up to 16, bomber bases 2. **Repair:** the scripts for black sites, air bases, nuclear sites and farms now go state by state and skip a building that already uses the method. New script must do the same.
4. **Programs that don't shrink in debt.** **Rule** (`cwp_cost_ai_room`): an AI in debt pays less for each program: four times its debt as a share of the credit limit comes off, at most half. Its programs do the same as before, a small help to the AI, but money it hands over at these prices (union contributions, food aid) shrinks too. Players pay in full.

At the numbers of January 1958 these free about 750,000 a week, 15% of income: state farms 340,000, copies 250,000, and 150,000 on other programs while the debt lasts. That could pay off the 48 million in a bit over a year. Whether it also speeds up building isn't shown: the USSR used only 577 of its 1,971 points that month, because the planner had stopped ordering.

**China.** Its queue held 300 government offices and 2 other buildings in 1957, 313 and 2 in 1958, 290 and 2 in 1960. At 65 to 130 points a week that is four to nine years of work, so no factory was ever begun (199 industry levels in 1957, 197 in 1960). It had 64 offices queued in 1950 while its offices already gave half as much again as it needed. The offices also cost 100% of its income in 1957 and 52% in 1960.
**Rule** (`cwp_ai_offices_blocked`, `can_build_government` of the offices): an AI with 20 levels waiting, or with five and half a year of government work or any debt, orders no more offices, unless it is short of bureaucracy and can afford them. This also stalls the offices of an AI's new capital for that time. Debt counts since the run to 1963: in debt the engine can stop government building altogether (28 small countries on 1 January 1948), and each reading of the queue's duration then writes "The total construction speed is zero". China stays poor: private investors had 27 million waiting in 1960 with 31 points a week to build with, the offices it has still cost half its income, and it is still under Traditionalism with a land tax.

- **Pass (new campaign, to 1960):** the USSR never over 5% of its credit limit in debt for two years running; its sectors grow no faster than rule 1 allows (points at most about a quarter above the affordable ones); `pm_cwp_state_farm` on at most one Soviet state more for each year; no building with the same method twice in `production_methods`; China with under 30 offices queued and more industry every year from 1955.
- **Run of ee82ac86e, January 1956: the USSR in debt again** (one run; the same build line without debt in 52f082ad3). In March 1950 it was inside the spread of three other runs (GDP 355B against 339 to 367B) but lost 0.57 million a week (the others: from a gain of 0.17 to a loss of 0.43 million). By 1956
  it owed 101 of 311 million, had paused construction (5 sectors instead of 77) and made 376B instead of 466B. Taxes stood at "very high": income tax brought 0.54 million a week more than in 52f082ad3, while state dividends brought 3.35 million less, because mines and factories paid about twice the wages
  (2,200 against 1,140) on a smaller output. LIKELY, NOT SHOWN: the high tax itself pushes wages up, as buildings aim at a living standard after tax, so a planned economy that raises taxes loses more in dividends than it gains. No save exists between 1950 and 1956, so what came first is unknown.
  **By 1962 the debt was gone and taxes were back to normal, so the tax idea is dropped.** What lasted is slow building afterwards, and 52f082ad3 has the same fault: section E.
- **Watch:** East Germany (633 points in 1952, 265 affordable, debt 33%) should stop building sectors too; a USSR that piles up money again instead (over 1.5 times its limit); Chinese tax losses from too little bureaucracy.
- **Not confirmed:** that the queue's estimated duration counts offices waiting behind others, that automatic expansion obeys `can_build_government`, and that `net_fixed_income` leaves out construction (the game's tutorial says so).

## E. Planned economies save instead of building (2 January 2027, run to 1962)

Soviet figures for January 1962, money by the week:

| | 52f082ad3 | ee82ac86e |
|---|---|---|
| GDP (real: about 900B, from memory, not checked) | 634B | 450B |
| Treasury | 292M | 207M |
| Left over | 2.8M of 8.3M income | 1.9M of 6.1M |
| Construction | 1.46M, about 12% of GDP | 1.27M, about 15% |
| Sectors, points used | 77 (77 in 1956 too), 1,563 | 64, 898 |
| Orders waiting | 155, 57 weeks of work | 138, 87 weeks of work |

Money and orders were there, so builders were most likely what was missing. Both runs used about all the points their sectors make (worked out from the methods and the speed in the queue; `country_construction_add` isn't in a save). Why no sectors were added:

- **The rule for this was switched off by the planner.** `cwp_ai_idle_treasury_construction_backstop` stops at 60 waiting orders, and the planner orders more while the treasury is full: 128 and 120 waiting in March 1950, 158 and 141 in 1962 (three of them no longer valid).
- **The game's own AI had no place left.** It stops queuing at 1 plus 5% of the points (section B), about 79 and 46 places. Which buildings it counts isn't known.
- **The target** was about what 52f082ad3 already made (1,180 points, or 1,490 with the 1.25 of its strategy, against 1,563), and somewhat above it in ee82ac86e (880 or 1,110 against 898). Worked out, not read.

In ee82ac86e the slump of the 1950s made it worse: the country first paid off 101 million and then saved 207 million, with few sectors.

**Change:** the two rules that let market economies build with a full treasury (section B) now count for planned economies too: `cwp_builders_spend_idle_treasury` orders a batch from 1.5 times the reserve limit, and the floor in `wanted_construction_output` keeps the AI from cutting it. Both end at one point for each 300,000 of GDP (`cwp_builders_may_add_from_treasury` for orders), 2,113 and 1,500 points for the USSR of 1962, and `cwp_builders_outgrow_budget` still blocks orders the budget can't carry.
In 1962 a batch would be 18 to 20 sectors, about a quarter more builders, and the next one waits until those stand. East Germany (1,036 points at 116B GDP) is far over the limit, so it orders nothing. The reserve limit isn't in the save; an older run had 194 million at about three times the limit, so both treasuries should be above 1.5.

- **Pass:** over 77 Soviet sectors by 1962 while the treasury is over its limit, no lasting debt, and a smaller hoard.
- **Watch:** cement, glass and steel prices in the Soviet market; batches stuck behind the 57 to 87 weeks of waiting orders (the next batch waits for them); sectors cut when the treasury falls under its limit.
- **Run of 037d71760 to February 1962: passed** (one run). Sectors 64 from 1950 to 1955, 66 in 1956, 116 in 1962; never in debt; GDP 574B. Nothing to change:
  - *1950 to 1956 the rule was rightly off.* The budget lost up to 0.46 million a week until 1953 and never had the tenth of its income left over that an order needs (0.33 of 5.0 million in 1956). The treasury of 45 to 83 million was a normal reserve: the limit isn't in the save, estimated at a fifth of GDP (about 85 million in 1956).
  - *In 1962 the rule is at its end.* Construction cost 2.9 million a week, 27% of GDP, and used 2,024 points against a ceiling of 1,913. 0.6 million a week was left over, 8% of income. The 206 million are 1.8 times the estimated limit.
  - *The debt of ee82ac86e looks like chance on a thin margin.* Both runs stood alike in March 1950 (83 million, losing 0.46 and 0.57 million a week). Here state dividends rose from 3.3 to 4.0 million by 1956 and the treasury turned at 45 million in 1953; there GDP fell from 365B to 355B around 1952 and 1953. Why it fell isn't known.
- **Not confirmed:** whether the game checks `can_build_government` again on waiting orders. If it did, `cwp_builders_growing_var` would make a whole batch invalid a month after it was ordered, so a state that is already building a sector now always passes. In the saves read, all queued sectors were valid and that variable was nowhere set.
- **Not done:** the slump itself (debt between 1950 and 1956) is unexplained, for lack of a save in between.
