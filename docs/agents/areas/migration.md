# Migration: mass-migration and migration-pull defines

Area: who migrates between countries, where they go and how many move at once. Source: lever 5 of the long-term
economy program (4 Dec 2026), the judged merge of plans A and B (audit notes on Forge, outside the repo:
`followup/long-term-economy/JUDGED-2.md`, lever 5 and claim E7; DECISIONS D6, D7). Branch `econ/migration-rules`.
Pure defines: `NPops` in `common/defines/cwp_defines.txt`, which restates only the changed keys.

## Why

Run 1 (CWP2 9fb6f038c, one observer run to 1980) gave Britain 21 mass migrations and the US 5. GBR went from 53.5M (1946)
to 87.8M (1980), and the foreign share was 30.5% when counting every culture outside the British Isles (Brazilians 10.0M,
Italians 2.7M, Mexicans 2.5M). JUDGED-2's figure of about 20% probably counted only 4 immigrant groups (DECISIONS D11).
The South Atlantic Islands, a small colony state, received 5.5M migrants. Three causes:

- **Acceptance.** Brazilians and the British share `heritage_group_european`. Under `law_multicultural` with
  citizenship level 5, a Brazilian pop in GBR has about 85 acceptance (U; 15 of the 85 comes from total separation of church and state at level 5).
  In the segregated US it has about 60 (U; 15 of that also comes from total separation at level 5).
- **The gate.** A pop below the target's `country_migration_restrictiveness_add` cannot migrate internationally. Border
  control gives a base 2 plus 10 a level under `law_migration_controls`. Two readings, both U:
  (a) 2 + 10 × level: 42 for the US (level 4), 52 for GBR, Canada and Australia (level 5);
  (b) (2 + 10) × level, if the institution's own modifier applies per investment level as `companies.md` and
  `institutions.md` ("Border Control ... +2 base effect per level") record: 48 for the US, 60 for GBR, Canada and
  Australia. Reading (b) breaks the run-1 explanation below. The run-1 saves can settle which is right.
  `MIN_REQUIRED_ACCEPTANCE_FOR_MIGRATION` (30) sits below either, so it never binds for these countries.
- **Random state picks and ×5 caps.** With vanilla's 0.5 random factor, 8 of GBR's 21 episodes went into the islands
  and Bermuda. With vanilla's ×5 immigration cap, one episode (BRZ to Lancashire, 1972) moved about 4.6M people within a
  year.

## The rule

| Key (`NPops`) | Vanilla 1.15.3 | CWP | Reason |
|---|---:|---:|---|
| `MIGRATION_MAX_PER_STATE_MASS_IMMIGRATION_MULT` | 5.0 | 1.5 | weekly cap of a mass-migration target state (its neighbours get 0.5 of it); episodes of millions into one region |
| `MIGRATION_MAX_PER_STATE_MASS_EMIGRATION_MULT` | 3.0 | 1.5 | the origin side, matched to the immigration side |
| `MAX_ACCEPTANCE_RATIO_MULT_MIGRATION` | 5 | 2 | at most ×2 more migration from an acceptance gap; the ×5 cap bound for multicultural GBR only under one reading (see below) |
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
  acceptance, which decays 0.25 a month. If prospective targets are scored with that delta, it is consistent with run 1 under reading (a) of the gate, but not (b):
  - the segregated US was closed to Latin Americans (60 − 30 < 42) and got no episodes before 1971;
  - multicultural GBR was open (85 − 30 ≥ 52);
  - Canada (country-wide acceptance and gate; the model has nothing specific to Quebec) was open to groups with 84 − 30 ≥ 52,
    such as franco-Canadian catholics;
  - Afro-Caribbean pops could not reach GBR (55 − 30 < 52), the reverse of real postwar Britain.
- **Attraction (V, from the define comments):** a state's pull is 2 (now 3) × average SoL, plus the vacancy term
  (capped at 30, now 15), minus the unemployment term. Market migration uses it directly. Mass migration uses it after
  the gate.
- **Volume (U, one reading of the define comments):** the weekly limit of a target state is (500 + 5 × infrastructure) × the immigration multiplier, and each
  neighbouring target state gets 0.5 of it. An origin state's limit is min(500 + 5 × infrastructure, 0.5% of
  population) × the emigration multiplier. An episode lasts 12 months, with a 48-month cooldown per culture and origin. The unemployment fraction defines
  (`MIGRATION_MAX_PER_STATE_UNEMPLOYMENT_ORIGIN_FRACTION` and `_TARGET_FRACTION`, both 0.05) adjust the limits, and
  `MIGRATION_MAX_EMIGRATION_AS_POPULATION_FRACTION` (0.005) may clamp the limit further on small target states. None of
  these is modelled above.

## Expected effect (1965 situation of run 1)

The calculation is on Forge in the audit notes (`followup/long-term-economy/migration/scratch/expected.py`, which reads
the run-1 1965.2.1 save). Results:

- **Islands: fixed in the model.** With the state random factor at 0.1, a state under 1M people (Bermuda 91 pull, the South
  Atlantic Islands 90) is never the pick over the core (Home Counties 114, Lancashire 112). In the model this holds under every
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
  around 15-25% (run 1 ended in 1980; colonies that leave by 1990 take their own cultures with them). That misses the
  ≤ 10% pass line and may cross the 15% fail line. The US gain from episodes rises only a little. **The batch decides.** If the GBR share misses, iterate on volume: the immigration multiplier 1.5 → 0.75, or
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
| US population 1990 (with lever 1) | ≤ 270M | |

Risks:
- Refugee-like flows (partition 1947, Palestine, Korea) also go through this engine path, so they get smaller. Check
  that they still happen.
- More discrimination radicals may appear in receiving states.

## Power-bloc test arm (documented, not built)

`power_bloc_allow_wider_migration_area_bool` ("Allows Migration … between members of a Power Bloc that don't share a
Market", modifiers.log) is the only channel that lets ordinary SoL-driven migration cross markets: Italians to Germany,
Mexicans to the US. Its behaviour is U. Vanilla already grants it in `principle_freedom_of_movement_3`, inside that
principle's `power_bloc_modifier` (vanilla `common/power_bloc_principles/00_power_bloc_principles.txt`, about lines
1293-1307). The mod does not replace that, so it is already live for any bloc that reaches Freedom of Movement tier 3.
The arm therefore makes Freedom of Movement reachable earlier, or is a no-op. To test it:

1. Check the run-1 saves for which blocs hold Freedom of Movement and at which tier, and whether any reach tier 3.
2. To make it reachable earlier, add `power_bloc_allow_wider_migration_area_bool = yes` to the `power_bloc_modifier`
   block (not `modifier`) of `principle_freedom_of_movement_1` or `_2`. Override through `REPLACE:` in
   `common/power_bloc_principles/zz_vanilla_power_bloc_principles.txt`. Add the loc the tooltip needs, and take a GUI
   screenshot of the principle tooltip (Jack's screenshot rule). If every relevant bloc already reaches tier 3, the arm
   changes nothing and is dropped.
3. Run it as arm 5b next to 5a in the same batch (4 runs to 1991).
4. It lands only if net flows go toward higher SoL, and no member's foreign-culture share exceeds 15% (DECISIONS D7).

## Acceptance ties and saturation (F1, F2)

Branch `econ/migration-ties` (on `econ/migration-rules`). Design and the evidence: audit notes on Forge, outside the repo,
`followup/long-term-economy/MIGRATION-UK.md` sections 3 and 6. Files: `common/scripted_effects/cwp_migration_ties_effects.txt`,
`common/scripted_triggers/cwp_migration_ties_triggers.txt`, `common/on_actions/cwp_migration_ties_on_actions.txt`.

Why: the engine's only culture-sensitive migration input is acceptance, and it knows nothing of empire, language or
neighbours. So acceptance carries them, with one generic rule (no tag, culture name or date).

Each year, for every country T (`on_yearly_pulse_country`), and every culture C that is not primary in T,
one `add_culture_acceptance_modifier` per culture, `days = 730` (renewed each year, so a lapsed tie or share fades after at most two years):

| Rule | Condition | Multiplier |
|---|---|---:|
| F1 tie | C is primary in a country O with `is_subject_of` or a former-colony/sovereign link, either way (power-bloc membership is not a tie: market unification already lets bloc members' workers move by ordinary migration); or C is primary in a country O that shares a land border with T (neighbour tie, below); or C shares a language or heritage trait with a primary culture of T (`shares_*_trait_with_any_primary_culture`) | +30 |
| F2 saturation, untied | `culture_percent_country` of C in T at least 0.03 / 0.06 | -30 / -60 |
| F2 saturation, tied | at least 0.08 | none (+30 and -30 net to 0; one modifier per culture per pass) |

Neighbour tie (added after run 9c483e0bd-b722, where Latin Americans went mostly to Italy and France: the engine has no distance term,
so nothing pointed them at the USA). Terms: a state's *homeland* is the engine's sense, a state that carries `add_homeland` for a culture
(`is_homeland_of_country_cultures = <country>`, state scope, target country: true if the state is homeland of the country's cultures;
script docs 1.15.3 `triggers.log`). A culture's *origin country* is the country where it is a primary culture (`every_primary_culture` of O); that
is this rule's own definition, separate from homelands. The rule: for T, walk T's homeland states (`every_scope_state` with
`is_homeland_of_country_cultures = scope:cwp_mig_t`), run `every_neighbouring_state` from each (state scope, the scope vanilla uses; it is documented for
country, state, state_region and strategic_region, and vanilla also uses it at country scope, `00_patagonia.txt:12,22`, so the country-scope question is moot now),
keep neighbour states with an owner other than T that T reaches by land, that are themselves a homeland of their owner's cultures
(`is_homeland_of_country_cultures = owner`, the form vanilla uses in `common/diplomatic_actions/04_trade_states.txt:151`), and tie each such owner O's primary cultures through `cwp_mig_tie_neighbour`.
Only homeland-to-homeland frontiers count: iterating T itself would walk the frontier of every state T owns, colonies and overseas parts included, and tie
French Guiana's Brazilian and Venezuelan neighbours, British Honduras's Mexicans, Goa's Indians, Algeria's Moroccans to the metropole; the neighbour-side homeland test also stops the reverse (Mexico tying English cultures through British Honduras) and the other colony-side or split pieces (Gibraltar, the South Atlantic islands are not homeland of their owner's cultures). No same-state-region test is used: it would cut real borders between split parts of one region (Austria-Hungary at Burgenland, South Africa-Eswatini, ROC-Hong Kong, Malaya-Singapore, Senegal-Gambia, British zone-Denmark and others).
Land test: `is_land_adjacent_to_state` ("shares a land border with a target state, ignoring sea crossings", `triggers.log`; vanilla uses it in `00_infamy_values.txt`)
exists only at country scope, so it is called as `scope:cwp_mig_t = { is_land_adjacent_to_state = scope:cwp_mig_ns }`: T reaches that neighbour state by land
somewhere, not necessarily from the homeland state that listed it (a homeland state facing the neighbour across a strait while a colony touches it by land would pass; not
seen in the 1946 data). `is_adjacent_to_country` was not used: it does not say land only. Strait crossings are not ties. Each neighbour owner is processed once per pass:
the check against list `cwp_mig_nb` on T (cleared each pass) sits in an `if` in the effect body, not in the `every_` limit, so it runs per candidate in order
(an engine may evaluate all limits before any effect, which would defeat a dedupe kept in the limit). Sharing a market or bloc is still not a tie.
Cost: per country, one cheap `is_homeland_of_country_cultures` test per owned state, a few neighbouring states per homeland state and an owner check on each, then for
a foreign owner not yet listed one land test and its 1-3 cultures. Roughly a few hundred cheap checks for a large country, none beyond the homeland test for an island with no foreign neighbour state. It is not a
country-by-country pair test. The tied culture still gets one modifier per pass through `cwp_mig_tied`, and at 8% or more it gets none: a tie suppresses the F2 brake for neighbour
pairs (+30 below 8%, 0 above, instead of -30/-60 for an untied culture). Whether that is right is an open design question, under redesign in
`SATURATION-BRIEF.md` (reports `econ-audit-2026-12-03/followup/long-term-economy/migration-ties/`).
Resulting pairs from the 1946 history files (a script over `common/history/states`, `add_homeland` and province adjacency from `provinces.png`; land only; the engine's own adjacency may differ at the edges): USA with Canada and Mexico;
GBR with Ireland (Ulster) only; FRA with Spain, Belgium, Italy, Switzerland, Luxembourg and the German zones; ITA with France, Switzerland and Austria; NET with Belgium and the British zone; SPA with France and Portugal;
POR with Spain; the German zones and DDR with each other (Hesse/Brunswick, Franconia/Saxony, Anhalt/Elbe, Baden/Rhineland, Rhine/Ruhr borders) and with France, Belgium, Luxembourg, Switzerland, Netherlands, Austria, Czechoslovakia, Poland.
Gone: France-Brazil, GBR-Mexico (both directions), Portugal-India, France-Morocco, GBR-USA, Spain-GBR.
Homeland data gaps (follow-up, data and not this code): these land borders do not tie because one side has no homeland state on the border: TUR-BUL and TUR-GRE (STATE_EASTERN_THRACE has only a greek homeland), ITA-YUG (Italy's Istria piece), GRE-YUG (STATE_SKOPIA is not a serb homeland), RUS-ROC/PRC (the Manchurian states).
Not shown to players (no tooltip or loc lists the ties; the modifier carries the engine's own acceptance text). The probe kit's `probe_read.py` reads the `cwp_mig_tied` list, so a border tie
shows there with no change, but the kit has no arm that tests the border rule itself (it would need a country with a land neighbour whose culture has no pops: `U`). Not run.

Former links read `cwp_former_sovereign` (set on the breakaway, holds the sovereign; owned by recognition),
`cwp_former_colony` with `cwp_metropole` (decolonization, set on the colony) and the new `cwp_mig_former_overlord`,
set in `on_country_released_as_independent` on the released country. A new variable, because setting
`cwp_former_sovereign` for every release would make the recognition journal entry read releases as breakaways.
Cultures come from a global list (`cwp_mig_cultures`, rebuilt about yearly) since "every_culture" is not a thing.

Not done: F3 (heritage regrouping) and F4. Value 30 cancels the new-community acceptance delta (U); 730 days is not
engine-confirmed for `add_culture_acceptance_modifier` (days is what vanilla's Hokkaido uses). Probe kit and readings
are outside the repo (`followup/long-term-economy/migration-ties/`); until it runs, "the gate uses these modifiers for a
culture with no pops yet" is U. Not yet checked: the acceptance tooltip in a GUI screenshot (Jack's rule).

## Source-side brake: retention pull

Case: run 07fef5454 (Dec 2026), Chile to West Germany, about 1.3M people in 1964-67 and about 1.8M by 1970, which emptied Chile's
copper mines (audit notes on Forge, outside the repo: `followup/long-term-economy/MIGRATION-CHILE.md`). It is not mass migration. Chile, Germany and
the USA share a market because the West bloc has market unification, and ordinary market migration moves people inside one market whatever the
border. None of `econ/migration-rules` (caps and random factors apply to mass migration only) nor F1/F2 (acceptance, not push) touches it.
Vanilla weighs the source's own labour needs only through the state's pull: vacancies (capped) and unemployment. A fully employed state with a
living-standard gap and nothing vacant has no brake.

Rule: in the yearly pass, every state of country T compares its population with the value stored at the last pass
(`cwp_mig_pop_prev`, set each pass). Net loss (births included) of at least 2% / 4% / 6% gives the timed modifier `cwp_mig_retention_1/2/3`
(400 days, replaced each pass): `state_migration_pull_add` +10 / +20 / +30. The bonus narrows the pull gap migrants follow and ends once the loss ends.
It also makes the state a bit more attractive to arrivals, which is wanted for a state short of people. Files: `cwp_mig_retention_state` in
`cwp_migration_ties_effects.txt`, `cwp_mig_loss_share` in `common/script_values/cwp_migration_ties_values.txt`, modifiers and loc as named above.

Hooks considered. `state_migration_quota_mult` caps people leaving or arriving (both directions, so it would also close a short-handed state
to newcomers). `country_migration_restrictiveness_add` is the target's gate, not the source's. `state_peasants_*_migration_disallowed_bool` are per pop type.
No trigger exposes weekly emigration, so the net loss of population is the signal.

Not engine-confirmed (U): the scale of `state_migration_pull_add` against the 3 x SoL term (the +10/+20/+30 steps assume the same scale as
the SoL points), that a timed state modifier is read by market migration, and that the first year of an exodus still passes (one-year lag).
Test: probe a run to 1970 and compare Chile's loss with run 07fef5454 (1.3M Chileans in North Rhine by 1966.9, Chile 7.04M in 1963 to 4.96M in 1970).
Not checked in a GUI screenshot (Jack's rule), no game run.

## Open

- The gate pattern (multicultural open, segregation closed) is set by the citizenship laws' acceptance weights. Plan B
  §5.2.3 proposes a flat multicultural bonus and border control at 8 a level. Revisit only on batch evidence.
- `pm_trade_center` carries +25% migration pull (`economy.md`), which scales with the new SoL term.
- Branch `econ/population-curve` also adds an `NPops` block to `cwp_defines.txt` (population growth keys). When both land, keep one `NPops` block holding both key sets (no key overlaps). Vanilla itself ships two `NPops` blocks in `00_defines.txt` (lines 1425 and 1799), so the engine merges repeated blocks, but one block is the safe form.
