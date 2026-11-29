# L2 by production methods: labor-saving mechanization (design, 2026-11-29; approved by the user to build)

Replaces the modifier design of `phase12_L2.md` (draft 1, a yearly controller setting `building_group_<bg>_employee_mult`).
The user asked (2026-11-28) whether production methods could do the job without modifiers; this note is the answer
they approved. It keeps spec 2.2 (R9-2, G2) as decided, "output per worker by production-method tier", so question
L2-A falls away. The V54 test stays on its scratch branch as the fallback's test; this design does not need it.

## 1. What the evidence says

- **The L2 gap in the game is small.** The second observer run (year 1, January 1947) puts the game GDP of the
  labour-scarce rich economies, against target and normalised so the log-population-weighted median country is 1, at:
  USA 0.97, Britain 1.18, Canada 0.95, Australia 0.98, Sweden 0.99, Argentina 0.95, Belgium 1.27, Finland 1.10,
  New Zealand 1.18; below 0.9 only Switzerland 0.76, Denmark 0.79 and a few very small states (Luxembourg 0.47 and
  tiny Gulf and island tags whose figures are noisy). The model's gap (USA 0.62 at the run's prices) is output the
  model does not see (V52). So L2 does little in 1946 and its main work is later: mechanization as labour becomes
  scarce, through the decades of the run.
- **The engine already weighs labour scarcity when the AI picks a production method** [GAME, vanilla
  `common/defines/00_ai.txt`, not overridden by the mod]: a method's score is multiplied or divided by
  `1 + PRODUCTION_METHOD_EMPLOYMENT_CHANGE_FACTOR (2.0) x the share of labour it adds or saves`, and that factor is
  multiplied by `..._NO_AVAILABLE_LABOR_MULT (3.0)` in states with no unemployed or peasant working adults, scaling
  linearly down to none at `..._ABUNDANT_LABOR_FRACTION (0.1)`. Profit enters as `PRODUCTION_METHOD_PROFIT_FACTOR`.
  This is the Lewis turning point in the AI's own rule: a labour-saving method is worth three times as much where the
  surplus labour is gone.
- **The existing automation ladders are not this.** Their 1940s-1950s steps save 2-20% of a building's workers
  (Steelworks 200 of 1,000, Textile Manufactories 555 of 10,000, Tool Manufactories 125 of 5,000), and each carries a
  scripted `ai_value` of 100,000 to 50,000,000, so the AI takes the highest tier it can, whatever labour costs. The
  1946 history assigns them without regard to labour (USA 74% of manufacturing levels on an automation step, India 41%).

## 2. Objects

One new production method group per manufacturing building that has an automation group (25 buildings: every building
whose automation group starts with `pm_no_automation`, from the food industry to shipyards and the arms works), added
to the building's `production_method_groups` (hook line `# cwp_econ hook (L2 mechanization)`). It **stacks with the
automation ladder** (a building runs one method per group), so automation tiers keep their meaning.

| Key | What |
|---|---|
| `pmg_cwp_econ_mech_<building>` | Group "Mechanization", two methods |
| `pm_cwp_econ_labor_intensive` | "Labor-Intensive Methods": no effect; shared by every group (as vanilla shares `pm_no_automation`); the default |
| `pm_cwp_econ_mech_<building>` | "Labor-Saving Mechanization": the building's workers per level x (1 - `SAVE`), every pop type in proportion; extra tools and electricity per level worth `SAVE x jobs x BREAK_EVEN x` the building's value added per worker; no throughput change; unlocked by the technology of the building's first automation step (era 1-2, so most 1946 industrial countries have it); **no `ai_value`**, so the AI's choice rests on profit and the labour factor above |

Values [default]:

| Value | Default | Why |
|---|---|---|
| `SAVE` | 0.25 | A quarter of the workers: enough for Switzerland and Denmark to approach target where their buildings are short of workers (jobs per worker 1.53 and 1.22), small beside the later automation steps (the 1970s-2000s steps save 30-60%) |
| `BREAK_EVEN` | 0.4 | The method's extra inputs equal the wages it saves when the wage is 40% of the building's value added per worker (base prices, the first methods of its groups): roughly a high-wage economy's labour share. Where wages are below that, the method loses money and the profit term counts against it; above it, it pays |
| Input split | half tools, half electricity, by value at base prices | The two goods the 1940s mechanization steps of the ladder already buy |

Worked values (base prices): Steelworks 1,000 workers, value added per worker 0.23 a week (manufacturing average) ->
250 fewer workers, extra inputs 23 a week (tools 0.29, electricity 0.38 per level); Textile Manufactories 10,000 and
0.15 -> 2,500 fewer, inputs 150 (tools 1.87, electricity 2.5). The generator computes each building from the model.

## 3. The 1946 rule (chain step `mechanization`, before `gdp_levels`)

A country's 1946 entries of these 24 buildings start on Labor-Saving Mechanization when, by rule:

1. **its labour reserve is used up**: subsistence workers below 5% of its workforce in the chain's model of the
   history at that point (the AI's own test, no unemployed or peasants, in model terms), and
2. **its game GDP was below 0.9 of target** in the calibration run (second observer run, year 1, normalised as in 1);
   the figures are frozen in `tools/data/calibration/l2_game_ratio_run2.json`, replaced only by a new run, and
3. the owner has the method's technology in 1946.

Otherwise entries keep `pm_cwp_econ_labor_intensive`, and the AI moves them when its scoring says so. Countries the step
mechanizes are not scaled up by L3 afterwards (added to `L3_NO_UP`), so the two never compound. The labour-abundant are
never touched: India, China and the USSR keep their history.

## 4. What it does, and what it does not

- No yearly controller and no script pass: the engine's AI and the player choose the method. The player sees the cause
  on the building ("Labor-Saving Mechanization") and in its tooltip (fewer workers, more tools and electricity).
- **Unverified (V55, the next observer run):** whether the AI adopts the method where labour is scarce and leaves it
  where labour is abundant. The score's labour factor favours saving labour everywhere (by 1.5 where labour is abundant,
  2.5 where it is not, for a quarter saved), and only the profit term holds it back where wages are low. If the AI
  adopts it in India too, `BREAK_EVEN` is raised (dearer inputs); if nowhere, lowered.
- Input demand: more tools and electricity wherever it is adopted; the run's goods lines show the price response.
- Not in this build: urban facilities, power and private infrastructure (no automation groups to mirror, and the gap
  is in manufacturing economies); the post-1960 method-ladder throughput of draft 1 (the automation ladder already
  carries throughput up to +25%); Venezuela, Bolivia, Uruguay (their gap is oil and mining, open for 12c); Industrial
  Decline needs no change (fewer workers per level from a chosen method is an ordinary method change, which the decline
  rule already sees as automation does: FP 16.6).

## 5. Fallback

If V55 shows the AI ignores wages (adopts everywhere or nowhere whatever `BREAK_EVEN`), the modifier design of
`phase12_L2.md` returns, with the V54 test on `econ/v54-test`.

## 6. Instrument

The COUNTRY line gains `mech_levels`: levels of the country's buildings running Labor-Saving Mechanization, for V55.

## 7. Built (2026-11-29, commit `80817d95d`)

- `tools/gen_mechanization.py`: 25 groups, 25 methods plus the shared default, 25 hook lines in
  `common/buildings/01_industry.txt` (rerunnable: a second run adds none). Workers per level fall by a quarter
  (Steelworks 1,000 -> 750, Textile Manufactories 10,000 -> 7,500); extra inputs per level from tools 0.25 /
  electricity 0.33 (synthetics plant) to tools 6.56 / electricity 8.75 (consumer electronics). Textile Manufactories
  need no technology (their first automation step has none).
- Chain step `mechanization` (`tools/conv_mechanization.py`), with a third condition added while building: **the
  country's buildings offer more jobs than it has workers**, so the freed workers have jobs to go to (without it the
  model had Austria and Syria losing output; both still qualify at this point of the chain). 11 countries qualify:
  Greenland 0.07, Qatar 0.11, Iceland 0.15, Maldives 0.29, Saudi Arabia 0.40, Luxembourg 0.47, Bahrain 0.52,
  Switzerland 0.76, Denmark 0.79, Syria 0.86, Austria 0.87 (game ratio, run 2, year 1); the method is set on 149
  entries, 766 levels (Switzerland 262, Austria 243, Denmark 192, Luxembourg 28, Saudi Arabia 22, Syria 19); 68 entries
  skipped where the owner lacks the technology (the small Gulf and island states, mostly).
- **The 1946 effect is small**: predicted game ratio (run 2 times the model's change) Switzerland 0.76 -> 0.81,
  Denmark 0.79 -> 0.82, Luxembourg 0.47 -> 0.49, Austria 0.87 -> 0.85. Manufacturing is a minority of these
  economies' jobs, so a quarter saved there raises staffing elsewhere a little. Section 2's claim that Switzerland and
  Denmark "approach target" was the design's estimate, not borne out; they stay near 0.8 (decision 6 of
  `phase12_L2.md` accepted Switzerland there). The method's main work is the AI's adoption over the run (V55).
- Instrument: COUNTRY lines carry `mech_buildings` (buildings running the method).
