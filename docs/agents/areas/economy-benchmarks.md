# Economy benchmarks: what a median observer run should look like

Goal (Jack, 2026-11-17): the median AI observer run should track the real Cold War economically. Great powers do not collapse into bankruptcy, the USA and the USSR stay competitive, and the USA ends up the preeminent economy. This file sets the ranges a run is judged against. The tool that measures runs is `tools/econ_bench/` (see "The tool" below). The ranges themselves live in `tools/econ_bench/benchmarks.py`, so change both together.

Balance through mechanics only: production methods, building costs and throughput, pop needs, taxes, technology pace, AI weights. Never a scripted "it is 1960, so Japan gets a growth modifier" (core rule in `AGENTS.md`).

## How to read the numbers

Game money is not dollars and the game's prices drift, so every benchmark is a **ratio**:

- GDP and GDP per capita **relative to the USA** in the same year and run.
- The USA's **share of world GDP**, taken as the sum of every country in the game.
- GDP as a **multiple of its 1950 value**, a rough check on pace (game prices move, so this is soft).
- **Military spending as a share of GDP.** The game side counts only military buildings' goods and wages, which leaves out part of a real defence budget, so expect the game to sit low.

Ranges are deliberately wide. Real-world estimates disagree, and a run inside the range is fine. What matters is the median run landing inside and the spread between runs not being wild.

## The benchmarks

GDP relative to the USA (USA = 1.00):

| | 1950 | 1960 | 1970 | 1980 | 1990 |
|---|---|---|---|---|---|
| USSR | 0.30 to 0.45 | 0.35 to 0.50 | 0.38 to 0.55 | 0.35 to 0.55 | 0.28 to 0.50 |
| UK | 0.20 to 0.28 | 0.18 to 0.25 | 0.16 to 0.22 | 0.15 to 0.20 | 0.14 to 0.19 |
| France | 0.13 to 0.18 | 0.15 to 0.20 | 0.17 to 0.22 | 0.16 to 0.21 | 0.15 to 0.20 |
| West Germany | 0.12 to 0.18 | 0.23 to 0.30 | 0.24 to 0.31 | 0.23 to 0.29 | 0.18 to 0.24 |
| Japan | 0.09 to 0.13 | 0.15 to 0.22 | 0.28 to 0.38 | 0.33 to 0.42 | 0.34 to 0.44 |
| China | 0.13 to 0.20 | 0.15 to 0.24 | 0.15 to 0.24 | 0.20 to 0.30 | 0.28 to 0.42 |
| India | 0.12 to 0.18 | 0.12 to 0.17 | 0.12 to 0.16 | 0.13 to 0.17 | 0.15 to 0.21 |
| Italy | 0.09 to 0.13 | 0.12 to 0.16 | 0.14 to 0.19 | 0.15 to 0.19 | 0.14 to 0.18 |

GDP per capita relative to the USA:

| | 1950 | 1960 | 1970 | 1980 | 1990 |
|---|---|---|---|---|---|
| USSR | 0.25 to 0.38 | 0.28 to 0.42 | 0.30 to 0.45 | 0.28 to 0.45 | 0.25 to 0.40 |
| UK | 0.65 to 0.80 | 0.65 to 0.80 | 0.64 to 0.78 | 0.64 to 0.76 | 0.64 to 0.78 |
| France | 0.48 to 0.62 | 0.58 to 0.72 | 0.70 to 0.84 | 0.72 to 0.84 | 0.70 to 0.82 |
| West Germany | 0.38 to 0.52 | 0.60 to 0.76 | 0.70 to 0.84 | 0.74 to 0.86 | 0.74 to 0.88 |
| Japan | 0.16 to 0.24 | 0.28 to 0.40 | 0.58 to 0.72 | 0.66 to 0.78 | 0.72 to 0.85 |
| China | 0.03 to 0.07 | 0.04 to 0.08 | 0.04 to 0.07 | 0.04 to 0.08 | 0.06 to 0.10 |
| India | 0.05 to 0.08 | 0.04 to 0.07 | 0.04 to 0.06 | 0.04 to 0.06 | 0.04 to 0.07 |

USA share of world GDP: about a quarter to 30% in 1950, easing to roughly a fifth by 1980 to 1990.

Growth since 1950 (multiple of the 1950 GDP): USA about 2x by 1970 and 4x by 1990; USSR about 2.6x and 4x; West Germany about 4x and 5.5x; Japan about 6x by 1970 and 14x by 1990.

Military spending as a share of GDP:

| | 1950s | 1960s | 1970s | 1980s |
|---|---|---|---|---|
| USA | 5% in 1950, about 10 to 14% during Korea | 8 to 10% | 5 to 8% | 5 to 6% |
| USSR | very uncertain; roughly 10 to 20% throughout | | | |
| UK | 6 to 10% | 5 to 7% | 4 to 6% | 4 to 5% |
| France | 5 to 8% | 5 to 7% | 3 to 4.5% | 3 to 4% |
| West Germany | rearms from 1955 | 3 to 5% | 3 to 4% | 2.5 to 3.5% |
| Japan | about 1% throughout | | | |

Qualitative checks, every sampled year:

- The USA is the largest economy in every run.
- The USSR is in the top three until 1990.
- No great power is in default. Bankruptcies of small or war-torn countries in the late 1940s are fine.
- Debt stays well under the credit limit for the great powers.

## Shape of the history the ranges encode

- **1950:** the USA produces about a quarter of world output and has three times the Soviet economy. Western Europe and Japan are recovering. Britain is the second western economy.
- **1950s to early 1970s:** the golden age. West Germany, Japan, France and Italy grow two to three times as fast as the USA and close much of the per capita gap. The USSR grows fast too, with heavy industry and a large military burden.
- **1970s to 1980s:** oil shocks and slower growth everywhere. Japan becomes the second economy of the West, and in some estimates passes the USSR by the late 1980s. Soviet growth slows to near stagnation.
- **1980s:** China's growth begins after 1978. India grows slowly until the 1980s.

## Geopolitics

Jack, 2026-11-17: the median observer run should also be recognisably our history in geopolitics, not only in GDP. The checks are in `tools/econ_bench/geo_benchmarks.py`. Each is a state of the world that held in a window of years. The report gives the share of sampled years in which a run matched it, and names the thread that owns a gap. These are targets for mechanics to make likely. They are never dates to script.

| Milestone | Held historically | Owner |
|---|---|---|
| A western bloc led by the USA, an eastern bloc led by the USSR | 1947 (Truman Doctrine, Cominform) to 1990 | events-logic, intl-orgs |
| The USSR communist, the USA a pluralist democracy, no direct USA-USSR war | throughout | politics, military |
| Two German states; the FRG sovereign from 1955 and democratic from 1949; the GDR communist | 1949 to 1990 | germany |
| Two Korean states | 1948 to today | korea |
| Communist government on the Chinese mainland, the ROC on Taiwan | from 1949 | china |
| India independent (dominion 1947, republic 1950), Pakistan exists | from 1947 | decolonization, history |
| Indonesia independent | from 1949 | decolonization |
| A communist North Vietnam | from 1954 | decolonization |
| Japan a pluralist democracy | from 1947 | politics, history |
| Poland, Czechoslovakia, Hungary communist | 1948-49 to 1989 | politics (sovietization) |
| Nuclear powers: USA 1945, USSR 1949, UK 1952, France 1960, China 1964 | | nuclear content (#818) |

Counts over time:

- **Sovereign states:** about 60 in 1946, 80 in 1955, 100 in 1960, 125 in 1970, 155 in 1980 and 160 in 1990. These are UN members plus the few non-members; the game counts every country that is not a subject.
- **Communist states:** about 13 in 1950 (the USSR, eastern Europe, Mongolia, China, North Korea), 14 to 15 through the 1960s, 20 to 25 around 1980 (Indochina, Ethiopia, Angola, Mozambique, Afghanistan, South Yemen and others), falling after 1989.
- **Nuclear powers:** 1 in 1946, 2 in 1950, 3 by 1953, 4 by 1960 and 5 by 1965.

How the tool reads it: regime comes from the government type (communist, pluralist, autocratic, occupied). A subject is any puppet, dominion, protectorate, colony or occupation pact. Nuclear status is any country variable named `*nuclear*` (`cwp_nuclear_power_var` from the nuclear content). Bloc membership comes from the bloc join and leave dates; the save does not say which bloc a member belongs to, only who leads each bloc.

## Subsistence and farm labour (P1-1)

See [subsistence.md](subsistence.md). Per entity and for the world:

- `subsistence_share` = subsisting / (subsisting + salaried + unemployed). Gate: world 69% (1946, CWP2) to <= 60% by
  1966 and <= 48% by 1990, falling every decade (`SUBSISTENCE_SHARE_MAX`).
- `farm_share` = (subsisting + employees of non-subsistence agriculture, ranching and plantation buildings) /
  workforce, against agriculture's share of **employment** (`FARM_SHARE`; Bairoch, ILO/FAO as compiled by planner A,
  not yet source-checked, so widened 20%). Output shares are lower (Japan 1950: ~48% of employment, ~24% of output).
  Gate: inside the band for >= 7 of the entities by 1970.
- `subsistence_ceiling_gap` = P - (W_low - 1) in wealth levels per country, from the save's pops: P = workforce-
  weighted wealth of the country's peasants in subsistence buildings, W_low = the same for its employed laborers and
  machinists in wage jobs, the whole market's when the country has fewer than 20k of them (the script's rule; the
  save has no strata, so Edo-hierarchy farmers are left out). > 0: peasants sit
  closer to the lowest wage than the rule allows. The controller's own `cwp_subs_w_low` / `cwp_subs_p` give
  `_script` (never a gate). Gate: max <= 1.0 over countries with >= 100k subsisting, from 1947, countries at the
  14-step famine guard left out (`SUBSISTENCE_CEILING_GAP_MAX`). Baseline without the ceiling (p0-parity, 1947.3,
  then measured per market): world +2.5, India +5.7, China (ROC) +2.3, PRC +4.6, Egypt +6.6, USSR +0.7, USA/Japan
  market -1.9, UK -5.0.
- `peasants_over_floor` = share of subsisting workers in countries more than 1 level over the target (not at the
  guard). Gate <= 5%. `subsisting_at_guard` = share at the famine guard (reported, no gate).
- `peasant_wealth`, `wage_pop_wealth`: the two sides of the gap, subsisting-weighted. Read peasant wealth together
  with the own-produce SoL (3 + the whole wealth levels the ceiling steps cost): the ceiling acts on wealth,
  radicalism follows SoL. Per country, `own_produce_sol` is that model value and `sol_over_wealth` the measured
  peasant SoL - wealth.
- Radical counter: `peasant_sol` (subsistence peasants' SoL from the pops' `previous_quality_of_life`,
  subsisting-weighted); for countries at >= 8 ceiling steps `subsisting_at_8_steps` (share of subsisting there),
  `peasant_sol_at_8_steps` and `radicals_share_at_8_steps` (population-weighted). Reported, no gate.
- The gates are checked in `aggregate.compare()` (`subsistence_gates`) and appear under "Off the historical range".
- Side effects for the A/B (judge's D4, review S4): population, radicals and loyalists, Rural Folk clout, peasant
  wealth; with the probe build also peasant starvation share, peasant SoL bands, SoL gap and migration pull.

## Funding (deposits)

See [deposits.md](deposits.md). `tools/econ_bench/funding.py` runs inside every extract and stores a `funding` block in each sample: one entry per market (labeled with the market owner's tag) and one for the world. `REPORT.md` has a "Funding" section, and `python3 -m tools.econ_bench funding <out dir | save.v3>` prints it for one save or run folder and exits 1 when a gate fails.

Metrics, per market and world, weekly:

- Urban-center deposits output, bank deposits input, and `supply_demand` (output / input).
- `price_ratio`: implied deposits price over base. It is sales / quantity over the urban centers whose only goods output is deposits (no transportation). The save stores no market price. `band`: floor (<= 0.26), cheap (<= 0.75), normal, dear (>= 1.25), very dear (>= 1.5), cap (>= 1.74); "no supply" for a market with a bank and no urban-center output.
- Urban-center and bank levels, `employed` (pops whose workplace is the building), `capacity` (levels x the jobs of the active production methods, read from `common/production_methods`) and `staffing` (employed / capacity; the save's own `staffing` field over levels when pops or methods cannot be read).
- Bank `profit_per_level` and `loss_share`: the share of bank levels in buildings with profit at or below 0.
- Transportation output of urban centers against every other building, per market, and by building type for the world.
- World only: the share of building sales from fixed-price goods (`fixed_price = yes` in `common/goods`), by good, as output x base price over all building sales; workers in urban centers by pop type (clergymen and clerks are the ones the change cuts); the median market's bank profit a level.

Gates, judged at each run's first sample (`GATES` in `funding.py`). They also appear under "Off the historical range" through `aggregate.compare()`.

| Gate | Target |
|---|---|
| World supply / demand | 0.9 to 1.1 |
| The 20 largest markets by GDP that have a bank | price / base strictly between 0.75 and 1.25 in every one; where no urban center sells only deposits, the price that supply / demand implies is used |
| Markets with a bank at the floor, at the cap, or with no supply | none |
| Urban-center staffing, world | at least 0.9 |
| Bank levels at a loss | under 15% |
| Fixed-price goods other than gold, share of building sales | under 1% |

A metric the save cannot give reads as none, and its gate is reported as not evaluated. A market with a bank whose urban centers all sell transportation has no price reading; it is listed and does not fail the gate. The field names the module relies on have not been checked against a real save yet; the `funding` output names where market membership and owners came from.

## Sources

- Angus Maddison, *Contours of the World Economy, 1-2030 AD* (2007) and the Maddison historical statistics: GDP and GDP per capita in 1990 international dollars, anchor years 1950, 1973 and 1989 (via the Wikipedia tables "List of regions by past GDP (PPP)" and "... per capita"). Values for 1955, 1960, 1970 and 1980 are interpolated from the same series and are less certain.
- Maddison Project Database 2020 (2011 international dollars) for the 1960 and 1973 per capita cross-check.
- CIA, *A Comparison of Soviet and US Gross National Products, 1960-83* (1984), and the GAO review of CIA Soviet GNP estimates (NSIAD-91-274, 1991). These put the USSR at roughly half the USA in the 1970s, higher than Maddison; the USSR ranges span both.
- UN membership by year (un.org), standard histories for the milestone dates.
- OMB Historical Tables (national defense outlays as a share of GDP) for the USA; SIPRI and the CIA's Soviet defence estimates for the others.

## The tool: `tools/econ_bench`

Standard-library Python, run from the mod root. Not part of the Workshop upload (`tools/` is `export-ignore`).

```bash
export CWP_AGENT=econ
python3 -m tools.econ_bench run --worktree ~/forge/worktrees/integration --runs 3 --end-year 1990 --when-idle
python3 -m tools.econ_bench ingest ~/forge/observer/<run>/saves   # reuse a cwp-observe run's saves
python3 -m tools.econ_bench report ~/forge/econ-runs/<date>-<sha>
python3 -m tools.econ_bench extract <save.v3>                      # one save as JSON
python3 -m tools.econ_bench summary <out dir> <findings.md>        # one page for the team: findings + headline charts, HTML and PNG
python3 -m tools.econ_bench arcgate <out dir | save.v3> [--limit 0.20] [--by 1947.1.1]   # steel-route gate; exit 1 when flagged
python3 -m tools.econ_bench labour <out dir | save.v3> [--tags USA,JAP,...]   # labour-density metrics
python3 -m tools.econ_bench funding <out dir | save.v3> [--markets 20]        # deposits: urban centers and banks; exit 1 when a gate fails
python3 -m tools.econ_bench construction <out dir | save.v3> [--tags RUS,PRC] [--focus-only]   # planner construction in command economies
```

- **Labour density (econ/labour-density, 4 Dec 2026).** `REPORT.md` and `labour` give jobs by sector and by
  factor-intensity class (L/M/K, `tools/labour_density/classes.tsv`), value added a 1,000 workers by class for the
  poor and rich halves (the ladder L < M < K should hold in both), the labor-intensive methods add-on's adoption by
  class and GDP-per-head quartile (the rule expects L adopted in the poor half and dropped in the top quartile, K
  below L everywhere), adoption and laborer wage per class for the major countries, and the turning point per class
  (K, then M, then L). Each building now also records `jobs`, `salary_staff` (salary_rate x staff; / jobs / 10,000 is
  a laborer's weekly wage) and `labour_addon_levels`. See `labour-density.md`.
  The add-on adoption checks (early flag, 1950 gate) are reported only and never fail a run: part 2 is
  player-only because the AI's production-method score has no throughput term and applies the employment-change
  penalty (decision of 5 Dec 2026).

- **Planner construction (econ/labour-density, 4 Dec 2026).** `REPORT.md` and `construction` give, per country and
  sample, the government (planner) queue's projects, levels and points a week, and total points a week, for RUS, PRC
  and every country under `law_command_economy`. It is the check for the planner-cap trade-off: does the converted
  cap shrink what the command economies' planners build? Points are the sum of active queue elements'
  `construction_speed` (the save has no points figure; an estimate). See `labour-density.md`, "Planner-cap trade-off
  check".

- **Steel-route gate (steel recipe, 3 Dec 2026).** Open hearth and electric arc share one steelworks base group at
  equal steel, so the AI picks the route by price (the arc wins below about 0.93x coal's electricity price; the
  1946 start has a local power glut). The real 1946 arc share was about 6%, 10% by 1960. `REPORT.md` and `arcgate`
  give the arc share of steelworks levels per country and world for every sample, and **flag** a world share above
  20% at the first sample on or after 1947.1.1 (samples are ordered by their parsed date, as in `aggregate.load_runs`,
  never by file name). "Arc" is read from the recipes: a steelworks base-group PM with no
  coal input. Steelworks PMs are extracted for every country (other buildings only for the big economies), so
  extracts made before this change give only a partial world. **Remedy when it fires:** raise the early arc's
  electricity input (`pm_early_electric_arc_furnaces`); each +1 a level is about -30 value added a level
  (`economy-ladders.md`, steelworks knob), then rerun the ladder checks.

- `run` takes the `cwp-vic` lock at normal priority (never `--priority`), starts a new game, types `observe`, runs at speed 5, and once per in-game year copies the newest autosave, extracts it and deletes the copy. It ends at the end year, on a crash, before the lock's two-hour hold limit, or **as soon as another thread queues for the game**, releasing the lock. `--when-idle` waits for a free, empty queue before each run. One game at a time.
- Output: `~/forge/econ-runs/<date>-<sha>/run-NNN/<date>.json`, then `REPORT.md`, `report.html` (SVG small multiples: median, p25 to p75 spread across runs, historical range) and `aggregate.json`.
- `REPORT.md` lists the points off the historical range, the building types behind each GDP miss (value added compared with the benchmark ratio times the USA's), money-losing producing buildings per great power, production methods in use for the USA and USSR's biggest buildings, and debt against the credit limit.
- Several build folders can be combined by symlinking their `run-*` folders into one directory and running `report` on it. Runs that stop at 1956 count only for the early years.
- Snap Firefox (the PNG) can only write under the home folder, so keep output in `~/forge/econ-runs`.
- Saves must be plain text (debug mode, which `cwp-vic launch` uses). Extraction takes a few seconds per save.
- A run that yields or hits the time limit stops early; the report counts how many runs reach each year (`n`), so short runs only weigh on the early years. Resuming a run from its last save is not built yet.

What the extractor reads from a save, per country: GDP (the game's own GDP series), population (strata totals), average standard of living, literacy, treasury, debt (`principal`), credit limit, default state and last bankruptcy date, weekly income and expenses, military buildings' goods and wages, and per building type: levels, sales, input costs, profit, with production methods for the big economies. Germany before the Federal Republic is the three western zones summed; China is the PRC and ROC summed.

Fiscal and state-capacity fields (2026-12 follow-up):

- `tax_take` sums weekly income slots 1-4 (income, poll, pop-paid slot 3 and dividends taxes). Slots 0, 5 and 6 are unidentified and reported as `unidentified_income` (slot 5 is large for overlord and colonial powers, probably subject or treaty payments). Slot 7 is **not** a tax: it is the investment-pool transfer that funds private construction (it matched the pool outflow in 60 of 60 countries), so it is reported separately as `investment_pool_transfer`. Figures computed with older code counted it as consumption tax and overstated taxes as a share of GDP, most for countries with a large pool (the USA).
- Authority comes from `ai.spending_variables`, keyed by the **plain** country id. Ids at or above 16777216 are real countries (split-off and dynamic ones); never mask them with `0xFFFFFF`. The extractor stores `authority`, `authority_balance` (free authority), and bureaucracy made and used; the capacity table shows them per country and year.
- `subsistence_share` is subsisting workforce over the workforce (employed, subsisting, unemployed), per country, per entity and for the world. The report compares it with a reference ceiling in `benchmarks.py` (`SUBSISTENCE_CEILING`): the agricultural share of employment, which bounds subsistence from above. Those values are approximate and unsourced line by line; verify before treating a miss as more than a pointer.
- Extracts made before this change have `tax_take` with slots 0, 5, 6 and 7 inside and no `investment_pool_transfer` or `unidentified_income`; the tool reports their taxes as n/a. Re-extract those saves (`extract` or `ingest`) for tax figures. `ingest` orders saves by the game date in the file name.
- `.v3.zst` saves are read directly (Python 3.14 `compression.zstd`), and `ingest` takes them.

## Long-term economy metrics (`longterm`, P0, 4 Dec 2026)

```bash
python3 -m tools.econ_bench longterm --run <run dir> [--run <run dir> ...] --control <run dir> [--out DIR] \
    [--mod-root DIR] [--years 1946-1991] [--full-years 1950,1953,1955,1960,...] [--jobs 2] [--no-markers]
```

Measures the five levers of the long-term economy program (JUDGED-2 section 2, in `~/forge/reports/econ-audit-2026-12-03/followup/long-term-economy/`) and writes `REPORT-longterm.md` (one section per lever, one pass/fail row per target, then the guards and a "Not measurable" footer) and `longterm.json`. A run dir is a `cwp-observe` run (it holds `saves/`) or a folder of `.v3[.zst]` saves; the report is the **median over the `--run` dirs** against the median of the `--control` dirs (a run and the control may be the same dir: every ratio is then 1.000, which is how the tool was checked against run 1). Code: `tools/econ_bench/longterm.py` (extraction, cache) and `longterm_report.py` (metrics, verdicts, report).

- **Two extraction tiers.** Every year's nearest-1-January save gets a light extract (about 15 s: population, GDP, SoL, workforce split, famine, institutions, bureaucracy, command-economy law, arable land, culture mix, weekly migration). The `--full-years` saves also get the building-level pass (about 90 s: automation rungs, sector jobs and value added, manufacturing output per worker, urban centres, administration jobs, government-owned levels, peasant and soldier transfers, pop-level SoL bands, qualification stock, unemployed soldiers). Mass-migration markers are scanned in **every** save. Extracts are cached in `<out>/cache/<run>/`; a rerun reads no saves. Needs Python 3.14 for `.zst` saves and about 1.5 GB a save (`--jobs 2`).
- **`--mod-root`** must be the checkout (or `git archive <sha> common`) that built the runs: PM rungs, tech eras and building groups are read from its `common/`. The default is the mod the tool sits in.
- **Sample years.** A year's sample is the save nearest 1 January (1950 = the 1949.11 save, 1991 = the last save of 1990), at most 300 days away.
- **Definitions** are in the report text under each section: land terms R and U/(U+A) and the modifier multipliers JUDGED-2 prescribes; subsistence share; peasant to non-peasant `employee_transfers` per million peasant workers; era >= 3 automation adoption (levels on a PM unlocked by an era >= 3 technology over the levels of buildings whose automation group has one); mean automation rung score (DATA-B 6.1); employment shares by sector; tertiary value-added share; manufacturing value added per worker; investment pool / GDP, inflow (`budget.investment`) and spend; bureaucracy used / produced; government-owned levels; administration jobs; command-economy defaults; foreign-culture shares; mass-migration episodes.
- **R7 soldier route.** The depeasantization section lists soldiers, unemployed soldiers (soldier pops with no workplace) and the last week's peasant-to-soldier and soldier-to-laborer transfers for RUS, PRC, IND and BRZ, and flags a country-year where unemployed soldiers exceed 2% of the workforce.
- **What the save cannot give:** birth and death rates (net growth by decade is the proxy), famine deaths of finished famines (each famine is counted at its largest reading, a lower bound), mass-migration size and date (an episode is a (state, culture, origin) marker counted at the first save that shows it; its size is the culture's population in the target state, an upper bound), the history of peasant promotion (only the last week's transfers exist), unstaffed share by region, and the script-only mobility modifier. See the report footer.
- **Reproduction check (run 1, `9fb6f038c`, treated as run and control; saves 1950, 1965, 1980):** matches `capitalist-growth/DATA.md`: US population 152.8 M (1965) and 161.7 M (1980; 162.1 M counted from the pops, the figure JUDGED-2 quotes), USSR subsistence share 68.9% / 42.7% / 5.6% (1946, 1965, 1980), PRC 32.2% and Brazil 0.1% (1980), US mean automation rung 0.43 (1965) to 0.44 (1975), US investment pool 3.24 x GDP (1980) with spend 16% of inflow, US tertiary value-added share 43 / 40 / 37% (1950 / 1955 / 1960), GBR mass-migration episodes 21. Differences: DATA-B's 1980.6 save reads the US rung at 0.44, the 1980.1 save at 0.42.
