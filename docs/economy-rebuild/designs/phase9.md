# Phase 9: Research and companies (design note)

FP 17 (research and technology) and FP 18 (companies), build spec 1 ("Research", "Companies") and phase 9 of spec 8. Written 2026-11-26. What this note adds beyond the FP is `[default]`.

The university focus PMG (FP 11.2, change 4 of FP 17.2) was built in phase 3 and is not touched here. AI for the university focus (FP 17.7) belongs to phase 10.

## 1. What the branch has

| Item | State on this branch |
|---|---|
| Eras | `common/technology/eras/00_eras.txt`: 12 eras, 5,000 to 35,000 (FP 17.3 "Current") |
| Technologies | 233 plus the engine dummies `nationalism` and `pan-nationalism` (`can_research = no`): era_1 44, era_2 61, era_3 67, era_4 51, era_5 12 (counts include the dummies in era_1). Nothing beyond era_5 (the tree ends in the 1970s); categories production 111, military 46, society 76 |
| Ahead-of-era penalty | Vanilla define `NTechnology.TECH_AHEAD_OF_TIME_PENALTY_FACTOR = 0.25` (V11: the name, [GAME]); the mod does not override it |
| Innovation cap | Vanilla `base_values` (static modifier, not overridden): `country_weekly_innovation_max_add = 50`, plus 150 from `country_literacy_rate` (scaled by literacy). The mod adds nothing |
| Follower bonus | `country_tech_group_research_speed_mult` is defined in vanilla (`00_modifier_types.txt:1469`) and used nowhere in vanilla or the mod |
| Event progress bonuses | 11 live `add_technology_progress` lines in four vanilla-named event files (`commander_events` 2, `decree_events_02` 3, `ig_suppression_events` 1, `soi_events/00_lobbies_events_03` 5; two more are commented out in `test_events`), all toward era_1 and era_2 techs |
| Treaty article hooks | No periodic effect (V10, [GAME] from vanilla `treaty_articles.md`): `on_entry_into_force`, `on_enforced`, `on_withdrawal`, `on_break`; `non_fulfillment.conditions` holds triggers only. No technology input type (inputs: goods, state, strategic region, company, building type, law type, country, quantity, ship) |
| Companies | `common/company_types` is replaced and empty: **the mod has no companies**, so no company headquarters is ever built (`.claude/rules/economy.md`). The HQ buildings and the charter types exist (charters overridden in `zz_vanilla_company_charter_types.txt`) |

## 2. What is built

| # | FP 17.2 / 18 | Build | Notes |
|---|---|---|---|
| 1 | No ahead-of-era penalty | `common/defines/cwp_defines.txt`: `NTechnology = { TECH_AHEAD_OF_TIME_PENALTY_FACTOR = 0 }` | One define; nothing else in the block is touched |
| 2 | Era costs | `00_eras.txt` to FP 17.3's "Proposed" column; the "a third for progress bonuses" comments updated | era_1 and era_2 unchanged, so the event bonuses (all era_1/2) keep their size; nothing to rescale today. Future content in era_3+ uses a third of the new cost |
| 3 | Big innovation cap | Static modifier `cwp_econ_research_capacity` (`country_weekly_innovation_max_add = 1`) on every country, multiplier `cwp_econ_param_research_innovation_cap_add` = **450** [default]: cap 500 + 150 × literacy | Applied by `on_game_started` and refreshed by the yearly country pulse (removed and re-added, so a new country or a changed parameter is caught within a year). A country modifier, not a `REPLACE:base_values`: the latter would mean copying the whole code block and re-checking it every patch (the reason C13 avoided it) |
| 5 | HQ innovation | New PMG `pmg_cwp_econ_hq_research` with one PM `pm_cwp_econ_hq_research` (`country_modifiers`, `workforce_scaled`: `country_weekly_innovation_add = 0.5` per level [default]) on `building_company_headquarter` only; regional HQs get none | **Inert until the mod has company types.** The prosperity doubling has no building-side carrier (a building can't read its company's prosperity). FP 17.4's other route, a scripted check (`company_is_prosperous` in company scope), is not taken while there are no companies to run it on; it is left to the company types themselves: whoever adds them gives each `prosperity_modifier` a `country_weekly_innovation_add` of about the HQ's own (recorded in `.claude/rules/economy.md`) |
| 6 | Followers faster | Static modifier `cwp_econ_research_followers` (`country_tech_group_research_speed_mult = 0.01`), multiplier `cwp_econ_param_research_follower_bonus` = **50** (+50%, FP 17.5) | Same application as 3. Semantics unverified (V9); C11: expect to need more than +50 |
| 7 | Licensing | Treaty article `cwp_econ_technology_licensing` and a monthly pass (section 3) | – |
| 18 | Local-branch charter off | `REPLACE:investment_charter` gains `possible` with a tooltip (`cwp_econ_no_investment_charter_tt`), and `ai_possible` `always = no` | The charter type is code-referenced (`type = investment`), so it is made unpickable, not removed. Inert today (no companies) |

The two modifiers 3 and 6 sit in the country's modifier list as "National Research Base" and "Diffusion of Technology" (FP 17.5's mechanism; "technology diffusion" is the established term), with descriptions saying what they do.

Not built: FP 18's suggested company types (hospital groups, consultancies and so on): "suggested, not required", and there are no company types to add them beside. Mining companies following the four mine groups: there are no mining companies.

## 3. Technology licensing

### The article

| Field | Value |
|---|---|
| Key, file | `cwp_econ_technology_licensing`, `common/treaty_articles/cwp_econ_technology_licensing.txt` (generated by `gen_research.py`; the folder is not in `replace_paths`, so a new file) |
| Kind | `directed`: source = licensor (has the technology), target = licensee |
| Flags | `can_be_renegotiated`, `giftable`, `friendly` (as vanilla's investment rights, minus `can_be_enforced`: a licence is not a war goal) |
| `cost`, maintenance | 20 influence [default], paid by the target |
| Relations | `relations_progress_per_day = 0.5`, `relations_improvement_max = 50` (vanilla investment rights' values) |
| `usage_limit` | `once_per_side` |
| `visible` | `is_revolutionary = no` |
| `requirement_to_maintain` | The licensee lacks at least one technology the licensor has and the licensee can research (`cwp_econ_licence_any_eligible`): the licence can't be signed without one and ends when nothing eligible is left (FP 17.6 "Ends"). No `can_ratify`: the engine checks the requirements to maintain there as well (vanilla `treaty_articles.md`) |
| Modifiers | None: the payment and the progress are script |

### The monthly pass

`on_monthly_pulse_country`, per country that is the target of at least one licence (one `any_scope_treaty` check per country per month; nothing more runs elsewhere). For each such article, with the licensor saved as `scope:cwp_econ_licensor`, one technology is chosen:

1. a technology the licensee is researching (`is_researching_technology`) that the licensor has;
2. otherwise the cheapest eligible one: in era order, then file order, the first the licensee `can_research` and the licensor has.

Military technologies are eligible only between allies, defensive-pact partners or members of one power bloc (`cwp_econ_licence_military_ok`: vanilla's `has_treaty_alliance_with`, `has_treaty_defensive_pact_with`, `is_in_same_power_bloc`). FP 17.6 lets the licensee choose; with no technology input in the treaty UI, the choice is "what you are researching, else the cheapest" [default].

For the chosen technology: if the licensee's `gold_reserves` cover the month's fee, it pays (`add_treasury`, negative), the licensor receives it, and the licensee gets `add_technology_progress` of 5% of the era cost. If not, nothing happens that month.

**One grant a month per licensee** [default]: a country with several licensors is served by the first with an eligible technology it can pay for (variable `cwp_econ_licence_granted`, 7 days), so licences don't stack fees and progress. The article text says so. The amounts are generated per era from `00_eras.txt`:

| Era | Cost | Progress a month (5%) | Fee a month (cost × 2 / 12) |
|---|---|---|---|
| era_1 | 5,000 | 250 | 833 |
| era_2 | 7,500 | 375 | 1,250 |
| era_3 | 11,250 | 562 | 1,875 |
| era_4 | 16,875 | 844 | 2,813 |
| era_5 | 27,000 | 1,350 | 4,500 |

The fee and the progress are script values per era: `cwp_econ_licence_fee_era_N` = era cost × `cwp_econ_param_licence_fee_per_cost` / 12, `cwp_econ_licence_progress_era_N` = era cost × `cwp_econ_param_licence_progress_share` (vanilla passes script values to fixed-point effect arguments, e.g. `add_treasury`; for `add_technology_progress` part of V43). Payment is weekly in FP 17.6; monthly here to keep to one pass [default].

The pass is generated because no effect iterates technologies: one `else_if` block per technology (233 for the "researching" step, 233 for the "cheapest" step), run only for countries that hold a licence.

### AI

- **Both sides** (`request` and `offer`): `evaluation_chance` 0.05 + 0.02 × country rank (vanilla's investment rights scale with rank the same way). FP 17.7's "seeks licences when far behind" needs a comparison with a candidate partner, which `evaluation_chance` does not have; the licensee accepts an offer at +10 unless its attitude to the licensor is hostile [default].
- **Licensor** (`offer`, or answering a request): base −10, plus the fee's worth from the licensee's economy relative to its own (vanilla's GDP comparison, 0 to +25), −1000 for antagonistic, belligerent, domineering or rebellious attitudes (vanilla's rule for investment rights), −100 across radical-leftist and non-radical-leftist economies (as vanilla). Military technologies to rivals are already excluded by the eligibility rule.
- **Able to pay** (FP 17.7): a licensee whose reserves are below a year of era_3 fees (`cwp_econ_licence_ai_reserve_need`) scores −100 and seeks licences half as often.
- Phase 10 tunes the weights.

## 4. Engine names

| Name | Status |
|---|---|
| `TECH_AHEAD_OF_TIME_PENALTY_FACTOR` | [GAME] vanilla `00_defines.txt` |
| `country_weekly_innovation_max_add`, `country_tech_group_research_speed_mult`, `country_weekly_innovation_add` | [GAME] modifier types |
| `add_technology_progress`, `has_technology_researched`, `can_research`, `is_researching_technology`, `gold_reserves`, `add_treasury`, `is_in_same_power_bloc` | [DOCS] |
| `scope_treaty` (country), `scope_article` (treaty), `source_country`, `has_type`, `target_country` | [DOCS]; used the same way in phase 8 and the vanilla test |
| `has_treaty_alliance_with`, `has_treaty_defensive_pact_with` | Vanilla scripted triggers, not overridden by the mod |
| `on_monthly_pulse_country`, `on_yearly_pulse_country`, `on_game_started` | [DOCS] |
| Company charter `possible` | [GAME] vanilla `company_charter_types.md` |

## 5. Tests (Launches 21)

| # | Question | How |
|---|---|---|
| V9 | What does `country_tech_group_research_speed_mult` +50% do: research speed on a technology many countries already have? | Country panel, research tooltip of a widespread era_1 technology against an unresearched era_4 one |
| V43 | Does `add_technology_progress` complete a technology when progress reaches its cost, and does it add to research already under way? | Console: a licence between the USA and a minor, a few months, the minor's research panel |
| V44 | Does the AI propose or accept the licence at all? | Observer run: count `CWP_LICENCE` lines in debug.log and articles of the type in the treaty lists, as V40 for the megaproject buttons |

The monthly `CWP_LICENCE` debug lines (one per paid or unpaid licence month) stay until V43 and V44 are answered, then are removed or gated.
| – | Era costs in the tree, the two modifiers in the country panel, the define (no ahead-of-era markup on an era_4 tech in 1946) | Screenshots |
