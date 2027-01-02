# AI behaviour: failure modes and fixes

Long-running loop (Jack, 2026-11-17): find where the AI acts far from what a rational actor in
its position would do, given its regime, interest groups and goals, then fix it through AI
scripts, defines and strategies, re-run observers and measure. Missing a historical outcome is not
by itself a failure mode: a dictator who doesn't care about GDP is rational. Development-minded
states, the USA and USSR first, should play to maximise GDP. Fixes go through mechanics only,
never dated outcomes (AGENTS.md).

Ownership: the history thread owns `ai_strategies` content choices per country, and the military
thread owns army sizing (`wanted_army_size_script_value`). This area owns the budget, construction
and PM-choice logic, and the `NAI` defines in `common/defines/cwp_ai.txt`.

## Tools

- Observer runs go through `tools/econ_bench` (`python3 -m tools.econ_bench run --worktree <checkout>`),
  with `CWP_AGENT=ai`. Use a detached checkout as the target so edits don't hot-reload a running game.
- The JSON extracts hold money, debt, credit, income/expenses, military spend, buildings and PM mix.
  The investment pool, tax level and wage levels are only in the save (`country_manager` entries:
  `budget.investment_pool`, `tax_level`, `salaries`, `mil_salaries`; a missing field means medium).

## Catalogue

Evidence is from the shared 1946-1990 observer run f30e83cd6 unless stated.

| # | Failure mode | Evidence | Status |
|---|---|---|---|
| F1 | New construction sectors stay on the default brick-and-wood PM. Construction output isn't a good, so every PM scored the same. Prefab gives 4 points for 2x the cost of brick's 1. | USA: 96% steel in 1946 → 68% brick in 1980, 89% brick in 1986. UK 87% brick, USSR 49% in 1980. | Fix 1: `ai_value` 300/1000/3000 |
| F2 | Idle private capital. The investment pool grows without limit because construction capacity can't spend it. | USA pool 0.19B (1952) → 3.1B (1970) → 9.1B (1989), about 900 weeks of pool spending. UK 3.1B, FRG 1.3B, Japan 0.9B. | Fix 1 + defines |
| F3 | Rich treasuries hoard and never borrow. The AI trims spending at an income/expense ratio of 1.0-1.05 with reserves above the 20%-of-GDP limit (excess decays) and zero debt. | USA 1990: 518M cash, 0 debt, 1.6B unused credit, medium taxes. No major economy carried debt in any sampled year. | Defines (cwp_ai.txt) |
| F4 | Poor states run structural deficits for decades. The construction target's population, kickstart and rank terms don't depend on income, so a state earning a fraction of one sector's upkeep was "critically" short and kept building. | 19-25 states in default in every sample. Afghanistan spends 5-30x income (construction sector 30x income in 1970), in default 1956-1990. | Fix 2: budget terms capped at income/2500 |
| F5 | Tiny states keep armies costing several times their income while in default. | 1980-90: Kuwait 6-7x income on military, Qatar 7x, Abu Dhabi 6x, Iceland 4-5x, ZZB 14x. | Military thread (army sizing) |
| F7 | Democracies barely legislate. | 1946-1990 law changes: GBR 0, GER 1, CAN 1, JAP 2, USA 4 (and the USA's are censorship, combination acts, national guard); median country 7. Release runs 43ec6372b: GER same 23 laws 1950-90 in 2 of 3, USA segregation to 1990 in 3 of 3, IG approval +5 to -5..-20, radicals track it (r = -0.85). | `fix/ai-law-reform`: change_law_chance 2.5 -> 10 for the democratic agendas, 5 for conservative and reformist communist, +25 with an enactment JE or law commitment |
| F8 | Construction capacity hits a flat per-state level cap (tech: 15, 30 by ~1960, 40 later), so big economies can't add construction however much capital waits. | 16ccecae3 staging run 1960: every US state's construction sector at 30 levels; UK investment pool 0.99B vs GDP 0.48B. F1's brick share follows engineer shortages in rural states, not cost. | Fix 5: +1 level per 400k people (max 40); per 150k, max 100 on `fix/ai-construction-workforce-cap` |
| F9 | Microstates build construction sectors they can't pay for: the target's flat floor of 10 exceeds their free construction (2 + 8 x GDP/2M). | 1bf5b419c 1958: 31 in default, nearly all microstates with 2-6 construction levels; their armies cost 2-6.5x income (military thread). | Fix 7 |
| F6 | Government building PMs lag (admin on filing systems, universities on modern disciplines, railways on steam into the 1980s). | USA 1980: 523 of 1176 railway levels on steam trains. | `fix/ai-gov-pms` (Jack approved 2026-12-04): `ai_value` tiers 1000/2000/3000/6000/10000 (organic administration: F10; 15000 for predictive analytics; unscripted PMs default to 1000, and railways also weigh profit) on railway power and rolling stock, administration base and telecom, university telecom |
| F10 | The AI puts government offices back on organic administration, which needs no paper but gives 30 bureaucracy and 5 tax capacity a level instead of 150 and 50. The game wastes taxes in proportion to the missing bureaucracy (`administrative_overburden`), all of them at half of what is used, so the country goes broke and stays there. | 27 Dec 2026, 19 saves from several builds, 1946-2002 (several share a run). It starts before the debt: Nationalist China moved 102 of 357 levels by May 1946 with cash in hand, 273 of 366 by January 1947; a paper shortage or a weekly deficit fits as the trigger, not proven. Later 20% of the countries in debt had over 30% of their offices on it, against 2% of the solvent ones; all have `economic_science`. China 1962 to 2002 in one run: every office on it, real bureaucracy under half of use, no taxes, five bankruptcies. | `ai_value` of `pm_organic_administration` 1000 -> -100000000 (vanilla has 10; the big negative keeps the AI off the labour-intensive methods). No script: AI countries have moved offices back by themselves before. China may recover only in part, since 17 of its 34 states there stay unincorporated. Check the Chinese Civil War odds: Nationalist China keeps more of its taxes. NOT run in game |

## Changes

1. `common/production_methods/13_construction.txt`: `ai_value` on the three construction PMs.
2. `common/ai_strategies/00_default_strategy.txt` `wanted_construction_output`: the budget-funded
   terms (income, population, kickstart, rank) are capped at `income / 2500`; the pool-funded term
   is unchanged. One brick point costs about 2500/week plus wages.
3. `common/defines/cwp_ai.txt`: cut spending only below an income/expense ratio of 1.0-1.08
   (vanilla 1.05-1.20), add spending from 1.1-1.25 (vanilla 1.2-1.4), ride out dips with 10/20
   weeks of reserves (vanilla 20/40), and construction becomes a must-have at 26 weeks of idle pool
   (vanilla 52).

4. (branch `fix/ai-construction-backstop`, stage 2, untested) `common/scripted_effects/cwp_ai_effects.txt`
   `cwp_ai_construction_backstop`, run monthly for AI countries from `common/on_actions/cwp_ai_on_actions.txt`:
   when `has_sufficient_construction_capacity_for_investment = no`, the private queue holds 10 or more levels,
   the state isn't in default and debt is under 25% of the ceiling, queue a construction sector level in the most
   populous incorporated state (and the second, for countries over 40M people). At most 25 queued government levels.
   Not while construction is wasted (24 Dec 2026, [economy-overhaul.md](economy-overhaul.md), B).

5. (stage 2) `cwp_construction_workforce` state modifier (+1 construction sector max level per 400k people,
   max 40). `fix/ai-construction-workforce-cap` makes it 1 per 150k, max 100: Japan's 12 large states sat
   at or near the cap 1960-80 with a 1.2-4bn idle pool and 13M unemployed. It applies to player states
   too, which only lifts a limit., recomputed yearly from `on_yearly_pulse_state`. The backstop only builds where
   `can_construct_building = building_construction_sector`.
6. (stage 2) `wanted_construction_output`: an extra income/12500 term above 1M/week income, since
   vanilla's income term caps at 200 (1M/week), which every major power passes in 1946. USSR 1960
   (d84f9452d): 194M idle cash, income 16% above spending, construction flat.

7. `wanted_construction_output` base: 2 + 8 x GDP/2M (max 10), the free construction formula, instead of a flat 10;
   final floor 2 (branch `fix/ai-microstate-construction`). Stage 2 landed on CWP2 as cd22bb759;
   `fix/ai-backstop-queue-check` swaps the backstop's queue-duration test for a queued-levels count.

8. `cwp_ai_empty_building_cleanup` (yearly, from `on_yearly_pulse_state`): AI governments remove a
   production building type (64 types; no infrastructure, military, government or subsistence) that is
   at least half state-owned and under 5% occupancy at three yearly checks in a row. The count is a
   state variable `cwp_empty_<type>` because buildings can't hold variables. Test 1946-52
   (observer/ai-empty-b3ff8e3a7): buildings under 10% staffed 2,258 (1949.3) to 1,611 (1951.7);
   baseline runs 2,200-2,700 at 1948-50.

9. (institutions thread, branch `feat/institution-capacity`) `common/defines/cwp_ai.txt`:
   `MAX_INSTITUTION_SPENDING_BASE` 0.015 -> 0.45 and `MAX_INSTITUTION_SPENDING_PER_INSTITUTION` 0.005 -> 0.15 (x10 on `feat/institution-capacity`, x30 on `feat/institution-capacity-2` for the USSR).
   At vanilla values the cap (share of weekly GDP the AI spends on institutions) sat below what every developed
   state already spent, so the AI never raised an institution and cut about 65 levels a year. The institution
   score logic itself (`institution_scores`, capacity-conditional) lives in `00_default_strategy.txt`; see
   [institutions.md](institutions.md).

9. Admin overbuilding (NK, Iceland, Albania 1946-52): `fix/ai-admin-reconciled` (landed a2ca070f2) gates
   admin `should_auto_expand` and the institutions thread's admin `ai_value` bonuses on the owner not being in
   default or borrowing with debt >= 25%. Rejected after tests: a `building_has_goods_shortage` gate (froze US
   admin at 267; most CWP markets run some paper shortage) and a lower `MONEY_SPENDING_BUREAUCRACY_CRITICAL_THRESHOLD`
   (0.9 stalled US admin at 271 vs 308). Below a bureaucracy ratio of 1.0 the engine still builds admin
   regardless of money, so `cwp_ai_institution_austerity` (monthly, branch `fix/ai-institution-austerity`)
   trims one institution level per half year for broke states short of bureaucracy, least essential first,
   never administration, skipping institutions the AI is expanding. Under universal suffrage Voting is cut last,
   since the AI rebuilds it soon after a cut (institutions thread, 2026-11-28).

10. (institutions thread, branch `fix/institution-affordability`) `wanted_construction_output`: while the country is in
    default, borrowing at 25%+ scaled debt, or at 50%+ scaled debt (`cwp_ai_state_affordable = no`), the budget-funded
    terms are capped at income/10000 instead of income/2500 (x1.25 under the industrial strategies; pool and GDP-base terms uncapped). The PRC ran construction at 0.9-1.2x income in debt and defaulted five times by 1962.

11. Command economies (branch `fix/ai-command-economy-start`, start-audit hand-off A1, 2026-11-27).
   - The planner (`cwp_ai_planned_economy`) required 50 construction-sector levels, so the 1946 USSR
     (10 levels) and every small command economy never used it. In observer 0345d8eb1 the USSR queued
     nothing for its first 19 months on a 4M/week surplus.
   - Probes on `probe/rus-bureaucracy` ruled out a bureaucracy deficit (+60k changed nothing), paused
     construction, negative influence, law enactments, plays and wars; its construction went unused every
     month.
   - A gate probe (`probe/rus-planner` 5b76ceec8) found what held the planner back:
     `construction_queue_government_duration < 52` is false on an empty queue (23 idle months in that probe),
     so the planner could only join a queue the vanilla AI had started. An empty queue now counts as short.
   - The size gate is now GDP >= 2M. Below 150 construction points (50 sector levels until 25 Dec 2026, see
     economy-overhaul-builders.md, C) the planner queues at most 2 levels a month (12 above). A month's batch starts only on an empty queue, one estimated under 52 weeks, or one with fewer orders than two rounds of the country's builders (`cwp_builders_queue_nearly_empty`), because orders that can't be built any more stay queued for good.
   - The planner also covers electronics, computers, consumer electronics and semiconductors (economy thread:
     in release run 43ec6372b the USSR had no computer or electronics plant through 1970, the USA 145). Glass
     now comes before them, since they use it.
   - With the planner running from 1946 (8cf2352f4) the vanilla AI still added no construction sector until
     1948. `cwp_ai_idle_treasury_construction_backstop` (monthly; `cwp_ai_command_construction_backstop` until 24 Dec 2026; countries with idle money have `cwp_builders_spend_idle_treasury`, [economy-overhaul-builders.md](economy-overhaul-builders.md), B) adds one sector level, two above 40M people, when a
     solvent command economy (GDP 2M+) runs a surplus, holds at least 0.8 of its reserve limit, wastes no
     construction, has fewer than 3 states building one, and its government queue holds 5+ levels
     estimated at 26 weeks or more.
   - Subjects at peace, other than dominions, want no naval fortifications (colonies were building them).
   Not changed here: Yugoslavia has a bureaucracy surplus, but its income fell from 53k to 41k a week while
   spending rose from 47k to 70k (1946-48), all of it borrowed. That budget belongs to the start audit (S7) and
   institutions (I1). The AI is right not to plan factories on credit. The government queues of 50-100
   construction-sector levels (AOZ, POL, SAF) cost nothing until they start: they follow from the start's
   shortage of construction, not from an AI fault.

12. GDP cap on budget-funded construction (branch `fix/ai-construction-gdp-cap`, start-situation thread's Italy
   stall, 2026-11-28). The budget terms of `wanted_construction_output` are also capped at GDP/1.5M points, about
   7% of GDP in construction goods at ~2k a week per point on the 1946 PMs (x1.25 under the development
   strategies). Command economies get GDP/400k, which does not bind for the USSR. The pool-funded term is not
   capped. The income terms reach their caps in every mid-size CWP economy, so the target ignored how much the
   country builds: on the rebuilt start Italy went from 46 to 433 sector levels by 1952, ran a 0.5M/week deficit
   and then left most of it idle (~/forge/notes/start-audit/ita-stall.md). In CWP2 1952 (0345d8eb1)
   construction goods ran at 15-41% of GDP in ITA, FRA, JAP, POL and TUR, and 11% in the USA. The cap binds for
   mid powers (Italy's budget block ~300 points against a cap of ~90-150) and not for the USA (~740 against
   ~1,130). Above the target the AI treats construction as "nice to have" and cuts it below an income/expense
   ratio of 1.08; watch FRA and JAP for that.

15. Vanilla-level construction PMs (branch `econ/construction-vanilla`, 2026-12-02). The construction PMs now give
   5/10/15 points per level at vanilla goods costs (~750 a week per point on brick, ~565 on steel framing, ~545
   prefabricated, against ~2500/~1500/~950 before). The budget divisors of `wanted_construction_output` that were
   sized on the cost of a point (income/2500 cap, income/12500 term and its 1M threshold, income/16000 command
   ramp, income/10000 when not affordable, GDP/1.5M and GDP/400k caps) are x0.35, which keeps their share of income
   and GDP on the 1946 brick/steel mix; in the prefabrication era the same divisors allow ~1.6x the old share. The
   vanilla terms (2-10 free, income/5000, pool/750, population, kickstart, rank) are unchanged, so where they set
   the target (income under ~1M/week) it now costs ~1/3 as much. Change 12's point counts (Italy's cap ~90-150)
   are ~2.9x larger. Still sized on levels and worth re-tuning after a run: `cwp_construction_workforce` (+1 level
   per 150k, max 100, set at 1 point a level), the planner's 12/30/60 levels-a-month tiers (output units since labour density, see the last bullet of change 19) and the backstops'
   one or two levels per trigger.

14. Planner throughput (branch `fix/ai-planner-throughput`, stacked on the GDP cap, 2026-12-01). In the 3v3 to 1960
    the USSR held ~1,100 sector levels but only 48 government projects, spent 2.9M a week on construction goods on
    an 11.4M income (5.8M spending) and let ~5M a week of surplus decay above its reserve limit. The planner now
    scales with capacity: from 300 sector levels up to 30 levels a month and 10 projects per type in progress,
    from 800 up to 60 and 20, making 2 or 4 passes over the goods list (each pass starts at most one level per
    good). Open question: whether a project queued earlier in the same month is visible to the next pass; if
    not, up to 4 levels of a type can stack in the most populous state that month.

13. IG law stances (branch `fix/ai-law-stances`, 2026-11-30). The AI scores a law change by how many
    ideologies of the IGs its political strategy favours (`pro_interest_groups`, +100 each; -25 for
    `anti_interest_groups`) approve it. Among the IG base ideologies only the armed forces had an army-model
    stance and nothing opposed racial segregation. Observer germany-20261130135051: 3 of 130 countries changed
    their army law 1946-60; release runs: the USA kept segregation to 1990 in 3 of 3. Each IG's Cold War base
    ideology now states a period view on the army model (employers, landowners and small proprietors against
    a disarmed nation; farmers and unions for a militia; the intelligentsia for a professional army), and the
    intelligentsia, unions and churches oppose legal segregation. Stances also move IG approval of the laws in
    force, by +-1 or 2 against a cap of +-5 per IG.

16. Authority austerity (branch `fix/ai-authority`, 2026-12-03). The economy audit found the USSR at -1,190 free
    authority with 50 decrees: the AI does not withdraw decrees once its authority is overspent.
    `cwp_ai_authority_austerity` (monthly, AI only) withdraws one decree from one state while free authority is
    below zero (two below -500), least essential type first (greener grass, missions, social mobility, national
    values, the three industry decrees, enlistment unless at war, roads, suppression; feat/decrees adds Clean Air,
    Public Housing and Science City after greener grass, Special Economic Zone and Defense Production (kept in
    wartime) before enlistment, Hearts and Minds and Reconstruction before suppression). Emergency relief is
    never withdrawn, and occupiers paying an occupation-relief transfer are skipped (the transfer lapses
    first). The scripted trigger `cwp_ai_cannot_afford_new_decree = { DECREE = x }` gates the decree
    `ai_weight`s; econ/p0-parity wires it in (section 17, "Affordability gate").

17. Economic parity (branch `econ/p0-parity`, econ audit 3 Dec 2026 P0-1/2/3/6/7; notes in the audit's
    `followup/p0-parity/`).
    - No per-country terms in economic AI. The airport's +1,000 `ai_value` for the USA is gone. The administrative
      strategies (`ai_strategies/01_admin_strategies.txt`) gate on rules from `scripted_triggers/cwp_ai_triggers.txt`:
      `cwp_ai_is_bloc_leading_superpower` (superpower rank + power-bloc leader: USA, USSR at the start) gets the
      supply-chain strategy, other superpowers the hegemony one; `cwp_ai_is_industrialized_east_asian` (East Asia,
      literacy >= 65%, not a command economy: Japan at the start) takes the European reconstruction/export path; the petroleum bonus goes to
      Middle Eastern countries already running oil wells (NEJ, IRQ, KUW, PER, EGY at the start), the agricultural
      bonus to American/Oceanian countries with 10+ incorporated states (BRZ, MEX, ARG, CAN). The history thread
      owns per-country strategy content; these are now rules it can tune, not tags.
    - Decrees. (Since 26 Dec 2026 the Heavy Industry and Strategic Materials decrees count only the buildings they
      help: decrees.md.) AI weights are vanilla 1.15.3's (greener grass 10/15/25, encourage-industry and enlistment 5/10/15,
      with vanilla's top-5-state ranking bonus; promote social mobility by illiteracy x population share, x2 capital,
      x0.25 unincorporated), minus terms tied to 1836 journal entries/tags. Two vanilla terms are kept without their
      tag/law part: greener grass x2 in unincorporated states (vanilla exempts `law_colonial_resettlement`, which the
      mod lacks) and promote national values' +300 for settler states (European-heritage primary culture, outside
      Europe, not a chartered company; vanilla's c:BIC/c:DEI exclusions dropped). Greener grass x0 in states over 10%
      unemployment is vanilla's own term. CWP adds the devastation/occupation term on emergency relief. Each weight
      is a script value `cwp_ai_decree_weight_<decree>` (`script_values/cwp_ai_decree_values.txt`) times
      `cwp_ai_decree_authority_factor` (x0.5 under 25% unused authority, x0.25 under 10%, 0 at or below zero);
      emergency relief under a military occupation uses the occupier's factor
      (`cwp_ai_decree_relief_authority_factor`), since the occupier pays. Only the x0 at authority <= 0 is known to
      change behaviour. The x0.5/x0.25 tiers scale every decree and state of a country alike, and no define or doc
      shows an absolute threshold for decree `ai_weight`; if the engine picks by relative weight they do nothing.
      They are unproven.
    - Withdrawing decrees at negative authority is not on this branch: fix/ai-authority's monthly austerity pulse
      (`cwp_ai_authority_austerity`) does it, so this branch only sets the weights.
    - Affordability gate (settled when merging CWP2 9c0cf53b3). Before, only the authority factor's x0 at
      authority <= 0 applied to the weights; fix/ai-authority's `cwp_ai_cannot_afford_new_decree` was defined but
      unused, so the AI could enact a decree costing more than its remaining free authority, go negative, and have
      the austerity pulse withdraw a decree the next month (churn). Now every decree's `ai_weight` except emergency
      relief ends with `multiply = 0` when that trigger is true (free authority below that decree's cost in that
      state, decree not already there). The two gates do not double-count: the trigger is a hard zero per decree,
      the factor's x0.5/x0.25 tiers are a soft relative scale, and the factor's x0 tier is subsumed by the trigger
      for new decrees (cost > 0). Emergency relief is exempt, as in the austerity pulse (never withdrawn), and
      keeps the factor alone, whose occupier variant handles occupation relief. The pulse acts on decrees already
      enacted; the weights act on new ones.
    - Missing: no A/B yet (testing waiver). Vanilla's resource-decree state ranking counts `bg_extraction` only, so
      CWP's separate `bg_fossil_fuels` root is not ranked. Tsarpoints decree variants keep their own weights (x the
      authority factor); nothing in CWP can enable them.

18. Idle pools and the construction target (branch `econ/planner-investment`, economy audit 2026-12-03 P1-6, approved by
    Jack). Three rules, untested in game:
    - A construction sector level costs vanilla's `construction_cost_construction_sector` (25 points) to build,
      not `construction_cost_very_low` (100).
    - The budget-funded terms of `wanted_construction_output` read `fixed_income` (recurring revenue: taxes,
      tariffs, government dividends), the same basis as `cwp_revenue_week`, instead of `income`, which also counts
      the investment-pool transfer. The pool terms already count that money. The audit says vanilla 1.15.3 reads
      `fixed_income` here; verify against vanilla 1.15.3. Watch: if the audit's 8M-a-week US transfer (1960)
      holds, the US income/875 cap falls from ~13.9k to ~4.8k points, and pools are too small before ~1955 for
      the spend-down to make up for it. The first long run must check 1946-55 sector levels (USA, GBR, FRA, JAP).
    - A pool above 26 weeks of inflow (the `MONEY_SPENDING_CONSTRUCTION_MAX_INVESTMENT_POOL_WEEKS` define) adds
      (pool - 26 x inflow) / 78,000 points to the target, enough to spend the excess in 2 years at 750 a point (234,000 and 2,250 since item 22).
      It is gated only by the pool: linear in the excess, 0 at 26 weeks of inflow. It is capped at the inflow term
      ((inflow - 7,500) / 750; /2,250 since item 22), so the pool-funded target at most doubles. It sits outside the budget and GDP
      caps, like the inflow term. None of the existing caps changed; revisit them after the first long 1.15.3 run.

19. Command economies use idle construction (same branch, audit P1-5, approved by Jack: both levers).
    - Planner (`cwp_ai_planned_economy`): wasted construction with idle money (`scaled_gold_reserves >= 0.8`,
      `net_total_income > 0`, the command construction backstop's test) passes the queue gate up to 104 weeks of
      estimated queue (instead of 52), since the duration estimate reads total capacity while each project moves
      at most its weekly cap. The 104-week bound stops the bypass from staying on for good if the engine counts the
      unused private share (allocation x0.1) as wasted. While construction is wasted, reserves are at least the
      reserve limit and the budget runs a surplus, the monthly and per-type caps double (4/24/60/120 levels a
      month, 10/20/40 projects per type). Passes over the goods list are now a `while` loop: 1 pass per 5 projects
      of the per-type cap (1/2/4/8; the normal 800+ tier keeps its old 4), stopping at the monthly cap or after a
      pass that queues nothing. A state that got a level of a type is flagged for 25 days
      (`cwp_plan_<building>`), so later passes that month skip it even if the queued level is not yet visible
      to `is_under_construction` (change 14's open question). The goods and input price checks and the solvency
      gates are unchanged.
    - Labour density (branch `econ/labour-density`): the planner's caps are converted to output units (coordinator,
      4 Dec, judge F3). The monthly cap's numbers stay but a queued level counts its building's factor f; the
      per-type cap (5/10/20/40) and the one level a good per pass are per building, old / f rounded, at least 1
      (consumer electronics 13/25/50/100, 3 a pass). Generated by `python3 -m tools.labour_density planner --write`
      from `tools/labour_density/factors.tsv`. Changes 11 and 14's "levels a month" and "projects per type" are
      these caps. The monthly cap keeps total output, not each good's share (high-f goods at the front of the
      list can use it up); details and known effects in [labour-density.md](labour-density.md).
    - `law_command_economy` gives `country_max_weekly_construction_progress_add = 10` (base 10, techs up to +30):
      a planner concentrates on priority projects. It applies to players under the law too.
    - The construction target for cash-rich countries is unchanged.

18. IG stances on the remaining law groups (branch `fix/ai-law-stances-all`, Jack approved 2026-12-04). Extends item 13's rule to 15 more law
    groups (taxation, welfare, health, education, labour rights, children, women, free speech, policing, economic
    system, church and state, migration, internal security, labour associations; trade policy left out since class
    views split by country). 46 stance blocks on the seven class base ideologies, each with a one-line note of its
    period evidence; stances that would make a rollback the AI's pick were avoided where the literature allowed.

19. Arms and heavy industry in subjects (branch `fix/ai-subject-industry`, Jack 2026-12-04: a weight, not a block).
    Production buildings' `ai_value` (state scope; vanilla default 1000) is multiplied by
    `cwp_ai_subject_arms_factor` on tank, small arms and munitions plants (0.1 in colonial states, 0.5 in
    protectorates, puppets, vassals and tributaries) and `cwp_ai_subject_heavy_factor` on steel, motors, chemicals,
    aluminium, explosives, aircraft (mostly civil airliners) and shipyards (cargo ships) (0.4 / 0.8). A colonial
    state (`cwp_ai_state_is_colonial`) uses the decolonization content's `cwp_qualifies_as_colony`, since the 1946
    colonies are mostly puppet pacts, plus unincorporated states of colonial metropoles. Dominions, personal
    unions and occupations are untouched. Not confirmed: whether private and foreign investors read `ai_value`,
    and whether it scales their score or is a base the profit terms add to.

20. Garrison subsidy (branch `feat/garrison-subsidy`, design approved by Jack 2026-12-04). A directed treaty article
    `cwp_garrison_subsidy` (overlord to its own subject, not dominions or personal unions; one per subject) with
    vanilla-style AI weights: subjects get +50; overlords lean in when the subject's military upkeep is 20%+ of its
    income, refuse when in default or at half their credit limit, and are cooler on disloyal (liberty desire > 50)
    or overarmed (50%+) subjects. `cwp_garrison_subsidy_update` (monthly, every country) marks subsidised subjects
    (`cwp_garrison_subsidy_var`, read by `cwp_has_garrison_subsidy`), pays each 4.33 weeks of half its
    `military_expenses` (army and navy) into its treasury, and charges its overlord the same as a weekly expense
    modifier; the payment pauses while the overlord is in default or at 75% of its credit limit. Start: Britain with
    Transjordan (Arab Legion), Sudan (Sudan Defence Force) and Aden (Aden Protectorate Levies) in
    `common/history/treaties/cwp_garrison_subsidies.txt`. The military thread exempts subsidised subjects from the
    army floor (`fix/floor-garrison-exempt`, stacked on this).

21. Soviet living standards (branch `fix/ai-soviet-consumer`, Jack approved 2026-12-04). A planned economy whose treasury
    sits at 1.5x its reserve limit or more (the excess decays) first runs a consumer-goods pass (groceries,
    clothes, furniture, consumer electronics, automobiles) that accepts prices up to 30% under base, against
    10% for the other goods. 1960 3v3: the USSR kept ~500M idle with steel and tools glutted and SoL flat at 22.
    Taxes and wages are left to the vanilla AI. The pass shares the month's caps with the main passes and is
    capped in output units like them (the labour-density bullet of "Command economies use idle construction"): `cwp_plan_cap` counts a level as its f and each
    call takes its per-building per-type cap and levels a pass (automobiles f 0.55: 9/18/36/73, 2 a pass), generated
    by `python3 -m tools.labour_density planner --write`.
    Since 23 Dec 2026 the Five-Year Plan's priority can put heavy industry or consumer goods first, and a player can use
    the planner: [economy-overhaul-five-year-plan.md](economy-overhaul-five-year-plan.md).

22. Construction cost per point x3 (branch `econ/construction-cost`, Jack 2026-12-07: keep the raised points, raise
    the cost per point so richer nations develop faster). Goods per point are about 3x vanilla (brick 2144, steel
    framing 1620, prefabricated 1571; points per level 5/10/15 unchanged). One rule for `wanted_construction_output`:
    every term the budget or the investment pool pays for is in points at the cost of a point, so its divisors go
    x3 and its flat points /3 (pool inflow /2250 and spend-down 104 x 2250; income/15000 max 67, population/6M max
    33, kickstart 3, rank 25/17; item 15's cost-sized divisors x3: income/2625 cap, income/13125 term from 1M a
    week, income/16800 command ramp, income/10500 when not affordable, GDP/1.575M and GDP/420k). Only the free
    2-10 points at the top stay as they are: they cost nothing. The target therefore asks for the same money and
    a third of the points. Where the rich/poor difference is meant to come from: in the c953c7a76 runs, poor
    states ran construction well above what their target and economy carried (Egypt 59% of GDP in 1952, Turkey
    40%, USA 13%, medians of 3 runs); at 3x the cost a point, running capacity beyond the budget turns into debt sooner, and the debt
    multiplier cuts the target. Measured, not assumed: see the measure request in the queue entry. The 1946
    history's construction sectors are floor(total / 3) per country (same branch), so no country's full-use start
    cost rises. Ship maintenance (0.03% of a ship's cost a week in points) takes 10-34% of the cut start capacity in
    navy states (USA 11%, RUS 20%, GBR 19%, SWE 34%), against 2-16% before.
23. AI exit from a planned economy (branch `fix/ai-command-economy-exit`; spec: reports `long-term-economy/ai-command-exit/JUDGED.md`).
    Observer runs left the plan by a unions-plus-army coalition wobble (about 4% per coalition-year), which put the
    1991 USSR anywhere from starved to booming. `cwp_ai_plan_holds` (`common/scripted_triggers/cwp_ai_plan_triggers.txt`)
    is true for a planned communist party-state (command economy and `cwp_ideo_is_communist_party_state`) while no path
    out is open (a path is a cause with strength above 0, below), and it is the `ai_will_do` of the five exit laws (interventionism, laissez-faire, agrarianism,
    industry banned, cooperative ownership; the first, second and fifth have no other `ai_will_do`, agrarianism and
    industry banned keep their literacy test as an OR beside it). AI only: the player, revolutions, coups,
    `ai_impose_chance` and petitions are untouched, and the gate never forces an exit. Paths (`cwp_ai_plan_reform_open`;
    stagnation alone and a coalition shift alone are not paths): reform agent alone (new, 11 Dec); R1 reform pressure AND sustained stagnation (pressure: a reformer, social democrat, neocommunist, market or
    democratic socialist ruler, or a ruler who disapproves of the plan, or the perestroika JE carried by the leadership
    (`cwp_ai_plan_reform_course_carried`: a ruler who does not strongly approve the plan, or, since the CWP2 merge of 11 Dec,
    a powerful governing IG led by a reformer, `cwp_ebloc_reform_led_government`); stagnation, one yes/no however many
    measures hold: the leaky lag counter at `cwp_ai_plan_lag_open` or more, 48 months inside the stagnation JE, or the
    reform course's 15-year decline against the western leader `cwp_ebloc_fell_behind_var`). The JE counts for who carries
    it, never for why it opened, so a decline never fills both halves of R1 (reports `ai-command-exit/RECONCILE.md`); R2 `cwp_ebloc_stagnation_decay`; R3 two crisis years in a row (legitimacy under 30 and radicals
    at 20% or an opposition movement at 25%); R4 `cwp_tmpl_cs_independent_line` (a completed bloc split, any ruler);
    R5 a communist overlord that has left planning; R6 the country is already enacting an exit law (so the AI never
    drops a reform it began, and an overlord's imposition goes through). Cooperative ownership has no vanilla
    `ai_will_do`; it is unlocked only by the council republic. Its +400 for a council republic now excludes a planned
    party-state, which gets `cwp_ai_plan_coop_weight` = `cwp_ai_plan_coop_open_weight` (400) x `cwp_ai_plan_cause_strength`
    (the strongest cause, not a sum): reform agent alone 0.5 (`cwp_ai_plan_agent_alone`; 0 restores the AND frame); R4 completed
    split 0.75 (`cwp_ai_plan_split_strength`); R1, R2, R3 or R5, which includes a reform agent with decay, crisis or a reformed
    overlord, 1.0; R6 and nothing: 0. Jack, 11 Dec: a reformed and ascendant USSR is an allowed divergence if the cause is sound
    and visible, so a reform agent is a cause on its own, at half weight; the messages below name it. The other four exit laws
    have no weight in vanilla, so for them the gate is the whole rule (they open on any path, at their own base rate).
    Stagnation measure (`common/on_actions/cwp_ai_plan_on_actions.txt`, yearly, planned party-states only): an 8-slot
    register of the world-GDP share in parts per 100,000 (`cwp_ai_plan_share_1..8`); a lag year is a share under
    `cwp_ai_plan_lag_ratio` (0.88) of the share 8 years earlier; `cwp_ai_plan_lag` gains 1 on a lag year, loses 0.5
    otherwise, 0..8. It cannot open before the ninth yearly pulse: that follows from the data, not from a date. Crisis
    years are `cwp_ai_plan_crisis` (0..4). Attribution (read by the observer as country variables):
    `cwp_ai_plan_path` (bits 1 R1, 2 R2, 4 R3, 8 R4, 16 R5, 32 a reform agent, which R1 always comes with; 32 alone is the agent alone; 64 the agent is the carried reform course, not a reform-current ruler; 0 closed),
    `cwp_ai_plan_open_years`, `cwp_ai_plan_exit_bits` and `cwp_ai_plan_exit_cause`, set the first time an AI planned party-state
    enacts an exit law (the start hook, with the monthly pulse as fallback); 0 bits there means the engine ignored the gate. Planner (`cwp_ai_planned_economy`), knobs in `common/script_values/cwp_ai_plan_values.txt`, the only
    lines an arm commit changes: P1 `cwp_ai_plan_borrow_knob` (default 1) lets the planner keep feeding factory
    projects through a treasury dip while `scaled_debt < 0.1` and the state is affordable (`cwp_ai_plan_may_build`),
    instead of stopping on `taking_loans = no`; `scaled_debt < 0.25` stays the hard stop and the sector backstop is
    unchanged. P2 `cwp_ai_plan_idle_glut_knob` (default 1 since 11 Dec) widens the glut to 0.3 after a year at 1.5x the reserve limit
    with income above zero (`cwp_ai_plan_idle_years`, kept for every AI command economy). R-a `cwp_ai_plan_queue_knob` (default 1):
    "a command economy's idle treasury is its investment pool". Observer run effa7793b had the planned USSR hold 1.0-1.1B and queue
    37-55 government projects (about a tenth of its sectors) while the reformed one spent 20M a week. While reserves are above the
    limit and net income is above 0, the planner's monthly cap grows by `cwp_ai_plan_queue_scale` (1 + reserves - 1, at most 4;
    the wasted-construction doubling counts toward it), and the per-type project cap climbs one generated tier (5/10/20/40) from
    2x and two from 4x (`cwp_ai_plan_queue_type_mult`; at most 40). R-c: in the same case consumer goods are queued first, over
    several passes, up to half the monthly cap, at the 30% glut. 0 restores the single pass at 1.5x. The factors in force are
    country variables `cwp_ai_plan_cap_scale`, `cwp_ai_plan_cap_final`, `cwp_ai_plan_type_cap_final`. The pool itself is not
    returned to command economies (vanilla design). `cwp_ai_plan_gate_knob` 0
    switches the gate off. The proletarian IG ideology is not edited: while the gate holds `ai_will_do` is false, so the
    IG law score is never weighed. Whether an enactment under way stops when `ai_will_do` turns false is unknown; R6
    makes it harmless.
    Legibility (`common/scripted_effects/cwp_ai_plan_effects.txt`, hooks in `cwp_ai_plan_on_actions.txt`; Jack: ahistoric divergence is
    fine when its cause is visible): when a planned party-state, AI or player, starts enacting an exit law (`on_law_enactment_started`;
    the monthly pulse is the fallback) it gets variable `cwp_ai_plan_reforming`, the visible modifier `cwp_ai_plan_reform_course`
    ("Economic Reform", no effect) and the cause in `cwp_ai_plan_cause` (5 reformed overlord, 4 split, 3 crisis, 2 decay, 1 reform-current ruler
    and stagnation, 9 reform course (JE) and stagnation, 6 reform-minded ruler alone, 7 reform JE alone, 8 none: the government chose it, 0 no enactment: the leadership
    changed) and the kind of law in `cwp_ai_plan_exit_law` (1 cooperative, 2 interventionism, 3 agrarian or industry banned, 4 laissez-faire, 5 traditionalism). Traditionalism counts as an exit for the messages only (`cwp_ai_plan_enacting_reform`, `on_law_activated`); the gate, the AI weights and the attribution bits do not read it. Players are told through
    `common/messages/cwp_ai_plan_messages.txt`, never an event (every popup is a choice): `cwp_plan_exit_started` and
    `cwp_plan_exit_completed` (`on_law_activated` for any of the five exit laws or traditionalism, also after a regime change with no enactment, which is
    what `cwp_ai_plan_was_planned`, kept monthly by planned party-states, is for) and `cwp_plan_exit_failed` (`on_law_enactment_fail`, or
    the monthly pulse when an enactment ended some other way, so the text fits a failure and a cancellation). `cwp_ai_plan_was_planned` is dropped at the first monthly pulse after the country stops planning (unless a reform is under way), so a law activated long afterwards posts nothing. A toast goes to players in the reformer's camp, the rival camp's leader and
    the reformer; a feed to any other player the country is diplomatically relevant to, or to every player when it is a great power or
    more (the failure message is a feed only). The sentences come from `common/customizable_localization/cwp_ai_plan_custom_loc.txt`,
    which reads the kept variables, not the live state, because a notice is read later. Counters `cwp_ai_plan_msg_started/_completed/_failed`
    and a 24-month `cwp_ai_plan_exit_done` are for the observer and the reactions thread. The message texts have not been seen in a GUI screenshot yet (a notification desc runs 2-3 sentences against vanilla's 1-2): pending. Not built: the rival-camp reaction event
    (`cwp_rx`: engage or press the advantage; same-camp states follow or hold the line); LEGIBLE-PLAN 3.5 sketches it, the reactions thread
    owns the class, and the detector can read `cwp_ai_plan_exit_done` on a country with `cwp_cw_is_east_leader` or `cwp_cw_is_west_leader` camp. Probe P3 (`ai-command-exit/probe`) settles it; record the result here. Calibration and decision
    rules for the 20-run check are in JUDGED.md section 5 and LEGIBLE-PLAN 1.3: any exit with `cwp_ai_plan_exit_bits = 0` blocks landing; RUS exits in 2-8 of 20 runs pass when each carries a bit and its start message fired; more than 8: set `cwp_ai_plan_agent_alone` to 0.25.

22. Tax relief (branch `fix/ai-tax-cut`, 2026-12-10). The engine AI never cuts below its desired tax level (medium):
    in release run 43ec6372b, 67 of 135 countries changed tax level 1950-80, all among medium, high and very high,
    and the USSR kept ~500M idle at an income/expense ratio of ~1.97. `LOWER_TAX_BELOW_DESIRED_INCOME_THRESHOLD`
    at 1.6 changed nothing in a probe (04a2a42c5; at 1.5 the game segfaulted on start). `cwp_ai_tax_relief`
    (monthly, AI) sets medium -> low when the treasury is at 1.5x its reserve limit, debt under 10% of the
    ceiling and net income over 45% of income (a ratio of ~1.8, so the cut doesn't fall to the 1.25 raise-back point), at most once a year; the engine raises taxes again at a
    ratio of 1.25 or less.

23. Colonial conduct (branch `fix/ai-colonial-conduct`, 2026-12-11, AAR 5 run 1267efe20). The `conquer_state`
    war-goal score is 0 for a state that isn't a homeland of one of the AI's primary cultures (claimed states use
    `return_state`, so irredentism is untouched): Britain had taken Yunnan from the ROC in 1950 and kept it to 1991.
    Not changed: `da_change_culture` (Britain made Palestine and ~25 colonies English in 1947-48). Jack
    (2026-12-11): a colonial administration with the overlord's primary culture is fine, as in vanilla; the fix he
    wants is minority rule that is unstable and drifts toward self-governance (another thread). Puerto Rico's
    1958-61 secession win was a naval-invasion failure (no invasion by the USA in three years despite 15 fleets),
    passed to the military thread.

24. Same-camp plays (branch `fix/ai-same-camp-plays`, stacked on item 23, 2026-12-12, AAR 8). In one run Britain
    won a 1947 play against Belgium, which backed down, and took Flanders (Belgium's capital) and Belgium's
    subject Rwanda; both were in the West. Trigger `cwp_ai_same_cold_war_camp = { TARGET = ... }`
    (scripted_triggers/cwp_ai_triggers.txt) is true when root and the target share the cached Cold War camp
    (`cwp_cw_west`/`cwp_cw_east`, set monthly by `cwp_cw_update_camps`; subjects follow their top overlord).
    Inside a camp the AI's war-goal scores for `conquer_state`, `transfer_subject`, `make_subject` and
    `annex_country` are 0, and the `conquer` secret goal scores 0 in the default strategy and in the expansion
    and subject strategies that add to it. Claims (`return_state`), autonomy, regime change and the other goals
    stay open, so intra-camp disputes over claimed land (Falklands, Football War, Ogaden) remain possible. No
    capital-specific rule: across camps, item 23 already zeroes conquests of non-homeland states, and a homeland
    capital is a unification. Countries outside both camps are unaffected, and the rule lapses when the Cold War journal entry ends (`cwp_cw_active`).

25. Subjugating recognized states (branch `claude/project-thread-7awm9s`, 2026-12-15, AAR 9 run 77f7142a7). The USSR
    took the French zone of Germany from France in a 1947-49 `transfer_subject` war and opened a 1986 war to make
    Switzerland a dominion; both scores came from the `dominate` secret goal plus `ai_subject_value`. Trigger
    `cwp_ai_recognized_sovereignty = { TARGET = ... }` is true for a recognized country or a subject whose top
    overlord is recognized (tested like vanilla `ai_country_is_valid_colonization_target`). The war-goal scores for
    `transfer_subject` and `make_subject` (every subject kind: dominion, puppet, protectorate and so on) are 0 against
    such a target, in any camp; unrecognized countries and their subjects stay open. The `dominate` secret goal is
    off toward such a target outside root's Cold War camp unless it is root's own subject
    (`cwp_ai_no_hostile_domination`: in the default strategy's trigger and score, and in the four diplomatic
    strategies that add to it). Inside a camp item 24 already zeroes the war goals; `dominate` there is unchanged. After the Cold War journal entry ends no camp is shared, so the `dominate` rule then covers every recognized country.
    Satellites come from occupation and start data, coups and regime change, which stay open. Not taken: an
    exception for a target whose own regime is in root's camp under a rival overlord (a communist colony of a
    Western power); item 24 zeroes that case anyway, and it would reopen wars over colonies.

26. Historical motives and rivals who play to win (branch `claude/project-thread-ipanep`, 2026-12-18, slice 1).
    Jack (18 Dec): AI weights are exempt from the no-scripted-history rule and are where the mod should script history
    most: the AI acts on its country's real-life motives, and a country held back for political reasons stays held
    back while those conditions hold. Exception: the player's rivals and strongest threats don't hobble themselves
    with such weights; they play to win, tied to the AI aggression rule. Design: two competing plans and a judge
    (project files `ai-rp-weights/`: brief, plan-A, plan-B, judged.md, which lists later slices and open calls).
    - Game rule `cwp_ai_rivals` (`common/game_rules/cwp_ai_game_rules.txt`): `_historical` (nobody plays to win),
      `_threats` (default), `_all` (no AI follows motives; the observer A/B switch). Vanilla `ai_aggression` and
      AI-behaviour rules still apply (game_rules is not in replace_paths).
    - Who plays to win (`cwp_ai_rival_triggers.txt`, `cwp_ai_rival_values.txt`): each player rebuilds its list monthly
      (`cwp_ai_ptw_player_monthly` -> `cwp_ai_ptw_update`, player = root). Always: at war with the player, a rivalry
      pact either way, or the other Cold War camp's leader while the player is in a camp. Plus the top N major powers
      by `cwp_ai_threat_to_player` (adjacent 30, poor relations 20, other side of a play 40; x their GDP over the
      player's, 0.25-2; x1.25 great power) scoring at least 50, outside the player's bloc and camp and its subject
      relations. N: low aggression 0, standard 2, high 4; harsh +1 and threshold 30; lenient 0. A flagged country
      carries `cwp_ai_ptw` (2 months, renewed each month on the list, so it lapses a month after the country leaves every list); the player keeps the list `cwp_ai_ptw_by`
      (multiplayer: the union of the players' lists). Observer runs have no player, so nothing is flagged; the
      global `cwp_ai_ptw_debug_player`, set from the console with `effect c:USA = { cwp_ai_ptw_debug_set_player = yes }`
      (a scripted effect nothing else calls; it also gives the variable checker its literal set), makes one country count
      as the player for tests; `effect remove_global_variable = cwp_ai_ptw_debug_player` ends it.
    - What playing to win changes in slice 1: every historical motive is off (`cwp_ai_motives_apply`).
      Slice 2 adds the rival rules below (`cwp_ai_rival_of = { TARGET }`: root threatens that player).
    - Motive framework (`cwp_ai_motive_triggers.txt`): a condition `cwp_ai_motive_<k>_condition` (laws, IGs,
      amendments, bloc or subject status; never a date; a tag only beside a condition that can end it), a flag
      `cwp_aim_<k>` cached monthly by `cwp_ai_motives_update` (`cwp_ai_monthly`, AI only) while the condition holds
      and the country doesn't play to win, read by `cwp_ai_motive_<k>`; knobs in `cwp_ai_motive_values.txt`.
    - Armed neutrality (`neutral`): not a subject, not in a power bloc, and the end-of-occupation neutrality pledge
      (`cwp_occ_neutrality_var`) or Switzerland, Sweden, Ireland, Finland. No camp test (the camp cache puts
      non-bloc countries cordial with the USA in the West). Aggression x0.1 (replaces vanilla's Swiss-only term),
      armed isolationism weight +500. Aggression adds up across strategies, so every diplomatic and subject strategy
      with an aggression block scales its own the same way (x0.1 neutral, x0 pacifist). Ends when it joins a bloc or becomes a subject.
    - Pacifist constitution (`pacifist`): a law in force carries `cwp_amendment_article_9` or its Ashida variant.
      Aggression x0 in every strategy; no conquer secret goal; dominate only toward its own subjects; territorial expansion and restore
      natural borders closed; conquer/dominate score additions in the other diplomatic and subject strategies x0.
      Ends with the amendment. The army side (Ashida-era forces) is the military thread's. Since 19 Dec 2026 the
      motive also holds when the constitution was adopted while the army law was no longer `law_disarmed_nation`
      (the amendment can only attach to its parent law): `cwp_jap_adopt_constitution` then sets
      `cwp_jap_article_9_var` and the condition reads it; no law is forced. Like the amendment's own record, the variable
      persists (nothing removes it; the amendment likewise outlives a later army-law change only while its law stands, and
      the variable exists for the case where it could never attach). The nuclear decision reads the motive (x0.01).
    - Patrimonial elite (`patrimonial`): sovereign, not radical-left, not the bloc-leading superpower, no command or
      cooperative economy, autocracy/oligarchy/landed voting/elder council, landowners powerful and in government and
      the landed elite leading it (landowners, or the devout with them, the strongest IG in government: the
      traditional monarchies), no industrialists, intelligentsia or unions in government, literacy under 50% (keeps
      Franco's Spain out: its technocrats industrialised it), and no oil rig (the Gulf rentier monarchies built from oil
      revenue). Brunei stays in: it has no rig at the start, and a sultanate living on oil and trade rents without
      industry is what the motive describes. Army-led regimes (Somoza's Nicaragua) and revolutionary governments are left to
      a later praetorian motive. Staging hand check of the first version (09c753fa4, landowners merely in government,
      Middle East oil only): 13 countries (AFH BRU DCR ELS ETH HAI HON IDS LIB MLD OMA ROC TIB); the leading-IG test
      and the wider oil test dropped IDS, ROC and MLD (f3cc6449f): AFH BRU DCR ELS ETH HAI HON LIB OMA TIB. Elite-controlled production opens outside Asia
      and gets +200, budget-funded construction x0.8, and no x1.25
      development-strategy lift. Ends when the coalition or franchise changes.
    - Not verified in game: that `is_player` is false for every country in observer mode (the first run must show 0
      `cwp_ai_ptw`); which side of a rivalry pact `has_diplomatic_pact` sees (both are tested); whether re-setting a
      timed variable restarts it (the mark removes it first); how a zero total aggression behaves (the possible
      gates carry pacifism anyway); whether admin strategies go to the highest weight or by weighted chance.
    - Measure (one run shows mechanism only): 0 `cwp_ai_ptw` in a plain observer run; Japan flagged pacifist while
      Article 9 stands and starting no plays; the neutrals on armed isolationism starting no plays; the patrimonial
      cohort on elite-controlled production with a lower construction share of GDP than the baseline, dropping out
      when its government changes; with the debug player set to the USA, the USSR flagged and its motives off.

    - Slice 2 (2026-12-18; Jack's calls the same day: Soviet defence priority mild and hardline-only, superpower
      interventionism moderate, a rival may make the player a subject under standard aggression too, a visible marker).
      Every rival rule aims at the player alone (`cwp_ai_rival_of = { TARGET }`), and none applies when the player
      chose lenient AI behaviour (`cwp_ai_rival_hostile_to`).
      - Hostility: vanilla `harsh_ai_behavior_trigger` (same-name overwrite `00_ai_triggers.txt`) is also true toward a
        player the AI plays to win against, so vanilla's harsh terms (protect x0.75, antagonize/conquer/dominate up)
        apply (befriend, reconcile and protect down, antagonize, conquer and dominate up). Aggression toward that player
        +0.5 (+1 under high). Play support +50 for the side opposing it when the player leads its side
        (`scope:enemy_country`; not when it only backs a play) (`CWP_AI_PLAY_AGAINST_RIVAL_PLAYER`). Recklessness and
        infamy limits unchanged.
      - Restraints lifted toward the player only: item 25 under standard or high aggression: `dominate` secret goal
        (`cwp_ai_no_hostile_domination`) and `make_subject` toward the player (`cwp_ai_may_subjugate_player`), and
        `dominate` and `transfer_subject` toward a subject of the player (`cwp_ai_may_take_player_subject`: there the
        target is the subject itself; its overlord or top overlord is the player); item 23 (conquering non-homeland
        states) under high, keyed on the state's owner being the player (`cwp_ai_may_conquer_player`). Item 24 (same
        camp) stays.
      - Elite-controlled production, plantation economy and placate population are closed to a country on a player's
        threat list (`cwp_ai_ptw`), and its budget-funded construction target is x1.15, applied before the
        affordability cap and the debt multipliers. Both read `cwp_ai_ptw`, not the game rule, so `_all` still differs
        from `_historical` only in the motives.
      - Marker: static modifier `cwp_ai_strategic_rival` ("Strategic Rival", no effect), refreshed with `cwp_ai_ptw`.
      - Defence priority (`defence`): sovereign and `cwp_ai_plan_holds` (planned communist party-state, no path out of the
        plan open: no reform-minded leadership or carried reform course, no stagnation or crisis path). Arms plants' AI
        value x1.3, heavy industry x1.15 through `cwp_ai_subject_arms_factor` / `_heavy_factor`. Mild: planned economies
        build mostly through the scripted planner, which does not read `ai_value`. Army size is the military thread's.
        Off for a country playing to win.
      - Containment / proletarian internationalism (`camp_leader`): the West or East camp leader. Protect secret goal
        toward its own camp x1.5; play support +40 for its camp's side against the other camp, except in a play led by
        the other camp leader (`CWP_AI_PLAY_CAMP_SOLIDARITY`; trigger `cwp_ai_other_cold_war_camp`). Kept for a country
        playing to win.
      - Arab-Israeli hostility (`arab_israel`; Jack 18 Dec: Israel should have to defend itself repeatedly from Arab
        interventions): an independent Arab-primary state (`cwp_isr_is_arab_state`) while a Jewish state
        (`cwp_isr_is_jewish_state`) holding land in Palestine (coastal plain or Palestine state; not the alternative
        sites) exists that is not cordial with it and not in its power bloc. Toward that state
        only: aggression +1.5, antagonize +100, conquer +50, play support +75 for its opponents
        (`CWP_AI_PLAY_ARAB_ISRAEL`). Ends per target with cordial relations or a shared bloc. The first war is the Israel
        thread's event `cwp_isr.5`; this keeps later interventions possible. Kept for a country playing to win. All four terms
        scale with the Israel thread's border tension on the Arab state (`var:cwp_isr_tension_v`, 0-100; contract in
        israel.md): x(0.5 + tension/100), x1 while unset (`cwp_ai_motive_arab_israel_tension`). Open: the
        flag can be set in the days before `cwp_isr.5` resolves, so an AI could open its own play before the event's war
        (small risk; the Israel thread may want a gate).
27. Proxy wars, superpower restraint and breakaway reabsorption (branch `claude/project-thread-ipanep`, 2026-12-19,
    slice 3; AAR fresh read 19 Dec, routing items B1 and B6; spec `ai-rp-weights/slice3/judged.md` in project files).
    In 7 runs to 1991 no superpower backed a side in a Third World civil war, the USA and USSR fought each other
    directly in 3 (each from a play over a subject), and Tibet and East Turkestan survived every time.
    - Superpower restraint motive (`superpower_restraint`, flag `cwp_aim_superpower_restraint`): a camp leader, off
      for a country playing to win. Play support -150 for a side whose primary is the other camp's leader (unless
      root defends its own subject or camp core as the target), else -80 against the other camp's core
      (`cwp_cw_core`) unless the side is root's own core, and -100 where the other leader already opposes the side
      (`CWP_AI_PLAY_SUPERPOWER_RESTRAINT`; the defence exemption also covers this last term, so Korea 1950 stays
      open). Plays it would open itself: conquer secret goal, `conquer_state` and `regime_change` x0 against the other
      leader, its subjects, its camp core or a state with an alliance or defensive pact with it, unless that state is in
      root's own camp core (`cwp_ai_restrained_against`; the pact added 22 Dec 2026 after a run in which the occupation of
      Japan ended on 31 January 1950 with a US security treaty, and the USSR opened a play on 20 March and imposed a council
      republic on 11 June). It covers new clients and released states with a pact too. The conquer secret goal is zeroed
      in the default strategy only; other strategies still add to it. `liberate_subject` x0 against a subject
      of the other leader. Camp solidarity (item 26) no longer applies to civil-war plays, which have their own terms.
    - Civil-war sides for camp leaders (`camp_leader` motive, kept for rivals; trigger file
      `cwp_ai_proxy_triggers.txt`): +50 for a government of its camp against rebels of the other kind, or against any
      secessionists (`CWP_AI_PLAY_CW_GOVERNMENT`); East +60 for communist revolutionaries against a government outside
      the East (`_CW_REBELS_EAST`); West +30 for non-communist revolutionaries against a communist government
      (`_CW_REBELS_WEST`); +40 where the camp already aids that side through the proxy-war decisions
      (`CWP_AI_PLAY_PROXY_PLEDGE`, civil-war plays only). Rebels are read by `civil_war_origin_country` and their movement type
      (`var:civil_war_type_var`, set for revolutions only), since the camp flag lags a month. CWP makes revolutionaries
      against a recognized government recognized (`cwp_recognition_on_revolution_start`) while secessionists are unrecognized, so vanilla's -25/-50/-100 for
      backing an unrecognized power still applies to secessions only. `strategic_region_scores` +150 for a camp
      leader in a region with a rebel country (indirect: 1.15 interest comes from involvement). The Chinese civil
      war is fought between existing countries (its own journal entry), so these terms do not reach it.
    - Breakaway reabsorption (`cwp_ai_reabsorbable_country` / `_state`): an independent unrecognized country
      bordering root whose `cwp_former_sovereign` is root, or shares a primary culture with root and no longer borders
      the breakaway (a successor: the PRC once the ROC holds only Taiwan); never a Jewish state (Israel thread's
      weights) and never for a colonial metropole. Unverified: whether the PRC still qualifies once the ROC no
      longer exists (a dead former sovereign); the ROC itself is usually in the West camp with TIB and XIN, so the
      camp zero (item 24) keeps it from reabsorbing them. Conquer secret goal +150, and item 23's non-homeland zero becomes x0.7 for those states. Covers
      ROC/PRC toward TIB and XIN and Iran toward AZR and KUR (on top of Iran's history secret goals); later
      secessionist breakaways get it through `cwp_recognition_mark_unrecognized`.
    - Observer log (`cwp_ai_proxy_log`, monthly): globals `cwp_ai_cw_wars`, `_split`, `_rebels_unrecognized`,
      `cwp_ai_cw_west_gov/_west_reb/_east_gov/_east_reb` (leader at war with the rebels / the government, once per
      war) and `cwp_ai_direct_wars` (plus a debug_log line). Targets: West leader on the government's side in about
      half of camp-split civil wars, East leader with communist rebels in a quarter to a third (under 10% against a
      West core government), both leaders opposite under 5%, direct war under 1 in 10 runs, Tibet and East Turkestan
      absorbed by 1960 in 60-70% of runs.
    - Not built (other threads or later): claims for Kashmir, Ogaden, Shatt al-Arab, Aksai Chin (start situation);
      Somaliland and Fezzan unions and colonial wars (decolonization); client bloc entry after a backed rebel wins
      (Cold War); an intervention decision using `join_war` (its behaviour in a revolution war is unverified);
      regional irredentism motive once claims exist.
    - Changed 23 Dec 2026 ([proxy-wars.md](proxy-wars.md)): camp leaders choose their civil wars in `cwp_px.1` instead of the proxy decisions; a shared camp no longer shelters a reabsorbable breakaway; claimants get bolder while a holder is weak (`cwp_rw_window`).
28. Clients beyond the 1946 map (branch `claude/project-thread-ipanep`, 2026-12-19; Eastern Bloc outcome-odds plan,
    item "communism never spreads past the 1946 map"; AAR fresh read B4). The East had no tool for state clients:
    fraternal support funds communists against a government, and economic aid is West-only.
    - New diplomatic action `cwp_cw_technical_assistance` (`cwp_cold_war_client_actions.txt`, loc
      `cwp_cw_client_l_english.yml`): an Eastern-camp major power to a non-communist, non-core government
      (requires approval). Mirrors economic aid (income transfer 25% of the target's tax income, capped at 3% of the
      donor's; 12-month minimum), communist appeal +25% in the target, weekly marker `cwp_cw_east_client`. AI: the
      East leader proposes mostly to non-bloc governments cool toward the West leader; targets accept more when on
      poor terms with the West leader, less when in the West camp or patrimonial (item 26).
    - Client weights (`cwp_ai_camp_client`): a camp leader protects (x`cwp_ai_motive_camp_protect`) and backs in
      plays (+40, `CWP_AI_PLAY_CLIENT`) the states it aids outside its camp (`cwp_cw_east_client` for the East,
      `cwp_cw_aid_recipient` for the West) against the other camp; not in civil wars; the restraint against the other
      camp's core (item 27) is waived for a client (Suez 1956), the one against the other leader is not. A recipient of
      technical assistance counts as Eastern-backed in the proxy-war triggers and map tooltip, and the East's
      arms-to-insurgents decision never targets it.
    - East arms-to-insurgents decision (`cwp_afr_decisions.txt`): ai_chance +5 when a target's insurgents are
      communists fighting it now (the target is still picked at random among eligible governments).
    - Not built: the Cold War camp cache counts only communist states as East, so a Soviet client stays
      non-aligned (Cold War thread's call); PRC's late command economy (econ thread).
29. Technology priorities (branch `claude/project-thread-3si1xz`, 2026-12-23). Every technology had `ai_weight = 1`, so
    the AI's research order was the engine's dice alone.
    - Weight = base (1 ordinary, 1.15 important, 1.3 key; column `ai_weight` of `tools/tech_tree/tree.csv`) x at most one
      preference (column `ai_profile` -> script value `cwp_ai_tech_<profile>`, `cwp_ai_tech_values.txt`) x the pace of its
      era (`cwp_ai_tech_pace_era_N`, generated). The mining technologies carry the same lines by hand; `gen.py --check`
      fails if their pace line is missing.
    - Preferences read regime, strategy, rank and geography, never a date or tag: planned economies lead with heavy
      industry and mining and put consumer goods, finance and electronics lower; export economies and superpowers lead
      with electronics and science; oil exporters with oil; agricultural exporters and large poor countries with farming;
      camp leaders, countries at war and hardline party-states with weapons (missiles most for camp leaders and nuclear
      powers); pacifist or disarmed countries less, smaller countries slightly less; navies by fleet and port.
      A country playing to win against a player drops the regime's own handicaps.
    - Why the pace: the engine divides a weight by the ahead-of-time penalty, but that penalty counts only the
      technology's own category. The military tree has 4 to 7 technologies an era, so any lasting preference for weapons runs
      it far ahead while civilian eras stand still. The pace compares the country's technology count with the number
      of technologies in all earlier eras (0.725 or less: x0.1; 0.95 or more: x1).
    - Order model (`ai-rp-weights/research/model.py` in project files; it rebuilds the engine's formula from the define
      comments, with real 1946 starting technologies, a constant 28,000 points a year for the USA, USSR and Japan and
      18,000 for India, and no technology spread, so read the order and not the years). An early version with
      preferences of 1.5 to 2 and no pace put the superpowers 17 technologies two or more eras ahead by 1980. As built, against
      equal weights: total by 1991 USA 166 (165), USSR 162 (163), Japan 163 (165), India 123 (122); none two eras ahead by
      1980. Transistors: Japan 1954 (1961), USA 1956 (1958), USSR 1956 (1963). Color television: Japan 1961 (1972), USA 1965
      (1970), USSR 1982 (1971). Green revolution in India 1990 (after 1991). Japan holds 19 military technologies in 1991 (35).
      The superpowers' military count hardly changes, because with equal weights the small military tree was already
      researched early; what changes is the civilian order.
    - A poor country far below the count of era 1 and 2 (India starts with 29 technologies) finishes the cheap era 1 ones first.
    - Untested in game. Measure at 1960, 1975 and 1991 against a baseline: technologies per category and era for
      USA RUS JAP HND and an oil exporter; no country two eras ahead in one category; Japan's military technologies with
      spread; superpower GDP ratios unchanged or better.
30. Radicals in event choices (same branch). `ai_avoids_radicals` / `ai_wants_radicals` were `always = no`, so about 390
    options in vanilla events lost their only political weight. This was not only the rebuild: vanilla uses the two
    triggers for the French monarchist journal entry alone, so its other AI countries ignore them too.
    - Now (`cwp_ai_event_triggers.txt`) a government conciliates when it is elected, has a liberal or reforming ruler, is
      shaken (revolution, legitimacy under 25, 15% radicals) or plays to win; it accepts unrest when it is a secure
      repressive regime (hardline planned party-state; unelected with a secret police or a ban on dissent; a
      segregationist settler minority); an unelected government with neither stays neutral. A shaken hardliner conciliates.
      At the 1946 start: USSR, Yugoslavia, Spain, Portugal and South Africa accept unrest; USA, UK, France and Iran
      conciliate; both Chinas and India are neutral. Poland, Romania and Bulgaria count as elected (broad franchise).
    - Most hooks add 10 to a base of 1, so they decide about 90% of cases.
    - Hooks removed where the vanilla meaning was the French republic and not unrest: all 47 of
      `agitators_election_events` (they describe a party's campaign and mostly move its momentum),
      `revolution_pulse_events.9` option b and `.10` (conceding enacts the revolution's law), `coup_aftermath_events.1`,
      `movement_events.13`, `exiles_events.6`, `citizenship_laws.6`, `internal_security_events.6` and the `invite_exile`
      bonus for republicans. Moved to the crackdown option: `revolution_pulse_events.3`, `revolution_pulse1_events.17`.
      Added to `cwp_latam_land.2`. The other CWP events that create radicals keep their own weights, several of them
      tuned to outcome targets.
    - Both triggers ask the scope's `owner`, because some events have a character as root (`jail.1`, fired by an
      interaction): in the run of 24 Dec 2026 the country triggers failed there.
    - Untested in game. Measure: radicals and revolutions per decade against a baseline (fewer in democracies is
      expected; a collapse of revolutions worldwide would mean the conciliating group is too wide).
31. Tiny oil states (same branch, issue 863, 2026-12-23). `ai_strategy_oil_entrepot` for Middle Eastern countries under
    3 million people with offshore oil in the capital's region that trade abroad (`cwp_ai_is_tiny_oil_state`: Kuwait, Bahrain, Qatar and the
    Trucial States at the start). Oil and trade x3; heavy industry, mining and farming x0.25 (on top of the default farming x1.25); light industry x0.5, because
    refineries sit in it (the subsidy list keeps the refineries). The three strategies they could otherwise draw
    exclude them.
    - Before: they could take `ai_strategy_petroleum_export_economy`, written for Iran and Saudi Arabia, which wants
      heavy industry x1.25 and other factories x0.75. In two December runs none passed one oil well by 1991 or had a
      trade centre. Those runs started them on isolationism, which bans trade centres; next-patch starts them on
      protectionism.
    - The larger producers' strategy now wants trade x2.5 (was 1.75), oil or no oil: a well needs tools and engines, and
      automobiles or steel, from abroad, and Saudi trade capacity was full in the 1946 shortage games.
    - It cannot make them rich alone. A well needs 4,000 workers and Kuwait has about 36,000 (economy sprint draft 4), so
      expect a second or third well, not a boom. Foreign workers, concessions and output per worker are that draft's.
    - Branch `claude/project-thread-ipanep`: `TRADE_CENTER_MINIMUM_GDP_MARKET_CAPITAL` 100,000 -> 1,000, for every AI
      country. In three 1991 runs (da73, 9d95, 6b31) Kuwait, Bahrain, Qatar and the Trucial States had no trade centre in any
      yearly save, and after leaving the British market their GDP was far below the vanilla limit (Kuwait 210-400 thousand
      before, 10-60 thousand in the years after; Qatar 1.5-4 thousand), so protectionism alone may not get them one. The runs' isolationism
      would also explain it; which of the two mattered is not separated. Vanilla warns that lower limits cost
      performance; 14 to 21 countries a save sat under 2 million GDP without a trade centre.
    - Same branch: a tiny oil state no longer counts as a patrimonial elite (item 26). Qatar and the Trucial States start
      with landowner and clergy governments and no well, so at independence they would have built at x0.8.
    - Not solved here: about 30 of 52 released countries a run lost more than half their GDP within about two years of
      leaving their overlord, many of them with trade centres.
    - Untested in game. Measure wells, trade centres, trade capacity and population for KUW BHN QAT ABU NEJ against a
      baseline, whether all four hold the strategy at the start (if not, `has_potential_resource` may wait for the offshore
      technology), and that they have enough food.
    - Every strategy the country panel can list now has a name and description
      (`localization/english/cwp/ai/cwp_ai_l_english.yml`, or vanilla's); a new strategy needs both.
33. Colonial powers that never let go (branch `claude/project-thread-ipanep`, 2026-12-24). Colonies' liberty desire wore
    down to under 10 while the AI kept funds and emergencies running over quiet colonies, so no handover ever qualified
    before the tide reached tier 2. New routes to a handover, stances that end, and weights: `decolonization.md`,
    "Neighbors' example, trust territories and stances that end". Untested in game.
34. Superpowers failed tests written for great powers (2026-12-25). Vanilla has no rank above great power, so its
    `country_rank = rank_value:great_power` means "the top rank"; here it left out superpowers. Now `>=`: the reach of
    the `protect` and `dominate` secret goals, hostility toward pariahs (never against the other superpower while
    `cwp_ai_restrained_against` holds), the value of a superpower's obligation, rivalries between two superpowers outside each
    other's region, reluctance to join another country's bloc, bloc mandate progress from
    member superpowers, infamy for threatening a superpower's ships
    (15, was 10), anti-piracy treaties, two leader ideologies, war lobbies. Armed isolationism is closed to them. The rank also gets the two AI lines a great power has.
    - Own camp first: a superpower gains no hostility toward a pariah, nor a rivalry, inside its own Cold War camp.
    - The embassy article keeps vanilla's `=`: it tests the bloc leader, not the host, so `>=` could cost the USA embassies.
    - Left on purpose: `ai_strategy_economic_imperialism` (superpowers always hold global liberalism or international
      socialism, weight 10000), the great power weights inside it and in armed isolationism and colonial expansion,
      the entries that handle superpowers already, and Victorian content (Hawaii, Balkan wars, Rhine, canals, exhibition).
    - Effect expected to be moderate: in the January 1950 save the USA already held `protect` toward 27 countries, Iceland,
      Turkey, Yemen, Peru and New Zealand among them, so `has_strategic_adjacency` reaches much further than next door.
      `dominate` stays closed toward recognized countries outside one's own camp (`cwp_ai_no_hostile_domination`).
    - Who holds the rank varies: see item 35.
    - Untested in game. Measure secret goals of each superpower by kind in 1950, 1955 and 1960 (`dominate` toward
      allies should stay rare; `protect` toward the other camp), plays started by superpowers, and direct USA-USSR wars (none more than before).
35. The USSR rarely reached superpower rank (2026-12-25). The rank needs 20 times the average prestige. Without the power
    bloc branch the USSR never held it in any save read: 14 times the average in January 1950 and 11 in February 1958 (trial
    build 5a096d598), 10 in 1950 and 1958 and 11 in 1962 (60269e37e). In the power bloc branch's test games to 1962 it held the rank
    from about 1947 at 19 to 26 times, through one rule Jack asked for on 12 December: the leader of the Eastern camp gets
    +6% prestige per other communist state, at most +90%, while the Cold War runs. That rule is carried over here alone.
    - Not a guarantee: it needs communist states and an economy. Applied to the trial builds' own numbers, the USSR reaches
      about 22 times the average until 1948 to 1950, then 16 in 1950, 14 in 1955, 18 in 1958 and 20 in 1962 (60269e37e), or
      18 in 1958 (5a096d598): there it would lose the rank around 1949-55 and perhaps not return by 1962. Soviet GDP grew
      14% from 1950 to 1958 in one trial build and 3% in the other, against 30% from 1950 to 1956 in the power bloc branch's
      saves (two different runs). That is an economy matter, and the better lever than a larger bonus.
    - Britain held the rank in one of the two trial runs, from before January 1950 until 13 May 1956, and in none of the
      power bloc saves read. Left alone. (A country keeps its superpower strategy for a while after losing the rank.)
    - Merged with the power bloc branch on 1 January 2027 ([power-blocs.md](power-blocs.md)).
    - Untested in this build. Measure the rank and prestige over average of USA, USSR and Britain every year to
      1962, and whether a country near 20 times flips in and out of the rank.
36. Gulf states and microstates that never got going (branch `claude/project-thread-ipanep`, 2027-01-02). Run 52f082ad3 to
    1991, saves of 1950 to 1991: Kuwait's GDP per head was 80 against India's 901, and 9 of the 22 countries under a million
    people went bankrupt in 1989-90. Untested in game.
    - **Trade in lots too big.** One trade moves `traded_quantity` units, about twice vanilla's. In a market of 100,000 people
      an import of 10 ammunition or 17 clothes drops the price to the floor, so the trade center loses money, lays off, and
      keeps capacity for a single trade. Six saves, own market, regular trading: under 50,000 GDP the median import lost 152 a
      lot and 82% of the centers were under a tenth staffed; above 500,000 GDP it earned 57-59 and 5-17% were. On small-scale
      trading (8 cases under 50,000 GDP) the losers fell from 76% to 38%, but 75% were still as good as empty, so half lots are
      not the cure and quarter lots are a guess from the cause, not a shown one. The AI also kept leaving that method, because the mod had lost vanilla's
      `scoring_override = low_pop_method`. It is back, lots are a quarter (were half), and the AI's limit is 150,000 people
      (`PRODUCTION_METHOD_LOW_POP_THRESHOLD`, vanilla 50,000). Ports had the same override and would have followed, so
      `pm_anchorage` takes the one vanilla gives it; the 9 to 11 AI ports in states under 50,000 people that use it will leave
      it for breakbulk. The limit counts a state's people, so Denmark's Schleswig-Holstein (13 of 148 levels in 1991) and
      Switzerland's Lombardy (5 of 254) trade in quarter lots too. 21 of the 22 start centers on small-scale trading belong to larger states
      and start on regular trading, which the AI chose within years anyway; a player there now starts with it.
    - **No trade center at all** in Qatar, Brunei and the Trucial States from 1962 to 1991; their ports lacked ships 75% short.
      `cwp_ai_small_states_yearly` gives an AI country under 1 million GDP, with its own market and a way to the world, one
      level in its capital. Not under Isolationism.
    - **Oil wells.** In 1956, in the British market, Kuwait's 9 wells (one of them staffed) sold 277 oil a week and it had a GDP
      of 322,000. It left in December 1957: 335,000, then 9,000. In 1962 no well stood: `cwp_ai_empty_building_cleanup` takes
      down state-owned plants that stand empty for three years (likely the cause; no save in between). In 1991 three wells had
      54 workers. A closed well orders no engines, steel or tools and sells too little to fill one lot, so it can't start again.
      One staffed level sells about 285 oil: 8,500 a week at 1991 world prices against inputs of about 2,500 at base prices,
      but 2,900 against 5,200 or more at Kuwait's own, before trade runs. So tiny oil states keep idle wells, and
      `ai_strategy_oil_entrepot` subsidizes rigs and platforms as `should_have` (was `wants_to_have`), which the AI drops when
      money runs out. What makes it affordable is the next point but one: offices took 2,310 of Kuwait's 2,654 a week.
      Qatar and the Trucial States have no well, and this builds them none.
    - **Coast forts.** Vanilla's wish for them doesn't look at money: 2,054 a week for Bermuda with a GDP of 450 a week. Now one
      per 2 million GDP up to 10 million, except at war or on a strait; an independent AI country under 2 million takes down
      what stands.
    - **Offices for 17 institutions.** Every country has 100 bureaucracy and each state 100 tax capacity, enough for a million
      people. But vanilla charges at least 10 bureaucracy for an institution level, however few the people. That is 70 for its 7
      institutions and 170 for our 17, so New Caledonia (100,000 people) used about 180 and paid 4,418 a week for two offices. The
      floor is now 3 (`MINIMUM_INVESTMENT_COST`), for everyone, players too; larger countries pay by population as before. By
      that count 11 of the 17 such countries with offices in 1991 use 50 to 72 (the rest have more levels), and an AI country under 1 million people and 1
      million GDP that uses at most 75 closes its offices and orders none. Above that the game's AI wants spare bureaucracy.
    - **Measure** for KUW QAT BHN ABU BRU TNG BMD BAH FJI NCD SLM MLT in 1956, 1962, 1970, 1991: GDP per head, staff of wells
      and trade centers, trade center income per trade, bankruptcies, bureaucracy (must not go under 0), and whether subsidized
      wells bankrupt Kuwait before they earn, infrastructure and port staff of Bahrain and Qatar. World trade volume and US and Soviet GDP within 5% of 52f082ad3.
37. Kuwait's idle wells (branch `claude/project-thread-ipanep`, 2027-01-02). Run ee82ac86e with item 36, saves of 1947 to 1991:
    no bankruptcy, but GDP per head 92 in 1991 with 3 rigs and 2 platforms at 1% of their staff. Untested in game.
    - **Cause.** Kuwait's GDP was 905,000 in 1957 in the British market and 22,000 a few months after leaving it. Every method
      of an oil rig buys something (tools and engines; vehicles or steel), and a good that is missing from the market costs a
      building 75% of its output (`GOODS_SHORTAGE_PENALTY_MISSING_INPUTS`). At the floor price of 10 a level then earned about
      800 a week against inputs of 4,700. World oil stood at 28 to 30, so a level with all its inputs could earn over 8,000.
    - **Nearly started.** In 1962 the wells made 214 oil, but the trade center had 1 of 5 levels staffed and 10 capacity: 50 oil
      went out, 4 capacity went to imports, and the center lost 381 a week. Its GDP jumped between 30,000 and 240,000 until early 1962,
      then stayed down. `should_have` never subsidized anything there, probably because the AI first wants a tenth of its gold
      reserve filled (`MONEY_SPENDING_MIN_GOLD_RESERVE_FRACTION_TO_ADD_SHOULD_HAVE`) and Kuwait had none.
    - **Who got out.** Brunei, in its own market, through tea plantations, which buy nothing. Bahrain, with the same single well, by
      entering the Soviet market in the 1970s: 5,000 to 514,000. The Trucial States and Bahrain do build wells now that they
      have trade centers (item 36), and were stuck the same way. Qatar was gone by 1962.
      Libya got out too, in its own market: 3 idle rigs in 1962, 49 staffed in 1991.
    - **Fix.** Oil wells have a fallback without inputs, as most other buildings do: `pm_cwp_free_flowing_wells` (70 oil, half of
      rotary drilling, as many workers) and, open only with that one, `pm_cwp_wellhead_delivery` (no trucks or pipes, 500 more
      workers). New wells still start on rotary drilling and trucks.
      `cwp_ai_small_states_yearly` puts the idle wells of a tiny oil state with its own market on them; the AI moves on
      when that pays. The wells earn even at the floor price (about 1,500 a level against wages of 180), so they need no subsidy to
      start. `ai_strategy_oil_entrepot` subsidizes the trade center as `should_have` only: as `must_have` (vanilla's for
      Montenegro) a badly trading center could bankrupt Kuwait.
    - **Limits.** Three wells at the floor price bring Kuwait to about 300 per head; more depends on exports. Trade capacity fits
      Kuwait (5 levels, 500 oil) but not the Trucial States (1 level, 25 oil of about 80). Platforms have no such fallback and stay
      idle. A large producer that runs short of an input may take the fallback for a time.
    - **"No port travel position" lines** in that run (Kuwait, Qatar, Aden, Bahrain, Trucial States): not from item 36. All but one
      came before March 1950, and the ports stand in the saves of 1947, 1950 and 1956. Kuwait was fought over in April 1949, in the war over
      Israel, so its states were probably occupied; the message asks for a state the country controls. Other runs have it for
      other countries at war.
    - **Measure**: oil output, exports and trade center staff of KUW, ABU, BHN in 1962, 1970, 1991, and whether any large producer
      (USA, USSR, GER, NEJ) has more than a few levels on the fallback.

## Workshop AI mods

- Anbeeld's Revision of AI (MIT, last for 1.3.6) switches off vanilla money spending, tax changes
  and production construction (`GOVERNMENT_MONEY_SPENDING_ENABLED = no` and so on) and runs its own
  weekly scripted loop: a budget "health" ladder that sets taxes and wages from surplus, debt and
  weeks of reserves, sizes the construction sector to the private queue plus the pool, and picks
  buildings by profitability. Porting it to 1.15 and CWP's buildings is a large job; take it on
  only if the define-level fixes stop paying off.
- Smart AI Construction halves the pool divisor in `wanted_construction_output` and lowers the
  population and income weights. Private Sector Construction sizes private investment from pool
  income and construction price. Kuromi's AI lowers construction debt tolerance.

## Runs

| Run | Build | Notes |
|---|---|---|
| f30e83cd6 shared | CWP2 bbaffa2b0 + 3 fixes | baseline to 1990 |
| staging 16ccecae3 | integration incl. stage 1 | to 1960: defaults 16 (25 in d84f9452d), USA still ~50% brick (engineer shortage, see F8). Stage 1 landed on CWP2 (627e6205e). |
| ai-base-b5bcea972 | plain CWP2 b5bcea972 | clean baseline to 1962 |
| ai-ebb01b142 (really 9cf3e81e6) | stage 1+2 | to 1962 vs baseline: GDP USA 1336 vs 1252 (+7%), USSR 358 vs 303 (+18%), UK 389 vs 366, Japan 146 vs 132; France 143 vs 221 (lost 8M people to a 1954 split, path noise). US pool 8M vs 616M, USSR debt 60M vs 283M, US construction 2034 vs 1662 levels, defaults 15-17 vs 16-27 (1958-62). Two new log lines fixed in 2940ec183. One game each, so treat as a signal. |

## Scripted button ai_chance (measured)

Probe (test branch, 2026-11-21, 138 AI countries, always-possible one-shot buttons): share that pressed by
10 months / 3 years: ai_chance 1: 33% / 43%; 3: 51% / 70%; 5: 75% / 90%; 10: 93% / 95%; 25 and 50: ~100%.
No hard threshold: the weight acts as a probability per AI evaluation, and evaluations are frequent soon
after a journal entry appears and rare later. A button the AI is meant to press needs ai_chance >= 10
(about 93% within a year), >= 25 to be near-certain; 1-5 fires early or rarely at all.

## Who builds the bomb (19 Dec 2026)

**Replaced on 24 Dec 2026** by yearly odds and real threats: see "Who builds the bomb" in [nuclear-forces.md](nuclear-forces.md). The text below is history.

`cwp_nuc_start_programme_decision` (`common/decisions/cwp_nuclear_decisions.txt`, triggers in `cwp_nuclear_triggers.txt`).
Observer runs: rank (`major_power`, `great_power`) let rich Japan, Italy and Patria Grande in and kept the PRC (minor power by
rank with 600M-1.4B people) and India out. Now: **shown** to a non-subject large state (`cwp_nuc_is_large_state`: major power
or 100M+ people); **possible** with a security motive (`cwp_nuc_has_security_motive`: at war or in rivalry with a nuclear
power; a nuclear power or a large power on our border, outside our bloc and on bad terms; a 200M+ country facing an outside
nuclear power on bad terms; a bloc leader facing an outside nuclear power); the AI weights drop every rank test (the +20
branch needs a large state, the +10 branch only 200M people). AI brakes (weights may encode motives): pacifist motive x0.01
(measured above: weight 1 still fires within a few years, so x0.05 of +20 would not have been enough), non-leader sheltered
by alliance, defensive pact, guarantee or bloc of a nuclear power (and under 200M) x0.05, any state in a nuclear power's bloc
x0.3 (non-proliferation). Targets (`outcome-targets.tsv`): `sys_prc_bomb_1970`, `sys_ind_bomb_1991`, `sys_jap_bomb`,
`sys_ahistoric_bomb`. Untested in game; the check is a run that dumps who starts a programme and when.

Fix-up (19 Dec 2026): the large-state gate shut out Israel, Pakistan and South Africa, so `cwp_nuc_can_start_programme` has a
second route, `cwp_nuc_has_existential_route` (any non-subject state): an existential threat (war or rivalry with an adjacent
nuclear or 3x-larger neighbour, or war/rivalry with two neighbours) plus minimal capacity (`cwp_civnuc_established_var`, a
level-4 university, or GDP 5M). It also satisfies the decision's `possible`. AI weight +8 (moderate, not subject to the
history rule), with the same brakes; Japan is damped by the pacifist motive, and Italy and Patria Grande need an actual
rivalry or war, not just poor relations. The third security-motive clause now needs the large neighbour to be at least 2x
our population and in rivalry or war with us (poor relations alone could have made Bangladesh, Vietnam or Nigeria proliferate).
**Watch `sys_ahistoric_bomb`** in observer runs: a bomb outside USA RUS GBR FRA PRC IND ISR PAK SAF means one of these
clauses is too loose; tighten rivalry or capacity first. Untested in game.

32. Former occupiers and the countries they release (branch `claude/project-thread-6a9yr1`, 2026-12-24; Jack: "Let's
   make sure that Japan and the US don't end up at odds after a successful occupation end"). Seven older test runs, 14
   saves from 1950 to 1962: in three runs the USA held the secret goal *antagonize* toward Japan while relations stood
   at 30 to 90. The engine's reasons "natural enemy" and "natural ally" (75 points) appear exactly when the goal is
   antagonize or befriend, so the goal is the cause. Release takes the country out of the occupier's power bloc, the catalyst
   `catalyst_left_power_bloc` makes the AI choose again, and the bloc bonuses are gone. Of the four security treaties
   signed, three were gone by 1962, with truces that fit a withdrawal right after the ten-year term; which side left
   is not known. Three runs had no treaty.
   Fix, for every occupation that content ends (Japan and the general exit, the FRG, the GDR, Austria, Libya and Somalia through decolonization):
   `cwp_occ_part_as_friends` records the former occupier and sets both AIs' goal to befriend. While
   `cwp_ai_parted_as_friends` holds, neither AI may antagonize, conquer or dominate the other, befriend scores +400,
   and both weigh the pact and the base rights at +50 (`cwp_ai_parted_as_allies`: not for a country released as a
   permanent neutral). It lapses with poor relations, a rivalry, a war, opposite Cold War
   camps, a communist government on one side only, or when the AI plays to win against a player. An occupier short of
   influence now chooses the exit without a security treaty less often. Not covered: a release by hand in the
   diplomacy panel, and saves from before the change.
