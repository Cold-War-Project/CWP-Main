# Migration: mass-migration and migration-pull defines

Area: who migrates between countries, where they go and how many move at once. Source: lever 5 of the long-term
economy program (4 Dec 2026), the judged merge of plans A and B (audit notes on Forge, outside the repo:
`followup/long-term-economy/JUDGED-2.md`, lever 5 and claim E7; DECISIONS D6, D7). Branch `econ/migration-rules`.
Pure defines: `NPops` in `common/defines/cwp_defines.txt`, which restates only the changed keys.

## Why

Run 1 (CWP2 9fb6f038c, one observer run to 1980) gave Britain 21 mass migrations and the US 5. GBR went from 53.5M (1946)
to 87.8M (1980), and 30.5% of it was outside the four British Isles cultures (Brazilians 10.0M, Italians 2.7M, Mexicans 2.5M).
The South Atlantic Islands grew to 5.5M people. Three causes:

- **Acceptance.** Brazilians and the British share `heritage_group_european`. Under `law_multicultural` with
  citizenship level 5, a Brazilian pop in GBR has about 85 acceptance. In the segregated US it has about 60.
- **The gate.** A pop below the target's `country_migration_restrictiveness_add` cannot migrate internationally. Border
  control gives 2 plus 10 a level under `law_migration_controls`: 42 for the US (level 4), 52 for GBR, Canada and
  Australia (level 5). `MIN_REQUIRED_ACCEPTANCE_FOR_MIGRATION` (30) sits below that, so it never binds for these
  countries.
- **Random state picks and ×5 caps.** With vanilla's 0.5 random factor, 8 of GBR's 21 episodes went into the islands
  and Bermuda. With vanilla's ×5 immigration cap, one episode (BRZ to Lancashire, 1972) moved about 4.6M people within a
  year.

## The rule

| Key (`NPops`) | Vanilla 1.15.3 | CWP | Reason |
|---|---:|---:|---|
| `MIGRATION_MAX_PER_STATE_MASS_IMMIGRATION_MULT` | 5.0 | 1.5 | weekly cap of a mass-migration target state (its neighbours get 0.5 of it); episodes of millions into one region |
| `MIGRATION_MAX_PER_STATE_MASS_EMIGRATION_MULT` | 3.0 | 1.5 | the origin side, matched to the immigration side |
| `MAX_ACCEPTANCE_RATIO_MULT_MIGRATION` | 5 | 2 | at most ×2 more migration from an acceptance gap; multicultural GBR no longer draws a ×5 share |
| `MASS_MIGRATION_TARGET_COUNTRY_RANDOM_FACTOR` | 0.5 | 0.2 | the target country follows attraction more than chance |
| `MASS_MIGRATION_TARGET_STATE_RANDOM_FACTOR` | 0.5 | 0.1 | migrants go to the most attractive states, not islands picked at random |
| `MIGRATION_PULL_FROM_LIVING_STANDARD` | 2 | 3 | pull per point of the state's average SoL: migration follows living standards (Jack, 4 Dec 2026) |
| `MIGRATION_PULL_FROM_AVAILABLE_EMPLOYMENT_MAX` | 30 | 15 | cap on the pull from vacant jobs; tiny colonies with more vacancies than workers no longer outbid industrial regions |

**Kept at vanilla, on purpose:**
- `MIN_REQUIRED_ACCEPTANCE_FOR_MIGRATION` 30. It is not the binding gate (see above). Plan A's cut to 15 would change
  almost nothing for the US.
- `MIGRATION_MAX_PER_STATE_INFRASTRUCTURE` 5. It also caps ordinary migration inside a market, so plan B's cut to 0.5
  would throttle internal migration about 8×.
- `MASS_MIGRATION_ORIGIN_MIN_TURMOIL` 0.15 and `MASS_MIGRATION_SPAWN_CHANCE_STRUGGLING_FACTOR` 0.2. Both plans' changes
  to these would *add* episodes, and the aim is fewer, smaller and SoL-led ones.
- Citizenship and border-control laws. Law edits belong to the politics thread.

Every key and its vanilla value is from vanilla `common/defines/00_defines.txt` (`NPops`, `##### MIGRATION #####`).
Defines are not in the script docs. The related modifiers are: `country_migration_restrictiveness_add`,
`country_mass_migration_attraction_mult` and `power_bloc_allow_wider_migration_area_bool` (modifiers.log).

## How the engine uses them

The vanilla define comments are the only documentation. The selection formulas are not published, so the readings below
are marked V (verified in the defines, the save or the script) or U (a plausible reading).

- **Who may go (V):** a pop with acceptance below max(30, target restrictiveness) in the target is excluded.
- **New-community penalty (U):** `CULTURAL_COMMUNITY_ACCEPTANCE_DELTA_ON_SPAWN` −0.3 gives a new community −30
  acceptance, which decays 0.25 a month. If prospective targets are scored with that delta, it explains run 1 exactly:
  - the segregated US was closed to Latin Americans (60 − 30 < 42) and got no episodes before 1971;
  - multicultural GBR was open (85 − 30 ≥ 52);
  - Canada was open only through Quebec (franco-Canadian catholics, 84 − 30 ≥ 52);
  - Afro-Caribbean pops could not reach GBR (55 − 30 < 52), the reverse of real postwar Britain.
- **Attraction (V, from the define comments):** a state's pull is 2 (now 3) × average SoL, plus the vacancy term
  (capped at 30, now 15), minus the unemployment term. Market migration uses it directly. Mass migration uses it after
  the gate.
- **Volume (V):** the weekly limit of a target state is (500 + 5 × infrastructure) × the immigration multiplier, and each
  neighbouring target state gets 0.5 of it. An origin state's limit is min(500 + 5 × infrastructure, 0.5% of
  population) × the emigration multiplier. An episode lasts 12 months, with a 48-month cooldown per culture and origin.

## Expected effect (1965 situation of run 1)

The calculation is on Forge in the audit notes (`followup/long-term-economy/migration/scratch/expected.py`, which reads
the run-1 1965.2.1 save). Results:

- **Islands: fixed.** With the state random factor at 0.1, a state under 1M people (Bermuda 91 pull, the South
  Atlantic Islands 90) is never the pick over the core (Home Counties 114, Lancashire 112). This holds under every
  reading of the random factor and of the job term (vanilla: 1-11% of picks).
- **GBR against the US before 1971: unchanged.** The gate decides it, and the gate is not in this lever. Latin American
  and Polish exoduses can reach GBR (and Quebec) but not the segregated US.
- **GBR against the US after the US moves to cultural exclusion:** in a head-to-head pick, the US share goes from 43-55%
  to about 61%. The range comes from two readings of the acceptance-ratio cap.
- **Episode size:** about 0.55-0.65× the run-1 size if demand above the weekly limit is lost, and close to unchanged if
  it carries over. The main target plus about 3 neighbours at 0.5 each still take about 95k a week (Lancashire), so the
  BRZ 1972 episode goes from 4.6M to about 2.5-3.0M, not to the 0.2-0.5M plan B expected. Episodes into the Home
  Counties (infrastructure about 10,600) can still reach 4M a year.
- **Rough 1990 projection:** GBR's foreign-culture gain falls to about 0.4-0.65× of run 1, so the share likely lands
  around 15-25% (run 1 ended in 1980; colonies that leave by 1990 take their own cultures with them). That misses the ≤ 10% pass line and may cross the 15% fail line. The US gain from episodes rises only
  a little. **The batch decides.** If the GBR share misses, iterate on volume: the immigration multiplier 1.5 → 0.75, or
  `MASS_MIGRATION_NEIGHBORING_TARGET_STATE_LIMIT_FRACTION` 0.5 → 0.25. The citizenship-law acceptance weights belong to
  the politics thread.

Targets, read with `python3 -m tools.econ_bench longterm`, section 5 (branch `tools/econ-bench-longterm`):

| Measure | Pass | Fail |
|---|---|---|
| GBR population 1990 | ≤ 64M | > 70M |
| GBR non-British-Isles share 1990 | ≤ 10% | > 15% |
| US non-primary-culture gain 1946-91 | +6 to +22M | < +3M |
| Largest single episode | ≤ 1M | |
| Episodes into states under 1M | 0 | ≥ 3 |
| Brazil 1980 | ≥ control | |

Risks:
- Refugee-like flows (partition 1947, Palestine, Korea) also go through this engine path, so they get smaller. Check
  that they still happen.
- More discrimination radicals may appear in receiving states.

## Power-bloc test arm (documented, not built)

`power_bloc_allow_wider_migration_area_bool` ("Allows Migration … between members of a Power Bloc that don't share a
Market", modifiers.log) is the only channel that lets ordinary SoL-driven migration cross markets: Italians to Germany,
Mexicans to the US. Its behaviour is U. To test it:

1. Pick a principle that Western blocs hold in run 1. Check `common/power_bloc_principles` and the run-1 saves for which
   principles NATO-side blocs actually take.
2. Add `power_bloc_allow_wider_migration_area_bool = yes` to that principle's `modifier` block at one tier only. Use a
   same-name override in the mod's principle file, since the folder has no `replace_paths` entry. Add the loc the
   tooltip needs, and take a GUI screenshot of the principle tooltip (Jack's screenshot rule).
3. Run it as arm 5b next to 5a in the same batch (4 runs to 1991).
4. It lands only if net flows go toward higher SoL, and no member's foreign-culture share exceeds 15% (DECISIONS D7).

## Open

- The gate pattern (multicultural open, segregation closed) is set by the citizenship laws' acceptance weights. Plan B
  §5.2.3 proposes a flat multicultural bonus and border control at 8 a level. Revisit only on batch evidence.
- `pm_trade_center` carries +25% migration pull (`economy.md`), which scales with the new SoL term.
- Branch `econ/population-curve` also adds an `NPops` block to `cwp_defines.txt` (population growth keys). When both land, keep one `NPops` block holding both key sets (no key overlaps). Vanilla itself ships two `NPops` blocks in `00_defines.txt` (lines 1425 and 1799), so the engine merges repeated blocks, but one block is the safe form.
