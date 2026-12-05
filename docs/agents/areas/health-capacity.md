# Health-system capacity and mortality

Branch `econ/health-capacity-mortality` (the judged spec calls it `econ/health-capacity`), on `econ/population-curve`
with `econ/command-bureaucracy` merged. Spec: the judged health-capacity mortality rule (plan A's capacity stock,
with plan B's hysteresis and engine-read recorder; 5 Dec 2026). Goal: mortality stalls where health care lags
population growth and bureaucracy is squeezed (the USSR after about 1965), and keeps falling where capacity keeps up
(the USA, Western Europe). One rule for every country: it reads only the Health System level, total population and
bureaucracy used / produced. No tag, culture, ideology, law name (except in fallback A2, which only mirrors the
laws' own values) or date.

## The rule

Capacity H is a country **stock** in institution-level units (`var:cwp_hc_stock`), compared with the Health System
level L (`institution_investment_level`, clamped to 5 like the institution modifiers). Monthly
(`cwp_hc_update`, `common/scripted_effects/cwp_health_effects.txt`):

1. Init when the country has no `cwp_hc_stock` (game start, or a country released or created in play): H = L,
   population = `total_population`, E = 0.90 (neutral, fully funded: lobby-time bureaucracy is not read), applied
   multiplier 0.
2. E (`var:cwp_hc_bur`) += (used / produced - E) / 12: a 12-month average of `bureaucracy_usage` /
   `produced_bureaucracy` (min 1).
3. Dilution: H x= last population / current population, at most 1% a month (annexations phase in over months).
4. Build, if H < L: H += (L - H) x 0.12 x F / 12. F = funding = clamp((1.00 - E) / 0.10, 0, 1): full at E <= 0.90,
   none at E >= 1.00 (the top 10% of bureaucracy use).
5. Decay: H x= 1 - 0.05 x (1 - F) / 12.
6. H = min(H, L): a level cut caps capacity at once; a default (institutions reset to 1) caps H at 1.
7. Shortfall: c = H / L (1 without a Health System); multiplier = round(100 x (1 - c)), 0 below 3. The modifier
   `cwp_health_capacity_shortfall` (country, `country_institution_impact_institution_health_system_mult` -0.01 a unit)
   is re-applied only when the multiplier moves by 2 or more, or drops to 0.
8. Readings for econ_bench: `cwp_stat_hc_ratio` (c x 100), `cwp_stat_hc_bur` (E x 100), `cwp_stat_hc_level` (L).

The impact modifier scales the whole Health System `institution_modifier` of the active law, so every health-law
term (mortality, wealth-mortality, the pollution shield, SoL, food security) delivers rate x L x c = rate x H. No law
or institution value changes.

Knobs (`common/script_values/cwp_health_values.txt`, top of file; batch arms change only these):

| Knob | Value | Meaning |
|---|---|---|
| `cwp_hc_build_rate` | 0.12 | per year, build toward L at full funding (about 8-year build-out) |
| `cwp_hc_decay_rate` | 0.05 | per year, decay at zero funding |
| `cwp_hc_band_full` | 0.90 | used / produced at or below this = full funding |
| `cwp_hc_band_width` | 0.10 | funding reaches 0 at band_full + band_width |
| `cwp_hc_dilution_floor` | 0.99 | at most 1% dilution a month (1 = off, 0 = uncapped) |
| `cwp_hc_dead_band` | 3 | no modifier below this multiplier |
| `cwp_hc_use_fallback` | 0 | 1 = fallback A2 (below) |

Steady state at full funding: c* = k / (k + g), about 0.90 at 1.3% a year growth and 0.85 at 2.1%: a mild, uniform
"lags population growth". At E 0.95 (F 0.5) c settles near 0.64; at E 0.98-0.99 (F 0.1-0.2) it falls to about 0.5 by
1980 and 0.35 by 1990. A Health System founded in play (law enacted from `law_no_health_system`) starts with H = 0 and
builds up like any other shortfall.

**No health system means H = 0.** A country with no Health System has L = 0, so H = 0 and c = 1 (no shortfall to
apply). If it later adopts a Health System it starts at capacity 0, takes the full shortfall (multiplier near 100)
and builds up at 12% a year toward L. This is the spec's literal behaviour, not a bug; it is deliberate that a
newly founded system does not deliver its full law terms on day one.

**Script precedent.** `cwp_hc_use_fallback = 0` is used as a trigger on a named script value
(`cwp_hc_use_fallback = 0` in a trigger block). That form has no vanilla precedent; the load check's `error.log`
is where a parse problem with it would show.

## Fallback A2 (only if probe P1 fails)

`country_institution_impact_institution_health_system_mult` is engine-registered (vanilla
`06_country_modifier_types.txt`, loc "Impact of Health System") but no vanilla script uses it, so its effect is
unproven until the load-check probe P1. If P1 shows it inert, set `cwp_hc_use_fallback = 1`, nothing else. The update
then applies three claw-back modifiers (`common/static_modifiers/cwp_health_modifiers.txt`) in place of the impact
modifier, sized from the law with `has_law_or_variant`, mirroring `common/laws/00_health_system.txt` (**a law edit there
must be mirrored in `cwp_hc_claw_*_value`**):

| Modifier | Base | Multiplier |
|---|---|---|
| `cwp_hc_claw_mort` | `state_mortality_mult` +0.01 | round(100 x r x (L - H)), r 0.03 charitable, 0.05 public, 0 private |
| `cwp_hc_claw_wealth` | `state_mortality_wealth_mult` +0.0001 | round(20 x (L - H)), private only |
| `cwp_hc_claw_poll` | `state_pollution_reduction_health_mult` +0.01 | round(100 x p x (L - H)), p 0.10 charitable/private, 0.15 public |

A2 re-applies on the same hysteresis and also when the law or level changes (`var:cwp_hc_law_sig`). The SoL and
food-security terms are not clawed back under A2 (accepted).

## AI

`ai_strategy_default`, `institution_health_system` score: `add = cwp_ai_health_capacity_guard`, -40 while capacity
is under 60% (`cwp_stat_hc_ratio < 60`) and bureaucracy is in deficit. A squeezed country does not raise its health
level into a deeper deficit; cuts stay with the engine and `cwp_ai_institution_austerity`. The AI's answer to a
shortfall is offices, which the command-economy lever already prioritises. Unchanged: the x30 institution spending
cap (`common/defines/cwp_ai.txt`), political-strategy health scores, health-law AI.

## Measurement

Yearly recorder (`cwp_hc_record`, `on_yearly_pulse_country`): pop-weighted country means over the country's states
of the engine's own state totals, `modifier:state_mortality_mult` -> `cwp_stat_hc_mortmod`,
`modifier:state_mortality_wealth_mult` -> `cwp_stat_hc_mortwealth`, `modifier:state_pollution_reduction_health_mult`
-> `cwp_stat_hc_pollred`. econ_bench reads every `cwp_stat_*` country variable without a parser change; the
longterm report's health tables, CDR/CBR proxies and pollution read are on `tools/econ-bench-mortality` (off
`tools/econ-bench-longterm`, which this base lacks).

Wiring: `common/on_actions/cwp_health_on_actions.txt` chains `on_game_started` (init every country),
`on_monthly_pulse_country` (update) and `on_yearly_pulse_country` (recorder); no shared file edited. Loc:
`localization/english/cwp/economy/cwp_health_l_english.yml`.

Cost: one monthly country effect of a few script values (no state iteration); the recorder iterates states once a
year. Probe P5 measures it; over 3% slower moves the update to quarterly with the rates x3.

## Probes (load check `health-mortality-lc`)

| # | Question | If it fails |
|---|---|---|
| P1 | Does the impact type scale the health law's `institution_modifier`? Probe: Health System impact -50% on RUS (public, L5), USA and GBR (private); capital and country `state_mortality_mult` / `_wealth_mult` / pollution shield before and a month after. Pass: measured change 0.8-1.2 x expected (half the law term). | Below 0.2 x expected: `cwp_hc_use_fallback = 1` (A2), no other change. Between: hold for review. |
| P2 | Does a state's `modifier:state_mortality_mult` include the scaled static terms (pollution, starvation)? Probe: Moscow pollution set to 255, capital read again a month later. | econ_bench reconstructs M per state (law x L x c, techs, 0.5 x pollution / 255 x (1 - shield)). |
| P3 | Does `investment` return the target level while the size ramps? Not in this load check. | No change; the stock lags about 8 years anyway (up to a year of ramp error after a level change). |
| P4 | Is the summed state mortality multiplier floored? Not in this load check. | econ_bench applies the same floor. |
| P5 | Speed, rule arm vs control, 1946-1950. Batch. | Quarterly update. |

## Targets (stack-1 1991 batch: 4 runs per arm, control = population curve + command bureaucracy +9; medians, 3 of 4)

| Measure | Pass | Fail |
|---|---|---|
| USSR c, 1980 | 0.40-0.75 | > 0.90 (a command-economy issue, reported) or < 0.25 |
| USA, GBR, FRA c, median 1970-90 | >= 0.80 | < 0.70 |
| World pop-weighted median c, 1970 | >= 0.75 | < 0.65 |
| USSR mortmod 1985 minus 1965 | >= +0.08 | < +0.03 |
| USSR CDR proxy 1985, rule minus control | >= +1.0 per 1,000 | < +0.4 |
| USA CDR proxy 1990 / 1965 | <= 0.92 | > 1.00 |
| GBR, FRA CDR proxy 1990 / 1965 | <= 0.95 | > 1.02 |
| Population guards | US 1990 235-262M; HND and PRC within 5% of control; RUS 1990 >= control - 6% | outside |
| `famine_deaths` | <= 1.25 x control | > 1.5 x control |
| Defaults, any country | <= control + 1 | >= control + 3 |
| Speed | <= 3% slower | > 3% |

One knob iteration on a miss: R-steep (USSR c in range but rule gap < 1.0 per 1,000: decay 0.08, build 0.10), R-band
(a Western tag's c < 0.7: band width 0.15), A2 (P1 failed). A second miss holds the branch for Jack. Program target,
reported only: USSR CDR proxy 1985 / 1965 >= 0.95 "historical direction met", 0.85-0.95 "decline softened" (most
likely; points at the Soviet SoL path).

Honest expectation: the USSR's post-1965 mortality decline should roughly halve, or flatten if the command economy
keeps used / produced at 0.97 or above. A real rise also needs Soviet SoL to stop climbing as fast (the
capitalist-growth and command-economy levers). India is essentially untouched (no health law at start).

## Decisions taken on Jack's behalf (reversible)

| # | Decision | Default |
|---|---|---|
| D1 | No institution base mortality term | off (would be `state_mortality_mult -0.02` on `institution_health_system`) |
| D2 | Liquor / intoxicants term | obsession or culture tests banned; a consumption-per-head term allowed in principle, not built, needs Jack's go after the 1991 batch |
| D3 | Funding bites in the top 10% of bureaucracy use | band 0.90 / 0.10 (`band_full = 1.00` gives a deficit-only rule) |
| D4 | Population dilution, capped at 1% a month | on |
| D5 | Health-law values, cost discounts, private insurance's open-ended wealth relief | unchanged; flagged to the laws / institutions thread |
| D6 | Medical techs not routed through capacity | unchanged |
| D7 | AI guard -40 | on (delete the one `add` line to reverse) |
| D8 | Start at full capacity, E neutral 0.90 | on |
| D9 | Pollution not changed directly (the shield follows capacity) | unchanged |

Flagged to other threads, not fixed here: India and the PRC never leave `law_no_health_system` (laws); levels above 5
cost bureaucracy for no modifier (institutions); Western AIs pick private insurance (laws).
