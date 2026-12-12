# Population: monitoring against history (popmon)

Jack (2026-12-11): population is tracked against history continually. The tool is `tools/econ_bench/popmon.py`. The curve and the lever design are documented in population.md on branch `econ/population-curve` (the rules, the 11 Dec fix and the birth lever); this file covers the monitor.

## The command

```
python3 -m tools.econ_bench popmon <run dir | facts.json | AAR run name> [--out DIR] [--curve fixed|vanilla|collapse] [--jobs N] [--section]
```

- **Input**: a finished observer run (`~/forge/observer/<run>`, its `saves/` or a folder of saves; `.v3` and `.v3.zst`, the latter read in memory through Python 3.14 `compression.zstd`, never decompressed to disk), or an AAR `facts.json` (a path, a folder holding one, or a run name under `~/forge/runs/aar/`) when the saves are gone. Facts give population and average SoL only.
- **Samples**: the save nearest 1 January of 1946, 1950, 1960, 1970, 1980, 1990 and 1991 (within 160 days, 330 for 1946). One save is about 6 s to read; the extract of each is cached in `<out>/cache/`, so a rerun reads no saves.
- **Output** in `--out` (default `~/forge/econ-runs/popmon-<run>`): `POPMON.md`, `popmon.json`, `cache/`. `--section` prints the markdown section (heading level 4) instead of the path. The AAR thread can call `python3 -m tools.econ_bench popmon <run dir>` on any run dir; the grader (`arms/grade/grade_watch.py`) adds it as "Population vs history (popmon)" under each finished run.
- Stdlib only. Needs Python 3.14 for `.zst` saves.

## The entities (20 countries plus PAK, BAN where the tag exists, undivided India, and PRC/ROC memo rows)

USA, RUS (the USSR), PRC, IND (game tag HND), PAK, BAN (only when the game has a BAN tag; it has none, East Bengal is inside PAK, so PAK is compared with Pakistan plus Bangladesh), undivided India (HND+PAK+BAN), JAP, GER (sum of GER, DDR, WGR and the AOZ/BOZ/FOZ/SOZ zones), GBR, FRA, ITA, BRZ, MEX, IDN (IDS), NGA (SOK), EGY, TUR, IRN (PER), CAN, AST, ARG. PRC is the sum of every China tag (PRC, ROC, TIB, XIN ...) against mainland China plus Taiwan, because in 1946 the ROC tag holds the mainland and the tag split varies by run; "memo" rows show the PRC and ROC tags alone and are never flagged.

## History table

`tools/econ_bench/data/population_history.tsv`, millions, UN World Population Prospects for 1950-1990 and Maddison for 1946. The values are from memory and approximate (about +-3%, +-5% for 1946, Nigeria, Indonesia, Iran, Egypt); the file header states the territory convention of every row. Edit the file, not the code, to correct a figure. Drift = sim / history - 1, flagged beyond +-15% at or before 1970 and +-20% after.

## What each metric maps to

| Metric | How it is computed | Lever it answers to |
|---|---|---|
| Population | Sum of pop sizes (workforce + dependents) in the country's states, from the `pops` section | births, deaths, migration, territory; every lever below |
| Average SoL | Game `avgsoltrend` of the country, population-weighted over a sum entity (the pop-weighted `previous_quality_of_life` is also stored as `sol_pops`) | the NPops SoL curve: SoL picks the base birth and death rate |
| Urbanization, `urban_proxy_pct` | 100 - share of people in the agrarian pop types (peasants, farmers, slaves). The save has no urban/rural split and no country urbanization value (state urbanization is derived by the engine from urban-centre levels and is not written), so this is NOT the game's number. It OVERSTATES: farm-free service pops and the unemployed count as urban | `cwp_demog_urban` (more urban centre per arable acre, fewer births) is the only urbanization lever; the proxy shows whether the structure moves with it |
| Urbanization, `urban_work_pct` | By workplace: the share of people (workforce + dependents) whose pop works in a non-rural building. Rural = subsistence, `_farm`, plantation, livestock ranch, logging camp, fishing, vineyard, manor house, rubber (the regex of `~/forge/scratch/poppoor/extract_urban.py`, POP-POOR.md). Pops with no workplace count as NOT urban, so it UNDERSTATES where unemployment is high; `no_workplace_pct` (`nowp` in POPMON.md) is the size of that floor. Reads 5-30 points below the proxy (EGY 1990: 55 proxy, 23 by workplace) | the building and employment structure (what the economy builds), not a lever |
| Birth and death rates ("derived") | Each pop's SoL goes through the NPops curve (below); births are scaled by `1 + (room - urban + birth) / 100 - 0.2 x pop literacy`, deaths by `1 + cwp_stat_hc_mortmod`; summed over pops, per 1,000 a year. Net % a year = (births - deaths) / 10 | `NPops` defines (`POP_GROWTH_*` in `cwp_defines.txt`), `cwp_demog_land_room`, `cwp_demog_urban_density`, `cwp_demog_birth_lever`, the literacy penalty (`zz_vanilla_static_modifiers.txt`), health-capacity mortality |
| Migration | Own-culture pops abroad (M), foreign-culture pops at home (share), and STOCK-BASED net migration since the previous sample (M, per 1,000 a year): see "Migration method" below. A second table holds the cross-check (weekly rate x gap) and the single last week x52 | migration-rules and migration-ties branches; `mig_*` states |
| Levers | `cwp_demog_room`, `cwp_demog_urban`, `cwp_demog_birth` (country variables, whole percent) and `cwp_stat_hc_mortmod`; the static modifier multipliers (`cwp_demog_land_room`, `cwp_demog_urban_density`, `cwp_demog_birth_lever`) are the fallback when a variable is absent | `common/script_values/cwp_population_values.txt`, `cwp_demog_update` |

A dash in the lever table means the variable is absent (the branch is not in the build, or the value is zero: the save omits a zero `identity`).

### The curves behind "derived"

Monthly rates per head, from vanilla's own segment lines (POP-COLLAPSE.md established the engine runs these, not the mod's restated slope keys). Births: 0.0045 up to SoL 10, then 0.0071 - 0.00026 x SoL, floored at `MIN_BIRTHRATE`, constant at `MIN_BIRTHRATE` from STABLE_SOL. Deaths: 0.0055 - 0.0002 x SoL below 5, 0.00619 - 0.000338 x SoL from 5 to 15, 0.002125 - 0.000067 x SoL from 15, floored at `MIN_MORTALITY`. Presets (`--curve`):

| Preset | MIN_BIRTH | MIN_MORT | STABLE_SOL | Meaning |
|---|---|---|---|---|
| `fixed` (default) | 0.0010 | 0.00075 | 25 | the defines now in `cwp_defines.txt` (12 births and 9 deaths per 1,000 a year above SoL 25) |
| `vanilla` | 0.0006 | 0.00045 | 25 | the base game (literacy penalty -0.1; the other presets use the branch's -0.2). Use it for runs of the control build |
| `collapse` | 0.0010 | 0.00075 | 50 | the stack-2 build that extended vanilla's lines to SoL 50 (births negative above 27); use it to read runs from before the 11 Dec fix |

Pick the preset that matches the run's build, or the derived column compares the wrong curve. The check on any preset: the "derived net" should sit near the "obs" change since the previous sample for countries without migration or territory change.

## Known limits

- Urbanization has two measures, both approximate, neither the game's: `urban_proxy_pct` (high bias) and `urban_work_pct` (low bias; a workplace in a town building is not residence in a town). The truth sits between them for most countries; a sub-5-point gap to history is not meaningful. History is `tools/econ_bench/data/urbanization_history.tsv` (UN World Urbanization Prospects urban share, 1950-1990, from memory and approximate, national definitions of urban), shown as the third number in the POPMON.md urbanization table. `popmon.json` carries `urban_proxy_pct`, `urban_work_pct`, `no_workplace_pct`, `urban_hist_pct` per entity and year (schema 3; the `urban_proxy` key is renamed).
- popmon is the single population source: the AAR thread reads its output and does not compute population or urbanization of its own (coordinator decision, 11 Dec). Migration comes from `tools/econ_bench/migration.py` (below); culture counts are exact.
- The derived birth/death rates are UNRELIABLE as a natural-growth estimate: observed change minus derived natural change is +-15-37M a decade for the PRC, which has no migration. Do not net migration against them; the migration method uses a growth proxy from the pops themselves.
- Derived rates leave out law and technology birth terms (women's suffrage, immunosuppressants and so on) and pop-level mortality modifiers other than `cwp_stat_hc_mortmod`, so they are a check, not the engine's number.
- The history table is approximate. GER, PRC and India rows depend on the territory convention in the TSV header; Nigeria is tag SOK, which can also hold neighbouring northern emirates.
- A country whose save entry lists no primary culture shows n/a for the culture-based migration counts.
- A facts.json source has no pops: derived rates use the average SoL as if every pop sat on it, with no modifiers.
- Population is the sum of pops in the country's states at the save date; the country-level `pop_statistics` can lag (see `save.py`).

**Sampling note:** samples are the save nearest 1 January, while the history table is mid-year values. A growing country therefore reads about 1% low, which is under the flag thresholds.

Rural buildings for `urban_work_pct`: subsistence, crop farms (solar and wind farms excluded, since they are power plants), plantations, livestock ranches, logging camps, fishing, vineyards and manor houses. Mines, oil rigs, oil platforms and gas wells count as urban, in the UN sense.

## Migration method

Code: `tools/econ_bench/migration.py` (importable: `load_game_data`, `scan_run`, `stock_series`, `weekly_flows`, `window`, `culture_stock`). popmon scans EVERY save of the run, not only the decade ones. Scans are cached per save (verified against the save's path, size and mtime) in `~/forge/econ-runs/migration-cache/<run>` (override `--mig-cache`), shared across out dirs; `--jobs` defaults to min(4, cpus). A full cold scan of the 101-save b722 run took 270-280 s (4 and 8 jobs, loaded machine); a warm cache re-analysis takes seconds. Scripts that call `scan_run` with jobs above 1 need a `__main__` guard (spawn pool). `window()` and `stock_series()` rebuild the per-gap series on every call unless `series=` / `weekly=` are passed.

**Which save block is the last week.** `last_week_pop_migration_statistics` is the completed previous week; `pop_migration_statistics` (no prefix) is the current week as far as the game has got. Evidence on b722 (101 saves): the last-week block covers 500-555 of about 760 states in every save and its in/out totals match each other world-wide with smooth values (120-200k a week; waves of 400-800k in 1972, 1977-78, 1983-84). The unprefixed block looks like a subset of states, each holding a full week's figure, and the subset grows during the week: coverage is 0 states in some saves (1959.5, 1965.8, 1988.1), 36-70 in others, 440-480 in others; its world total is a fraction of the last-week total when coverage is low and about the same when high (1962.3: 120k vs 125k; 1967.7: 142k vs 145k) and it can exceed it (1977.10.1); in a state present in both, the values are almost never equal (1-8 states of hundreds) and neither is consistently larger. So the unprefixed block cannot give a national weekly flow, and the old popmon column (which read it) missed the waves. There is no date or tick field in either block and the reset rule was not found. The AAR thread (tools/aar/rawscan.py, `population_own`) already reads the right block. One week is still only one week: use the stock measure for totals.

**Primary: stock-based net migration** (the migration column). Between consecutive saves, over the states whose owner tag is the same in both saves (annexations, secessions and border changes are excluded from every stock and rate):
- foreign stock of a host = pops whose culture heritage is not one of the host's primary heritages and whose culture is not a homeland culture of that state (`add_homeland` in `common/history/states`; a long-resident minority is not an immigrant);
- natural growth is taken out PER CULTURE: the culture's opening stock grows at the culture's own rate, the growth of its stock in the countries where it is a primary culture. This removes the differential growth between a minority and its host (Bengalis in Pakistan, Cantonese in Indonesia). Used only when those home countries hold at least 100,000 people and at least half of the culture's stock; otherwise the culture's growth over all hosts together (so a culture mostly living abroad, such as the Afro-Americans of the USA, can show movement between hosts but never into or out of the world), then its heritage's home growth, then the world's. The save has no births or deaths per country, state or pop, so this proxy is used; it is not popmon's derived birth/death rates (UNRELIABLE as a natural-growth estimate: observed change minus derived natural change is +-15-37M a decade for the PRC, which has no migration);
- immigration by culture = foreign_stock_1 - foreign_stock_0 x (1 + culture rate); that is the origin culture -> destination table, exact per culture;
- emigration: each culture's immigration into all hosts is attributed to the countries holding that culture as a PRIMARY culture, split by their home stock of it; if none holds it, to the countries holding its heritage as primary (split by home stock of the heritage); if none, counted as unattributed. (Attributing by heritage put a Brazil outflow of -9.8M in 1970-80 when Brazil had none, because all Latin American tags share one heritage.) Where several countries hold the same culture the split is an allocation, not a measurement;
- net = immigration - emigration, summed over every save gap inside the sample window.
Heritage and homelands are read by `load_game_data()` from `common/cultures` and `common/history/states`: the checkout holding the module by default, `--build-sha SHA [--repo DIR]` for a build's commit via `git show`, or `--culture-dir`. It raises when the data is missing or empty. The AAR tool must pass the run's build sha and a git checkout, a culture dir, or export those two folders (its `popmon_tree()` exports only `tools/econ_bench`, which holds neither).
Duplicate tags in a save (OMA twice in 1972) are merged: their states share the tag and their primary cultures are unioned.
Confounds, not removed: assimilation and culture conversion shrink the foreign stock, so immigration is understated, and a culture whose own conversions are large reads as emigration from its home; a change of the country's primary cultures within a gap (flagged `*`, the opening set is used); a minority that is not a recorded homeland of its state and grows or converts differently from its home stock still leaves a residual (the Afro-American stock moving between hosts leaves the USA at about -2.2M over 1946-59, which is not migration); stock held in a state that changed owner twice inside a gap.

**Validation on b722** (net, M; old = the first version's heritage-based method, new = this one):

| Entity | 1970-80 old / new | 1980-90 old / new | Expect |
|---|---|---|---|
| ITA | +6.4 / +6.4 | +8.2 / +8.3 | +14-18 over 1970-90, Latin stock 15M by 1991 |
| FRA | +4.9 / +5.2 | +4.5 / +4.9 | Latin stock 8-9M by 1991 |
| MEX | -3.7 / -6.8 | -1.8 / -2.0 | about -8.6 (Mexican-culture outflow, 1970-90: -8.6) |
| ARG | -1.9 / -3.9 | -0.6 / -1.1 | |
| BRZ | -9.8 / -0.1 | -5.5 / -0.3 | about 0 |
| USA | +5.1 / +5.8 | +1.3 / +2.3 | pre-1970 about 0: -0.6 and -1.5 (was -3.3, -3.7) |
| PRC (all China tags) | +4.0 / +0.4 | +2.6 / +0.2 | about 0 |
| India+Pakistan+Bangladesh | -0.5 / -0.6 | -0.2 / -0.3 | about 0 |
| IND / PAK alone | +8.5 / -0.5 and -9.0 / -0.2 | +2.6 / +1.9 and -2.7 / -2.1 | the old split was the Bengali artifact |
| IDN (IDS) | -1.8 / -0.9 | -1.8 / -2.2 | 1946-49: +17.5 (a tiny colony g) / +1.6 |

Latin American stock (heritage_latin_american_settler) in ITA: 0.0 / 6.2 / 14.8M at 1971.1 / 1980.12 / 1990.11 (14.9M at 1991.3); FRA 3.5 / 6.6 / 8.6M. The waves show in the per-gap Latin inflow: FRA +1.8, +1.2, +0.7M across 1970.7-1971.12; ITA +1.5, +1.3, +0.6M across 1977.5-1978.7; ITA +3.6, +2.7, +1.6M across 1983.6-1984.7.

**Cross-check only: weekly rate x gap.** The last-week net (in - out) at the two ends of each gap, averaged, times the weeks in the gap, summed. A save holds one week: bursts shorter than the gap are invisible and a burst caught at one end is multiplied across the gap, so it overshoots several-fold (b722 1970-90: ITA +27.8M against +14.8M stock-based; MEX -31.0M against -8.6M; USA 1970-80 +24.3M against +5.8M). Never treat it as truth. The old column, last week x52 per 1,000, stays in the same table.

**Pops without `workforce=` or `dependents=` lines** (zero-size pops) were skipped by popmon's `extract_save` regex; they are now counted (cache schema 5). Effect on b722: 1946.11 +4,654 pops matched, no change in people; 1972.11 +12,093 pops, world +0.2M (+0.007%; RUS +0.08M); 1991.3 +10,296 pops, +0.3M (+0.01%). No entity moves by more than 0.1%.
