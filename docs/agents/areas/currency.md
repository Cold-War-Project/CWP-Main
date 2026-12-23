# Currency, exchange-rate regimes and interest

Status: stages 1, P0, 2a, 2b, 2c and 3 are built as DRAFTS on `design/currency-exchange` and have passed static checks only. Nothing has been loaded in game. Do not land this branch before the owner has seen it.

## Hand-over (read this first)

Written for someone who has not followed the work. Everything below this section is the detail by stage.

### Status

**Rebased 23 December 2026** onto `next-patch` (241881500) on branch `claude/project-thread-xzytkx`; it replaces the patches and bundle named below. Changed in the rebase: the budget panel tool met the real 1.15.3 file for the first time and refused it (the third button carries the 'assets' visibility line too), so its second anchor now looks for the flowcontainer, and `gui/budget_panel.gui` is generated and committed; four amendment terms sized for a 20% base rate are multipliers now (`zz_vanilla_amendments.txt`); the funding value reads 0 in a country without banks. Known drift, not fixed: the event `cwp_usa.50` floats the dollar in text only and leaves the gold law in place; `ideology_cwp_social_democratic` and the other `cwp_` interest-group ideologies have no stance on this law group; countries created in play wait until January for a regime; the hyperinflation of the Chinese Civil War and of `je_cwp_latam_debt_crisis` does not touch `cwp_fx_inf`.


- Branch `design/currency-exchange`, 18 commits over `CWP2` (base `f34652773`). It is **not to land on `CWP2`** until the owner has seen it. He approved the design (build spec `spec-stages-2-3.md`, revision 3.1, in the project files under `reports/currency-design/`) and asked to see it built on a separate branch first.
- **Nothing has been loaded in a game.** All of it has passed static checks only. Game tests wait until the integration work is done; they come after the owner's look, not before.
- With the three flags off (the default) the branch plays as stage 1 plus measurement: the laws, the income and rank terms of interest, the Currency tab in its read-only form, and the yearly log. Three independent reviews confirmed "safe with the flags off" from the code.

### What the branch contains

| Stage | Content | Acts when | Main files |
|---|---|---|---|
| 1 | Six monetary regime laws, interest as a sum of named terms (world base, income tier, rank, regime, key currency, par value member), start rule, key currency | always | `common/laws/cwp_monetary_regime.txt`, `common/scripted_effects/cwp_fx_effects.txt` |
| P0 | Prototype block of the tab, for five engine questions | only with `cwp_fx_debug` | `gui/cwp_fx_currency_tab.gui` (marked `P0 TEST`) |
| 2a | Yearly and monthly measurement: pressure on prices, parity figure, claims, gold cover, peg share, bank depth, fragility; the Currency tab; the observer log | always (measures, changes nothing) | `cwp_fx_dynamics_effects.txt`, `cwp_fx_values.txt`, `cwp_fx_sguis.txt` |
| 2b | Inflation, stance, parity, runs, twelve controls, events `cwp_fx.1`, `.2`, `.5`, alerts, the display entry, AI | `cwp_fx_live` | the same files, `events/cwp_fx_events.txt`, `common/journal_entries/cwp_fx_journal_entries.txt` |
| 2c | Banking crisis, fragility terms, rescue, funding term | `cwp_fx_live`; funding also needs `cwp_fx_funding_live` | `cwp_fx_banking_effects.txt` |
| 3 | Gold cover in force, bands, gold defense, gold price, suspension, system state, key currency challenger, `cwp_fx.3`, `.4` | `cwp_fx_live` and `cwp_fx_cover_live` | `cwp_fx_gold_effects.txt` |
| Tools | Generator of the budget panel overwrite; reader of the observer log; self-tests of both | | `.claude/tools/make_budget_tab_override.py`, `tools/econ_bench/fx_log.py`, `.claude/tools/tests/` |

### The three flags and the console effects

All are global variables. Console effects need a country selected.

| Flag | Default | On | Off | What it gates |
|---|---|---|---|---|
| `cwp_fx_live` | off (`cwp_fx_live_default = 0` in `cwp_fx_values.txt`) | `effect cwp_fx_live_on = yes` | `effect cwp_fx_live_off = yes` | All of 2b and 2c. Switching on also sets `cwp_fx_cover_live` |
| `cwp_fx_cover_live` | off; set by `cwp_fx_live_on` | `effect cwp_fx_cover_live_on = yes` | `effect cwp_fx_cover_live_off = yes` | Stage 3. Needs `cwp_fx_live` as well |
| `cwp_fx_funding_live` | off | `effect cwp_fx_funding_live_on = yes` | `effect cwp_fx_funding_live_off = yes` | The funding term of 2c. It waits for the deposits goods change, which calls the on-effect from its own start-up |

Other console effects: `cwp_fx_debug_on` / `_off` (the observer log and the P0 block; set it in the first month, before observer mode), `cwp_fx_arm_a_on` / `_off` and `cwp_fx_arm_b_on` / `_off` (the two test arms of stage 3).

A save made before a later commit of this branch lacks variables the later code reads. Always start a new game.

### First steps on the test machine

1. Get the branch. It was built off the test machine and has not been pushed. The patches (made with `git format-patch f34652773..design/currency-exchange`) and a git bundle of the same commits are in the project's shared files under `reports/currency-design/branch-patches/`. On a worktree at `f34652773` or later `CWP2`, apply the patches in order with `git am`, or `git fetch <bundle> design/currency-exchange`. The commits carry a placeholder author; re-author them with the test machine's own identity before anything is pushed (docs/agents/privacy.md). `<game>` below is the vanilla game folder given under "Paths" in `CLAUDE.md`; `cwp-vic` is described in docs/agents/forge-testing.md.
2. Baseline before anything else: launch `CWP2` once, keep its `error.log` and `gui.log`, and shoot the three vanilla budget tabs (shot G1).
3. Generate the panel overwrite. It is not in the repository because the vanilla file was not on the build machine: `python3 .claude/tools/make_budget_tab_override.py "<game>/gui/budget_panel.gui"`, then the same with `--check` (must print OK). The file has no BOM. Commit it. Without it the tab exists and nothing shows it.
4. Static checks: `python3 .claude/tools/check_mod.py gui common/scripted_guis common/alert_types common/scripted_effects common/scripted_triggers common/script_values common/static_modifiers events localization/english/cwp`, `python3 .claude/tools/check_doc_facts.py`, `python3 .claude/tools/tests/test_make_budget_tab_override.py`, `python3 .claude/tools/tests/test_fx_log.py`.
5. First launch under the lock (`cwp-vic`), 1946 start, **no console command**. Read `error.log` and `gui.log` oldest first and diff both against the baseline. No new line may name `cwp_fx`, `budget_panel`, a scripted GUI, an alert, events `cwp_fx.1` to `.5` or the modifier types of `cwp_fx_modifier_types.txt`.
6. Screenshots with `cwp-gui-batch` (spec 9.4): G1 the vanilla tabs with one more button; G2 the tab for the key currency; G4 a subject inside its overlord's market; G5 an inconvertible planned economy, a hard peg and a float; G10 the longest strings; then with the flags on G3 and G6 (controls and a run), G7 (the display entry), G8 (gold banner), G9 (banking banner and block), G11 (alerts), G12 (each new alert, two red ones at once). Read each PNG, and diff the two logs after each.
7. Then stage by stage, in this order. Each stage's checklist is the "first-launch checklist" (2a: "What cannot be confirmed without the game") at the end of its build review in the project files, `reports/currency-design/`. They are merged below; the review files have the reasons.

**Flags off (reviews `review-build-2a.md`, `review-build-2b.md` items 21, `review-build-2c-3.md` items 1 and 2)**
- After the settle step read `debug.log` with `cwp_fx_debug_on` set: the `CWPFX` lines show numbers, not bracketed text; on 1 January each country's `CWPFX;M` line comes once and before its `CWPFX;C` line.
- After one January no country holds a `cwp_fx_` modifier of 2b, 2c or 3; the tab says "measured, not yet in force" beside the cover; the key currency's AI law weights read -500.
- The tab with no player country (observer): hidden, no log lines. Alerts quiet.
- P0 answers (spec 9.0): the day `on_monthly_pulse_country` fires; whether a hidden selector position leaves a gap; whether any AI country holds `cwp_fx_p0_test` after a month.
- Five observer runs to 1966, then `python3 tools/econ_bench/fx_log.py <debug.log> ...` (the 2a gate, spec 9.1). Freeze `cwp_fx_revenue_share` and `cwp_fx_depth_t1` to `_t3` from its output.

**2b, with `effect cwp_fx_live_on = yes` (`review-build-2b.md`, checklist items 1 to 22)**
- An ordinary enactment of a regime law: the rules of the law change run on the day (VERIFY 13).
- Each control once, on a country set up by console: confirmation windows, the one-line effect, the cost as a weekly amount, the modifier in the list.
- A run: `effect cwp_fx_open_run = yes` on a parity country; banner, red alert, entry, month count; `cwp_fx.1` at the anchor; the forced exit at `set_variable = { name = cwp_fx_dry_months value = 23 }` plus one borrowing month.
- The defense switched on the day before a monthly count and on the day after one: both show the 30-day modifier `cwp_fx_defense_cost_first` at once, the running cost from the first count, and the first point at the third count (`defm=` in the log).
- `cwp_fx_live_on`, a year of play, `cwp_fx_live_off`: the modifier list of three countries before and after.
- Five runs to 1976 against five control runs (spec 9.2).

**2c (`review-build-2c-3.md`, checklist items 3, 5, 6, 10 to 16)**: the steps under "Steps on the test machine for 2c" below.

**3 (`review-build-2c-3.md`, checklist items 4, 7 to 9, 17 to 29)**: the steps under "Steps on the test machine for stage 3" below.

### VERIFY list

Every assumption about the engine that no run has confirmed. "Comment" in the second column means a `# VERIFY in game:` comment marks the spot.

| # | Item | Where | How to check | Fallback |
|---|---|---|---|---|
| 1 | Every country holds a law of the new group on day 1 | `cwp_fx_effects.txt`, start rule | `error.log` of the first launch; the law panel of five countries | fix the start rule's order |
| 2 | `market.owner` resolves for subjects; dominions sit where the start table assumes | `cwp_fx_effects.txt` | shot G4; the L lines of the log at pulse 0 | test `is_subject` types explicitly |
| 3 | A country created after the start gets a regime | `cwp_fx_effects.txt`, C1 | release a country by console, wait for January | call the start rule from the creation on_action |
| 4 | Interest multipliers summing below -100% are clamped at zero | other content's `country_loan_interest_rate_mult` | interest tooltip of the country with the most such modifiers | cut one of the two -50% modifiers to -0.4 |
| 5 | The interest tooltip lists each term by name; the 1946 rates match the table of "Rule" | laws, static modifiers | hover the interest rate in nine countries | none needed; correct the table |
| 6 | Day-1 effect of the regime stances on interest groups, and of the trade advantage terms | laws file | compare approval and trade with the `CWP2` baseline | lower `ideological_opinion_impact` |
| 7 | `open_panel = budget\|cwp_currency` opens the tab | `00_alert_types.txt`, comment | click an alert | `open_panel = budget` |
| 8 | An alert whose `valid` sits behind `has_variable` is quiet without the variable | `00_alert_types.txt`, comment | first month of a game; `error.log` | add `exists` guards |
| 9 | The tab with no player is hidden without log lines | `cwp_fx_currency_tab.gui`, comment | observer mode, `gui.log` | wrap the tab in a `GetPlayer.IsValid` test |
| 10 | The four own row types draw as designed; a hidden row or selector position leaves no gap | `cwp_fx_currency_tab.gui`, comment | shots G2, G5 | spec 5.1.4 lists a fallback per type |
| 11 | `confirm_title` and `confirm_text` as bare keys open a confirmation window | `cwp_fx_sguis.txt`, comment | press float, reform, rescue, suspend | a second scripted GUI as the confirm step |
| 12 | The AI does not execute a scripted GUI without AI fields | `cwp_fx_sguis.txt`, comment | P0: does an AI country hold `cwp_fx_p0_test` after a month | add `ai_is_valid = { always = no }` |
| 13 | `on_activate` runs for a scripted `activate_law` and sees the new law as active | laws file; `cwp_fx_law_change_rules` | enact by the ordinary route; read the E line code 14 and the stored law code | already covered: explicit calls, and C1 repairs at the next January |
| 14 | A conditional `custom_tooltip` under `ExecuteTooltip` shows only when its `if` holds | `cwp_fx_sguis.txt` term lists | the pressure, fragility and cover tooltips | one scripted GUI per line |
| 15 | `market = { mg:<good> = { } }` from country scope, false and no error when the good is absent; the same for `mg:deposits` | `cwp_fx_values.txt` staples; `cwp_fx_funding_value`, comment | `error.log` after a January; a market without the good | test `market = { has_goods }` first |
| 16 | A variable read through a `var:` link (`var:cwp_fx_anchor.var:cwp_fx_mis`); `exists = var:x` for a variable never set | `cwp_fx_values.txt` | `error.log`; the `eff=` field of a follower in the log | copy the anchor's figure into the follower at C4 |
| 17 | `level` and `is_building_group` in a building iterator from country scope; `devastation` on 0 to 1 in a state iterator | `cwp_fx_bank_level_sum`, staples | the `banks=` field against the building panel | iterate states, then buildings |
| 18 | `scaled_debt` is the debt over the credit limit and rises with a deficit; `principal` is an amount that rises with a deficit and falls only by repayment | `cwp_fx_triggers.txt` `cwp_fx_is_borrowing`, comment; `cwp_fx_principal` | the `debt=` and `borrowing=` fields over a year of deficit | none: the debt lines 0.1, 0.25, 0.5 are re-read from the 2a log |
| 19 | The day `on_monthly_pulse_country` fires | `cwp_fx_monthly`, comment | M line before C line on 1 January | none needed: the mark makes the order independent |
| 20 | An inline `debug_log` string accepts `MakeScope.ScriptValue('x')\|0`, `GetGlobalVariable(...)`, `Var('x').GetCountry`; a value printed from a variable set on the line before | `cwp_fx_log_pulse`, `cwp_fx_log_event`, comment | `debug.log` after the settle step | write the values into variables and read them from a save |
| 21 | `ScriptValue` inside `FixedPointToFloat( ... )` as a progress bar value | `cwp_fx_currency_tab.gui` | the cover meter in G2 | a text row |
| 22 | `GetScriptedGui(...).ExecuteTooltip(...)` inside a localization string; `GetAdjectiveNoFlag` through `Var(...).GetCountry` | panel loc | tooltips in G2, G3 | put the tooltip on the widget, not in loc |
| 23 | `multiplier` scales `state_construction_mult`, `country_expenses_add = 1`, `country_minting_add = 1`, the building group line and the state lines of a country modifier | `cwp_fx_apply_modifiers`, `cwp_fx_sync_amounts`, comment | modifier tooltips with the flag on | one static modifier per size |
| 24 | `gdp` times `cwp_fx_revenue_share` is a weekly amount in the unit of `country_expenses_add` | `cwp_fx_values.txt` | the cost phrase against the budget's revenue line | rescale from the 2a log |
| 25 | `save_scope_as` before `trigger_event` reaches `cwp_fx.1` when several runs open in one pulse | `cwp_fx_open_run` | two runs under one anchor by console | store the follower in a variable on the anchor |
| 26 | `overlord.gdp`, `power_bloc.power_bloc_leader.gdp`, `global_var:cwp_fx_key.gdp` inside a value block | `cwp_fx_small_beside_candidate`, `cwp_fx_keeps_peg_to_key`, comment | `error.log`; the AI's choice in `cwp_fx.2` and `.3` | store GDP in a variable at the pulse |
| 27 | An effect parameter that is a variable or a scope link (`POINTS = var:...`, `WHO = power_bloc.power_bloc_leader`) | `cwp_fx_add_pt`, `cwp_fx_move_anchor` | `error.log`; an anchor change by the bloc control | one effect per case |
| 28 | `weeks_until_bankruptcy` for a country in surplus is not under 52 | AI rule A1 | the A1 choice of an AI at war with a surplus | add `cwp_fx_is_borrowing = yes` |
| 29 | Journal entry: `$EFFECT$` headers, the month count in the status line, `trigger_if` lines with `custom_tooltip` in an outcome trigger | `cwp_fx_journal_entries.txt` | shot G7 in each of the four states | one entry per crisis |
| 30 | A timed modifier removed before it expires; a timed modifier added again under its name (refresh or stack); `days = 30` on `add_modifier` with a `multiplier` | `cwp_fx_remove_timed_terms`, `cwp_fx_do_set_defense`, `cwp_fx_do_raise_gold_price` | switch the defense on, off and on within a week and read the modifier list | the code removes before it adds; if `days` fails use `months = 1` |
| 31 | The modifier type `building_group_bg_financial_services_throughput_add` lowers bank throughput | `cwp_fx_modifier_types.txt`, comment | a forced banking crisis, a bank building's tooltip | the vanilla `building_group_..._throughput_add` of the parent group |
| 32 | `building_gold_mine_throughput_add` on a country modifier reaches the country's gold mines | `cwp_fx_gold_price_mines` | raise the gold price, a mine's tooltip in a second country | a state modifier on states with a gold mine |
| 33 | `scope:cwp_fx_incumbent`, saved in a no-scope effect, read in a called effect and in a script value | `cwp_fx_challenger`, comment | the challenger step below | a global variable for the incumbent |
| 34 | `any_country` inside a script value with no scope | `cwp_fx_system_value` | the `system=` field at pulse 0 | compute it in the effect |
| 35 | `trigger_if` with `trigger_else = { always = yes }` in a scripted trigger | `cwp_fx_key_depth_ok` | a key currency is picked at the start with the cover flag on | two triggers |
| 36 | `GetGlobalVariable('cwp_fx_key').GetCountry` in event text | events `.3`, `.4` loc | the two events | save the key as an event scope |
| 37 | A custom loc of type country whose triggers read only global variables | `cwp_fx_cover_word` | the cover row of the tab | a scripted GUI per word |
| 38 | The generated `gui/budget_panel.gui` loads and the three vanilla tabs are unchanged | the tool | G1 against the baseline; `--check` | none: the tab cannot be reached without it |
| 39 | `has_revolution` as a country trigger | `common/script_values/cwp_fx_values.txt` (revolution pressure term) | a country in revolution shows the term in the pressure list | `is_revolutionary` on the civil war country only |
| 40 | `income` and `gdp` are in the same units | `common/script_values/cwp_fx_values.txt` (normal revenue) | console: print both for one country and compare with the budget panel | one calibration factor, frozen from the 2a log |
| 41 | GDP sums reach the pegged-share test in millions without overflow | `common/scripted_effects/cwp_fx_dynamics_effects.txt` (world step) | the W line of the log: the share is between 0 and 100 | divide each term by 1,000 before summing |

### Known placeholders

- **Numbers awaiting the 2a log:** `cwp_fx_revenue_share = 0.004` (weekly revenue over GDP; every money amount is a share of GDP times this), the depth thresholds `cwp_fx_depth_t1` to `_t3`, and the debt lines 0.1, 0.25 and 0.5 (shares of the credit limit). `fx_log.py` prints the first two.
- **Icons:** all eleven alerts use one vanilla texture; law icons are vanilla trade-policy icons; the modifiers use two vanilla coin icons.
- **Event pictures:** every event uses one vanilla video.
- **Game concepts:** none of the fourteen of spec 5.6 exists; the terms are explained only in tooltips. Needed before a hands-on session.
- **IMF entry lines:** nothing calls `cwp_fx_imf_programme_start` or `_success` yet, and the two body lines of spec 6.10 are not written. They belong to the international organizations files. Until then the Fund does not lock the stance.
- **Production-method weighting of bank levels:** depth counts unweighted levels. Decide before the depth thresholds are frozen, since a weighted measure gives other percentiles.
- **The forced outcome of the display entry** has one description for three endings (forced float, forced suspension, banks wound up); the review proposes three texts by `first_valid`.
- **Not done from the last review's nits:** a band around the 50% line of the system state (N8), removing the stale `cwp_fx_key` global when no candidate exists (N3), rounded money amounts in the cost phrases.

### The errata file

`docs/agents/areas/currency-spec-errata.md` lists every rule and number of the spec that the build changed, one line each with the reason. The spec file itself is never edited by a build; the next spec revision is written from that list.

## Rule (the one documented exception to vanilla)

Vanilla sets loan interest from a 20% base, rank multipliers and banking technologies. None of that describes 1946-2046, when interest depended on income level, the exchange-rate regime and central-bank policy. CWP sets the rate as a sum of named terms, each shown in the interest tooltip.

Stage 1 terms (percentage points):

| Term | Value | Where |
|---|---|---|
| World base | 2.0 | `zz_vanilla_static_modifiers.txt` base_values |
| Income tier A / B / C / D | +2.0 / +3.0 / +4.5 / +5.5 | `cwp_fx_income_a..d` |
| Same under Inconvertible Currency in a planned economy (state bank credit) | half of the above | `cwp_fx_income_a..d_administered` |
| Rank: superpower / great power / insignificant / unrecognized | -0.5 / -0.25 / +0.5 / +3.0 | `common/country_ranks` |
| Regime: gold / adjustable peg / hard peg / managed float / free float / inconvertible | -0.5 / 0 / -1.0 / +0.5 / 0 / 0 | the six laws |
| Key currency | -0.5 | `cwp_fx_key_currency` |
| Par value system member | -0.5 | `cwp_fx_par_value_member` |

Income tier = the country's GDP per head as a share of the key currency country's: A at 0.60 or more, B at 0.25, C at 0.10, D below (`cwp_fx_values.txt`). Other content that uses `country_loan_interest_rate_mult` still works and scales the whole sum.

Expected 1946 rates: USA 2.5, USSR 3.25, UK 3.25, France 4.25, India 6.25, Brazil 6.5, Egypt 7.0, ROC 7.0, unrecognized state 11.0. The engine's debt surcharge comes on top. Assumptions, none checked in game: USA superpower, tier A, key currency on gold; USSR great power, tier B, planned; UK great power, tier A, Fund member; France great power, tier B, Fund member; India great power, tier D, inside the British market (Hard Peg); Brazil major power, tier C, not a Fund member; Egypt minor power, tier D, Fund member; ROC major power, tier D, Fund member. The first load test replaces these with the real ranks and tiers. The ROC reaches the design's 8.0 or more only when stage 2 adds inflation; stage 1 has no general inflation condition, and the rule does not read the Chinese Civil War's own modifier.

## Laws

Law group `lawgroup_cwp_monetary_regime` (economy category), file `common/laws/cwp_monetary_regime.txt`:

- `law_cwp_gold_convertibility`: interest -0.5, trade advantage +5%.
- `law_cwp_adjustable_peg`: trade advantage +5%. First in the file and the default in every starting law package. (The design's bureaucracy -5% waits for stage 2b, with the buttons it pays for.)
- `law_cwp_hard_peg`: interest -1.0, trade advantage +5%.
- `law_cwp_managed_float`: interest +0.5.
- `law_cwp_free_float`: needs `floated_exchange_rates`; not with Command Economy.
- `law_cwp_inconvertible_currency`: trade advantage -10% (the design says -25%; the larger figure waits for a measured Eastern bloc run). The income term is halved only in a planned economy.

Only a currency authority may enact one (`cwp_fx_is_authority`: not a subject, or owns its market). A subject inside its overlord's market follows the market owner (`cwp_fx_follow_market_owner`).

## Start rule

Every starting law package sets Adjustable Peg, so no country is ever without a law in the group. `cwp_fx_assign_regime_by_rule` then gives every country a law at game start from conditions, with no country tags. First match wins: a decentralized country gets a managed float; a subject inside its overlord's market follows the market owner (Hard Peg, or Inconvertible Currency if the owner's is); a planned economy (Command Economy or Council Republic) gets Inconvertible Currency; a subject with its own market under an inconvertible overlord gets Inconvertible Currency; a country that cannot hold a parity (unrecognized, in revolution, secessionist, in default) gets a managed float; the rest get an adjustable peg. The key currency is the largest convertible economy (Fund members first) and gets Gold Convertibility. GDP may not exist on day 1, so the key currency and income tiers are set in the first month that any country has GDP (`cwp_fx_try_start`, monthly until `cwp_fx_started`). One month later the rule runs a second time (`cwp_fx_settle`), because Fund membership and other start state are set by journal entries after `on_game_started`.

AI in stage 1: Hard Peg and (for all but the key currency) Gold Convertibility carry -300, because stage 1 has no cost for giving up monetary policy and they would be strictly best. The key currency has -500 on leaving gold while the system is in force. Stage 2 and 3 replace these with real costs.

## State

- Country variables: `cwp_fx_tier` (1-4), `cwp_fx_income_applied` (tier, +10 for state bank credit), `cwp_fx_anchor` (country), `cwp_fx_key_var` (flag on the key currency), `cwp_fx_income_wanted` (transient).
- Global variables: `cwp_fx_key`, `cwp_fx_ref_gdppc`, `cwp_fx_par_value_system`, `cwp_fx_laws_assigned`, `cwp_fx_started`, `cwp_fx_settled`, `cwp_fx_start_pending` (transient).
- Yearly pulse refreshes the reference income, the tiers and the system terms (phase C1 of the pulse below).

## Stage 1 simplifications

- The key currency keeps its place while it exists. Replaced by the challenger rule of stage 3 while `cwp_fx_cover_live` is set.
- The par value system is in force while the key currency is on gold. Replaced by the pegged-share rule of stage 3 while `cwp_fx_cover_live` is set.
- No inflation, stance, parity, buttons or journal entries. These are stage 2.
- No hysteresis on income tiers: a country on a boundary may change tier from year to year.
- The income modifiers do not explain their thresholds to the player. A tooltip or concept comes with stage 2.
- A former subject keeps its Hard Peg or Inconvertible Currency after independence; the AI has +200 to return from an inherited inconvertible currency to an adjustable peg.
- `digital_financial_transactions` has no modifier left; it becomes the union gate in stage 4.

## Not yet verified

See the VERIFY list in the hand-over section, items 1 to 6 and 13. Law icons are stand-ins from vanilla trade-policy laws.

## Reviews

Two independent reviews on 3 Dec 2026: the design (`review-2.md`) and this build (`review-stage1-build.md`), both in the project's `reports/currency-design/` folder. Their stage 1 findings are applied; the first load test list is at the end of the build review.

## Prototype P0 and stage 2a: measure only (built 4 Dec 2026, untested in game)

Spec: `spec-stages-2-3.md`, revision 3.1, in the project's `reports/currency-design/` folder; sections 9.0 and 9.1 are the gates. Stage 2a measures and stores. No new script adds a modifier, enacts a law, fires an event, adds a journal entry or changes radicals, and no stage 1 trigger or effect that play reads has changed. The measured values reach only the Currency tab and the observer log. Stage 2b (below) lets them act, behind the global flag `cwp_fx_live`, which is off in a new game: without it the build behaves as stage 2a.

### State added

Country (every non-decentralized country unless noted): `cwp_fx_law_code` (1-6: gold, adjustable peg, hard peg, managed float, free float, inconvertible), `cwp_fx_inf` (0-3), `cwp_fx_press` and `cwp_fx_staples` (authorities), `cwp_fx_stance` (always 0 until 2b), `cwp_fx_mis` (-40 to +60, positive = overvalued), `cwp_fx_drift`, `cwp_fx_val` (-2 to +2), `cwp_fx_cap_binds` (flag, non-key gold), `cwp_fx_debt_review`, `cwp_fx_bank_levels`, `cwp_fx_depth` and `cwp_fx_depth_seen` (0-3), `cwp_fx_fragility` (0-5, shadow) and `cwp_fx_frag_step`, `cwp_fx_claims` and `cwp_fx_claims_direct` (anchors), `cwp_fx_was_follower` (flag), `cwp_fx_month_done` (timed, 20 days), `cwp_fx_m_war` (monthly steps at war since the last January count), `cwp_fx_war_counted` (flag: the last count took the year as a war year). Transient: `cwp_fx_depth_new`.

Global: `cwp_fx_cover` (shadow, 0-150), `cwp_fx_cover_prev`, `cwp_fx_cover_rising` (flag), `cwp_fx_cover_c1` to `_c7` (the year's terms; no c5 yet), `cwp_fx_elig_gdp`, `cwp_fx_fol_gdp_prev`, `cwp_fx_fol_gdp_now`, `cwp_fx_key_gdp_prev`, `cwp_fx_peg_share`, `cwp_fx_pulse_n` (0 at the start census, then 1 per January), `cwp_fx_log_auth`, `cwp_fx_log_locked`, `cwp_fx_debug` (the log switch). P0 only: country flag `cwp_fx_p0_test`, and `cwp_fx_p0_guard`, which only the console effect `cwp_fx_p0_guard_on` sets.

Treasury cash is never read: no script reads `gold_reserves` or any other treasury figure.

### Pulse

`on_yearly_pulse` calls `cwp_fx_yearly_pulse` (`common/scripted_effects/cwp_fx_dynamics_effects.txt`); `on_yearly_pulse_country` is no longer hooked (the on_action `cwp_fx_yearly_country` is gone). Order on 1 January:

1. The monthly step `cwp_fx_monthly` for every authority that has not had it this month (the mark `cwp_fx_month_done`). `on_monthly_pulse_country` calls the same effect behind the same mark, so the step runs once whichever fires first. In 2a the step leaves the mark, makes sure a debt record exists, counts the month in `cwp_fx_m_war` if the country is at war, and under `cwp_fx_debug` writes the P0 line.
2. World: `cwp_fx_refresh_world` (W1, W2, W7, stage 1), `cwp_fx_update_claims` (W3), `cwp_fx_update_cover` (W5; named `cwp_fx_shadow_cover` before stage 3), `cwp_fx_update_peg_share` (W6).
3. C1 `cwp_fx_refresh_country` (now with C1.2, a new country's start state, the law code stored again each January, and C1.4, stance legality, after C1.3); C1b `cwp_fx_update_banks`; C2 `cwp_fx_update_inflation` (authorities without a Hard Peg first, then those with one); C2b `cwp_fx_update_fragility`; C3 `cwp_fx_update_parity` (an authority without a parity law has its figure set to 0 first, so a later peg starts at par); C4 `cwp_fx_update_valuation`; C5 `cwp_fx_copy_owner` (locked subjects).
4. The log (`cwp_fx_log_pulse`), if `cwp_fx_debug` exists.
5. `cwp_fx_close_year_record` for every authority: the debt level the borrowing test compares with until next January, and `cwp_fx_m_war` back to 0.

A war year is six or more monthly steps at war since the last count (`cwp_fx_war_year`, `cwp_fx_war_year_months`). C2 stores the answer as `cwp_fx_war_counted`, which the tab's pressure list and the log read, so both agree with the stored sum.

`cwp_fx_settle` ends with `cwp_fx_start_values` (spec 2.9): start state for every country, the start figure of +15 (Adjustable Peg with `scaled_debt >= 0.5` or a state with devastation of 0.1 or more), the empty `cwp_fx_start_overrides`, then C4, C5, C1b, the three world shadows and the start census of the log.

What 2a measures of the rules: pressure terms p5 (war), p6 (dear staples) and p7 (imported inflation); the target and the law's cap; the step moving one a year; the parity figure moving by the inflation difference or one point toward par; the valuation ladder; depth by the two-January rule; fragility terms f2 and f6; cover terms c1 to c4, c6 and c7. Everything that needs the stance record (p1 to p4, p8, p9, f1, f5, c5) is 2b or later and counts as zero.

Every number is a named value in `common/script_values/cwp_fx_values.txt`. The depth thresholds `cwp_fx_depth_t1` to `_t3` are placeholders (0.3 / 1.0 / 2.5 bank levels per million of GDP): they are read from the 2a log (25th, 60th and 90th percentile in 1946) and frozen before 2b.

### Log

Console, before the first month ends and before switching to observer mode (the `effect` command needs a country): `effect cwp_fx_debug_on = yes` (`cwp_fx_debug_off` stops it). **A run without pulse 0 is void:** criteria 6, 9, 10, 11 and 13 read the start census, which is written only if the flag exists at the settle step, about a month in.

Each pulse then writes to `debug.log`, as inline `debug_log` strings in `cwp_fx_log_pulse` (the form every other `debug_log` of the mod uses):

| Line | Content |
|---|---|
| `CWPFX;C;...` | One per currency authority: law, tier, rank, `gdp` (millions), staples, `war` (war year as counted) and `war_months`, debt and its record, borrowing, revenue share, pressure, target, cap, step, figure, valuation, run test, both bank measures, depth, fragility and its terms |
| `CWPFX;A;...` | The authority's anchor, only when it has one |
| `CWPFX;L;...` | One per subject inside its overlord's market: `gdp`, both bank measures, depth, fragility |
| `CWPFX;W;...` | The world: key currency, its law and its claims (`key_claims`), the shadow cover and its terms, peg share, counts |
| `CWPFX;X;...` | The largest claims other than the key currency's |
| `CWPFX;M;...` | The monthly step (P0 check of the January order: once per country and before the `C` lines) |

`python3 tools/econ_bench/fx_log.py <debug.log> ...` (one file per run; a country is a run and a name) computes criteria 2 to 8 and 10 to 12 of spec 9.1 with a PASS or FAIL each, prints the counts for 9 and the list for 13, and names 1 and 14 as not computable from the log (error log and static check; screenshots). It also prints the revenue share with its spread and how often cover term c4 is on. For 10 and 11 it takes the 25th, 60th and 90th percentile of each bank measure at pulse 0 as the thresholds and applies them to the raw measure, without the two-January rule.

### Currency tab

- `gui/cwp_fx_currency_tab.gui`: only `cwp_fx_` types. `cwp_fx_currency_tab` is the tab content; `cwp_fx_row`, `cwp_fx_text_row`, `cwp_fx_action_row` and `cwp_fx_stance_selector` are the four own row types, 530 wide. Vanilla types used: `default_header`, `default_header_2texts`, `gold_progressbar_horizontal`, `bad_progressbar_horizontal`, `button_icon_round_action`, `divider_clean`.
- `common/scripted_guis/cwp_fx_sguis.txt`: `cwp_fx_tab_sgui` and seven `cwp_fx_show_*_sgui` (row visibility), the breakdown lists `cwp_fx_interest_terms_sgui`, `cwp_fx_pressure_terms_sgui`, `cwp_fx_drift_terms_sgui` (effects made of `custom_tooltip` lines, shown with `ExecuteTooltip`), and the P0 test control.
- `common/script_values/cwp_fx_gui_values.txt`: one guarded value per displayed number and three meters scaled to 0..1.
- `common/customizable_localization/cwp_fx_custom_loc.txt`: regime, anchor, key currency line, income tier, inflation, stance, valuation phrase and word, depth.
- Text: `localization/english/cwp/gui/cwp_fx_panel_l_english.yml`.

The tab shows stage 1 state live (regime, anchor, key currency and par value system, income tier, the interest terms with a breakdown) and the measured blocks (gold cover, peg share, Prices, Exchange Rate, Banks and Credit) under the line "Measured, not yet in force". A subject inside its overlord's market gets the read-only variant. With no player the content is hidden.

P0 test pieces, all marked `P0 TEST` and removed when P0 passes: the "Prototype Checks" block of the tab (a selector with one hidden and one blocked position, an action row, a 69-character sentence, a two-line breakdown), the scripted GUIs `cwp_fx_p0_*`, the variable `cwp_fx_p0_test`, the alerts `cwp_fx_p0_test_alert` and `cwp_fx_p0_guard_alert`, the console effect `cwp_fx_p0_guard_on`, in `common/alert_types/00_alert_types.txt` (both open `budget|cwp_currency`), and the `CWPFX;M` log line.

Placeholders: the alert texture is vanilla's `goods_icons/gold.dds`; the action row's round button uses vanilla's `button_icons/plus.dds`.

### The budget panel overwrite and its tool

The tab needs a fourth tab button in the vanilla budget panel, which only a same-name overwrite of `gui/budget_panel.gui` can add (exception 3 of the spec's documented exceptions). The mod keeps no hand-edited copy. `.claude/tools/make_budget_tab_override.py <vanilla gui/budget_panel.gui>` writes the mod's `gui/budget_panel.gui` from the vanilla file of the installed game: it adds 13 lines to the vanilla file (the header line, the seven `fourth_button` blockoverrides after the third tab's blocks, and `cwp_fx_currency_tab = {}` after the `assets` container inside `blockoverride "scrollarea_content"`, each insertion between `# CWP-BEGIN currency tab` and `# CWP-END`). The output is ASCII without BOM and with LF, as vanilla saves the file; `check_mod.py` knows it as a no-BOM file. The tool stops with exit code 2 and writes nothing when an anchor is not found exactly once or the input is not plain ASCII with LF.

**Re-diff duty.** After every game patch, and before every landing: `python3 .claude/tools/make_budget_tab_override.py --check <vanilla gui/budget_panel.gui>`. It strips the header and the marked blocks from the mod's file and diffs the rest against vanilla; a non-empty diff is exit code 1. Then regenerate with `--force`, re-run the check and re-shoot G1. `check_doc_facts.py` runs the same check whenever the overwrite exists and the game is found. Self-test (synthetic fixture, no game needed): `python3 .claude/tools/tests/test_make_budget_tab_override.py`.

`gui/budget_panel.gui` is not in the repository yet: the vanilla file is not on the build machine. Without it the game loads the tab type and nothing shows it.

### Steps on the test machine (Forge)

1. Baseline: shoot the three vanilla budget tabs before the overwrite exists (G1).
2. `python3 .claude/tools/make_budget_tab_override.py "<game>/gui/budget_panel.gui"`, then the same with `--check` (must print OK), then `file gui/budget_panel.gui` (ASCII text, no BOM, LF). Commit the generated file.
3. `python3 .claude/tools/check_mod.py gui common/scripted_guis common/alert_types` and `python3 .claude/tools/check_doc_facts.py`.
4. Launch under the lock (`cwp-vic`), 1946 start. Read `error.log` and `gui.log` oldest first and diff both against the baseline: no new line may name `cwp_fx`, `budget_panel`, the scripted GUIs or the alerts.
5. Screenshots (`cwp-gui-batch`, spec 9.4), each with `error.log` and `gui.log` diffed: **G1** every vanilla budget tab against the baseline, one more tab button; **G2** Currency tab, key currency on gold, calm: all blocks, nothing clipped, the cover meter drawn; **G4** a subject inside its overlord's market: read-only variant; **G5** an inconvertible planned economy, a Hard Peg, a float (set by console): the right rows shown and hidden; **G10** longest strings (regime, anchor adjective, "Strongly undervalued", the pressure breakdown): no overflow, no label cut, sentences wrap, the column scrolls; **G11** each breakdown tooltip (interest terms, pressure, drift, the P0 two-line test: the true line shows, the false one does not) and the confirmation window; **G12** set the test mark: the alert icon in the top bar, a click on it, and where it lands; **G13** observer mode for one month: no error lines; **G15** click each P0 control once and re-shoot: the mark is set and cleared, the selected mark moves, the blocked position and the round button grey out; **G18** the four own row types.
6. Record here the answers of spec 9.0, criterion 7 (those that 2a can see: the day `on_monthly_pulse_country` fires; what `scaled_debt` is measured against, and that it rises after a year of deficit; the other two need a 2b modifier) and criterion 5 (does any AI country hold `cwp_fx_p0_test` after a month: `any_country = { has_variable = cwp_fx_p0_test }` in the console).
7. Observer runs with `effect cwp_fx_debug_on = yes` set in the first month, before switching to observer mode (5 runs to 1966 for the 2a gate; a run without pulse 0 is void). In the first launch, before any long run, read `debug.log` after the settle step: the `CWPFX` lines must show numbers, not bracketed text. Then then `fx_log.py` on the `debug.log` files. Check on 1 January that each country's `CWPFX;M` line comes once and before its `CWPFX;C` line.
8. When P0 passes: remove everything marked `P0 TEST`. When 2a passes: freeze `cwp_fx_depth_t1` to `_t3` and add `cwp_fx_revenue_share` from the log.

### Deviations from the spec, and why

- The tool is `make_budget_tab_override.py` and it generates the overwrite as well as checking it (the spec has `gui_override_diff.py`, check only, beside a copied file): the vanilla file is not on the build machine, and a generated file cannot drift from a hand edit.
- The log runs before the debt record is stored (the spec lists C8b before C9), so that a line shows this year's debt against last year's and the borrowing test as the pulse saw it.
- The spec says the monthly hook "runs the debt record only" in 2a, while the record is "stored at each review". Minimal reading: the monthly step stores the record only where none exists; the pulse stores it for every authority each January.
- The world shadows (claims, cover, peg share) also run at the settle step, so that the tab and the start census have them in the first month. The spec does this from stage 3.
- The log names a country by its name, not its tag, and counts pulses (`n`) in place of the year: no tag or date function is confirmed in the reference. Pulse 0 is the start census.
- Depth thresholds are placeholders until the gate (above). The log prints both raw bank measures; the parser gives the percentiles.
- `cwp_fx_after_law_change` stores the law code only, as the file plan says. The code is also stored in `cwp_fx_set_law` and `cwp_fx_pick_key`, the two scripted `activate_law` sites, and again in C1 each January, in case `on_activate` runs before the new law is the active one. A country that leaves a parity keeps its figure until the next January count, which sets it to 0 (2b clears it at the law change).
- The months record for war (`cwp_fx_m_war`) is built now, not in 2b, so that 2a measures the same war term that 2b will apply.
- The log has three more line types than the spec's two (`A`, `L`, `X`): the anchor's name is printed only where an anchor exists, and locked subjects carry their own bank fields, which criteria 10 to 12 count.
- When the key currency role passes to another country, the shadow cover and the follower record carry over for one pulse (spec 6.1 resets the cover to 100). Left to stage 3, which builds the cover; one wrong c4 and c7 reading in the log that year.
- The second P0 alert tests `cwp_fx_p0_guard = 3`, a variable that only the console effect `cwp_fx_p0_guard_on` sets, so no country holds it until the tester runs that effect. (A variable that no script sets would itself log "used but never set".) The test: the alert stays quiet with no error line; after `effect cwp_fx_p0_guard_on = yes` it appears.
- "One cost value by ScriptValue" (9.0) is the income term of loan interest in points: the money costs `cwp_fx_cost_*` need `cwp_fx_revenue_share`, which the 2a log produces.
- The log switch has two small effects, `cwp_fx_debug_on` and `cwp_fx_debug_off`, so that the flag is set somewhere in script.
- C3 runs for authorities only: a locked subject's own figure stays 0 (spec 2.7).
- Added beyond the spec's custom loc list: `cwp_fx_key_line`, `cwp_fx_tier_word`, `cwp_fx_valuation_word` (the ladder's status word).
- The shared guides are corrected in a commit of their own (working rule 8): `.claude/rules/gui-gfx.md` names the budget panel overwrite as the one approved copy of a vanilla window, and `CLAUDE.md` rule 4 lists it as the fourth file without a BOM.

### Unverified

See the VERIFY list in the hand-over section, items 7 to 22.

## Stage 2b: the loop and the controls (built 4 Dec 2026, untested in game)

Spec sections 2, 3, 4.1, 5, 7 and 9.2. Banking beyond the measured readings (fragility, the banking crisis, the rescue, funding) is stage 2c; the gold cover's effects, the gold controls, `cwp_fx.3` and `.4`, AI group E and the challenger are stage 3. Their places are marked in the script with "stage 2c" and "stage 3" comments.

### The live switch

Everything of 2b acts only while the global flag `cwp_fx_live` exists (trigger `cwp_fx_is_live`). The spec names live flags for the cover and for funding and none for 2b; this one was added because the 2a gate is a hard gate and has not been run. Without the flag: every wanted modifier code is 0, no run opens, no control or alert exists, the AI chooses nothing, no event fires, a lost anchor is replaced silently, and the law guards and AI law weights are stage 1's. The month record and the 2b pressure terms are computed either way; they stay at zero because the stance cannot leave neutral.

- `cwp_fx_live_default` (`cwp_fx_values.txt`) is 0. Set it to 1 when the 2a gate has passed; new games then start live.
- Console, with a country selected: `effect cwp_fx_live_on = yes` (applies the modifiers at once), `effect cwp_fx_live_off = yes`.
- `cwp_fx_live_off` ends open runs and defenses without the ten-year mark, sets every stance and its month record to neutral, removes `cwp_fx_supported`, removes the nine timed modifiers of the controls and events (`cwp_fx_remove_timed_terms`), and removes every swap and state modifier (all wanted codes are 0). It keeps the measured record: the stocks, the devaluation memory, `cwp_fx_had_crisis` marks from before the switch, `cwp_fx_law_new`. None of these has an effect while the switch is off, and the stocks stop moving because the stance is neutral.
- Nothing of 2b is outside the flag. The Adjustable Peg's bureaucracy -5% is the modifier `cwp_fx_exchange_control_admin`, which `cwp_fx_sync_amounts` holds while the rules are live and the law is held (spec errata, line 3). With the flag off the six laws are as in stage 1.

### Placeholders that the 2a log must replace

`cwp_fx_revenue_share = 0.004` (weekly revenue over GDP; every money amount is a share of GDP times this) and the depth thresholds `cwp_fx_depth_t1` to `_t3`. `fx_log.py` prints both.

### Pulse and monthly step as built

1 January: the monthly step for every authority without the mark, W1 to W7, C1, C1b, C2, C2b, C3, C4, C5, then **C6** `cwp_fx_apply_modifiers` and `cwp_fx_inflation_radicals`, **C7** `cwp_fx_run_check`, **C8** `cwp_fx_ai_yearly` (AI authorities), the log, **C8b** `cwp_fx_close_year_record`.

`cwp_fx_monthly`, once a month per authority: the marks `cwp_fx_month_done` (20 days) and `cwp_fx_month_day` (5 days); **M0** the war month, the month by its stance (`cwp_fx_tight_month`, `cwp_fx_easy_month`, `cwp_fx_financing_month`; a Hard Peg authority that imports tight money works its stocks off), then `cwp_fx_stance_month` is set to the stance held; the flag `cwp_fx_borrowing_seen` for the tab; **M1** the defense; **M2** the run's counted months and the forced exit at 24; **M4** `cwp_fx_ai_run_monthly`; `cwp_fx_reprice`.

| Rule | As built |
|---|---|
| Month type | The loosest stance held on any day (`cwp_fx_stance_month`). The first stance change within five days of the step sets the whole month |
| Tight month | `cwp_fx_m_tight` +1; `cwp_fx_tight_bank` +1 (at most 23); one month off the easy stock while inflation is stable or moderate, else off the financing stock while prices are stable; on an adjustable peg or gold with the figure above 0, every fourth month takes one point off `cwp_fx_mis` |
| Easy, financing month | The count and the stock +1 (at most 36, 60); the tight bank to 0; on an adjustable peg every fourth month adds a point |
| Tight credit (p1) | At C2, a bank of 12 or more pays 12 and sets `cwp_fx_tight_credit` for the pulse |
| Pressure | C2 stores each term (`cwp_fx_tight_credit`, `cwp_fx_p23_counted`, `cwp_fx_p4_counted`, `cwp_fx_war_counted`, `cwp_fx_staples`, `cwp_fx_p7_counted`, `cwp_fx_p8_counted`, `cwp_fx_p9_counted`) and `cwp_fx_pressure` sums the stored terms, so the tab's list cannot disagree with the sum |
| Step | One a year; at once to the target with a financing month and 12 or more months of earlier monetized debt; no fall in the first year after financing ends. Hyperinflation needs a financing month or a revolution. Managed float caps at high, at hyperinflation with a financing month |
| Parity (C3) | The inflation difference; one point toward par only when there is none and no point came from the stance that year (`cwp_fx_par_moved`) |
| Valuation (C4) | Parity: the ladder. Free float: step -1 easy, +1 tight. Managed float: the same at half size (codes -5, 5). `cwp_fx_val_wanted` holds the modifier code; a locked subject copies its owner's |
| Modifiers | Five swap groups with a stored code each (`_inf_`, `_stance_`, `_val_`, `_depth_`, `_credit_applied`), and six state terms that `cwp_fx_sync_amounts` adds or removes (`cwp_fx_financing_income`, `cwp_fx_monetized_debt_cost`, `cwp_fx_reserve_drain`, `cwp_fx_run_drain`, `cwp_fx_defense_cost`, `cwp_fx_run_on_currency`). A held amount is re-priced only by `cwp_fx_reprice`, monthly |
| Run | Opens at C7 at step +2 while borrowing, or at an effective figure of 40. Closes on the day the step is +1 or lower (`cwp_fx_recompute_self`), at C7 when neither condition holds, on leaving a parity, or by the forced exit. Every ending sets `cwp_fx_had_crisis` (120 months) |
| Law change | `cwp_fx_law_change_rules`, before the new code is stored (spec 2.11) |
| Lost anchor | Live, authority with a parity: event `cwp_fx.2` with the first fitting candidate in `cwp_fx_anchor_cand`. Otherwise silent, as stage 1 |

### Controls

Each scripted GUI in `cwp_fx_sguis.txt` has `is_valid = cwp_fx_can_<name>` and an effect of one `custom_tooltip` and the hidden `cwp_fx_do_<name>`; the AI calls the same pairs from `cwp_fx_ai_yearly` and `cwp_fx_ai_run_monthly`. No scripted GUI has AI fields.

| Control | Scripted GUI | Trigger, effect |
|---|---|---|
| Stance | `cwp_fx_stance_tight_sgui`, `_neutral_`, `_easy_`, `_financing_`; marks `cwp_fx_is_<stance>_sgui` | `cwp_fx_can_stance_<x>`, `cwp_fx_do_set_stance = { STANCE = 1 / 0 / -1 / -2 }` |
| Anchor | `cwp_fx_anchor_overlord_sgui`, `_bloc_`, `_key_` | `cwp_fx_anchor_offered` and `cwp_fx_can_anchor = { WHO = }`, `cwp_fx_do_set_anchor = { WHO = }` |
| Devalue to par, to a competitive rate, revalue | `cwp_fx_devalue_par_sgui`, `cwp_fx_devalue_competitive_sgui` (confirmation), `cwp_fx_revalue_sgui` | `cwp_fx_can_devalue_par`, `_devalue_competitive`, `_revalue`; `cwp_fx_do_...` |
| Defense | `cwp_fx_defend_sgui` (a switch) | `cwp_fx_can_set_defense`, `cwp_fx_do_set_defense` |
| Exchange controls, float | `cwp_fx_exchange_controls_sgui`, `cwp_fx_float_sgui` (both with confirmation) | `cwp_fx_can_exchange_controls`, `cwp_fx_can_float`; `cwp_fx_do_...` |
| Currency reform | `cwp_fx_reform_sgui` (confirmation) | `cwp_fx_can_currency_reform`, `cwp_fx_do_currency_reform` |

The tab gained the crisis banner, the anchor rows, the reform row, the memory and borrowing rows with the parity decisions, and the stance selector with its four lines. "Measured, not yet in force" shows only while the flag is off.

Also built: six alerts in `common/alert_types/00_alert_types.txt` (`cwp_fx_run_alert`, `_hyperinflation_`, `_overvalued_`, `_high_inflation_`, `_imported_inflation_`, `_anchor_`; the texture is the same stand-in as the prototype's); the display entry `je_cwp_fx_crisis` (`common/journal_entries/cwp_fx_journal_entries.txt`), added by `cwp_fx_sync_crisis_entry` and removed by its own outcomes when `cwp_fx_run` is gone; events `cwp_fx.1` (the anchor's support), `cwp_fx.2` (lost anchor), `cwp_fx.5` (forced exit, players) in `events/cwp_fx_events.txt`, with a stand-in picture; the modifiers of spec 4.1 without the banking keys; in the law file the adjustable peg's bureaucracy term, the guards (no peg for the key currency; no stricter parity with a devaluation remembered or within ten years of a run) and the weights of spec 7.3.

### AI

Yearly at C8 (`cwp_fx_ai_yearly`): the roll `cwp_fx_ai_roll`; group A (A0 IMF programme, A1 financing at war within a year of bankruptcy, A2 tight, A2b tight by a second roll of 30 or to work monetized debt off, A4 neutral); group B on an adjustable peg with no run (B1 to B5); group D (reform when at peace, not in default and not borrowing). Monthly in a run (`cwp_fx_ai_run_monthly`): C0 wait while the anchor has a run, C1 defend, C1b keep defending up to 24 months, C2 float on a second run within ten years, C3 devalue to par, C4 exchange controls. A3 (easy money in a banking crisis) and group G are 2c, so no AI country holds easy money in 2b; group E is stage 3.

### Lines to hand over (files of the international organizations content, not edited here)

- `cwp_imf_request_standby_button`, `possible`: add `has_variable = cwp_fx_run` as a further qualifying condition.
- `je_cwp_imf_programme`: `cwp_fx_imf_programme_start = yes` in `immediate`, and `cwp_fx_imf_programme_success = yes` in its success outcome. The lock itself is already in the stance triggers (`cwp_fx_imf_programme_running`).

### Test list for the 2b gate (spec 9.2; five runs to 1976 with `cwp_fx_live_on`, against five control runs)

1. No country in hyperinflation for more than 5 years in a row; every hyperinflation follows monetary financing within two pulses, or a revolution.
2. At least 60% of authority-years at price stability; at most 10% at high inflation or worse.
3. In three runs of five, two of the five largest economies that started at +15 devalue within 8 years.
4. 5 to 15 devaluations a decade worldwide.
5. Under 10 runs open at once; none longer than 48 months; at least half end by a choice; no country supported twice in one run.
6. No AI authority uses monetary financing at peace, holds easy money, changes its stance outside C8, or changes regime by enactment twice in five years.

`tools/econ_bench/fx_log.py` computes criteria 1 to 7 from the log (the C lines' `stance`, `open`, `ai` and month fields, and the event lines `CWPFX;E`, one for every control used, run opened or ended, support given and regime enacted, with `p=1` when it happened inside step C8). It prints the numbers of the rest: 8, 9 and 12 are read against the control run with `tools/econ_bench`, 10 and 11 are shots and a hands-on session, 13 is two console arms compared by the `dry=` field.
7. Defaults: mean not above control plus 2; no great-power default that control lacks; the median defaulted AI state at stable or moderate prices.
8. Bureaucracy deficits: mean not more than 10% above control.
9. World-market trade volume within 10% of control in 1956 and 1966.
10. Shots G1 to G7 and G10 to G16 of spec 9.4; no new lines in `error.log` or `gui.log`.
11. A hands-on session of ten years: no control used twice without the state changing; the four lines under the selector understood.
12. Private construction within 5% of control worldwide, and within 15% for market economies at depth 0 and 1.
13. Two console arms: taxes moved on the day of each monthly step leave `cwp_fx_dry_months` equal to the twin's; financing with neutral set on 31 December and financing again on 2 January gives the twin's inflation path.

Plus the measured arm for the inconvertible currency's trade term (-25% against -10%).

### Deviations from the spec in 2b, and why

- The live flag and its default of off (above).
- `cwp_fx_recompute` (the country and every country anchored to it) is used by controls, law changes and events. The monthly step uses `cwp_fx_recompute_self`: a point of parity credited to an anchor would otherwise loop over all countries once per authority each month. Followers read their anchor's new figure at the next January count.
- Leaving a parity at +10 or more by an ordinary enactment adds to the devaluation memory; the scripted routes (float control, forced exit, event) do not. The spec's variable table says "leaving a parity law at +10 or more"; section 2.11 says ordinary enactment. The narrower rule was taken. The route is marked by the transient `cwp_fx_route_scripted`.
- Variables beyond the spec's table: `cwp_fx_par_moved`, the counted terms `cwp_fx_p23_counted`, `_p4_`, `_p9_`, `cwp_fx_p7_counted`, `cwp_fx_p8_counted`, `cwp_fx_fin_counted` (the financing months of the last counted year, so the cap and the target the tab shows do not move between January counts), `cwp_fx_credit_applied`, `cwp_fx_defend_earn`, `cwp_fx_run_loose`, `cwp_fx_borrowing_seen`, `cwp_fx_anchor_cand`, `cwp_fx_forced_mark` (30 days, so the display entry can show the forced ending), `cwp_fx_val_wanted` on authorities as well as subjects (a subject copies a stored code; a script value read through a scope link is unverified), the transient `cwp_fx_in_law_change` and `cwp_fx_log_ev`, and the globals `cwp_fx_in_pulse` and `cwp_fx_recompute_due` (step C8).
- Order differences that change no result: the log line is written before C8b; `cwp_fx_reprice` runs at the end of the monthly step, not in M0; C3 first sets the figure of an authority without a parity to 0; `cwp_fx_par_moved` is removed at C8b; the start values run C1b before `cwp_fx_apply_modifiers`; W7 runs inside `cwp_fx_refresh_world`, before W3; inside C8 a control recomputes its own country and one pass over all countries follows the AI's choices (`cwp_fx_recompute_due`), in place of one loop per choice.
- Rules that differ from the spec are listed in `docs/agents/areas/currency-spec-errata.md`: the defense's earning rule, the new-low rule of the forced exit, the Adjustable Peg's bureaucracy term, three AI rules, the day of the lost-anchor event after a law change, and the record the anchor's AI reads for its support.
- A save made on the 2a commit lacks the 2b variables (C1.2 re-initializes only when `cwp_fx_law_code` or `cwp_fx_inf` is missing). No such save exists; start a new game on this branch.
- Three effects where the file plan has one `cwp_fx_do_realign`: the AI table names them separately.
- `cwp_fx.2` is titled "The Anchor of Our Currency Is Lost": the old anchor may no longer exist, so it cannot be named. With no candidate the event's single option carries out the float.
- The display entry's condition lines are wrapped around `cwp_fx_run`, so the entry ends exactly when the run does and no second copy of the rule exists.
- Cost phrases show the weekly amount as a whole number, not rounded to two significant figures (no rounding format is confirmed).
- The law descriptions already end with what each law locks; they were not changed.

### The defense, as built (review finding E1, and the first-month charge)

Switching the defense on charges the first month in full: the 30-day modifier `cwp_fx_defense_cost_first` (5% or 10% of normal weekly revenue), which stays when the switch goes off. The running cost `cwp_fx_defense_cost` starts at the first monthly step and runs by the day while the switch is on. Nothing is paid back. Earnings are counted at the monthly step. A month is earned only if the defense was already on at the step before it. An earned month is spared from the forced-exit count; two earned months are one point off the figure (`cwp_fx_defend_earn`, `cwp_fx_defense_point`). The step that first finds the defense on earns nothing, and switching off sets both counts to 0.

| Schedule | Paid days | Earned |
|---|---|---|
| Held from the day after a monthly step | 30 at once (to the first step, which earns nothing), then 30 a month | A spared month for every 30 days from the second step; a point for every 60 days from the third step |
| On the day before step N, then held | 30 at once, and the running cost from step N: 60 paid days at step N+1 | The same as above for the same paid days: no day of the month is a cheaper day to begin |
| On the day before step N, off the day after step N+1 | 61 | One spared month at step N+1. No point, ever |
| On the day before step N, off the day after step N+2 | 91 | Two spared months and one point, which holding from a step buys for 90 |

So a spared month never costs less than 60 paid days from switch-on, a point never less than 90, and every new start costs 30 unearned days. The great power of spec walk 8(g)3 (+27, defense on from 1 January): nothing on 1 February (that month counts), a spared month from 1 March, points on 1 April, 1 June and 1 August, when the run ends at +24: seven months of 5%, 2.9% of a year's revenue, where the spec's walk has six months and 2.5%.

### The forced exit's new low (review finding E2)

`cwp_fx_debt_low` stores the debt as an amount (`cwp_fx_principal`, the engine's value link `principal`), not as a share of the credit limit, so a growing credit limit cannot make a new low. A month is spared only when the principal is at least 2% under the lowest principal stored since the run opened (`cwp_fx_new_low_share = 0.98`, `cwp_fx_debt_low_line`). Sparing every month takes a repayment of 2% of the debt a month, which is 38% of it over the 24 months.

### Not built

- The fourteen game concepts of spec 5.6: the mod has no `common/game_concepts` folder and no concept of its own in `localization/english/cwp`, so none was added (the review rates this "can wait for the gate").
- Own icons for the alerts and the entry.
- Rounded copies of the weekly money amounts in the cost phrases (they print as whole numbers).

The prototype block of the tab is still in the files and is shown only while the debug switch `cwp_fx_debug` is set (`cwp_fx_show_p0_sgui`), so it is absent from any shot taken without it.

### Unverified in 2b

See the VERIFY list in the hand-over section, items 11 to 13, 18, 20 and 23 to 30.

## Stage 2c: banking (built 4 Dec 2026, untested in game)

Spec section 6A, control 12 of 5.1.5, the banking parts of 5.6, AI group G and rule A3. Script: `common/scripted_effects/cwp_fx_banking_effects.txt`. Everything acts only while `cwp_fx_is_live` holds.

### Rules as built

- **Fragility** (C2b, `cwp_fx_update_fragility`): six terms, each stored as counted (`cwp_fx_f1_counted` to `cwp_fx_f6_counted`), summed in `cwp_fx_frag_step`; fragility stays 0 to 5. Not counted while a banking crisis is open. `cwp_fx_frag_rose` marks a rise at the last count; `cwp_fx_frag_top` counts January counts in a row at 5.
- **Banking crisis** (C7, `cwp_fx_bank_check`): opens when depth is 1 or more, fragility is 3 or more and a shock holds (`cwp_fx_bank_shock`): a run opened or a forced exit happened since the last count (`cwp_fx_run_seen`, `cwp_fx_forced_seen`), a default that began since the last count, a bust (`cwp_fx_bank_bust`: three tight months in or after a loose year), two counts at fragility 5, or funding that became very dear since the last count. Each later count adds a year and heals by `cwp_fx_bank_heal`; it ends at fragility 1 or less, or at the fifth count.
- **Terms**: `cwp_fx_banking_crisis` (bank throughput, investment and construction, scaled by depth) and `cwp_fx_banking_crisis_rate` (+1.0 point). In a twin crisis each month of the run counts twice toward the forced exit. p12 (credit boom, +1) is the flag `cwp_fx_p12_counted`.
- **Rescue** (control 12, `cwp_fx_do_bank_rescue`): ends the crisis at fragility 1; `cwp_fx_bank_rescue_cost` for 12 months (5% of normal revenue, 10% at depth 3); `cwp_fx_bailed` for ten years. Not offered while the cost of an earlier rescue is still being paid.
- **Funding** (`cwp_fx_update_funding`): dormant. `cwp_fx_funding` is 0 unless the global flag `cwp_fx_funding_live` exists. The deposits change sets it from its start-up effect with `cwp_fx_funding_live_on = yes`; `cwp_fx_funding_live_off` is the console twin. With it: the three funding modifiers, fragility term f4 and the funding shock. The deposits good and the bank production methods are not touched here.
- **AI**: G1 (rescue only at depth 2 or 3, not borrowing), A3 (easy money in a banking crisis), and A2b does not tighten into one.
- **Display**: the banking banner and the live Banks and credit block of the tab; alerts `cwp_fx_bank_crisis_alert` and `cwp_fx_fragile_banks_alert`; the entry `je_cwp_fx_crisis` shows the lines of the crises that are open.
- **Log**: C lines carry `f1` to `f6`, `bc`, `p12`, `target_no12`; L lines `bc`; E lines 30 (opened, with `shock`), 31 (ended), 32 (recapitalized).

### Gate notes (spec 9.2c; five runs to 1976; game tests come later)

`tools/econ_bench/fx_log.py` prints these under "stage 2c" when the log has the `bc` field.

1. Between 1 and 15 banking crises a run worldwide.
2. None open at more than five counts; none reopens in a country within three years.
3. No great power enters one without one of the five shocks (the log's `shock` field; very dear funding is not one of them).
4. Twin crises in at least two runs of five, and every one ends.
5. No AI country at depth 0 or 1 recapitalizes; none while borrowing.
6. p12 changes the inflation step in under 5% of authority-years (`target` against `target_no12`).
7. 2b criteria 1, 2, 5 and 7 still hold. Shots G9 and G12.

### Steps on the test machine for 2c

Start a new game. Every console line needs a country selected. Steps 2 to 9 need `effect cwp_fx_live_on = yes` first.

1. Flags off: load check. `error.log` has no line for `cwp_fx_banking_effects.txt`, `cwp_fx_modifier_types.txt` or the new modifiers; after one January no country holds `cwp_fx_banking_crisis`.
2. Pick a country whose Banks and credit block of the tab shows a depth of "shallow" or more (depth 1 to 3). At depth 0 ("rudimentary") nothing below happens: no crisis can open.
3. Open a crisis: `effect set_variable = { name = cwp_fx_fragility value = 3 }`, `effect set_variable = cwp_fx_run_seen`, `effect cwp_fx_bank_check = yes`. Expect the banking banner, the red alert, the entry with the banking lines only, and `cwp_fx_banking_crisis` and `cwp_fx_banking_crisis_rate` in the modifier list, the first at the size of the depth. Check a bank building's throughput (VERIFY 31).
4. Twin crisis: on the same country, if it holds a parity law, `effect cwp_fx_open_run = yes`. The entry's status changes to the twin line; with `effect cwp_fx_debug_on = yes` the E lines show `dry=` rising by 2 for each counted month.
5. The rescue: press "Recapitalize the banks". Confirmation window; the cost as a weekly amount; the crisis and both modifiers gone; the entry concluded (through the plain outcome if no run is open). The control is then disabled while `cwp_fx_bank_rescue_cost` lasts.
6. The fifth-count end: open a crisis as in step 3 on another country, then `effect set_variable = { name = cwp_fx_bank_crisis_years value = 4 }`, `effect set_variable = { name = cwp_fx_fragility value = 4 }`, `effect set_variable = { name = cwp_fx_m_tight value = 3 }` (three tight months: no healing), then `effect cwp_fx_bank_check = yes`: the entry concludes through the forced outcome.
7. A subject inside its overlord's market, crisis opened as in step 3: banner and red alert, no rescue row.
8. A default as a shock: a country at fragility 3 that goes into default opens a crisis at the next January count, and after the crisis ends it does not reopen while the same default lasts.
9. `effect cwp_fx_funding_live_on = yes`, then a January count: the funding row of the tab appears and one of the three funding modifiers may be held. `effect cwp_fx_funding_live_off = yes`: row and modifier gone on the day.
10. Flag states: `effect cwp_fx_live_off = yes` with a crisis open: the modifier list of that country before and after (nothing of 2c may remain).
11. Five observer runs to 1976 with `cwp_fx_live_on` and `cwp_fx_debug_on` set in the first month; read them with `python3 tools/econ_bench/fx_log.py <debug.log> ...` (its self-test: `python3 .claude/tools/tests/test_fx_log.py`).

## Stage 3: gold cover, par value system, key currency role (built 4 Dec 2026, untested in game)

Spec sections 4.2, 5.4, 5.5 (`cwp_fx.3`, `cwp_fx.4`), 6, AI group E, p11. Script: `common/scripted_effects/cwp_fx_gold_effects.txt`.

### The switch

Stage 3 acts while `cwp_fx_cover_is_live` holds: the live rules and the global flag `cwp_fx_cover_live`. `cwp_fx_live_on` sets the flag, and a new game sets it when `cwp_fx_live_default` is 1. `effect cwp_fx_cover_live_off = yes` holds stage 3 back in a live game (stage 1's rules for the key currency and the par value flag return, the cover is measured only); `effect cwp_fx_cover_live_on = yes` brings it in. `cwp_fx_live_off` removes the flag, the band, the gold terms and the run count, and returns the par value flag to stage 1's rule.

### Rules as built

- **Cover** (W5, `cwp_fx_update_cover`): the yearly terms c1 to c4, c6, c7 as in 2a, now in force. Between counts: +5 for every twelve tight months, a point each time five twelfths of one are complete (`cwp_fx_cover_tight_month`), +1 for every two earned months of defense, +20 from a gold price rise, +2 when a follower revalues. Off gold the cover is kept; war and debt lower it and the peace term raises it up to 75.
- **Band** (`cwp_fx_apply_cover_band`, global `cwp_fx_cover_band`): 0 sound, 1 thin (under 75), 2 short (under 50), 3 run (under 25); read at W5 and after every change of the cover; removed off gold. `cwp_fx_sync_amounts` holds `cwp_fx_cover_short` (+0.5) at 2 and 3, and `cwp_fx_cover_run` (+2.5) with `cwp_fx_cover_run_drain` (5% of normal revenue) at 3.
- **Stall count** (`cwp_fx_gold_stall`, 0 to 3, AI rule E5): +1 at a January count when the cover was under 50 as the count before left it (`cwp_fx_cover_jan`) and the year since was a tight year. Walk 8(c) in debt, from the code: 46 after counts 11 to 14 with stall 1, 2, 3 at counts 12, 13, 14; the AI raises the price on 1 February after count 14 (66); 66 after count 15, then 61, 56, 51, 46 at count 19; stall 1, 2, 3 at counts 20, 21, 22; the AI suspends on 1 February after count 22. Out of debt the stall is 2 at count 31. Both as the spec's walk.
- **Run on gold** (M3): `cwp_fx_run_months` on the key currency counts each month at band 3 that is not an earned month of defense; at 24, `cwp_fx_forced_suspension`. The count is 0 whenever the band is under 3.
- **Defense of the gold price**: the same switch and the same earning rule as the defense of a par value (errata line 1); 10% of revenue at band 3; a point of defense is a point of cover.
- **Raise the gold price** (`cwp_fx_do_raise_gold_price`): cover +20, own figure -20 and not under -24, influence -10% for 24 months, `cwp_fx_gold_price_mines` on every country for 60 months, `cwp_fx_gold_raised` until the cover is 75 or more.
- **Suspend** (`cwp_fx_do_suspend_gold`), the forced suspension, and an ordinary enactment all run `cwp_fx_suspend_convertibility` from the law change: the band and its terms end, the system state and every country's system terms are read again on the day, and every authority that pegs to the key currency gets `cwp_fx.3` (keep the peg; peg to the overlord or bloc leader when one fits; float). A return to gold runs `cwp_fx_resume_convertibility`.
- **System state** (W6, global `cwp_fx_system`): 1 par value system (key currency on gold and at least 50% of eligible GDP pegged to it), 2 pegs to a floating key currency, 3 generalized floating. W7: `cwp_fx_par_value_system` exists while the state is 1. A change is logged and reported to players by `cwp_fx.4`.
- **Members when it ends**: the par value member term goes on the day (`cwp_fx_apply_system_terms` for every country); nothing else is forced on them.
- **Key currency role**: W1 drops a holder with Inconvertible Currency and picks by `cwp_fx_pick_key_live` (largest claims if a tenth of eligible GDP, else the largest candidate economy, a Fund member first; the depth test is dropped when no candidate passes it). W4 `cwp_fx_challenger`: the candidate with the largest claims takes the role when they are a quarter above the incumbent's and a tenth of eligible GDP. The new holder starts at cover 100.
- **p11** scarce reserves (-1): flag `cwp_fx_p11_counted`.
- **AI**: group E at the monthly step (`cwp_fx_ai_gold_monthly`, E1 to E5, no roll); A2 holds tight with the cover short at peace; the -500 law weights are replaced by `cwp_fx_weight_key_pegs`, `cwp_fx_weight_key_leaves_gold`, `cwp_fx_weight_key_returns_to_gold`.
- **Display**: the World block is in force (band word, thin line, the cover's terms in its tooltip); the gold banner with the three controls for the key currency under 50; alerts `cwp_fx_gold_run_alert`, `cwp_fx_gold_short_alert`, `cwp_fx_key_gold_run_alert`; the entry shows the run on gold.
- **Log**: W lines carry `c5` (points tight money earned in the year before), `band`, `system`, `stall`; C lines `p11`, `target_no11`; E lines 40 gold price raised, 41 suspended by the control, 42 forced suspension, 43 left gold by any route, 44 role taken, 45 system state changed, 46 return to gold, 47 and 48 defense of the gold price on and off.

### The two test arms

Console effects, any country selected: `effect cwp_fx_arm_a_on = yes` / `_off`, `effect cwp_fx_arm_b_on = yes` / `_off`. They hold the inputs of the cover, not the country itself: under arm A the cover counts the key currency as at peace, at stable prices, on a neutral stance and with debt under a tenth of its credit limit; under arm B, from the fifth January count, as at war with debt of half its credit limit or more, and AI rule E1 reads the same. One command at the start of the run replaces a console script at every pulse.

### Gate notes (spec 9.3; ten base runs to 1990 and three of each arm; game tests come later)

`fx_log.py` prints these under "stage 3" when the W lines have the `band` field.

1. Day 1: cover 100, system state 1, peg share 50 or more.
2. Arm A: on gold in 1990 in every run, cover never under 75.
3. Arm B: convertibility suspended before the nineteenth count in every run.
4. Base runs: the cover's path equals the sum of its logged terms; no suspension without a logged cause; the short band stored wherever the cover fell under 50; a returning key currency resumes from its kept cover.
5. The start's key currency holds the role in 1990 in at least 8 of 10 runs.
6. After a suspension no follower enters a run because of it within 12 months; within ten years the state is 2 or 3 and was reported.
7. p11 changes the inflation step in under 20% of the years of pegged authorities.
8. 2b criteria 1, 2, 5, 7 and 10 still hold to 1990. Shot G8.

### Steps on the test machine for stage 3

Start a new game. Every console line needs a country selected. Steps 2 to 12 need `effect cwp_fx_live_on = yes` first (it also sets `cwp_fx_cover_live`); play them as the key currency country unless the step says otherwise.

1. Flags off: load check. No `error.log` line for `cwp_fx_gold_effects.txt`, events `cwp_fx.3` and `cwp_fx.4`, or the three gold alerts. The tab says "measured, not yet in force" beside the cover.
2. Day 1 of the live game: cover 100, band word "sound", system line "Par value system", peg share 50 or more.
3. Short: `effect set_global_variable = { name = cwp_fx_cover value = 45 }`, `effect cwp_fx_apply_cover_band = yes`. Expect the gold banner with three controls, the list alert, +0.5 in the interest tooltip.
4. Run: the same with 20. The red alert, the entry with the gold line, +2.5 more and the drain modifier.
5. Tight money for twelve months from a cover of 43: points at the third, fifth, eighth, tenth and twelfth monthly count. With `cwp_fx_debug_on`, read `stall=` in the W line each January: it rises by 1 at each count where the cover was under 50 after the count before and the year was tight, also when the cover of the day is 50 or more.
6. Raise the gold price at 20: cover 40, the run terms gone on the day, figure -20, the control disabled, `cwp_fx_gold_price_mines` on a second country (VERIFY 32).
7. Forced suspension: at a cover under 25, `effect set_variable = { name = cwp_fx_run_months value = 23 }`, then one month with no defense: Managed Float, `cwp_fx.5` with the gold text, legitimacy -10.
8. Suspend by the control (new game or before step 7) with a second player pegged to the key currency: `cwp_fx.4` for both, `cwp_fx.3` once for the follower with the right options, the par value member term gone on the day.
9. Re-enact Gold Convertibility by the ordinary route: the kept cover and its band are back on the day; the run count starts at 0.
10. Challenger: on a second country that could hold the role, `effect set_variable = { name = cwp_fx_claims value = N }` with N at 1.25 times the `key_claims=` of the last W line and at least a tenth of its `elig=`, then `effect cwp_fx_challenger = yes`. The role moves, cover 100, the old issuer keeps its law and takes the new one as its anchor, `cwp_fx.4` once.
11. Flag states: in the state of step 3, `effect cwp_fx_cover_live_off = yes`: the issuer's modifier list before and after (the gold terms go; the par value flag follows stage 1's rule). `effect cwp_fx_cover_live_on = yes` brings them back. Then `effect cwp_fx_live_off = yes`: the modifier lists of three countries before and after. A cover that fell in shadow can put the issuer straight into a short cover or a run when the flag goes on mid-game; start test games live.
12. Arm runs: `effect cwp_fx_arm_a_on = yes` or `effect cwp_fx_arm_b_on = yes` on day 1, then observe to 1990.
13. Ten base runs to 1990 with `cwp_fx_debug_on`; read them with `fx_log.py`. An issuer on tight money for more than six years in a row without a gold price rise or a suspension would mean the stall count is not working.

### Deviations from the spec in 2c and 3, and why

- Stage 3 has its own switch `cwp_fx_cover_live` beside the live flag (the spec names it); the 2b live switch sets it, so one console command still brings in everything.
- The arms hold the cover's inputs instead of forcing the country by console at every pulse (errata line 9).
- The entry's gold line ends at a cover of 25 or more, where the entry itself ends, not at 50 (errata line 10).
- A banking crisis wound up at the fifth count ends the entry through its forced outcome (`cwp_fx_forced_mark`).
- The log's `shock` field is 1 only for the five shocks of criterion 9.2c.3; a crisis opened by very dear funding logs 0.
- `c5` in the W line is the points of the year before the count; the yearly sum check leaves it out, as the spec's c5 is not a yearly term.
- The stall count, the mark of a price rise and the run months are variables on the key currency country, and go with `cwp_fx_drop_key`.
- Bank levels are not weighted by production method (as in 2a).
- The stall count tests the cover as the last January count left it (`cwp_fx_cover_jan`), not the cover of the day (errata line 12). A gold price rise sets that stored cover to the raised cover.
- Borrowing compares the debt principal with the principal at the last January count (`cwp_fx_principal_review`); the "heavily indebted" line stays a share of the credit limit (errata line 13). `cwp_fx_is_borrowing` is the one definition and every rule reads it.
- The cover's debt terms c3 and c6 read the highest share of the credit limit in use at any monthly step of the year (`cwp_fx_debt_high`), not the debt on 1 January (errata line 14).
- A default and very dear funding are shocks only at the first January count that finds them (`cwp_fx_default_was`, `cwp_fx_funding_was`) (errata line 15).
- A subject inside its overlord's market is exempt from the terms that read a stance record: `cwp_fx_copy_owner` sets its month record to 0, so f1, the bust and the changed healing do not apply. Spec 6A.5 gives it two shocks only (errata line 16).
- A rescue is not offered while `cwp_fx_bank_rescue_cost` is still held (errata line 17).
- The AI ends a gold defense at a debt of 0.3 of the credit limit and begins one under 0.25 (errata line 18).
- Off gold, a cover of 75 clears the stall count and the mark of a price rise; an enactment out of gold with the issuer's figure at +10 or more pays the devaluation price of 2.11 (errata lines 19, 20).
- Walks 8(g)4 and 8(h) have other numbers than the spec's because of the defense's earning rule (errata line 1 and line 21).

### Not built in 2c and 3

- The two lines for the IMF entry's body (spec 6.10 hook): they belong to the files of the international organizations content.
- Game concepts (as in 2b).
- Own icons for the five new alerts; the event pictures are stand-ins.

### Unverified in 2c and 3

See the VERIFY list in the hand-over section, items 15, 26 and 29 to 37.

## Later stages

4 currency areas and unions, 5 tidy-up. The on-hold `econ/interest-bands` branch is superseded by this rule and must not be merged with it.
