# Outcome variance: endings weighted by real-life certainty (`cwp_record_ending`)

Owner: the outcome-variance thread (from 19 December 2026). Rule: AGENTS.md, "Outcome odds follow real-life certainty" (Jack, 19 Dec 2026).

## Why

A cross-run read of seven observer runs to 1991 found the mainline journal entries reaching the historical ending every time (Communist China 15 of 15 AARs, Germany divided 7 of 7, Eastern Europe sovietized 7 of 7, Korea united by war 7 of 7) while things that history had in plenty (monarchies falling, coups in Thailand and Turkey, Iberia democratizing) never happened. Jack: endings should vary, weighted by how certain each was in real life; a Nationalist China should turn up in an occasional run.

## Targets

`outcome-targets.tsv` (this folder) holds one row per ending of each of the 78 mainline journal entries (`kind = je`; one of its keys, `constituent_assembly`, is an event every new state gets), 42 world-state checks no journal entry decides (`kind = sys`) and a few informational counters (`kind = info`, no range). Columns: `kind key end_id lo hi unit historical horizon note`. `unit` is `runs` (share of observer runs) or `cases` (share of concluded instances of a per-country journal entry, pooled across runs). `void` is a hidden or invalid ending; a `void` share above its range means a legitimate path is hidden and should become a visible ending. `open` rows are derived (still active at 1991) and are not recorded.
`outcome-targets.tsv` (this folder) holds one row per ending of each mainline journal entry (`kind = je`), 42 world-state checks no journal entry decides (`kind = sys`) and a few informational counters (`kind = info`, no range). Columns: `kind key end_id lo hi unit historical horizon note`. `unit` is `runs` (share of observer runs) or `cases` (share of concluded instances of a per-country journal entry, pooled across runs). `void` is a hidden or invalid ending; a `void` share above its range means a legitimate path is hidden and should become a visible ending. `open` rows are derived (still active at 1991) and are not recorded.
`outcome-targets.tsv` (this folder) holds one row per ending of each mainline journal entry and foreign operation (`kind = je`, 57 keys), 42 world-state checks no journal entry decides (`kind = sys`) and a few informational counters (`kind = info`, no range). Columns: `kind key end_id lo hi unit historical horizon note`. `unit` is `runs` (share of observer runs) or `cases` (share of concluded instances of a per-country journal entry, pooled across runs). `void` is a hidden or invalid ending; a `void` share above its range means a legitimate path is hidden and should become a visible ending. `open` rows are derived (still active at 1991) and are not recorded.
`outcome-targets.tsv` (this folder) holds one row per ending of each of the 55 mainline journal entries (`kind = je`), 42 world-state checks no journal entry decides (`kind = sys`) and a few informational counters (`kind = info`, no range). Columns: `kind key end_id lo hi unit historical horizon note`. `unit` is `runs` (share of observer runs) or `cases` (share of concluded instances of a per-country journal entry, pooled across runs). `void` is a hidden or invalid ending; a `void` share above its range means a legitimate path is hidden and should become a visible ending. `open` rows are derived (still active at 1991) and are not recorded.
`outcome-targets.tsv` (this folder) holds one row per ending of each mainline journal entry (`kind = je`; `emp_demand`, `emp_terms` and `emp_federation` are decisions in events, one case per demand or new state), 42 world-state checks no journal entry decides (`kind = sys`) and a few informational counters (`kind = info`, no range). Columns: `kind key end_id lo hi unit historical horizon note`. `unit` is `runs` (share of observer runs) or `cases` (share of concluded instances of a per-country journal entry, pooled across runs). `void` is a hidden or invalid ending; a `void` share above its range means a legitimate path is hidden and should become a visible ending. `open` rows are derived (still active at 1991) and are not recorded.

Scale (as seen from 1946, not hindsight): near-certain 85-95%, likely 60-80%, contingent 35-60%, long shot 8-20%, rare 2-8%, should not happen under 2%. In a single-case journal entry (one country, one fork) an ahistoric ending never has a higher target than the historical one; the per-country templates use named reference cases and are judged against those. China and Korea follow the early key cases thread's proposal; Germany, civil rights, minority rule and decolonization follow the key-JEs conversions thread's. The judged table with reasons is in the project files (`outcome-variance/judged.md`); this TSV is the source tools read. Status: approved by Jack 19 Dec 2026 (all of the judged table, the China and Korea shares and the Eastern Europe plan). Coup rule (Jack, same day): putsch weights may only rise where conditions historically led to coups; no stricter requirement may make coups less likely anywhere.

## The ledger

`common/scripted_effects/cwp_outcome_ledger.txt`:

- `cwp_record_ending = { JE = <key> END = <id> }` (country scope): global counter `cwp_end_<key>__<id>` (double underscore) plus the same-named variable on the country. Hidden from tooltips.
- `cwp_record_ending_global = { ... }`: the counter only, for contextless journal entries.
- `client_entry` endings (`joined`, `declined`; `cwp_client_effects.txt`) use the global form only: counters `cwp_end_client_entry__joined` and `__declined`, no country variable.
- `cwp_record_ending_global_first = { ... }`: as above but only the first conclusion of a run is counted (global guard `cwp_end_first_<key>`). Used by `indonesian_revolution`, `indochina_war` and `algerian_question`, which can reopen after a 10-year cooldown and would otherwise record a second ending in the same run (19 Dec 2026 review).

`<key>` is the journal entry key without `je_cwp_`. Each concluded case records exactly one ending, as the first line of the outcome's `effect` or, where an event or scripted effect decides the result, there (Newfoundland referendum events; coup `strike` in `cwp_coup_strike_now` plus `strike_won` / `strike_lost` in `cwp_coup_succeed` / `cwp_coup_fail`, and `uncovered` also in `cwp_coup_arrest_succeeds`; unions `proclaimed` / `faded` in `cwp_union_effects.txt` with `JE = union_$U$`). The coup's `void` outcome records only when the plot was neither resolved nor rolling, so it does not double-count.

**A new mainline journal entry, or a new ending, adds a `cwp_record_ending` call and a row in `outcome-targets.tsv` in the same branch.**

## Measuring

`tools/aar` (branch `tools/aar-ending-counts`) reads the counters into `facts.json`, keeps `~/forge/runs/aar/ending-counts.csv` across runs, and writes digest section 11 with each ending's running share flagged `low` / `high` beyond 1.64 standard errors of its range. No dedicated calibration batches (Jack, 19 Dec): ordinary AAR and backfill runs accumulate, and owners dial levers in by eye. An ending outside its range is a tuning bug: move levers, AI weights and thresholds, never force a result.

## Nationalization disputes

`je_cwp_nationalization` (key `nationalization`, unit `cases`): most disputes in history ended in some payment or new terms, and outright seizure without payment was the exception. The ranges follow the AI weights and conditions described in [nationalization.md](nationalization.md) and still need observer runs.

## Known gaps

- **Mainline** means a journal entry whose ending decides a country's sovereignty, borders, regime type or camp and which is listed in `outcome-targets.tsv`. Outcome-deciding entries not yet covered (no ledger calls, no rows): `ending_the_occupation`, `afr_proxy_war`, `ebloc_succession`, `bureaucratic_authoritarianism`, `partition_mandate`, `latam_populism`, and the US entries (Great Society, Red Scare, Stagflation). Known gap until built.
- **Mainline** means a journal entry whose ending decides a country's sovereignty, borders, regime type or camp and which is listed in `outcome-targets.tsv`. Outcome-deciding entries not yet covered (no ledger calls, no rows): `austrian_state_treaty`, `ending_the_occupation`, `afr_proxy_war`, `ebloc_succession`, `bureaucratic_authoritarianism`, `partition_mandate`, and the US entries (Great Society, Red Scare, Stagflation). Known gap until built.
- The Iberian (`eur_transition`) `stalled` ending is built. The proposed `stalled` endings of ebloc labour unrest and perestroika are not built yet.
- `info` rows in the TSV (coup `strike`, `union_PTG/ARA/WAU/EAU` `faded`) are informational counters with no range, not ending shares.
- Newfoundland: if Canada does not exist, a confederation vote leaves no ending recorded.
- Coup: a strike whose plotter is gone at the roll records `strike` only.
