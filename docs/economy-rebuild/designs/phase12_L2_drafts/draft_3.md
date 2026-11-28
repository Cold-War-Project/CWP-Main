# L2 draft 3 (independent planner; brief `designs/phase12_L2_brief.md`)

Saved from the planner's report, 2026-11-28 (tables and figures as reported). Not approved; the judge's verdict and the
design put to the user are in `designs/phase12_L2.md`.

**Title: labour productivity by production-method tier.**

All numbers come from read-only Python runs over `docs/economy-rebuild/tools/out/model_gdp_levels.json`, the planner logic of `gdp-calibration/plan_levels.py` copied into memory, K re-fitted each time, the L3 rerun approximated (assumptions). Estimates.

## 0. What the data says before any design
1. **A general uplift does almost nothing for the L2 countries.** The planner fixes K so the population-weighted median country needs m = 1; anything that raises every building's value added raises the median, and K absorbs it. Uniform value added x1.5: USA 0.53 -> 0.57, K 1205 -> 860. Value added x1.3 / x1.6 on era 1 / era 2 methods: USA 0.62; Russia, Brazil, Japan rise too; AOZ reaches 2.30.
2. **The 1946 history puts every country on nearly the same tiers.** Jobs on era-2 methods: USA 16%, BRZ 18%, FRA 13%. Manufacturing on automation: USA 0.75, BRZ 0.97, HND 0.56. Most entries sit on the lowest base method: every `building_retail` is on `pm_open_air_markets` (`conv_urban_center.py` sets it), 12.8% of US jobs at 5.4 value added per job. Starting technology does not separate the L2 countries: production tier 1 (all of era 1) is shared by 22 tags, including RUS, JAP, FRA, ITA, NET, AOZ; era-2 technologies are added one by one (USA +5).
3. **The base ladders already raise output per worker by tier** at equal jobs: motors 1450 -> 2500 -> 4050 -> 5239, offices 708 -> 1490 -> ..., retail 625 -> 1160 -> 1575 -> 3230, logging 1100 -> 1750. What is missing: countries are not on the tiers their technology allows, and the frontier economies lack the 1940s technologies they used.
4. **What separates the L2 countries in the model is labour scarcity** (jobs per worker USA 1.35, ARG 2.13, SWI 1.53; run at workforce / jobs). A lever that cuts jobs per level at the same output raises GDP only where labour is the constraint; elsewhere the freed workers go to subsistence. K hardly moves under it (1205 -> 1189).

**Construction.** Construction purchases as a share of other value added: KUW 29.1%, ARG 24.7%, NEJ 14.1%, AST 9.0%, CAN 7.8%, SWE 5.6%, DEN 4.7%, SWI 3.8%, USA 2.1%, NOR and LUX 2.0%, BEL 1.4%, NZL 1.1%, GBR 0.8%, CHL, FIN, ICL 0%. With construction counted 0 and K re-fitted: ARG 0.41 -> 0.51 (about a quarter of its log gap), NEJ 0.83 -> 0.92, everyone else 0.03 or less. With L2 as below, ARG ends at 0.85 (0.88 with construction 0); ARG still has 1.8 jobs per worker after L2: over-built as well as unproductive.

## 1. Mechanism
Three parts; only A is a runtime rule, B and C are the 1946 start.

**A. Fewer workers per level on higher method tiers** ("labour productivity", "mass production").
- The `building_employment_<pop>_add` lines (`level_scaled`) of every method with positive employment are multiplied by a factor for the method's tier (era of its unlocking technology, `gen_manufacturing.tier()` with the `DECADE` override; no technology = tier 0). Output and inputs per level untouched. The automation methods' negative employment lines stay, with a floor guard so no pop type goes below a minimum and every building keeps jobs (V20).
- Scope: manufacturing and urban facilities (retail, service sectors, office blocks, hotels, banks, telecoms, entertainment). Excluded: farms, plantations, ranches (7a ladder), mines (phase 1 output index), providers (locked jobs), Urban Center, government, military, Informal Sector, landmark skyscrapers.
- Why a jobs cut, not throughput: output per worker rises without adding goods per level; breaks no balance, keeps phase 8's B2B shares and phase 1's equal-value mining inputs.
- Where labour is scarce it raises GDP; in labour-surplus economies it reproduces the dual economy (capital-intensive industry employing few). The AI's choice works for it (higher tier, same output, fewer wages, more profit), so nothing needs a lock (V18).
- Services climb more slowly than manufacturing (Baumol's cost disease), which moves employment toward services as countries climb after 1946.

**B. The 1946 start: run the methods the owner can run.** A new chain step sets each history entry's base and secondary methods to the most profitable one its owner's 1946 technologies unlock (value added at base prices minus a reference wage x jobs), skipping automation groups, law-locked groups and the groups other steps own (farms, mines, providers, Urban Center, offices' Building Form). Needed because the AI makes these switches within months anyway (V18), so the model at history methods describes an economy the game does not run. Without it C does nothing (run H: package + rule at history methods: USA 0.55).

**C. 1946 starting technology for the frontier economies.** A new starting package of the 1940s production and society technologies whose methods were in use in 1946 (part of the 44 era-2 ones; list to be checked), for the countries whose 1946 industry used them: USA, CAN, GBR, AST, NZL, SWE, SWI, DEN, BEL, LUX, and ARG [VERIFY]. History data, like the existing "Technologies in use in 1946 that the tier package lacks" lines in `common/history/countries`. Afterwards everything is simulated. The package is the only per-country input: a starting condition, like L3's levels and starting literacy. Without it the rule cannot reach the targets (run A, rule only, own technologies: USA 0.53).

**Legibility.** American motor works, sawmills, shops and offices run the 1940s methods, which need fewer workers per level for the same output; the method tooltip shows the employment, the building's productivity figure the result [VERIFY wording]; wages should rise with productivity [VERIFY]. The same ladder carries India or Brazil up as they research.

**Rejected:** uniform or technology-carried throughput (absorbed by K, inflates inputs); throughput by tier (lifts RUS, JAP, AOZ, BRZ; AOZ 2.30); one multiplier per country technology tier (GDP doc 6.2; tier 1 holds the over-endowed economies); a higher economy-of-scale cap (USA 15%, SWE/DEN 8%, AST 7%, but HND 14%, CZH 14%, JAP 14%); a modifier from literacy or GDP (circular, needs a pass, literacy does not separate); rebalancing automation into wage-driven value-raising steps (sound, but the history holds automation shares 0.56-0.97 everywhere and `ai_value = 100000` probably forces the choice [VERIFY]; left for later); prices (G1).

## 2. Numbers

`JOB_FACTOR` (workers per level against tier 0), `gen_productivity.py`:

| Tier (era) | 0 | 1 | 2 | 3 | 4 | 5+ |
|---|---|---|---|---|---|---|
| Manufacturing | 1.00 | 0.70 | 0.50 | 0.40 [default] | 0.32 [default] | 0.26 [default] |
| Urban facilities | 1.00 | 0.85 | 0.70 | 0.65 [default] | 0.60 [default] | 0.55 [default] |

Eras 0-2: the smallest values that put every L2 tag within x1.25 except Switzerland (flat 0.80/0.60: USA 0.80, SWI 0.77; flat 0.75/0.55: USA 0.84, SWI 0.80). Eras 3+ extrapolated, to be checked against Maddison 1970. Combined with the base ladders' value-added rise: motors x3.4 at era 2 (1946 USA), about x14 at the top step (about x4 from 1946 to the end of the present tree; the tree beyond 1980 is unbuilt).

**Model check, run I** (rule + B and C, AI choice everywhere, reference wage 0.15 a week; package to 17 tags; `*` where L3 cuts or raises after L2):

| Tag | Before | After L2 (and L3) |
|---|---|---|
| USA | 0.53 | 0.80 (1.05 jobs per worker) |
| GBR | 0.71 | 1.00 * |
| ARG | 0.41 | 0.85 |
| CAN | 0.59 | 0.86 |
| BEL | 0.70 | 1.00 * |
| AST | 0.56 | 0.95 |
| SWE | 0.58 | 1.00 |
| CHL | 1.03 | 0.99 * |
| SWI | 0.44 | 0.79 |
| DEN | 0.58 | 0.92 |
| FIN | 0.91 | 1.05 |
| NOR | 0.89 | 1.00 * |
| NEJ | 0.83 | 1.28 |
| NZL | 0.62 | 1.00 * |
| LUX | 0.59 | 0.99 * |

Within x1.25: all but SWI (just short) and NEJ (just over). USA at the bound (steeper factors 0.75/0.55 -> 0.84). Full staffing assumed; after L2 most are near one job per worker.

**Non-L2:** L3 factor USSR 0.50 (applied x0.38) -> about 0.79; Japan 0.58 (x0.45) -> 0.71; Brazil 0.34 -> 0.57; France 1.06 -> 1.25; Italy 0.62 -> 0.75; AOZ at the floor 1.55 -> 1.24; Mexico at the floor 1.05 -> 1.02; India (no scaling up) 0.92 -> 0.73; ROC/PRC about 0.86-0.92 -> about 0.62-0.66. India, China and other subsistence economies get poorer in 2011 dollars because K falls 1205 -> 871 (the median country's buildings gain from B, subsistence does not).

## 3. Interactions
- **L3** must be rerun after L2 (the chain does: `gdp_levels` last). Russia x0.38 -> about x0.79, Japan x0.45 -> about x0.71, which answers much of goal 5. L1 needs retuning: about x2.7 instead of x2 [estimate], or researched additions for India and China.
- **B2B inputs:** unchanged (inputs untouched); tier-4+ methods gain more per worker than their 3-12% service share costs. Run `gen_manufacturing.py` first, then `gen_productivity.py`.
- **Mining inputs, farm ladder, providers, Urban Center funding:** untouched by exclusion.
- **AI methods:** B starts where the AI would go; A makes the higher tier more profitable; risk: reverting when higher-tier inputs are dear.
- **Prices and employment:** the rule adds no goods per level; in labour-scarce economies output rises through staffing (US building output about +30%, staffing 0.73 -> about 0.95); world building jobs about x0.89, freed workers in labour-surplus economies become peasants or unemployed (fewer jobs, not lower prices). B is the large supply shock: world gross output value about x1.4 at full staffing (est.); the game makes that shift anyway (V18). Expect price falls for upgraded consumer goods until wages and demand follow. US wages should rise [VERIFY].
- **Urbanization:** fewer jobs per level lowers W in advanced states (USA jobs x0.78); re-fit in 12c, re-size providers.
- **Industrial Decline (FP 16.6):** fires on manufacturing employment falling more than 10% in a year; a tier-1 -> tier-2 upgrade can cut manufacturing jobs up to 29%, so labour-saving upgrades would trigger it in growing states. Fix in the same phase: measure against offered jobs or levels [default, user's call].

## 4. Files and order of work
1. New `tools/gen_productivity.py`: `JOB_FACTOR[group][tier]`, `MIN_JOBS`; reads employment lines from a frozen base commit; writes employment lines in `common/production_methods/01_industry.txt` (after `gen_manufacturing.py`) and the urban-facilities methods in `06_urban.txt`; recomputes `# balance:` comments; prints jobs per level by group and tier; a line in `.claude/rules/economy.md`.
2. New `common/scripted_effects/cwp_econ_starting_technologies.txt`: `cwp_econ_starting_technologies_1940s = { add_technology_researched = ... }`, each technology checked against 1946 use [VERIFY; e.g. `shopping_malls`, `solid_state_electronics` probably too late]; one line in each recipient's `common/history/countries` file (hand edit to a shared history file).
3. New chain step `pm_start` (`tools/conv_pm_start.py`) after `agri_org`, before `gdp_levels`: owners' 1946 technologies from the country history and starting effects; `WAGE_REF`, skipped groups; method strings only; prints entries changed and value added before and after.
4. `gdp-calibration/model.py` reads history methods, so B reaches it; optionally economy of scale.
5. Rerun the chain from pristine `3316f3766`; retune L1; fix the Industrial Decline measure (`gen_econ_passes.py` [VERIFY owner]); 12c re-fit and providers.
No new runtime script, no loop over pops or buildings, no new modifier type. Optional `_desc` lines (V48) and a "Labour productivity" concept [VERIFY].

## 5. Tests
- Static: `check_mod`; floor-guard report; chain `--dry` totals.
- V52 extended (one week): GDP of USA, GBR, SWI, ARG, HND, RUS, JAP, BRZ against the model; the GDP tooltip by sector answers construction.
- New test (one year of AI play, instrument COUNTRY lines): does the AI keep the upgraded methods (`has_active_production_method` on e.g. `pm_high_compression_engines_motors`, `pm_enclosed_arcades` in USA and BRZ at start and after a year); does US staffing rise toward 95%; do GDP per job (USA/SWI against HND/BRZ) and US wages rise?
- Observer 1946-1970 (three runs): GDP per head to Maddison 1950/1960/1970, unemployment in labour-surplus states, prices, Industrial Decline counts.
- Fallbacks: if the AI reverts tier-2 methods, lower their inputs or let L3 take the gap; if unemployment rises in poor states, soften the urban factors; if the package cannot be defended, steepen era 1 and accept USA/SWI near 0.7.

## 6. The reverse for the USSR and Japan
Not in L2. With L2 and B the USSR's L3 factor rises from x0.38 to about x0.79 and Japan's from x0.45 to about x0.71 (est.), removing most of the "few factories" distortion. USSR: a residual lever could be a law-based penalty under Command Economy (negative `building_throughput_add`; Kornai's "soft budget constraint"), general and legible but a politics decision; L3 would then restore about 2,000 more Soviet levels (memory, early Soviet military strength). Japan: its 1946 gap was war damage and input shortages; a decaying start modifier borders on "the calendar decides"; leave it to markets and L3. Decide after V52 and the first observer runs.

## 7. Risks and open questions
1. Is the frontier technology package (C) acceptable as 1946 history; who gets it (ARG?), which technologies survive a fact check?
2. Do you accept that B raises world gross output about x1.4 and lowers K, making subsistence economies poorer in 2011 dollars (India 0.92 -> 0.73), so L1 is retuned or additions made?
3. Industrial Decline: measure against offered jobs or levels, or accept it firing on upgrades?
4. Steeper factors to put the USA clearly inside x1.25 (e.g. 0.60/0.40) and let L3 add US levels (cost: more labour released in poor countries)?
5. Switzerland at about 0.79-0.80: accept, or researched additions (financial services)?
6. Urbanization and providers move with jobs: re-fit in 12c.
7. Post-1946 calibration needs runs to 1970; 2020 cannot be checked until the tree beyond 1980 exists.

## Assumptions and unconfirmed points
- Estimates from in-memory runs over the pre-L3 model; planner reproduced (K by median required m, L3 levels, classes), L3 rerun approximated (scale class -> m-grid; still fully employed -> unchanged; floor -> 0.2); the `L3_NO_UP` rule for addition tags not applied, so India's 0.99 in the printout is wrong, 0.73 is its figure; shorter bisection depths; baseline reproduced exactly (K 1205, USA 0.53).
- B used an AI-choice approximation in every group (highest unlocked method by base-price value added minus 0.15 a week per job, skipping automation and locked groups); the real step would be narrower.
- Starting technologies parsed from `common/history/countries` plus `00_starting_inventions.txt`, prerequisites ignored; the package in the runs was all era 1 + era 2 production and society technologies (44 of era 2) for 17 tags.
- [VERIFY] the AI with `most_profitable` keeps the higher-tier base method at 1946 prices; `ai_value = 100000` on automation; wages follow productivity and the panel shows a productivity figure; what the engine does with a history PM whose technology the owner lacks.
- [GAME, spec 4.1 and use in the mod] `building_employment_<pop>_add` in `level_scaled`, `has_active_production_method`, `building_throughput_add`, `building_economy_of_scale_level_cap_add`; vanilla economy of scale +1% per level, cap 20 (`00_code_static_modifiers.txt`).
- [VERIFY] the Industrial Decline measure and its generator; each technology in the 1940s package; eras 3+ behaviour [default].
