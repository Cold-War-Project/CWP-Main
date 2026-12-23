# Currency, exchange-rate regimes and interest

Status: stage 1, the prototype P0 and the measuring stage 2a are DRAFTS on `design/currency-exchange`. They have passed static checks only. Nothing has been loaded in game. Jack approved the design of stages 2 and 3 (revision 3.1 of the build spec) with all its defaults on 4 Dec 2026, and asked to see it built on a separate branch before it lands on `CWP2`; testing comes after integration. Do not land this branch before the test-machine steps below have been run.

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

- The key currency keeps its place while it exists. The challenger rule comes with stage 3.
- The par value system is in force while the key currency is on gold. The pegged-GDP share test comes with stage 3.
- No inflation, stance, parity, buttons or journal entries. These are stage 2.
- No hysteresis on income tiers: a country on a boundary may change tier from year to year.
- The income modifiers do not explain their thresholds to the player. A tooltip or concept comes with stage 2.
- A former subject keeps its Hard Peg or Inconvertible Currency after independence; the AI has +200 to return from an inherited inconvertible currency to an adjustable peg.
- `digital_financial_transactions` has no modifier left; it becomes the union gate in stage 4.

## Not yet verified (needs a load check on Forge)

- Every country holds a law in the new group on day 1 with no error-log lines.
- `market.owner` resolves for subjects, and dominions sit where the table assumes.
- What the engine gives a country created after the start (the rule covers a country with no regime, not one that inherits the wrong one).
- Whether `on_activate` runs for a scripted `activate_law`, and with the new law already active.
- Interest multipliers can now sum below -100% (the DRV's two -50% modifiers plus two technologies and the economic-system institution). Whether the engine clamps at zero is unknown; if not, cut one of the two to -0.4.
- (No longer open: the order of `on_yearly_pulse` against `on_yearly_pulse_country`. Since stage 2a everything runs from `on_yearly_pulse`.)
- The interest tooltip lists each term by name, and the 1946 rates match the table.
- The day-1 effect of the regime stances on interest-group approval (group `ideological_opinion_impact = 0.5`).
- The day-1 effect of trade advantage -10% on every inconvertible country and +5% on every peg.
- Law icons are stand-ins from vanilla trade-policy laws.

## Reviews

Two independent reviews on 3 Dec 2026: the design (`review-2.md`) and this build (`review-stage1-build.md`), both in the project's `reports/currency-design/` folder. Their stage 1 findings are applied; the first load test list is at the end of the build review.

## Prototype P0 and stage 2a: measure only (built 4 Dec 2026, untested in game)

Spec: `spec-stages-2-3.md`, revision 3.1, in the project's `reports/currency-design/` folder; sections 9.0 and 9.1 are the gates. Stage 2a measures and stores. No new script adds a modifier, enacts a law, fires an event, adds a journal entry or changes radicals, and no stage 1 trigger or effect that play reads has changed. The measured values reach only the Currency tab and the observer log. No "live" flag is needed for that: the effects that would read them arrive with stage 2b.

### State added

Country (every non-decentralized country unless noted): `cwp_fx_law_code` (1-6: gold, adjustable peg, hard peg, managed float, free float, inconvertible), `cwp_fx_inf` (0-3), `cwp_fx_press` and `cwp_fx_staples` (authorities), `cwp_fx_stance` (always 0 until 2b), `cwp_fx_mis` (-40 to +60, positive = overvalued), `cwp_fx_drift`, `cwp_fx_val` (-2 to +2), `cwp_fx_cap_binds` (flag, non-key gold), `cwp_fx_debt_review`, `cwp_fx_bank_levels`, `cwp_fx_depth` and `cwp_fx_depth_seen` (0-3), `cwp_fx_fragility` (0-5, shadow) and `cwp_fx_frag_step`, `cwp_fx_claims` and `cwp_fx_claims_direct` (anchors), `cwp_fx_was_follower` (flag), `cwp_fx_month_done` (timed, 20 days), `cwp_fx_m_war` (monthly steps at war since the last January count), `cwp_fx_war_counted` (flag: the last count took the year as a war year). Transient: `cwp_fx_depth_new`.

Global: `cwp_fx_cover` (shadow, 0-150), `cwp_fx_cover_prev`, `cwp_fx_cover_rising` (flag), `cwp_fx_cover_c1` to `_c7` (the year's terms; no c5 yet), `cwp_fx_elig_gdp`, `cwp_fx_fol_gdp_prev`, `cwp_fx_fol_gdp_now`, `cwp_fx_key_gdp_prev`, `cwp_fx_peg_share`, `cwp_fx_pulse_n` (0 at the start census, then 1 per January), `cwp_fx_log_auth`, `cwp_fx_log_locked`, `cwp_fx_debug` (the log switch). P0 only: country flag `cwp_fx_p0_test`, and `cwp_fx_p0_guard`, which only the console effect `cwp_fx_p0_guard_on` sets.

Treasury cash is never read: no script reads `gold_reserves` or any other treasury figure.

### Pulse

`on_yearly_pulse` calls `cwp_fx_yearly_pulse` (`common/scripted_effects/cwp_fx_dynamics_effects.txt`); `on_yearly_pulse_country` is no longer hooked (the on_action `cwp_fx_yearly_country` is gone). Order on 1 January:

1. The monthly step `cwp_fx_monthly` for every authority that has not had it this month (the mark `cwp_fx_month_done`). `on_monthly_pulse_country` calls the same effect behind the same mark, so the step runs once whichever fires first. In 2a the step leaves the mark, makes sure a debt record exists, counts the month in `cwp_fx_m_war` if the country is at war, and under `cwp_fx_debug` writes the P0 line.
2. World: `cwp_fx_refresh_world` (W1, W2, W7, stage 1), `cwp_fx_update_claims` (W3), `cwp_fx_shadow_cover` (W5), `cwp_fx_update_peg_share` (W6).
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
- Not changed here: `.claude/rules/gui-gfx.md` still says the mod has no `gui/` folder and forbids copies of whole vanilla windows, and `CLAUDE.md` rule 4 lists three no-BOM files. The spec asks for the correction in a small change of its own (shared guides).

### Unverified (each has a `# VERIFY in game:` comment at the spot)

1. `open_panel = budget|cwp_currency` opens a tab name vanilla never uses (`00_alert_types.txt`). Fallback: `open_panel = budget`.
2. An alert whose `valid` sits behind `has_variable` is quiet for a country without the variable (`00_alert_types.txt`).
3. The tab with no player: hidden, no error lines (`cwp_fx_currency_tab.gui`).
4. The four own row types draw as designed; a hidden row or selector position leaves no gap (`cwp_fx_currency_tab.gui`). Fallbacks in spec 5.1.4.
5. `confirm_title` and `confirm_text` open a confirmation window; the AI does not execute a scripted GUI without AI fields; a conditional `custom_tooltip` shows only when its `if` holds (`cwp_fx_sguis.txt`).
6. `market = { mg:<good> = { } }` from country scope for all six staples, false and not an error when a good is absent; `has_revolution` as the test for a civil war; a variable read through a `var:` link (`var:cwp_fx_anchor.var:cwp_fx_mis`); `level` and `is_building_group` in a building iterator from country scope; `income` and `gdp` in the same units (`cwp_fx_values.txt`).
7. `scaled_debt` rises after a year of deficit. The engine reference says it is the debt relative to the debt ceiling, so every debt line of this system (0.1, 0.25, 0.5) is a share of the credit limit, and they must be re-read from the log (`cwp_fx_triggers.txt`).
8. The day `on_monthly_pulse_country` fires; `devastation` on the 0 to 1 scale in a state iterator; GDP sums in millions inside script arithmetic; an inline `debug_log` string accepting `MakeScope.ScriptValue('x')|0`, `GetGlobalVariable` and `Var('x').GetCountry` beside the proven `THIS.GetCountry.GetNameNoFormatting` (`cwp_fx_dynamics_effects.txt`; fallback there).
9. Data functions written from the facts file and the mod's own text, not from a run: `GetPlayer.MakeScope.Var('cwp_fx_anchor').GetCountry.GetAdjectiveNoFlag`, `GetScriptedGui(...).ExecuteTooltip(...)` inside a localization string, a `ScriptValue` inside `FixedPointToFloat( ... )` as a progress bar `value` (the form of `gui/ship_panel.gui`), `LessThan_CFixedPoint` on the cover.
10. Whether `on_activate` runs for a scripted `activate_law` (stage 1's open point; the law code is stored explicitly either way).
11. A growing credit limit can hide borrowing. The borrowing test compares `scaled_debt` with its value at the last January count, and both are ratios to the credit limit: a growing economy raises the limit, so the ratio can fall while the debt grows, and a country that loses buildings can read as borrowing without a new loan. If the log's borrowing share (criterion 4) looks wrong, compare an absolute measure instead: the engine reference has the country value `principal` ("the current debt principal of the country"; `credit` is the limit itself). Not used yet, and its units against `gdp` are unverified.

## Later stages

2b the yearly loop with the stance and parity controls, the alerts and the display entry; 2c the banking crisis; 3 gold cover and the par value system with two counterfactual observer arms, 4 currency areas and unions, 5 tidy-up. The on-hold `econ/interest-bands` branch is superseded by this rule and must not be merged with it.
