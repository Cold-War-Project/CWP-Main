# Labour density: the factor-intensity rule

Area: jobs per level and value added per worker of every market building that makes goods or services, and the
"labor-intensive methods" rung (rung -1 of the automation groups). Source: the 3 Dec 2026 economy audit (problem 8, P1-14, P2-1, open question 2), the
judged merge of proposals A and B, approved by Jack exactly as written on 4 Dec 2026 (audit notes on Forge, outside the
repo: `followup/labour-density/labour-density-judged.md`). Branch `econ/labour-density`.

## The rule

Every in-scope building has a **factor-intensity class** and a **skill tier** (`tools/labour_density/classes.tsv`):

| class | jobs a level | VA a 1,000 workers a week, target (band x0.7-1.4) | buildings |
|---|---:|---|---|
| L | 10,000 | 150 (105-210) | textiles, food, furniture, tools, beverages, electronic components, consumer electronics, services, hotels; resource-bound: logging, fishing |
| M | 5,000 (vanilla) | 300 (210-420) | motor, automobiles, shipyards, tanks, aircraft (S2), computers (S2), small arms, munitions, explosives, glass, paper |
| K | 2,500 | 600 (420-840) | steel, chemicals (S2), refineries, aluminium, cement, synthetics, plastics (S2), pharmaceuticals (S2, academics), fabs (S2), combustion, nuclear, solar, wind; resource-bound: hydro |

1. **Free-standing buildings** get the class headcount: every PM of the building has its `building_employment_*_add` x r,
   r = class headcount / default headcount (each group's first PM). Their goods on every PM are x f, f = r x v'/v, where
   v is the 1946 VA a 1,000 workers (levels-weighted over the history blocks, their PMs, automation off) and v' is v
   moved to the nearest band edge (unchanged inside the band). Each 1946 history block's levels are / f, so output per
   country is conserved and VA a worker lands in band.
2. **Resource-bound buildings** keep their level size; only their headcount moves into band (steps of 500): hydro
   3,000 -> 3,500. Logging and fishing are in band at 10,000. Farms, ranches, plantations, mines, oil and gas are not in
   the table (see "Not in scope").
3. **Calibrated rows keep their productivity per worker**: steelworks (64 steel a 1,000 jobs, US 1946,
   `economy-ladders.md`) goes 1,000 -> 2,500 jobs with its recipe x2.5 and history / 2.5. Its VA a worker (about 1,550)
   stays above the K band by that rule.
4. **Buildings tied by a shared goods PM take one f** (the propulsion PMs of automobiles and shipyards: both 0.55).
5. **Skill tier** sets the first base PM's profession mix at its headcount: S0 laborers 90% and the rest the PM's own
   other types in proportion; S1 laborers 65%, machinists 30%, engineers 5%; S2 35/50/15; S2a as S2 with academics for
   engineers. Later method rungs keep their own mix (they shift the mix at constant headcount); automation rungs cut
   headcount. Services and hotels keep their shopkeeper and clerk mix (tier `-`).
6. **Wage channel** (part 2, below): each in-scope industry building (and logging, fishing) has its class's
   `pm_labour_intensive_<l|m|k>` as rung -1: the first PM of its automation group, or one of the two PMs of its
   `pmg_staffing_<building>` group where it has no automation group.
7. **Construction tier by class** (L medium, M high, K very_high) is a later, separate step (Jack's decision 7).

Numbers per building (r, f, VA before and after) are in `python3 -m tools.labour_density plan`.

| building | jobs | f | | building | jobs | f |
|---|---|---:|---|---|---|---:|
| food, furniture | 5,000 -> 10,000 | 2 | | motor | 10,000 -> 5,000 | 0.72 |
| tools | 5,000 -> 10,000 | 2.25 | | automobiles, shipyards | 10,000 -> 5,000 | 0.55 |
| beverages | 10,000 | 1.91 | | aircraft | 10,000 -> 5,000 | 1.42 |
| electronic components | 5,000 -> 10,000 | 1.68 | | munitions | 5,500 -> 5,000 | 1.47 |
| consumer electronics | 10,000 | 0.4 | | steel, aluminium, chemicals | 1,000 -> 2,500 | 2.5 |
| textiles, services, hotels | 10,000 | 1 | | refineries | 1,000 -> 2,500 | 5.18 |
| glass, paper | 5,000 | 1 | | cement | 1,000 -> 2,500 | 1.07 |
| explosives / small arms | 5,000 | 1.12 / 1.15 | | combustion | 5,000 -> 2,500 | 0.57 |
| computers / tanks | 10,000 -> 5,000 | 0.46 / 0.5 | | synthetics / plastics / pharma | -> 2,500 | 5.25 / 0.81 / 0.53 |

## The tool: `tools/labour_density`

```
python3 -m tools.labour_density calibrate SAVE [SAVE ...] --rev REV [--report OUT.md]   # step 0(a)
python3 -m tools.labour_density plan [--base REF]
python3 -m tools.labour_density apply --base REF [--write] [--report OUT.md]           # part 1
python3 -m tools.labour_density addon --w0 W0 [--write]                                 # part 2
python3 -m tools.labour_density check [--base REF] [--report OUT.md]                    # static checks
python3 -m tools.labour_density planner [--write]                                       # AI planner caps in output units
```

The BAND check also exempts `ROUNDING_EXEMPT` buildings (cement plants, whose kilns were rounded to the PM number grid, `areas/pm-number-rounding.md`) the way it exempts calibrated rows; they are reported, not failed.

- `apply` reads every PM, group, building and history file **at `--base`** (git archive) and writes the tree, so it is
  rerunnable: `--base` is the commit before the rule's generated output. It rewrites PMs (jobs x r, goods x f, the
  skill mix; a `# labour density:` note on each PM) and the history through `tools/start_history` (parse/emit):
  - per owner and building the total is max(1, round(levels / f)) (output conserved), spread by largest remainder:
    each block gets floor(levels / f) and the levels left go to the largest fractional parts; a block left at 0 is
    removed (275 blocks) unless it holds a company entry; a country never loses an industry it had (at least 1 level);
  - locked blocks (`locks.tsv`) are carried on their own at max(1, round(levels / f)), the output-preserving recipe carry
    that start-situation.md's locks carve-out allows (105 blocks; a 1-level locked block stays 1, so its output is x f:
    the lock owners, the China, Indonesia and Manchuria threads, should be told);
  - company entries get max(1, round(levels / f)) (Standard Oil, Anglo-Persian, PEMEX, Nederlandse Petroleum 5 -> 1;
    GM, GAZ, Renault, Fiat 5 -> 9; Unilever 5 -> 3; US Steel 5 -> 3; Magnitogorsk 5 -> 2; Tata 5 -> 1), then the
    company floor below; `companies.tsv` follows the grants;
  - **company floor on RAW levels** (companies thread's correction, 4 Dec: a console probe shows the engine enforces
    `COMPANY_MINIMUM_LEVELS_PER_HQ = 5` on raw levels and silently never creates a start firm with fewer). The same
    mechanism as the companies rule (`tools/start_history/companies.py` `company_floor`, branch
    `fix/companies-start-claims`): a firm whose grants in its owner country total under 5 gets the difference on its
    entry in its HQ state, or else on its largest entry (the firm's block); a block short of its company grants is
    topped up by **moving** levels of the same building in from the owner's other states (largest spare first; a
    donor keeps one level and its own grants; locked and hand-formatted blocks neither give nor take), so national
    totals are unchanged. Levels are never created. A firm whose country has fewer than 5 raw levels of the
    building, or whose block cannot be topped up, is **dropped and logged**: its entry goes back to the block's other
    owners, its `companies.tsv` rows keep their claim (the companies tool drops a firm whose claim its country cannot
    meet), and `common/history/countries/zz_cwp_1946_start_companies.txt` is rewritten without it. On the
    steel-recipe base (9d4f81148): Standard Oil, Anglo-Persian, Nederlandse Petroleum, US Steel, Magnitogorsk and
    Unilever are raised to 5 inside their own blocks (0 levels moved: every block already held 5 or more); **PEMEX**
    (MEX 4 refinery levels in total) and **Tata** (HND 3 steel levels) are dropped. Block sizes, jobs and VA are
    unchanged by the floor (it only re-splits ownership here). The earlier levels x f measure is dropped.
  - the company founding thresholds (company types' `possible`, `ai_construction_targets`) and `cwp_company_scale`'s
    gate stay at 5 raw levels (companies thread).
  - `--write` also writes **`tools/labour_density/factors.tsv`** (generated, committed): one row per building in
    scope, `building`, `class`, `kind`, `f` (4 decimals), so the companies tool can count.
- Generated outputs are regenerated, never hand-merged. After merging a branch that changes PMs or history
  (e.g. `econ/steel-recipe`): take that branch's version of `common/production_methods` (keep
  `14_labour_intensity.txt`, the addon's output; the labour rung stays first in each automation group of
  `common/production_method_groups`, and `pm_no_automation` keeps `is_default = yes`), `common/history/buildings`, `tools/start_history/companies.tsv` and
  `common/history/countries/zz_cwp_1946_start_companies.txt`,
  commit that as the new base (last: the merge of steel-recipe c0f7cfbca after CWP2 c7d9a43ed, 54d0190f4), then
  `apply --base <it> --write` (the base must contain the deposits change, or the bank inputs and the urban center numbers revert: `deposits.md`), the automation rule v2 generator (`apply_rule.py`, economy audit notes; keep the 4
  oil-refinery rungs at apply's version, as `econ/steel-recipe` did) (`regen.sh` in the build notes runs `apply_rule.py` from `~/forge/notes/econ-audit/automation/gen/`, outside the repo: the committed PMs can only be regenerated with that out-of-tree generator, and each run rewrites its `rule_out.json`), `addon --w0 0.0179 --write` (commit), then
  `python3 -m tools.start_history companies --write` (commit), then `balance` (start-situation.md) with `--base`
  the companies commit (commit), and `check --base <the new base>`. The script level thresholds below use the f of
  this run: recheck them when an f changes.
- A dropped firm that held its block whole (the companies tool gives a firm the whole block when its claim equals
  the block, e.g. Tata's 5 Bihar steel levels on the steel-recipe base) leaves no owner to hand the levels back to:
  the block goes to the owner's usual owner form, the start_history cleanup rule (`owner_entries`): the form of the
  owner's other blocks of that building (building-owned in this state, or country-owned), else the owner's
  financial district in the state. Bihar steel goes back to the HND financial district, as before the companies tool.
- `check` runs the judged spec's static tests: class headcount on the default PMs, VA a worker in band (on the
  --base weights), the labour rung (first PM of the automation group and not its default, or a staffing group defaulting to
  `pm_standard_staffing`; t <= 0.5 lambda), world supply and building
  demand per good within +-2% of --base and jobs per country within +-5% (static model, `balance.Model`).

**Script level thresholds** on rescaled buildings were divided by f (same output), rounded, at least 1; a `level >= 1`
existence test is kept: shipyards 5 -> 9 (`06_vernacular_buttons.txt`, 3), food industry 3 -> 2 (same file), munitions
3 -> 2 (`zz_vanilla_scripted_buttons.txt`), oil refineries 3 -> 1 (`cwp_energy_crisis_buttons.txt`, 2, and its tooltip),
beverages 5 -> 3 (`cwp_regional_prestige_goods.txt`, 2), nuclear plants 3 -> 6 (`cwp_civil_nuclear_triggers.txt`). Not
rescaled: building-group tests (`bg_heavy_industry`, `bg_light_industry`: mixed f; `06_vernacular_buttons.txt`,
`06_economic_regeneration.txt`; also `common/ideologies/character_ideology_luddite.txt` (`bg_heavy_industry` level >= 5),
`zz_vanilla_scripted_effects.txt` (about lines 406-424) and `00_victoria_scripted_effects.txt` (about lines 842 and 858:
`bg_heavy_industry` and `bg_munitions_plants` level >= 5); the decree `bg_manufacturing count` tests count buildings, not levels, and are unaffected), the company types' `possible` and `ai_construction_targets` 5-level values and
`cwp_company_scale`'s 5-level gate (vanilla's company scale, companies thread).

**AI planner caps** (`cwp_ai_effects.txt`, the command-economy planner) are
converted to output units (coordinator, 4 Dec, judge F3). This reverses the earlier "not rescaled": each cap buys the
output it bought before the resize. No cap is
per building: the monthly cap (`cwp_plan_cap`, 2/12/30/60, doubled while construction is wasted) is shared by every
planned good, and the per-type cap (5/10/20/40 projects in progress) and the one level a good per pass are the same for
every building. Rule: the shared monthly cap keeps its numbers but counts a queued level of a building as its f (exact
output weighting by what was queued, not an average f over the list); the per-type cap and the levels a pass become
per-building arguments, old / f rounded half up, at least 1 (consumer electronics f 0.4: 13/25/50/100 and 3 a pass;
computers f 0.46: 11/22/43/87 and 2; oil refineries f 5.18: 1/2/4/8). Mines and f = 1 buildings keep 5/10/20/40.
The passes a month (1/2/4/8) are unchanged. The living-standards consumer-goods pass (`cwp_ai_plan_consumer_goods`,
CWP2 "Living standards", run once first while the treasury sits at 1.5x its reserve limit with a surplus, glut
tolerance 30%; with `cwp_ai_plan_queue_knob` on, from 1x the limit and over several passes up to half the cap, ai.md item 23) is capped the same way: it shares `cwp_plan_cap` and `cwp_plan_type_cap` with the main passes (it
redirects the month's output units, it does not add to them) and its calls take the same per-building arguments
(food and furniture f 2: counts 2, 3/5/10/20, 1 a pass; clothes f 1; consumer electronics as above; automobiles
f 0.55: counts 0.55, 9/18/36/73, 2 a pass). Furniture and automobiles are planned only there; both have f in
`factors.tsv`. `python3 -m tools.labour_density planner [--write]` generates the
arguments of the calls in `cwp_ai_plan_all_goods`, `cwp_ai_plan_consumer_goods` and `cwp_ai_plan_heavy_goods` from `factors.tsv` (rerunnable; without `--write` it exits 1 when
the file is stale; `apply --write` runs it). The cost-per-level question (a level's construction cost did not change)
stays open with the construction-tier step. Known effects (review): the monthly cap keeps total output, not each
good's share: a level of an f > 1 good uses f units, so in a cap-12 month the front of the list (food, steel, clothes,
coal, cement, iron, oil: 13.75 units) can use it all where 12 goods used to get a level each, and fewer levels a month
use fewer construction points (watch change 19's wasted construction in the next run). At least one level is always
allowed, so the last level can overshoot the cap by up to f (oil alone at cap 2: 5.18). With more than one level a
pass, the per-type count may not yet see a level queued earlier in the call (change 14's visibility question), so the
per-type cap can be passed by up to PASS - 1. A per-good output credit would fix the share; not done.

## Part 2: labor-intensive methods (the wage channel)

`addon --w0 W0` writes `common/production_methods/14_labour_intensity.txt` (`pm_labour_intensive_l/m/k`, one PM a
class, shared by every group of the class, and `pm_standard_staffing`), `common/production_method_groups/14_labour_intensity.txt`
(`pmg_staffing_<building>`) and `localization/english/cwp/production_methods/cwp_labour_intensity_l_english.yml`, and
edits the hand-written files (rerunnable): the class's PM is put first in each automation group of an in-scope
building (rung -1, ahead of `pm_no_automation`: the inverse of automation), and each in-scope building without an
automation group (semiconductor fabs, plastic refineries, combustion, solar, wind and nuclear plants, logging camps,
fishing wharves) gets a two-PM group `[labour rung, pm_standard_staffing]`. An automation group used by a building
outside its class is an error (none is today; split it per building, `pmg_automation_<family>_<building>`).
**Default:** the engine takes `is_default = yes` as a group's default and the first PM otherwise
(`common/production_methods/_production_methods.info`). `pm_no_automation` and `pm_standard_staffing` carry
`is_default = yes`, so history and new buildings still start without extra hands; the PM order is the order in the
panel (rung -1 first). The labour PM has no unlock, `ai_value = -100000000` and, in the staffing groups, `ai_selection =
most_profitable` (the automation groups have none, which is the same default). The PM is "Labor-Intensive Methods":
+lambda x class headcount laborers and `building_throughput_add` t, no goods, no tech or law gate. t = dN x w* / M with w* = mult x W0 and M the class's market margin
(goods_sales - goods_cost, what throughput multiplies) a fully staffed level at throughput 1, net of economy of scale
(`margins SAVE`; measured on the 1946.7.1 save of build dc2acf596, the post-rule economy). A building breaks even at
t x its own margin / dN. Until the 2026-12 recalibration M was the base-price 1,500; on the measured margins that
gave break-evens of 1.76 / 1.58 / 0.97 x W0, with K and M out of the intended order:

| class | lambda | extra laborers | w* | M | t | break-even | cap 0.5 lambda |
|---|---:|---:|---:|---:|---:|---:|---:|
| L | 0.5 | 5,000 | 2.0 x W0 = 0.0358 | 1,321 | 0.136 | 2.01 x W0 | 0.25 |
| M | 0.4 | 2,000 | 1.6 x W0 = 0.0286 | 1,487 | 0.039 | 1.62 x W0 | 0.20 |
| K | 0.3 | 750 | 1.25 x W0 = 0.0224 | 1,182 | 0.014 | 1.23 x W0 | 0.15 |

M omits throughput other than economy of scale (techs, laws), so the true break-evens sit a little lower. Margins
spread widely by building (probe: West Bengal textiles 807 net, Pennsylvania textiles 637, Pennsylvania steelworks
299, Bihar steelworks negative), so class exit order holds on average, not building by building.

**The AI does not see t.** The 1946.7 console probe (`ai_evaluate_production_method`, textiles and steelworks in West
Bengal, Bihar, Pennsylvania) fits score = (1,000 + estimated profit, deficits x 1.5, + 0.25 x produced base value) x
stickiness x employment factor in every row. The add-on's estimated profit is standard staffing's minus the extra
laborers' wages x the building's staffing (West Bengal: gap 1,244 = 130,000 x 0.00957; t 0.119 would have added about
3,000), and its produced value is unchanged. Vanilla's PRODUCTION_METHOD_EMPLOYMENT_CHANGE_FACTOR (2) divides a
labour-adding PM by 1 + 2 x the share of labour added (1 + 2 lambda at full class headcount: L x0.5, M x0.56, K
x0.63; more where levels run fewer jobs or labour is scarce), and a PM producing no more base value gets the 0.75
downgrade stickiness. So the add-on loses the AI comparison at any wage while standard staffing scores above zero; t
sets an adopted add-on's real profit only. Making it AI-adoptable needs a lever outside t (the employment-change
define, goods-based per-building add-ons, or dropping the AI-adoption gate): open decision. The rung carries
`ai_value = -100000000`. The earlier `ai_value = 1` (below the engine's default of about 1000, see ai.md F6) only covered the case where standard staffing scores above zero. In a loss-making building the score is negative, and the engine's multipliers (0.75 stickiness, 1/(1+2 lambda)) pull a negative score toward zero, so the rung beat standard: 21 buildings by 1946.2.1, and 73-89 for CWP2's old add-on by late 1946. A large negative base keeps the rung's final score at most about -1.4e7, far below standard (max weekly deficit at start about 137k, standard near -2.5e5). Unconfirmed in game: that a negative `ai_value` parses and stays additive. The next load check counts rung buildings at 1946.2.1; it should be 0 (21 before).

W0 = 0.0179 (salary_rate 179), measured (step 0(a), `calibrate`) on the 1946.10.1 save of build 30d24f7a2: the median
over the 69 below-median GDP-per-head countries of each country's staff-weighted laborer wage. A worker's weekly wage
is salary_rate / 10,000 x the pop type's wage weight (checked against the budget's construction wages). At 1946.10:
ω (wage bill / VA at base prices) L 0.15 poor / 0.29 rich, M 0.12 / 0.17, K 0.05 / 0.09; poor-country L VA a worker
0.157 against the highest poor-country laborer wage 0.043 (the ladder does not invert). Laborer wages at 1946.10:
USA 0.049, GBR 0.088, JAP 0.038, BRZ 0.032, HND 0.013, EGY 0.017.

Engine probe (step 0(b)): see "Status".

## econ_bench

The `labour` subcommand and its REPORT.md section (adoption by class and wage quartile, the early flag and the 1950
gate) were removed with the separate add-on group: the labour rung is rung -1 of the automation ladder, and
`tools/econ_bench/longterm.py` counts a level running it as rung 0 (not as automation adoption). Evidence for the
rung's use comes from the long-term runs' building PM counts (`production_methods` in a sample, keys
`pm_labour_intensive_<class>`).

## Planner-cap trade-off check (command economies)

The planner caps are converted to output units (see the AI section above), which shrinks how many levels the
planner may queue. For command economies (`law_command_economy`: USSR, PRC, other bloc states) that is the trade-off
to watch: the government queue is the planner's own construction (the budget pays it, `construction_goods`), so a
smaller cap should show as fewer queued projects and fewer points a week going to government projects, not
necessarily less total construction. `python3 -m tools.econ_bench construction <out dir | save>` and a REPORT.md
section (`tools/econ_bench/construction.py`) give, per country and sample (RUS and PRC always, every command economy
besides):

- gov projects (distinct state and building type in `government_queue`), gov levels (queued elements, each one level;
  in brackets how many are active), gov points a week (sum of `construction_speed` of the active government
  elements), total points a week (both queues), gov share and gov left (`construction_left` still to spend).

Read it as: with the cap change, compare RUS and PRC gov projects, levels and points a week against the control arm
at the same dates (1960, 1970, 1980); a fall in gov points that is not matched by a rise in total points is the
cost of the cap. Caveat: the save does not store construction points (capacity or used). "Points" is the snapshot
sum of active elements' speeds, the capital-growth audit's estimate (scratch-a, DATA-A.md section 3), so it only
counts what was being built when the save was written. Saves made before this change have no queue data; re-ingest
them (`ingest` re-extracts).

## Start effect (static model, history x recipes)

Against the pre-rule tree (steel-recipe c0f7cfbca's history and PMs, after the second `balance`): world jobs
351.3M -> 343.7M (-2.2%; in scope -4.0%: L +0.8M, M -7.5M, K -1.0M; the judge expected about +0.4%), value added
+0.38%. USA -3.8%, GBR -4.3%, RUS -2.5%,
JAP -1.4%, FRA -1.7%, ITA -3.0%; VA per major within +-0.1% (ROC +3.8%, PRC +4.1%: the presence minimum). Outside the
+-5% jobs check: AOZ -6.8% (motor and aircraft) and five small countries (NAM, SIL, ADE, OMA +5-7%, EOT +10.6%: the
presence minimum). World supply per good in +-2% except refined fuel +3.6%, pharmaceuticals +4.8%, liquor +4.5%,
aluminium +2.8%; building demand for oil +3.5%, sugar +4.7%, bauxite +4.0%, plastics +3.5% (the presence minimum and
locked blocks on lumpy high-f levels). Steel is +1.9% now that no floor lifts remain.

**Tolerance (coordinator, 4 Dec):** these are accepted as lumpiness: world goods within +-5% and the small-country job
swings, because `balance` reruns on the next regeneration.

**Balance rerun (4 Dec, on c0f7cfbca's base):** `balance --save <66fcad248's 1946.10.1 save> --save-rev 66fcad248
--clamp-rev f34652773 --base <companies commit> --write`, idempotent. Its clamp reads `--clamp-rev`'s history in the
tree's level units (levels / f from `factors.tsv`; without that, f34652773's pre-rule levels at the rescaled recipes
read as x f supply and the 0.5x clamp forced aluminium x2.08, chemicals x1.36, electronics x1.41 and tools x1.16
into gluts). Result: oil x1.04, ferroalloys x1.04, iron x1.01, bauxite x0.88 (clamp), aluminium x0.97,
chemicals and electronics x0.98, lead and tools x0.99; 30 blocks. Predicted world supply/demand of the scaled
goods 0.90-1.10 except bauxite 1.65 (clamp). The `check` against the pre-rule tree then fails on 16 rows: the 14
above minus aluminium, plus bauxite, ferroalloys and oil supply (balance's own world factors). Per major country, goods do leave +-5% where a country
holds a few levels of a high-f building (e.g. FRA aluminium -17%, liquor +27%; JAP plastics -19%; ITA ammunition
+47%); the list is in the build notes (`pass4/start-summary.md`, 187 rows; pass 2's is superseded).

## Not in scope

The construction sector (1,000, Jack 2 Dec), government, universities, military, monuments, HQs, trade centres,
infrastructure (P1-10), subsistence (P1-1), finance/media/telecom/skyscrapers (wait for the deposits change, P1-3; see `deposits.md`),
plantations (after P1-12), oil and gas (after P1-3), farms and ranches (agriculture threads; the add-on stays off
farms, where it would stack with collective-farm hoarding), mines (their own ladder; lead reads 121 and uranium 439 a
1,000 workers at default PMs, outside the M band: mining owner), biofuel (negative-VA recipe, fixed separately),
paper and explosives to K (Jack's decision 4: later).

## Status and open

- Construction cost per level is unchanged until the construction-tier step: a K level (steel x2.5 output) is
  cheaper per unit of output to build, an M level (motor, aircraft) dearer. Economies of scale count levels, so f > 1
  buildings get less of it per unit of output.
- `check`'s +-2% goods and +-5% jobs tests fail on the items listed above (accepted as lumpiness, see Start
  effect). `balance` was rerun on an existing 1946.10 save of a CWP2-era build (66fcad248), not a save of this
  branch: the next iteration needs a 1946.10 save of the branch.
- The engine probe (does the AI's PM score respond to wages?) is unanswered: r2's `ai_evaluate_production_method`
  returned "Invalid state" for every state region key (probably no played country: the command looks up a state).
  A combined load check and probe r3 (tag switch, state-id and building-id forms) is prepared in the build notes,
  not run. The probe has since run: the AI score has no throughput term, so part 2 is player-only and the part-2 checks are reported only.
- Start firms dropped by the raw company floor: PEMEX and Tata (their countries hold 4 and 3 raw levels after the
  rescale). Firms gated by `cwp_company_scale` at founding are not checked here (companies thread).
- **One t a class blurs the exit order** (review R2): a building's add-on breaks even at t x its own VA a level /
  extra laborers, and VA a level is not 1,500 everywhere: steelworks (3,870 a level, calibrated) breaks even near
  3.2 x W0, above the L buildings (food 2.3, tools 1.4, consumer electronics 2.8 x W0), cement 1.7, glass and paper
  2.0, motor 1.1, oil refineries 0.86 x W0 (almost never adopted). The spec's fallback is a per-building t (B's form,
  one PM a building); decide on the CWP2 runs' adoption table.
- Pollution follows levels: a country's pollution from a rescaled building is x 1/f (state_modifiers are per level
  and were not scaled): combustion x1.75, steel / 2.5, refineries / 5.18. The steel PMs' `# balance:` note that
  pollution per unit of steel is unchanged no longer holds.
- Oil refineries now have 5 PM groups (vanilla's most is 4): the building panel needs a GUI screenshot check.
- The probe result, the turning points and the adoption pattern are the CWP2 runs' to measure (econ_bench).
