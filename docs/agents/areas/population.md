# Population curve (long-term economy, lever 1)

Branch `econ/population-curve` (JUDGED-2 and DECISIONS call it `econ/demography`; same lever). Spec: the judged
long-term economy plan (JUDGED-2, lever 1, plan A's form), with Jack's D1 (no technology-gated slowdown, 4 Dec 2026)
and D2 (room strength 25, batch arm 20), a default taken on his behalf. Goal: the West grows like it did (US about 150M in 1950 and 250M in 1990, before immigration) while the
poor world stays within a few percent of vanilla, with no date, no technology gate and no per-country rule. The
branch only changes birth and death rates; productivity is a separate design.

> **Current design (28 Dec 2026): "Curve H" at the end of this file is the default.** "Curve G" was the default from 24 Dec, refitted because the living-standards
> scale changed ([standard-of-living.md](standard-of-living.md)). Every SoL number above that section is on the old scale.
>
> **11 Dec 2026: "Curve F" was the default.** The sections before it are the
> record of earlier designs: the restated-slope curve (never ran), the 11 Dec fix, and the capped birth lever (now
> `cwp_demog_curve_variant` 0 only).

## The rules

> **Superseded, 11 Dec 2026: this section's table and curve never ran.** The restated slope and intercept keys (struck below) and STABLE_SOL 50 were dropped; the running values are in "Fix, 11 Dec 2026" and "Birth lever" at the end of this file.

1. **Birth and death curve** (`common/defines/cwp_defines.txt`, `NPops`). The stable point moves from SoL 25 to 50,
   so richer pops have fewer children at every step up to SoL 50 instead of hitting the floor at 25. Vanilla
   computes the slopes from its own `@` variables at load, and a mod key overrides only that key, so all 16 growth
   keys are restated (6 of them equal vanilla and are kept so the curve is pinned as a whole). The slopes come from
   vanilla's own formulas, so each segment joins the next:

   | Key | Vanilla | Here |
   |---|---|---|
   | `POP_GROWTH_EQUILIBRIUM_SOL` | 5 | 5 |
   | `POP_GROWTH_TRANSITION_SOL` | 10 | 10 |
   | `POP_GROWTH_MAX_SOL` | 15 | **12** |
   | `POP_GROWTH_STABLE_SOL` | 25 | **50** |
   | `POP_GROWTH_MAX_BIRTHRATE` | 0.0045 | 0.0045 |
   | `POP_GROWTH_MIN_BIRTHRATE` | 0.0006 | **0.0010** |
   | `POP_GROWTH_MAX_MORTALITY` | 0.0055 | 0.0055 |
   | `POP_GROWTH_MIN_MORTALITY` | 0.00045 | **0.00075** |
   | mortality at MAX_SOL (not a key) | 0.35 x birth = 0.00112 | **0.00216** |
   | `POP_GROWTH_BIRTHRATE_PRETRANSITION_SLOPE` | 0 | 0 |
   | `POP_GROWTH_BIRTHRATE_TRANSITION_SLOPE` = (MIN_B - MAX_B) / (STABLE - TRANSITION) | -0.000260 | **-0.0000875** |
   | `POP_GROWTH_BIRTHRATE_TRANSITION_INTERCEPT` = MIN_B - slope x STABLE | 0.0071 | **0.005375** |
   | `POP_GROWTH_MORTALITY_STARVING_SLOPE` = (MAX_B - MAX_M) / EQ | -0.0002 | -0.0002 |
   | `POP_GROWTH_MORTALITY_EQUILIBRIUM_TO_GROWTH_MAX_SLOPE` = (m_MAX - MAX_B) / (MAX - EQ) | -0.000338 | **-0.00033428571** |
   | `POP_GROWTH_MORTALITY_EQUILIBRIUM_TO_GROWTH_MAX_INTERCEPT` = MAX_B - slope x EQ | 0.00619 | **0.0061714286** |
   | `POP_GROWTH_MORTALITY_GROWTH_MAX_TO_STABLE_SLOPE` = (MIN_M - m_MAX) / (STABLE - MAX) | -0.000067 | **-0.000037105263** |
   | `POP_GROWTH_MORTALITY_GROWTH_MAX_TO_STABLE_INTERCEPT` = MIN_M - slope x STABLE | 0.002125 | **0.0026052632** |

   The curve this table describes (never ran; per 1,000 a year; net in % a year):

   | SoL | 0 | 5 | 8 | 10 | 12 | 15 | 20 | 24 | 30 | 36 | 40 | 45 | 50+ |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|---|
   | births | 54 | 54 | 54 | 54 | 51.9 | 48.7 | 43.5 | 39.3 | 33.0 | 26.7 | 22.5 | 17.2 | 12.0 |
   | deaths | 66 | 54 | 42 | 33.9 | 25.9 | 24.6 | 22.4 | 20.6 | 17.9 | 15.2 | 13.5 | 11.2 | 9.0 |
   | net, here | -1.2 | 0 | 1.20 | 2.01 | 2.60 | 2.42 | 2.11 | 1.87 | 1.51 | 1.15 | 0.90 | 0.60 | 0.30 |
   | net, vanilla | -1.2 | 0 | 1.22 | 2.03 | 2.22 | 2.50 | 1.34 | 0.41 | 0.18 | 0.18 | 0.18 | 0.18 | 0.18 |

2. **Land Availability** (`cwp_demog_land_room`, +1% births a unit). The settler "room to grow" premium: the baby
   boom was strongest in land-rich settler societies (US, Canada, Australia, New Zealand), and it faded as the land
   filled. Multiplier = round(K x clamp((R - 40) / 40, 0, 1) x clamp((S - 20) / 6, 0, 1)), where
   - R = arable land per million inhabitants (`cwp_demog_arable_total`, the sum of the state `arable_land` over `every_scope_state`, / (`total_population` / 1e6));
   - S = the country's `average_sol`, so the premium phases in over SoL 20-26 (poor countries with land get none);
   - K = `cwp_demog_room_strength` (`common/script_values/cwp_population_values.txt`), **25**. It is the one knob
     the batch varies (arm 20; iterate +-5 on US 1990).

   So up to +25% births at R >= 80, nothing at R <= 40. US: R 98 at 150M gives +25%, R 72 at 205M +20%, R 59 at
   250M +12%, R 45 at 330M +3%: "the frontier closes" by the state of the game.
3. **Urban Density** (`cwp_demog_urban_density`, -1% births a unit). Multiplier = round(10 x U / (U + A)), U = the
   country's urban-centre levels (sum of state `total_urbanization` / 100, `state_urbanization_per_level_add` = 100
   in `base_values`; `planned_cities` cuts urbanization a level by 10%, so U reads about 10% below the true level
   count from then on; `hyperdense_urbanism` is era 8, past 1991), A = its arable land. At most -10%, kept small so Japan is not pushed further down.
   Land-rich countries read 0 (the US needs about 780 levels against 14,800 arable for -1%); it bites in Britain,
   Japan and the Low Countries, so a 0 in the bench is expected there, not a script failure.
4. **Literacy** (`REPLACE:literacy_penalty` in `zz_vanilla_static_modifiers.txt`): `state_birth_rate_mult`
   -0.1 -> **-0.2**. The engine applies it per pop, scaled by the pop's literacy. Female schooling is the
   best-documented driver of the fertility transition; here it times the transition in the developing world.
5. **No new technology terms.** The rights-of-women law terms stay (player choices), as does the existing +1% of
   the `immunosuppressants` technology.

## How it is applied

> **Superseded, 11 Dec 2026:** the "both terms" description predates the lever. Three country modifiers are applied now (`cwp_demog_land_room`, `cwp_demog_urban_density`, `cwp_demog_birth_lever`); see "Birth lever" at the end. The literacy term (item 4) is unchanged.

- Both terms are **country** static modifiers (`common/static_modifiers/cwp_population_modifiers.txt`) carrying
  the state-mask key `state_birth_rate_mult`. A `state_` value on a country reaches every state, which the
  vanilla and mod rights-of-women laws already rely on. Country rather than per-state: the terms are country ratios
  by design (R and U/(U + A); a per-state land term penalises the populous crowded states, which is why plan B missed the US fit),
  and a country modifier follows a state to its new owner at once.
- `cwp_demog_update` (`common/scripted_effects/cwp_population_effects.txt`) recomputes both values, stores them as
  country variables `cwp_demog_room` and `cwp_demog_urban` (read by econ_bench), and reapplies the modifiers. It
  runs from `on_yearly_pulse_country`, for every country in `on_game_started`, and monthly until 1947.1.1
  (`on_game_started` fires in the lobby, possibly before pop SoL exists; all in
  `common/on_actions/cwp_population_on_actions.txt`, chained, no shared file edited).
- Loc: `localization/english/cwp/economy/cwp_population_l_english.yml`.

## Expected outcome (judge simulation, no migration, no age structure)

> **Superseded, 11 Dec 2026:** this table simulated the restated slope curve, which never ran. The current expectation is in "Birth lever" (lever-fit simulation on the control run's SoL paths).

`scratch-judge/py/judgesim.py` rerun against the branch's actual define file, script value and literacy value
(`~/forge/reports/econ-audit-2026-12-03/followup/long-term-economy/population/sim/`):

| US, M | 1950 | 1960 | 1970 | 1980 | 1990 |
|---|---|---|---|---|---|
| history | 152.3 | 180.7 | 205.1 | 227.2 | 249.6 |
| vanilla | 145 | 148 | 149 | 151 | 152 |
| K 25, US literacy 0.95 | 151 | 178 | 202 | 222 | 242 |
| K 25, US literacy 0.59 | 152 | 184 | 212 | 237 | 261 |
| K 20, literacy 0.95 / 0.59 (1990) | | | | | 232 / 251 |

India 1990 862M (vanilla 897), PRC 1,270M (vanilla 1,257), both within 4% of vanilla.

## Targets (batch: 4 runs to 1991 per arm, control vs K 25 vs K 20; medians, "holds" = 3 of 4)

> **Superseded, 11 Dec 2026:** the knob here is the room strength K on the old curve. The batch now varies `cwp_demog_birth_lever_knob`, and the pass bands for the lever are listed under "Birth lever" (targets and residual misses). The non-US rows (India/PRC, Nigeria/Indonesia, famine, GDP) still apply.

| Measure | Pass | Fail |
|---|---|---|
| US population 1950 | 146-158M | outside 140-165M |
| US population 1990 | 235-262M | < 228M or > 270M |
| US decade growth | 1980-90 below 1950-60 | rising |
| India and PRC population 1990 | within +-5% of control | outside +-8% |
| Nigeria (SOK) and Indonesia (IDS) 1980 | within +-5% of control | outside +-8% |
| GBR and JAP decade growth | <= US's in every decade from 1960 | above US's in 2 or more decades |
| `famine_deaths` 1946-91 | <= 1.25 x control | > 1.5 x control |
| US GDP 1991 | >= +8% vs control | < +3% with US workforce up >= 15% (stop, diagnose) |

**Iterate knob (one iteration):** US 1990 under 235M: K 25 -> 30. Over 262M: K -> 20. India or PRC out of band:
`MAX_BIRTHRATE` 0.0045 -> 0.0042 with the MAX_SOL mortality re-derived (slopes recomputed by the formulas above).
A second miss holds the branch for Jack. India/PRC out of band or famine over 1.5 x control reverts the arm.

## Risks and open checks

- Food: +60-90M Americans to feed by 1990 (`famine_deaths`, grain price).
- Western Europe overshoots before migration (GBR about +8M, FRA about +8M by 1990); the urban term is the only check.
- **Superseded (slope precision):** the long-decimal slope defines were never the question; the engine ignored the restated keys (see "Fix, 11 Dec 2026"). The slope probe settles whether they are read.
- 2000-2046 tail for the PRC and India if SoL stalls at 15-20 (net 2.1-2.4% a year there). Decide in the first 2046
  batch.
- SoL dilution: more people, lower SoL, more births in the 18-50 band.
- Whether `STABLE_SOL` is read outside pop growth (unproven; load check and first batch).
- Literacy reading (0.59 vs 0.95 for the US) is worth about +-10M US in 1990; K is the knob.
- `arable_land_country` is dead as a value: the 1946.2.1 load check read `cwp_demog_room` 0 and `cwp_demog_urban` 10
  in every country (the US included), i.e. it returned 0. Both terms now sum the state-scope `arable_land` (same form
  as vanilla's `free_arable_land` value) through `cwp_demog_arable_total`. Still to prove in game: that sum is non-zero
  (USA `var:cwp_demog_urban` should read 0 or 1 (10 x 780 / 15,580 = 0.5, rounded) and `var:cwp_demog_room` about 7 at 1946.2.1); whether the long-decimal slope defines are
  read at full precision (if truncated to 5 decimals the curve would not join at SoL 50: check a pop's growth
  tooltip at known SoL in the first staging run); `var:cwp_demog_room` for USA/CAN/AST in the first months.
- Missing: GUI screenshot of the state birth-rate tooltip with both modifiers (Jack's screenshot rule), and the
  econ_bench metrics `demog_room` / `demog_urban` (P0, `tools/econ-bench-longterm`).

## Fix, 11 Dec 2026: the curve that actually ran (POP-COLLAPSE.md)
Stack-2 run 1267efe20-ff32 lost a third of the developed world's population between 1955 and 1991. The engine did not use the restated slope and intercept keys. It ran vanilla's own segment slopes (births 0.0071 - 0.00026·SoL and mortality 0.002125 - 0.000067·SoL a month) and honoured STABLE_SOL = 50. Vanilla's lines were therefore extended past SoL 25: births reached 0 at SoL 27 and went negative above it. The observed decline matches that curve closely in most countries (USA 1970-72: -2.59% observed, -2.69% predicted); the misses are RUS 1972-75 (0.3 points off), USA 1985-88 (0.27) and USA 1988-91 (about 1.1). Why the slope keys appear unused is unproven; one lead is that the binary has no ValidateValue for the slope helpers. The slope probe (`population/slopeprobe/`) settles it.

The fix keeps vanilla's breakpoints (MAX_SOL 15, STABLE_SOL 25) and drops the slope and intercept keys, which vanilla supplies either way. Only the floors stay raised: births 12 and deaths 9 per 1,000 a year above SoL 25, so +0.3% a year before modifiers (vanilla +0.18%). The room-to-grow and urban terms are unchanged.

The curve this doc describes above (a transition to SoL 50, +0.9% at SoL 40) never ran. Getting it would need a probe of whether the engine reads the slope keys at all. If it does not, it needs either a full replacement of 00_defines.txt or a birth-rate modifier keyed to SoL. That is a design call for Jack.

## Birth lever (11 Dec 2026, lever 2; refit and cap 11 Dec)

> **Superseded by Curve F (11 Dec 2026).** The lever is off by default and applies only under `cwp_demog_curve_variant` 0. Its land-room companion is now 7, not 25, and the literacy penalty is back to vanilla's -0.1.
The fixed base curve (vanilla breakpoints, floors 12 births and 9 deaths per 1,000 above SoL 25) gives only +0.3% a year in rich countries, so the control US reaches 186M in 1991 against about 252M. The lever puts the baby boom and the slow fertility transition back with a modifier, not with slope keys that did not take effect.

- **Modifier:** `cwp_demog_birth_lever`, `state_birth_rate_mult` 0.01 per unit (state-scope type, carried as a country static modifier like the room and urban terms). Applied by `cwp_demog_update` with `multiplier = var:cwp_demog_birth`, so it refreshes on the same pulses (yearly, game start, monthly to 1947.1.1).
- **Value:** `cwp_demog_birth_lever_value` in `common/script_values/cwp_population_values.txt`, whole percent, piecewise linear in the country's `average_sol`: 0 below SoL 22, ramp to 25 at 26, flat to 36, taper to 0 at 40 and above. Times the knob, then clamped to the cap. Front-loaded: the 1946-64 boom sits at SoL 25-33 and is gone by 40.
- **Knobs:** `cwp_demog_birth_lever_knob` (default 1; 0 sets the variable to 0 and no modifier is applied; a fraction scales the shape) and `cwp_demog_birth_lever_cap` (default 25 units, 0.01 each). The cap clamps whatever the knob does.
- **Safety:** never negative, only adds to the birth multiplier, so it cannot lower births or push base net growth below +0.3% a year above SoL 25. The base curve below SoL 24 is not above +1.3% everywhere (+1.34% at SoL 20, +1.1% at 21, +0.88% at 22, +0.41% at 24).
- **Why the cap (what the lever multiplies):** the country's average SoL picks the lever, but the modifier multiplies each pop's own base birth rate, and lower-strata pops in a rich country still sit at SoL 10-20 on vanilla's steep lines (births per head a year: 5.4% at SoL 10, 3.84% at 15, 2.28% at 20, against 1.2% above 25). The earlier uncapped, room-scaled lever (up to +150%) put a SoL 15 pop at about +8.7% a year net (+3.9% even with no land room). The rule is no stratum above about 3.5% a year net. At SoL 15 (births 38.4, deaths 13.4 per 1,000) that allows a total multiplier of +0.26; at SoL 10 (births 54, deaths 33.7) +0.27; at SoL 20 +0.95. So the cap is +25.
- **Room term removed from the lever.** The earlier lever was scaled by (0.25 + 0.05 x `cwp_demog_room`). Under a 25 cap it adds nothing (USA 204M with it, 203M without) and costs Japan, so it is gone. The separate land-room birth term (`cwp_demog_land_room`, up to +25) is unchanged.

Per-stratum check, net % a year before other modifiers (vanilla's lines below SoL 25, births 12 and deaths 9 above), for a pop at the given SoL in a country sitting at the cap (average SoL 26-36):

| Pop SoL | births /1,000 | deaths /1,000 | lever off | lever at cap (room 0) | cap + land room 25 |
|---|---|---|---|---|---|
| 10 | 54.0 | 33.7 | +2.03 | +3.38 | +4.73 |
| 15 | 38.4 | 13.4 | +2.50 | +3.46 | +4.42 |
| 20 | 22.8 | 9.4 | +1.34 | +1.91 | +2.48 |
| 25 | 12.0 | 9.0 | +0.30 | +0.60 | +0.90 |
| 30 | 12.0 | 9.0 | +0.30 | +0.60 | +0.90 |
| 40 | 12.0 | 9.0 | +0.30 | +0.60 | +0.90 |

The lever alone keeps every stratum at or under 3.5%. The land-room term is additive with it (room 25 means +25 on births) and takes the SoL 10-15 strata to 4.4-4.7%; it only reaches room 25 in a land-rich country (the 1946 US, where those strata are few). If the batch shows that matters, lower `cwp_demog_room_strength` rather than the lever. The 1991 numbers below price each country at its average SoL, so they do not see these strata.

**Fit (11 Dec).** `population/lever-fit/lever_sim.py` adds the lever's extra births to each country's control growth on the control run's SoL paths (monthly, compounded, no migration, no SoL feedback; base births the vanilla line below 25, 12 per 1,000 above). Committed shape, output in `lever-fit/committed_output.txt` (`fit_cap3.py` regenerates the search):

| 1991, M (history) | control | uncapped room lever | committed | target |
|---|---|---|---|---|
| USA (252) | 186 | 244 | 201 | 240-260 |
| JAP (124) | 90 | 100 | 102 | 105-130 |
| GBR (57) | 94 | 100 | 103 | 50-75 |
| FRA (57) | 58 | 61 | 62 | 50-75 |
| ITA (57) | 58 | 61 | 63 | 50-75 |

Decade growth, %/yr 1950-60 / 60-70 / 70-80 / 80-90: USA 0.82 / 0.76 / 0.85 / 0.65 (control 0.54 / 0.46 / 0.69 / 0.65); JAP 0.68 / 0.56 / 0.65 / 0.62; FRA -0.84 / 0.87 / 0.57 / 0.28; ITA 0.76 / 0.77 / 0.78 / 0.59; GBR 1.36 / 1.14 / 1.94 / 1.78.

Residual misses: USA 201M is 39M under the 240M floor (a +0.3% a year lever cannot make up a 66M gap; USA 1950-60 growth is above 1980-90, as wanted, but only by 0.17 points). The best capped shape found reaches USA about 205M (`fit_cap.py`, `fit_cap2.py`). Getting the USA to 240M needs more than +25 on the US pops, which the cap forbids, or a different base curve. JAP is 3M under its band. GBR is 103M because the control alone reaches 94M (+1.75% a year in the 1970s-80s); the lever can only add births, so that miss is in the base run. The pre-cap files (`fit_output.txt`, `fine.py`, `fine2.py`) are kept as the record of the uncapped room-scaled fit. Room for FRA, ITA and JAP was assumed 0 there (unchecked).

Open: whether the engine applies `state_birth_rate_mult` to the base rate multiplicatively (assumed). Literacy (-0.19), urban (up to -10%) and women's suffrage (-5%) cut the birth multiplier of dense countries to about 0.66, so the lever's effect there is partly eaten; the batch is the check.

## Curve F (11 Dec 2026, default)

**D-g: vanilla's transition is mis-scaled for the mod's SoL levels. F is the default.** Vanilla finishes the fertility transition at SoL 25. In the mod most of the poor world's peasants sit at SoL 20-26 (India 88% at SoL 25+ in the 1950s), so they got rich-country demography: births 7-12 per 1,000. The control runs end 1991 at -21% to -56% of history for HND, BRZ, MEX, TUR, EGY and IDS (POP-POOR.md). F stops the base curve at SoL 18 and puts the transition into a dynamic modifier. Fertility falls only where a country is both urban against its farmland (or short of land) and past SoL 22. This follows Jack's rules: generic, with no tags, no dates and no technology-gated slowdown.

### Base curve (`common/defines/cwp_defines.txt`, NPops)

Only keys whose effect is known are changed. `POP_GROWTH_STABLE_SOL` 25 -> **18**. The floors equal vanilla's lines at SoL 18, so the curve is continuous:
- `MIN_BIRTHRATE` **0.00242** (0.0071 - 0.00026 x 18);
- `MIN_MORTALITY` **0.000919** (0.002125 - 0.000067 x 18).

The other keys are vanilla, and no slope or intercept key is set. Vanilla's lines therefore run up to SoL 18 whether or not the engine reads those keys.

**Slope probe (11 Dec, ccd7a47fa, `population/slopeprobe/out/PROBE.md`).** The overlaid intercept key *was* read:
- median excess 0.63 of the probe's effect, verdict READ;
- the control runs show about 0% growth from 1946.2 to 1946.11 in the same countries, against +3.5 to +4.8% in 4 months under the probe.

This contradicts POP-COLLAPSE's "keys ignored" and is unresolved. F does not depend on the answer. The probe's lever events failed (`country_tag` is not a valid trigger), so the lever check did not run.

Effective curve, per 1,000 a year (net in % a year), before modifiers:

| SoL | 0 | 5 | 10 | 12 | 15 | 18 | 20 | 25+ |
|---|---|---|---|---|---|---|---|---|
| births | 54 | 54 | 54 | 47.8 | 38.4 | 29.0 | 29.0 | 29.0 |
| deaths | 66 | 54 | 33.7 | 25.6 | 13.4 | 11.0 | 11.0 | 11.0 |
| net, F | -1.2 | 0 | +2.03 | +2.22 | +2.50 | +1.80 | +1.80 | +1.80 |
| net, vanilla | -1.2 | 0 | +2.03 | +2.22 | +2.50 | +1.63 | +1.34 | +0.18 |

### Transition term T (`cwp_demog_transition_rural` / `_urban`, `state_birth_rate_mult` 0.01 a unit)

T = 18 - 60 x min(1, u / 0.15 + 0.5 x lack) x clamp((S - 22) / 3, 0, 1), in whole percent, times `cwp_demog_curve_variant`. Here:
- **u** = U / (U + A): urban-centre levels (sum of state `total_urbanization` / 100) against arable land (sum of state `arable_land`). This is what script can read. It is not the share of people in urban work, popmon's workplace measure, which the game runs too high in rich countries (USA 91% in 1990 against the UN's 75%) and too low in poor ones (BRZ 25-51% against 74%). The fit reads u as 0.9 x the save's urban-centre count: `planned_cities` cuts urbanization per level by 10%, and the second cut, `hyperdense_urbanism`, is era 8, past 1991 (the scale is 1.0 before `planned_cities`).
- **lack** = clamp((35 - R) / 20, 0, 1), where R = arable land per million people. This is the land-room interaction: a crowded country starts its transition at a lower urban share.
- **S** = the country's `average_sol`.

So T is +18 in a rural or poor country and falls to -42 in an urban one past SoL 25. A dense rich country's births end near 29 x (1 - 0.42 - 0.1 x literacy - the urban term) ≈ 12-15 per 1,000, against deaths of 11 times its mortality modifiers. Positive T applies `_rural` with multiplier T; negative T applies `_urban` with multiplier -T, so no multiplier is negative. The variable is `var:cwp_demog_trans`, set by `cwp_demog_update` on the same pulses as the other terms.

### Other terms
- **Land room:** `cwp_demog_room_strength` 25 -> **7**.
- **Urban density:** unchanged, up to -10.
- **Literacy:** back to vanilla's -0.1. The `REPLACE:literacy_penalty` is removed.
- **Birth lever:** off.

### Knobs (`common/script_values/cwp_population_values.txt`)

| Knob | Value | Meaning |
|---|---|---|
| `cwp_demog_curve_variant` | 1 | 1 = F (T on, lever off). 0 = the capped tip's script terms (lever on, T off). The defines and literacy stay F's, so 0 is not the old tip in full. Under 0, lever 25 + room 7 takes the SoL 15 stratum to about 3.7%/yr. |
| `cwp_demog_transition_base` | 18 | rural premium, percent |
| `cwp_demog_transition_depth` | 60 | full cut, percent; T bottoms at base - depth |
| `cwp_demog_transition_urban_full` | 0.15 (0.20 was tried for Set C and reverted 17 Dec: see below) | U/(U+A) at which the urban factor is 1 |
| `cwp_demog_transition_land_none` / `_land_full` / `_land_weight` | 35 / 15 / 0.5 | lack of land: 0 at R >= 35, 1 at R <= 15, weight 0.5 |
| `cwp_demog_transition_sol_start` / `_sol_full` | 22 / 25 | SoL ramp |
| `cwp_demog_room_strength` | 7 | land-room premium |

**Per-stratum rule (no pop above 3.5%/yr).** The worst case is a SoL 15 pop (births 38.4, deaths 13.4) in a land-rich, rural country at average SoL 26 or more. There T + room = 18 + 7 = +0.25, which gives 34.6 per 1,000, or **3.46%/yr**. This 3.46% is before other modifiers: tech mortality cuts plus health laws take it to about 3.8%. The fitted sim's fastest pop over 20k people peaks at 3.25%/yr (IDS). Under the tip, room 25 put TUR at 4.56 and USA at 4.57-4.81.

### Fit (`population/f-fit/`, both control runs' SoL paths, per-pop simulator from POP-POOR)

The search is `guard_search.py`, 5,760 variants with no per-country terms; `final.py` and `final.out` hold the table below. The guard is:
- FRA and ITA <= +15% of history;
- GBR <= control x 1.10;
- USA/JAP/FRA/ITA 1981-91 growth >= +0.15%/yr;
- no pop above 3.5%/yr.

**urban_full 0.20 reverted (17 Dec).** 0.20 was fitted on the vanilla-curve control paths, where the USA reached about 220M. In Set B, stack 1 (curve F at 0.15, build 53f03f6fd, 3 runs) already put the USA at 252-263M in 1990 against 250M, and RUS at 317-325M against 289M. A country-level delta replay of those runs at 0.20 gives USA 270-284M and RUS 345-356M, so 0.20 would overshoot. 0.15 stays.

1991, M (vs history), fit at urban_full 0.15:

| | HND | BRZ | MEX | TUR | EGY | IDS | USA | JAP | GBR | FRA | ITA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| history | 884 | 152 | 85 | 55 | 57 | 184 | 253 | 124 | 57 | 57 | 57 |
| control A | 425 | 66 | 39 | 28 | 42 | 145 | 186 | 90 | 94 | 58 | 58 |
| **F, run A** | 806 (-9%) | 102 (-33%) | 60 (-30%) | 48 (-13%) | 57 (-1%) | 193 (+5%) | 219 (-13%) | 88 (-29%) | 87 (ctrl 94) | 61 (+8%) | 61 (+7%) |
| control B | 454 | 80 | 38 | 26 | 37 | 138 | 188 | 103 | 66 | 54 | 59 |
| **F, run B** | 821 (-7%) | 126 (-17%) | 61 (-29%) | 43 (-22%) | 50 (-13%) | 182 (-1%) | 220 (-13%) | 90 (-27%) | 60 (ctrl 66) | 56 (-2%) | 64 (+12%) |

**No natural shrinking after 2000.** The continuous floor (births 29, deaths 11 per 1,000 above SoL 18) keeps natural growth positive at every SoL, so no country shrinks naturally after 2000.

Rich 1981-91 growth: USA 0.88 / 0.56, JAP 0.24 / 0.30, FRA 0.33 / 0.26, ITA 0.62 / 0.32 %/yr (runs A / B).

**Overshoot guard.** The first-specified F (T = 0.15 - 0.6 x ..., SoL 22-26, mortality floor 0.00075, room 10) put ITA at +16% in A and +22% in B. Three changes fix it, and they also hold USA's late growth up:
- the continuous mortality floor (deaths 11 instead of 9 above SoL 18);
- a steeper SoL ramp (22-25);
- the land-lack interaction.

Without the land term ITA is +10 / +14%, at the guard's edge; with it, +7 / +12%. The cost is HND, down 6 points in run A and 2 in run B.

**Residual misses (no birth-curve fix).**
- **MEX, -29%:** SoL<10 pops and emigration bursts.
- **JAP, -27 to -29%:** the game's Japan is the densest country, so an urban-gated transition hits it first.
- **BRZ, -17 to -33%.**
- **TUR in run B, -20%.**
- **GBR in run A** stays near its control (+52% of history), because the control gains Chinese territory.

**India never urbanizes** (U/(U+A) about 0.03; workplace-urban 2-5%). That belongs to depeasantization (lever 4 v2) and is not tuned for here. Only the land-lack term gives India a generic brake once R falls below 35. The 1991-2046 tail for India and the PRC still needs a check before any 2046 batch.

**Open.**
- An in-game check of F is pending (`population/slopeprobe-F/`, not submitted). It covers:
  - T applied and read back;
  - SoL 18-25 growth against the vanilla prediction;
  - the lever being off.
- Then a GUI shot of the birth-rate tooltip.
- Then a batch against control.

## Curve G (24 Dec 2026)

> **Superseded by Curve H (28 Dec 2026).**

Curve F was fitted to peasants whose SoL was inflated by 6 to 18 points. With peasants at their real level the poor world
sits at SoL 7-12, back on the sloped part of vanilla's curve, where births and deaths are those of 1850 (54 and 34-42 per
1,000). G keeps F's base curve (`STABLE_SOL` 18, continuous floors) and its shape of the transition, and changes:

| Term | F | G |
|---|---|---|
| births everywhere (`base_values`, `state_birth_rate_mult`) | none | -18% |
| deaths everywhere (`base_values`, `state_mortality_mult`) | none | -20% |
| rural premium / depth of the transition | 18 / 60 | 12 / 40 |
| SoL at which the transition starts / is complete | 22 / 25 | 11 / 16 |
| land-room premium phases in over SoL | 20-26 | 14-20 |

The two world terms are the medicine age: India in 1946 had about 42 births and 27 deaths per 1,000 (approximate, from
memory, not checked against a source). A poor country now grows because people stop dying, and grows faster as it gets
less poor, until it is urban and past SoL 11.

Natural growth, % a year, at the pops of one observer run (a8a767bc6, saves of 1956 and 1962) moved to the new scale;
technology and health laws set at -12% deaths; no migration. History in brackets is a rough figure for the 1950s and 60s:

| USA | CAN | GBR | FRA | JAP | RUS | HND | PRC | IDS | BRZ | MEX | EGY |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 / 0.8 (1.6) | 1.9 / 1.5 (2.0) | 0.7 / 0.7 (0.5) | 0.8 / 0.7 (0.9) | 1.4 / 0.8 (1.1) | 1.3 / 1.2 (1.6) | 2.5 / 3.1 (2.0) | 2.2 / 1.7 (2.0) | 2.3 / 2.3 (2.1) | 2.0 / 2.2 (2.9) | 1.9 / 1.9 (3.1) | 2.0 / 1.4 (2.5) |

India may run high and Latin America low. The fastest stratum (SoL 15, land-rich, rural) nets about 2.8% a year (3.0% with health technology and laws), under the
3.5% rule. Watch in the first long run: India, China, the USA (1950 and 1990) and Egypt.

## Curve H (28 Dec 2026, default)

**Why.** The first full run with Curve G (the combined trial build 425eb55fb, one observer run) had 4.13 billion people in 1991 (real 5.41).
Deaths in poor countries were the main cause. Curve G took 20% off deaths everywhere, but its poor countries sit at SoL 6-12,
where vanilla's line gives 34 to 48 deaths per 1,000, and stay there for decades. Reality broke that link: vaccines,
antibiotics and DDT cut deaths in poor countries long before incomes rose. Rich countries, meanwhile, died too little
(6 per 1,000, really 8 to 11), because health laws and technology came on top of the same 20%.

| Per 1,000 a year | run, 1950 | real | run, 1970 | real | run, 1991 | real |
|---|---|---|---|---|---|---|
| World, births / deaths | 38 / 25 | 37 / 20 | 32 / 21 | 34 / 13 | 27 / 16 | 25 / 9 |
| China, deaths | 38 | 18 | 38 | 8 | 27 | 7 |
| India, deaths | 34 | 23 | 24 | 17 | 17 | 10 |
| Brazil, births | 43 | 44 | 18 | 34 | 11 | 23 |

Second cause: births fell about 20 years early in countries that got moderately rich (Brazil, Mexico, Indonesia,
Philippines), because the transition ran from SoL 11 to 16 while the base curve itself falls from SoL 10 to 18. **No stacking fault was found**: the
economy branch's fade was off (0) in that build, and family planning already counted -18.

**The rules.**

| Term | G | H |
|---|---|---|
| births everywhere (`base_values`) | -18% | -20% |
| deaths everywhere (`base_values`) | -20% | none |
| **epidemiological transition** (`cwp_demog_medicine`, `state_mortality_mult`) | none | (50 + 20 x literacy)% off deaths up to average SoL 10, falling to 0 at SoL 18 |
| rural premium / depth of the transition | 12 / 40 | 9 / 30 |
| SoL at which the transition starts / is complete | 11 / 16 | 15 / 20 |
| share of the rural premium lost without farmland (`premium_fade`) | 0 | 0.55 |

All lasting cuts in deaths add up, so the new one never takes the sum past 65% (`cwp_demog_medicine_ceiling` less
`cwp_demog_known_death_cuts`: health law x level, technologies). A new lasting `state_mortality_mult` in a law or technology must be added there. Outside it: women's suffrage (2 points), state decrees (5 points each) and passing relief: Emergency Relief's -40% in a poor
country brings deaths in that state close to zero while it runs.
Side effect: in a very poor country (medicine at 53 to 60) a health law lowers deaths by another 5 to 12 points, then the
ceiling is reached and further levels only move the cut from one line to the other. Above SoL 10 the room grows again.

The variable is `var:cwp_demog_med`, refreshed with the other terms. Countries born since the last yearly pulse now get
all terms at their next monthly pulse.

**Check by calculation** (births and deaths of every pop in the run's nine saves, 1947 to 1991, replayed with the new
terms on the same living standards; the same method with G's terms gives world growth within 0.2 points a year of the run in every interval).
Real figures: UN and national statistics as printed on Wikipedia's demographics pages, and `population_history.tsv` (from memory).
By the territory of 1947, millions:

| | 1970 G run | 1970 H | real | 1991 G run | 1991 H | real |
|---|---|---|---|---|---|---|
| World | 3,213 | 3,741 | 3,695 | 4,126 | 5,305 | 5,406 |
| China | 676 | 870 | 835 | 900 | 1,385 | 1,175 |
| India, Pakistan, Bangladesh | 591 | 739 | 681 | 786 | 1,077 | 1,102 |
| USSR | 246 | 243 | 242 | 324 | 315 | 290 |
| USA | 210 | 205 | 205 | 279 | 269 | 253 |
| Indonesia with the Dutch territory | 110 | 123 | 129 | 129 | 160 | 199 |
| Nigeria | 52 | 61 | 56 | 72 | 101 | 100 |
| Brazil | 72 | 79 | 96 | 84 | 98 | 152 |
| Mexico | 30 | 34 | 52 | 35 | 38 | 85 |
| Philippines | 23 | 25 | 36 | 27 | 32 | 62 |
| Turkey | 35 | 39 | 35 | 43 | 47 | 55 |
| Germany | 77 | 77 | 78 | 92 | 90 | 80 |
| Italy | 56 | 56 | 54 | 68 | 66 | 57 |
| France | 67 | 67 | 51 | 84 | 83 | 57 |
| Spain | 51 | 58 | 34 | 79 | 100 | 39 |

World births / deaths under H: 36 / 16 in 1950, 32 / 15 in 1970, 29 / 12 in 1991. In this run no pop above 20,000 people nets more than 3.5% a year;
the rules allow up to about 4% (a pop at SoL 10 under laws without women's rights and with strong health care).

**What is left.** The world total is right partly because misses cancel: too many in China, Spain, Germany and Italy, too few in Latin
America and the Philippines. They come from this run's living standards together with the curve. China runs high because no quota policy came in that run (the AI
can choose one, `population-policy.md` in the combined trial build). Brazil, Mexico and the Philippines
stay low because the run took them past SoL 17 early (Mexico 19 in 1965), where the base curve alone already halves
births: Brazil has 21 births in 1970, really 34. Spain stayed at SoL 12 to 1991, so it keeps the growth of a poor country.
France starts too large (54M in 1947, real 41M).

**Full run to 1991 (29 Dec 2026, combined trial build e7a6b0dcc, one observer run): the curve holds.** World 2.44, 2.58, 3.01, 3.77, 4.53 and
5.46 billion in 1947, 1950, 1958, 1970, 1980 and 1991, all within 5% of the forecast; the 1991 figure is 1% above the real one.
In 1991 against history: India with Pakistan and Bangladesh +2%, Nigeria +3%, USA +7%, USSR +9%, China +21%, Indonesia -27%, Brazil and
Mexico -37%, Philippines -44%, Britain +45%, Poland +50%, Spain +146%. No hunger in India or Pakistan, food prices as before. Living standards
in 1991 were lower than in the run before the curve (world 15.2 against 18.7), in rich countries too; over 46 poor countries this does not
go with how many more people they have (correlation 0.00). Replayed and left out: births that follow the living standard 10 to 20 years late.
It mends Brazil and Mexico, but Japan, Poland and Spain grow too much and the world reaches 5.7 billion.

**Is poverty keeping births high, and births keeping people poor? (Spain, 28 Dec 2026, from the saves; nothing built.)** The first
half is real: Spain stays at SoL 11 to 13, so both curves give it about 40 births a year per 1,000 to 1980. Natural growth
alone multiplies it by 2.6 from 1947 to 1991 (2.8 in the run), farmland per person falls to a third and the share of
peasants rises from 56% to 68% by 1975. In 1991 about 40 million Spaniards live off other work than subsistence farming,
as many as the real country had people. The second half is not a general rule: over 51 countries that were poor in 1950
(SoL below 14, over 3 million people), population growth to 1965 has no correlation with the later rise in SoL (-0.05).
Literacy (0.49) and urban share (0.39) in 1950 do. Portugal, poorer in 1950, reached SoL 18.

**Tested and left out: schooling as a second way into the fertility transition.** Replayed with literacy 0.6 to 0.9 opening the
transition whatever the SoL, alone or only with city jobs. Spain in 1991 falls from 100M to between 80M and 97M (real 39M), South
Korea's births from 31 to 19 (real 16). But Brazil, Mexico, the Philippines, Thailand and Indonesia, already too small,
lose more, and the world drops 2 to 5%. It cannot single out Spain because the game's literacy runs high: in 1970 Spain has 0.77,
Thailand 0.77, Pakistan 0.78. For the major update: bring literacy closer to history first, then refit schooling together
with the base and depth. Spain itself needs jobs and wages.

**Not in the calculation:** more people make a poor country poorer. Replayed with up to 1 SoL less, 1991 stays at 5.3 billion.
Food supply for 30% more people, and the changed workforce, need a run.

**Release 0.3.3 (Curve F) is too high, not a target:** 3.47 billion in 1962 (real 3.13) and 6.2 in 1991, of it China 1,637M and the
territory of the USSR 494M. India's 1,125M was about right.

**What players may notice:** between SoL 10 and 14 rising living standards barely lower deaths, because medicine's cut shrinks as the
base falls; a poor group whose own level stands still dies a little more as its country's average rises.

**A run must show:** clean log; `cwp_demog_med` about 53 in India and China in February 1946 and 0 in the USA; the USSR
about 29 in February and 9 by July 1946 (its living standard starts at 14.7, held down by the war, and is 17 by July; seen in the first launch); a country born during the run has the modifier within a month; world 2.55, 2.99, 3.74 and 5.3 billion in 1950, 1958, 1970 and 1991 (5% either way);
the modifier in the tooltip of a state's death rate (the game groups it under "Timed Modifiers", as it does every country modifier added by script). **Knobs:** world too high or low: `cwp_demog_medicine_depth` (5 points move 1991 by about 5%); China, India: `premium_fade`.
