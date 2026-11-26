# Phase 8 follow-up: foreign investment in Special Economic Zones (design note)

FP 16.5 asks that "foreign investment is allowed in that state even without a treaty". The engine has no state-level investment right. An overlord may invest in its subjects (vanilla's concept text says so; no script grants it, so it is presumably in code), a subject may be granted rights in its overlord by a pact (`54_subjects_investment_rights.txt`), and the other routes (the Foreign Investment Rights treaty article, the power bloc principle) open a whole country. This note designs a treaty article that brings foreign investment to one zone only. Two engine tests were run in vanilla with the separate test mod `mod/cwp_test_sez_investment/` (results in section 1). Written 2026-11-26, revised after an independent review and again after the tests the same day; not built. **Outcome: 2A is ruled out by the tests. The user decided on 2026-11-26 to build neither 2B nor 2C for now: the note is kept as an idea the mod may come back to.**

## 1. The two tests

| Test | Question | Built from | Decides |
|---|---|---|---|
| T1 (V41) | What does an article with the flag `is_investment_rights` and a `state` input grant: rights in that state only, in the whole country, or nothing (vanilla defines name the article type, `TREATY_ARTICLE_INVESTMENT_RIGHTS_ARTICLE_TYPE = "foreign_investment_rights"`, so the game may recognize rights by type rather than by the flag)? | A copy of vanilla `07_foreign_investment_rights.txt` with `required_inputs = { state }`, created by `create_treaty` (Portugal hosts, the USA invests, state Estremadura); control: vanilla's own article with the Netherlands. The DLC features `foreign_investment` and `mp1_treaties` are logged, since vanilla shows the article only with one of them | Rights in that state only: section 2A. Otherwise: section 2B |
| T2 (V42) | What does `create_building` with `add_ownership = { country = { country = X levels = N } }` do: add N foreign-owned levels to a building already in the state, shift ownership of existing levels, or nothing (the effect's doc: with an existing building "the level will be the maximum between the scripted level and the level of the existing building")? And does a building created this way count as owned by the country's government or by its investors? | Catalonia (Spain): textile mill (present in 1836) and glassworks (absent), 2 levels each, owned by the USA | Whether 2B can add to a building the zone already has, and whose income the dividends become |

**Results (user, vanilla 1.15.2, 2026-11-26)** [GAME]:

- **T1:** the test treaty was in force and the USA could build in Estremadura and in Beira alike (control: vanilla's article opened Holland; both DLC features present). The flag `is_investment_rights` works on any article type, but the rights cover the whole host country and the state input is ignored. Section 2A is ruled out.
- **T2:** the textile mill went from 3 to 5 levels, 2 of them owned by the USA; the glassworks was created with 2 levels owned by the USA. `create_building` with foreign `add_ownership` adds owned levels to an existing building and creates one where there is none, without investment rights. The ownership panel shows the country (its government), so dividends go to the investor's treasury.
- error.log: an article with `relations_progress_per_day = 0` and `relations_improvement_max` logs a reset warning; the build leaves both fields out.

Vanilla facts used (game files 1.15.2): article direction from `foreign_investment_rights_article_short_desc` ("Allows TARGET_COUNTRY to build in SOURCE_COUNTRY": source hosts, target invests; vanilla's Portugal-to-Britain treaty is described as British interests in Portugal); `create_treaty` with `inputs = { { state = ... } }` as in vanilla history; links `input_state` on a treaty article and `required_construction` on a building type [DOCS]; iterators `scope_treaty` (country) and `scope_article` (treaty) [DOCS]; `has_type` on articles; `requirement_to_maintain` reading `scope:article.input_state`, as vanilla's treaty port does.

## 2A. (Ruled out by T1) An engine-run zone article

`cwp_econ_sez_investment_rights`: a copy of vanilla's article with the flag and `required_inputs = { state }`;
- `state_valid_trigger`: `scope:input` owned by the source and holding `cwp_econ_sez`;
- `requirement_to_maintain`: `scope:article.input_state` still a zone owned by `scope:article.source_country` (the article breaks when the zone ends or the state changes hands);
- `usage_limit = once_per_side_with_same_inputs` (as the treaty port), so one investor can hold rights in several zones of one host, and vanilla's duplicate-input check in `can_ratify` per state.

The engine's own investors (private and government construction, companies) then build in the zone under the normal rules. The only script is the triggers, the AI blocks and the text.

## 2B. Otherwise: a script-run investment agreement

### The article

| Field | Value |
|---|---|
| Key | `cwp_econ_sez_investment` (file `common/treaty_articles/cwp_econ_sez_investment.txt`, generated by `gen_econ_sez.py`; the folder is not in `replace_paths`, so a new file and no keyword) |
| Name in game | "Special Economic Zone Investment" |
| Kind | `directed`: source = host (holds the zone), target = investor, as vanilla |
| Flags | `can_be_renegotiated`; not `is_investment_rights`; not `can_be_enforced` (that needs a `wargoal` block; not wanted) |
| Inputs | `state` only. No vanilla article combines a state with a building type, and the treaty UI and the AI choosing three inputs are untested; the yearly pass chooses the building and the amount |
| `state_valid_trigger` | `scope:input` owned by the source and `has_modifier = cwp_econ_sez` |
| `possible` | The host holds a zone; the investor has no investment rights in the host already by another route: no vanilla rights treaty (`has_treaty_foreign_investment_rights_with`), not its overlord, not in one power bloc with the foreign investment principle |
| `usage_limit` | `once_per_side_with_same_inputs`: one agreement per zone and investor |
| `requirement_to_maintain` | `scope:article.input_state` still a zone owned by `scope:article.source_country` |
| Cost and maintenance | cost 25 influence like vanilla's rights; maintenance paid by the target |

### The yearly pass (script)

In `cwp_econ_sez_yearly_country`, for each investor: `every_scope_treaty` → `every_scope_article` limited to `has_type = cwp_econ_sez_investment` and `target_country = this`, with `scope:article.input_state` saved as the zone:

1. Skip when the zone is occupied (`controller != owner` on the state), when host or investor `is_at_war`, or when the investor cannot pay (`gold_reserves` against the cost).
2. Choose the building: among the manufacturing building types the zone can build (`can_construct_building = <key>`, state scope), the one whose output good is in the largest shortage in the host's market. `create_building`, `has_building` and `can_construct_building` take a building key, not a scope, so `gen_econ_sez.py` writes one block per manufacturing building type (`if = { limit = { ... } create_building = { building = building_x ... } }`), with the choice ranked by a generated script value per type.
3. Amount: N levels from the investor's reserves (a script value, capped by `cwp_econ_param_sez_fdi_max_levels`).
4. Pay: N × `required_construction` of the type × `cwp_econ_param_sez_fdi_cost_per_construction` (first guess: what the construction would cost at the period's construction goods prices), by a negative `add_treasury` on the investor.
5. Build: `create_building` in the zone with `add_ownership = { country = { country = <investor> levels = N } }`. T2 shows that this adds N investor-owned levels to a building the zone already has, so step 2 may pick any type the zone can build.
6. Notify both, players only.

Construction is not simulated: the yearly cadence stands for the building time, and payment is made the day the levels appear. The levels then behave as any foreign-owned levels: local workforce, dividends abroad, taxes to the host.

Ownership: `add_ownership = { country = { country = X } }` gives the levels to the investor's government (T2), so dividends go to its treasury. The effect's other form (`type = building_financial_district region = <state region key> country = X`) would give them to the investor's capitalists, but it takes a literal state region, not the investor's capital as a scope; it could only be used with a generated block per capital, which is not worth it. 

### AI

- **Investor**: `evaluation_chance` higher for rich countries with surplus reserves, under Free Trade or Laissez-faire; `state_input_filter` prefers the host's zones with the most industry. No building or quantity filter (the pass chooses).
- **Host**: positive `inherent_accept_score` while it holds the zone (the point of a zone is to draw this); lower under Protectionism; a penalty while at war with the investor, as vanilla.

### Text keys

`cwp_econ_sez_investment`, `_desc`, `_effects_desc`, `_article_short_desc` (vanilla's four), the notification, and tooltip lines for a skipped year (cannot pay, at war, occupied).

## 2C. A simpler alternative without a treaty

No article at all: each year a zone, with a chance, draws investment from a qualifying foreign country (relations at least cordial, not at war, not under Isolationism, reserves to pay), chosen by the same rules as the article's AI; steps 2 to 6 of 2B run with that country as investor. Optionally a host-side "Invite Investment" button on the zone row. This avoids the treaty UI and the risk that the AI never composes the article (as V40 for the megaproject buttons), and the zone itself is the legible cause. It loses the diplomacy: no negotiated partner, no influence cost, no breaking the agreement.

Recommended: 2B if the treaty route is wanted for its diplomacy (the user asked for an article), with 2C as the fallback if an observer run shows the AI never proposes it.

## 3. Open points for the build

- Settled by T2: step 2 is not limited to types the zone lacks.
- Left out of the article: `relations_progress_per_day` and `relations_improvement_max` (see section 1).
- Whether scope equality works in the generated choice (`scope:x = bt:building_x`) needs one check in game.
- Phase 10 (AI) tunes the weights; the base version would ship as a phase 8 follow-up.
