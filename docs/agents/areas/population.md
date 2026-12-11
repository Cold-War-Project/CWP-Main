# Population curve (long-term economy, lever 1)

Branch `econ/population-curve` (JUDGED-2 and DECISIONS call it `econ/demography`; same lever). Spec: the judged
long-term economy plan (JUDGED-2, lever 1, plan A's form), with Jack's D1 (no technology-gated slowdown, 4 Dec 2026)
and D2 (room strength 25, batch arm 20), a default taken on his behalf. Goal: the West grows like it did (US about 150M in 1950 and 250M in 1990, before immigration) while the
poor world stays within a few percent of vanilla, with no date, no technology gate and no per-country rule. The
branch only changes birth and death rates; productivity is a separate design.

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
   in `base_values`; two society techs cut urbanization a level by 10% each, so after both U reads about 20% below
   the true level count), A = its arable land. At most -10%, kept small so Japan is not pushed further down.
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
  runs from `on_yearly_pulse_country`, for every country in `on_game_started`, and monthly until 1946.4.1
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

## Birth lever (11 Dec 2026, lever 2; refit 11 Dec)
The fixed base curve (vanilla breakpoints, floors 12 births and 9 deaths per 1,000 above SoL 25) gives only +0.3% a year in rich countries, so the control US reaches 186M in 1991 against about 252M. The lever puts the baby boom and the slow fertility transition back with a modifier, not with slope keys that did not take effect.

- **Modifier:** `cwp_demog_birth_lever`, `state_birth_rate_mult` 0.01 per unit (state-scope type, carried as a country static modifier like the room and urban terms). Applied by `cwp_demog_update` with `multiplier = var:cwp_demog_birth`, so it refreshes on the same pulses (yearly, game start, monthly to 1946.4.1).
- **Value:** `cwp_demog_birth_lever_value` in `common/script_values/cwp_population_values.txt`, whole percent: shape(average SoL) x (0.25 + 0.05 x `cwp_demog_room`) x knob. The shape is piecewise linear and front-loaded: 0 below SoL 24, ramp to 100 at 28, flat to 32, taper to 0 at 38 and above. The room factor is 0.25 with no room and 1.5 at room 25, so land-rich countries (US, Canada, Australia) get up to six times the boom of land-poor ones. There is no per-country term: room is the existing generic arable-land-per-head measure.
- **Knobs:** `cwp_demog_birth_lever_knob` (default 1; 0 sets the variable to 0 and no modifier is applied; a fraction scales the whole curve), `cwp_demog_birth_lever_room_base` (0.25) and `cwp_demog_birth_lever_room_gain` (0.05).
- **Safety:** the value is never negative and only adds to the birth multiplier, so it cannot lower births or move base net growth below +0.3% a year above SoL 25. The collapse (net negative across a SoL band) came from a base line crossing zero, which the lever does not touch. Below SoL 24 it adds nothing at the country level; the base curve there is not above +1.3% (it is +1.34% at SoL 20, +1.1% at 21, +0.88% at 22 and +0.41% at 24), so the old claim that it needed no lever below 22 was wrong in detail.
- **Granularity (what the lever multiplies):** the country's average SoL picks the lever, but the modifier multiplies each pop's own base birth rate. In a rich country the lower-strata pops still sit at SoL 15-24 on vanilla's steep line (births per head a year: 3.84% at SoL 15, 2.28% at 20, 1.03% at 24, against 1.2% above 25), so the same percentage is worth far more to them. At the peak (+100% x factor) a SoL 15 pop gains +0.96 points a year at factor 0.25 and +5.8 points at factor 1.5 (room 25); at SoL 20 +0.57 and +3.4; at SoL 24 +0.26 and +1.5. The lever-fit simulation prices every country at its average SoL, so it understates this boost where a country has a large poor stratum. Watch the first batch for the poorest pops of the US and its peers growing very fast around SoL 26-32; if they do, lower `cwp_demog_birth_lever_room_gain` first.

Net growth before other modifiers (base: births 12 and deaths 9 above SoL 25; vanilla's lines below):

| Average SoL | 20 | 24 | 26 | 28-32 | 35 | 38+ |
|---|---|---|---|---|---|---|
| lever shape, % | 0 | 0 | 50 | 100 | 50 | 0 |
| net %/yr, lever off | +1.34 | +0.41 | +0.30 | +0.30 | +0.30 | +0.30 |
| net %/yr, room 0 (factor 0.25) | +1.34 | +0.41 | +0.45 | +0.60 | +0.45 | +0.30 |
| net %/yr, room 25 (factor 1.5) | +1.34 | +0.41 | +1.20 | +2.10 | +1.20 | +0.30 |

(Room itself is 0 below SoL 20 and phases in over 20-26, and the separate land-room term adds to the births too.) The curve is non-monotonic around SoL 24-25: births fall below the raised floor from SoL 23.5 and step up to 12 at 25. Accepted.

**Fit (11 Dec).** The first lever (0 below SoL 22, +50% over 30-42, +15% at 50) was front-heavy in the wrong place: on the control run's SoL paths it gave USA 233M but growth rising from +0.95% a year (1950-60) to +1.23% (1980-90), and GBR 117M, FRA 70M, ITA 70M, JAP 110M. Script and results: `population/lever-fit/lever_sim.py` (control growth plus the lever's extra births, monthly, compounded; no feedback on SoL, no migration). A uniform shape cannot reach USA 240M and keep JAP and ITA in range, because the USA's SoL passes 40 by 1980 while Japan's is still near 30; the best uniform fit gave USA about 227M. The room-scaled form above does better:

| 1991, M (history) | control | old lever | refit | target |
|---|---|---|---|---|
| USA (252) | 186 | 233 | 244 | 240-260 |
| JAP (124) | 90 | 110 | 100 | 105-130 |
| GBR (57) | 94 | 117 | 100 | 50-75 |
| FRA (57) | 58 | 70 | 61 | 50-75 |
| ITA (57) | 58 | 70 | 61 | 50-75 |

USA growth by decade (%/yr): 1950-60 about 2.0, 1960-70 1.5, 1970-80 0.7, 1980-90 0.65 (control 0.54, 0.46, 0.69, 0.65), so the boom is front-loaded as intended (a little hotter than history's 1.7% in 1950-60).

Residual misses: JAP stays about 5M under its band (its SoL sits near 27-30 for 30 years and the room factor is 0 there; more lever there would push FRA and ITA past 60 and the USA over 260). GBR is 100M against 50-75M because the control run alone reaches 94M (its control growth is +1.75% a year in the 1970s-80s, far above history); the lever can only add births, so the GBR miss belongs to the base run (migration or annexation), not to this lever. Room for FRA, ITA and JAP is assumed 0 in the simulation (unchecked; only the USA's arable total is documented); a non-zero room there would raise them.

Open: whether the engine applies `state_birth_rate_mult` to the base rate multiplicatively (assumed, as the room term's fit). Other modifiers (literacy -0.19, urban up to -10%, women's suffrage -5%) shrink the birth multiplier of dense countries to about 0.66, so the lever's effect there is partly eaten; the batch is the check.
