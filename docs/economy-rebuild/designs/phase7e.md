# Phase 7e design: the Farm Organisation PMG and land-reform transition shocks

How this was chosen: three `Plan` agents drafted independently from one brief (2026-11-26); a judge that wrote none of
them scored them and picked `plan_1.md` (the plan below), with amendments. **The judge's amendments win over the plan text
where they disagree.** The main session's build notes, where it departs from both, are in PROGRESS.md.

## Judge report (2026-11-26)

Judge report for phase 7e (Farm Organisation PMG and transition shocks). I edited nothing in the repo. My scratch script that recomputes the employment check is at (scratchpad) It parses the live PM, PMG and building files and respects `unlocking_production_methods`.

### Baseline facts behind the arithmetic
I checked these against `gen_agri.py` (LADDER l.39-45, MECH l.147-180, INTERMODAL_CUT l.181, JOB_FLOOR l.182) and the live files:
- **Farm minima today:**
  - Dryland: 100 laborers / 64 farmers. The worst case is GM plus Precision plus a 560 transport cut. `pm_hauling_trucks_agro` also cuts 560 (02_agro.txt:342), not only containers (:361).
  - Rice: 1,124 / 400. Millet: 699 / 300.
  - The minimum farmer count on any cultivation step is 300 (rice 400). No Water or Secondary PM cuts jobs.
- **Pre-existing failures:**
  - Ranch: −440 laborers (hormone treatment, electric fencing, rail cars).
  - All 7 plantations: 0 laborers (specialized harvesting plus cold chain).
  - Neither PM is used in 1946 history (grep: 0).
  - `employment_check()` (gen_agri.py:583) loops only over `CROPS` farms and does not filter on `unlocking_production_methods`.
- **The floor applies to every pop type in the combination,** not only laborers and farmers (`for p, a in tot.items()`, with JOB_FLOOR 50).

### Checking each plan's arithmetic
- **plan_1.md (small-farm twins, cut moved to farmers, k = 0.7 / 0.9 / 0.8):**
  - Dryland: 2,200 − 1,500 − 560 = **140 laborers**; farmers 300 + 1,500 − 0.7 × 1,776 = **557**. Correct.
  - Millet: 140 / 1,047.
  - Rice: laborers 870 is correct, but farmers are **779**, not the stated 1,028. 1,028 is what k = 0.7 gives; k = 0.9 gives 400 + 1,500 − 1,121. It still passes.
  - Standard ladder: 100 / 64 is unchanged. Added pop types: aristocrats 50, engineers 100, bureaucrats 100, all at or above 50.
  - Passes, provided the check filters on unlock dependencies (the plan says so).
- **plan_2.md (farmer-worked variants at 0.8, conversion of 1,550 or 1,200):**
  - Dryland: laborers 90; Smallholdings / Coops / Collective farmers 300 + 1,550 − 1,421 = 429.
  - Tenant: farmers 300 + 1,200 − 1,421 = **79**, a thin margin over the floor; laborers 440.
  - Rice 820 / 953; millet 90 / 1,097. Management types are at least 50.
  - Passes. The claim that "1,550 is the largest the floors allow" is slightly off: the laborer floor allows 1,590.
- **plan_3.md (additive layers only):**
  - Laborer and farmer minima trivially hold. But the new pop types fall **below 50 and fail the existing check:**
    - farms: Estates aristocrats 30, Tenant aristocrats 20, Agribusiness capitalists 10 / engineers 30 / clerks 20, Collective bureaucrats 40, Cooperatives clerks 20;
    - ranch: Tenant aristocrats 40, Agribusiness capitalists 20 and clerks 40;
    - plantations: Agribusiness capitalists 30.
  - Its acceptance line "per-building minima ≥ 50" would assert-fail.
  - It also drops FP 35.1's job mixes ("Smallholdings: farmers only"; Tenant = aristocrats plus farmers) and adds about 2.65M jobs in 1946.
- **Retunes for plantations and the ranch:** all three plans' versions pass. Ranch rail cars at −900 / −700 / −720 leave 100 / 300 / 280 laborers. Plantation cold chain at −3,900 / −3,000 / −3,000 leaves 100 / 1,000 / 1,000.

### Scores (1-5)

| Criterion | plan_1 | plan_2 | plan_3 |
|---|---|---|---|
| 1 Fidelity to FP 35 / spec | 4 | 4 | 2 |
| 2 Buildability, engine names | 4 | 3.5 | 2.5 |
| 3 Database keys and history facts | 4 | 3.5 | 4.5 |
| 4 Generators and chain discipline | 4 | 4 | 4.5 |
| 5 Design rules | 4 | 4 | 3.5 |
| 6 AI, risk, performance | 4 | 3.5 | 3.5 |
| 7 Hooks, [VERIFY] and fallbacks | 4.5 | 4 | 4 |
| **Total** | **28.5** | **26.5** | **24.5** |

**Winner: plan_1.md.** It solves the central problem with the widest margins: 140 laborers and 557 farmers dryland, against plan_2's 90 / 79 on Tenant Farms. It keeps FP's mechanization grading:
- Agribusiness and Collective Farms are on the full ladder, so collectives "mechanise well". plan_2 puts collectives on the weak family.
- Farmer-run forms use crop-specific k factors.

It aims the shock modifiers most precisely: the five crop groups, `bg_plantations` and `bg_livestock_ranches`. `bg_logging` is a child of `bg_agriculture` here (common/building_groups/00_building_groups.txt:309-310), so plan_3's `bg_agriculture` shock would hit logging and subsistence. plan_2's `bg_ranching` also catches `bg_subsistence_ranching` (:85-86). plan_1 also keeps the twins visible, while plan_2's `is_hidden_when_unavailable` on both families would also hide tiers whose technology is not yet researched. And plan_1 gives the most complete fallbacks for engine-reset risk.

plan_2 is a close second. plan_3 has the best checking ideas but the wrong job model.

### Amendments to plan_1.md
1. **Setup guard (error).** Without a global guard, plan_1's handler would shock countries whose history activates two land laws in a row:
   - The first `on_law_activated` stores the package law. A history override (AOZ, BOZ, FOZ to commercialized; DAI, IDS, PHI to tenant) then fires a shock at 1946.1.1.
   - Evidence that the on_action fires during history: `cwp_crown_on_actions.txt:85` guards with `game_date > 1946.1.2`.
   - Fix: adopt plan_2's and plan_3's date-free guard. Set the global variable `cwp_agri_org_ready` in `on_game_started` after storing every country's code, and have the handler only store, never shock, while the global is absent.
2. **Latifundias have no `on_enact` block.** `00_land_reform.txt` has `on_enact` at :30, 102, 168, 333, 414, 491 and 562 only, none for latifundias (:219) or expanded latifundias (:267). The two hooks must add `on_enact = { ... }  # cwp_agri hook` blocks; the "9 lines" count stands.
3. **Tenant Farms gets aristocrats +50** (from plan_2): FP's Tenant mix is aristocrats plus farmers. The floor still holds.
4. **Agribusiness gets capitalists +50** beside engineers +100 (from plan_2; FP: "Capitalists + Engineers").
5. **Guard against variant matching** (from plan_2 / plan_3). Add `disallowing_laws = { law_latifundias law_expanded_latifundias }` on Tenant Farms. Both laws carry `parent = law_tenant_farmers` (:221, :269).
6. **Law-coverage check under both readings of variant matching** (plan_3's check, folded into plan_1's assertion):
   - Cover the 9 land laws × Cooperative Ownership on/off.
   - Assert at least one valid PM per class under both exact and variant matching.
   - Print where two are valid. Under plan_1 that is PP + CO, where both Smallholdings and Cooperatives are valid: keep that as a deliberate player choice, or add `disallowing_laws = { law_cooperative_ownership }` on Smallholdings (plan_2 / plan_3) if the user wants a strict 1:1 [default: keep the choice, V18-compatible].
7. **Rice arithmetic fix.** Rice small-farm farmers are 779 (k = 0.9), not 1,028. Rice laborers 870 is right.
8. **The employment check must cover all 13 buildings and follow unlock dependencies.**
   - Read `cwp_agri_org.txt` and the plantation files.
   - Drop combinations where a PM with `unlocking_production_methods` has none of its listed PMs present.
   - Keep the floor for every pop type; this is what catches plan_3-type layers.
   - My script implements the filter.
9. **Interface for 7c, 7d and 7g** (plan_3): add six country scripted triggers, `cwp_agri_org_{estates,tenant,smallholdings,agribusiness,collective,cooperatives}_law`, mirroring the PM law lists, beside the `cwp_agri_land_regime` variable.
10. **Owner without a country file** (EWE, 2 plantation entries; plan_3): skip and print the entry instead of forcing Tenant Farms, so the engine picks the valid PM under its default laws.
11. **Overstated "confirmed".** plan_1 says `is_decaying` with a `multiplier` was confirmed in Launches 15. PROGRESS.md:323 still lists "how `is_decaying` combines with `multiplier`" as unchecked. Keep it [VERIFY] with plan_2's fallback (a yearly step-down re-application).
12. **Optional, for merge conflicts:** put the 7e tables and builders in a `tools/gen_agri_org.py` module called from `gen_agri.py` (plan_3). gen_agri stays the only writer of `cwp_agri_parameters.txt`, `cwp_agri_on_actions.txt` and the loc, and 7c / 7d / 7e collide less in `gen_agri.py`.
13. **Defaults to record.**
    - Collective Farms keep laborers as workers (deviation from FP's "Bureaucrats + Farmers", required by the full-strength ladder). Record it in PROGRESS [default] with the reason.
    - Farmer workers on the full ladder would need a third, k = 1.0 farmer-cut family: farmers 300 + 1,550 − 1,776 = 74 and laborers 90 pass, at 10 more PMs. Offer that as the alternative.
14. **No popup (plan_1's choice is right).**
    - The mod keeps vanilla's enactment choices live in `events/agitators_events/land_ownership_law_events.txt` (`concise_collectivization_program` :399, `confused_collectivization_program` :472, `modifier_destruction_of_grain` :1462).
    - plan_3's post-enactment popup would duplicate them. Its option (b) is also nearly dominant: 15% over 10 years has the same integrated loss as 25% over 6 years, without the IG penalty.
    - The phase 10 deferral (tie vanilla's options to the shock size) stands.

Spot-checks that passed: all PM icons exist in vanilla `production_method_icons/` (serfdom, no_serfdom, homesteading, worker_cooperative, publicly_traded, government_run, ownership_aristocrats, privately_owned), and the mod has `state_run_cooperatives.dds`. The timed-modifier icons `modifier_gear_*`, `modifier_fist_*` and `modifier_fire_*` exist. These names exist in the guide reference with the scopes plan_1 uses: `on_law_activated` (root = law, owner = country; vanilla/on_action_scopes.md:694), `on_half_yearly_pulse_country`, `activate_production_method` (country, state), `is_production_method_active` (state), `has_active_production_method` (building), `has_modifier`, `has_law_or_variant`, `has_building` and `interest_group_approval_add`. `building_group_bg_{agriculture,plantations,ranching}_throughput_add` are used in common/decrees/00_decree.txt:1708-1710. `ig_rural_folk` and `ig_trade_unions` exist. The 1946 people's democracy package gives Cooperative Ownership plus Peasant Proprietorship (00_starting_law_packages.txt:172-174), but only DDR and NRK use the full package; the others use `_coalition`. plan_3 is right here; plan_2's "3 countries" is wrong.

### New launch tests (names; the main session numbers them)
- **Org PMs in 1946 history:** history-set Farm Organisation PMs and small-farm twins survive the law application at start (Kansas: Agribusiness; Mexico: Tenant; Poland: Smallholdings; Russia: Collective; Ethiopia: Estates). Also check that the order of PMs inside `activate_production_methods` does not matter.
- **No shock at game start:** no `cwp_agri_transition_*` modifier on 1946.1.2, including AOZ, BOZ, FOZ, DAI, IDS and PHI.
- **Mechanization step kept after a law change:** after a console `activate_law`, the Org PM switches and the mechanization tier is kept as the twin of the new family. Note what the engine did on its own; this is the same question as V22.
- **Variant matching:** does Tenant Farms' `unlocking_laws` match latifundias, and does Cooperatives' unlocking-plus-disallowing work as an AND?
- **Shock modifier display:** the mod-defined `building_group_bg_<crop>_farms_throughput_add` and `bg_livestock_ranches` types show and apply, and `is_decaying` with `multiplier` fades.
- **Preview tooltip:** the `on_enact` preview reads the old law in the enactment tooltip.
- **Redistribution second stage:** it appears after the first stage ends.
- **Farm vacancies:** whether 1946 untyped history pops fill the converted farmer jobs (from plan_2; India, Brazil).

### Questions for the user
1. The 1946 strata shift: about 2.0M farm jobs move from laborers to farmers under Tenant Farms, Smallholdings and Cooperatives, mostly in about 80 tenant-law countries. This changes IG strength and phase 6's rural-state set. [default: yes, FP's job mix] It is tunable, but it changes the politics baseline of most of the world.
2. Should a PP + Cooperative Ownership country have the choice of both Smallholdings and Cooperatives, or exactly one? [default: choice]
3. Collective Farms workers as laborers, or a third farmer-cut mechanization family? [default: laborers]
4. Out of scope, found by plan_3 and confirmed: `pmg_serfdom_building_subsistence_farm` (12_subsistence.txt:16-21) has no valid PM under serfdom, manorialism or peasant proprietorship. `pm_serfdom_no` allows only tenant, commercialized and collectivized; `pm_homesteading_building_subsistence` only homesteading. Fix it in 7e or leave it to a later phase? [default: note in PROGRESS, fix in phase 12]

Everything else, including the plantation and ranch PMG with add-only effects and the two retunes, can stay [default] as plan_1 lists them.

### Claims I could not confirm
- **Engine behavior:**
  - whether the engine switches an invalidated PM by itself on a law change, and whether it does so before `on_law_activated` runs (all plans' V24-type risk);
  - whether PM `unlocking_laws` matches law variants;
  - whether `on_law_activated` actually fires during history setup (only inferred from the crown guard);
  - whether parent building-group modifiers reach child groups (urbanization inheritance is confirmed, PROGRESS.md:362, but not throughput);
  - whether `is_decaying` and `multiplier` combine as expected.
- **1946 counts:** plan_1's and plan_3's entry counts (farms 333, plantations 678, ranches 304; the law counts 79 / 30 / 14 / 11 / 4) agree with each other, but I did not recompute them.
- **Pop strata:** I could not tell from `common/pop_types` which strata laborers and farmers belong to, so plan_1's "collective workers stay lower strata" rationale is unverified.
- **plan_3's other claims:** whether `trigger_event`'s delay accepts a script value (the reference shows `days = Y` only), and that "household plots" is the established term (it is not checked against a source).

## The chosen plan

## Phase 7e plan: the Farm Organization PMG and land-reform transition shocks (Module A, part e)

Read-only planning. No file was changed. Paths are relative to the mod root `` unless written in full.

### 1. Summary

7e adds a sixth farm production method group, **Farm Organization** (`pmg_farm_org`). It sits after Mechanization, as 7a and 7b left the slot. It has six PMs locked by the existing `lawgroup_land_reform` laws through `unlocking_laws` / `disallowing_laws`. This is a law lock, which V18 allows, and the pattern already exists in `common/production_methods/12_subsistence.txt` (`pm_serfdom_no` and `pm_homesteading_building_subsistence`).

The PMs:
- Estates, under `law_serfdom`, `law_manorialism`, `law_latifundias` and `law_expanded_latifundias`;
- Tenant Farms, under `law_tenant_farmers`;
- Smallholdings, under `law_peasant_proprietorship` and `law_homesteading`;
- Cooperatives, under the Smallholdings laws plus `law_cooperative_ownership`;
- Agribusiness, under `law_commercialized_agriculture`;
- Collective Farms, under `law_collectivized_agriculture`.

**The employment problem 7a flagged is solved with a second, "small-farm" mechanization ladder.** The farmer-run organizations (Tenant Farms, Smallholdings, Cooperatives) move 1,500 laborer jobs to farmers. They can only use small-farm twins of the 10 mechanization PMs: same technology, inputs and grain scaled by 0.7 / 0.9 / 0.8 (dryland / paddy / millet), and cuts taken from farmers instead of laborers. The large-field organizations (Estates, Agribusiness, Collective Farms) keep 7a's ladder, which cuts laborers. The split is enforced with `unlocking_production_methods`. Every pop type then stays at 50 jobs or more in every valid combination.

**Plantations and ranches get the group too, with their own PM keys.** Their PMs only add jobs and throughput; they move no laborers to farmers, because those buildings have no spare laborer jobs. Two existing negative-laborer combinations are fixed along the way: ranches reach −440 today and plantations 0.

**Transition shocks (FP 35.2)** come from law changes only, never from a date:
- A chained `on_law_activated` compares a stored country variable (the previous land system) with the new law. It then applies one of the spec's four named country modifiers, `cwp_agri_transition_{collectivisation,decollectivisation,redistribution,commercialisation}`, plus a second stage for redistribution. Each is a decaying building-group throughput modifier, sized by script values.
- The cost is visible before enactment through custom tooltips in each land law's `on_enact`, and afterwards as a named modifier showing its time left.

**1946.** A new chain step `agri_org` after `agri_water` gives every farm, plantation and ranch entry the organization PM valid under its owner's 1946 law. On farmer-run farms it also remaps the mechanization PM to its small-farm twin. No entries and no ownership entries are added. 7e creates no new law, journal entry or popup event; vanilla's enactment events already offer the choices during enactment.

### 2. Object list

#### Goods, buildings, building groups, technologies
- **No new goods, buildings or building groups.** [FP 25.3]
- **Technologies:** none new. The small-farm twins reuse the mechanization techs of 7a: `agricultural_mechanization`, `no_tillage_agriculture`, `genetically_modified_crops`, `programmable_industrial_robots`, and none for animal traction.

#### PMGs (new file `common/production_method_groups/cwp_agri_org.txt`, generated)

| Key | On | Position in the building's list |
|---|---|---|
| `pmg_farm_org` | the five grain farms | Cultivation, Water, Mechanization, **Farm Organization**, Secondary, Transportation (user decision: six PMGs) [FP 28.1, user] |
| `pmg_plantation_org` | the 7 plantations (`04_plantations.txt`: banana, coffee, cotton, sugar, tea, tobacco, vineyard) | after `pmg_harvesting_process_plantation` [default] |
| `pmg_ranch_org` | `building_livestock_ranch` | after `pmg_fencing_livestock_ranch`, before packaging [default] |

The keys are neutral (`org`), so British and American spelling never mix in them. Display name: "Farm Organization" (American spelling, `loc-style.md`).

#### Farm Organization PMs (new file `common/production_methods/cwp_agri_org.txt`, generated)

Job changes are per level and add to the Cultivation base (dryland 2,700 laborers / 300 farmers at Traditional, down to 2,200 / 300 at GM; rice ×4/3). The throughput goes in `unscaled { building_throughput_add }`, which the mod already uses this way in `01_industry.txt`. Law locks are [FP 35.1]; numbers are [default] unless marked.

| Key | Name | Locks | Jobs | Throughput | Mechanization ladder | Icon (vanilla `production_method_icons/`) |
|---|---|---|---|---|---|---|
| `pm_farm_org_estates` | Estates | `unlocking_laws = { law_serfdom law_manorialism law_latifundias law_expanded_latifundias }` | laborers +300, aristocrats +50 | −10% ("low productivity" [FP]) | standard | `serfdom.dds` |
| `pm_farm_org_tenant_farms` | Tenant Farms | `unlocking_laws = { law_tenant_farmers }` | laborers −1,500, farmers +1,500 | 0 | small-farm | `no_serfdom.dds` |
| `pm_farm_org_smallholdings` | Smallholdings | `unlocking_laws = { law_peasant_proprietorship law_homesteading }` | laborers −1,500, farmers +1,500 | 0 | small-farm (the weakest machinery benefit [FP]) | `homesteading.dds` |
| `pm_farm_org_cooperatives` | Cooperatives | `unlocking_laws = { law_cooperative_ownership }` plus `disallowing_laws` = the 7 land laws other than peasant proprietorship and homesteading | laborers −1,500, farmers +1,500 | +5% (machinery pooling; between Smallholdings and Agribusiness [FP]) | small-farm | `worker_cooperative.dds` |
| `pm_farm_org_agribusiness` | Agribusiness | `unlocking_laws = { law_commercialized_agriculture }` | engineers +100 | 0 | standard (the strongest benefit: full cuts on a laborer-heavy farm [FP]) | `publicly_traded.dds` |
| `pm_farm_org_collective_farms` | Collective Farms | `unlocking_laws = { law_collectivized_agriculture }` | bureaucrats +100 | −10% [FP] | standard ("mechanise well" [FP]) | mod `state_run_cooperatives.dds`, else `government_run.dds` |

Notes on this table:
- **Ownership** is not touched (FP 35.1: "Ownership in the engine still follows who builds the levels"). Vanilla's law institution modifiers already move it: `building_group_*_allowed_collectivization_add` and `country_financial_districts_buy_farms_likelihood` in `common/laws/00_land_reform.txt`. So nothing is duplicated.
- **Deviations from the FP job mix** [default]:
  - Agribusiness gets no flat laborer cut. 7a's minimum is 100 laborers (GM + Precision + intermodal), so any cut breaks the floor. "Most labour released" comes from the standard ladder instead.
  - Collective farm workers stay laborers. They are lower strata, and that keeps the standard ladder valid.
  - Peasants are not used: they are subsistence-only.
  - New pop types get at least 50 jobs a level, because the check's floor applies to every pop type present.
- **Peasant Proprietorship with Cooperative Ownership** makes both Smallholdings and Cooperatives valid. The player chooses; the engine's AI will pick Cooperatives, since its throughput is higher [default].

#### Small-farm mechanization twins (in `cwp_agri_org.txt`, generated)

Ten new PMs, one per 7a mechanization PM, keyed `<7a key>_small_farm`:
- dryland: `pm_early_mechanized_harvesting_small_farm`, `pm_high_powered_self_propelled_machinery_small_farm`, `pm_integrated_electronic_systems_small_farm`, `pm_precision_farming_machinery_small_farm`;
- paddy: `pm_power_tillers_and_transplanters_small_farm`, `pm_paddy_combine_harvesters_small_farm`, `pm_precision_paddy_farming_small_farm`;
- millet: `pm_animal_traction_and_tools_small_farm`, `pm_small_tractors_small_farm`, `pm_precision_millet_farming_small_farm`.

Each twin keeps the original's technology and icon. Inputs, grain added and pollution are multiplied by factor k, rounded to 0.5; the job cut is k × (laborer cut + farmer cut), all taken from farmers. k is 0.7 for dryland, 0.9 for paddy (FP 28.5: small machines for paddy) and 0.8 for millet [default]. Each twin has `unlocking_production_methods = { pm_farm_org_tenant_farms pm_farm_org_smallholdings pm_farm_org_cooperatives }`. Name: "<7a name> (Small Farms)", a plain description. They are added to `pmg_agricultural_mechanization`, `pmg_paddy_mechanization` and `pmg_millet_mechanization` in `common/production_method_groups/02_agro.txt` (generated). [Since 2026-11-26 each twin has its own short name, e.g. "Smallholder Combines": `gen_agri_org.TWIN_NAMES`.]

The 10 existing 7a PMs get `unlocking_production_methods = { pm_farm_org_estates pm_farm_org_agribusiness pm_farm_org_collective_farms }`. `pm_manual_harvesting` stays open to every organization. Inputs scale with the twin, so mechanization stays as profitable per unit and the engine's AI still mechanizes small farms, only less.

Employment check with these numbers:
- dryland small-farm GM + Precision twin + intermodal: laborers 2,200 − 1,500 − 560 = **140**, farmers 1,800 − 1,243 = **557**;
- rice: laborers 870, farmers 1,028;
- standard ladder: unchanged (laborers 100, farmers 64).

#### Plantation and ranch organization PMs (generated, same file)

These are `pm_plantation_org_<x>` and `pm_ranch_org_<x>` for the same six x, with the same names, locks and icons. Their effects only add:
- Estates: aristocrats +50, −10%;
- Tenant Farms: 0;
- Smallholdings: 0;
- Cooperatives: +5%;
- Agribusiness: engineers +100;
- Collective Farms: bureaucrats +100, −10%.

They are [default]: FP 35.1 names farms, plantations and ranches, but gives no plantation numbers. Their descriptions say plainly that the work stays as it is and only management and productivity change.

#### Fixes to existing PMs, needed for the extended employment check [default; see Q3]
- `pm_refrigerated_rail_cars_building_livestock_ranch`: laborers −1,440 → −900. Today Hormone Treatment 1,800 − Electric Fencing 800 − rail cars 1,440 = **−440 laborers**.
- `pm_cold_chain_logistics_plantation`: −4,000 → −3,900. Today Specialized Harvesting −4,000 plus cold chain −4,000 leaves **0** laborers.
- Both are late-game PMs; check 1946 use in the step printout.

#### Modifier types (shared file, `# cwp_agri hook`)
- In `common/modifier_type_definitions/cwp_building_modifier_types.txt`: `REPLACE_OR_CREATE:building_group_bg_{rye,wheat,rice,maize,millet}_farms_throughput_add` and `building_group_bg_livestock_ranches_throughput_add`. Percent display, copied from the `bg_tourism` block.
- `building_group_bg_plantations_throughput_add` is vanilla-defined. `bg_plantations` has only plantation children here.
- **This is the named interface for 7f.** 7a planned for 7f to define these types; 7e defines them first and 7f reuses them.
- Why not `bg_agriculture`: in this mod it is also the parent of `bg_logging`, `bg_subsistence_agriculture` and `bg_ranching` (`common/building_groups/00_building_groups.txt`), so a `bg_agriculture` shock would hit logging.

#### Static modifiers (new file `common/static_modifiers/cwp_agri_org_modifiers.txt`, generated) [spec 5.6]

Each holds a unit of ±0.01 on the 7 group throughput types (five crop groups, plantations, livestock ranches) and is applied with `multiplier` and `is_decaying = yes`. The pattern is in vanilla `modifier_destruction_of_grain` and the mod's `cwp_econ_rural_effects.txt`.

| Modifier | Name (American) | Unit |
|---|---|---|
| `cwp_agri_transition_collectivisation` | Farm Collectivization | −0.01 |
| `cwp_agri_transition_decollectivisation` | Farm Decollectivization | +0.01 |
| `cwp_agri_transition_redistribution` | Land Redistribution | −0.01 |
| `cwp_agri_transition_redistribution_gains` (new key, [default]) | Land Redistribution: Second Stage | +0.01 |
| `cwp_agri_transition_commercialisation` | Farm Consolidation | −0.01 |

Icons are the vanilla timed-modifier icons (`modifier_fist_negative`, `modifier_gear_positive`). Descriptions name the cause, the size for each previous law, and the fading.

#### Transition matrix

Land systems compared: 1 Estates, 2 Tenant, 3 Smallholdings (peasant proprietorship or homesteading; Cooperatives are an economic-law choice inside 3), 4 Agribusiness, 5 Collective.

| Change | Modifier, multiplier, years | Source |
|---|---|---|
| any → 5 | collectivisation: from 3 → 25, from 2 → 15, from 1 → 10, from 4 → 15; 6 years | FP; the "from 4" value is [default] |
| 5 → 3 | decollectivisation 10, 5 years | FP |
| 1 or 2 → 3 | redistribution 5 for 2 years, then gains 5 for 5 years | FP |
| any → 4 | commercialisation 5, 2 years | FP |
| others (5 → 1 or 2; 3 or 4 → 1 or 2; 4 → 3; 1 ↔ 2) | none | [default], stated in the law tooltip |

A new change removes the running transition modifiers and any pending second stage before the new one is added [default]. That keeps the shock legible and stops stacking.

#### Script values
- `common/script_values/cwp_agri_parameters.txt`, through `gen_agri.py` PARAMS:
  - `cwp_agri_param_shock_coll_from_smallholdings` 25, `_from_tenant` 15, `_from_estates` 10, `_from_agribusiness` 15;
  - `cwp_agri_param_shock_coll_years` 6;
  - `cwp_agri_param_shock_decoll` 10 and `_years` 5;
  - `cwp_agri_param_shock_redist` 5 and `_years` 2;
  - `cwp_agri_param_shock_redist_gains` 5 and `_years` 5;
  - `cwp_agri_param_shock_comm` 5 and `_years` 2.
- New `common/script_values/cwp_agri_org_values.txt`:
  - `cwp_agri_land_regime_now` (country): 1 to 5 from `has_law`. Exact `has_law`, because latifundias is a variant of tenant farmers and homesteading of peasant proprietorship. Homesteading is matched with `has_law_or_variant` on peasant proprietorship.
  - `cwp_agri_shock_coll_size`: the parameter chosen by `var:cwp_agri_land_regime`.
- `years = <script value>` and a `multiplier` script value are already used in `cwp_econ_rural_effects.txt` and were confirmed in game (Launches 15).

#### Variables
- Country `cwp_agri_land_regime` (1 to 5): the previous land system.
- Country `cwp_agri_redistribution_pending`: the second stage is due.

#### Scripted effects (new file `common/scripted_effects/cwp_agri_org_effects.txt`, generated)
- **`cwp_agri_land_law_changed`** (country). With no variable it sets one and applies no shock; this covers game start and countries released or created later. When the code has changed, it removes the transition modifiers and `cwp_agri_redistribution_pending`, adds the modifier from the matrix (setting the pending flag for redistribution), runs `cwp_agri_org_apply`, and stores the new code.
- **`cwp_agri_org_apply`** (country). For `every_scope_state` and each farm, plantation and ranch type, where `has_building = <type>` (used in the mod since 7b):
  - it `activate_production_method`s the valid organization PM (Cooperatives under Cooperative Ownership with land system 3, else the mapping);
  - on farms, for each standard/twin pair where `is_production_method_active = { building_type production_method = <old one> }`, it activates the twin of the new family.
  - It runs once per change, at about 5 farm types × 5 checks per state.
  - Its purpose: after a reform, farms keep their mechanization step instead of falling to whatever the engine picks (V24).
- **`cwp_agri_redistribution_second_stage`** (country, half-yearly). If `cwp_agri_redistribution_pending` is set and `cwp_agri_transition_redistribution` has run out, it adds the gains modifier and clears the flag. No date decides anything: the second stage follows the law change.
- **`cwp_agri_transition_preview = { TO = <1..5> }`**: custom tooltips only, which show the shock the change will cause from the current law (has_law in `on_enact` still reads the old law, as vanilla's IG-shift tooltips in the same file do).

#### Scripted triggers (in the generated `common/scripted_triggers/cwp_agri_triggers.txt`)
- `cwp_agri_is_land_law`: law scope, `OR` of `type = law_type:<the 9 keys>` (vanilla `on_law_activated` uses `type = law_type:x`).

#### On_actions (new file `common/on_actions/cwp_agri_org_on_actions.txt`, generated)
Chained the way `cwp_crown_on_actions.txt` does:
- `on_law_activated = { on_actions = { cwp_agri_on_land_law_activated } }`. Its trigger is `cwp_agri_is_land_law = yes` and its effect `owner = { cwp_agri_land_law_changed = yes }`. Root is the law and owner the country (`reference/vanilla/on_action_scopes.md`). It fires for every activation, including imposed laws and regime change.
- `on_game_started`: `every_country = { set_variable = { name = cwp_agri_land_regime value = cwp_agri_land_regime_now } }`.
- `on_half_yearly_pulse_country`: `cwp_agri_redistribution_second_stage`.

#### Laws (shared file `common/laws/00_land_reform.txt`, 9 hook lines)
Each of the 9 land laws' `on_enact` gets `cwp_agri_transition_preview = { TO = n }  # cwp_agri hook`. Stances, modifiers and AI weights are not changed (phase 10).

#### Debug
`cwp_agri_debug.2` (hidden, orphan, console) writes one line per country to the log: `CWP_AGRI_ORG;TAG;law=n;estates=a;tenant=b;...;small_farm_mech=c;std_mech=d`. The counts come from `every_scope_building` with `has_active_production_method`, for V25. It goes in the generated `events/cwp_agri_debug_events.txt` and `cwp_agri_debug_values.txt`.

#### Localization (generated `localization/english/cwp/economy/cwp_agri_l_english.yml`)
- 3 PMG names;
- 18 organization PMs and 10 twins, each with name and `_desc`;
- 5 modifiers with name and `_desc`;
- about 10 preview tooltip keys;
- the 6 new modifier types.

Text is plain and in American spelling, with established terms only: estates, tenant farming, smallholdings, cooperatives, agribusiness, collective farms, collectivization, land redistribution. It names no real reforms, so there are no unchecked facts.

#### Not created
No game rules, decisions, journal entries, popup events or buttons.

### 3. Changes to existing objects and the 1946 history

#### Database (all through `gen_agri.py`)
- `common/buildings/02_agro.txt`: the farm and ranch PMG lists.
- The plantation building writer of 7b: `pmg_plantation_org`.
- `common/production_method_groups/02_agro.txt`: twins in the three mechanization groups.
- `common/production_methods/02_agro.txt`: `unlocking_production_methods` on the 10 standard mechanization PMs; the ranch rail cars fix.
- `common/production_methods/04_plantations.txt`: the cold chain fix.

#### 1946 laws (read from the pristine commit, as `conv_agri.techs_by_tag` reads techs)
- The 24 used packages in `common/scripted_effects/00_starting_law_packages.txt`, overridden by later `activate_law` lines in `common/history/countries`.
- Count on the current tree: serfdom 14 (all Islamic absolute monarchies, e.g. ETH, YEM, NEP), tenant farmers 79, commercialized 30 (including USA, GBR, FRA and the three occupation zones), peasant proprietorship 11 (POL, HUN, PRC, ...), collectivized 4 (RUS, YUG, ALB, MGL). Total 138.

#### Chain step 8: `agri_org` (new `tools/conv_agri_org.py`, after `agri_water` in `chain.py` STEPS)
- For every `create_building` of a farm, plantation or ranch in `region_state:TAG`, it **puts** the organization PM for TAG's law **first** in `activate_production_methods` (prepending is [VERIFY], see V25).
- 1946 defaults: Smallholdings even under Cooperative Ownership (no cooperatives yet in 1946) [default]. A tag with no history file falls back to Tenant Farms, and each such tag is printed.
- On farmer-run farms it replaces each standard mechanization PM with its twin.
- It adds no entries and no ownership entries.
- Printout: entries and levels by organization PM and building class, nominal jobs by pop type before and after, mechanization remaps, and farm grain before and after (asserted within ±3%), plus the same strip-and-compare check as `conv_agri`.

Expected, from a read-only count on the current tree (about 1,315 entries edited):

| Class | Entries / levels | Agribusiness | Tenant | Smallholdings | Collective | Estates | Owner without a country file |
|---|---|---|---|---|---|---|---|
| Farms | 333 / 2,346 | 123 / 841 | 168 / 1,286 | 10 / 58 | 23 / 135 | 9 / 26 | – |
| Plantations | 678 / 5,511 | 134 / 1,485 | 502 / 3,565 | 6 / 50 | 13 / 386 | 21 / 23 | 2 / 2 |
| Ranches | 304 / 1,186 | 95 / 449 | 163 / 627 | 9 / 40 | 21 / 43 | 16 / 27 | – |

- Farm jobs moving from laborers to farmers: about (1,286 + 58) × 1,500 ≈ **2.0 million** (nominal, full employment).
- Farm grain change: Estates and Collective −10% on 161 levels (about −0.7%), plus the twins' smaller early-mechanization grain on tenant and smallholding farms. Expected within −1% to −2%.

### 4. Generators, tools and order of work

1. **Start.** Merge `origin/CWP2`. If history or laws changed, move the pristine commit and rerun the chain. Record the 7e base in PROGRESS. *Check: clean tree; the chain rerun shows no diff.*
2. **Design note.** `docs/economy-rebuild/designs/phase7e.md` with this plan and, if the user wants it (rule 6 is for new systems), the judge's amendments. Add the user questions to PROGRESS. *Check: committed.*
3. **`gen_agri.py`, database.**
   - Fill `ORG_PMS` as tables per class (key, name, laws unlocked, laws disallowed, jobs, throughput, icon, ladder), plus `SMALL_FARM_K`, `ORG_ENABLED = True` and the two fixes.
   - Generate the twins in the MECH loop with `pm_from(..., unlock_pms=...)`.
   - Insert the PMGs into the building lists.
   - Write `cwp_agri_org.txt` (PMs and PMGs) and the loc.
   - **Extend `employment_check`:** include `cwp_agri_org.txt`; drop combinations that break any `unlocking_production_methods`, which needs a parser; cover plantations and ranches.
   - **New assertion:** for every law in `common/laws/00_land_reform.txt` and every class, at least one organization PM is valid without Cooperative Ownership.
   - *Check: `--dry` prints combinations and minimum per pop type; laborers ≥ 50 and farmers ≥ 50 on farms, plantations and ranches; the law assertion passes; rerunning is idempotent (a second run gives no diff).*
4. **Hand-edited hook lines.** The 6 modifier types in `cwp_building_modifier_types.txt` and the 9 `on_enact` lines in `00_land_reform.txt`, each `# cwp_agri hook`. `gen_agri` asserts they are present, as it does the dam line. *Check: `grep -c "cwp_agri hook" common/laws/00_land_reform.txt` gives 9.*
5. **`gen_agri.py`, scripted part.** PARAMS, `cwp_agri_org_values.txt`, effects, trigger, static modifiers, on_actions and debug event 2. *Check: `check_mod.py` on the touched paths gives 0 findings.*
6. **Chain step.** `tools/conv_agri_org.py` registered in `chain.py`; run with `--dry`, then for real. *Check: the printout matches section 3 within rounding; strip and compare is empty; ownership entries unchanged; pasted into the PROGRESS chain table as row 8.*
7. **Key check.** Every new `pm_`, `pmg_` and `cwp_agri_` key has text; every law, tech, icon, group and modifier type referenced exists. `check_doc_facts.py`. Update `.claude/rules/economy.md` (farm PMGs, the organization group) and PROGRESS: the `[default]` rows, shared files touched (`00_land_reform.txt`, `cwp_building_modifier_types.txt`), V24 to V27, untested in game.
8. **Independent review** of `7e-base..HEAD`, then the fixes. Then Launches 19 (section 6). Status `launched`, then `checkpoint pending`: the observer run after phase 7 covers 7a to 7g.

### 5. Hooks left for later sub-phases and phase 10; what 7e must not create

**Interfaces 7e offers**
- **7c:** stable organization PM keys for `has_active_production_method`, for example if soil drift by organization is wanted for the Virgin Lands. The country variable `cwp_agri_land_regime` (1 to 5).
- **7d:** the same variable and the Collective Farms key, if State Procurement wants to read collectives. No dependency in either direction. Note for 7d's plan: Collective −10% and State Procurement −10% stack.
- **7f:** the six crop and ranch group throughput modifier types (section 2).
- **7g:** nothing.

**Deferred to phase 10**
- AI land-law weights that account for a running shock.
- IG stances. `interest_group_ideology_agrarian.txt` has `law_collectivized_agriculture = neutral`, while FP 35.3 says Rural Folk resist collectivization.
- An alert on a land reform, and tying the choices of vanilla's enactment events (`events/agitators_events/land_ownership_law_events.txt`: concise or confused collectivization programme, the kulak `modifier_destruction_of_grain`) to the shock size through a variable such as `cwp_agri_transition_scale`, which 7e does not create.

**7e must not create**
- the Agricultural Policy law group, the Grain Reserve or food security (7d);
- soil effects (7c);
- climate or harvest conditions (7f);
- new laws, or changes to land-law modifiers or stances;
- turmoil or approval effects (vanilla's enactment events already give protests and grain destruction during enactment; adding more would duplicate them);
- ownership changes or new history entries.

**Phase 6 interaction** (`gen_econ_rural.py`)
- There is no duplication: campaigns, neglect and the `movement_land_reform` attraction are untouched.
- Moving 2 million farm jobs to farmers raises the farmer share. More states then count as rural (peasants plus farmers at least 50%), which brings both Rural Neglect and Close-Knit Community. Watch this in the observer run.

### 6. Acceptance checks

**Commands**
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --dry` should print:
  - the farm employment check, with N valid combinations and laborers ≥ 50, farmers ≥ 50 (expected minimum 100 / 64 on the standard ladder, 140 / 557 on small farms);
  - plantations and ranches ≥ 50 after the fixes;
  - "every land law unlocks an organization PM: 9 laws × 3 classes";
  - 1946 world grain within ±5% of base.
- `python docs/economy-rebuild/tools/chain.py --mod . --pristine 16f95f818`: step `agri_org` gives the counts of section 3, ownership entries unchanged, strip and compare empty.
- `grep -rn "pm_farm_org_\|pmg_farm_org" common/history/buildings | wc -l` gives about 333 lines, one per farm entry, the PM key matching the owner's law.
- `grep -rln "cwp_agri_transition\|pm_farm_org\|_small_farm" common events`: only `cwp_agri_*` files, plus the tagged hooks and the generated 02 and 04 files.
- `python ".claude/tools/check_mod.py"` on: `common/production_methods`, `common/production_method_groups`, `common/buildings`, `common/laws/00_land_reform.txt`, `common/modifier_type_definitions`, `common/static_modifiers`, `common/script_values`, `common/scripted_effects`, `common/scripted_triggers`, `common/on_actions`, `events`, `localization/english/cwp/economy`. Expected: 0 findings.

**Launches 19 (for the user, debug mode)**
1. error.log has no new lines over the 7b baseline. A line naming `farm_org`, `plantation_org`, `ranch_org`, `small_farm` or `cwp_agri_transition` comes from 7e.
2. **V25** (1946 history PMs survive). Run `event cwp_agri_debug.2` on 1946.1.2. Then look at a farm panel in each of these:
   - USA, Kansas wheat: Agribusiness with Early Mechanized Harvesting;
   - Mexico: Tenant Farms with the small-farm twin or Manual;
   - Poland: Smallholdings;
   - Russia: Collective Farms;
   - Ethiopia: Estates.
3. **V26.** No country has a `cwp_agri_transition_*` modifier on 1946.1.2. This shows whether `on_law_activated` firing at start is harmless.
4. **V27.** As Mexico, hover Peasant Proprietorship. The tooltip line should read "Land Redistribution: farm, plantation and ranch output −5% for 2 years, then +5% for 5 years".
5. **V24.** As Russia, in the console: `effect = { activate_law = law_type:law_peasant_proprietorship }`, then unpause a day. Expected:
   - "Farm Decollectivization" +10%, decaying, 5 years;
   - farms on Smallholdings, with the mechanization step kept as its twin (`cwp_agri_org_apply`).
   - Then enact collectivized again: "Farm Collectivization" −25%, and the earlier modifier is gone.
   - Write down whether the engine itself had already switched the mechanization PM.
6. As Mexico, enact Peasant Proprietorship by console and run 2.5 years. The second stage should appear at the next half-yearly pulse after the first ends.
7. Screenshots: a farm panel with six groups; the modifier tooltip.

### 7. Risks and open questions

**Questions for the user** (none blocks building; the defaults hold until answered)
- **Q1.** Tenant Farms on the small-farm ladder, and 1,500 farm laborer jobs a level becoming farmer jobs under Tenant Farms, Smallholdings and Cooperatives: about 2.0 million in 1946, in 90 countries. It moves strata, IG strength and the phase 6 rural set. [default: yes, FP's job mix]
- **Q2.** Should plantations and ranches get the group, with add-only effects? [default: yes, FP 35.1 names them]
- **Q3.** The two fixes to existing negative-laborer combinations (ranch rail cars −1,440 → −900; plantation cold chain −4,000 → −3,900). [default: fix; they are late-game PMs]

**[default] decisions**
- All job and throughput numbers; the k factors.
- The gaps in the transition matrix (from Agribusiness to Collective 15; the other changes none).
- A new change cancels the running shock.
- No 1946 cooperatives.
- Twins named "(Small Farms)" and not hidden. 9 dryland mechanization PMs are visible, which is legible but long; `is_hidden_when_unavailable` would also hide tiers whose technology is not yet researched. [Since 2026-11-26 each twin has its own short name, e.g. "Smallholder Combines": `gen_agri_org.TWIN_NAMES`.]
- The redistribution second stage is checked half-yearly.
- The shock reaches plantations and ranches.
- No new popup.

**Risks**
- **Engine resets** (V22 and V24). When an organization PM loses its law, the engine switches PMs on its own. `cwp_agri_org_apply` sets them explicitly in the same tick.
  - Fallback A: store each state's mechanization tier in `on_law_enactment_pass`, where the old law and PMs are still in place, and apply one day later through a hidden delayed event.
  - Fallback B: accept the drop to Manual. The AI re-picks; the player sees Manual.
  - A law set by script (imposed, regime change) bypasses `on_law_enactment_pass`, so fallback A misses those cases.
- **V25.** If 1946 history PMs are rejected because laws are applied after buildings, or because the twin is listed before the organization PM, call `cwp_agri_org_apply` for every country from `on_game_started`.
- **Grain.** 7a (−3.5%) and 7e (−1 to −2%) together lower 1946 grain. Watch the grain price.
- **Vanilla stacking.** The kulak enactment event (state −20%, ×2, decaying) plus collectivization (−25%) can briefly take a state's farms to −65%. Watch Soviet-bloc AI food in the observer run.
- **What the observer run should watch:** land-law changes per decade and by whom; grain output and price in countries that collectivize or redistribute; farm employment by pop type; Rural Folk strength; how many states count as rural under phase 6; whether AI tenant and smallholding farms mechanize (twins chosen) and when.

### 8. Assumptions and names not confirmed

**Confirmed**
- `on_law_activated`: root is the law, `owner` the country, fired for every activation (`reference/on_actions.md`, `reference/vanilla/on_action_scopes.md`).
- `type = law_type:x` in law scope (vanilla `00_code_on_actions.txt:3126`).
- `activate_production_method` (country or state, by building type), `is_production_method_active` (state) and `has_active_production_method` (building), in `reference/effects.md` and `triggers.md`.
- `add_modifier` with `years`, `multiplier` and `is_decaying` (mod and vanilla use).
- `building_throughput_add` in a PM's `unscaled` block (mod `01_industry.txt`).
- `building_employment_<pop>_add` for aristocrats, engineers and bureaucrats (`modifier_types_dynamic.md`).
- `unlocking_laws` / `disallowing_laws` on PMs (mod subsistence and mine PMs).
- `unlocking_production_methods` across groups (7b HYV and Irrigated).
- `has_building` (mod use since 7b).
- `building_group_bg_plantations_throughput_add` (vanilla-defined).

**[VERIFY], each with its test**
- **V24:** the engine's switching after a land-law change, and whether `activate_production_method` in `on_law_activated` holds (Launches 19 step 5; fallbacks in section 7).
- **V25:** history accepts a law-locked organization PM, and the order inside `activate_production_methods` (step 2).
- **V26:** `on_law_activated` firing during history setup is harmless (step 3).
- **V27:** a `custom_tooltip` in `on_enact` reads the old law and shows before enactment, as vanilla's IG-shift tooltips appear to (step 4). Fallback: put the costs in each land law's description text.
- Whether a PM's `unlocking_laws` also matches law variants (latifundias as a child of tenant farmers). If it does, latifundias offers both Estates and Tenant Farms, which is acceptable.
- Whether `unlocking_laws` and `disallowing_laws` combine as AND on Cooperatives (step 5 under Poland with Cooperative Ownership). Fallback: Cooperatives under peasant proprietorship alone, with the +5% kept.
- That a dynamic group throughput type for the crop groups works once given a definition in `modifier_type_definitions` (step 5: the modifier tooltip shows percentages).
- That `days`/`years` and `multiplier` take these script values (the phase 6 pattern, so low risk).

**Facts**
- The 1946 counts in section 3 come from a read-only regex pass over the current tree; the step's printout replaces them.
- No player text names real reforms, so there are no unchecked historical facts.
