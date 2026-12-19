# Outcome variance: endings weighted by real-life certainty (`cwp_record_ending`)

Owner: the outcome-variance thread (from 19 December 2026). Rule: AGENTS.md, "Outcome odds follow real-life certainty" (Jack, 19 Dec 2026).

## Why

A cross-run read of seven observer runs to 1991 found the mainline journal entries reaching the historical ending every time (Communist China 15 of 15 AARs, Germany divided 7 of 7, Eastern Europe sovietized 7 of 7, Korea united by war 7 of 7) while things that history had in plenty (monarchies falling, coups in Thailand and Turkey, Iberia democratizing) never happened. Jack: endings should vary, weighted by how certain each was in real life; a Nationalist China should turn up in an occasional run.

## Targets

`outcome-targets.tsv` (this folder) holds one row per ending of each of the 52 mainline journal entries (`kind = je`) and 40 world-state checks no journal entry decides (`kind = sys`). Columns: `kind key end_id lo hi unit historical horizon note`. `unit` is `runs` (share of observer runs) or `cases` (share of concluded instances of a per-country journal entry, pooled across runs). `void` is a hidden or invalid ending; a `void` share above its range means a legitimate path is hidden and should become a visible ending. `open` rows are derived (still active at 1991) and are not recorded.

Scale (as seen from 1946, not hindsight): near-certain 85-95%, likely 60-80%, contingent 35-60%, long shot 8-20%, rare 2-8%, should not happen under 2%. An ahistoric ending never has a higher target than the historical one. China and Korea follow the early key cases thread's proposal; Germany, civil rights, minority rule and decolonization follow the key-JEs conversions thread's. The judged table with reasons is in the project files (`outcome-variance/judged.md`); this TSV is the source tools read. Status: proposed 19 Dec 2026, awaiting Jack's review.

## The ledger

`common/scripted_effects/cwp_outcome_ledger.txt`:

- `cwp_record_ending = { JE = <key> END = <id> }` (country scope): global counter `cwp_end_<key>__<id>` (double underscore) plus the same-named variable on the country. Hidden from tooltips.
- `cwp_record_ending_global = { ... }`: the counter only, for contextless journal entries.
- `client_entry` endings (`joined`, `declined`; `cwp_client_effects.txt`) use the global form only: counters `cwp_end_client_entry__joined` and `__declined`, no country variable.

`<key>` is the journal entry key without `je_cwp_`. Each concluded case records exactly one ending, as the first line of the outcome's `effect` or, where an event or scripted effect decides the result, there (Newfoundland referendum events; coup `strike` in `cwp_coup_strike_now` plus `strike_won` / `strike_lost` in `cwp_coup_succeed` / `cwp_coup_fail`, and `uncovered` also in `cwp_coup_arrest_succeeds`; unions `proclaimed` / `faded` in `cwp_union_effects.txt` with `JE = union_$U$`). The coup's `void` outcome records only when the plot was neither resolved nor rolling, so it does not double-count.

**A new mainline journal entry, or a new ending, adds a `cwp_record_ending` call and a row in `outcome-targets.tsv` in the same branch.**

## Measuring

`tools/aar` (branch `tools/aar-ending-counts`) reads the counters into `facts.json`, keeps `~/forge/runs/aar/ending-counts.csv` across runs, and writes digest section 11 with each ending's running share flagged `low` / `high` beyond 1.64 standard errors of its range. No dedicated calibration batches (Jack, 19 Dec): ordinary AAR and backfill runs accumulate, and owners dial levers in by eye. An ending outside its range is a tuning bug: move levers, AI weights and thresholds, never force a result.

## Known gaps

- Proposed `stalled` timeout endings (ebloc labour unrest, perestroika, the Iberian transition) are not built yet.
- Newfoundland: if Canada does not exist, a confederation vote leaves no ending recorded.
- Coup: a strike whose plotter is gone at the roll records `strike` only.
