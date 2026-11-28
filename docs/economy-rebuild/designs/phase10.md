# Phase 10: politics, AI and interface (design note)

FP 37 (politics), 38 (budget), 39 (AI), 40 (what the player sees) for phases 1 to 9. Written 2026-11-28. Inventory: `phase10_inventory.md`. Three `Plan` agents drafted independently from one brief; a judge that wrote none of them chose plan 1 and listed 13 amendments, folded in below (the drafts were kept in the session scratchpad and are not in the repo). Everything not marked [FP] is `[default]`.

## 1. Scope

**Built**

| # | Item | FP |
|---|---|---|
| 1 | IG stances on health, education and policing, the two Mixed laws included; Rural Folk against collectivization | 37.2 |
| 2 | Law restrictions: Command Economy and Cooperative Ownership rule out Private Health Insurance and Private Schools; Theocracy weights the AI towards Religious Schools | 37.1 |
| 3 | Devout pop weight under Religious Schools follows education funding | (phase 2 default) |
| 4 | AI funding preference: `ai_value` gradient on the 27 funding PMs, peaking at 100% | 39 |
| 5 | A law change clamps funding into the new range, with a toast and an alert | 40 |
| 6 | Underfunded services cost approval with the groups that back the law (yearly) | 37.3 |
| 7 | Census lines for the observer run (`CWP_P10_FUND`, `CWP_P10_IG`) and a debug event | – |
| 8 | Provider AI: strategy weights, a yearly fallback that starts government construction | 39 |
| 9 | Emergency Hospital Programme and Emergency School Building Programme decisions | 40 |
| 10 | Interface: allowed funding range in the three service tooltips; Apply to All States; Economic Stage item with sector shares | 40 |
| 11 | Five alert types: public services short, funding changed by law, food stress, farmland at risk, megaproject stage ready | 40 |
| 12 | Journal entry "Universal Health Coverage" | 40 |
| 13 | Megaprojects on a budget line of their own, apart from Land Projects | 38 |
| 14 | HYV warning (V22); SEZ AI chance doubled under the export strategies | 39 |

**Deferred**
- Budget-sensitive AI funding (FP 39 "raise in surplus, cut in deficit"): 10b or phase 12, decided by item 7's census. Two carriers on the table: a yearly state modifier on service inputs (`goods_input_<svc>_mult`, defined in the mod but untested) or a hidden "AI funding posture" law group (a new law group; the user's call).
- University focus AI (10b, from the census; a scripted pass would meet V18). AI mine exploration off the PM (phase 12). Licence AI pass (after V44). Megaproject AI fallback (after V40). Grain Reserve PM fix (after V30).
- Journal entries Universal Literacy (literacy drifts towards uncalibrated education access, PROGRESS open notes), Structural Transformation (sector shares uncalibrated), Feed the Nation (famine from prices alone in India): phase 12.
- Per-PM funding descriptions, a weekly spend line; fertilizer and export goods stances; land-law AI for a running shock; soil and climate JEs; IG stances on megaprojects; the power-bloc law bool; the mine pollution exception; HYV and mechanization AI (the engine chooses them by profit; the observer run checks).

**Dropped**
- Three public-service budget lines (and a Grain Reserve line): V3 shows the Urban Center's purchases are the engine's "Goods for Government Buildings"; a scripted line would count them twice. O4's fallback holds: the engine line is the one line.
- Map modes: vanilla map modes are coloured by code (`map_modes.md` documents icon, fog and sound only). V16 closed "no".
- AI gold output rule: V18 found 53 of 53 AI precious metals mines on Market output already.

## 2. Design

### 2.1 Stances (FP 37.2)

Carriers are chosen so the drift events (`events/cwp_ideology_drift_events.txt`, which can remove `proletarian`, `cwp_religious_social_solidarity` and `paternalistic`) take a stance away only with an ideology change the player sees. Every block lists every law of its group. SA strongly approve, A approve, N neutral, D disapprove, SD strongly disapprove.

| IG → carrier | Health: none / basic / universal / mixed / private | Education: none / religious / private / public / mixed | Policing: none / local / dedicated / militarized |
|---|---|---|---|
| Trade Unions → `proletarian` | D / N / A (kept) / N / D | SD / D / D / SA / N | N / A / A / D |
| Intelligentsia → `cwp_professional_managerial` | D / N / A / A / N | existing, plus mixed N | N / N / A / D |
| Industrialists → `cwp_organized_employers` | N / N / D / A / A | N / N / A / N / A | D / N / A / N |
| Petty Bourgeoisie → `cwp_small_proprietors` | N / N / D / A / A | N / N / A / N / A | (patriotic) |
| Landowners → `cwp_commercial_landowners` | A / A / D / N / N | N / A / A / D / N | – |
| Landowners → `paternalistic` (Landowners only) | – | – | local A → N, militarized N → A |
| Devout → `pious` | existing, plus mixed A | existing, plus mixed N | N / A / N / N |
| Armed Forces → `cwp_security_establishment` | N / A / N / N / N | N / N / N / A / N | (patriotic) |
| Rural Folk → `cwp_cooperative_agrarianism` | N / A / A / N / D | existing, plus mixed N | N / A / N / N |
| Bureaucrats → `state_paternalism` | existing, plus mixed A | existing, plus mixed N | (statist) |

`agrarian`: `law_collectivized_agriculture` strongly disapprove (Rural Folk; FP 35, phase 7e note).

### 2.2 Restrictions (FP 37.1)

`law_command_economy` and `law_cooperative_ownership` gain `law_private_health_insurance` and `law_private_schools` in `disallowing_laws`; the two private laws mirror it. `law_religious_schools` `ai_enact_weight_modifier` +150 under `law_theocracy`; Private Schools −100 under it (No Schools has `ai_will_do = no`, so no weight). No 1946 country or law package holds a now-forbidden pair (judge's scan); the generator re-checks and fails loudly if one appears.

### 2.3 Devout weight

`cwp_devout.txt`: the fixed ×1.25 under Religious Schools becomes `1 + 0.25 × min(1, education effective funding)`, 1.25 where the variable is missing.

### 2.4 AI funding preference (FP 39)

`ai_value` on the funding PMs: step 0 → 1, 25 → 10, 50 → 100, 75 → 1,000, 100 → 10,000, 125 → 3,000, 150 → 300, 175 → 30, 200 → 3. The law already removes steps outside its range, so the preferred step is the allowed one nearest 100% (Private 75%, No Public 0%). The phase 3 observer test saw the AI raise British education to about 150% (PROGRESS session log 2026-11-24): the risk is overspending, which the gradient is meant to curb. Deviation from FP 39: the step does not follow the budget (deferred). Whether the AI weighs `ai_value` against cost is unknown (V45: the census decides).

### 2.5 Law change clamps funding (FP 40)

`on_law_activated` (root = law, `owner` = country; the route phase 7e tested), only for the 14 service laws, only after the start (global variable set by `on_game_started`). For each state with an Urban Center: read last month's stored step (`var:cwp_econ_<svc>_step`, the live PM if none; the engine may already have moved an invalid PM to the first method, V22), clamp it into the new law's range, `activate_production_method` at state scope. For a player: toast "Funding Changed by Law" and variable `cwp_econ_funding_reset_<svc>` for 90 days (alert).

### 2.6 Underfunding and approval (FP 37.3)

Yearly, `on_yearly_pulse_country`, one loop over the country's incorporated states. Per service, the law's promise (parameter): Universal, Public Schools, Dedicated Police 1.0; Mixed, Militarized Police 0.75; Basic, Religious Schools, Local Police 0.5; Private and the "No" laws 0 (no check). Population share of states where funding × coverage (reach left out after the review: a rural state at full funding was "underfunded"; Rural Neglect answers for reach) is below 0.75 × promise → points = floor(share / 0.25), at most 3; share at or above 0.9 × promise stored for item 12. Every interest group whose `law_stance` on the active law is approve or better: remove, then add `cwp_econ_underfunded_<svc>` (`interest_group_approval_add = -1` × points × `cwp_econ_param_pol_ai_mult` for AI countries, 1 by default). Rural Folk are skipped while Rural Neglect holds 3 or more.

### 2.7 Census

Yearly per country: `CWP_P10_FUND;country;` then per service the population-weighted mean step (over states that have one), the underfunded and served shares, the points and the number of groups penalised. Built without the law, income and debt fields and without separate `CWP_P10_IG` lines (review: not reliably printable; the group count stands in). Debug event `cwp_econ_politics_debug.1` writes them for every country at once.

### 2.8 Providers (FP 39)

`01_admin_strategies.txt`: `bg_public_services` weights (1.5 in placate_population and postwar_reconstruction, 1 elsewhere) [VERIFY that child groups inherit; fallback: the three child groups]. Yearly AI fallback per service, behind `cwp_econ_param_ai_provider_fallback` (1): the law lets the government build, not `in_default`, `net_total_income > 0`, government queue under 10 levels: the most populous incorporated state with the service funded (step above 0), coverage under 0.6, at least 250k people and `can_construct_building`: `start_building_construction`. One level per service per country per year.

### 2.9 Emergency programmes (FP 40)

Decisions "Emergency Hospital Programme" and "Emergency School Building Programme": the law lets the government build; at least three states under 60% coverage; not in default; 10-year cooldown. Effect: government construction of one provider level in each of the three worst-served states (FP 40's "construction boost" does not exist as a modifier for one building type, so the programme starts the buildings itself). `ai_chance` low.

### 2.10 Interface (FP 40)

- The three service tooltips gain "Allowed under [law]: x% to y%".
- Apply to All States: three state-scope buttons in a new row of the state overview (local player); each reads this state's step and sets it for every state (`activate_production_method` in country scope; player PMs hold).
- Economic Stage item (the eighth item): the stage name; tooltip with the subsistence, agriculture, industry and services shares the yearly pass stores.

### 2.11 Alerts (FP 40)

New `common/alert_types/cwp_econ_alert_types.txt` and `common/alert_groups/cwp_econ_alert_groups.txt` (folders not in `replace_paths`; vanilla's alert types file is already a mod overwrite; [VERIFY] new files load beside it, fallback: append to that overwrite). Every `valid` reads stored variables.

| Key | Context | When |
|---|---|---|
| `cwp_econ_low_coverage_alert` (grouped) | player state | ≥ 250k people, a service funded above 0 with coverage under 0.75 |
| `cwp_econ_funding_reset_alert` | player country | a law moved funding, 90 days |
| `cwp_agri_food_stress_alert` (grouped) | player state | food stage Stress or worse |
| `cwp_agri_land_warning_alert` (grouped) | player state | a land-loss warning running |
| `cwp_agri_mega_stage_ready_alert` | player country | a megaproject journal entry waits for its next stage |

### 2.12 Universal Health Coverage (FP 40)

A mission confirmed by a button (pattern 3; "universal health coverage" is the WHO term). Shown under Basic, Universal or Mixed health law. Conditions: Universal or Mixed in force; at least 75% of the people in states served to 90% of the law's promise; no state in Food Crisis. Button "Declare Universal Health Coverage" (`ai_chance` 50). Reward: ten years of +2 approval for the groups that back the law and lower mortality. Invalid (quietly, `flags = { hidden invalid_outcome }`) if the law falls to Private or none; the entry can show again under a law that funds provision. No timeout.

### 2.13 Budget line, small items

- Megaproject upkeep moves from `cwp_agri_project_upkeep` ("Land Projects") to `cwp_agri_mega_upkeep` ("Megaprojects").
- HYV: the method's description warns that Rain-fed water resets Cultivation to Traditional Varieties [VERIFY shown]; fallback a sentence in the Land and Soil tooltip.
- SEZ: AI chance ×2 under `ai_strategy_high_value_export_economy` or `ai_strategy_petroleum_export_economy`.

## 3. Tests (Launches 22)

| # | Question |
|---|---|
| V45 | Does the AI follow the funding `ai_value` gradient (census `CWP_P10_FUND` by law)? |
| V46 | Do new files in `common/alert_types` and `alert_groups` load beside the overwrite? |
| V47 | Does a strategy weight on `bg_public_services` reach its child groups (AI provider construction)? |
| V48 | Does a production method's `_desc` show in its tooltip (HYV)? |
| V49 | `on_law_activated` and the clamp: is funding inside the new range after a law change? |

## 4. Open for the user

- The carrier for budget-sensitive AI funding (2.4, deferred).
- Whether starting construction directly is an acceptable reading of FP 40's "construction boost" (2.9) [default: yes].
- Whether to accept AI law changes that the new stances may set off in 1946-48 as simulation [default: yes, watch the observer run].
