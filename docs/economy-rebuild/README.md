# CWP Economy Rebuild

Complete design for rebuilding the economy of the **Cold War Project – Rebuild** mod for Victoria 3 1.15.2 (campaign 1946–2046): public services in the economy, a new urbanization model, a split service sector, research changes, mining regrouped into four mine types, and an agriculture module that is approved and built separately (crops, fertiliser, water, land frontier and megaprojects, soil, food policy, famine, land reform, climate).

**Status:** design complete and agreed (2026-11-20), revised after a design review (2026-11-21); urbanization values moved to a 0–20 scale and GDP/goods-price calculation added (2026-11-24, round 9, proposal Appendix C.4). Scope of the build decided 2026-11-24 (round 10, proposal Appendix C.5). Nothing implemented yet: see `PROGRESS.md`.

## Contents

| File | Read it for |
|---|---|
| `CLAUDE.md` | **Building it.** Instructions for the Claude Code agent that implements the plan on branch `full-economy-rebuild`: scope (round 10), which text wins, phase order, working rules. Loaded by Claude Code when it reads this folder |
| `PROMPT.md` | The prompt that starts, and later continues, the build with Opus 5.5 |
| `PROGRESS.md` | State of the build: phases, verification results, defaults chosen, open questions. Read first in every session |
| **`CWP Economy Rebuild - Full Proposal.md`** | **The design.** Self-contained: 45 chapters plus appendices with every table (law modifiers, urbanization values), worked examples and the decision record. Start here |
| `CWP Economy Rebuild - GDP and Goods Prices.md` | The lead developer's question of 2026-11-24: which goods base prices give accurate GDP. Calculation against Maddison 1946, results, the three levers that do work, the money-unit option, open decisions G1–G3. Summarised in proposal §45.3 |
| `gdp-calibration/` | Rerunnable Python scripts (standard library) and data behind that document: `python model.py D:/mod`, then `report.py` or `fit.py` |
| `CWP Economy Rebuild - Build Spec (Claude Code).md` | The same design as a build specification: keys, files, phases, algorithms, verification list, conversion scripts. Written for Claude Code; also useful to anyone implementing it |
| `decision-record/CWP Economy Rework - Plan & Questions.md` | Question bank and answers, rounds 1–5 (core systems) |
| `decision-record/CWP Economy Rework - v2 Plan (Mining & Agriculture).md` | Mining and agriculture planning; answers to round 6, including the rural-states discussion |
| `decision-record/Service Economy.md` | The original design ideas the work started from |

Round 7 (the final open points) is recorded in the proposal's Appendix C.2, and round 8 (the design review of 2026-11-21: reach, local public-service goods, how agriculture is separated, the Urban Center's jobs, the urbanization scale) in Appendix C.3. Round 9 (the lead developer's comments of 2026-11-24: urbanization value range, GDP and goods prices) is in Appendix C.4. Where the older decision-record files differ from the proposal, the proposal is current.

## Reading order

1. Proposal, "How to read this document" and Part I (chapters 1–6) for the big picture.
2. The Part covering your interest (II cities and public services, III private economy, IV mining, V agriculture).
3. Part VIII for feasibility, build order and testing.
4. The decision record only if you want to know why a choice was made and which alternatives were rejected.

## Conventions

- Numbers are **starting values for balancing**.
- **[verify]** = engine behaviour to confirm in a test build before relying on it; **[GAME]** = confirmed in the 1.15 game files or the game's `script_docs` output.
- Section references such as "§21.7" or "FP §21.7" point to the Full Proposal.

## In the repo

Brought into the repo on 2026-11-24 from the offline working copy the plan was written in (snapshot of 2026-11-24). The decision record is copied unchanged. The proposal and the build spec were amended once on arrival, to record round 10 (the scope of the build: Module A included, the optional modules as decided before with Housing built last, removals approved, the offline calibration ignored): spec §2.3 and its phase table, proposal §44 and Appendix C.5. The spec's progress log (§12) is frozen; `PROGRESS.md` continues it. The changes that log describes as made in the mod were made in that offline copy and are **not** in this branch: only the plan is here. They are ignored (round 10): calibration is done in phase 12 of the build.

`gdp-calibration/` is copied without its generated output: the `model*.json` files (about 6 MB each, rebuilt by `model.py`) and `stage/` (the staged 1946 building-history files made by `build_history.py`). Rerun the scripts to rebuild them. The scripts still default to the offline copy's layout (`D:/mod`, `D:/claude/...`): `model.py` takes the mod root as an argument, the others have path constants to turn into arguments.

`docs/` is `export-ignore`d, so nothing here ends up in a Workshop package.
