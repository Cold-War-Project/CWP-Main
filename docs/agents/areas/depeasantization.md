# Depeasantization v2: peasant mobility gated by state capacity (lever 2)

Branch `econ/depeasantization-v2`, built on `origin/CWP2`. Spec: the judged v2 plan of the long-term economy
program (JUDGED.md, 10 Dec 2026, in the economy audit follow-up reports on Forge, not in the repo), a merge of two
independent plans. It replaces v1 (`econ/depeasantization`, script-only modifier). One rule for every country, no
per-country terms, no dates.

## The problem

Peasants and laborers both carried `can_always_hire = yes`, and laborers had no `qualifications` block, so any
building could hire a subsistence peasant as a laborer at once, limited only by the buildings' hiring rate and the
wage gap. In run 1 the USSR was 5.6% subsistence in 1980, Brazil 0.1% and the PRC 32%. Historically the speed of
leaving the land followed schooling and administration, and India stayed about two-thirds agricultural into the
1990s.

v1 gated peasants with a script-only factor and a laborer formula of 16 x factor. Its load check found peasants
already holding a full laborer qualification stock, so the gate was open for about a decade whatever the rate.

## What the engine does (H1', the diagnosis)

- `DEFAULT_POP_TYPE = "laborers"` (vanilla `00_defines.txt`): history pops (`common/history/pops`, no `pop_type`
  lines) are created laborers. Setup then turns most of them into peasants, and the laborer stock (type index 8 in the
  save) carries over at about 100% of workforce. Vanilla laborers have no `qualifications` block, so the baseline
  never showed an index 8.
- A pop type's `qualifications` value is evaluated per candidate pop; the stock grows monthly by
  `QUALIFICATIONS_UPDATE_FACTOR` (0.0003) x formula x workforce, capped at the workforce.
- The five `country_qualification_growth_<tier>_mult` keys (T) multiply every profession's growth by citizenship tier, additive with the tier's own value in `00_citizenship.txt` and floored at 0 (probe P-T; `state_pop_qualifications_mult`, S, scales growth the same way but stacks with the tiers and zeroes discriminated pops, see the results table).
- `can_always_hire` (peasants, laborers, soldiers, slaves in vanilla) lets the profession hire without a stock.

## The rule

1. **Carrier T: the five citizenship-tier keys** (`country_qualification_growth_{violent_hostility,cultural_erasure,open_prejudice,second_rate_citizen,full_acceptance}_mult`, country scope, `modifiers.log`). One term per source, per tier:

   | Tier | base (`REPLACE:base_values`, `zz_vanilla_static_modifiers.txt`) | Schools a level | Administration a level | tier value in `00_citizenship.txt` |
   |---|---|---|---|---|
   | Violent Hostility | -0.45 | +0.06 | +0.03 | -0.5 |
   | Cultural Erasure | -0.65 | +0.09 | +0.04 | -0.3 |
   | Open Prejudice | -0.75 | +0.10 | +0.05 | -0.1 |
   | Second-class Citizen | -0.75 | +0.10 | +0.05 | 0 |
   | Full Acceptance | -0.75 | +0.10 | +0.05 | 0 |

   Levels clamp to 5, so each tier's key runs from its base to 0 (5 Schools and 5 Administration, today's speed; each tier's levels sum to minus its base, so full capacity does not overshoot). The tier keys add into one multiplier with the pop's tier value and the state-level S sources, `1 + S + tier`, floored at 0 (probe P-S/P-T). The bases for the two discriminated tiers are smaller so base plus tier stays at -0.95 or higher; a flat -0.75 would put Violent Hostility and Cultural Erasure pops at zero growth until capacity rises. CWP2's positive state-level S sources (government PMs up to +0.45 in `07_government.txt`; decrees: social mobility +0.15 (`REPLACE` in `zz_vanilla_decrees.txt`), its tsarpoints variant +0.3, the CWP science city decree +0.2). `law_multicultural` carries no tier keys; the other five citizenship laws carry the three tier values above still add on top. D3: the carrier slows every pop's skilled qualification in low-capacity states, not only peasants'.

2. **Laborers** (`common/pop_types/laborers.txt`): `can_always_hire` removed; `qualifications` block:
   - peasant candidates: `16 x (0.2 + literacy)`, so the live rate is 0.0003 x 16 x (0.2 + L) x f of workforce a month
     (f = 1 + g). **L is the engine's pop `literacy_rate`, the literate share of the pop's WORKFORCE, not of workforce
     plus dependents; it runs about 1.5-2x the country literacy the design (JUDGED section 3.1) used.** Stage 2
     measured the start values: HND (f 0.35, L 0.16) about 0.7% a year; PRC (0.40, 0.14) 0.8%; MEX (0.70, 0.57) 3.1%;
     ITA (0.95, 0.71) 5.0%; RUS (1.00, 0.90) 6.4%, against the 3.7% the design assumed at L 0.45. The live rate is
     about 1.2x the design in illiterate countries (HND, PRC) and 1.6-1.7x in literate ones (RUS, MEX, ITA). The fitted
     growth per unit of multiplier is 0.19 + 0.93 L, matching the design form 0.2 + 1.0 L once L is per workforce;
   - every other pop: 1200 (0.0003 x 1200 = 0.36 of workforce a month at f = 1, so about 3 months to a full stock,
     about 11 months at f = 0.25; unemployed or demoted pops of other types re-enter laborer work over that time).

3. **Startup repair** (`common/on_actions/cwp_peasant_mobility_on_actions.txt`). `on_game_started` sets globals
   `cwp_dp_start` = 3 and `cwp_dp_reset`; each monthly pulse counts `cwp_dp_start` down. At 1 it swaps `cwp_dp_reset` for
   `cwp_dp_refill`, and at 0 removes both. In the laborer block, peasants with `cwp_dp_reset` get RESET (add -3400, about
   -1.02 x workforce, removing the carried-over stock) and with `cwp_dp_refill` REFILL (`120 x 16 x (0.2 + L)`, one
   pool-sized grant at f = 1: 0.0003 x 1920 x (0.2 + L), scaled by the carrier multiplier, so a low-capacity state gets
   proportionally less; measured pool as stock / workforce: RUS 0.61 (design assumed about 0.37 at L 0.45), JAP 0.67,
   ITA 0.64, MEX 0.32, PRC 0.08, HND 0.08; the pool is larger than the design by the same literacy-per-workforce
   factor as the rate). The block reads the two flags with `has_global_variable`,
   the form the probe proved in a pop formula; no variable comparison is made in pop scope. The start value 3 makes the
   order of the monthly update and the pulse irrelevant and covers the February skip (the engine's 30-day update cycle
   gave about 10% of pops no update in February), so never shorten the reset to one month. A few pops can get two refill
   updates in March; accepted. Peasant-to-laborer hiring is shut
   for about one to two months at the start (risk R3, accepted).

   This is an engine-initialisation repair, not scripted history: it is keyed to the lifecycle, never to a date or
   tag, applies to every peasant pop in every country, and its end state is the general rule's own formula (the
   refill gives each pop the pool the engine's 60-month seed would have given for its literacy and its country's
   capacity). Reversal (D1): delete the on_actions file and the first two branches of the laborer block; the gate
   is then open for about a decade.

4. **AI** (`common/ai_strategies/00_default_strategy.txt`, `institution_scores`): Schools +50 and Administration +30
   while `cwp_ai_state_affordable = yes` and `cwp_peasant_mobility_ai_subsistence_share` > 0.3; Schools another +30
   (+80 in all) while the share is > 0.5. The share is subsisting peasants' workforce over the country's whole
   workforce, from `cwp_subs_pn` / `cwp_subs_tn`, stored by the subsistence ceiling's pass
   (`cwp_subsistence_ceiling_country`). No AI weight for hereditary-to-appointed bureaucracy law reform.

5. Not ported from v1: the script-only modifier type, `cwp_peasant_mobility_factor`, and the machinist, clerk and
   farmer factor branches (the carrier scales them).

## Fallbacks (picked by the probe; decision rules in the probe README)

| Probe outcome | Ship |
|---|---|
| T (the five tier keys) scales growth | the rule above (shipped; the probe passed T and S both, and S zeroes discriminated pops) |
| S (`state_pop_qualifications_mult`) instead | one line in `base_values` (-0.75), Schools +0.10, Administration +0.05; kept as an alternative only if Jack accepts a zero-growth ceiling for Violent Hostility and Cultural Erasure pops at low capacity |
| neither | v1-style script-only factor, clamped 0.25-1, multiplied into the laborer peasant branch and the skilled branches |
| negative add does not lower the stock, or the gate does not bind | rate rule only: keep the carrier, keep `can_always_hire` on laborers, drop the laborer `qualifications` block and the on_actions file |
| H1 instead of H1' (seed formula honoured) | replace reset and refill with `if = { limit = { has_game_started = no is_pop_type = peasants } add = literacy formula }`; drop the on_actions file |

## Probe results

Probe `depeasant-v2-lc` (control, then a staged arm, to 1946.7.1), graded 12 Dec 2026 (the original reader had bugs; the
graded values are below). It ran on bare CWP2 plus an overlay, so it says nothing about this branch's files; the
stage-2 load check is the first run that loads the branch.

| Probe | Question | Result |
|---|---|---|
| P0 | H1' (carry-over) or H1 (seed formula)? | **H1'.** Peasants' laborer stock / workforce is 1.000 at 1946.2.1 (the reset began at the 2.1 pulse, so no update had run yet). |
| P1 | does a negative add lower the stock? | **Pass.** Median 0.000 at 3.1. But 8.8% of peasant workforce (209 pops) kept its full stock: those pops got no qualification update in February (see "February skip"). |
| P3 | does removing `can_always_hire` bind? | **Binds, marginally** (arm / control about 0.13-0.22 where the stock was emptied, 0.51 where it was not); the snapshot is noisy (0.57 before the reset). Ship the gate; stage 2 confirms with a Spearman by f over several saves. |
| P2-cal | formula live at 0.0003 x F? | **Pass.** Per-pop April growth 0.0300 x (1 + mS): 0.0307 at mS 0. `has_global_variable` works in the pop formula. |
| P4 | do hires consume the stock? | **Inconclusive; keep F = 16.** The through-origin slope mixes non-hire losses (372 pops kept stock proportionally) with hires (16 pops, 120k workforce, went to 0). |
| P-S | is `state_pop_qualifications_mult` a growth multiplier? | **Pass, additive with the tier keys, floored at 0.** Primary-culture pops 0.998-1.007 median of expected. But Violent Hostility and Cultural Erasure pops go to 0 growth under -0.75 (1.9% of growing peasant workforce, 0.0% under T). |
| P-T | do the five tier keys scale growth? | **Pass, additive.** Median 1.000 (primary-culture pops over 1k), 0.998 (over 100k); the additive model beats the multiplicative one (1.019 against 1.262). |
| P5 | new error lines | **Not a branch result.** The two lines were overlay artefacts (a never-read global, and the probe's `effect` replacing vanilla's `on_monthly_pulse` effect). |

Stage-2 load check (12 saves, graded 13 Dec 2026): fit to ride Set C, no game-file fix needed.
- Reset PASS (median 0.000 at 2.1 and 3.1). Refill PASS (per-state median 1.008, 93% of states within 0.7-1.3; about 6% of workforce got a double refill update, accepted).
- Carrier T PASS: growth is proportional to 1 + mS + mT_tier for every tier and capacity level (measured over expected about 0.9 everywhere, not a carrier effect). Tier keys at 5/5 equal the law value exactly, today's speed. No country starts above level 5; if a later source raises the institution cap past 5 the tiers would overshoot.
- Zero growth PASS (under 0.001%). Skilled seed PASS (machinists 0.996 against 0.997). Laborer unemployment in poor countries does not rise against the control, so R2 gives no case to raise the 1200.
- Errors: no line names a branch file. Add `agitators_election_events.txt` (`agitator_scope`) to the known-flaky list beside `ip4_election_rigging`.
- The 3-7 month Spearman of f against hires was a measurement artefact (the control scores 0.17; `employee_transfers` is a snapshot); nothing binds yet in any country (world peasant laborer stock 188M at 4.1, 196M at 7.1). It is replaced by the binding read in Set C reads below.
- Calibration finding: the literacy-per-workforce point under "The rule", item 2.

Findings that shaped the build:
- **Tier stacking.** S and T add into one multiplier with the acceptance tier value (`1 + mS + tier`, floored at 0), so the
  tier stacks with a flat S. This refuted the original "S has no tier interaction" assumption and is why the carrier is T
  with per-tier bases and per-tier institution bonuses.
- **February skip.** About 10% of pops got no qualification update over 1946.2.1 to 3.1 (about 0 growth that month, normal
  in every other month; the same pops in the control), consistent with a 30-day rolling update that misses the slots past
  day 28. The countdown starts at 3 so January and February both reset.

## Knobs (one at a time)

- the laborer peasant 16 (range 12-20) for the peasant exit; the live rate is already 1.2-1.7x the design (item 2 of the rule); default is to ride at 16, and 12 with the refill 1440 is the move only if the pre-registered Set C trigger fires;
- the tier bases (a flat -0.75 for the three undiscriminated tiers; to -0.90 with Schools +0.12 and Administration +0.06 there, and scale the two discriminated tiers by the same factor) if PRC or India drain too fast;
- the refill 120 (1920 = 120 x 16; down to 0; 1440 = 120 x 12 when F is 12) if the early USSR/Japan drain is too fast.

### Pre-registered Set C trigger

If the USSR is under 12% (subsistence share, as defined in JUDGED-2: subsisting peasants' workforce over the
country's whole workforce, the `cwp_subs_pn` / `cwp_subs_tn` quantity, on the pass line "USSR 12-35% in 1980") in 1980
or Mexico's agrarian share ((peasants + farmers) / workforce) is under 15% in 1970, cut F 16 -> 12 and the refill
1920 -> 1440.

## Set C reads

- **Binding, by f group** (replaces the Spearman): peasants' laborer stock / workforce each year, the year it first
  falls below 0.02, and net peasant workforce change (branch minus control) per decade on fixed states. Do not use
  `employee_transfers` snapshots.
- **Mexico (D24):** agrarian share ((peasants + farmers) / workforce) in 1950, 1960, 1970, 1980 and 1991 next to
  peasants' laborer stock / workforce on the same dates, against 1daa (42% to 7% by 1970) and the control arm. Stock
  near 0 while the share still falls fast: the rate is the lever (F 16 -> 12). Stock above 0.1 while the share
  collapses: the gate is not binding and the cause is demand or the economy path, not this lever. Read MEX Schools and
  Administration levels (3/3 at start) and SoL with it.
- **Bound:** with hiring unlimited, the pool (about 13 points of total workforce) plus a carrier at 3-6% a year leaves
  MEX peasants near 10% of workforce by 1970 at F 16, 14-15% at F 12. The lever can slow Mexico against 1daa but
  cannot hold it near its historical 40% agricultural employment; if D24 needs that, it is not this lever.
- **AI institution paths:** Schools and Administration for PRC, HND, BRZ, MEX, IDS and EGY under the +50/+30/+80
  scores, read with lever 5 (command bureaucracy) and the budgets of `cwp_ai_state_affordable` countries; R4: is f near
  1 everywhere by about 1980.
- **Unstaffed jobs:** machinists, clerks and engineers unstaffed share in low-capacity states (R1, via econ_bench),
  and unstaffed laborer jobs against the control (R2 and R5 over decades).

## Pass lines (4-run 1946-1991 batch)

USSR 12-35% subsistence in 1980, PRC 55-85%, India at least 65%, Brazil 15-45%, Japan at most 30% in 1965 and at
most 15% in 1975, US and GBR GDP within +-3% of control. Expected paths: RUS 72 / 50-58 / 25-32 / 20-27% (1946, 1960,
1980, 1991); PRC 95 / 85-90 / 70-80 / 62-72. Compare slopes, not levels, for countries whose start data is off (HND,
USA). Never compare RUS/PRC/ROC tag totals between short runs: the Soviet withdrawal from Manchuria moves about 23M
peasant workforce at a random time (use fixed state sets).

## Institution terms (for TFP to avoid double counting)

| Term | Value | Only place |
|---|---|---|
| base qualification growth, per tier | -0.45 / -0.65 / -0.75 x3 | `base_values.country_qualification_growth_<tier>_mult` |
| Schools | +0.06 / +0.09 / +0.10 x3 a level | `institution_schools.modifier` |
| Administration | +0.03 / +0.04 / +0.05 x3 a level | `institution_administration.modifier` |

(Order: Violent Hostility, Cultural Erasure, then Open Prejudice, Second-class Citizen and Full Acceptance.)

All act on qualification speed (who may take which job), not output per worker.

## Interaction with the subsistence ceiling ([subsistence.md](subsistence.md))

The ceiling is the pull (subsistence income held below the lowest wage), the gate is the friction (how many may
take a wage job). The ceiling's pass also stores `cwp_subs_pn` / `cwp_subs_tn` for the AI score.

## Risks

- R1: the carrier acts at seed and starves poor countries' skilled staffing; response: apply the tier bases from the end of
  `cwp_dp_start` through a flag-gated static modifier rather than `base_values`.
- R2: removing `can_always_hire` blocks unemployed laborers, and non-peasant pops re-enter laborer work slowly in
  low-capacity states (about 3 months at f = 1, about 11 at f = 0.25). The P7 laborer-unemployment reading decides
  whether the 1200 gets raised.
- R3: one to two months with no peasant hires at the start (accepted; US/GBR GDP 1947 within 1% of control).
- R4: institutions saturate by about 1980; knob base -0.90.
- R5: investors build what they cannot staff (watch unstaffed share).
- R6: migrants and demobilised pops born as laborers carry stock into peasants (accepted).
