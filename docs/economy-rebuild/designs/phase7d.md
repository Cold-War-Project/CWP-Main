# Phase 7d design: agricultural policy, the Strategic Grain Reserve, food security, meat demand

How this was chosen: three `Plan` agents drafted independently from one brief (2026-11-26); a judge that wrote none of
them scored them and picked `plan_1.md` (the plan below), with amendments. **The judge's amendments win over the plan text
where they disagree.** The main session's build notes, where it departs from both, are in PROGRESS.md.

## Judge report (2026-11-26)

### Judge report, phase 7d (Agricultural Policy, Strategic Grain Reserve, food security, meat demand)

I read common.md, brief_7d.md, the three plans, Build Spec §2.1 (C1-C16), §5.2-5.7 and §6.3, FP 32-34 and 37-39, and PROGRESS (V-table, [default] rows). I spot-checked the plans' claims against the mod, the modding-guide reference and vanilla. No repo files were edited.

#### Scores (1-5)

| Criterion | plan_1.md | plan_2.md | plan_3.md |
|---|---|---|---|
| 1. Fidelity to FP and spec | 5 | 4 | 3 |
| 2. Buildability (engine names) | 3 | 4 | 3 |
| 3. Database keys | 5 | 4 | 3 |
| 4. History and generators | 5 | 4 | 4 |
| 5. Design rules | 5 | 4 | 3 |
| 6. AI, risk, performance | 3 | 4 | 4 |
| 7. Hooks and [VERIFY] fallbacks | 4 | 4 | 4 |
| **Total** | **30** | **28** | **24** |

**Winner: plan_1.md.** It covers the most of FP 33-34 and makes food crises the easiest to read:
- It is the only plan that does all of these together:
  - a condition-list journal entry that the script reopens on each crisis;
  - a three-option famine event with real choices (relief, appeal for aid, denial);
  - the Food Security row on the state panel;
  - a hook that opens the Emergency Relief decree to Crisis states. The decree exists in `common/decrees/zz_vanilla_decrees.txt:2`, and its `state_trigger` OR is at `:16-28`.
- Its farm modifiers use building-type modifier types the mod already defines (`common/modifier_type_definitions/cwp_building_modifier_types.txt`: `building_wheat_farm_throughput_add` :1262, rye :937, rice :927, maize :704, millet :714, `building_livestock_ranch_throughput_add` :657). That avoids plan_2's new definitions and plan_3's `bg_agriculture`, which also covers logging (`00_building_groups.txt:309-310`) and subsistence farming.
- Its package count is right: 25 (the first block, `effect_starting_laws_1946_liberal_republic`, sits behind the BOM). It confirms Command Economy appears only in the Soviet package (`00_starting_law_packages.txt:132`).
- It respects the single-writer rule by merging through `gen_agri.py` behind `POLICY_ENABLED`.

Its weak points are the AI control of the Reserve, `occupancy`, and the export-cost read. The amendments below fix them.

plan_2.md is close behind: throwaway tests come first, it reads the poor share per C8, and it costs exports from state reads. plan_3.md finds the most important AI risk (the engine AI will pick Release) but has errors: 24 packages, `strata = poor`. It also defers the legibility layer (journal entry, panel row, event) to phase 10.

#### Amendments to plan_1.md

1. **Revert Release as it happens** (from plan_3.md):
   - Add `on_production_method_changed` (root = building; `common/on_actions/00_code_on_actions.txt:2477-2478`; `reference/vanilla/on_action_scopes.md:640`) calling `cwp_agri_reserve_on_pm_changed`.
   - The handler exits unless `is_building_type = building_strategic_grain_reserve`. If Release is not allowed, it runs `state = { activate_production_method = ... }` to Hold and sends a toast to players.
   - Keep the monthly re-set as the fallback.
   - Reason: Release makes grain from nothing, so under the default `most_profitable` selection (C4) the engine AI will choose it. A monthly reset alone leaks up to a month of free grain each cycle.
   - Register the hook through gen_agri's on_actions writer. Separately, plan_2.md's idea of making the on_actions writer a list that each sub-phase appends to is worth taking, so 7c can merge.
2. **`occupancy` is a trigger, not a value** (`triggers.md:6846`, building scope, comparison). Replace V25 with plan_3.md's stepped staffing value (0.25 / 0.5 / 0.75 / 1 comparisons) in `cwp_agri_reserve_monthly_flow`.
3. **Export Subsidies cost from state reads** (plan_2.md, plan_3.md):
   - Sum over owned states of `sg:grain` production minus consumption, floored at 0. V2 passed for these reads (PROGRESS:47).
   - Multiply by `g:grain.base_price` (`event_targets.md:351`, goods → value) or a constant parameter.
   - Drop `mg:grain.market_goods_exports` and `market.owner`, and with them plan_1's V26.
   - Keep meat out, or add it the same way.
4. **`bg_grain_reserve` needs `always_possible = yes`.** `bg_government` has it (`00_building_groups.txt:509`), and plan_2.md and plan_3.md include it. Keep plan_1's root group with no `economy_of_scale` and no `should_auto_expand`.
5. **Read the poor share with `pop_type_percent_state`** (`triggers.md:7119`, state scope), using stepped comparisons for `peasants` and `laborers`, as C8 asks and plan_2.md does. This replaces the `every_scope_pop` sum, so no pop loop remains at all.
6. **Law safety net** (plan_3.md). The monthly country pass gives any country with no law in `lawgroup_agricultural_policy` State Procurement if it has Command Economy, otherwise Free Agricultural Market. This covers countries released mid-game whatever the engine's fallback is.
7. **Regime change** (plan_3.md). Add `regime_change_min_progressiveness_difference = 50` to the law group [default]. This 1.15.2 field is documented at `common/law_groups/00_laws.txt:5`; without it, regime change never imposes laws in this group.
8. **Export Subsidies also disallow `law_isolationism`** (plan_3.md; the key exists at `common/laws/00_trade_policy.txt:121`) [default].
9. **Procurement standard-of-living modifier.** `building_group_bg_agriculture_standard_of_living_add` also hits loggers (`bg_logging` is a child of `bg_agriculture`). Peasants are named losers in FP 33.2, so that part is acceptable.
   - Either use per-building `_standard_of_living_add` types on the five farms and the ranch [VERIFY they display; check the potential list], or accept it and record it.
   - Child-group reach is likely: vanilla harvest conditions apply `building_group_bg_agriculture_throughput_add` to children (`common/harvest_condition_types/00_harvest_condition_types.txt:34`), and PROGRESS:362 found child groups inherit. Keep V27 as a check, now low risk.
10. **Release gating** [default; note it]. Grain prices are market-wide (C7), so a reserve in an unaffected state of the same market also brings the price down.
    - Recommendation: Release is allowed when the reserve has stock and any state the owner holds in the same market is at Crisis or worse (a middle path between plan_1's state rule and plan_3's country rule).
    - Otherwise keep plan_1's state rule and the literal spec reading ("Crisis unlocks Release").
11. **Hold staffing** (Hold 150 jobs against 500 when active) matches FP's "small upkeep only". But each switch fires or hires 350 people, and the stock overcounts while hiring. The stepped occupancy from amendment 2 covers this. Record it as [default] and have the observer run watch the churn.
12. **The journal entry's model.** Vanilla `common/journal_entries/04_indian_famines.txt` (activated through `possible` on `has_famine`, with relief buttons) is the closest vanilla shape to cite next to tenpo and zaibatsu. Whether `add_journal_entry` can add the same type again after it completed is [VERIFY]. Fallback: `possible`-based activation plus `can_deactivate`.
13. **Optional meat edit** (plan_2.md): `popneed_basic_food` meat `max_supply_share` 0.9 → 0.5 sharpens "meat rises with wealth". [default: leave for phase 12].
    - plan_1's description of the buy packages is a little loose. Luxury food is 1 from wealth 10 to 20, then 6 / 15 / 22 / 32 / 44 from wealth 21 to 25, and luxury only from wealth 30 (`common/buy_packages/00_buy_packages.txt`).
    - The 1 → 1.5 meat weight works out to about 22% → 29% of luxury food's nominal weight. That arithmetic is right.
14. **Script values and the decree hook.** `construction_cost_low` / `construction_cost_medium` exist in vanilla `common/script_values/building_values.txt:5-6` (the folder is not replaced), so drop that [VERIFY]. The decree hook goes in a main-session file: make the shared-file note say so.

#### Errors in the other plans (do not carry over)

- **plan_3.md:**
  - "24 packages" and the grep "= 24" are wrong: 25 `activate_law` lines and 25 packages.
  - `add_radicals_in_state` with `strata = poor` is invalid: the strata are lower, middle and upper (vanilla `events/agitators_events/coup_events.txt:570`, `1848.txt:480`).
- **plan_2.md:** V25 (`state_goods_pricier` through `sg:`) is not new. The mod already uses it: `common/on_actions/cwp_resource_discovery_on_actions.txt:52`, `common/buildings/11_private_infrastructure.txt:378`.

#### Database and engine checks that passed

- **Database keys:**
  - all six law icons exist in vanilla `gfx/interface/icons/law_icons/`, and `building_icons/food_industry.dds` exists;
  - the laws `law_laissez_faire`, `law_interventionism`, `law_agrarianism`, `law_command_economy`, `law_cooperative_ownership` and `law_mercantilism` exist;
  - the eight ideologies are base ideologies of the right IGs (`ig_rural_folk` has `ideology_agrarian`, `ig_devout` has `ideology_pious`);
  - the harvest conditions `drought` and `flood` exist (`00_harvest_condition_types.txt:3`, `:76`);
  - `lawgroup_mining_policy` is at `00_laws.txt:88`, directly before `lawgroup_trade_policy` at :93, so plan_2's "before trade policy" is the same position;
  - no country history sets Command Economy or Cooperative Ownership.
- **Engine names:**
  - triggers: `has_famine` (country, state); `has_harvest_condition` (state_region, so it needs the `state_region` link); `state_goods_pricier` (state_goods); `building_has_goods_shortage`; `has_active_production_method`; `is_building_type`;
  - effects: `activate_production_method` (country, state); `start_building_construction` (state); `add_journal_entry` (country); `post_notification`;
  - modifier types: `state_food_security_add`, `state_mortality_mult`, `state_migration_pull_mult`, `state_migration_quota_mult`, `state_turmoil_effects_mult`, `state_radicals_and_loyalists_from_sol_change_mult`, `state_lower_strata_standard_of_living_add`, `country_prestige_mult`, `country_prestige_add`, `country_expenses_add`, `interest_group_approval_add`;
  - links: `sg`, `mg`, `b`, `level`, `market`, `owner`, `state_region`.

#### New launch tests (named; the main session numbers them)

- **Reserve Release sale:** does a government-funded building's `goods_output_grain_add` sell into the state market, and where does the revenue show? (Fallbacks as in plan_1.md: a government-owned, non-funded building, or Release as `state_food_security_add`.)
- **Reserve revert hook:** does `on_production_method_changed` fire for player, engine-AI and scripted switches, and is a revert from inside it immediate and free of loops?
- **Engine AI reserve choice:** with the script disabled on one AI reserve, which PM does the AI pick in two months? This confirms the "AI picks Release" risk.
- **Export subsidy expense:** does `country_expenses_add` with a multiplier show as its own expense line, scaled as intended? (The decolonization modifiers use it, but scaled by money-amount multipliers.)
- **New law group for released countries:** which law a country released mid-game gets, and whether the safety net acts.
- **Food Crisis journal entry re-add:** the journal entry reopens on a second crisis after completing.
- **Food stage machine end to end:** forced price or drought → Stress → Crisis → Famine, then the modifiers, toasts, event, decree availability, and a screenshot of the panel row.
- **Meat weight shock:** 1946 meat price and shortages after one to two years against the 7b launch; ranch grain demand.
- **`bg_agriculture` standard of living on child groups:** shared with phase 6's open item.

#### Questions for the user

None changes the architecture or is irreversible. All of the following are [default]:
- 1946 laws follow the spec rule (Free Market; State Procurement in the three communist packages, 8 countries). Historical Price Supports for the USA, Canada and France go to phase 12.
- No reserves in 1946 history and no chain step (0 entries).
- The famine popup stays, as AGENTS.md's rule on real choices supports.
- The engine's `has_famine` holds a state at Food Crisis or worse.
- FP's mortality values stay, and phase 12 tunes them.

If the user wants historical 1946 laws now, that is the one item to ask (plan_1.md Q1).

#### Claims I could not confirm

- Revenue and accounting when a funded building has an output (V24-type).
- Whether `on_production_method_changed` fires for scripted changes; how often the engine AI re-evaluates government-building PMs; whether `ai_value` affects them.
- Whether a completed journal entry can be re-added with `add_journal_entry`.
- The engine's default law for a new group in a released country.
- Notification text that names a saved state for a foreign country.
- `g:grain.base_price` working as a value inside a script-value multiplier.
- Display formatting of the per-building `_standard_of_living_add` types; whether a root `category = rural` group without `land_usage` takes no arable land (7b's `bg_irrigation` precedent, untested in game).
- The facts in player text: the CAP of 1962, US price supports, India's Food Corporation of 1965, procurement famines, and the IPC stage names (Stressed / Crisis / Famine, which I believe are correct).

## The chosen plan

### Phase 7d plan: Agricultural Policy, the Strategic Grain Reserve, food security and famine, meat demand

#### 1. Summary

Phase 7d adds six things:
- **The law group** `lawgroup_agricultural_policy` with four laws. It follows phase 1's Mining Royalties pattern: one idempotent patcher sets the law group, the stances on one base ideology per interest group, and a starting law in all 25 starting-law packages. All 138 country histories call one of those packages, so every country gets a 1946 law in this phase.
- **The Strategic Grain Reserve.** It is government-funded and has 500 jobs. Its Operation PMG holds Stockpiling (buys 20 grain a level), Holding Stocks and Releasing Stocks (sells 20 grain a level). The stock is the state variable `cwp_agri_grain_stock`. A monthly state pass is the authority over the PM (V18): it applies the law's automatic rules, plays the AI's rule, returns Release to Hold when the stock is empty or there is no Food Crisis, and caps the stock.
- **A monthly food-security pass** on each state, as spec 6.3 and C7 give it: Normal, Food Stress, Food Crisis, Famine. It works from `sg:grain` / `sg:groceries` `state_goods_pricier` bands, consecutive-month counters, a drought or flood in the state region, and the share of Peasants and Laborers.
  - The share is computed only when a state reaches Crisis, then yearly while it stays there, so no monthly pop loop.
  - The engine's own famine (`has_famine`) holds a state at Food Crisis or worse.
  - Stage static modifiers carry the effects. Country effects cover interest-group approval and prestige.
- **What the player sees and can do:**
  - a journal entry added from script while a state is in Food Crisis or Famine;
  - a famine event with three real choices;
  - notifications;
  - a Food Security row on the state panel;
  - vanilla's Emergency Relief decree opened to Crisis states through a hook.
- **The meat weight** in `popneed_luxury_food` goes up, so meat (and through 7a's ranch inputs, grain) takes a larger share of spending as standard of living rises.
- **No 1946 history change.** Reserves are built by the AI bootstrap and by players.

Everything is generated by a new `tools/gen_agri_policy.py`, called from `gen_agri.py` behind a `POLICY_ENABLED` switch. That keeps one writer for each of `cwp_agri_parameters.txt`, `cwp_agri_on_actions.txt` and `cwp_agri_l_english.yml`, which `gen_agri.py` rewrites in full.

#### 2. Object list

**Goods:** none new. Read: `grain`, `groceries`, `meat` (exports).

**Building group** (hand edit tagged `# cwp_agri hook` in `common/building_groups/00_building_groups.txt`):
- `bg_grain_reserve` [spec 5.2].
- Fields: root group, `category = urban`, `lens = agriculture`, `is_government_funded = yes` [spec], no `economy_of_scale`, `urbanization = 200`, `infrastructure_usage_per_level = 0.5` [default].
- It is a root group so it does not inherit `bg_government`'s urbanization of 2350 or its economy of scale.

**Building** (`common/buildings/cwp_agri_grain_reserve.txt`, generated):
- `building_strategic_grain_reserve` [spec 5.3, FP 33.3], group `bg_grain_reserve`.
- No `ownership_type` (phase 2: the engine requires that for government-funded buildings).
- `city_type = city`, `levels_per_mesh = 50`, `required_construction = construction_cost_low` [default; check the key exists].
- No technology lock [default].
- Icon `building_icons/food_industry.dds` (reused) [default].
- `production_method_groups = { pmg_grain_reserve_operation }`.
- Buildable under every law (FP 33.3: Release may happen under every law).

**PMG and PMs** (`cwp_agri_grain_reserve.txt` in both PM folders, generated; one constant `RESERVE_FLOW = 20` feeds the PMs and `cwp_agri_param_reserve_flow`):

| PM | Jobs per level | Goods | `ai_value` |
|---|---|---|---|
| `pm_grain_reserve_hold` (first, default) | laborers 100, clerks 50 [default: a caretaker staff, V3/V20 need jobs] | none | high, so the engine AI's default is Hold |
| `pm_grain_reserve_stockpile` | laborers 350, clerks 150 [FP "~500: Laborers, Clerks"] | `goods_input_grain_add = 20` [FP] | low |
| `pm_grain_reserve_release` | 350 / 150 | `goods_output_grain_add = 20` [FP] | low |

The Release text says: "Only while the reserve holds grain and the state is in Food Crisis or Famine; otherwise it returns to Hold at the next monthly check."

**Laws** (`common/laws/00_agricultural_policy.txt`, generated; the folder's numbered style, as `00_mining_policy.txt`):

| Law | Icon (reused) | Modifier [FP 33.2 values] | Restrictions and AI weight [default] |
|---|---|---|---|
| `law_free_agricultural_market` (first in file, so it is the engine's fallback [VERIFY]) | `laissez_faire.dds` | none | `disallowing_laws = { law_command_economy }`; +500 under Laissez-faire |
| `law_price_supports` | `agrarianism.dds` | `building_{wheat,rye,rice,maize,millet}_farm_throughput_add = 0.05`, `building_livestock_ranch_throughput_add = 0.05`; automatic stockpiling (script) | +300 under Agrarianism |
| `law_state_procurement` | `collectivized_agriculture.dds` | farm and ranch throughput −0.10; `building_group_bg_agriculture_standard_of_living_add = -1` (fallback for "farm wages −20%": spec V12/E23 says SoL by strata); `building_group_bg_manufacturing_standard_of_living_add = 1` ("cheap food for cities") [VERIFY V27]; automatic stockpiling (script) | +750 under Command Economy or Cooperative Ownership |
| `law_export_subsidies` | `mercantilism.dds` | farm and ranch throughput +0.05; the monthly cost modifier (below) | `disallowing_laws = { law_command_economy }`; +200 under Interventionism |

- Progressiveness: 0 / 25 / 75 / 25 [default].
- Farm groups are named by building type (dynamic `building_<type>_throughput_add`), so subsistence buildings under `bg_agriculture` are not affected and the phase 6 question of whether group modifiers reach child groups is avoided.
- Hook in `common/laws/00_economic_system.txt`: `law_command_economy` `disallowing_laws` gains `law_free_agricultural_market` and `law_export_subsidies` (both directions, the phase 1 pattern) [FP 33.2, 37.1].

**Law group** (`common/law_groups/00_laws.txt`, hook): `lawgroup_agricultural_policy = { law_group_category = economy ideological_opinion_impact = 1.0 }`, inserted after `lawgroup_mining_policy`.

**Interest-group stances** [FP 37.2 sets the preferred law; the other stances are default]. One base ideology per IG, the phase 1 choice. Stances are listed for Free Market / Price Supports / State Procurement / Export Subsidies:

| IG | Ideology | Stances |
|---|---|---|
| Trade Unions | `ideology_proletarian` | disapprove / neutral / approve / disapprove |
| Intelligentsia | `ideology_liberal` | approve / disapprove / disapprove / neutral |
| Industrialists | `ideology_plutocratic` | approve / disapprove / strongly_disapprove / approve |
| Petty Bourgeoisie | `ideology_cwp_small_proprietors` | neutral / approve / disapprove / neutral |
| Landowners | `ideology_cwp_commercial_landowners` | neutral / approve / strongly_disapprove / approve |
| Devout | `ideology_pious` | neutral / approve / disapprove / neutral |
| Rural Folk | `ideology_agrarian` | disapprove / strongly_approve / strongly_disapprove / neutral |
| Bureaucrats | `ideology_statist` | disapprove / neutral / approve / neutral |
| Armed Forces | – | none (FP "–") |

**Static modifiers** (`common/static_modifiers/cwp_agri_food_modifiers.txt`) [spec 5.6 names]:

| Modifier | Scope | Effect |
|---|---|---|
| `cwp_agri_food_stress` | state | `state_lower_strata_standard_of_living_add = -1` [FP] |
| `cwp_agri_food_crisis` | state | `state_mortality_mult = 0.10`, `state_migration_pull_mult = -0.25`, lower strata SoL −1 [FP; −0.25 and the SoL are default] |
| `cwp_agri_food_famine` | state | `state_mortality_mult = 0.30`, `state_migration_pull_mult = -0.5`, lower strata SoL −1 [FP; −0.5 default] |
| `cwp_agri_food_unrest` | IG | `interest_group_approval_add = -1`, applied to `ig:ig_rural_folk` and `ig:ig_trade_unions` with multiplier = the country's worst stage (1 to 3) [FP gives −1 at Stress; the scaling is default] |
| `cwp_agri_famine_country` | country | `country_prestige_mult = -0.05` while any state is in Famine [default] |
| `cwp_agri_export_subsidy_cost` | country | `country_expenses_add = 1` (the mod's pattern in `cwp_decolonization_africa_modifiers.txt`), applied with multiplier = (grain + meat market exports) × base cost × `cwp_agri_param_export_subsidy_rate` (0.2) [default]; shows as its own expense line (FP 38) |
| `cwp_agri_food_aid`, `cwp_agri_famine_relief` (state), `cwp_agri_food_aid_appeal` (country), `cwp_agri_famine_denial` (country) | | Event outcomes, below |

Radicals are added once, when a stage is entered: Crisis `add_radicals_in_state = { strata = lower value = 0.05 }`, Famine 0.10 [FP "radicals", "turmoil"; values default].

**Script values** (`cwp_agri_parameters.txt`, through `gen_agri.PARAMS` merged from `gen_agri_policy.PARAMS`), `cwp_agri_param_<name>`:
- Stage thresholds and timers: `food_stress_pricier` 0.2, `food_crisis_pricier` 0.4, `food_famine_pricier` 0.6, `food_stress_exit` 0.2, `food_crisis_exit` 0.2, `food_famine_exit` 0.4; months `food_stress_in` 3, `food_crisis_in` 3, `food_famine_in` 6, `food_stress_out` 3, `food_crisis_out` 3, `food_famine_out` 6 [C7, FP 34.2].
- `food_famine_poor_share` 0.4 [FP].
- Reserve: `reserve_flow` 20 [FP], `reserve_weeks_per_month` 4.33, `reserve_capacity_weeks` 52.
- Automatic stockpiling: `ps_stockpile_pricier` 0 (at or below base [FP]), `ps_stop_pricier` 0.1 (hysteresis), `sp_stockpile_max_pricier` 0.2, `fm_ai_stockpile_cheaper` 0.2.
- AI bootstrap: `ai_reserve_share` 0.05 (a state's reserve target is 5% of its grain consumption / 20).
- Export subsidy: `export_subsidy_rate` 0.2.
- Events: `famine_relief_cost_per_head` (event option b), `famine_event_cooldown_years` 5.
- Everything not marked [FP] is [default].

`common/script_values/cwp_agri_food_values.txt`:
- `cwp_agri_state_poor_share` (an `every_scope_pop` sum of peasants and laborers over `state_population`, the phase 6 `cwp_econ_rural_share` pattern);
- `cwp_agri_reserve_capacity`, `cwp_agri_reserve_monthly_flow` (level × flow × weeks × occupancy [VERIFY V25]);
- `cwp_agri_export_subsidy_mult`, `cwp_agri_ai_reserve_target`, `cwp_agri_country_worst_stage`.

**Scripted triggers** (`cwp_agri_food_triggers.txt`):
- **`cwp_agri_state_harvest_shock`.** State scope: `state_region = { OR = { has_harvest_condition = drought has_harvest_condition = flood } }`. **This is the named interface for 7f**, which extends it (heatwave, locusts and so on) without touching the stage machine.
- `cwp_agri_food_price_at_least` (taking `$P$`: grain or groceries `state_goods_pricier >= $P$`, with `sg:x ?=`) (revised 2026-11-29, Q13: grain and groceries both, a good with no state entry not counting against it).
- `cwp_agri_food_stage_at_least_crisis`.
- `cwp_agri_reserve_may_release`.
- Each player-facing trigger wrapped in a `custom_tooltip`.

**Scripted effects** (`cwp_agri_food_effects.txt`):
- `cwp_agri_food_security_monthly` (state);
- `cwp_agri_reserve_monthly` (state, only where `has_building = building_strategic_grain_reserve`);
- `cwp_agri_food_country_monthly` (country);
- `cwp_agri_ai_grain_reserve` (country, yearly, AI only);
- `cwp_agri_food_enter_stage` / `_leave_stage` helpers.

**Stage machine** (monthly, every state):
- Counters, as state variables that exist only while non-zero, so saves stay small: `cwp_agri_food_up20`, `up40`, `up60` (consecutive months with grain or groceries at or above 20/40/60% over base;(revised 2026-11-29, Q13: grain and groceries both, a good with no state entry not counting against it) and `cwp_agri_food_dn20`, `dn40` (months below the exit level).
- Stage `cwp_agri_food_stage` (0 to 3; spec 5.7's `cwp_agri_food_stage_months` is replaced by these counters [default]).
- Going up:
  - Stress when up20 ≥ 3.
  - Crisis when up40 ≥ 3, or Stress plus `cwp_agri_state_harvest_shock`, or the engine's `has_famine = yes`.
  - Famine when up60 ≥ 6 and the poor share ≥ 0.4.
  - A state may jump stages if several conditions hold at once.
- Going down: Famine to Crisis when dn40 ≥ 6; Crisis to Normal when dn20 ≥ 3 (Crisis's exit level equals Stress's, so stepping through Stress would count the same months twice) [default]; Stress to Normal when dn20 ≥ 3. A state held by the engine's `has_famine` never leaves Crisis.
- On each change: swap the modifier; store `cwp_agri_food_band` (20/40/60) and the months for the tooltip; post a notification to a player owner; the radicals on entry.
- On entering Famine: save the scope, `trigger_event` `cwp_agri_food.1` for the owner (once per cooldown), and notify every other player country (FP).
- When Crisis begins: the poor share is computed and stored, then refreshed yearly while Crisis or Famine lasts.

**Reserve pass** (monthly, states with the building):
- Read the active PM through `b:building_strategic_grain_reserve` with `has_active_production_method`.
- Stockpiling: stock += flow, capped at capacity; at the cap, switch to Hold.
- Releasing: stock −= flow; at 0 or below, set 0 and switch to Hold.
- Release active without stock, or while the stage is below Crisis: switch to Hold and notify the player.
- Under Price Supports (player and AI alike, as a law effect): Stockpile while grain is at or below base, the stage is Normal and the stock is under capacity; Hold above +10%.
- Under State Procurement: Stockpile while the stock is under capacity, the stage is Normal and grain is under +20%.
- AI only: Release whenever the stage is Crisis or worse and stock remains (FP 39); under Free Market or Export Subsidies, Stockpile when grain is at least 20% below base, otherwise Hold.
- Every switch uses `activate_production_method = { building_type = ... production_method = ... }` at state scope [GAME]. It is repeated every month, so an engine AI reversal lasts at most a month (V18).

**Country monthly pass:**
- IG unrest by worst stage; famine prestige;
- the export subsidy multiplier (market owner only: `market.owner = root` [VERIFY]);
- `add_journal_entry = { type = je_cwp_agri_food_crisis }` when a state is at Crisis or worse and the entry is not open;
- `cwp_agri_food_worst_state` saved as a variable for the entry's status line.

**Yearly AI bootstrap** (the 7b pattern):
- Applies to AI countries under Price Supports or State Procurement with no reserve under construction.
- In the most populous incorporated state whose reserve level is under `cwp_agri_ai_reserve_target`, it runs `start_building_construction = building_strategic_grain_reserve`.
- This is construction, not a PM choice, so V18 does not apply.

**Journal entry** (`common/journal_entries/cwp_agri_journal_entries.txt`): `je_cwp_agri_food_crisis`, group `je_group_internal_affairs`.
- Pattern 1 plus 9 of `je-design-patterns.md` (a condition checklist under pressure; modelled on vanilla `07_tenpo_crisis.txt` and `07_zaibatsu.txt`).
- `complete`: no state in Food Crisis or Famine (a `custom_tooltip`).
- Its `_reason` is in the country's voice. `status_desc`: "[worst state]: Famine" or "Food Crisis".
- The description lists what helps: Release the reserve, import, the Emergency Relief decree, irrigation and high-yielding seeds.
- No bar and no buttons. It is added from script, so it reopens on the next crisis.

**Event** (`events/cwp_agri_food_events.txt`), `cwp_agri_food.1` "Famine in [state]". Three options [default]:
- (a) Appeal for international food aid: the state gets `state_food_security_add = 0.15` and `state_mortality_mult = -0.1` for 12 months; the country gets `cwp_agri_food_aid_appeal` (prestige −10%, 5 years, decaying).
- (b) Fund emergency relief: treasury −(cost per head × state population, rounded in a `custom_tooltip`); the state gets food security +0.10 and mortality −0.1 for 12 months.
- (c) Deny the famine and keep up deliveries: no cost; Intelligentsia and Rural Folk approval −2 for 5 years (`cwp_agri_famine_denial`); no relief.
- AI weights: (b) when reserves cover twice the cost, (a) otherwise, (c) rarely and more often under single-party governments.

**Notifications** (`common/messages/cwp_agri_messages.txt`, the `cwp_mine_messages.txt` pattern): `cwp_agri_food_stage_entered`, `cwp_agri_famine_abroad`, `cwp_agri_reserve_returned_to_hold`, `cwp_agri_reserve_release_possible`.

**On_actions** (generated `cwp_agri_on_actions.txt`, extended): `on_monthly_pulse_state` (`cwp_agri_on_monthly_state`), `on_monthly_pulse_country`, plus the existing yearly entries.

**Technologies, game rules:** none.

**Text:**
- Every key above goes into `cwp_agri_l_english.yml` through `NEW_TEXT`: laws and their descriptions, law group, building, PMG, PMs, modifiers, the journal entry (`_reason`, status, conditions), event `.t/.d/.f/.a-c`, notifications, tooltips, the state-panel row.
- American spelling.
- Terms: Price Supports, State Procurement, Export Subsidies, buffer stocks, Food Crisis, Famine (the IPC names "Stressed", "Crisis" and "Famine" back the stage names), food aid.

#### 3. Changes to existing objects; 1946 history

All are hook-tagged `# cwp_agri hook (phase 7d)` and applied idempotently by `gen_agri_policy.patch_shared()` (asserts, as with 7b's dam line):
1. `common/law_groups/00_laws.txt`: the group.
2. `common/ideologies/*`: 8 stance blocks (the `add_mining_policy.py` logic, reused).
3. `common/scripted_effects/00_starting_law_packages.txt`, one line in each of the 25 packages [spec 5.5]:
   - `law_state_procurement` in `effect_starting_laws_1946_soviet_socialist_republic`, `_peoples_democracy` and `_chinese_communist_base_area` (the same three as Mining Royalties; they cover 8 countries);
   - `law_free_agricultural_market` in the other 22 packages.
   - Command Economy appears only in the soviet package, which gets State Procurement, so no package contradicts the disallow.
4. `common/laws/00_economic_system.txt`: two disallow lines.
5. `common/building_groups/00_building_groups.txt`: `bg_grain_reserve`.
6. `common/pop_needs/00_pop_needs.txt`, `popneed_luxury_food` meat entry: weight 1 → 1.5, `min_supply_share` 0.1 → 0.2; `popneed_basic_food` unchanged [default; FP 32, spec 3.1]. Why:
   - Engine weights do not vary with wealth. `luxury_food` replaces `basic_food` in the buy packages from wealth 25 to 30 (basic 77 and luxury 44 at wealth 25; luxury only from 30).
   - So a higher meat weight in luxury food is how "meat's share rises with SoL" can be done.
   - Meat's nominal share of luxury food goes from about 22% to about 29%. Ranches buy grain from 7a, so grain demand grows faster than population.
7. `common/decrees/zz_vanilla_decrees.txt` (main session, inside the existing `REPLACE:decree_emergency_relief`): add `cwp_agri_food_stage_at_least_crisis = yes` to its `state_trigger` OR.
8. `tools/gen_econ_yearly.py`: `bg_grain_reserve` added to SECTORS `services`, then rerun. The urbanization debug picks the group up by itself because it has its own value.
9. `tools/gen_state_overview.py` → `gui/states_panel.gui` (main session): a Food Security row under Rural Development.
   - It shows the stage, and the reserve stock in weeks of release where one exists.
   - Tooltip: price band and months, poor share, harvest shock, the law's rule.
10. The `cwp_agri_debug.1` event (generated): `CWP_AGRI_FOOD` lines per state (stage, counters, stock, PM) and per country (law).

**1946 history and state regions:** no change and no chain step [default]. No reserves are placed: FP 33.3 names none, the performance rule (CLAUDE.md 5.7) favours fewer entries, and the AI bootstrap builds them in year one under State Procurement. History entries added: 0.

#### 4. Generators and order of work

1. **Start.** Merge `origin/CWP2`; if history changed, move the pristine commit and rerun the chain. Record the 7d start commit. *Check: clean tree; `chain.py --dry` writes nothing.*
2. **Inventory.** Grep the mod and vanilla for the new keys (none found today: checked `price_supports`, `grain_reserve`, `agricultural_policy`, `state_procurement`); list the vanilla readers of `has_famine` (`alert_types/00_alert_types.txt`, `decrees`, Japan buttons). *Check: list in PROGRESS.*
3. **`tools/gen_agri_policy.py`.**
   - Tables: LAWS, STANCES, PACKAGES_SP, RESERVE_PMS, STAGES, MODIFIERS, PARAMS, TEXT.
   - Builders return `{path: text}`, plus `patch_shared(mod)`.
   - `gen_agri.py` gets `POLICY_ENABLED = True`: it merges files, NEW_TEXT, PARAMS and on_actions, and runs an employment check over the reserve PMs (every PM at least 50 of each pop type it lists).
   - *Check: `gen_agri.py --mod . --dry` prints the law table, stances, packages "25 of 25 (SP 3, FM 22)", the reserve PM table and its employment line; a second real run changes nothing.*
4. **Database objects:** law group, laws, building group, building, PMG and PMs, modifiers. *Check: `check_mod.py common/laws common/law_groups common/ideologies common/buildings common/building_groups common/production_methods common/production_method_groups common/static_modifiers` gives 0 findings.*
5. **Script:** values, triggers, effects, on_actions, journal entry, event, messages, debug lines. *Check: `check_mod.py common/script_values common/scripted_triggers common/scripted_effects common/on_actions common/journal_entries common/messages events` gives 0.*
6. **Shared hooks** (items 3.1 to 3.8), then rerun `gen_econ_yearly.py`. *Check: `git diff` shows only tagged lines; the yearly generator's diff only adds `bg_grain_reserve`.*
7. **State panel row** (`gen_state_overview.py`, rerun). *Check: diff limited to the new row.*
8. **Key check:** every new key has text; every reference resolves (techs, goods, icons, IGs `ig_rural_folk` and `ig_trade_unions`, laws). Then `check_doc_facts.py`; update `.claude/rules/politics.md` (25 mod law groups; the new group), `economy.md` (building, reserve), PROGRESS ([default] rows, shared files, Launches 19, V24 to V27, unchecked facts). *Check: the missing-keys script prints 0.*
9. **Independent review sub-agent** on `7d-start..HEAD`, then fixes. Then the user's launch (6) and status `launched`, then `checkpoint pending`.

#### 5. Hooks for later sub-phases, and what 7d must not create

| Phase | 7d leaves | 7d must not create |
|---|---|---|
| 7c | nothing needed; the stage machine does not read soil | soil, land loss, projects |
| 7e | Agricultural Policy as a separate group; State Procurement's SoL and throughput are separate from land-reform transition shocks | Farm Organisation PMG, transition shocks, land-law locks |
| 7f | `cwp_agri_state_harvest_shock` (extend the condition list), `cwp_agri_food_stage` (state, 0 to 3), the poor-share value | per-crop harvest modifiers, warming, drought chance (V4 still untested) |
| 7g | the reserve and the stages are what megaprojects relieve | megaprojects |
| Phase 10 | the `cwp_agri_food_*` variables for alerts; the debug lines | a Food Stress alert in `alert_types` (FP 40); `country_can_impose_same_lawgroup_agricultural_policy_in_power_bloc_bool`; fuller AI law weights; AI reserve sizing beyond the bootstrap; the "feed the nation" optional journal entry (FP 40); IG reactions to reserve spending; AI export-strategy goods stances |
| Phase 12 | – | 1946 law exceptions (USA and others), 1946 reserves, threshold and meat calibration |

#### 6. Acceptance checks

**Commands:**
- `python ".claude/tools/check_mod.py" common localization/english/cwp events gui/states_panel.gui`: 0 findings in touched paths.
- `python docs/economy-rebuild/tools/gen_agri.py --mod . --dry`: packages 25 of 25; stances 8; reserve employment minimum ≥ 50; the rerun is idempotent.
- `grep -c "lawgroup_agricultural_policy" common/ideologies/*.txt` sums to 8; `grep -c "law_state_procurement\|law_free_agricultural_market" common/scripted_effects/00_starting_law_packages.txt` gives 25.
- `grep -rn "cwp_agri hook (phase 7d)"` lists exactly the hooks of section 3.
- `chain.py --mod . --pristine 16f95f818 --dry` writes nothing (no history change).

**Launch for the user** (Launches 19; commit after the review):
1. 1946 as the USSR and as India, one month each. `error.log` has no new lines over the 7b baseline; lines naming `agricultural_policy`, `price_supports`, `state_procurement`, `export_subsidies`, `grain_reserve`, `cwp_agri_food`, `luxury_food` or `states_panel` come from 7d.
2. Politics panel: an Agricultural Policy group with four laws, stances on the IGs as tabled. The USSR on State Procurement, India on Free Market. Under Command Economy, Free Market and Export Subsidies are greyed out.
3. Build menu: Strategic Grain Reserve. Build one (console or the debug event `cwp_agri_debug.2`, which creates a 5-level reserve with a stock of 1,000 in the capital). Expect:
   - On Stockpile it buys grain and shows under Goods for Government Buildings.
   - Under Price Supports, at or below base, it switches to Stockpile by itself.
   - Release without a crisis returns to Hold the next month, with a notification.
   - **V24:** with a forced Crisis (debug event sets the stage), Release raises state grain supply by about 100 a week, and you report where the revenue goes.
4. Force grain dear (debug event: `cwp_agri_food_stage` and the counters) or play to a drought: the Food Stress or Food Crisis modifier, the journal entry, the Food Security row and tooltip, the Emergency Relief decree available in the state. Screenshot.
5. Famine event: three options, effects as listed.
6. Meat price in a rich market after a month (expected up a little) and ranch grain demand.

**Observer run** (with the 7 checkpoint): states per stage per year (Famine should be rare, in drought years and poor peasant states); AI reserves built and their stock; reserve spending under State Procurement; export-subsidy cost against expenses; AI law distribution over time; meat and grain prices; ranch levels; `rss_mb` and run time (one monthly pass over states; the poor-share pop loop only in Crisis states).

#### 7. Risks and open questions

**For the user:**
- **Q1.** The spec 5.5 rule gives the USA (parity supports and Commodity Credit Corporation stocks since the 1930s), Canada (Wheat Board) and France Free Market in 1946. Give a few countries Price Supports or State Procurement now, or leave it to phase 12? [default: the spec rule]
- **Q2.** Place 1946 reserves (Soviet state reserves, US stocks) through a chain step? [default: none]
- **Q3.** Famine mortality +30% comes on top of the engine's own starvation mortality (FP 34.1). Keep the FP values or halve them? [default: keep, phase 12]

**[default] decisions:** every number not marked [FP]; Release gated to Crisis or worse (spec 6.3); Crisis exits straight to Normal; engine famine holding at least Crisis; automatic stockpiling under State Procurement; the AI rules; the event options; the panel row now rather than in phase 10; root `bg_grain_reserve`; icons; law files in the folder's numbered style.

**Risks:**
- A government-funded building's goods output (Release) may not be sold, or may pay the treasury oddly (V24).
- A player can pick Release by hand at any time: the revert happens at the next monthly pass.
- The stock is approximated from occupancy (V25).
- The meat-weight change is a world shock on 1946 prices.
- Price-based stages flag rich food-importing states when grain is dear across a whole market; the poor-share rule guards only Famine. Watch Stress counts in Western Europe.
- Export subsidies cost money for only +5% throughput: the AI may never pick them.

#### 8. Assumed or not confirmed

**Launch tests:**
- **V24:** a government-funded building's `goods_output_grain_add` is sold into the state market. Fallback A: a non-funded group with government ownership (`create_building` with `add_ownership country`) and `subsidized = yes`. Fallback B: Release becomes `state_food_security_add` through a state modifier.
- **V25:** `occupancy` reads as a value. Fallback: stepped comparisons (0.25 / 0.5 / 0.75 / 1) or assume 1.
- **V26:** `mg:grain.market_goods_exports` reads as a value (V2 tested only state reads), and `market.owner`. Fallback: stepped export bands.
- **V27:** `building_group_bg_agriculture/bg_manufacturing_standard_of_living_add` reaches child groups (phase 6 has the same open question). Fallback: one line per child group or building type.

**Other [VERIFY] items:**
- The engine's choice of law for a country released mid-game with no law in the new group (it is expected to take the first one).
- `add_radicals_in_state` with `strata = lower` (vanilla `coup_events.txt` uses it).
- `add_journal_entry` from a monthly pass.
- `trigger_event` with a saved state scope in the famine event.
- `construction_cost_low` exists.
- The reused icon paths (`law_icons/laissez_faire|agrarianism|collectivized_agriculture|mercantilism.dds`, `building_icons/food_industry.dds`) exist in vanilla 1.15.2 (seen in the vanilla folder).

**[GAME] (checked in the reference):**
- `state_goods_pricier`, `has_harvest_condition`, `has_famine` (state), `state_food_security_add`, `state_lower_strata_standard_of_living_add`, `state_mortality_mult`, `state_migration_pull_mult`, `country_prestige_mult`, `country_expenses_add`, `interest_group_approval_add`;
- `activate_production_method` (state), `start_building_construction`, `b:`, `sg:`, `mg:`, `level`, `has_active_production_method`, `on_monthly_pulse_state` / `_country`.

**Facts in player text not checked against a source:** the FP 33.1 history (CAP 1962, US farm bills, Soviet and Chinese procurement, the Food Corporation of India 1965); the IPC stage names; "procurement famines"; any example in the famine event text.
