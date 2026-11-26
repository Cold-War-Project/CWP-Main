# Phase 7g design: megaprojects and the extreme-megaprojects game rule

How this was chosen: three `Plan` agents drafted independently from one brief (2026-11-26); a judge that wrote none of
them scored them and picked `plan_3.md` (the plan below), with amendments. **The judge's amendments win over the plan text
where they disagree.** The main session's build notes, where it departs from both, are in PROGRESS.md.

## Judge report (2026-11-26)

## Judge report, phase 7g (megaprojects and the extreme-megaprojects game rule)

Read-only; I edited nothing. A note on `docs/economy-rebuild/tools/gen_agri_land.py`: the main session is wiring it while I read (the tree has uncommitted changes, and line numbers moved by about 13 between my reads). So I cite 7c by key name. The line numbers are from my last read (1084 lines).

### Score table (1-5)

| Criterion | plan_1.md | plan_2.md | plan_3.md |
|---|---|---|---|
| 1. Fidelity to FP 30.4 and spec | 4 | 5 | 4 |
| 2. Buildability, engine names | 3 | 3 | 4 |
| 3. Database keys | 4 | 4 | 4 |
| 4. Generators and chain discipline | 5 | 4 | 5 |
| 5. Design rules (simulation decides, choices, JE variety, terms) | 4 | 4 | 5 |
| 6. AI and performance | 4 | 4 | 4 |
| 7. Hooks, [VERIFY] items and fallbacks | 4 | 4 | 5 |
| **Total** | 28 | 28 | **31** |

**Winner: plan_3.md.** It has the smallest and most robust shared mechanism:
- One shared bar, `cwp_agri_mega_stage_bar`, mirrored from a country variable with `set_bar_progress`. This is the mod's own proven pattern (`common/journal_entries/cwp_cold_war.txt:42,50`). The other plans need 12 bars with factor blocks.
- One roll effect, three generic buttons per project, and a cheap `is_shown` (a country flag set by the yearly pass).
- Tagged generator hooks and a debug line written through gen_agri.
- The best design-rule move of the three: the Virgin Lands follow-up is a condition-list JE with competing outcomes and no timeout. The simulation decides, and it adds JE variety.
- It names 7g's interfaces to 7c and 7f most explicitly.

Its errors and over-reach are fixed below, partly from the other plans:
- plan_2.md has the right cost order, the Gibraltar reading and a real Transaqua partner.
- plan_1.md has the game-rule text pattern and the Mediterranean list method.

Where the other two plans fall short:
- **plan_1.md:** Siberian is not the most expensive project. Atlantropa sits on LOWER_ANDALUSIA. It asks for a custom-rate `lose_land`, which the API does not support. It also has three pacts and an income transfer, and 12 bars.
- **plan_2.md:** its bar reads `owner.var:` inside a country journal entry, which is the wrong scope (vanilla country bars read `var:` directly, `00_victoria_progress_bars.txt:2582`). It plans negative cap ladders, and a hydro gain of +150, which is above what the 7c ladder can apply in one call (127). River Linking is derived from 7b classes, which is extra generator logic.

### Amendments to plan_3.md

#### A. The exact 7c keys 7g must call (checked against gen_agri_land.py and the generated `common/scripted_effects/cwp_agri_land_effects.txt`)

1. **Adding land.** Call `cwp_agri_add_land` in state_region scope, with `local_var:cwp_agri_land_delta` (a whole number ≥ 1) and `local_var:cwp_agri_land_new_soil`.
   - It does **not** consume potential (`build` around line 498; the design said it would).
   - Where 7g draws on a 7c potential (Virgin Lands steppe, Great Polder coast, Jonglei wetland), 7g subtracts `cwp_agri_potential_<type>` itself, copying 7c's `take` lines in `project_effects`. Otherwise 7c's own projects would claim the same land again.
   - plan_3.md's wrapper idea ("raise the potential, then call add_land") rests on a wrong premise. Drop the raise.
   - Desert land with no potential (Great Man-Made River, Siberian, NAWAPA, Qattara) simply calls `add_land`.
2. **Restoring land.** Call `cwp_agri_restore_land_soil` / `cwp_agri_restore_land_salinity` with `local_var:cwp_agri_land_delta`.
   - The restore does **not** clamp the amount. 7g must cap the delta at `cwp_agri_land_lost_<cause>_value`, or arable land overshoots.
3. **No `climate` cause exists in 7c.** The cause loops are only `('soil','salinity','sprawl','war')`.
   - So `cwp_agri_restore_land_climate` exists only once 7f adds `climate` to those loops.
   - gen_agri_mega must check for it, and fall back to soil-only restoration with the climate line omitted. Suggest that 7f expose a `CAUSES` tuple in gen_agri_land for this.
4. **Do not call `cwp_agri_lose_land_<cause>` from 7g.**
   - It takes no amount: it computes the rate and the cap itself.
   - It skips the 5-year warning (`warn_years`, the locked spec 1 rule), which `cwp_agri_land_cause_soil` gives.
   - Express the Virgin Lands "dust-storm decade" as a soil shock: `change_variable` on `cwp_agri_soil_health`, then `cwp_agri_soil_update_band`. Add the harvest condition (amendment 12).
   - 7c's soil cause then warns, takes land at 1% a year and stops at the 0.2 cap once soil is Exhausted (band 1, soil < 20).
   - The decision's fairness text lists exactly that.
5. **Irrigation cap.** The works-cap API is `cwp_agri_apply_works_cap_gain` with `local_var:cwp_agri_works_delta` (it raises the cap only, at most 127 per call). It is **not** `cwp_agri_apply_works_cap_delta`, which all three plans use.
   - For hydro and fishing, generate `cwp_agri_mega_cap_gain_hydro` / `_fishing` by importing `gen_agri_land.cap_bits(var, building)`. No new ladder code.
   - Keep each gain ≤ 127, or call twice.
   - No negative cap changes at all. Express cuts as modifiers: `building_fishing_wharf_throughput_add` and `building_port_throughput_add` (`cwp_building_modifier_types.txt:540,907`).
6. **Shelterbelts.** `cwp_agri_finish_project_plant_shelterbelts` is a **state-scope** effect. Besides planting, it removes the state's `cwp_agri_proj_upkeep` and `cwp_agri_proj_gain`, removes the region's `cwp_agri_project_running`, sets `cwp_agri_proj_plant_shelterbelts_cd` and posts `cwp_agri_project_done`.
   - If called where a 7c project is running, it would break that project.
   - The Great Plan and the Great Green Wall call it only on `is_largest_state_in_region = yes` states whose `state_region` has neither `cwp_agri_project_running` nor `cwp_agri_shelterbelts`.
   - Optional tidy-up for the main session: split a region-scope "plant" effect out of it in 7c.
7. **Upkeep. `UPKEEP_TERMS` does not exist in the generator.**
   - `cwp_agri_country_project_upkeep` only sums the state variables `cwp_agri_proj_upkeep`.
   - Hook, tagged `# cwp_agri hook (phase 7g)`: add `UPKEEP_TERMS = []` to gen_agri_land.py and emit `add = <term>` lines into that value. gen_agri_mega appends `cwp_agri_mega_country_upkeep`.
   - Do not set `cwp_agri_proj_upkeep` on states: 7c reads it as "a project runs here".
   - 7g calls `cwp_agri_update_project_upkeep` (country scope) after every commit, stage end, overrun, suspend, resume and abandon. That effect refreshes `cwp_agri_project_upkeep` (`country_expenses_add = 1`, multiplier = the sum).
   - The expense line stays labelled "Land Projects" [default]; splitting it is phase 10.
8. **The region initializer for regions with no 1946 arable land is not in the generator** (`land_tables` skips `if not A`).
   - gen_agri_mega asserts that every TSV target region has arable land in the pristine map. The ones I checked all do: MATRUH 4, EGYPTIAN_DESERT 6, SAHARA 15, LIBYAN_DESERT 63.
   - Every runtime call is limited by `has_variable = cwp_agri_arable_1946`.
9. **Other 7c variables and values 7g reads or sets** (region scope unless marked):
   - `cwp_agri_potential_{steppe,forest,wetland,coast,desert,hill}`, `cwp_agri_type_steppe`, `cwp_agri_type_desert`;
   - `cwp_agri_soil_health`, `cwp_agri_soil_band` (1 = Exhausted), `cwp_agri_shelterbelts`, `cwp_agri_salinity_years`, `cwp_agri_salinity_trait`, `cwp_agri_land_lost_<cause>`;
   - `cwp_agri_virgin_land`, set as `set_variable = { name = cwp_agri_virgin_land years = cwp_agri_param_soil_virgin_years }`;
   - `cwp_agri_polder_land`, a count: `change_variable add = delta`;
   - values `cwp_agri_land_now`, `cwp_agri_land_1946`, `cwp_agri_soil`, `cwp_agri_land_region_no_till_levels`, `cwp_agri_land_region_farm_levels`;
   - traits `state_trait_cwp_agri_shelterbelts`, `state_trait_cwp_agri_polders`, `state_trait_cwp_agri_rising_salinity`;
   - the state modifier `cwp_agri_frontier_settlement` (Virgin Lands stage 1).
10. **7g's own trait keys use the mod prefix:** `state_trait_cwp_agri_mega_<x>`, in `common/state_traits/cwp_agri_mega_traits.txt`. All three plans omit the `state_trait_` prefix.
11. **Notifications.** `cwp_agri_add_land` already posts `cwp_agri_land_gained` to every owner in the region. Drop plan_2.md's separate "megaproject abroad changes our land" message. Keep "a very rare project has begun" for all players.

#### B. Interface 7g names for 7f (7g does not create these)

12. Three items:
    - **Dust storms:** a region effect or harvest type for dust storms (7f drafts name the type `cwp_agri_dust_storm`). Fallback: `start_harvest_condition_with_params = { type = extreme_winds }`, a type that exists in `common/harvest_condition_types/00_harvest_condition_types.txt`.
    - **Green Wall as an adaptation:** 7f's adaptation count reads the region variable `cwp_agri_mega_green_wall`, which 7g sets. There is then no load-order dependency, and 7g edits no 7f file (plan_1.md's edit to the 7f generator is dropped).
    - **Climate cause:** see amendment 3.

#### C. Fidelity and design corrections

13. **Siberian River Reversal must be the most expensive project** (FP: "the most expensive project in the game"). plan_3.md has 250M against Atlantropa's 300M, which is wrong. Take plan_2.md's order: Siberian 240-250M, Atlantropa below it.
14. **Atlantropa site.** Gibraltar is a GBR state inside STATE_UPPER_ANDALUSIA (`common/history/states/00_states.txt:2647-2668`, province xBC6ED3). Default, from plan_2.md:
    - `owns_entire_state_region = STATE_UPPER_ANDALUSIA` and `STATE_AL_RIF`;
    - nobody qualifies in 1946, which is legible;
    - LOWER_ANDALUSIA's naval exit is 3089, outside the Mediterranean.
15. **Mediterranean list** (plan_1.md and plan_3.md): naval_exit_id in {3032, 3033, 3034, 3093, 3098, 3102, 3117}.
    - That gives 51 matching lines in `map_data/state_regions`, confirmed.
    - Exclude BESSARABIA; frozen TSV adds; printed in `--dry`.
16. **Transaqua partner region: CONGO_ORIENTALE** (plan_2.md; CNG in 1946, `00_states.txt:8957`), not UBANGI_SHARI. EQA owns both CHAD and UBANGI_SHARI in 1946 (`00_states.txt:6423,8753`), so with UBANGI_SHARI as the source, FP's "Congo-basin owner's agreement" would be empty.
17. **No Jonglei pact.** FP marks agreements only for Transaqua and NAWAPA. Jonglei's downstream gain is region-wide anyway, so every owner gains and is notified. Two diplomatic actions, not three.
18. **NAWAPA.** Drop plan_3.md's separate yearly partner-opinion roll: it is a chance outside the listed odds and breaks the fairness rule. The partner-opinion event (to the partner: honor at an approval cost, or withdraw) is the project's **setback outcome**, rolled with the listed odds (plan_1.md / plan_2.md). Drop plan_1.md's income transfer.
19. **National River Linking: India only.** Drop plan_3.md's China rows: China's South-North Water Transfer is a different established project (the established-terms rule). It can come later as its own row.
20. **Great Green Wall:** drop the neighbour odds bonus (it is not in the FP, and the FP wants the project slow); keep plan_3.md's 0.1%-then-0.5% restoration. **Great Plan:** keep plan_3.md's lapse rule. To lose belts, the generator stores each stage's regions in a variable list and runs `remove_variable = cwp_agri_shelterbelts` plus `remove_state_trait = state_trait_cwp_agri_shelterbelts` on them.
21. **Great Man-Made River** [default]: a fixed decline that starts 40 years after completion. That is the FP's literal "stated up front" and the smallest build. It runs on elapsed time from the player's own act, which is allowed.
    - This replaces the yearly stock drawn by Works levels, which is deferred to phase 12 if wanted.
    - It is not a user question: one project's modifier is not the "groundwater depletion" or "tube wells" that the FP and spec rule out.
22. **Drop `create_building` for government dams** (plan_3.md). Hydro is a cap gain only; the player builds the plants. This is plan_1.md's honest-model caveat, and it removes one [VERIFY].
23. **Suspend and resume are two buttons**, shown by condition (plan_1.md / plan_2.md). A scripted button cannot rename itself, so plan_3.md's single toggle does not work.
24. **Bars.**
    - The monthly pulse runs `scope:journal_entry ?= { set_bar_progress = { name = cwp_agri_mega_stage_bar value = var:cwp_agri_mega_<key>_progress } }` (`cwp_cold_war.txt:42-50`).
    - Buttons may reset the bar through `scope:journal_entry` (vanilla `00_balkan_wars_buttons.txt:276`).
    - A decision cannot reach the JE: it sets the country variable, and the JE's `immediate` mirrors it.
    - The JE has no target; it is a country JE.
25. **Qattara.** Keep plan_3.md's method event (.13) at the stage-1 commit, with a real choice. The nuclear option is limited by `has_game_rule`, `civil_nuclear_power` and `cwp_is_nuclear_power = yes` (`common/scripted_triggers/cwp_nuclear_triggers.txt:3`). Its outrage, infamy and odds are listed in the decision text. The gate in FP's period is `bucket_wheel_excavators` (era_2), not `tunnel_boring`.
26. **Atlantropa dam failure.** "The JE fails" plus `cwp_agri_mega_dam_failure` must appear in the launch fairness list as the worst case. Its fishing penalty is a throughput modifier (amendment 5).
27. **Cut per-project twists to what the plans share:** each project's own setback event with 2-3 options, plus its FP danger. Dropped: plan_2.md's Virgin Lands settlers button, the Man-Made River allocation event, plan_1.md's River Linking two-path buttons, and the Siberian Intelligentsia progress factor. Every FP 30.4 danger and reward is still expressed (table below).
28. **AI.** Use `law_command_economy` (`common/laws/00_economic_system.txt:537`) and `law_collectivized_agriculture` (`common/laws/00_land_reform.txt:542`) instead of 7e's unbuilt `cwp_agri_org_collective_law`.
    - The food-crisis bonus uses `cwp_agri_country_in_food_crisis` (`common/scripted_triggers/cwp_agri_food_triggers.txt:27`, built).
    - Drop the rank gates unless wanted; `country_rank` with `rank_value:` is [GAME] (`triggers.md:1161`).
29. **Game rule.**
    - Setting keys `cwp_agri_extreme_megaprojects_allowed` / `_disabled`, read with `has_game_rule = <setting>`. Vanilla reads setting keys, not flags: `has_game_rule = harsh_ai_behavior`, whose flag is `harsh_ai`.
    - Text keys `rule_` / `setting_` / `setting_..._desc` (vanilla `game_rules.md`).
    - The mod has no `common/game_rules` and the folder is not in `replace_paths`.
    - Update `.claude/rules/economy.md:124` and `.claude/rules/journal-and-content.md:127`, which both say the mod has none.

#### How each FP 30.4 danger and reward is expressed after the cuts

| Project | Reward | Danger |
|---|---|---|
| Virgin Lands | Steppe land in stages 2-3 | Condition-list watch JE → dust storms plus soil shock → 7c soil cause |
| Great Plan | Shelterbelts | Lapse decay |
| Great Green Wall | Belts, then restored soil and climate land | Slow |
| Great Polder | Coast land, Polders trait | Storm-surge event with a `flood` harvest condition |
| Great Man-Made River | Works caps, desert land | 40-year decline |
| Jonglei Canal | Wetland land; Works caps on the Nile region-wide | Unrest modifier; halt at war or turmoil ≥ 0.25 (`turmoil` is the radical share [GAME]) |
| River Linking | Works caps | 30/45 odds; relations hit with EAST_BENGAL's owner |
| Siberian River Reversal | Works caps, desert land, salinity restoration | Siberian damage event |
| Transaqua | Lake Chad trait, restoration, water modifier | Pact break halts it; water modifier lost after completion |
| NAWAPA | Works caps (US south-west and northern Mexico), hydro in BRITISH_COLUMBIA | Partner setback event |
| Qattara | Hydro cap, fishing, lake trait | Nuclear option |
| Atlantropa | Hydro cap, Mediterranean land | Port and fishing modifiers on all Mediterranean states; relations and infamy; 35% setback |

### New launch tests (named descriptively; the main session numbers them after V23)

- **mega-rule:** the mod rule shows in the lobby, on by default. `has_game_rule` reads it, and an older save takes the default. Fallback: a global variable set at game start.
- **mega-roll:** `fixed_range` in `set_local_variable` returns 0-100 (debug line). Fallback: `random_list` with literal weights by odds tier.
- **mega-bar:** the shared bar mirrors `var:` through `scope:journal_entry` in two JEs at once, and survives a save and reload. Variable lists persist too.
- **mega-absent-cap:** `change_resource_potential` raises a cap the region lacks: hydro in MATRUH, UPPER_ANDALUSIA and AL_RIF; fishing in CHAD and KHIVA (none of them has the entry). Fallback: chain step `agri_mega_caps` adds `= 1` entries and prints the counts.
- **mega-pact-break:** `requirement_to_maintain` failing fires `auto_break_effect`, and the scope of root and the initiator. Fallback: a monthly `has_diplomatic_pact` check in the JE pulse.
- **mega-tooltip-values:** script values show in decision, button and event text (`[...MakeScope.ScriptValue(...)]`). Fallback: tiered `first_valid` text.
- **mega-ai-buttons:** AI presses country JE scripted buttons through `ai_chance` (observer run).
- Carried over from 7c: runtime `add_state_trait` (V26) and split-region arable land (V25).

### Questions for the user

None that change architecture or cannot be undone. Everything else is [default] in PROGRESS:
- Atlantropa needs all of UPPER_ANDALUSIA, Gibraltar included;
- region-wide effects reach other owners, with a notice (FP 30.1);
- very rare projects are claimed at launch and abandoning does not free them;
- the Man-Made River decline is a timer;
- megaproject upkeep joins the "Land Projects" expense line;
- every cost, odds value and gain waits for phase 12.

### Claims I could not confirm

- That a mod-only `common/game_rules` file appears in the lobby. It is likely, but untested.
- `fixed_range` in a **local** variable. Vanilla uses it only for a global variable (`events/krakatoa_events.txt:43`).
- `change_resource_potential` on a region with no capped entry.
- The scope in `auto_break_effect` / `manual_break_effect`; `diplomatic_action.md` does not say.
- Whether `change_variable` creates an unset variable. 7c's `add_land` relies on `cwp_agri_arable_now` existing, which amendment 8 avoids.
- Script values inside decision and button descriptions in country scope.
- Gibraltar's province being on the strait shore. I confirmed only that it is a GBR state in UPPER_ANDALUSIA.
- That the Qattara Depression lies in MATRUH, the Sudd in EQUATORIA, and the Transaqua intake in the Ubangi/Congo basin. General knowledge, unchecked.
- Every historical date and figure in the three plans' "unchecked facts" lists (Virgin Lands 1954 and about 40 Mha; the Great Plan 1948-53; Three-North 1978; the African Great Green Wall 2007; Flevoland; Saemangeum; the Man-Made River 1984; Jonglei 1978-83; Indian river linking 1980/2002; the Siberian reversal cancelled 1986; Transaqua 1982; NAWAPA 1964; Qattara and its nuclear studies; Sörgel 1928). Text must present post-1946 schemes only as proposals.
- Whether 7f will add `climate` to 7c's cause loops, and what its dust-storm key will be (7f is not judged yet; its drafts use `cwp_agri_dust_storm`).
- gen_agri_land.py is being edited while I read, so the main session should re-check the key names in amendments 1-9 once 7c is committed.

## The chosen plan

## Phase 7g plan: megaprojects and the extreme-megaprojects game rule (Module A, part g)

### 1. Summary

The plan is one data-driven generator, `docs/economy-rebuild/tools/gen_agri_mega.py`. `gen_agri.py` merges it behind `MEGA_ENABLED`, the same way 7d's `gen_agri_policy.py` is merged (`gen_agri.py:31,59,374`: `build(out, text, params)`, so `cwp_agri_parameters.txt`, `cwp_agri_l_english.yml` and every output keep one writer).

**One shared mechanism carries all twelve projects.**
- A decision launches the project.
- The project's journal entry carries one shared scripted bar, `cwp_agri_mega_stage_bar`. Vanilla shares one bar across several JEs (`expedition_progress_bar` in five expedition JEs).
- There are three stages. The player commits to each one with a button that shows the odds. The odds are locked when the player commits.
- At mid-stage a transparent roll is made: a `fixed_range` number from 0 to 100, compared with the same script values the tooltip shows. The outcomes are on schedule, cost overrun (+50%), delay (+2 years) or the project's own setback event.
- Stage gains are applied when a stage ends, so abandoning keeps the finished stages.
- Shared rules cover: suspend and resume, halting when a project region is occupied, the global flag for very rare projects, and upkeep through 7c's `UPKEEP_TERMS`.

**Each project is then a data row plus its specific danger and reward.** Rewards go only through what script can change: 7c's land API, irrigation, hydro and fishing caps (`change_resource_potential`), region traits, state and country modifiers, government-built dams, relations and infamy.

**The two-country projects (Jonglei, Transaqua, NAWAPA) use a diplomatic pact.** It has `requires_approval`, `requirement_to_maintain` and `auto_break_effect`, as the FP's "diplomatic action" says. The mod's own `cwp_cw_economic_aid` pact is the pattern.

**The game rule.** `cwp_agri_rule_extreme_megaprojects`, on by default, goes in a new `common/game_rules/cwp_agri_game_rules.txt`. The folder is not in `replace_paths` and the mod has none yet. The rule gates Atlantropa, the Siberian River Reversal, NAWAPA, Transaqua and only the nuclear option of the Qattara project.

**What 7g does not touch.** No new good, building, law, history entry or state-region change. The chain stays at 7 steps unless the absent-cap test fails (see 3).

**One project is expressed only in part.** Atlantropa's "lowered sea" is shown with region traits, arable land and port and fishing penalties; nothing on the map changes.

### 2. Object list

Marks: [FP 30.4], [spec §x], [default], [GAME] checked in the reference or vanilla, [VERIFY] needs a launch.

#### 2.1 Game rule [spec §2 O6, FP 30.4]
- File `common/game_rules/cwp_agri_game_rules.txt`:
  ```
  cwp_agri_rule_extreme_megaprojects = {
  	default = cwp_agri_extreme_megaprojects_allowed
  	cwp_agri_extreme_megaprojects_allowed = { }
  	cwp_agri_extreme_megaprojects_disabled = { }
  }
  ```
  Empty setting blocks are fine (vanilla `achievements_allowed = { }`) [GAME].
- Read with `has_game_rule = cwp_agri_extreme_megaprojects_allowed`. The trigger has no scope; vanilla uses `has_game_rule = allow_fantastical_content` [GAME].
- Text: `rule_cwp_agri_rule_extreme_megaprojects` "Extreme Megaprojects"; `setting_cwp_agri_extreme_megaprojects_allowed` / `_disabled` in vanilla's `#tooltippable` setting format; and `_desc` lines that name the five gated items.
- No `flag`: neither setting blocks achievements [default].

#### 2.2 Goods, buildings, PMs, laws, technologies
- No new goods, buildings, building groups, PMGs, PMs, laws or law groups.
- Technologies (all exist in `common/technology/technologies/`; gates and odds techs are [default]; the tree stops at era_5):

| Project | Gate | Odds improve with (each −5 setback, −5 overrun, +10 on schedule) |
|---|---|---|
| virgin_lands | `agricultural_mechanization` | `no_tillage_agriculture` |
| great_plan | – | `mechanized_forestry`, `managed_sustainable_forestry` |
| great_green_wall | `climate_sciences` | `managed_sustainable_forestry` |
| great_polder | `industrial_pneumatics_and_hydraulics` | `bucket_wheel_excavators`, `heavy_industrial_process_automation` |
| gmmr | `long_distance_pipelines` | `tunnel_boring`, `geosteering_precision_recovery` |
| jonglei | `bucket_wheel_excavators` | `computerized_heavy_industrial_processes` |
| river_linking | `tunnel_boring` | `long_distance_pipelines`, `computerized_heavy_industrial_processes` |
| siberian_reversal | `tunnel_boring`, `long_distance_pipelines` | `computerized_heavy_industrial_processes` |
| transaqua | `tunnel_boring` | `climate_sciences` |
| nawapa | `tunnel_boring`, `long_distance_pipelines` | `computerized_heavy_industrial_processes` |
| qattara | `tunnel_boring`; the nuclear option also needs `civil_nuclear_power` and `cwp_is_nuclear_power = yes` (mod trigger, `cwp_nuclear_triggers.txt:3`) | `heavy_industrial_process_automation` |
| atlantropa ("late technology") | `computerized_heavy_industrial_processes`, `deep_sea_extraction` (both era_4) | `autonomous_industrial_robots` (era_5) |

#### 2.3 The project table (`MEGA` in `gen_agri_mega.py`; FP 30.4; numbers [default])

Odds are base percentages (on schedule / overrun / delay / setback). Costs are totals over the three stages, in game money; phase 12 calibrates them. 25% of each stage's cost is paid at commit and 75% as weekly upkeep over the stage.

| Key | Rarity | Qualifies (largest owner of each region, 7c rule) | Stages (years) | Cost | Odds | Reward per stage | Specific danger and twist |
|---|---|---|---|---|---|---|---|
| `virgin_lands` | rare | ≥ 3 regions with `cwp_agri_potential_steppe` ≥ `mega_vl_min_potential` (30) | survey and state farms 2 / first ploughing 3 / second ploughing 3 | 12M | 55/20/15/10 | S1: Frontier Settlement modifier in the regions (7c `cwp_agri_frontier_settlement`). S2 and S3: 30% then 45% of the remaining steppe potential, through 7c `cwp_agri_add_land` (type steppe, soil 90), plus `cwp_agri_virgin_land` | **Soil collapse.** On completion a follow-up journal entry opens (2.6). If half the campaign regions reach Degraded soils without Shelterbelts or No-Till, a dust-storm decade starts, and land is lost through 7c's soil cause within its caps. Setback (.3): early dust storms |
| `great_plan` | rare | ≥ 4 regions flagged `cwp_agri_type_steppe` | 5 / 5 / 5, a third of the regions planted each stage | 4M | 65/10/15/10 | 7c `cwp_agri_finish_project_plant_shelterbelts` on the lead state of each region in the stage's third | **Funding lapse.** While the project is suspended or the country is `in_default`, the bar falls 5 points a month. After `mega_gp_lapse_years` (3) of lapse, the last finished stage's belts are lost. Setback (.4): seedlings die |
| `great_green_wall` | rare | ≥ 3 desert-edge regions: TSV role `edge` (Sahel: SENEGAL, MAURITANIA, EASTERN_MALI, TIMBUKTU, NIGER, OUTER_HAUSALAND, CHAD, KORDOFAN, DARFUR; China: HINGGAN, NINGXIA, GANSU, ALXA, TIANSHAN, SHANXI, XIAN) or the `sahel` trait | 10 / 10 / 10 | 6M | 65/10/15/10 | Each finished stage adds trait `cwp_agri_mega_green_wall` to a third of the regions. Those regions get soil drift +0.5 and restore land lost to `soil` and `climate` through `cwp_agri_restore_land`: 0.1% a year for the first 20 years after planting, then 0.5% | **Slow by design.** Twist: every other country running its own Green Wall in a neighbouring region adds +5 on-schedule odds (the "one or more countries" of the FP). Setback (.5): drought kills young trees |
| `great_polder` | rare | 1 region with `cwp_agri_potential_coast` ≥ `mega_polder_min` (7c coast list: HOLLAND, FRIESLAND, EAST_ANGLIA, EAST_BENGAL, KYUSHU, TOHOKU, YANGHO) | dikes 8 / pumping 10 / settlement 12 | 20M | 50/20/15/15 | S2 50%, S3 100% of the remaining coast potential, plus a reserve of `mega_polder_extra_share` × arable (0.15) through the top-up wrapper (2.7); soil 90; `cwp_agri_polder_land`; trait `cwp_agri_polders` | **Storm-surge breach** before completion (.6): repair now / build higher dikes (sets `cwp_agri_mega_polder_dikes` for 7f's flood risk) / accept the delay |
| `gmmr` | rare | Owns ≥ 1 TSV `aquifer` region and ≥ 1 linked `coast` region (Libya: LIBYAN_DESERT and LIBYA → TRIPOLI and LIBYA; Egypt: EGYPTIAN_DESERT → MIDDLE_EGYPT, MATRUH; Algeria: SAHARA → ALGIERS, ORAN, CONSTANTINE; Saudi Arabia: HAIL → HEDJAZ) | wellfields 6 / pipelines 8 / distribution 8 | 40M | 55/20/15/10 | S2, S3: Irrigation Works cap +`mega_gmmr_cap` in the coast regions (7c `cwp_agri_apply_works_cap_delta`). On completion, state modifier `cwp_agri_mega_gmmr_water` (`building_irrigation_works_throughput_add` +0.5, defined at `cwp_building_modifier_types.txt:206`), applied with multiplier = aquifer factor | **Finite aquifer, stated up front.** At completion `cwp_agri_mega_gmmr_aquifer` = 40 years of full draw. It falls each year by the works levels drawing on it. The factor falls linearly once less than half is left. Event .21 at half: ration (factor 0.6, slower drawdown) / keep pumping. Setback (.7): pipe failure |
| `jonglei` | rare | Owns EQUATORIA (trait `white_nile`). If the largest owner of MIDDLE_EGYPT is another country, the `cwp_agri_mega_jonglei_agreement` pact is needed | 3 / 4 / 4 | 10M | 50/15/15/20; +1 setback per 2% turmoil in EQUATORIA, shown | EQUATORIA wetland land 10% then 15% (type wetland); Works cap +N in each `nile_river` region at S2 and S3. Region-wide, so downstream owners gain too | **Pastoralist unrest:** state modifier `cwp_agri_mega_jonglei_unrest` while the project runs. **War halts work** (EQUATORIA occupied or turmoil ≥ 25%). Setback (.8): attack on the works: negotiate (cost, unrest ends) / use force (radicals up) |
| `river_linking` | rare | ≥ 2 TSV `donor` regions (India: ASSAM, WEST_BENGAL, AWADH, AGRA, DELHI; China: EASTERN_HUBEI, NANJING, JIANGSU) and ≥ 3 `dry` regions (India: RAJPUTANA, GUJARAT, HYDERABAD, KURNOOL, MYSORE, MADRAS, BUNDELKHAND, MALWA; China: ZHILI, BEIJING, HENAN, SHANDONG) | 8 / 10 / 12 | 60M | 30/45/15/10 ("overruns very likely") | Works cap +N in the dry regions, a third per stage | **Downstream disputes.** At launch, relations −20 with each country owning a TSV `downstream` region (EAST_BENGAL). Setback (.9): dispute: water-sharing treaty (gains −20%, relations restored) / proceed (relations −30) |
| `siberian_reversal` | very rare, extreme | Owns ≥ 2 `source` regions (TOBOLSK, TOMSK, OB, SURGUT) and ≥ 2 `dest` regions (UZBEKIA, KHIVA, TURKMENIA, SYRDARYA, TAJIKISTAN, FERGANA, MERZ) | 8 / 10 / 12 | 250M (the largest) | 35/25/15/25 | S2: Works cap in the dest regions; S3: desert land +25% of arable (soil 60). Completion: trait `cwp_agri_mega_aral_recovery`; salinity years set to 0; salinity losses restored at 2× 7c's rate for 20 years | **Ecological damage in Siberia.** Setback (.10): fund mitigation / ignore (fishing cap −2, logging −10% in the source regions, Intelligentsia −). Intelligentsia disapproval from `urban_ecology` |
| `transaqua` | very rare, extreme | Owns ≥ 1 `basin` region (CHAD, BORNU, NIGER, NORTH_CAMEROON, WADDAI). If the largest owner of UBANGI_SHARI is another country, the `cwp_agri_mega_transaqua_agreement` pact is needed | 8 / 10 / 10 | 80M | 40/25/15/20 | S3: trait `cwp_agri_mega_lake_chad` on the basin regions (fishing cap +, Sahel land lost to soil and climate restored at 1%/yr). Modifier `cwp_agri_mega_transaqua_water` (works throughput) **only while the pact holds** | **Lasting cooperation.** `auto_break_effect` halts the project. After completion a broken pact removes the water modifier; the restored land stays. Setback (.11): sediment in the transfer canal |
| `nawapa` | very rare, extreme | Owns ≥ 3 `core` regions (ARIZONA, NEVADA, CALIFORNIA, NEW_MEXICO, UTAH). If the largest owner of BRITISH_COLUMBIA or YUKON_TERRITORY is another country, the `cwp_agri_mega_nawapa_agreement` pact is needed | 10 / 10 / 10 | 200M | 40/25/15/20 | Works cap in the core regions and in `mexico` (SONORA, CHIHUAHUA, BAJA_CALIFORNIA); desert land +10% (soil 60); reservoir hydro cap +N in BRITISH_COLUMBIA | **Partner opinion.** Event .12 goes yearly to the partner, with the chance shown: honour it (approval loss) / withdraw (pact ends). AI options weight it by the partner's approval |
| `qattara` | very rare (only the nuclear option is extreme) | Owns MATRUH | Excavation method chosen at S1 commit (event .13): conventional 8 / 6 / 6, or nuclear 2 / 4 / 6 at 0.5× cost | 30M | conventional 50/20/15/15; nuclear 45/10/5/40 | S2: hydro cap +N in MATRUH and a government dam (2.7); S3: trait `cwp_agri_mega_qattara_lake` (fishing cap +4, small desert land gain) | **Nuclear choice:** relations −30 with all major powers and infamy at once. Contamination setback (.14): clean up (cost) / play it down (state modifier `cwp_agri_mega_contamination`: mortality and pollution, longer). Conventional setback: tunnel collapse |
| `atlantropa` | very rare, extreme | `owns_entire_state_region` LOWER_ANDALUSIA and AL_RIF (both Spanish in the 1946 history) | 10 / 15 / 15 | 300M | 20/25/20/35 | S2 (dam closed): hydro cap +N and a dam in LOWER_ANDALUSIA. S3 (sea lowered): arable +10% (soil 50) in the ~50 `med` regions; trait `cwp_agri_mega_lowered_sea` | **Catastrophic, certain and stated:** on the S2/S3 regions every state takes `building_port_throughput_add` −0.25 then −0.5 and fishing cap −50%. At launch relations −30 with every owner of a `med` region and infamy +; −30 more at completion. Setback (.15) in S3 = dam failure: the JE fails and LOWER_ANDALUSIA and AL_RIF get `cwp_agri_mega_dam_failure` (farms −30%, mortality +) |

**The `med` list.** The generator derives it from the pristine map: regions whose `naval_exit_id` is 3032, 3033, 3034, 3093, 3098, 3102 or 3117 (51 regions), with frozen TSV adds and excludes (exclude BESSARABIA, a Black Sea anomaly; add AYDIN, EASTERN_THRACE, MIDDLE_EGYPT after a check).

**All region lists live in a frozen file**, `tools/data/cwp_agri_mega_regions.tsv` (project, role, region, note). The generator asserts every key exists. Keys checked here exist: EQUATORIA, MATRUH, EGYPTIAN_DESERT, LIBYA, LIBYAN_DESERT, TRIPOLI, CHAD, BORNU, NIGER, NORTH_CAMEROON, WADDAI, UBANGI_SHARI, TOBOLSK, TOMSK, OB, SURGUT, UZBEKIA, KHIVA, TURKMENIA, SYRDARYA, BRITISH_COLUMBIA, YUKON_TERRITORY, ARIZONA, NEVADA, CALIFORNIA, NEW_MEXICO, UTAH, SONORA, CHIHUAHUA, BAJA_CALIFORNIA, LOWER_ANDALUSIA, AL_RIF, HOLLAND, FRIESLAND, YANGHO, and the Indian and Chinese regions named above.

#### 2.4 Decisions: `common/decisions/cwp_agri_mega_decisions.txt` [FP 30.4 step 1]
`cwp_agri_mega_<key>_decision` × 12.
- **`is_shown` stays cheap:**
  - `has_variable = cwp_agri_mega_<key>_qualifies`, a country flag refreshed by the yearly country pass;
  - not running;
  - for very rare: `NOT = { has_global_variable = cwp_agri_mega_<key>_launched }`;
  - for extreme: `has_game_rule = cwp_agri_extreme_megaprojects_allowed`.
- **`possible`:** one `custom_tooltip` per condition: technologies, regions held, partner pact, not at war with an occupier of a project region, `gold_reserves >=` the stage 1 one-off, `net_fixed_income >=` the stage 1 weekly upkeep.
- **`when_taken`:**
  - `custom_tooltip = cwp_agri_mega_<key>_risks_tt`. The fairness list: every stage's odds as percentages, each bad outcome's effect, and the post-completion danger, with a probability or the rule that sets it;
  - lock the stage 1 odds; pay the one-off; set the variables; save the regions to the country list `cwp_agri_mega_<key>_regions` (`add_to_variable_list`, [GAME]);
  - for very rare, `set_global_variable = cwp_agri_mega_<key>_launched` [spec 6.3 "very rare projects use a global flag"];
  - `add_journal_entry = { type = je_cwp_agri_mega_<key> }` (the mod's nuclear-programme pattern).
- **`ai_chance`** [FP 30.4 AI, FP 39]: 0 unless `cwp_agri_mega_ai_can_afford_<key>`:
  - reserves ≥ 2 × (one-off + a year of upkeep);
  - `net_fixed_income` ≥ 2 × upkeep;
  - `scaled_debt <= 0.1`;
  - not at war.

  Then rare 2, Great Plan and Green Wall 10, very rare 0.2. +5 when any of its states has `cwp_agri_food_stage >= 2` (7d), and +3 for Virgin Lands under `cwp_agri_org_collective_law` (7e).

#### 2.5 Journal entries: `common/journal_entries/cwp_agri_mega_journal_entries.txt`
- **`je_cwp_agri_mega_<key>` × 12** (group `je_group_internal_affairs`, as 7d; `transferable = no`, `can_revolution_inherit = yes`):
  - `scripted_progress_bar = cwp_agri_mega_stage_bar`;
  - `on_monthly_pulse = { effect = { cwp_agri_mega_monthly = { KEY = <key> } } }`. Parameterised scripted effects with `$KEY$` are [GAME]: vanilla `00_chris_scripted_effects.txt:317`;
  - `status_desc`: "Stage 2 of 3: pipelines, 40%" / "Work suspended" / "Work halted: a project region is occupied" / "Awaiting the next stage";
  - the description lists the conditions under which work continues;
  - outcomes: completed (gold), abandoned (blue), failed (blue; only Atlantropa's dam failure and the loss of every core region).
- **Buttons** (`common/scripted_buttons/cwp_agri_mega_buttons.txt`), 3 per project, 36 in all:
  - `_next_stage_button`: commit; tooltip shows that stage's cost (as a share of GDP, per loc-style) and its odds;
  - `_suspend_button` (a toggle: suspend or resume);
  - `_abandon_button`.

  Each has script-value `ai_chance`: commit when affordable; suspend when `in_default`; abandon after 3 years in default. Cost is enforced in `possible` and `effect` (`cost` is display only).
- **`je_cwp_agri_mega_virgin_lands_watch`** (a condition list, pattern 1; vanilla model `07_zaibatsu.txt`). Opens on completion. It has competing outcomes:
  - "Soil conservation holds" when the virgin-land period has ended (`cwp_agri_virgin_land` gone) and every campaign region has soil ≥ 55, or has Shelterbelts, or at least half its levels on No-Till or Traditional;
  - "Dust storms on the Virgin Lands" when half the regions are Degraded or worse without those. It starts the dust-storm decade (2.7).

  The simulation decides which; no timeout.

#### 2.6 Shared bar: `common/scripted_progress_bars/cwp_agri_mega_bars.txt`
- `cwp_agri_mega_stage_bar`: 0-100, `default_green = yes`, no drivers.
- Set from the JE pulse: `set_bar_progress = { name = cwp_agri_mega_stage_bar value = var:... }`. A variable value is [GAME]: the mod's `cwp_cold_war.txt:42`.
- `desc` "Stage progress: N%" with `cwp_agri_mega_stage_bar_explain_tt`.

#### 2.7 Scripted effects: `common/scripted_effects/cwp_agri_mega_effects.txt` (generated)
- **Shared, `$KEY$`-parameterised:**
  - `cwp_agri_mega_launch`, `cwp_agri_mega_commit_stage`, `cwp_agri_mega_monthly`.

    `cwp_agri_mega_monthly` checks halt conditions, then advances the months or decays them (Great Plan lapse), sets the bar, rolls at the midpoint, and finishes the stage at its end.
  - `cwp_agri_mega_roll`: `set_local_variable = { name = cwp_agri_mega_roll value = { fixed_range = { min = 0 max = 100 } } }`. `fixed_range` in a variable value is [GAME] in vanilla `krakatoa_events.txt:43` for a global variable; for a local one it is [VERIFY]. The roll is compared with the locked `_p_schedule`, `_p_overrun`, `_p_delay`.
  - `cwp_agri_mega_overrun`, `cwp_agri_mega_delay`, `cwp_agri_mega_suspend`, `cwp_agri_mega_abandon`, `cwp_agri_mega_refresh_upkeep`.
- **Per project:** `cwp_agri_mega_<key>_stage_<n>_gains`, `_complete`, `_setback_<option>`.
- **Wrappers over 7c's API:**
  - `cwp_agri_mega_add_land` (region scope): raises `cwp_agri_potential_<type>` by the amount and then calls `cwp_agri_add_land`, so gains beyond 7c's potentials need no 7c change. It first runs 7c's region initializer where `cwp_agri_arable_1946` is missing.
  - `cwp_agri_mega_works_cap` calls `cwp_agri_apply_works_cap_delta`.
  - `cwp_agri_mega_hydro` runs `change_resource_potential = { type = building_hydroelectric_power_plant amount = N }` [GAME effect; [VERIFY] where the region has no cap: MATRUH and LOWER_ANDALUSIA have none]. Then `create_building = { building = building_hydroelectric_power_plant level = N add_ownership... }`. The level form is [GAME]; whether it respects the cap is [VERIFY].
- **Danger effects:**
  - `cwp_agri_mega_dust_decade`: `start_harvest_condition_with_params` with 7f's dust-storm type (fallback `extreme_winds`, which exists in the mod's harvest types), plus `cwp_agri_lose_land` with cause `soil`;
  - `cwp_agri_mega_med_penalties`, `cwp_agri_mega_outrage` (`change_relations`, `change_infamy` [GAME]), `cwp_agri_mega_gmmr_yearly`.
- **Yearly country effect** `cwp_agri_mega_yearly_country`:
  - eligibility flags;
  - the aquifer;
  - Green Wall restoration;
  - pact-conditional modifiers;
  - the NAWAPA partner event roll.

  It is gated by `has_variable = cwp_agri_mega_any`, apart from eligibility, which runs only in countries that own a seed region.

#### 2.8 Scripted triggers: `common/scripted_triggers/cwp_agri_mega_triggers.txt`
- `cwp_agri_mega_<key>_qualifies_full`: generated from the TSV with literal `s:STATE_X` / `has_state_in_state_region` / `owns_entire_state_region` checks [GAME], plus the 7c potential counts.
- `cwp_agri_mega_<key>_halted`, `cwp_agri_mega_<key>_needs_partner`, `cwp_agri_mega_ai_can_afford_<key>`.
- Each one is wrapped in a `custom_tooltip`.

#### 2.9 Script values
- **Parameters** `cwp_agri_param_mega_<key>_{cost, s1_years, s2_years, s3_years, p_sched, p_overrun, p_delay, p_setback, tech_step, gain_*}`, and shared ones:
  - `mega_oneoff_share` 0.25, `mega_overrun` 0.5, `mega_delay_months` 24, `mega_setback_floor` 5;
  - `mega_ai_rare` 2, `mega_ai_very_rare` 0.2, `mega_ai_low_risk` 10;
  - `mega_gp_decay` 5, `mega_gp_lapse_years` 3, `mega_ggw_slow_years` 20, `mega_ggw_rate_slow` 0.001, `mega_ggw_rate` 0.005;
  - `mega_gmmr_years` 40, `mega_vl_min_potential` 30, `mega_partner_event_chance` 20.

  About 170 lines, merged into `cwp_agri_parameters.txt` through `params.update(PARAMS)`.
- **Computed** (`common/script_values/cwp_agri_mega_values.txt`): odds with technology (`cwp_agri_mega_<key>_odds_<outcome>`), stage cost, one-off and weekly upkeep, gains per region, the cost share of GDP for tooltips (`gdp` value link [GAME]), and `cwp_agri_mega_upkeep_weekly` (country sum).

#### 2.10 Static modifiers and traits
- **Modifiers** (`common/static_modifiers/cwp_agri_mega_modifiers.txt`):
  - `cwp_agri_mega_running_<key>` (country label, no effect);
  - `cwp_agri_mega_gmmr_water`, `cwp_agri_mega_transaqua_water`, `cwp_agri_mega_nawapa_water` (state; `building_irrigation_works_throughput_add`);
  - `cwp_agri_mega_jonglei_unrest` (`state_turmoil_effects_mult` 0.1, `state_radicals_and_loyalists_from_sol_change_mult` 0.25);
  - `cwp_agri_mega_contamination` (`state_mortality_mult` 0.05, `state_pollution_generation_add`);
  - `cwp_agri_mega_med_ports` (`building_port_throughput_add`, defined at `cwp_building_modifier_types.txt:907`);
  - `cwp_agri_mega_dust_decade` (farm throughput −10% on 7c's per-crop types);
  - `cwp_agri_mega_dam_failure`;
  - `cwp_agri_mega_env_outcry` (IG, `interest_group_approval_add`, on `ig:ig_intelligentsia`).

  All modifier types are [GAME] (`modifier_types_static.md`) or mod-defined.
- **Traits** (`common/state_traits/cwp_agri_mega_traits.txt`; key style as 7c, [VERIFY] with 7c's runtime-trait test):
  - `cwp_agri_mega_green_wall`, `_virgin_lands`, `_gmmr`, `_jonglei_canal`, `_aral_recovery`, `_lake_chad`, `_qattara_lake`, `_lowered_sea`, `_atlantropa_dam`;
  - the description of each names what the map cannot show [FP 30.4 last paragraph].

#### 2.11 Diplomatic actions: `common/diplomatic_actions/cwp_agri_mega_agreements.txt` (new file, no overwrite)
`cwp_agri_mega_{jonglei,transaqua,nawapa}_agreement`:
- `groups = { general }`, `requires_approval = yes`;
- `potential`: the initiator qualifies apart from the partner, and the target owns the partner region;
- `pact = { cost = 25` (influence) `requirement_to_maintain = { trigger = { relations:scope:target_country >= relations_threshold:cordial  NOT = { has_war_with = scope:target_country } } show_about_to_break_warning = { ... } }`;
- `auto_break_effect` and `manual_break_effect` set `cwp_agri_mega_<key>_partner_lost` and post a message;
- `ai` block: `accept_score` +25 when the target owns regions that gain (Nile, Sahel basin, Mexico), +relations, −rival; `will_propose` when the initiator has the `_qualifies` flag.

Fields are from vanilla `diplomatic_action.md:54-141` [GAME]. The mod pattern is `cwp_cold_war_actions.txt`.

#### 2.12 Events: `events/cwp_agri_mega_events.txt`, namespace `cwp_agri_mega`
All have two or three options unless marked, and AI weights on every option.
- .1 overrun: pay / cut the stage's scope (gains −25%).
- .2 delay: accept / pay to recover (+25% cost, +1 year).
- .3 to .15: the project setbacks listed in 2.3.
- .12 goes to the partner.
- .13 Qattara method (the nuclear option has `trigger` on the game rule and nuclear status).
- .16 Atlantropa completion: one option (it records what has happened).
- .21 the aquifer at half.
- "On schedule" is a notification, not a popup.

#### 2.13 Messages, on_actions, debug
- **Messages** `common/messages/cwp_agri_mega_messages.txt`: stage done, on schedule, halted, partner lost, very rare project launched elsewhere (to every player).
- **On_actions** `common/on_actions/cwp_agri_mega_on_actions.txt`, written through gen_agri's `out` like 7d's food file: `on_yearly_pulse_country = { on_actions = { cwp_agri_mega_on_yearly_country } }` [GAME]. Running projects use their JE pulse; no monthly on_action.
- **Debug:** one `CWP_AGRI_MEGA` line per country with each project's qualify flag, stage and odds, added to `events/cwp_agri_debug_events.txt` through gen_agri.

### 3. Changes to existing objects and to the 1946 history

**Generator edits** (tagged `# cwp_agri hook (phase 7g)`):
- `gen_agri.py`: `import gen_agri_mega`, `MEGA_ENABLED = True`, the `build` call.
- `gen_agri_land.py` (7c): append `'cwp_agri_mega_upkeep_weekly'` to `UPKEEP_TERMS`. Make 7c's monthly upkeep gate also accept `has_variable = cwp_agri_mega_any`. If 7c builds an explicit project-drift table, add `cwp_agri_mega_green_wall: +0.5`. Otherwise 7g's yearly pass changes `cwp_agri_soil_health` directly before 7c's pass.
- No game shared file is edited. The module is removed by deleting its files and those tagged lines.

**History and state regions: no change.**
- No chain step; history entries added: 0; `chain.py --dry` writes nothing.
- **Fallback only if the absent-cap test fails and `create_building` is capped:** a chain step `agri_mega_caps` adds `building_hydroelectric_power_plant = 1` to MATRUH and LOWER_ANDALUSIA. Expected printout: 2 regions, 2 `capped_resources` lines, 0 history entries.

### 4. Generators and order of work

7g is built after 7c (the land API) is in the tree. 7f's dust type and the adaptation flag are used if present, otherwise the fallbacks.

1. **Baseline.** Merge `origin/CWP2`, record the 7g start commit. *Check:* `chain.py --mod . --pristine 16f95f818 --dry` writes nothing; `gen_agri.py --mod . --dry` is unchanged.
2. **Test pack first** on `econ/arch-tests` (the 7c amendment-9 practice), covering the tests in section 6. *Check:* results in PROGRESS; switches `HYDRO_MODE` (`cap`, `create`, `chain`) and `ROLL_MODE` (`fixed_range`, `random_list` with literal weights by odds tier) set from them.
3. **`gen_agri_mega.py` with the `MEGA` table, the TSV and `--dry`.** *Check:* it prints, per project:
   - qualifying countries at 1946 by the history owners (expected: USSR for virgin_lands, great_plan, siberian_reversal; SPA for atlantropa; the owners of EQUATORIA and MATRUH; India's owner for river_linking);
   - the gains per region;
   - the odds with no techs and all techs (each row sums to 100; setback ≥ floor);
   - costs.

   It also asserts every TSV key exists.
4. **Database and script files**, written through `gen_agri.py` (`MEGA_ENABLED`). *Check:* `check_mod.py` on game_rules, decisions, journal_entries, scripted_progress_bars, scripted_buttons, scripted_effects, scripted_triggers, script_values, static_modifiers, state_traits, diplomatic_actions, messages, on_actions, events and localization gives 0 findings; a second run changes nothing.
5. **Tagged generator hooks** (7c `UPKEEP_TERMS`), rerun. *Check:* `git diff` shows only the tagged lines and the upkeep term.
6. **Key and text check.** Every new key has text: rule and settings, decisions with `_desc`/`_tooltip`, JEs with `_reason`/status/outcomes, bar, buttons, events, pacts, traits, modifiers, messages. Every referenced tech, trait, building, IG and region resolves.
7. **Separation and date grep.** `cwp_agri_mega_` keys only in `cwp_agri_*` files and tagged lines; no `game_date` / `year` comparison in the 7g files; `has_game_rule` exactly in the 4 extreme decisions and the Qattara nuclear option.
8. **Docs.** PROGRESS ([default] rows, Launches entry, new tests, untested items, unchecked facts); `.claude/rules/journal-and-content.md` (the mod now has `common/game_rules`; this also corrects `economy.md:124`); `check_doc_facts.py`.
9. **Independent review** of `<7g start>..HEAD`, fixes, then the user's launch.

### 5. Hooks left, and what 7g must not create

**Interfaces 7g needs from 7c** (binding, being built):
- `cwp_agri_add_land`, `cwp_agri_lose_land` and `cwp_agri_restore_land` (causes `soil`, `salinity`, `climate`), with their local-variable parameters;
- `cwp_agri_apply_works_cap_delta`;
- `cwp_agri_potential_*`, `cwp_agri_type_{steppe,desert}`, `cwp_agri_virgin_land`, `cwp_agri_polder_land`, `cwp_agri_salinity_years`, `cwp_agri_soil_health`;
- `cwp_agri_finish_project_plant_shelterbelts`, the lead-state rule, the region initializer, `UPKEEP_TERMS`.

**Interfaces 7g needs from 7f** (named, not created here):
- the dust-storm harvest type key (fallback `extreme_winds`);
- 7f's adaptation count reads the region variable `cwp_agri_mega_green_wall` (−25% climate loss, FP 36.3) and the polder flag `cwp_agri_mega_polder_dikes` (lower flood chance);
- the `climate` cause in `cwp_agri_restore_land`.

**Left for phase 10:**
- AI weight tuning, and AI proposing and accepting the pacts beyond the basic scores;
- alerts (a stage ready to commit; the pact's native about-to-break alert is already there);
- a megaproject map mode or outliner;
- IG stances on megaprojects beyond the Intelligentsia modifier;
- a separate budget line if the shared 7c upkeep line proves unreadable.

**Left for phase 12:** costs, odds, gains.

**Must not create:**
- any runtime map change (spec §2 constraint);
- a general groundwater or tube-well system: the GMMR aquifer is one project variable;
- new goods or buildings;
- any date-triggered outcome.

### 6. Acceptance checks

**Commands:**
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --dry`: the megaproject table prints, odds sum to 100, the TSV keys are asserted, the rerun is idempotent.
- `python ".claude/tools/check_mod.py" common events localization/english/cwp`: 0 findings in touched paths.
- `grep -rn "has_game_rule" common/decisions/cwp_agri_mega_decisions.txt events/cwp_agri_mega_events.txt`: 5 hits (Atlantropa, Siberian River Reversal, NAWAPA, Transaqua, the Qattara nuclear option).
- `grep -rnE "game_date|year *[<>]=" common/*/cwp_agri_mega* events/cwp_agri_mega*`: none.
- `chain.py --dry` writes nothing.

**Launches for the user:**
1. Lobby: "Extreme Megaprojects" shows, default on. With it off, Atlantropa does not appear for Spain.
2. `error.log`: no new lines over the 7f baseline.
3. As the USSR with the needed tech given by console: the Virgin Lands decision tooltip lists the stage 1 odds and every bad outcome. Take it: the treasury falls, the upkeep shows under Government Expenses, the JE has the bar. After a console skip of months: the midpoint roll fires an event or notification; a finished stage adds land in Akmolinsk.
4. **Roll test:** the debug line prints a 0-100 roll from `fixed_range` in a local variable.
5. **Pact test:** propose the Jonglei agreement as EQUATORIA's owner to Egypt. It is accepted, the decision becomes possible, a console relations drop breaks it and the JE shows "halted".
6. **Absent cap:** `change_resource_potential` hydro +5 on MATRUH (no cap) shows a cap of 5, or `create_building` places levels.
7. **Persistence:** save and reload with a running project: the variable list of regions and the bar survive.
8. **Screenshots:** the decision tooltip, the JE panel, the button tooltip (lengths per loc-style).

**Observer run (with the phase 7 checkpoint):**
- projects started by the AI, by type and year (expected: few rare, Great Plan and Green Wall more often, very rare almost none);
- their cost against revenue;
- abandonments;
- Virgin Lands watch outcomes;
- GMMR aquifer drawdown;
- run time (negligible: JE pulses only).

### 7. Risks and open questions

**Ask the user:**
- **Q1.** Spec §1 locks out groundwater depletion and tube wells; FP 30.4 lists the GMMR's finite aquifer. [default: the aquifer is one project variable, driven by use; no general groundwater system.]

**[default] decisions** (recorded and reversible):
- every number and tech gate;
- per-project JEs sharing one bar; the roll at mid-stage with odds locked at commit;
- 25% one-off and 75% upkeep per stage;
- the overrun and delay events offer a cheaper alternative to the listed outcome, never a worse one;
- the Great Plan lapse rule. FP 30.4 says "all progress decays", which is set against FP rule 4: here the current stage decays and the last finished stage is lost after 3 years of lapse;
- abandoned very rare projects can never restart; rare ones resume at the next stage;
- the Green Wall's "across countries" is modelled as odds bonuses between neighbours, not a joint JE;
- China rows in River Linking;
- the TSV region lists;
- megaproject upkeep merged into 7c's upkeep line.

**Risks:**
- `fixed_range` in a local variable fails. Fallback: `random_list` with literal weights by odds tier.
- Script values in decision and button loc may not resolve. Fallback: tiered `first_valid` texts.
- Absent caps (fallbacks in 3).
- The AI may never accept the pacts.
- Atlantropa hits players who never chose it: the game rule is the guard.
- Cost scale is uncalibrated.
- 36 buttons and 12 decisions to keep in text.

### 8. Assumed or not confirmed

**[GAME]:**
- triggers: `has_game_rule`, `has_global_variable`, `has_diplomatic_pact`, `owns_entire_state_region`, `has_state_in_state_region`, `is_largest_state_in_region`, `in_default`, `scaled_debt`, `gold_reserves`, `net_fixed_income`, `turmoil`;
- links: `gdp`, `relations`, `controller`;
- effects: `add_journal_entry`, `set_bar_progress` with a variable, `add_to_variable_list` / `every_in_list`, `create_diplomatic_pact`, `change_relations`, `change_infamy`, `add_treasury`, `change_resource_potential`, `create_building`, `start_harvest_condition_with_params`, `post_notification`, `set_global_variable`;
- pact fields `requirement_to_maintain`, `auto_break_effect`, `manual_break_effect`, `show_about_to_break_warning`;
- `$PARAM$` scripted effects; a shared bar across JEs;
- modifier types `country_expenses_add`, `building_port_throughput_add`, `building_irrigation_works_throughput_add`, `state_mortality_mult`, `state_pollution_generation_add`, `state_turmoil_effects_mult`, `interest_group_approval_add`.

**[VERIFY]:**
- the new rule file appears in the lobby next to vanilla's;
- `fixed_range` in a local variable;
- script values in decision and button tooltips;
- `change_resource_potential` where no cap exists;
- whether `create_building` respects caps;
- runtime trait keys without the prefix (7c's test);
- the diplomatic action's text keys and texture;
- `gold_reserves >=` a script value;
- the pact proposal UI for a new action.

**Facts in player text not checked against a source** (general knowledge):
- Virgin Lands (1954, about 40 million ha, dust storms in the early 1960s);
- the Great Plan (1948-53);
- Three-North Shelterbelt (1978) and the African Great Green Wall (2007);
- Zuiderzee and Flevoland (1932-68), Saemangeum (1991-2010);
- the GMMR (Libya, 1984; Kufra, Sarir and Fezzan wellfields; the Nubian and North-Western Sahara aquifers);
- the Jonglei Canal (1978-83, a bucket-wheel excavator, halted by war);
- Indian river linking (1980, 2002); China's South-North Water Transfer;
- the Siberian river reversal (1960s-1986);
- Transaqua (1982), Lake Chad's shrinkage;
- NAWAPA (1964);
- Qattara (proposals from 1957, the nuclear excavation studies);
- Atlantropa (Herman Sörgel, 1928);
- that the Qattara Depression lies in the MATRUH region;
- every TSV row.
