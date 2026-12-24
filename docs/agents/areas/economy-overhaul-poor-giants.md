# Economy overhaul: poor giants (24 December 2026)

Why China, India and countries like them do not grow, and the repair. **Nothing here has run in game.** Overview: [economy-overhaul.md](economy-overhaul.md). Section B there (idle treasuries, 669555af2) is the first half of this repair for India.

Numbers come from two runs: the combined build of February 1958 and an older run without sprint features (1956 to 1991). GDP per head in 1970 and 1991, in percent of the USA: India 1.6 and 1.5, China 1.2 and 1.7. A job in an Indian mill adds about 10 a year to GDP, a peasant 0.2. So growth is the number of points built times what they build.

**Causes that hold up:**

| Cause | Evidence |
|---|---|
| China can't leave Traditionalism | `PRC` starts no economic law before 1988, in any save (A) |
| Landlords rule after land reform | 200,000 aristocrats held 48% of China's political strength in 1958 (B) |
| Money lies idle | India's surplus of 1969-70 was about 55M a year, its treasury grew by 4M: above the reserve limit the rest is lost (669555af2). China's investors held 32% of GDP in 1958 (D) |
| Builders lie idle, or build the wrong things | China used 870 of about 1,820 points in 1970, and its textile mills went from 66 to 70 in 1958-70. India spent a sixth of its construction on railways in 1950-58 (C, E) |
| A point costs a poor country about twice as much | on purpose (decision of 7 December 2026) |

Hiring, wages, infrastructure and schools do not hold them back. A "poor farming country" (`cwp_takeoff_farming`) has a GDP of 2M or more, over 40% peasants and a GDP per head under half the world average: 31 countries in 1958. Peasants alone are no test, because France had 66% and Japan 71%.

## A. The AI can leave Traditionalism

**Cause.** Every political strategy has a `max_progressiveness`: how far above the current law a new one may stand. Traditionalism stands at -50, agrarianism at 0, interventionism at 50, a command economy at 100. The steps are 50, 100 and 150.

- The People's Republic had the hardline communist agenda (limit 30) in 1950 and 1958 and the security agenda (25) in 1956, 1970 and 1980. Every way out was closed, although the laws' own weights (10,000) make it the AI's first aim. Mao, a Maoist, led it all along. In 1962 it had the conservative agenda (50), which wants a 30% chance of success; its two ruling groups had about a quarter of the clout.
- In the old run it had the liberal agenda (100) in 1991 and had been enacting interventionism since April 1988.
- Of 249 enactments under way in seven saves, 239 were within the limit of the strategy the country had at the save. Strategies change during an enactment, which can explain the other ten.
- A command economy was out of reach from Traditionalism for every agenda except the egalitarian one (1,000).

**Rule.** `cwp_ai_reform_reach` is the `min` of `max_progressiveness` in every political strategy, at peace, under Traditionalism, while a governing interest group prefers a way out: 100, but 50 (an agrarian economy and no more) while a governing group also prefers another franchise or form of government, and 150 in a council republic whose leader stands for a planned economy. In such a country `law_command_economy` weighs 22,000 against 11,000 for the other two, so most go straight to the plan and some take the mixed road. No law is enacted by script; an enactment can stall or fail.

- **It reaches other laws too.** `max_progressiveness` knows no law group, so in these years laws of every group are within the same step. The 50 keeps suffrage and new regimes out of an authoritarian government's reach where a governing group wants them. Under a leader who wants the plan, and for groups of laws such as schools or labor rights, only the weights (11,000 to 22,000 for the ways out) put the economic law first. Governments with a liberal agenda had a limit of 100 before.
- **Not opened:** governments of landowners, who like Traditionalism. India in 1958 (landowners 66% of the clout, in government) stays until its politics change.
- **Relation to `fix/prc-party-state`** (secret police at the start) and `fix/prc-party-state-cpg` (the apparatus joins the government): no shared files or effects. Neither could work alone, because the limit stopped the plan whoever governed. Test this first; those two may no longer be needed.
- A mixed-economy communist country still can't move on to the plan (a step of 50 against 30). Left alone, so that countries which left the plan do not flip back.
- **Pass:** `PRC` off Traditionalism by 1960 in at least two of three runs that it survives, with a command economy in most, not all. No more than two extra civil wars by 1970 among the countries of 1946 with Traditionalism. Among those with an authoritarian agenda, no more changes to a wider franchise or a republic while still under Traditionalism than in the baseline (one more at most).
- **Launch check:** no error lines on `min` in `max_progressiveness` or on `cwp_ai_may_leave_traditionalism` or `cwp_ai_government_wants_other_regime`.

## B. Land reform breaks the landlords

Peasant Proprietorship and Homesteading: aristocrats' political strength -50%. China's landowners fall from 41% of the clout to about 27%, everyone else gains. For a player: the landowners' anger now, easier laws later. No rich country had either law in 1958 or 1970 (Luxembourg in 1970: landowners at 1%); in Eastern Europe they held 1-7%, in Romania 17% (1958).

- **Pass:** landowners under 30% of the clout in China in 1958. **Watch:** Ethiopia, Afghanistan and Cambodia, where landowners govern under this law.

## C. No railways without traffic

In a state with over twice the infrastructure it uses, a poor farming country's AI ranks a railway at 100 instead of 2,000 and an airport at 25 instead of 500. India used 22% of its infrastructure in 1958, China 28%; China built 200 airports by 1991. Overlaps with `fix/airport-economics` only in the file, not in the lines.

- **Pass:** railways under 8% of India's points in 1950-60; no state of India short of infrastructure in 1970.

## D. Savings buy builders

`cwp_takeoff_savings_idle`, monthly, AI: investors hold a tenth of a year's GDP and all builders together could not spend it within a year; debt under 0.4 of the limit (above that the AI pauses construction); none idle; no sector under way; the state can afford it (below). Then one construction sector.

- **Who pays:** the treasury buys the goods for all builders, and the pool pays back the investors' share only: 25% under Traditionalism, 50% under Interventionism or Agrarianism, 75% under Laissez-Faire. In the saves the transfer is 25% of construction spending in India (1958) and 39% in China (1958). Spending China's pool of 32.7M in a year would take 279 points, about 628,000 a week, on an income of 1.1M. The state would pay most of it.
- **So two limits:** `cwp_ai_state_affordable` (no default, no borrowing with a quarter of the credit limit in debt), and no further sector once builders cost a third of `fixed_income` (2,250 a point, the 10 free points left out). China in 1958 spent about 18% and may roughly double its builders.
- **In the saves** it applies to China in 1958, the Philippines in 1950, Bolivia in 1962 and 1980, Vietnam and Ethiopia in 1970, and Taiwan in 1991. China in 1962 already spends 65% of its fixed income on builders and gets none. Taiwan in 1970-80 stays stuck: its debt is over 50% of the limit.

- **Pass:** no country defaults within two years of a sector from this rule. China's pool in percent of GDP is lower in 1965 than in 1958 if it has left Traditionalism for a market economy (a command economy seizes the pool). Under Traditionalism only a quarter of the builders work for investors, so the pool falls slowly or not at all.

## E. Development planning

The planned economies had a planner, the poor market economies had none. Now a poor farming country with **interventionism or an agrarian economy** and an **Economic Administration** gets a planning commission.

- Each month it orders government plants: tools, iron or wood first while they sell more than 25% above base, then twelve goods in turn (cotton, tea, tobacco, coffee, sugar, clothes, groceries, tools, furniture, paper, glass, wood). A good more than 10% under base is skipped, export crops 30%.
- **How much:** 20% of the construction, and 10% more for each level of the institution; all of it while builders stand idle and no loans are taken. India in 1970 (level 1): about 385 points a month, one or two plants. At least one order.
- **It waits** in default, from a quarter of the credit limit in debt, short of bureaucracy, or with a year of work queued.
- **Why light industry and crops:** India in 1970 got 50 jobs from a point of plantations and 22 from light industry, against 1.4 from steel and 1.8 from railways, and 220-660 of value added against 46-93 for steel and coal.
- **AI:** always, unless an elite keeps the treasury for itself (`cwp_ai_motive_patrimonial`). **Player:** `je_cwp_development_planning` lists the conditions and has one button. The price is the money, the places in the queue and the bureaucracy of a higher level.
- It goes when the country passes half the world's average, as South Korea did in 1970.
- **Pass:** plants, farms and mines at least half of India's new points in 1960-70; India's and China's GDP per head in 1991 at a median of 2.5-5% of the USA, with a spread; not all of India, China, Pakistan, Indonesia, Korea and Taiwan taking off, and not none; living standards in India at most 3 below the baseline; tea and tobacco above -50% of base; the USA, Britain, France and Germany within 3%.
- **Launch checks:** play Indonesia, open the entry, press the button: one or more plants join the government queue within a month and none after it is switched off. Screenshot the entry and the button's tooltip (the percentage in the second line). As China in 1946 the inactive entry lists the conditions.
- **Performance:** at most 15 passes over the goods a month for each of about 25 countries, in place of none.

## Expected

By the two designs' models (judgment, not measurement) with A to E: India 2.1-2.4% of the USA in 1970 and 3-4.5% in 1991, China 1.4-1.5% and 3%. India depends on leaving Traditionalism, which it did in 1949 in one run and not by 1958 in the other. The repair does not reach the purchasing-power levels of historical tables; the game's prices for peasant crops are a third of base.

## Left out

- Starting an enactment by script once a year (design 2): not needed once the limit is lifted.
- A higher debt line for pausing construction, `CONSTRUCTION_DEBT_PAUSE` (design 1): a global define. Taiwan needs a repair of its own.
- A cheap labor-intensive building method (design 2): it makes poor countries build cheaper, against the decision of 7 December.
- `start_privately_funded_building_construction` (design 1): documented, but unused in the game and the mod.

## F. Labor mobilization (optional, a commit of its own)

**Needs the lead's yes:** it softens the decision of 7 December 2026 that poor countries build dearer. It is tied to effort and stays below the rich countries' advantage. Nothing else depends on it.

Once a year a poor farming country at peace and out of default gets +10% construction from the same materials for each of: owner or collective farming with Land Reform at level 2; literacy of 40%; Administration at level 3 with no bureaucracy shortage. Players and AI alike (`cwp_takeoff_labor`).

- With all three an Indian point of 1970 costs about 1,470 instead of 1,907, a Chinese one 1,890 instead of 2,460; an American one 1,031.
- In the saves India meets one in 1958 (Administration), none in 1970 and two in 1991; China none in 1958, two in 1970, three in 1991; South Korea (`STK`) two in 1970, because it has neither law.
- **Pass:** countries with two or three conditions grow at least a point a year faster than those with none.
- **Launch check:** the modifier "Labor Mobilization" appears in January with the right multiple, and its text fits the tooltip. The construction sector then shows more points for the same goods.
