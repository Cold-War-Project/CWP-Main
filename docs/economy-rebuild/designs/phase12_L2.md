# L2: output per worker (design for approval, 2026-11-28)

Not built. Made as `AGENTS.md` working rule 6 asks for a change to every economy: three `Plan` agents drafted
independently from one brief (`designs/phase12_L2_brief.md`), a judge that wrote none of them compared them. The
drafts are kept unlabelled in `designs/phase12_L2_drafts/draft_{1,2,3}.md`. This note is the judge's verdict, the
changes it folds in, and the questions for the user. Every number is an estimate from read-only model runs
(`gdp-calibration/` logic on `tools/out/model_gdp_levels.json`), not a run of the chain.

## The problem, as the data shows it

- Value added per filled job is about the same everywhere (USA 11.5, USSR 10.6, Japan 10.0, Britain 10.8 game money
  a year), so a fully employed USA sits at 0.53 of its target.
- **Technology and method tiers do not separate the L2 class in 1946**: the USA has 42 era 1 and 18 era 2
  technologies, the USSR 42 and 16, France 42, 19 and 1 (checked by the judge in `tools/out/owner_techs_1946.json`);
  automation shares are as high in Brazil and India as in the USA; every one of the 708 `building_retail` entries runs
  `pm_open_air_markets` (checked). A multiplier per tier or era lifts the USSR and Japan as much as the USA.
- **A general uplift is absorbed by the money unit**: `plan_levels.py` fixes K so that the median country (weights
  log population) needs no scaling (checked by the judge). What separates the L2 class is **labour scarcity**: its
  buildings offer more jobs than it has workers (USA 1.35 jobs per worker, Argentina 2.13, Switzerland 1.53), and the
  game, like the model, staffs them at workforce / jobs, leaving capital idle.

## The three drafts

| | Draft 1: mechanization | Draft 2: capital deepening | Draft 3: jobs by tier + 1946 technology package + method reset |
|---|---|---|---|
| Carrier | country modifier, `building_group_<bg>_employee_mult` steps, set yearly from the labour reserve; method-ladder throughput from the 1960s tier | country throughput bonus from a labour-scarcity share S above 0.8; re-sized automation steps | fewer workers per level by method tier in the PMs; a chain step moving 1946 entries to the best method the owner can run; a 1940s technology package for 11 countries |
| L2 class within x1.25 (of 17) | 15 (after L3 scales the L2 countries up, US levels x1.55) | 10 (USA 0.74, SWI 0.62, ARG 0.59) | all but SWI 0.79 and NEJ 1.28 |
| Judge's scores (1-5): targets / generality / legibility / no tag or date / system risk / engine risk / cost | 4 / 4 / 5 / 4 / 3 / 3 / 2 | 2 / 4 / 4 / 5 / 3 / 4 / 4 | 4 / 3 / 3 / 2 / 1 / 3 / 1 |

All three recommend **not** running L2 in reverse for the USSR and Japan now (see below).

## Verdict: draft 1, with four changes

**Mechanization under labour scarcity.** Where a country's labour reserve (subsistence, informal and unemployed
workforce over the workforce) is used up, its buildings need fewer workers per level for the same output: the
labour-saving response to scarce, dear labour (the Lewis turning point; the "high-wage economy" argument). It acts on
the binding constraint (idle capital), adds no goods per level, is decided by the simulation, not by tag or date
(France, Japan and later China reach it as their peasants move into jobs; India does not while subsistence is large),
and reads plainly in a tooltip ("Mechanization -54% workers per level: labour reserve 2%; ceiling -55% with
Conveyor Belt"). It is a country modifier, so the AI cannot undo it (V18). After 1946 a method-ladder throughput
from the 1960s tier (+0.20 rising to +1.60) carries growth without the level count exploding.

Changes folded in (the judge's, with their reasons):

1. **One labour-scarcity signal drives both mechanization and a capped throughput bonus (+0.4 at most) on
   manufacturing, urban facilities and power** (from draft 2), so 1946 needs no large L3 scale-up. Judge's run at
   m = 1, no L3 up-scaling, employment factor 0.55 and throughput +0.4: USA 0.93, GBR 1.20, CAN 1.05, AST 1.00,
   SWE 0.95, DEN 0.94, SWI 0.83, ARG 0.76. Draft 1 alone needs the US's scalable levels x1.55 (total x1.33):
   more history levels, rounding jumps, more urbanization and new Urban Center and provider fits.
2. **The controller reads the reserve only**: draft 1's vacancy proxy (a yearly loop over every building) is dropped
   (the pop-loop sector sums already exist in the yearly pass; the unemployed count adds one pop loop, to be timed).
3. **The 1946 start step is computed in game** at `on_game_started` from the same sums (clamped to the technology
   ceiling), not written as a per-tag list from the planner.
4. **V52 is extended to week 1 and year 1**: the AI re-picks methods within months (V18; draft 2's crude test gave
   about x1.27 for every country), so parameters are frozen only after the year-1 comparison. Draft 3's 1946 method
   reset is **not** adopted without the user's word (about x1.4 world output).

**A flaw found by the judge in draft 1**: Industrial Decline fires when a state's manufacturing jobs fall below 0.9
of last year's (`cwp_econ_param_decline_threshold`). Additive steps of -0.05 near the ceiling cut jobs per level by
10% or more in a year (0.50 -> 0.45), so mechanization itself would set off Industrial Decline. Fix: multiplicative
steps (5% of the current factor), or measure decline on levels or offered jobs (question 3).

## Engine names (checked by the judge)

- `building_group_<bg>_employee_mult` exists (`modifier_types_dynamic.md`, child groups in
  `modifier_types_potential.txt`); vanilla uses it (`02_event_modifiers.txt`, `bg_oil_extraction_employee_mult`).
  **Whether it keeps output per level unchanged at full staffing is not known**: V54 below decides it.
- `building_group_bg_manufacturing_throughput_add` is used in the mod already; the urban facilities, power and
  private infrastructure equivalents are in the potential list.
- `add_modifier` with `multiplier = var:` is used by vanilla.

## Interactions (from the drafts, to be measured)

- L3 is rerun after L2 with mechanization and the bonus in the planner's model; several over-built small L2 countries
  are cut (Norway, Chile, New Zealand, Luxembourg, NEJ). Non-L2 countries (USSR, Japan, Brazil, France, India) keep
  their L3 factors in 1946: their reserve is large.
- Supply: about +25-30% world manufactured output in 1946 under the folded design, intermediate demand with it; the
  post-L3 surplus of mined goods (ferroalloys 1.25, coal 1.19, non-ferrous 1.29, industrial minerals 1.38) moves
  towards 1.0; consumer manufactures probably 5-15% cheaper in the first years (estimate). B2B service shares, mining
  inputs, the farm ladder, providers and Urban Center funding are untouched or excluded.
- Construction: Argentina, Kuwait and NEJ reach their targets only with the construction resize (round 3 section A);
  all drafts say that should go first or alongside.

## Order of work (after approval)

1. V52 (Launches 25 rerun) and the construction decision (round 3 A).
2. **V54** on a scratch branch: USA with `building_group_bg_manufacturing_employee_mult = -0.5` and the wheat-farm
   group's: after a month a steel mill's maximum jobs halve, it fills, and output per level is unchanged; child-group
   types display; `multiplier` with a variable works. Fallback if output falls with jobs: the controller drives
   throughput `1/lambda - 1` instead, and L3 cuts levels until jobs fit the workforce.
3. Planner: mechanization and the bonus in `gdp.py` / `plan_levels.py` (grid search; parameters read from the
   generator's table); chain `--dry`.
4. New generator `tools/gen_econ_productivity.py` (script values `cwp_econ_param_mech_*`, the modifier, the yearly
   update hooked into `gen_econ_yearly.py`, the start step, text; a `# cwp_informal hook` adding informal workers to
   the reserve); the method-ladder throughput in `gen_manufacturing.py`.
5. Chain rerun; instrument fields for the reserve, step and bonus; observer runs (three per arm).

## The reverse for the USSR and Japan

Not in L2 (all three drafts and the judge). No simulated signal separates them from countries L3 scales the other way
(Poland, Czechoslovakia), and restoring their levels with a throughput penalty of about -50% would make every factory
pay full wages for half the output. Candidates for later, after 12c: war damage as a 1946 state modifier removed by
reconstruction (construction in the state, not a date), or a Command Economy penalty (a politics decision).

## Decisions (2026-11-28: the user asked the agent to answer with its best judgement; revised after an independent review the same day)

Taken after the second observer run, which changed two premises. The planner now values output at the prices the game
settles at (Q11): there the USA is at 0.62 and Britain at 0.74 of target. And the game's GDP of rich industrial
economies runs above the model at the same prices: by 17% (Britain) and 32% (USA) in February 1946, by **44% and 41%
at year 1**, the year whose prices the planner uses. Those ratios were measured on the history before the Q11 replan
(commit `4e82c7de5`), so they are re-measured on the third run before anything is sized on them. On year-1 figures
Britain may already be near its target in the game (0.74 x 1.44, about 1.07) and the USA at about 0.87.

1. **Draft 1 with the four changes: accepted, with one change named below for the user.** It acts on the binding
   constraint (idle capital in labour-scarce economies), is decided by the simulation and reads plainly. **It changes a
   decided rule:** spec 2.2 (R9-2, G2, decided 2026-11-24) defines L2 as "output per worker by production-method
   tier"; draft 1 replaces that with mechanization under labour scarcity and keeps method tiers only as the
   1960s method ladder, because tiers do not separate the L2 class in 1946 (the USSR and Japan hold the same tiers as
   the USA). **This needs the user's confirmation** (question L2-A) before the spec's record is changed and L2 is built.
2. **Throughput first, levels last, sized on the game's GDP, not the model's.** The capped throughput bonus (+0.4)
   carries 1946; L3 scales the L2 countries' levels up only for what remains (more levels cost memory and urbanization,
   and the Windows crash was traced to memory at this scale). The size of the L2 step is set from the **third run's
   game GDP at year 1 against target**, country by country, not from the model plus an excess factor: that measures
   the output the model misses and the AI's method re-picking together, once, with no double count. If Britain is
   already at target in the game, it gets no L2 bonus. About +25-30% world manufactured output and 5-15% cheaper
   consumer goods are accepted as the order of magnitude, to be re-estimated with the new sizing.
3. **Industrial Decline: multiplicative mechanization steps (5% of the current factor), and decline measured on
   manufacturing employment as FP 16.6 defines it, net of the L2 factor only.** A state's jobs are compared with last
   year's after dividing out the change in its owner's mechanization factor, so L2's own step never reads as decline,
   while automation methods, closures and lost markets still do (FP: automation job losses are the late-game driver).
   Not on levels: Victoria 3 buildings shed workers long before they lose levels, so a levels test would silence the
   decline the FP wants.
4. **Construction first: done** (round 3 A). V52: done (second run). **V54 remains, and blocks the build** (TESTING
   step 17, scratch branch `econ/v54-test`).
5. **The labour-scarcity signal leaves out the unemployed, and has a ratchet.** The reserve is subsistence and informal
   workers over the workforce. Mechanization itself frees workers, and a recession raises unemployment: if the
   unemployed counted, the controller would ease mechanization in a slump and re-tighten in the recovery (a yearly
   swing, and industry "de-mechanizing" in a recession, which no player could read). The factor rises when the reserve
   is below the engage line and falls only when it is above a higher release line [default: release = engage + 5
   points of the workforce].
6. **Switzerland: accepted for now**, re-measured after L2 at the run's prices; researched additions only if it is
   still below 0.8. **Venezuela, Bolivia and Uruguay are not reached by L2**: their gap is value per worker in oil and
   mining, the throughput bonus covers manufacturing, urban facilities and power only, and their subsistence reserves
   are large. Their gap stays open; it goes with the other open items to 12c (a researched look at 1946 oil and mining
   productivity, for the user).
7. **The AI's method re-picking is not modelled in the planner**; it is captured by sizing on the run's game GDP at year
   1 (point 2). **Draft 3's 1946 method reset: no** (about x1.4 world output, and the AI re-picks within months anyway).
8. **L3 cutting over-built small L2 countries: accepted as a rule**; which countries it touches is listed when L2 is
   built (after the Q11 replan Chile is no longer L2 and Norway is scaled by L3, so the drafts' list is stale).
9. **The USSR and Japan: revisit after 12c**, as the judge proposed (war damage removed by reconstruction, or a Command
   Economy penalty); at the run's prices L3 already brings both to 1.00.

Figures quoted earlier in this note (the judge's USA 0.93, Britain 1.20, Switzerland 0.83) are from the base-price
model and are superseded by the sizing of point 2.

Engine names to add when building: `building_group_<bg>_employee_mult` is defined in vanilla for 12 groups only
(manufacturing, agriculture, plantations, mining, logging, fishing, oil extraction, government, infrastructure, service,
rubber, whaling); the urban facilities and power groups need definitions in `cwp_building_modifier_types.txt`. V54
tests the manufacturing and agriculture parents on a child-group building (Steelworks, Wheat Farm); child-group
modifier types (`building_group_bg_heavy_industry_employee_mult`) are not tested and not relied on.

## Questions for the user (answered above)

1. Accept draft 1 with the four changes (mechanization plus a capped throughput on one labour-scarcity signal, a
   reserve-only controller, the start step computed in game, V52 at week 1 and year 1)?
2. How should 1946 be shared between more L3 levels and throughput (more levels: memory and urbanization; more
   throughput: more input demand per level)? Either way, accept about +25-30% world manufactured output and a
   5-15% fall in consumer-goods prices in the early years?
3. Industrial Decline: multiplicative mechanization steps, or measure decline on levels or offered jobs?
4. Resize construction first (round 3 A)? L2 also waits for V52 and V54.
5. Switzerland stays at about 0.80-0.83 under every draft: accept, or researched additions (finance, watchmaking,
   chemicals)? The same holds for Venezuela, Bolivia and Uruguay from round 3, where the researchers found the
   remaining gap is value per worker in oil and mining.
6. Model the AI's method re-picking in the calibration (V52 at year 1); is draft 3's 1946 method reset wanted at all?
7. Accept L3 cutting the over-built small L2 countries (Norway, Chile, New Zealand, Luxembourg, NEJ)?
8. The USSR and Japan: revisit after 12c, as above?
