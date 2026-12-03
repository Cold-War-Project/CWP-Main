# Subsistence income ceiling (P1-1)

Branch `econ/subsistence-ceiling`. Spec: the judged P1-1 plan (econ audit follow-up, 2026-12-03). Approved by Jack
("very important"), with the constraint "no radical swamp".

## The rules

1. **Ceiling.** In every market, subsistence peasants are held at least `cwp_subsistence_margin_levels` (1) wealth
   level below the market's lowest wage pops: P <= W_low - 1, with P and W_low workforce-weighted mean **wealth**
   (not money, not SoL; see "The controller"). Where the cap does not bind, the land law's income stands. The
   controller only cuts; it never raises income. One rule for every market.
2. **One income PM.** Exactly one PM per subsistence building sets `building_subsistence_output_add`: the land-law
   PM in `pmg_serfdom_building_subsistence_*`. The five `pm_base_building_subsistence_*` PMs carry none. So
   homesteading *replaces* the base income (4 units) instead of adding to it (was 3 + 4 = 7).
3. **Units by land law:** 4 under homesteading and peasant proprietorship, 3 under every other law (serfdom-type laws
   keep 3, Jack's D2). Check: `python3 -I tools/subsistence/check_income.py`.
4. **Own produce counts toward SoL.** Peasants in subsistence buildings get +3.5 SoL
   (`building_group_bg_subsistence_{agriculture,ranching}_peasants_standard_of_living_add` in `base_values`). This is
   the radical counter. It is SoL only: hiring compares wages, so it does not hold peasants on the land.
5. **A pop type starts at its income-implied wealth.** Peasants `start_quality_of_life` 5 -> 3, so start SoL is
   3 + 3.5 = 6.5, on the predicted path: no SoL fall in 1946.

## Numbers

| | CWP2 before | This branch |
|---|---|---|
| Income units: tenant, commercialized, collectivized | 3 (base PM) | 3 (`pm_serfdom_no`) |
| Homesteading | 3 + 4 = 7 | 4 |
| Serfdom, manorialism, latifundias, expanded latifundias, peasant proprietorship | 3 (base PM; land-law PMG empty) | P0-3's PM: 3 / 3 / 3 / 3 / 4 |
| Income where the cap binds | land law's | cut until P <= W_low - 1, at most -70% (14 steps of 5%) |
| Peasant start SoL | 5 | 3 + 3.5 |

**Derivation of +3.5** (both plans' SoL model: one wealth level is about 8.5% more income, from the buy packages;
wages target 0.85 of the expected-SoL package, `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR`): the lowest wage pops sit
near E + ln(0.85) / ln(1.085) = E - 2.0, and where the cap binds peasants sit 1 to 2 levels below them (margin plus
deadband), so at E - 3.0 to E - 4.0. +3.5 puts their SoL at E +0.5 to -0.5. If the define, the margin or the
deadband changes, recompute and change both.

**Read the radical counter and the ceiling together.** The ceiling reads `wealth`, so the +3.5 SoL does not feed back
into it; but in the long run peasant radicalism follows SoL = wealth + 3.5, and wealth follows the lowest wage. If
wages of the lowest pops fall (or rise), peasant SoL moves with them, 1-2 levels + 3.5 apart. Judge the A/B on both:
the ceiling gap (econ_bench) and peasant SoL / radicals (probe).

Predicted 1946.10-1947.6 (model, not measured): peasant SoL India ~5.5, China ~6.1, Egypt ~6.1, Brazil ~7.0,
Indonesia ~5.5, each about 0.2 over expected; national radicals within +1 pp. The main political cost is fewer
loyalists and lower peasant political strength (follows wealth, not SoL): Rural Folk clout falls in poor countries.
Measured first, decided after (Jack's D4).

Measured without the ceiling (CWP2 p0-parity observer save, 1947.3, econ_bench): gap P - (W_low - 1) is +5.7 in
India, +2.3 ROC, +4.6 PRC, +4.7 Brazil, +6.6 Egypt, +0.7 USSR, -1.9 in the US market (with Japan), -5.0 UK. So the
ceiling binds in the poor markets (about 4-10 steps at steady state) and not in the rich ones.

## The controller

Script has no wage trigger: the building trigger `earnings` is annual earnings per employee (productivity), not a
wage (1.15.3 script_docs), and nothing reads a state's or market's wage. So the controller compares the pops' own
outcome, **wealth**, which follows income in both groups and has no unit to calibrate. It reads `wealth`, not
`standard_of_living`, so the +3.5 own-produce SoL does not feed back into it.

| File | What |
|---|---|
| `common/on_actions/cwp_subsistence_on_actions.txt` | Chained into `on_monthly_pulse_country` (before 1947.1.1) and `on_half_yearly_pulse_country` (from 1947.1.1); runs for countries that own their market |
| `common/scripted_effects/cwp_subsistence_effects.txt` | `cwp_subsistence_ceiling_market` (market owner: one pass over the market's pops, the gap, the market's steps), `cwp_subsistence_ceiling_apply` (state: steps and modifier) |
| `common/scripted_triggers/cwp_subsistence_triggers.txt` | `cwp_subsistence_wage_job_building`, `cwp_subsistence_wage_pop` (W_low), `cwp_subsistence_peasant_pop` (P) |
| `common/script_values/cwp_subsistence_values.txt` | Margin, deadband, step, guard, minimum wage workforce, run limits, pop weights |
| `common/static_modifiers/cwp_subsistence_modifiers.txt` | `cwp_subsistence_ceiling`: `building_subsistence_output_mult = -0.05` a step |

- **W_low:** workforce-weighted mean wealth of employed laborers, machinists and farmers that are lower strata under
  their country's social hierarchy (farmers only under the Edo hierarchy), working in a wage job: not subsistence,
  not government-funded (government, research institutes, public infrastructure and construction, military, WMD),
  not monuments, canals or owner buildings. All ownership types count, so command economies get a ceiling too.
  Clerks and slaves are not counted.
- **P:** the same for peasants working subsistence buildings.
- **No wage market, no ceiling:** fewer than `cwp_subsistence_min_wage_workforce` (20 thousand) counted wage
  workers in the market, or no subsistence peasants: W_low and P are stored as 0 and the steps release.
- **Gap** = P - (W_low - 1). Tighten while gap > 0, release while gap < -1 (one level of deadband): one step per
  whole level of gap, at least one; one wealth level is about 1.7 steps of income, so it under-corrects and the lag
  of wealth behind income does not overshoot.
- **Rate:** at most 4 steps a month tightening until 1947.1.1 (no market loses more than 20% of subsistence income
  in a month), releasing at once in 1946; from 1947 at most 2 steps a half-year either way. Steps stay in 0..14
  (the famine guard: at most -70% of the land law's income).
- **One ceiling per market:** the steps are the market's (`cwp_subs_mkt_step` on the owner); every state of the
  market with subsistence buildings gets them (`cwp_subs_step`, the modifier). A state that changes market takes the
  new market's steps at its next run.
- **Cost:** one pass over the market's peasant, laborer, machinist and farmer pops a run (market -> countries ->
  states in the market -> pops), not per building.
- **Variables:** `cwp_subs_w_low`, `cwp_subs_p`, `cwp_subs_mkt_step` on the market owner; `cwp_subs_step` on states.
  econ_bench reads them (from the country that owns the market: a country that owned a market and joined another
  keeps stale variables until the new owner's run clears them).

**First measurement (startup check, 1946.2.1 / 1946.3.1 saves, commit 7755e8f12).** The first runs tightened 4
steps a month in the poor markets (China ROC, PRC, Japan, Brazil, Egypt, Indonesia, Spain, Yugoslavia, Romania,
Turkey: gap +4 to +10 levels), 2 in the Soviet and French markets, none in the US market (gap -0.1 to -1.4).
India sits in the British market in 1946: W_low there (17.2) is the whole market's, so India's peasants (P 15.1) are
not capped until it leaves that market. This is the rule as specified (one ceiling per market), but it means a
colonial market's peasants are measured against the metropole's wages; decide whether that is wanted.

Not in this branch: `min_raise_to_hire` 0.30 -> 0.10 on the subsistence buildings (Jack's D3: after the first A/B
shows no swamp with 0.30); the grain cut (D6: goes to P1-12).

## Benchmarks

`tools/econ_bench/subsistence.py`; metrics in `REPORT.md` under "Subsistence and farm labour" and in
[economy-benchmarks.md](economy-benchmarks.md): `subsistence_share`, `farm_share` (employment bands),
`subsistence_ceiling_gap` (P - (W_low - 1) from the save's pops, and its max over markets with >= 100k subsisting,
famine-guard markets out), `peasants_over_floor`, `subsisting_at_guard`, peasant and wage-pop wealth, Rural Folk
clout, population, radicals and loyalists. The gap gates use the save's pops only; the controller's own view
(`_script`) is reported apart and is never a gate. `aggregate.compare()` checks the
subsistence-share ceilings and the two ratio gates.

A/B probe (`tools/subsistence/probe/cwp_subs_probe_on_actions.txt`, copied into a test build only): yearly per
country, the share of peasants in starvation, peasant SoL bands (< 5, >= 10), the SoL gap (average SoL - average
expected SoL) and migration pull, read by econ_bench as `cwp_stat_*`.

## Coordination

- **P0-3 (`econ/p0-parity`)** must give each `pmg_serfdom_building_subsistence_*` a PM, carrying
  `building_subsistence_output_add` in `unscaled`, for serfdom, manorialism, latifundias and expanded latifundias
  (value 3) and peasant proprietorship (value 4). This branch lands with or after P0-3; alone it drops those five
  laws to zero income. `check_income.py` lists the 25 missing (building, law) pairs until then.
- **Collective farms:** the household-plot PM under `law_collectivized_agriculture` must set an **absolute**
  `building_subsistence_output_add = 3` (not a delta such as -2.7, which assumed the 3 in the base PM and would now
  go negative). Once the collective organisation PMs exist, exclude buildings running them from
  `cwp_subsistence_wage_job_building` (judge's D7), so the ceiling does not chase kolkhoz wealth down.
- **P0-1 (land tax):** peasant income in poor markets falls 30-60%; re-run its revenue estimate on this build.
- **P1-12 (crop prices):** tune after this rule; higher grain prices raise wages and the cap follows.
