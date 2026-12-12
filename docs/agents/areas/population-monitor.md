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

Code: `tools/econ_bench/migration.py` (importable: `scan_run`, `stock_series`, `weekly_flows`, `window`, `culture_stock`). popmon scans EVERY save of the run (cached as JSON in `<out>/cache-migration`), not only the decade ones. A full cold scan of the 101-save b722 run took 280 s with 8 jobs on a loaded machine (load average ~25); a warm cache re-analysis takes about 2 s.

**Which save block is the last week.** `last_week_pop_migration_statistics` is the completed previous week; `pop_migration_statistics` (no prefix) is the current week still being accumulated, so it is partial. Evidence on b722 (101 saves): the prefixed block covers 500-555 of ~760 states in every save and its in/out totals match each other world-wide with smooth values (120-200k a week; waves of 400-800k in 1972, 1977-78, 1983-84). The unprefixed block covers 0 states in some saves (1959.5, 1965.8, 1988.1), 36-70 in others, 440-480 in others; when its coverage is nearly full its world total equals the last-week total (1962.3: 120k vs 125k; 1967.7: 142k vs 145k; 1991.3: 241k vs 272k), when low it is a fraction; in a state present in both, the values are almost never equal (1-8 states out of hundreds) and neither is consistently larger (median ratio 0.99-1.14). That is what an accumulating counter looks like. popmon used the unprefixed block and so read a random fraction of a week (and missed the waves); it now reads `last_week_...`. The AAR thread (tools/aar/rawscan.py, `population_own`) already reads the right block. One week is still only one week: use the stock measure for totals.

**Primary: stock-based net migration** (the migration column). Between consecutive saves, per country (tag), over states whose owner tag is the same in both saves (annexations, secessions and border changes are excluded from every stock and from the growth rate):
- foreign stock at home = pops in the country's states whose culture heritage is not one of its primary heritages; immigration by culture = stock_1 - stock_0 x (1 + g);
- g = growth of the country's own primary-heritage pops at home over the interval. The save has no births or deaths per country, state or pop, so this proxy is used; it is not the derived birth/death rates (unreliable, see Known limits);
- emigration from country C = the immigration (same formula, host's own g) of C's primary heritages into every other country that does not hold that heritage as primary. A pop of C's heritage in a country sharing the heritage (Mexican-heritage pops in Argentina) is not counted as an emigrant: it is that country's own growth;
- where several origin countries share a heritage (all Latin American settler countries share `heritage_latin_american_settler`), a heritage's emigration is split between them by home stock of that heritage. That split is an allocation, not a measurement; the per-culture immigration into the host (Latin American cultures into ITA and FRA) is exact;
- net = immigration - emigration, summed over every save gap inside the sample window.
Heritage is read from this checkout's `common/cultures`; a culture the build defines differently would be mapped by this file.
Confounds, not removed: assimilation and culture conversion shrink the foreign stock, so immigration is understated and `g` is overstated (the USA reads -1.4M to -3.7M a decade before 1970 for this reason; the PRC control reads +0.5M to +4M a decade on 700M people, minority conversion); a change of the primary cultures within a gap (flagged `*`; the opening set is used for both ends); national minorities of another heritage count as foreign stock, only their change matters; one-state-per-tag aggregation means a country that exists for part of the window is measured only on states it held at both ends of each gap.

**Cross-check only: weekly rate x gap.** The last-week net (in - out) at the two ends of each gap, averaged, times the weeks in the gap, summed. A save holds one week: bursts shorter than the gap are invisible and a burst caught at one end is multiplied across the gap, so it overshoots several-fold (b722: ITA +27.8M for 1970-90 against a 17-20M total gain and +14.6M stock-based; MEX -31M against -5.5M stock-based). Never treat it as truth. The old column, last week x52 per 1,000, stays in the same table.
