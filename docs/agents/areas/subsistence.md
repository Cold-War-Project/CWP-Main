# Subsistence income ceiling (P1-1)

> **Changed 24 Dec 2026** ([standard-of-living.md](standard-of-living.md)). The own-produce SoL (rule 4: base 3 plus the
> table of 1-15 levels) is gone: it handed back in SoL what the ceiling took in income, so Indian peasants with wealth 8
> showed SoL 23. Peasants' SoL is now their wealth. The ceiling itself is unchanged, except that one wealth level is about
> 10% of income on the new wealth scale (1.10 replaces 1.085 below) and countries start 1946 at their settled steps
> (`common/history/global/cwp_subsistence_start_1946.txt`). If peasant radicals swamp poor countries, the lever is minimum
> expected SoL, not a SoL bonus.

Branch `econ/subsistence-ceiling`. Spec: the judged P1-1 plan (econ audit follow-up, 2026-12-03). Approved by Jack
("very important"), with the constraint "no radical swamp".

## The rules

1. **Ceiling.** In every country, subsistence peasants are held at least `cwp_subsistence_margin_levels` (1) wealth
   level below the country's lowest wage pops: P <= W_low - 1, with P and W_low workforce-weighted mean **wealth**
   (not money, not SoL; see "The controller"). A country with fewer than 20k counted wage workers takes its
   market's W_low, so small colonies keep a ceiling. Where the cap does not bind, the land law's income stands. The
   controller only cuts; it never raises income. One rule for every country (coordinator, 3 Dec: per country,
   not per market).
2. **One income PM.** Exactly one PM per subsistence building sets `building_subsistence_output_add`: the land-law
   PM in `pmg_serfdom_building_subsistence_*`. The five `pm_base_building_subsistence_*` PMs carry none. So
   homesteading *replaces* the base income (4 units) instead of adding to it (was 3 + 4 = 7).
3. **Units by land law:** 4 under homesteading and peasant proprietorship, 3 under every other law (serfdom-type laws
   keep 3, Jack's D2). Check: `python3 -I tools/subsistence/check_income.py`.
4. **Own produce counts toward SoL, and more so the deeper the cut.** Peasants in subsistence buildings get
   +3 SoL (`building_group_bg_subsistence_{agriculture,ranching}_peasants_standard_of_living_add` in `base_values`)
   plus the wealth levels their state's ceiling steps cost them at equilibrium, as a whole-level table
   (`cwp_subsistence_sol_levels`, stored on the state as `cwp_subs_sol` and applied as the multiplier of
   `cwp_subsistence_own_produce`, +1 SoL a unit):

   | steps | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
   | levels, round(-ln(1 - 0.05 s) / ln 1.085) | 1 | 1 | 2 | 3 | 4 | 4 | 5 | 6 | 7 | 8 | 10 | 11 | 13 | 15 |

   So own-produce SoL is 3 + table(steps), and at equilibrium the cut lowers peasant wealth but leaves their SoL
   within half a level of where the land law's income put it, if the 8.5%-a-level model holds (coordinator, 3 Dec,
   second round). This is the radical counter. Everything is a whole number because the engine drops the fraction
   of a pop's SoL: in the fix-pop saves SoL - wealth was exactly floor(3.5 + 0.6 x steps), so the earlier base 3.5
   acted as 3 and the linear +0.6 a step gave +2 at 4 steps and fell 2.5-2.8 levels short at 10-11 (review of
   fix-pop, F1). A step costs 0.63 levels at 0 steps but 1.9 at 13 -> 14, hence a table, not a slope. **First
   lever:** if the observer run shows peasant radicals rising in the deep-cut countries, raise the base 3 -> 4. It
   is SoL only: hiring compares wages, so it does not hold peasants on the land.
5. **A pop type starts at its income-implied wealth.** Peasants `start_quality_of_life` 5 -> 3, so start SoL is
   3 + 3 = 6 where the cap does not bind. Where it binds, wealth falls in 1946 (2-3 months behind each cut;
   7-11 steps, -4 to -10 levels, in the poorest countries) while the table's SoL arrives with the step: peasant SoL
   first rises by the table value, then falls back toward the no-ceiling level as wealth answers. Not measured
   yet: the observer run to 1949 (FIX-pop.md) is the check.

## Numbers

| | CWP2 before | This branch |
|---|---|---|
| Income units: tenant, commercialized, collectivized | 3 (base PM) | 3 (`pm_serfdom_no`) |
| Homesteading | 3 + 4 = 7 | 4 |
| Serfdom, manorialism, latifundias, expanded latifundias, peasant proprietorship | 3 (base PM; land-law PMG empty) | P0-3's PM: 3 / 3 / 3 / 3 / 4 |
| Income where the cap binds | land law's | cut until P <= W_low - 1, at most -70% (14 steps of 5%) |
| Peasant start SoL | 5 | 3 + 3 |
| Own-produce SoL where the cap binds | - | 3 + table(steps) (4 steps: 3 + 3, 10: 3 + 8, 14: 3 + 15) |

**Derivation of the base +3** (both plans' SoL model: one wealth level is about 8.5% more income, from the buy packages;
wages target 0.85 of the expected-SoL package, `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR`): the lowest wage pops sit
near E + ln(0.85) / ln(1.085) = E - 2.0, and where the cap binds peasants sit 1 to 2.5 levels below them (margin
plus deadband), so at E - 3.0 to E - 4.5. +3 puts their SoL at E 0 to -1.5 (3 is the effective value of the old
3.5). If the define, the margin or the deadband changes, recompute and change both. The table comes on top: by the
step model it pays back, to within half a level, the wealth the cut takes, so peasant SoL stays near what the land
law's income gave them while the gap to the wage pops (what hiring and migration read) still opens. If the real
response of wealth to a cut is stronger or weaker than 8.5% a level, the payback is off by the same factor.

**Read the radical counter and the ceiling together.** The ceiling reads `wealth`, so the own-produce SoL does not feed back
into it; but in the long run peasant radicalism follows SoL = wealth + 3 + table(steps), and wealth follows the
lowest wage. If wages of the lowest pops fall (or rise), peasant SoL moves with them, 1-2 levels + 3 apart. Judge the A/B on both:
the ceiling gap (econ_bench) and peasant SoL / radicals (probe).

Expected 1946.10-1947.6 (model, not measured): poor countries settle at 7-11 steps (startup per-country gaps +5 to
+9 levels: India, PRC, Indonesia, Yugoslavia, Egypt, Poland, Romania, Mexico), none at the guard; peasant SoL
within about half a level of the no-ceiling path at equilibrium (the table), after a rise in the months a cut
leads the wealth; national radicals within +1 pp. The main political cost is fewer loyalists and lower peasant
political strength (follows wealth, not SoL): Rural Folk clout falls in poor countries. Measured first, decided
after (Jack's D4): econ_bench `peasant_sol_at_8_steps` and `radicals_share_at_8_steps`.

Measured without the ceiling (CWP2 p0-parity observer save, 1947.3, econ_bench, market measure): gap
P - (W_low - 1) is +5.7 in India, +2.3 ROC, +4.6 PRC, +4.7 Brazil, +6.6 Egypt, +0.7 USSR, -1.9 in the US market
(with Japan), -5.0 UK. Per country at the 1946.3.1 startup save: India +7.6, PRC +7.8, Indonesia +8.3, Yugoslavia
+8.5, Poland +9.0, West Africa +8.3, Egypt +4.8, Brazil +6.0, ROC +4.2, Russia -0.4, France -0.8, USA -0.9. So the
ceiling binds in the poor countries (about 7-11 steps at steady state) and not in the rich ones.

## The controller

Script has no wage trigger: the building trigger `earnings` is annual earnings per employee (productivity), not a
wage (1.15.3 script_docs), and nothing reads a state's or market's wage. So the controller compares the pops' own
outcome, **wealth**, which follows income in both groups and has no unit to calibrate. It reads `wealth`, not
`standard_of_living`, so the own-produce SoL (3 + table(steps)) does not feed back into it.

| File | What |
|---|---|
| `common/on_actions/cwp_subsistence_on_actions.txt` | Chained into `on_monthly_pulse_country` (before 1947.1.1) and `on_half_yearly_pulse_country` (from 1947.1.1); runs for every country |
| `common/scripted_effects/cwp_subsistence_effects.txt` | `cwp_subsistence_ceiling_country` (one pass over the country's pops, the gap, the steps), `cwp_subsistence_ceiling_target` (the step model), `cwp_subsistence_ceiling_apply` (state: steps and modifier) |
| `common/scripted_triggers/cwp_subsistence_triggers.txt` | `cwp_subsistence_wage_job_building`, `cwp_subsistence_wage_pop` (W_low), `cwp_subsistence_peasant_pop` (P) |
| `common/script_values/cwp_subsistence_values.txt` | Margin, deadband, step, level ratio, settle gate, guard, minimum wage workforce, run limits, pop weights, the SoL table (`cwp_subsistence_sol_levels`) |
| `common/static_modifiers/cwp_subsistence_modifiers.txt` | `cwp_subsistence_ceiling`, a step: `building_subsistence_output_mult = -0.05`; `cwp_subsistence_own_produce`, a table level: subsistence peasants' SoL +1 |
| `common/static_modifiers/zz_vanilla_static_modifiers.txt` (`base_values`) | Own-produce SoL base +3 for both subsistence building groups |

- **W_low:** workforce-weighted mean wealth of the country's employed laborers, machinists and farmers that are
  lower strata under its social hierarchy (farmers only under the Edo hierarchy), working in a wage job: not
  subsistence, not government-funded (government, research institutes, public infrastructure and construction,
  military, WMD), not monuments, canals or owner buildings. All ownership types count, so command economies get a
  ceiling too. Clerks and slaves are not counted.
- **P:** the same for the country's peasants working subsistence buildings.
- **Per country, with a market fallback** (coordinator, 3 Dec; review F2). Peasants leave the land for jobs in their
  own country, and the land law that sets their income is the country's, so the lowest wage that matters is the
  country's own. One ceiling per market measured colonies and blocs against the metropole: it left India (181M
  subsisting, own gap +7.6) uncapped inside the British market and cut Russian and French peasants who were already
  inside the deadband. A country with fewer than `cwp_subsistence_min_wage_workforce` (20 thousand) counted wage
  workers takes its market's W_low: the sum of the wage pools (`cwp_subs_wn`, `cwp_subs_ww`) every country of the
  market stored at its own last run, this one included. The sum is taken only once the market owner has stored its
  pool: a country whose first run comes before its owner's has no ceiling until its next run (first fix-pop check:
  Zanzibar ran before Britain, read a partial-market W_low of 9.1 instead of 16.1 and was cut 4 steps). Fewer than 20 thousand in the whole market
  too, or no subsistence peasants: no ceiling, `cwp_subs_w_low` = 0, the steps release.
- **Gap** g = P - (W_low - 1), in wealth levels.
- **Step model** (review F1, fix 2; `cwp_subsistence_step` is the 0.05 here, review M3). Pop wealth follows income: one wealth level is about 8.5% of income (the buy
  packages). With s steps the income is (1 - 0.05 s) of the land law's, so the target is the fewest steps s' with
  (1 - 0.05 s') <= (1 - 0.05 s) x 1.085^-g:

  s* = (1 - (1 - 0.05 s) x 1.085^-g) / 0.05 = 20 - (20 - s) x 1.085^-g, s' = ceil(s* - 0.25), in 0..14.

  Rounded up unless s* is within a quarter step of the step below (coordinator, review of fix-pop M1): India's
  startup s* = 10.07 gives 10, not 11, a whole 5% of income for 0.07 of a step. So the controller rests at most a
  quarter step on the loose side of the model's target (about 0.2-0.4 levels of gap, inside econ_bench's 1-level
  tolerance) and at most three quarters on the tight side.

  This is the review's formula (steps needed from 0 are (1 - 1.085^-g) / 0.05; from s, the same applied to the
  income left). Script has no power operator: `cwp_subsistence_ceiling_target` multiplies by 1 / 1.085 per whole
  level (a `while` loop) and takes the last fraction f from 1 - 0.08158 f + 0.00333 f^2 (error < 0.0001).
- **Tighten** while g > 0, to min(s', s + run limit); **release** while g < -1.5 (`cwp_subsistence_deadband_levels`),
  to max(s', s - run limit, 0). The release target is the same s', so if the step model holds a release lifts P
  at most a quarter step over the target and the controller does not hunt across the deadband. Below 12 steps a
  step (0.6 to 1.3 levels) is inside the 1.5-level deadband anyway. At 12 steps and more one step is 1.4-1.9
  levels, at or over the deadband, so if the real response is stronger than the model's the controller can cycle
  by one step there (review of fix-pop, M2). The expected settle points are below 12.
- **Settle gate** (review F1, fix 1). Wealth answers a cut late: in the startup checks, 4 steps moved peasant
  wealth about 1 level in the first month in some countries (ROC, PRC, Brazil), about a quarter level in Egypt and
  not at all in others (India, Yugoslavia, Indonesia), against 2.7 levels at equilibrium. A controller that re-reads that lagging gap every month winds up
  to the guard. So after every change the controller stores P (`cwp_subs_p_cut`) and the move the model predicts,
  d = -(s' - s) x 0.6128 / (1 - 0.025 (s' + s)) levels (`cwp_subs_d`; the midpoint form of
  ln((1 - 0.05 s) / (1 - 0.05 s')) / ln 1.085, within 2%), and makes no further change until P has moved at least
  half of d and is moving less than 0.25 levels a run (`cwp_subsistence_settle_levels`) in that direction: "P has
  stopped falling" (coordinator) after it has started. A first version that only asked "stopped falling" let
  Yugoslavia, India and Egypt go 4 -> 8 in the second month on an unmoved P (startup check of 73c478056). If P does
  not answer, the gate opens after `cwp_subsistence_settle_timeout` runs (4 in 1946, 1 from 1947: half a year is
  longer than the lag), so a wrong model still converges. `cwp_subs_p_prev` holds P at the last run.
  Only moves in the same direction as the pending change wait (review of fix-pop, F2): a release while a cut is
  unanswered (or a cut while a release is) goes through at once, because the pending change can only widen that
  gap. Zanzibar sat at a gap of -3.1 with 4 steps waiting on its cut, and India's W_low rose about a level a month
  in early 1946. The release then becomes the pending change.
- **Model check** (lagged-wealth simulation with 0-2 months of delay and a 1.5-3 month lag, not the game):
  startup gaps of +8.9, +4.8 and +1.1 settle at 11, 7-8 and 2-3 steps by 1948, the gap ending between 0 and -1.5,
  never at the guard (one slow case touches 13 for a month, then releases to 11). The first runs cut 4 steps; the
  next cuts wait 1-4 months. The market rule without the gate went 4, 8, 12, 14 by about 1946.5 (review F1).
- **Rate:** at most 4 steps a month tightening until 1947.1.1 (no country loses more than 20% of subsistence income
  in a month), releasing at once in 1946; from 1947 at most 2 steps a half-year either way. Steps stay in 0..14
  (the famine guard: at most -70% of the land law's income).
- **Apply:** every state of the country with subsistence buildings (or a step left from a former owner) gets the
  country's steps (`cwp_subs_step`, `cwp_subsistence_ceiling` x steps) and their SoL table value (`cwp_subs_sol`,
  `cwp_subsistence_own_produce` x value); a conquered or released state takes its new owner's steps at the
  owner's next run.
- **Cost:** one pass over the country's peasant, laborer, machinist and farmer pops a run (country -> states ->
  pops), not per building; every pop in the world is visited once a month in 1946, twice a year after. A country
  under 20k wage workers also reads its market's countries' two stored variables.
- **Variables** on the country: `cwp_subs_wn`, `cwp_subs_ww` (its own wage pool), `cwp_subs_w_low` (the W_low used),
  `cwp_subs_p`, `cwp_subs_p_prev`, `cwp_subs_steps`, and while a change is unanswered `cwp_subs_p_cut`, `cwp_subs_d`,
  `cwp_subs_wait`; `cwp_subs_step` and `cwp_subs_sol` (the table value) on states. econ_bench reads them. The market rule's variables exist only in test
  saves of this unlanded branch (7755e8f12, 6c393bb2d): `cwp_subs_w_low`/`cwp_subs_p` are overwritten at the next
  run and a leftover `cwp_subs_mkt_step` is read by nothing, so there is no clean-up (a `remove_variable` of it
  would itself log "used but never set").

**First measurement, market rule (startup check, 1946.2.1 / 1946.3.1 saves, commit 7755e8f12).** The first runs
tightened 4 steps a month in the poor markets (China ROC, PRC, Japan, Brazil, Egypt, Indonesia, Spain, Yugoslavia,
Romania, Turkey: gap +4 to +10 levels), 2 in the Soviet and French markets, none in the US market. The second run
added 4 more while the gaps had barely moved (review F1), and India was not capped inside the British market (F2).
Both are fixed above; the per-country startup numbers of this build are in the econ audit follow-up (FIX-pop.md).

Not in this branch: `min_raise_to_hire` 0.30 -> 0.10 on the subsistence buildings (Jack's D3: after the first A/B
shows no swamp with 0.30); the grain cut (D6: goes to P1-12).

## Benchmarks

`tools/econ_bench/subsistence.py`; metrics in `REPORT.md` under "Subsistence and farm labour" and in
[economy-benchmarks.md](economy-benchmarks.md): `subsistence_share`, `farm_share` (employment bands),
`subsistence_ceiling_gap` (P - (W_low - 1) per country from the save's pops, W_low the market's for a country
under 20k wage workers, as the script; and its max over countries with >= 100k subsisting, famine-guard countries
out), `peasants_over_floor`, `subsisting_at_guard`, peasant and wage-pop wealth, Rural Folk clout, population,
radicals and loyalists. Radical counter: `peasant_sol` (subsistence peasants' SoL, the pops'
`previous_quality_of_life`), and for countries at >= 8 steps `subsisting_at_8_steps`, `peasant_sol_at_8_steps`
and `radicals_share_at_8_steps`. The gap gates use the save's pops only; the controller's own view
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

## Peasant radicals are not in the save

A Victoria 3 1.15.3 plain-text save stores, per pop, `loyalists_and_radicals` (the two counts summed, no split),
`political_strength`, `political_movement_support` and `interest_group_support_data`. Radicals and loyalists are
separate only in the `pop_statistics` of states and countries, so econ_bench cannot compute a peasant radicals share
(checked on a 1958 observer save).

Recorder (introduced on econ/subsistence-ceiling, 2026-12-03): `common/on_actions/cwp_stat_peasant_radicals_on_actions.txt`,
chained into `on_yearly_pulse_country`, gameplay-inert (it only writes country variables with the `cwp_stat_` prefix; no
modifiers, nothing on pops). Every country, once a year, one pass over its peasant pops, weighted by `total_size`
(`pop_radical_fraction` is radicals / total size):

| variable | meaning |
|---|---|
| `cwp_stat_peasants_k`, `cwp_stat_peasant_radicals_k` | peasants and peasant radicals, thousands |
| `cwp_stat_peasant_radicals_permille` | radicals per 1000 peasants (unset with no peasants) |
| `cwp_stat_subs_peasants_k`, `cwp_stat_subs_peasant_radicals_k`, `cwp_stat_subs_peasant_radicals_permille` | the same for peasants in subsistence buildings (`cwp_subsistence_peasant_pop`) |

Cost: about 12,000 pops in a 1958 save, 3,200 of them peasants; one yearly pass is half of what the ceiling runner
(`cwp_subsistence_ceiling_country`, half-yearly over the same pops) already does. The start save has no values; each
country has them after its first yearly pulse.

econ_bench reads them as `peasant_radicals_share` and `subs_peasant_radicals_share` (permille / 1000); saves of builds
without the recorder give None (n/a in the report). `REPORT.md` has a "Peasant radicals and proxy" table for HND, PRC,
YUG and IDS: the two recorder shares, then the proxy rows kept from before, the country `radicals_share` next to the
subsistence peasants' `peasant_sol` and `sol_over_wealth`.
