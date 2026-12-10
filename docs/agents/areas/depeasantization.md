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
- `state_pop_qualifications_mult` multiplies every profession's growth.
- `can_always_hire` (peasants, laborers, soldiers, slaves in vanilla) lets the profession hire without a stock.

## The rule

1. **Carrier: `state_pop_qualifications_mult`**, one term per source.

   | Source | Value | Where |
   |---|---|---|
   | base | -0.75 | `REPLACE:base_values`, `common/static_modifiers/zz_vanilla_static_modifiers.txt` |
   | Schools | +0.10 a level | `institution_schools` modifier, `common/institutions/00_institutions.txt` |
   | Administration | +0.05 a level | `institution_administration` modifier |

   Levels clamp to 5, so g runs -0.75 (neither) to 0 (both at 5, today's speed). CWP2's positive PM and decree
   sources (`07_government.txt`, social-mobility decrees) stack on top; there are no negative sources, so the sum
   never falls below -0.75. D3: it slows every pop's skilled qualification in low-capacity states, not only peasants'.

2. **Laborers** (`common/pop_types/laborers.txt`): `can_always_hire` removed; `qualifications` block:
   - peasant candidates: `16 x (0.2 + literacy)`, so the live rate is 0.0003 x 16 x (0.2 + L) x f of workforce a month
     (f = 1 + g). At f = 1, L 0.45 gives 3.7% a year and L 0.08 gives 1.6%;
   - every other pop: 1200 (0.0003 x 1200 = 0.36 of workforce a month at f = 1, so about 3 months to a full stock,
     about 11 months at f = 0.25; unemployed or demoted pops of other types re-enter laborer work over that time).

3. **Startup repair** (`common/on_actions/cwp_peasant_mobility_on_actions.txt`). `on_game_started` sets global
   `cwp_dp_start` = 3; each monthly pulse counts it down and removes it at 0. In the laborer block, peasants read
   `cwp_dp_start >= 2` as RESET (add -3400, about -1.02 x workforce, removing the carried-over stock) and
   `cwp_dp_start` = 1 as REFILL (`120 x 16 x (0.2 + L)`, one pool-sized grant: about 37% for L 0.45, 6% for L 0.08).
   The start value 3 makes the order of the monthly update and the pulse irrelevant. Peasant-to-laborer hiring is shut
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
| S (`state_pop_qualifications_mult`) scales growth | the rule above |
| S fails, T passes | replace the S lines with the five `country_qualification_growth_{violent_hostility,cultural_erasure,open_prejudice,second_rate_citizen,full_acceptance}_mult`; base VH -0.45, CE -0.65, OP -0.75, SRC -0.75, FA -0.75 (keeps base plus the citizenship tier at -0.95 or higher, `00_citizenship.txt` VH -0.5, CE -0.3, OP -0.1); Schools +0.10 and Administration +0.05 on all five |
| neither | v1-style script-only factor, clamped 0.25-1, multiplied into the laborer peasant branch and the skilled branches |
| negative add does not lower the stock, or the gate does not bind | rate rule only: keep the carrier, keep `can_always_hire` on laborers, drop the laborer `qualifications` block and the on_actions file |
| H1 instead of H1' (seed formula honoured) | replace reset and refill with `if = { limit = { has_game_started = no is_pop_type = peasants } add = literacy formula }`; drop the on_actions file |

## Probe results

Not yet run. The probe kit (control, then a staged arm, to 1946.7.1) is queued as cwp-vic job `depeasant-v2-lc`;
results go in this table.

| Probe | Question | Result |
|---|---|---|
| P0 | H1' (carry-over) or H1 (seed formula)? | |
| P1 | does a negative add lower the stock? | |
| P3 | does removing `can_always_hire` bind? | |
| P2-cal / P4 | formula live at 0.0003 x F? do hires consume the stock? | |
| P-S | is `state_pop_qualifications_mult` a growth multiplier? | |
| P-T | do the five tier keys scale growth? | |
| P5 | new error lines | |

## Knobs (one at a time)

- the laborer peasant 16 (range 12-20) for the peasant exit;
- the base -0.75 (to -0.90, with Schools +0.12 and Administration +0.06) if PRC or India drain too fast;
- the refill 120 (1920 = 120 x 16; down to 0) if the early USSR/Japan drain is too fast.

## Pass lines (4-run 1946-1991 batch)

USSR 12-35% subsistence in 1980, PRC 55-85%, India at least 65%, Brazil 15-45%, Japan at most 30% in 1965 and at
most 15% in 1975, US and GBR GDP within +-3% of control. Expected paths: RUS 72 / 50-58 / 25-32 / 20-27% (1946, 1960,
1980, 1991); PRC 95 / 85-90 / 70-80 / 62-72. Compare slopes, not levels, for countries whose start data is off (HND,
USA). Never compare RUS/PRC/ROC tag totals between short runs: the Soviet withdrawal from Manchuria moves about 23M
peasant workforce at a random time (use fixed state sets).

## Institution terms (for TFP to avoid double counting)

| Term | Value | Only place |
|---|---|---|
| base qualification growth | -0.75 | `base_values.state_pop_qualifications_mult` |
| Schools | +0.10 a level | `institution_schools.modifier.state_pop_qualifications_mult` |
| Administration | +0.05 a level | `institution_administration.modifier.state_pop_qualifications_mult` |

All act on qualification speed (who may take which job), not output per worker.

## Interaction with the subsistence ceiling ([subsistence.md](subsistence.md))

The ceiling is the pull (subsistence income held below the lowest wage), the gate is the friction (how many may
take a wage job). The ceiling's pass also stores `cwp_subs_pn` / `cwp_subs_tn` for the AI score.

## Risks

- R1: the carrier acts at seed and starves poor countries' skilled staffing; response: apply S from the end of
  `cwp_dp_start` through a flag-gated static modifier rather than `base_values`.
- R2: removing `can_always_hire` blocks unemployed laborers, and non-peasant pops re-enter laborer work slowly in
  low-capacity states (about 3 months at f = 1, about 11 at f = 0.25). The P7 laborer-unemployment reading decides
  whether the 1200 gets raised.
- R3: one to two months with no peasant hires at the start (accepted; US/GBR GDP 1947 within 1% of control).
- R4: institutions saturate by about 1980; knob base -0.90.
- R5: investors build what they cannot staff (watch unstaffed share).
- R6: migrants and demobilised pops born as laborers carry stock into peasants (accepted).
