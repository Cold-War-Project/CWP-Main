# Phase 12: 1946 history and calibration (design note)

Spec 8 phase 12, FP 45.2 and 45.3, the GDP document (`CWP Economy Rebuild - GDP and Goods Prices.md`), decisions G1 to G3 (spec 2.2) and R10-4 (the offline copy's calibration is ignored and redone here). Written 2026-11-28. Built in a Windows session without game access: everything below is computed from the mod's own files with the GDP model in `gdp-calibration/` and is **untested in game**.

## 1. Split

| Part | What | Needs |
|---|---|---|
| **12a (done)** | G1 prices, L1 subsistence output, L3 1946 building levels as the last chain step | Files only |
| **12b** | Researched additions for the countries the scaling cannot fix (class `research`, 50 tags), L2 output per worker for the fully employed economies (class `L2`, 20 tags), the open phase 12 notes | The user's approval of additions; a design for L2 |
| **12c** | FP 45.2 steps 1 to 7 (urbanization re-fit, public-service costs and provider output, mining supply and demand, farming, climate, law tables) and the success criteria of FP 2.3 | Observer runs (Forge) |

## 2. 12a as built

| Lever | Tool | Result |
|---|---|---|
| G1 prices: `grain` 20 → 22, `professional_services` 90 → 82 | `tools/reprice.py` (idempotent): goods file and the 187 balance comments that price the two goods; the generators keep them (`gen_mines.write_keep_eol` reprices blocks copied from a pristine commit; `gen_manufacturing` reads the new cost, so value-share service inputs rise about 10%) | `f87526bf3`, `2eeae17e9` |
| L1 subsistence goods output ×2 | `tools/l1_subsistence.py` (idempotent, marked lines): 45 output lines and 20 comments in `12_subsistence.txt`; `building_subsistence_output_add` untouched | `f7e74bf8e`. Model, before L3: ×1.87 at ×1, ×1.76 at ×2, ×1.74 at ×2.5, ×2.16 at ×3 [default ×2; FP 45.3 says ×2 to ×3] |
| L3 1946 building levels | Chain step `gdp_levels` (`tools/conv_gdp_levels.py`, last step): `gdp-calibration/model.py` on the chain's working history, `plan_levels.py` (record: `plan_levels.csv`), `apply_levels.py` in place. Manufacturing, urban facilities and power scale up or down; plantations, mines and oil down only; **farms not at all** [default: Module A's food security reads them, and a calibration cut would open a food crisis with no cause a player could see; costs ×1.80 → ×1.82] | `45840d7d1`. 65 tags scaled (34 within 0.2 to 2, 31 at the 0.2 floor). Largest: RUS ×0.44 (scalable levels 7,783 → 3,648), JAP ×0.48, ITA ×0.53, MEX ×0.24, BRZ ×0.33, TUR, AUS, AOZ at the floor |

**Model result** (`report.py`, the benchmark set, population-log weighted): typical error **×1.88 → ×1.55**, within ×1.5 of Maddison 1946: **44% → 74%**. Money unit about 1,529 international dollars of 2011 per game money.

**Model predictions for the in-game check** (game money a year, at base prices, after one week; GDP doc 10): USA 910M, GBR 324M, India (HND) 222M, Mexico 62M, Brazil 77M. If the game is within about 20%, the model is sound; if not, the model's assumptions (GDP doc 10: full staffing, base prices, buildings with no output counting 0) are the place to look before any further lever.

## 3. 12b: what remains

- **`research`, 50 tags** (India, the two Chinas, Spain, French West Africa, Thailand, Ethiopia, Yugoslavia, Peru, North Korea...): outside the 0.2 to 2 range or with no spare workforce. The offline copy's researched proposals (`gdp-calibration/proposals/proposal_{HND,THA,SPA,YUG,WAU,ETH}.md`, approved for that copy: industry, mining, plantations, banks, offices in full; city services in 14 major cities) are leads: their building keys must be checked against this branch (mines were converted, offices replaced skyscrapers) and the user asked again before they go in as a chain step after `gdp_levels`.
- **`L2`, 20 tags** (USA ×0.66 of target, Argentina, Canada, Britain, Belgium, Sweden, Switzerland, Denmark...): buildings already employ the whole workforce, so only output per worker can raise GDP. FP 45.3: output per worker that rises with the production-method tier, +30% to +80% for the fully employed economies. Needs a design (throughput on higher-tier methods, or by technology) before building: it changes every economy, not just these.
- **The single-level problem** (offline copy's group C): countries too rich even at the 0.2 floor because most entries hold one level. The offline copy removed 164 entries with the lead developer's approval; here, list them again and ask.
- **Open phase 12 notes** (PROGRESS "Open notes for later phases"): provider sizing after C13; provider staffing above the FP's workforce shares; literacy after the start; famine from prices alone in India (L1 doubles subsistence grain, which may ease it); the Eastern Bloc tags with no farms; California's wheat inputs; the 20% loan interest and India's revenue (institutions thread).

## 4. Risks

- **Halved Soviet and Japanese industry.** Scaling to GDP cuts the levels, not the output per worker; the USSR keeps about 44% of its 1946 factories. Historically its output per worker was low rather than its factories few: L2 run in reverse (lower productivity in low-tier methods) would be the truer lever, but it is a design question. Military production and the AI's early strength move with it; observer runs decide whether it reads right.
- **Doubled subsistence output** adds grain, fabric, wood and services to every market with subsistence farms: lower prices for those goods, less pressure on commercial farms' sales.
- **Model assumptions** (GDP doc 10) are unverified on this branch: one launch settles the largest (section 2).

## 5. Tests (Launches 24)

| # | Question |
|---|---|
| V52 | In-game GDP after one week against the model's predictions (section 2) |
| – | error.log clean after the new history (levels only changed) |
| – | Observer run 1946 to 1955: GDP ranking, no early collapse of scaled economies, Soviet and Japanese industry, grain prices with doubled subsistence output |
