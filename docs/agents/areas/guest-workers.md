# Area notes: guest workers and remittances (`cwp_gw_`)

Built 24 December 2026 (sprint 2, task 15 piece c). **Untested in game.** Conditions only: no dates, and no tags except the 1946 start treaty and the Israel/Palestine hold.

| File | Holds |
|---|---|
| `common/treaty_articles/cwp_gw_labor_recruitment.txt` | the article Labor Recruitment (source = the host that recruits, target = the sender) |
| `common/scripted_effects/cwp_gw_effects.txt` | variable contract (header), quarterly loop, moves, remittances, the recruitment stop |
| `common/scripted_triggers/cwp_gw_triggers.txt`, `common/script_values/cwp_gw_values.txt` | conditions, thresholds and formulas |
| `common/on_actions/cwp_gw_on_actions.txt` | one chain on `on_monthly_pulse`, which works every third month |
| `common/static_modifiers/cwp_gw_modifiers.txt` | six modifiers |
| `common/history/treaties/cwp_gw_labor_recruitment.txt` | USA recruits in Mexico on 1946.1.1 (Farm Labor Agreement of 1942, the Bracero Program) |
| `events/cwp_gw/cwp_gw_events.txt` | `.1` the recruitment stop (host), `.2` less money from abroad (sender), debug `.90`-`.94` |

## Rules

**Who may sign.** Neither side has Closed Borders, no war between them, the host's `average_sol` is at least 3 points higher. Closing a border or a war breaks the treaty. No pair with ISR or PAL while `global_var:cwp_mig_exc_palestine` is not 1. The AI host accepts (+35) only while short of hands: unemployment below 4% and open jobs of at least 0.5% of its population (-10 with Migration Controls); otherwise -35. That stays above vanilla's withdrawal threshold of -50, so an AI host does not leave the treaty before a slump makes its government decide. The AI sender: +25, +20 at 5% unemployment, -60 when it is short of hands itself.

**Sponsorship** (`cwp_gw_sponsorship`): permits tied to the employer and no path to settlement. An ethnostate, or Subjecthood or Racial Segregation without Universal Suffrage. In 1946 this covers the Gulf monarchies and other states and colonies with Subjecthood, and South Africa (Racial Segregation with Census Voting), all intended. It does not cover the USA: segregated, but with Universal Suffrage and a path to citizenship. The article's text names the laws.

**Flow every three months, per agreement.** Seldom and in larger groups, because each move can leave a new pop. Recruits are the smallest of: 0.15% of the sender's population; 0.3% of the host's (sponsorship 1.5%); 15% of the host's open jobs; the room under the host cap (guests 15% of the host's population, sponsorship 60%); the room under 15% of the sender's population in one host. Returns are 6% of the counted guests (sponsorship 9%). Both are netted, so people move one way a quarter, and net moves under 50 are skipped (Kuwait, 141,500 people, takes at most 2,120 a quarter). The recruits come from one random state of the sender: its primary cultures, peasants or lower-strata people without a job, at most 15% of them, by a ladder of literal shares from 15% to 0.01%, rounded down (`population_ratio` with a script value is undocumented). Returns use a ladder from 50% to 0.01% rounded to the nearest rung (rungs about 1.4 apart, threshold 0.85 of a rung), so on average they run at the stated rate. They arrive in the host's state with the most open jobs; once four states of the host have taken guests (`cwp_gw_hub`, until the host closes its list), only those four count while one of them has 1,000 open jobs, and never more than eight states take guests, so that small peoples do not spread over every state of the host and add pops. Of each group at least 50 people move or none: every rung has its own smallest group (`MIN` = 50 / share), and only the people who moved are counted. If a return falls short of 70% of its number (groups too small for the share, or more than half of the community due), up to five whole groups of 50 or more go as well. Each sender in turn sees the jobs and the room that the ones before it left. Returns read only the pops of the states in `cwp_gw_hub`. States with a `cwp_mig` flow (expulsion, exchange) neither send, receive nor take back anybody. States that war refugees leave or reach (`cwp_rf_busy`, set by the war refugee system, `cwp_rf_effects.txt`) neither send recruits nor send guests home nor take them back, so the two systems never move the same people. Recruits can still arrive in a state that shelters refugees. If that leaves no state, nobody moves that quarter and the count stays. Without the refugee piece the variable is only read; the game may log it as used but never set.

**Why an own loop, not `cwp_mig_flow_start`.** That system moves 1-27% of a group a month for a fixed number of months, ends flows by kind, has events about expulsion and shares a cap of 30 states. These flows are about a hundred times smaller, last as long as a treaty and run both ways.

**Why a counted stock.** The sender's cultures in the host include people who were there before. So the host keeps a variable map (`cwp_gw_stock_map`, key = the sender) of persons moved by this system less returns, and a variable list of senders (`cwp_gw_senders`) to loop over, because the loop rewrites the map. The count ignores births and what the engine's own migration does afterwards. If the community in its largest state is under 50 people, the count falls as if they had left. An ended agreement with fewer than 10,000 guests: they settle.

## Arithmetic

Per month, for reading; the script works with three times these rates every third month.

- Equilibrium per agreement = monthly recruits / return rate. A sender of 35 million: 17,500 / 0.02 = 875,000. The same sender to a Gulf state: 17,500 / 0.03 = 583,000 if the host cap allows.
- Kuwait: 708 a month from a state with 2 million recruitable people is a share of 0.00106 a quarter, so rung 0.001: 667 a month, equilibrium 22,000 under one agreement.
- West Germany (55 million; at most 55,000 a month under each agreement): Italy 47m, Spain 30m, Turkey 30m, Yugoslavia 18m, Greece 8m, Portugal 9m = 142m x 0.0005 = 71,000 a month, equilibrium 3.6m people with families. Real: 2.6m workers and 3.97m foreign residents in 1973.
- Turnover: at equilibrium about 24% of the stock leaves in a year. West Germany: 14m came and 11m left between the late 1950s and 1973.
- USA and Mexico 1946: 23m x 0.0005 = 11,500 a month / 0.02 = 575,000 at most. The treaty is in force at the start because the Farm Labor Agreement of 1942 was; it is start data, not a rule.
- **Remittances** a year = guests x host GDP a head x 0.2. A sender with 2% of its people in a host eight times richer: 0.02 x 8 x 0.2 = 3.2% of GDP (Turkey 1974: 4.0%). 13% abroad, eight times richer: 21% (Jordan 1984: 24.9%).
- **Where the money goes.** 70% households, 15% investment pool, 15% treasury (command economy: 30% treasury). No effect pays households directly: `add_pop_wealth` sets wealth levels pop by pop, and `state_welfare_payments_add` charges the government. So the household part is `cwp_gw_remittances`, +1 lower-strata standard of living per 5% of GDP in quarter steps, at most +4. Check: 5% x 70% = 3.5% of GDP; the lower strata consume about 30% of GDP, so about 11% more consumption, near one wealth level. The 30% that is real money leaves the host's investment pool, and the sender receives only what the pool could pay (`cwp_gw_paid`), so no money is created there. A host without an investment pool sends only the household part. The garrison subsidy pays the same way (monthly `add_treasury`); its weekly expense line is not used because the government does not pay remittances.

## When the jobs run out

`cwp_gw.1` fires once when the host has guests of at least 1% of its people and 50,000, and either the country has been in a slump at three quarterly readings in a row (six months), or that many guests are left from ended agreements (the window then has its own text). A slump (`cwp_gw_in_slump`, tested each quarter, which counts as three months) is unemployment of 8% or more, or open jobs under 0.5% of the population and either unemployment of 4% or more or GDP more than 3% below its smoothed level (each quarter 27% of the way to the current GDP; a sudden fall of 6% counts for about six months, a steady fall once it passes about 3.2% a year). Vanilla doubles `state_unemployment_rate` in its one estimate because it reads "way off actual unemployment"; unemployment alone might never reach 8%. All recruiting stops while the decision runs.

| Option | What happens | Ending |
|---|---|---|
| Pay them to go home | 24 months, 12% a quarter leave (64%), sponsorship 30% (94% at most, because one state is emptied a quarter: less if the guests live in more than three states); 2% of revenue for 24 months; lower middle class +2, industrialists -2; relations -20 with every sender | `sent_home` |
| Families join (not under sponsorship) | 36 months, +3% a quarter (+43%); 2% of revenue for 36 months; unions and intelligentsia +1, lower middle class -3 for 60 months | `families_joined` |
| Decide nothing (default) | 36 months, 3% a quarter leave (31%); 5% of the lower strata turn radical | `stayed` |

Afterwards the count is cleared: those still there have settled and belong to the ordinary population. Under the last two the money home fades over the 36 months. Real: 1.0m fewer foreign *workers* but 0.9m more foreign *residents* in West Germany 1973-1989.

`cwp_gw.2` fires at a sender whose remittances were 5% of GDP or more and have halved: public works (5% of revenue, 24 months, construction +5%) or 5% of the lower strata turn radical.

Targets: `guest_workers` rows in `outcome-targets.tsv` (counted per decision).

## Sources

- bpb, *Historical and Current Development of Migration to and from Germany*: about 14m came, about 11m went back, 2.6m workers in 1973, 1.6m in 1989, foreign population 3.97m to 4.9m, agreements 1955-68.
- Baldwin-Edwards 2011 (LSE Kuwait Programme), table 2: foreign workers in the Gulf states 4.4m in 1985 (69.8%), 7.1m in 1999 (64%), 11.1m in 2008 (67%); two-year contracts, sponsor system.
- World Bank series on FRED: remittances Turkey 4.0% of GDP in 1974, Jordan 24.9% in 1984.
- Not checked against a source: 280,000 foreign workers in West Germany in 1960; the peaks of Yugoslavia, Egypt and Pakistan; the GDP ratios and population figures in the arithmetic (rounded estimates).

## What a launch must check

1. `error.log` clean; the article is in the treaty panel and the lens tab, its text fits, its icon shows (vanilla's trade agreement icon, reused).
2. `event cwp_gw.91 BEL`, up to three months later `event cwp_gw.90 BEL`: guests above 0; the variable map keeps numbers and survives remove-then-add; the moved people arrive.
3. `event cwp_gw.92 BEL`: the decision after a slump; `event cwp_gw.94 BEL`: the text for ended agreements; the number format. `event cwp_gw.93 ITA`: the second event. A real slump: no console shortcut.
4. The USA-Mexico treaty exists on 1 January 1946 and is not broken (standard-of-living gap, borders).
5. Slumps: observer runs should show some, but not in most host years. Tune `cwp_gw_in_slump`.
6. The active treaty's text shows the host's guests (`MakeScope.ScriptValue` on `SOURCE_COUNTRY`). `available_jobs` read as a value and as `order_by`; `add_investment_pool` with a negative value.
7. Observer run to 1980: number of agreements, West Germany's guests, Gulf stocks, remittance shares, AI influence spent (10 per article).

The number of guests is in the text of the treaty in force, summed over the host's agreements. Cost: only countries flagged `cwp_gw_host` are processed, every third month; the article sets the flag, and one search of all countries a year (and in the first month) backs it up.

Known limits: three months of money home are asked from the host's investment pool on one day, so a host with a nearly empty pool pays less than it would month by month; if the host loses every state that took guests, the count falls at the rate of returns; a sender that shares its primary culture with the host (Egypt and a Gulf state, perhaps) may get back local people of that culture instead of the guests; the numbers stay right.
