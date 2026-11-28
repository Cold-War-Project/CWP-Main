# L2 draft 2 (independent planner; brief `designs/phase12_L2_brief.md`)

Saved verbatim from the planner's report, 2026-11-28. Not approved; the judge's verdict and the design put to the user
are in `designs/phase12_L2.md`.

**Summary.** Tying productivity to the production-method tier cannot by itself lift the fully employed economies, because in 1946 they have the same technology as the rest. The USA owns 42 era_1 and 18 era_2 technologies, the USSR 42 and 16, France 42 and 19, Sweden 42 and 11 (`tools/out/owner_techs_1946.json`). Their history production methods are also similar, and the AI re-picks methods by technology within months anyway. The one simulated quantity that separates the whole L2 class from everyone else is **labour scarcity**: almost none of their workforce is left in subsistence (jobs per workforce 1.04 to 3.18).

So L2 has two parts:
- **L2a, "Capital Deepening".** A country throughput bonus that grows as the share of the workforce outside subsistence goes above 80%. It is computed in the existing yearly pass. This part closes the 1946 gap.
- **L2b, labour-saving automation.** The automation methods are re-sized so each step really raises output per worker. This part makes "output per worker rises with the method tier" true from 1946 onward.

With the default bonus (+50% at most) and L3 rerun, 10 of the 17 meaningful L2 tags land within x1.25 of their target. The USA (0.74), Switzerland (0.62) and Argentina (0.59; 0.71 if construction counted zero) do not.

All numbers are the planner's own read-only calculations from `tools/out/model_gdp_levels.json`, `plan_levels.csv` and the PM files, repeating the planner's logic. They are **estimates**, not runs of `plan_levels.py`.

## 1. Mechanism

### What the data says
1. **Value added per filled job is about the same everywhere**: USA 11.5, Russia 10.6, Japan 10.0, France 10.3, Britain 10.8, Sweden 7.8, Switzerland 8.6 (game money a year, base prices, history PMs). A fully employed USA at world-standard productivity is exactly the 0.53 it shows now.
2. **The method tier barely separates countries in the 1946 history.** Share of jobs on era_2 methods: USA 16%, France 13%, Brazil 18%, Chile 27%, but Canada 2%, Sweden 3%, Britain 4%, Russia 3%. About half of all jobs everywhere are on methods with no unlocking technology (retail on open-air markets, government, base process methods); the USA alone has 13.6M retail jobs on `pm_open_air_markets`. Automation steps in the history do not separate them either: Brazil has 65% of its manufacturing levels on automation step 2, India 41%, the USA 31%.
3. **The main method ladders already raise output per worker with the tier**, at the same employment per level: retail 625 -> 1160 -> 1575 -> 3230 value added per level a week; textiles 1450 -> 2100 -> 3093 -> 4344; offices 708 -> 5540. **The automation methods are the exception: they lower it.** Robotic textile automation cuts 22% of jobs but takes away 52% of value added before its +15% throughput (GDP doc 6.1's "robotic textiles 5.8 against 7.5").
4. **Labour-saving alone has a hard ceiling.** If every job were filled, a country could reach only ratio x jobs/workforce: USA 0.72, Sweden 0.72, Switzerland 0.67, Denmark 0.71. In practice a tier-based cut in jobs per level reaches only 0.56 to 0.62, because half the jobs sit on base methods. L3 cannot add levels either: the planner never scales a fully employed country up.

### Chosen design
**L2a, Capital Deepening (carries the 1946 calibration).**
- Labour scarcity `S = formal employment / (formal employment + subsistence + informal + unemployed workforce)`; formal employment is the agriculture, industry and services sector sums the yearly stage pass (FP 3.1) already makes.
- Bonus `b = B_max x clamp((S - S0) / (1 - S0), 0, 1)`, `B_max` = 0.5, `S0` = 0.80 [default].
- Applied yearly as one country modifier `cwp_econ_capital_deepening` carrying `building_group_bg_manufacturing_throughput_add`, `building_group_bg_urban_facilities_throughput_add`, `building_group_bg_power_throughput_add`, `building_group_bg_private_infrastructure_throughput_add`, each 0.01 per point, `multiplier = 100 x b`.
- Not covered: farms and logging, plantations, mines and oil, public services, the Urban Center, construction, government and military (phase 7a ladder and food security, phase 1 world supply sizing, provider coverage sizing, Urban Center funding steps).
- Reasons: simulated (moves when peasants enter formal jobs, no date or tag); established name ("capital deepening"; the Lewis turning point, the Habakkuk view of American labour); changes every economy as it develops (Western Europe and Japan pass S0 in the 1950s-70s, Korea and Taiwan later, China partly by the 2010s, India not); in the mod's terms building levels are capital, the L2 class is where levels exceed workers, and the engine leaves that extra capital idle.
- Player text: "Capital Deepening: +X% throughput in industry and services. 97% of your workforce is outside subsistence; where labour is scarce, firms use more machinery per worker."

**L2b, labour-saving automation (carries the tier shape after 1946).** `tools/gen_manufacturing.py` re-sizes the employment cut of each automation step in `01_industry.txt` (inputs and throughput unchanged) so output per worker at step k equals the no-automation figure x g_k, g = {1: 1.10, 2: 1.25, 3: 1.45, 4: 1.70, 5: 2.00} [default], reference the building's main method of the same era; the cut never exceeds 75% (`MAX_CUT`), so every building keeps jobs (V20). Example: textiles step 1 cut 5.5% -> about 10%; step 2 11% -> about 26% [estimate]. Only employment lines change. Under `ai_selection = most_profitable` (C4) automation pays where wages are high.

### Alternatives rejected
| Alternative | Why rejected |
|---|---|
| One throughput factor per technology era or tier | Same technology in the USA, USSR, Japan and France; raises Russia and Japan as much as the USA; L3 then cuts their factories further and the Nordics lose ground. GDP doc 6.2 found the best fit gives every tier the same value |
| Throughput on higher-tier methods (FP 45.3 read literally) | Tested at +20% era_1 / +40% era_2: USA 0.59, Sweden 0.61, Switzerland 0.46. Mostly absorbed by the money unit; the AI re-picks methods anyway |
| Labour saving only | Ceiling at full staffing; kept as L2b for after 1946 |
| Bigger economy-of-scale cap | About uniform gain (USA +16%, India +14%, Japan +13%, Sweden +9%, Denmark +8% at cap 20); belongs in the model as a correction |
| Modifier from GDP per head or wages | Circular |
| Literacy or education | Does not separate the USA from Britain, the USSR or Japan in 1946 |
| Prices | Decided (G1) |
| Per-country factor | Decided by tag |

## 2. Numbers

| Key | Value | Owner |
|---|---|---|
| `cwp_econ_param_capital_deepening_max` | 0.50 (tested 0.40 and 0.60) | `gen_econ_yearly.py` |
| `cwp_econ_param_capital_deepening_start` | 0.80 | `gen_econ_yearly.py` |
| `cwp_econ_param_capital_deepening_step` | 0.01 (re-apply only when b moves by more) | `gen_econ_yearly.py` |
| `AUTOMATION_GAIN` | {1: 1.10, 2: 1.25, 3: 1.45, 4: 1.70, 5: 2.00} | `gen_manufacturing.py` |
| `MAX_CUT` | 0.75 | `gen_manufacturing.py` |

B_max is the smallest round value that brings Britain and Belgium to target without an L3 cut; S0 = 0.8 keeps France (S 0.79) and every labour-surplus economy at zero; g_k follow 1950-2000 manufacturing labour productivity growth of about x1.3 a decade (from memory).

Model check (L2a in the model, S = jobs/workforce capped at 1 after scaling; L3 rerun with its rules; L2b left out, about +2-3% for the USA in 1946):

| Tag | Ratio now | B 0.5 | B 0.5, construction 0 | B 0.6 | L3 m after (B 0.5) |
|---|---|---|---|---|---|
| USA | 0.53 | 0.74 | 0.74 | 0.79 | 1.00 |
| GBR | 0.71 | 1.00 | 0.99 | 1.00 | 1.00 (0.63 at B 0.6) |
| ARG | 0.41 | 0.59 | 0.71 | 0.63 | 1.00 |
| CAN | 0.59 | 0.79 | 0.82 | 0.82 | 1.00 |
| BEL | 0.70 | 1.00 | 0.99 | 1.00 | 1.00 |
| AST | 0.56 | 0.79 | 0.83 | 0.84 | 1.00 |
| SWE | 0.58 | 0.83 | 0.85 | 0.87 | 1.00 |
| CHL | 1.03 | 1.26 (to the 0.2 floor) | 1.24 | 1.31 | 0.20 |
| SWI | 0.44 | 0.62 | 0.63 | 0.65 | 1.00 |
| DEN | 0.58 | 0.83 | 0.84 | 0.88 | 1.00 |
| FIN | 0.91 | 0.99 | 0.97 | 1.01 | 0.74 |
| NOR | 0.89 | 1.00 | 1.00 | 1.01 | 0.23 |
| NEJ | 0.83 | 1.21 | 1.32 | 1.29 | 1.00 |
| NZL | 0.62 | 0.91 | 0.91 | 0.96 | 0.20 |
| LUX | 0.59 | 0.86 | 0.86 | 0.92 | 1.00 |
| ICL / KUW | 0.56 / 0.54 | 0.78 / 0.86 | 0.76 / 1.06 | 0.82 / 0.92 | 1.00 |

10 of 17 within x1.25 at B 0.5; 12 of 17 at B 0.6 or at B 0.5 with construction counted zero (BHN, MLD, GRN, QAT excluded: broken history). Short: USA about 0.74 (job mix: 13.6M open-air retail jobs, 7.3% of jobs in providers, 5% on farms); Switzerland 0.62-0.66 at any sensible B (value added per job 8.6); Argentina limited by construction and over-building. Construction's share of the gap: NEJ about 84%, ARG about 31%, AST 18%, CAN 15%, SWE and DEN about 9%, SWI 5%, the others 3% or less; the construction resize and L2 add up.

General: Russia, Japan, France, Brazil, Italy, India and China have S below 0.8, so b = 0 and their L3 factors are unchanged (RUS 0.49, JAP 0.58, BRZ 0.33, FRA 1.05, India 0.92); the money unit is unchanged. Over-built countries at the floor get richer: Mexico 1.05 -> 1.25, Colombia 1.17 -> 1.38; South Africa to the 0.2 floor; Czechoslovakia and Portugal scale less; small over-built tags gain (ERI, WPP, SLL, NAM, MAO, OMA, ABU, DJI).

## 3. Interactions

- **L3** must be rerun with L2a inside its model (b(S) with S at the scaled levels; GDP not monotonic in m, so grid search). Re-scaling at B 0.5: Norway 0.23, New Zealand 0.20, Chile 0.20, Finland 0.74, South Africa 0.20. Model corrections to add: economy of scale (+1% per level, cap 20), the stage modifier `cwp_econ_stage_industrial` (+5% manufacturing), optionally the PM state the AI reaches (a crude test gave about x1.27 for all, Sweden, Switzerland, Denmark and New Zealand 15-20% more than the USA [estimate]): V52 and the 1947 snapshot before a final B.
- **Additions:** no effect (S below 0.5 in all).
- **B2B services (phase 8):** throughput scales inputs, so the L2 class buys about 50% more professional and digital services; value shares unchanged.
- **Mining:** not covered; the L2 class's input demand rises up to 50%, moving the post-L3 surplus (ferroalloys 1.25, coal 1.19, non-ferrous 1.29, industrial minerals 1.38) toward 1.0 or a shortage.
- **Farms:** not covered; the food industry is, so grain demand rises.
- **Providers and Urban Center:** not covered; urbanization counts levels; L3 re-cuts move urbanization (12c re-fit).
- **AI methods:** L2a is not a PM (V18 does not apply); L2b makes automation more profitable in high-wage economies; whether the large static `ai_value` on automation methods overrides profitability is [VERIFY].
- **AI construction:** higher profit may keep the AI building in labour-short economies; watch vacancies.
- **Prices and employment:** L2a keeps workers and raises output; the L2 class makes about half the world's manufacturing and services; world gross output in covered groups about +25% at B 0.5 [estimate], much of it intermediate; expect consumer manufactures 5-15% cheaper in the first years, not fewer jobs [estimate]; in-game GDP at market prices shaves the gain, so B may need to be higher. L2b: fewer jobs, same output, a few per cent of manufacturing jobs freed in 1946.
- **Informal Economy:** informal workers must count as surplus labour in S (one tagged hook line).

## 4. Files and order of work

1. Model first: `gdp-calibration/model.py`, `gdp.py`, `plan_levels.py`, `report.py`, `verify_levels.py` (read the L2a parameters from the generated script values; add b(S), economy of scale behind a switch, the stage modifier, grid search); then `chain.py --dry`.
2. `tools/gen_econ_yearly.py`: parameters, `cwp_econ_sector_unemployed`, the informal hook, `cwp_econ_labour_scarcity`, the bonus value, static modifier `cwp_econ_capital_deepening`, remove/re-add in `cwp_econ_yearly_country`, text. Optional overview line.
3. `tools/gen_manufacturing.py`: L2b (`AUTOMATION_GAIN`, `MAX_CUT`; shared automation groups by a job-weighted reference or split per building), balance comments, PASS line.
4. `tools/gen_calibration.py`, `read_calibration.py`: `capital_deepening=`, `labour_scarcity=`, automation step shares.
5. Chain rerun (only `gdp_levels` output changes).
6. Docs.

## 5. Tests

Launch (no new error lines; the modifier on USA, GBR, CAN, SWE, SWI near b 0.5, absent on RUS, JAP, HND, FRA, BRZ; tooltip on screen); V52 extended (GDP after one week and after the first yearly pulse, against the model with L2a and economy of scale; USA, GBR, CAN, SWE, SWI, ARG, HND, RUS, JAP, MEX, BRZ); observer runs 1946-1955 three per arm (GDP against Maddison 1950, S stability at least 0.95 in the L2 class, the price ladder, construction and vacancies, automation step shares); one run to 1975 (do Western Europe and Japan cross S0 in the 1960s?). Fallbacks: stepped modifiers `_1`..`_5` if a script-value `multiplier` fails; list child groups if a group modifier does not reach them; lower B_max or leave `bg_urban_facilities` uncovered if prices collapse; removals or S0 0.85 if Mexico or Colombia read high.

## 6. The reverse for the USSR and Japan

Historically the truer lever, but not in L2 and not before the 12c runs. No simulated signal separates them from countries L3 scales the other way (S / m: RUS 0.39 / 0.49, JAP 0.52 / 0.58, NET 0.58 / 0.64, ITA 0.71 / 0.62, DDR 0.86 / 0.72, BRZ 0.41 / 0.33, POL 0.51 / 1.45, CZH 0.93 / 1.23), and none in technology. The size needed: about -51% throughput for Soviet and -42% for Japanese covered buildings; a penalty side on the curve would hit India's and China's modern sectors and force the additions to be re-planned. Restoring levels costs about +4,200 Soviet scalable levels and Japan about x1.7 (memory and speed), Urban Center and provider re-fits, doubled military-industrial capacity. Keep L3's cuts; study an "L2-reverse" after 12c, testing first whether restored levels would run understaffed for lack of qualified pops.

## 7. Risks and open questions

1. B_max 0.5 or 0.6 (0.6: USA about 0.79, but L3 cuts Britain and Belgium to about 0.63).
2. USA and Switzerland short under any general rule: accept, or a researched pass on low-value US jobs and the Swiss job mix?
3. Over-built countries at the floor get richer (Mexico 1.25, Colombia 1.38, Chile 1.26, Nejd 1.21): removals or a higher S0?
4. About +25% gross output in industry and services and a fall in consumer-goods prices to be measured.
5. The L3 rerun cuts small L2 countries hard (Norway 0.23, New Zealand and Chile at the floor); New Zealand already goes to 0.2 at baseline, a history oddity.
6. The construction resize should go first or alongside.
7. Feedback: L2a rewards absorbing surplus labour and is lost when subsistence grows; watch AI over-building.

## Assumptions and unconfirmed points

- Every number is an estimate from a re-implementation of `plan_levels.model()`, not a run of the repo's scripts; the AI-upgraded PM test is crude.
- [VERIFY] `add_modifier` with a script-value `multiplier`; `building_group_bg_urban_facilities_throughput_add`, `_power_`, `_private_infrastructure_` (in `modifier_types_potential.txt`, not in use; `building_group_bg_manufacturing_throughput_add` is in use); group modifiers reaching child groups; the engine's economy of scale in this mod; throughput scaling inputs and outputs together; the AI's method choice with large static `ai_value`; reading unemployed workforce in the yearly pass; informal employment outside the sector sums; in-game S equal to the model's ratio.
- The productivity growth rate, the Habakkuk and Lewis framing, and the US/UK ratio are from memory.
- L2a leaves out mines, oil, farms, logging and plantations [default] (cost: Canadian and Argentine resource sectors).
- The L3 factors cited are the current `plan_levels.csv` (RUS 0.497, JAP 0.577); the brief's 0.38 and 0.45 are scalable-level ratios after rounding, not reconciled.
