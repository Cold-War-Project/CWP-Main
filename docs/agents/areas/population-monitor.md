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
- foreign stock of a host = pops whose culture heritage is not one of the host's primary heritages and whose culture is not a homeland culture of that state. Homelands are read from the save itself (`cultures[].core_states`, which also covers script-added homelands; checked identical to the history `add_homeland` data at three dates). Same-heritage moves are invisible by design: within Latin America, from Arab states to the Gulf, between German-speaking states;
- natural growth follows LOCATION, not culture: each foreign culture's opening stock grows at the growth of the host's own (primary-heritage) people in the same states (Cantonese in Indonesia grew 32% while Cantonese worldwide grew 9%; a culture's home rate would also contain the origin's own emigration and charge it twice). Fallbacks: the host's own-heritage growth over the whole host (at least 100,000 and a fifth of the host), then the host's total growth, then the world's. The save has no births or deaths per country, state or pop, so this proxy is used; it is not popmon's derived birth/death rates (UNRELIABLE as a natural-growth estimate: observed change minus derived natural change is +-15-37M a decade for the PRC, which has no migration);
- a culture's flow above a 1,000-person floor is an inflow (the origin culture -> destination table, exact per culture). A flow below minus the floor is assimilation or return: the foreign stock shrank against the host's growth. It is reported per host (`assim`), never netted into the host's immigration nor into an origin's emigration (arrived people who convert have still arrived; a shrinking stock cannot be told from conversion). Netting shrinkages in made small, systematic assimilation of old minorities drive hosts negative (PAK -7.5M with a 0.1% floor, USA -2.2M of Afro-American assimilation) and mirrored it as positive "emigration" of tiny holders (LIB +5.1M on 1.1M people, XIN -1.4M);
- emigration: each culture's inflows into all hosts are charged to the countries holding that culture as a PRIMARY culture, split by their home stock of it; with no holder, to the countries holding its heritage as primary. A holder is charged at most 25% of its home stock of the culture per gap, the excess and everything with no holder goes to `_unattributed` (b722 1946-91: 2.9M in all, 1.1M of it in 1970-80). Attributing by heritage had put a Brazil outflow of -9.8M in 1970-80 when Brazil had none, since all Latin American tags share one heritage;
- net = inflows - emigration, summed over every save gap inside the sample window. `!` in the popmon cell = the window's net is above 30% of the population: read it as an artefact (b722: ESW, ROM, DCR, HAI, CUB, VNZ, CLM, XIN, URU, PRG and others, mostly the Latin American and Eastern Europe emigrants of the runs).
Heritage is NOT in the save; it comes from `common/cultures` through `load_game_data()`: the checkout holding the module by default, `--build-sha SHA [--repo DIR]` (a subdirectory of a repo is fine) for a build's commit via `git show`, or `--culture-dir`. popmon loads it BEFORE the slow scan; if it is missing popmon logs it and the migration columns read n/a instead of failing the run. The AAR tool must pass the run's build sha and a git checkout, a culture dir, or export `common/cultures`; its `popmon_tree()` exports only `tools/econ_bench`, which holds none of them. Homelands need nothing extra.
Duplicate tags in a save (OMA twice in 1972) are merged: their states share the tag and their primary cultures are unioned.
Confounds, not removed: return migration reads as assimilation and is missing from the net; a change of the country's primary cultures within a gap (flagged `*`, the opening set is used); a minority that is not a recorded homeland and converts or grows differently from the host's own stock; internal moves across a homeland boundary look like migration (a culture whose people move between its homeland and other states of the same country); a culture with no primary holder (its emigration is unattributed); stock in a state that changed owner twice inside a gap; the 25% cap and the 1,000 floor are judgement values. Where several countries hold the same culture the split is an allocation, not a measurement.

**Validation on b722** (net, M, summed over decade windows; old = ccb4b2884, new = this version; the windows are the saves nearest the sample dates, 1946.11 to 1991.3):

| Entity | 1946-49 | 1949-59 | 1959-70 | 1970-80 | 1980-89 | 1989-91 | 1946-91 |
|---|---|---|---|---|---|---|---|
| ITA | -0.01 / -0.00 | -0.05 / -0.04 | -0.03 / -0.01 | +6.42 / +6.39 | +8.27 / +8.93 | +0.11 / +0.32 | +14.70 / +15.58 |
| FRA | -0.11 / +0.01 | -0.21 / +0.03 | +2.45 / +2.65 | +5.21 / +5.63 | +4.88 / +5.85 | +0.13 / +0.24 | +12.36 / +14.42 |
| MEX | -0.05 / +0.00 | -0.20 / -0.00 | -0.18 / +0.00 | -6.84 / -6.69 | -2.04 / -2.85 | +0.25 / +0.00 | -9.06 / -9.54 |
| ARG | -0.17 / -0.00 | -0.38 / +0.00 | -0.78 / -0.65 | -3.94 / -3.46 | -1.11 / -1.37 | +0.15 / -0.00 | -6.22 / -5.49 |
| BRZ | -0.12 / -0.00 | -0.47 / -0.01 | -0.24 / -0.00 | -0.13 / -0.00 | -0.26 / +0.01 | -0.04 / -0.00 | -1.26 / -0.01 |
| USA | -0.07 / +0.44 | -0.62 / +1.37 | -1.52 / +0.28 | +5.84 / +6.91 | +2.25 / +3.44 | -0.23 / +0.02 | +5.66 / +12.47 |
| PRC tag only | +0.27 / +0.02 | +0.54 / +0.05 | +0.95 / +0.22 | +0.73 / +0.26 | +0.94 / +0.34 | +0.05 / +0.01 | +3.48 / +0.90 |
| PRC, all China tags | +0.34 / -0.00 | +0.52 / -0.05 | +0.57 / -0.06 | +0.43 / +0.03 | +0.16 / -0.28 | +0.02 / -0.00 | +2.04 / -0.36 |
| IND (HND) | +0.39 / +0.10 | -0.40 / +0.08 | -0.89 / -0.15 | -0.47 / -0.36 | +1.86 / -0.11 | +0.19 / -0.04 | +0.68 / -0.47 |
| PAK | -0.41 / -0.00 | -0.34 / -0.02 | +0.36 / -0.01 | -0.16 / -0.02 | -2.12 / -0.04 | -0.04 / +0.17 | -2.71 / +0.08 |
| IDS | +0.78 / +0.27 | +1.05 / -0.14 | -0.36 / -0.10 | -0.86 / -0.03 | -2.19 / -0.05 | -0.54 / +0.00 | -2.13 / -0.05 |
| LIB | +0.42 / +0.00 | +1.64 / -0.00 | +1.32 / -0.15 | +0.93 / +0.00 | +0.71 / -0.05 | +0.09 / -0.01 | +5.10 / -0.20 |
| XIN | -0.03 / -0.04 | -0.04 / -0.08 | -0.39 / -0.28 | -0.31 / -0.23 | -0.58 / -0.42 | -0.03 / -0.00 | -1.38 / -1.06 |
| CUB | -0.31 / -0.29 | +0.02 / -0.02 | -0.12 / -0.14 | -0.59 / -0.48 | -3.02 / -2.27 | +0.09 / -0.00 | -3.94 / -3.19 |
| VNZ | +0.00 / -0.00 | +0.00 / -0.00 | -0.01 / -0.01 | -1.12 / -1.07 | -1.93 / -2.02 | -0.10 / -0.10 | -3.15 / -3.20 |
| ROM | -0.18 / -0.01 | -0.34 / -0.01 | -1.10 / -0.76 | -1.63 / -1.46 | -1.45 / -1.70 | -0.76 / -0.71 | -5.46 / -4.67 |
| CZH | +0.04 / +0.01 | +0.02 / -0.01 | -0.64 / -0.61 | -0.11 / -0.19 | -1.75 / -1.25 | -1.53 / -1.02 | -3.97 / -3.06 |

Reading it: PAK, IND, IDS, LIB and BRZ read about 0 (the old PAK -2.1M in 1980-89 was Kannauji assimilation with IND +1.9M as its mirror; LIB +5.1M and BRZ -9.8M in 1970-80 were charges for other countries' assimilation and shared heritage). The PRC tag alone still reads +0.9M over the run (all China tags -0.4M). XIN still reads -1.06M on 0.56M people (Uighur inflows into other hosts charged to XIN at the 25% cap per gap): flagged `!`. USA pre-1970 reads +0.4, +1.4 and +0.3M (positive inflows only: Afro-American assimilation, -13.0M over the run, is in the assimilation bucket, not the net); it is not 0 but is under 1% of the population. USA 1970-90 +10.4M. MEX 1970-90 -9.5M. ITA 1946-91 +15.6M net, with +15.3M Latin American inflow in 1970-91 (stock 14.9M at 1991.3); FRA +14.4M net, with +7.9M Latin American inflow (stock 8.6M).

Latin American stock (heritage_latin_american_settler) in ITA: 0.0 / 6.2 / 14.8M at 1971.1 / 1980.12 / 1990.11 (14.9M at 1991.3); FRA 3.5 / 6.6 / 8.6M. The waves show in the per-gap Latin inflow: FRA +1.85, +1.13, +0.68M across 1970.7-1971.12; ITA +1.53, +1.29, +0.57M across 1977.5-1978.7; ITA +3.43, +2.46, +1.40M across 1983.6-1984.7.

**Cross-check only: weekly rate x gap.** The last-week net (in - out) at the two ends of each gap, averaged, times the weeks in the gap, summed. A save holds one week: bursts shorter than the gap are invisible and a burst caught at one end is multiplied across the gap, so it overshoots several-fold (b722 1970-90: ITA +27.8M against +14.8M stock-based; MEX -31.0M against -8.6M; USA 1970-80 +24.3M against +5.8M). Never treat it as truth. The old column, last week x52 per 1,000, stays in the same table.

**Pops without `workforce=` or `dependents=` lines** (zero-size pops) were skipped by popmon's `extract_save` regex; they are now counted (cache schema 5). Effect on b722: 1946.11 +4,654 pops matched, no change in people; 1972.11 +12,093 pops, world +0.2M (+0.007%; RUS +0.08M); 1991.3 +10,296 pops, +0.3M (+0.01%). No entity moves by more than 0.1%.
