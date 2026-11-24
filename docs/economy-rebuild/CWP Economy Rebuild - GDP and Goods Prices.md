# CWP Economy Rebuild – GDP and goods base prices

| | |
|---|---|
| **Question** | Which goods base prices would give countries historically accurate GDP in the mod? (Lead developer's request, 2026-11-24) |
| **Date** | 2026-11-24 |
| **Status** | Calculation done on the mod as it stands (60 goods, 1946 history). Not tested in game. Part of the Full Proposal as chapter 45.3. **Decisions G1–G3 taken 2026-11-24 (section 9)** |
| **Data** | Maddison Project Database 2023 (GDP in 2011 international dollars), read through Our World in Data's export |
| **Scripts** | `gdp-calibration/` in this folder; rerunnable, read-only on the mod |

## 1. The answer in short

1. **Base prices cannot make GDP accurate.** The best price set within sensible limits (every price between a third and three times today's) improves the typical country error from **×1.87 to ×1.83**. With no limits at all the error only falls to ×1.62, and that needs grain and merchant marine at five times today's price, which would wreck the economy.
2. **The ideal base prices are today's, with two small moves:** `grain` 20 → **22** and `professional_services` 90 → **82**. These two carry nearly all of what re-pricing can achieve (error ×1.85, and 46% of benchmark countries within ×1.5 of history instead of 42%). Every other price stays within ±5% of today's in the optimum, which is noise.
3. **The error comes from three things outside the price list:**
   - subsistence output is too low;
   - output per worker hardly differs between the most and least advanced economies;
   - several countries' 1946 building levels are far off.

   Section 6 gives the size of each fix.
4. **Prices do set the money unit.** Today 1 unit of game money is worth about **1,700 international dollars of 2011, or about 180 US dollars of 1946**. If GDP should read in real dollars, every price is multiplied by one factor (about 180 for 1946 dollars). That is a separate, mostly cosmetic decision with real risks (section 7).

## 2. How the game measures GDP

The game's own definition (vanilla `concept_gdp_desc`): each unit of goods produced adds its market-price value, minus the value of the goods used as inputs. GDP is therefore **value added at market prices**, summed over buildings and shown per year.

Two consequences matter here:

- A price change moves GDP only through the buildings that make or use the good. Raising the price of steel raises the steelworks' GDP and lowers that of every factory buying steel.
- Prices change the weight of each sector. They cannot change how many workers a country has in each sector or how much each worker produces. Those come from history and production methods.

## 3. What was calculated

A model of the 1946 economy built from the mod's own files:

| Input | From |
|---|---|
| Goods and base prices | `common/goods/00_goods.txt` |
| Inputs, outputs and jobs per level of every production method; throughput from the methods themselves | `common/production_methods`, `production_method_groups`, `buildings` |
| Every 1946 building: state, owner, levels, active methods (13,472 entries, 139 countries) | `common/history/buildings` |
| Population per country | `common/history/pops` |
| Workforce per head | engine base 0.25 (`WORKING_ADULT_RATIO_BASE`) plus the women's-rights law each country starts with (from its 1946 law package): +0 / +0.15 / +0.20 / +0.30 |
| Subsistence farming | the subsistence farm's default methods, worked by every member of the workforce that has no building job |

For each country:

- building output is capped at the workforce (a country with more jobs than workers runs its buildings below capacity);
- GDP = 52 × Σ (output − input) × price;
- buildings with inputs but no output (government administration, barracks) count as 0.

This GDP is compared with Maddison's 1946 figure, or 1950 × 0.88 where Maddison has no 1946 value.

**Benchmarks:** 51 countries or groups whose 1946 territory in the mod matches a Maddison entity. Occupation zones are summed into Germany; ROC and PRC into China; Pakistan and Bangladesh into India (HND). Colonies and small entities are left out.

**Fit:** the money unit is a free choice, so only relative GDP per head is scored. Each country is weighted by the logarithm of its population. The optimiser:

- moves all 58 non-fixed prices (`gold` and `deposits` stay fixed);
- penalises distance from today's prices;
- penalises any 1946 building type whose output per worker falls more than 40% behind the average, so buildings stay profitable.

## 4. How accurate GDP is today

At today's prices, model GDP per head against Maddison (full table in Appendix 1):

| | |
|---|---|
| Typical error (population-weighted, log scale) | **×1.87** |
| Countries within ×1.5 of history | **42%** |
| Too rich by ×2 or more | Austria 2.9, Greece 2.6, Mexico 2.3, Colombia 2.3, Peru 2.3, Germany (four zones) 2.3, Turkey 2.2, Netherlands 2.0 |
| Too poor by ×2 or more | Venezuela 0.17, Bolivia 0.18, Uruguay 0.37, India 0.40, Bulgaria 0.41 |
| GDP below zero | Ecuador (its 1946 buildings use more than they make) |
| Sector shares | Services far too small: USA 28% against about 55% in 1950. Government output counts as zero in the engine, which accounts for much of the gap |

## 5. The best base prices

| Set | What it optimises | Typical error | Within ×1.5 |
|---|---|---|---|
| Today | – | ×1.87 | 42% |
| **Two moves** (grain 22, professional services 82) | – | **×1.85** | **46%** |
| A | country GDP, prices kept between ⅓× and 3× | ×1.83 | 46% |
| B | as A, plus 1950 sector shares for 12 countries | ×1.89 | 42% |
| C | country GDP, prices free from 0.1× to 10×, almost no pull toward today's | ×1.62 | 57% |

Set B pushes `transportation` to the 3× ceiling to buy services share, and set C prices grain at 102 and merchant marine at 258. Both are what an optimiser does when the real cause lies elsewhere. The full price table of all sets is in Appendix 2.

**Recommendation:** adopt the two moves, or leave prices as they are. Do not adopt B or C.

## 6. Why prices cannot do it, and what can

### 6.1 Output per worker is the same everywhere

Value added per building worker per year, at today's prices:

| USA | GBR | RUS | FRA | JAP | BRZ | MEX | HND (India) | ROC+PRC | Indonesia | Bolivia |
|---|---|---|---|---|---|---|---|---|---|---|
| 12.8 | 12.4 | 13.8 | 11.5 | 11.6 | 14.0 | 9.8 | 8.8 | 7.5 | 6.5 | 6.3 |

The US worker in a building produces about **1.5 times** what an Indian worker in a building does. In 1946 the gap in GDP per head was about thirteen times (Maddison: 14,826 against 1,137 in 2011 dollars), and the gap in output per worker outside agriculture several times (an order-of-magnitude figure from memory, not checked against a source). In the mod a country is rich only because more of its people work in buildings rather than in subsistence. Subsistence produces **0.5 a year per worker**, about 25 times less than a building job.

The production method ladder does not create the gap either:

- textile factories on robotic process control produce 5.8 per worker, against 7.5 with no automation;
- wheat farms run from 1.6 to 7.2 depending on secondary methods more than on cultivation methods.

Because buildings and subsistence make the same goods (grain, fabric, wood, services), a price change moves rich and poor countries together.

### 6.2 The three levers, with their size

| Lever | What it changes | Size found | Where it is set |
|---|---|---|---|
| **L1. Subsistence output** | GDP of peasant economies (India, China, Indonesia, Egypt, Thailand) | **×2 to ×3** on `pm_base_building_subsistence_farm` outputs. At ×2 India goes from 0.40 to 0.65 of history and China from 0.60 to 0.92; at ×3 India 0.86, China 1.19, Egypt 0.96. The typical error falls to ×1.75 at ×2. Above ×3 China overshoots | `common/production_methods/12_subsistence.txt`. The rebuild's agriculture module (Part V) is the natural place |
| **L2. Output per worker in advanced economies** | GDP of countries whose buildings already employ the whole workforce: USA, Canada, Australia, New Zealand, Sweden, Denmark, Switzerland, Argentina | **+30% to +80%** (USA +39%, Switzerland +79%, Argentina about ×2). One multiplier per technology tier does not work (tested: the best fit gives every tier the same value), because tier 1 also holds over-endowed economies (Germany, Netherlands, Japan) | Production methods whose output per worker rises with the method tier (manufacturing chapter 16), and economy of scale, which the model leaves out and which favours large buildings in rich countries |
| **L3. 1946 building levels** | GDP of countries with too many or too few buildings for their history | Factor per country in Appendix 1. Examples: Mexico, Colombia, Peru, Brazil, the German zones, the Netherlands ×0.45–0.5; Austria, Greece, Turkey ×0.4; India ×6.5 (its buildings employ 1% of the population); Bolivia ×13, Venezuela ×7, Bulgaria and Uruguay ×3 | `common/history/buildings`. Build phase 12 (1946 history calibration) |

The factors in Appendix 1 assume L1 at ×2. They are relative to the median country, so they say which countries are out of line, not the money unit. They are a diagnosis, not a recipe: where a factor is far from 1, the fix may be a mix of levels, production methods and subsistence. Burma (0.06) and Romania (0.09) are already at or above their historical GDP from subsistence alone at ×2. For them the factor says that L1 should not be applied as one flat number.

L3 has one factor per country, so together the three levers can in principle match every benchmark. A realistic target for phase 12 is every benchmark within ×1.25 of history, a level prices alone cannot get near.

## 7. Option: GDP in real dollars

Today's money unit is about 1,700 international dollars of 2011, or about **180 US dollars of 1946**. The conversion uses Maddison's 2.10 trillion (2011 dollars) for the US in 1946 against a nominal US GDP of about $228 billion that year; the nominal figure is from memory, check it before quoting.

At today's prices the US reads about 975 million; the historical figure is $228 billion.

**To make GDP read in 1946 dollars:**

- multiply every base price by about 180;
- multiply every money amount in the mod by the same factor: `add_treasury` and other script payments, money-valued script values, and defines in money units, such as the GDP divisors `COUNTRY_GDP_MODIFIER_DIVISOR`, `COUNTRY_GDP_CONSTRUCTION_MODIFIER_DIVISOR`, `GOODS_LEADERBOARD_GLOBAL_GDP_SCALING` and `WORLD_MARKET_HUB_SCORE_GDP_FACTOR_DIVISOR`.

Wages, taxes and construction follow prices by themselves.

| For | Against |
|---|---|
| Numbers a player recognises ("$228 billion") | Changes no ranking and no ratio: purely a unit |
| | Every money constant in the mod and the designs (Bretton Woods, Marshall Plan, International Organisations) must be found and scaled |
| | The engine's number range is unconfirmed [VERIFY]. Vanilla holds a define of 10,000,000,000, so values above 2.1 billion are stored, but a world GDP of several trillion by 2046, multiplied inside script values, has not been tested |
| | Paradox's own displays and achievements assume vanilla's scale |

**Recommendation:** decide the unit last, after L1 to L3. It is independent of them and can be applied as one multiplier at the end. If it is wanted, test the number range first: set a country's treasury above 100 billion in the console and watch a year of play.

## 8. The rebuild's new goods

The start prices in Full Proposal chapter 5.2 stand. Calculating them now from 1946 data is not possible: the goods and the buildings that make them do not exist in the history yet. Two points from this calculation:

- **Public services raise GDP where it is most wrong.** Today government buildings produce nothing, so a country's health, education and police spending is missing from its GDP. Hospitals, schools and police stations that sell goods put it back. Around 1950 that was roughly 5–10% of GDP in developed countries (a figure from memory, not checked against a source). Calibration step 45.2(2) prices them so public and private spending match the target shares, which also fixes this part of GDP.
- **Merged mining goods:** the equal-value rewrite (22.2) keeps GDP unchanged through the conversion, whatever the exact prices of `ferroalloys`, `nonferrous_metals`, `industrial_minerals` and `precious_metals`.

## 9. Decisions for the lead developer

| # | Decision | Options | Recommendation |
|---|---|---|---|
| G1 | Base prices | (a) the two moves; (b) leave today's prices; (c) the full optimum A | **(a)**: most of the available gain for two edits |
| G2 | Fix GDP with L1–L3 | (a) all three, in the rebuild: L1 in Module A, L2 in the manufacturing ladder, L3 in phase 12; (b) L3 only (history), sooner; (c) none | **(a)**, with L3 first if an earlier improvement is wanted, as it needs no new mechanics |
| G3 | Money unit | (a) keep today's unit; (b) rescale to 1946 dollars (about ×180) at the end of the rebuild | **(a)** until L1–L3 are done; then decide |

**Decided 2026-11-24 by the lead developer:** G1 (a), the two moves, now in `common/goods/00_goods.txt`; G2 (a), all three levers, with the 1946 building levels first; G3 (a), today's money unit.

## 10. Assumptions and what is unconfirmed

| Assumption | Effect if wrong | How to check |
|---|---|---|
| Buildings with inputs and no output count 0 toward GDP [VERIFY] | If their inputs are subtracted, every country loses about 3–5% (world total), more where the state is large | In game: a state's GDP tooltip against its buildings |
| Buildings at full staffing up to the workforce; country-level, not state-level | States with jobs but no pops are overstated | Observer run, 1946 week 1 |
| Base prices, not market prices | Goods in glut or shortage in 1946 move GDP by up to ±75% of their price | The same observer check |
| Economy of scale and technology modifiers left out (technologies hold five throughput modifiers in all) | Large buildings in rich countries are understated by up to the scale cap | Same |
| Maddison 1950 × 0.88 where 1946 is missing (13 countries) | ±10% on those countries | Better sources for India, China and Eastern Europe |
| 1950 sector shares used in set B, and the 1946 US nominal GDP: from memory | Set B is not recommended; the 1946-dollar factor could be ±10% | Check before quoting |

**In-game check (cheap, do first):** start a game, unpause for one week and note the GDP of USA, GBR, HND (India), MEX and BRZ. The model predicts, in game money and at base prices: USA about 975 million, GBR 341 million, India 113 million, Mexico 104 million, Brazil 104 million. If the game is within about 20%, the model is sound and the factors in Appendix 1 can be used.

## 11. Rerunning

From `D:/claude/economy-rebuild/gdp-calibration/`, with Python 3 (standard library only):

```
python model.py D:/mod        # reads the mod, writes model.json
python report.py              # GDP per head against Maddison at today's prices
python fit.py 0.05 0 1        # price fit: regularisation, sector-share weight, profitability weight
```

`targets.py` maps mod tags to Maddison entities. `women_law.json` holds each country's starting women's-rights law: regenerate it if the 1946 law packages change. Rerun after any change to history buildings, production methods or prices.

## 12. Implementation, 2026-11-24

Decisions: G1 (a), G2 (a) with the 1946 building levels first and subsistence output in the same pass, G3 (a); hybrid method for the levels; targets for every country.

**Done in the mod**

| Step | What | Files |
|---|---|---|
| Prices (G1) | `grain` 20 → 22, `professional_services` 90 → 82; the 72 production-method balance comments that used them recomputed | `common/goods/00_goods.txt`, `common/production_methods/01,02,06,07,11,12_*.txt` |
| L1 | Every subsistence output doubled (45 lines), balance comments recomputed | `common/production_methods/12_subsistence.txt` |
| L3, uniform part | 34 countries whose factor lies between 0.5 and 2 scaled by `apply_levels.py`: manufacturing, urban facilities and power up or down; farms, plantations, mines, oil, fishing and resource-capped power down only; government, military, infrastructure and monuments untouched; each ownership entry rounded, minimum 1, no entry removed. All 34 now sit within ±10% of target (most ±2%); none got worse | `common/history/buildings/*.txt` (`levels=` numbers only) |

**Targets for every country:** each (state, owner) pair is mapped to a modern country (`state_country.csv`, 779 rows, built by `build_state_country.py`; 46 rows low confidence, listed in its `note` column). Target = population × Maddison GDP per head (1946, or 1950 × 0.881). Money unit after L1: 1 game money ≈ 1,389 international dollars of 2011.

**Rerunning:** `HISTORY_DIR=<backup>/common/history/buildings python model.py D:/mod` (the planner must read the history from before L3), `python plan_levels.py`, `python apply_levels.py <backup>/common/history/buildings D:/mod/common/history/buildings` (always starts from the backup, so it never compounds), then `MODEL_OUT=model_after.json python model.py D:/mod` and `python verify_levels.py`. Backup of the history before L3: `D:/backups/2026-11-24_history-buildings-gdp-levels/`.

**What remains** (factor and current ratio of model GDP to target in brackets):

**A. Too poor, industries missing: researched additions** (30 tags, 603 M people): HND (423.5M, 0.73), SPA (28.2M, 0.53), WAU (21.1M, 0.70), THA (18.7M, 0.75), ETH (17.9M, 0.75), YUG (16.2M, 0.61), PER (14.4M, 0.60), AFH (7.3M, 0.44), NEP (7.2M, 0.57), BUL (7.0M, 0.50), MYY (5.7M, 0.70), WPP (5.4M, 0.74), VNZ (4.9M, 0.14), BUG (4.8M, 0.74), ECU (3.0M, -0.10), BOL (2.9M, 0.25), GUA (2.8M, 0.77), URU (2.1M, 0.34), TIB (2.0M, 0.61), HKN (1.6M, 0.44), AZR (1.3M, 0.41), LEB (1.2M, 0.33), ALB (1.2M, 0.58), LIB (0.9M, -0.10), COS (0.8M, 0.46), KUR (0.6M, 0.33), EOT (0.4M, 0.53), NEW (0.2M, 0.22), ICL (0.1M, 0.54), BRU (0.0M, 0.05)

**B. Too rich, cuts deeper than ×0.5 needed** (12 tags, 179 M people): BRZ (48.7M, 1.65), MEX (24.5M, 1.87), TUR (20.2M, 1.80), AOZ (17.8M, 2.55), PHI (16.8M, 1.53), STK (15.4M, 1.33), CLM (10.9M, 1.86), PEU (7.2M, 1.84), AUS (6.8M, 2.43), FOZ (4.8M, 2.17), GLC (4.7M, 1.61), HON (1.4M, 1.66)

**C. Too rich from subsistence alone: building cuts cannot fix it** (32 tags, 108 M people): ROM (17.0M, 1.64), MYM (16.4M, 1.70), CNG (11.4M, 1.54), SDN (8.1M, 1.41), GRE (7.6M, 2.10), TNZ (7.1M, 2.44), KKY (5.6M, 1.96), EQA (4.8M, 2.24), OVM (4.2M, 1.39), DLA (4.0M, 2.24), BMB (2.7M, 1.84), MTB (2.5M, 2.33), LZO (2.2M, 1.92), DCR (2.1M, 2.08), PPN (1.9M, 3.26), SML (1.6M, 1.90), PRG (1.3M, 1.94), ZZB (1.3M, 1.31), ERI (0.8M, 5.70), MGL (0.8M, 1.62), FEZ (0.7M, 6.00), BST (0.7M, 1.79), SLL (0.6M, 5.12), GNB (0.5M, 3.23), NAM (0.5M, 1.46), OMA (0.4M, 2.64), TSW (0.4M, 5.30), LBY (0.3M, 2.69), GAM (0.3M, 5.24), ESW (0.3M, 3.33), BHU (0.2M, 1.68), DJI (0.1M, 1.50)

**D. Too poor, already fully employed: needs L2 (output per worker)** (15 tags, 196 M people): USA (141.9M, 0.65), ARG (15.7M, 0.43), CAN (12.5M, 0.67), AST (7.7M, 0.63), SWE (6.8M, 0.66), SWI (4.5M, 0.50), DEN (4.0M, 0.64), NZL (1.8M, 0.69), LUX (0.3M, 0.73), ABU (0.1M, 0.08), KUW (0.1M, 0.05), BHN (0.1M, -0.11), MLD (0.1M, 0.02), GRN (0.0M, 0.00), QAT (0.0M, 0.00)

**Already within ×0.8–1.25, left alone** (14 tags): ROC (403.9M, 0.93), GBR (53.4M, 0.86), VNM (18.3M, 1.19), NRK (11.1M, 0.88), DAI (9.8M, 0.81), BEL (8.9M, 0.84), RWD (4.2M, 0.86), NEJ (3.0M, 0.91), SIL (1.9M, 1.00), XIN (1.8M, 1.24), EWE (1.3M, 0.95), CYP (0.5M, 1.13), MAO (0.5M, 1.24), MLT (0.3M, 1.00)

Notes on the groups:
- **C** shows that a flat ×2 on subsistence overshoots the poorest economies: their Maddison GDP per head (about 500–900 dollars of 2011) is below what doubled subsistence alone produces. Building cuts cannot fix that. It needs subsistence output that differs by country or region.
- **B** could be handled by the same script with its lower limit moved from 0.5 to about 0.2; cuts keep a country's structure and invent nothing.
- **D** includes the Gulf states, whose targets come from 1950 oil-boom figures that do not describe 1946. Their target should be replaced, not chased.

### 12.1 Second pass, 2026-11-24 (groups A–D decided by the lead developer)

| Group | Decision | Done |
|---|---|---|
| B: too rich, deep cuts | Scaling floor lowered from 0.5 to 0.2 | 13 more tags scaled (BRZ, MEX, TUR, AOZ, FOZ, AUS, PHI, STK, CLM, PEU, GLC, HON, VNM); all 48 scaled tags now at 0.91–1.08 of target; none worse. Deepest cuts: AOZ ×0.20, FOZ ×0.24, STK ×0.27, AUS ×0.28 |
| D: Gulf targets | Replace oil-era 1950 figures | Trucial States and Qatar → Oman (993 a head), Kuwait → Bahrain (3,354) in `build_state_country.py` |
| D: L2 | Output per worker, in the rebuild's manufacturing ladder (FP ch. 16) | Uplift needed: USA ×1.56, ARG ×2.38 (also 1.76 building jobs per worker: over-built), CAN ×1.49, AST ×1.61, SWE ×1.52, SWI ×2.04, DEN ×1.56, NZL ×1.45, GBR ×1.18, BEL ×1.20, LUX ×1.39, KUW ×1.54, NEJ ×1.10. BHN, QAT, MLD, GRN have near-zero model GDP from broken history, not productivity |
| A: researched additions | Proposals for the six largest, for approval | `gdp-calibration/proposals/proposal_{HND,THA,SPA,YUG,WAU,ETH}.md`. Gap closed: HND 100% (81% of it `service_sectors`), THA 99% (69% services), WAU 98%, ETH 98%, SPA 69%, YUG 68% (stopped short: the historical sectors run out). Not applied |
| C: too rich | Re-diagnosed | In 30 of 36 tags the buildings alone exceed the target and cannot be cut further because every entry keeps 1 level (50–100% of their productive entries are single levels). Only MYM, BMB, ZZB, MGL, XIN and partly ROM are subsistence-driven (`group_c_subsistence.txt`). GAM (×5.2) holds Dakar's whole economy in STATE_SENEGAL while WAU's 2.3 M pops there have none. Not changed |

Map gaps found by the research: no copper cap in STATE_EASTERN_SERBIA (Bor), no coal cap in STATE_BOSNIA; Spain lacks hydro caps in Catalonia, León, Aragon and the Basque Country.

### 12.2 Third pass, 2026-11-24 (A: core + city services; C: removals listed; Dakar moved; war cuts kept)

**The history is now built by one pipeline** (`gdp-calibration/build_history.py`), always from the pre-calibration backup: `fix_ownership.py` (Dakar) → planner → `apply_levels.py` → `apply_additions.py` → `apply_removals.py` (only once `removals.csv` exists) → `--to-mod`. Edits made by hand to `common/history/buildings` after this point are overwritten by the next run: make them in the backup or as a pipeline step.

| Item | Result |
|---|---|
| Dakar | 13 GAM entries in STATE_SENEGAL moved to WAU (bank, port kept by GAM, chemical, power, textiles, tools, railway...). GAM keeps port, farm, ranch, commerce, barracks; still 1.93× its tiny target |
| Group A (core + city services) | Additions applied: industry, mining, plantations, banks, offices in full; `service_sectors` only in Calcutta, Bombay, Madras, Delhi, Lahore, Karachi, Bangkok, Madrid, Barcelona, Belgrade, Zagreb, Dakar, Abidjan, Addis Ababa. Ratio to target: HND 0.73 → 0.88, THA 0.75 → 0.95, SPA 0.53 → 0.80, YUG 0.60 → 0.82, WAU 0.74 → 1.02, ETH 0.75 → 0.95 |
| Group C, step 1 | 22 tags too rich even at the floor now scaled at 0.2 (class `scale_floor`) |
| Group C, step 2 | 164 single-level removals in 10 tags, list `proposals/removals_group_C.md`: **approved in full and applied** (`removals.csv`). After: MYM 1.32 (before its modifier), TNZ 1.52, EQA 1.19, DLA 1.17, MTB 1.19, PPN 1.38, ERI 0.97, FEZ 1.49, SLL 1.05, TSW 3.06 (the rest is farms and mines) |
| Group C, subsistence | `cwp_low_yield_subsistence` in 1946 history: ROM ×6 (−30%), MYM ×6 (−30%, lowered from ×9 after the removals), ZZB ×7, MGL ×10, BMB ×12, XIN ×3. [VERIFY] that throughput reaches subsistence goods output |
| War cuts | Kept as they are (decision G-war) |

**Overall (model):** 70% of tags and 89% of the world's population within ×1.5 of Maddison 1946 (typical error ×1.79), against 42% of the 51 benchmarks (×1.87) at the start.

---

## Appendix 1. GDP per head by country, at today's prices

The last column is the factor on each country's 1946 building output that would match Maddison, with subsistence output at ×2, relative to the median country.

| Country (mod tags) | Pop. 1946 (M) | Building jobs per head | Workforce per head | GDP per head, model (2011 $) | GDP per head, Maddison (2011 $) | Model ÷ Maddison | Factor on 1946 building output (with subsistence ×2) | Maddison source |
|---|---|---|---|---|---|---|---|---|
| USA | 141.9 | 0.59 | 0.55 | 11,637 | 14,826 | 0.78 | 1.39 (jobs exceed workforce: needs output per worker, not levels) | United States 1946 |
| RUS | 217.5 | 0.16 | 0.55 | 3,716 | 2,438 | 1.52 | 0.59 | USSR 1946 |
| GBR | 53.4 | 0.55 | 0.55 | 10,823 | 9,918 | 1.09 | 1.00 | United Kingdom 1946 |
| HND | 423.5 | 0.01 | 0.45 | 450 | 1,137 | 0.40 | 6.48 | India 1946; Pakistan 1950x0.88; Bangladesh 1950x0.88 |
| ROC+PRC | 500.8 | 0.02 | 0.41 | 463 | 768 | 0.60 | 1.32 | China 1950x0.88 |
| FRA | 54.6 | 0.31 | 0.55 | 5,951 | 4,534 | 1.31 | 0.79 | France 1946 |
| BOZ+AOZ+FOZ+DDR | 61.3 | 0.46 | 0.52 | 8,463 | 3,727 | 2.27 | 0.47 | Germany 1946 |
| JAP | 77.1 | 0.22 | 0.55 | 4,453 | 2,774 | 1.61 | 0.59 | Japan 1946 |
| ITA | 45.9 | 0.31 | 0.55 | 5,719 | 3,788 | 1.51 | 0.67 | Italy 1946 |
| CAN+NEW | 12.7 | 0.76 | 0.55 | 9,080 | 11,027 | 0.82 | 1.32 (jobs exceed workforce: needs output per worker, not levels) | Canada 1946 |
| ARG | 15.7 | 0.79 | 0.45 | 3,856 | 7,391 | 0.52 | 2.08 (jobs exceed workforce: needs output per worker, not levels) | Argentina 1946 |
| SPA | 28.2 | 0.16 | 0.40 | 1,954 | 3,327 | 0.59 | 1.83 | Spain 1946 |
| IDS+WPP | 49.0 | 0.06 | 0.53 | 1,026 | 1,900 | 0.54 | 2.02 | Indonesia 1950x0.88 |
| BRZ | 48.7 | 0.15 | 0.45 | 3,608 | 1,880 | 1.92 | 0.46 | Brazil 1946 |
| POL | 26.3 | 0.15 | 0.55 | 2,629 | 3,237 | 0.81 | 1.24 | Poland 1950x0.88 |
| AST | 7.7 | 0.65 | 0.55 | 8,055 | 10,257 | 0.79 | 1.38 (jobs exceed workforce: needs output per worker, not levels) | Australia 1946 |
| MEX | 24.5 | 0.55 | 0.45 | 7,136 | 3,107 | 2.30 | 0.47 | Mexico 1946 |
| NET | 31.5 | 0.25 | 0.55 | 4,283 | 2,122 | 2.02 | 0.45 | Netherlands 1946 |
| BEL | 8.9 | 0.49 | 0.45 | 7,608 | 6,858 | 1.11 | 0.98 | Belgium 1946 |
| CZH | 12.9 | 0.32 | 0.55 | 4,340 | 4,721 | 0.92 | 1.14 | Czechoslovakia 1950x0.88 |
| SWE | 6.8 | 0.54 | 0.55 | 7,283 | 8,943 | 0.81 | 1.33 | Sweden 1946 |
| SWI | 4.5 | 0.50 | 0.45 | 6,605 | 10,874 | 0.61 | 1.79 (jobs exceed workforce: needs output per worker, not levels) | Switzerland 1946 |
| SAF | 11.4 | 0.44 | 0.40 | 5,504 | 4,235 | 1.30 | 0.84 | South Africa 1950x0.88 |
| PER+AZR | 15.7 | 0.09 | 0.41 | 1,410 | 2,512 | 0.56 | 1.92 | Iran 1950x0.88 |
| DEN | 4.0 | 0.53 | 0.55 | 7,212 | 9,383 | 0.77 | 1.41 | Denmark 1946 |
| TUR | 20.2 | 0.25 | 0.45 | 3,830 | 1,745 | 2.19 | 0.42 | Turkey 1946 |
| CLM | 10.9 | 0.57 | 0.45 | 7,284 | 3,182 | 2.29 | 0.47 | Colombia 1946 |
| CHL | 6.1 | 0.45 | 0.45 | 8,283 | 5,450 | 1.52 | 0.72 | Chile 1946 |
| YUG | 16.2 | 0.07 | 0.55 | 1,044 | 2,019 | 0.52 | 2.17 | Yugoslavia 1950x0.88 |
| VNZ | 4.9 | 0.29 | 0.40 | 1,010 | 5,954 | 0.17 | 6.87 | Venezuela 1946 |
| EGY | 18.4 | 0.08 | 0.40 | 1,176 | 1,468 | 0.80 | 1.16 | Egypt 1950x0.88 |
| POR | 9.3 | 0.26 | 0.40 | 2,762 | 2,693 | 1.03 | 1.02 | Portugal 1946 |
| HUN | 9.3 | 0.16 | 0.55 | 2,567 | 2,671 | 0.96 | 1.00 | Hungary 1946 |
| THA | 18.7 | 0.07 | 0.40 | 745 | 1,229 | 0.61 | 1.67 | Thailand 1950x0.88 |
| PEU | 7.2 | 0.43 | 0.45 | 7,144 | 3,148 | 2.27 | 0.47 | Peru 1946 |
| FIN | 3.9 | 0.45 | 0.55 | 6,117 | 5,722 | 1.07 | 1.00 | Finland 1946 |
| AUS | 6.8 | 0.49 | 0.55 | 9,295 | 3,188 | 2.92 | 0.36 | Austria 1946 |
| NOR | 3.2 | 0.75 | 0.55 | 9,246 | 6,849 | 1.35 | 0.81 | Norway 1946 |
| NZL | 1.8 | 0.82 | 0.55 | 9,898 | 11,242 | 0.88 | 1.24 (jobs exceed workforce: needs output per worker, not levels) | New Zealand 1946 |
| PHI | 16.8 | 0.09 | 0.55 | 1,491 | 1,150 | 1.30 | 0.43 | Philippines 1946 |
| BUL | 7.0 | 0.07 | 0.55 | 975 | 2,393 | 0.41 | 3.15 | Bulgaria 1950x0.88 |
| GRE | 7.6 | 0.37 | 0.45 | 5,579 | 2,161 | 2.58 | 0.40 | Greece 1946 |
| IRE | 2.9 | 0.65 | 0.55 | 7,606 | 4,925 | 1.54 | 0.70 | Ireland 1946 |
| ROM | 17.0 | 0.08 | 0.55 | 1,274 | 803 | 1.59 | 0.09 | Romania 1946 |
| URU | 2.1 | 0.15 | 0.45 | 2,178 | 5,818 | 0.37 | 3.03 | Uruguay 1946 |
| CUB | 5.4 | 0.30 | 0.45 | 3,682 | 2,229 | 1.65 | 0.61 | Cuba 1946 |
| SRI | 8.9 | 0.10 | 0.45 | 1,549 | 1,291 | 1.20 | 0.65 | Sri Lanka 1946 |
| MYM | 16.4 | 0.04 | 0.45 | 767 | 661 | 1.16 | 0.06 | Myanmar 1950x0.88 |
| IRQ | 4.9 | 0.14 | 0.40 | 2,447 | 2,021 | 1.21 | 0.79 | Iraq 1950x0.88 |
| BOL | 2.9 | 0.02 | 0.40 | 515 | 2,889 | 0.18 | 12.89 | Bolivia 1946 |
| ECU | 3.0 | 0.12 | 0.40 | -553 | 2,246 | nan | nan | Ecuador 1946 |

Money unit at today's prices: 1 game money = 1,693 2011 international dollars (benchmark average).

## Appendix 2. Price sets

A: fitted to country GDP, prices kept between a third and three times today's, rounded. B: as A plus 1950 sector shares (not recommended: it uses `transportation` to buy services share). C: no practical limits (not recommended: shows the ceiling of what prices can do). The recommended change is only `grain` 22 and `professional_services` 82.

| Good | Category | Today | A: GDP fit, rounded | B: GDP + sector shares | C: no limits |
|---|---|---|---|---|---|
| `aluminum` | industrial | 50 | 50 | 50 | 57 |
| `bauxite` | industrial | 40 | 40 | 40 | 38 |
| `cement` | industrial | 30 | 30 | 28 | 19 |
| `chemicals` | industrial | 30 | 30 | 31 | 34 |
| `clippers` | industrial | 60 | 61 | 59 | 69 |
| `coal` | industrial | 30 | 29 | 28 | 22 |
| `commercial_aircraft` | industrial | 200 | 199 | 192 | 179 |
| `computers` | industrial | 90 | 90 | 86 | 178 |
| `copper` | industrial | 40 | 40 | 39 | 36 |
| `electronics` | industrial | 60 | 60 | 59 | 49 |
| `engines` | industrial | 60 | 58 | 52 | 43 |
| `explosives` | industrial | 50 | 51 | 50 | 48 |
| `glass` | industrial | 40 | 39 | 35 | 26 |
| `iron` | industrial | 40 | 39 | 35 | 29 |
| `lead` | industrial | 40 | 40 | 39 | 39 |
| `natural_gas` | industrial | 40 | 40 | 40 | 40 |
| `oil` | industrial | 40 | 40 | 40 | 36 |
| `plastics` | industrial | 50 | 50 | 49 | 52 |
| `professional_services` | industrial | 90 | 82 | 98 | 81 |
| `rare_earth_elements` | industrial | 40 | 40 | 40 | 40 |
| `refined_fuel` | industrial | 50 | 51 | 47 | 55 |
| `semiconductors` | industrial | 120 | 120 | 120 | 120 |
| `steel` | industrial | 50 | 48 | 44 | 35 |
| `sulfur` | industrial | 50 | 50 | 49 | 46 |
| `telecommunications` | industrial | 50 | 50 | 55 | 42 |
| `tools` | industrial | 40 | 39 | 39 | 29 |
| `uranium` | industrial | 40 | 40 | 40 | 40 |
| `automobiles` | luxury | 100 | 97 | 93 | 76 |
| `coffee` | luxury | 50 | 51 | 44 | 40 |
| `consumer_electronics` | luxury | 75 | 74 | 70 | 111 |
| `deposits` | luxury | 25 | 25 | 25 | 25 |
| `financial_services` | luxury | 100 | 99 | 127 | 106 |
| `fruit` | luxury | 30 | 30 | 28 | 45 |
| `gold` | luxury | 100 | 100 | 100 | 100 |
| `liquor` | luxury | 30 | 30 | 30 | 49 |
| `meat` | luxury | 30 | 30 | 29 | 34 |
| `media` | luxury | 80 | 79 | 91 | 91 |
| `pharmaceuticals` | luxury | 60 | 60 | 60 | 54 |
| `sugar` | luxury | 30 | 30 | 29 | 72 |
| `tea` | luxury | 50 | 49 | 46 | 34 |
| `tobacco` | luxury | 40 | 39 | 31 | 28 |
| `tourism` | luxury | 60 | 60 | 70 | 92 |
| `wine` | luxury | 50 | 50 | 50 | 50 |
| `ammunition` | military | 50 | 50 | 50 | 50 |
| `artillery` | military | 70 | 68 | 68 | 42 |
| `military_aircraft` | military | 180 | 179 | 177 | 169 |
| `missiles` | military | 180 | 180 | 180 | 180 |
| `small_arms` | military | 60 | 60 | 59 | 55 |
| `tanks` | military | 200 | 200 | 200 | 193 |
| `clothes` | staple | 30 | 29 | 27 | 23 |
| `electricity` | staple | 30 | 30 | 31 | 24 |
| `fabric` | staple | 20 | 20 | 20 | 21 |
| `furniture` | staple | 30 | 30 | 29 | 30 |
| `grain` | staple | 20 | 22 | 19 | 102 |
| `groceries` | staple | 30 | 30 | 29 | 66 |
| `merchant_marine` | staple | 50 | 52 | 51 | 258 |
| `paper` | staple | 30 | 30 | 26 | 80 |
| `services` | staple | 30 | 31 | 30 | 31 |
| `transportation` | staple | 30 | 29 | 90 | 24 |
| `wood` | staple | 20 | 20 | 23 | 16 |
