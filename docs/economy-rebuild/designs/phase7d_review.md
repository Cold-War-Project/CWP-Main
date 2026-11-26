# Phase 7d independent review (2026-11-26, sub-agent, read-only; commit 44dbf0f91). Findings NOT yet fixed.

check_mod.py on the 32 touched files: 0 findings; gen_agri --dry: every 7d hook "no change" (idempotent); BOMs and line endings correct.

## HIGH
1. `save_temporary_value_as` is not an effect (only a script-value operator): `common/scripted_effects/cwp_agri_food_effects.txt` (country monthly, IG unrest). Fix in gen_agri_policy.py: drop that line and use `multiplier = cwp_agri_country_worst_stage` directly (vanilla passes script values as multipliers).

## MEDIUM
2. `CWP_AGRI_UI_FOOD_TT`: `cwp_agri_food_premium_step|0` and `cwp_agri_state_poor_share|2` show 0/1 and 0.45; use `|%0` (as CWP_ECON_UI_*_TT) and reword "(in steps of 0.1)".
3. Release debits less than it releases: staffing rounds down, workforce_scaled output follows real occupancy. Use a rounding-up staffing value for the Release debit; keep rounding down for the Stockpile credit.
4. Stockpile credit can be gamed by switching just before the monthly pulse: credit only when the PM was Stockpile at the previous pulse too (store it in a state variable).
5. Counters `cwp_agri_food_a20/_a40/_a60/_b20/_b40` are created only by change_variable: add a set_variable to 0 when absent (insurance against "used but never set").
6. Toast spam: rise/fall notices post once per state, and famine_abroad goes to every player for every famine state. Post only when the country's worst stage changes, or limit to one per type per month with a country flag.
7. The AI cannot get from Free Market to Command Economy (Free Market disallows it; State Procurement's AI weight needs Command Economy first). Add weight to State Procurement under leftist ruling IGs, or when the country is enacting Command Economy; at least watch it in the observer run.

## LOW
8. Isolationism does not disallow Export Subsidies back: add the reverse as a tagged hook in common/laws/00_trade_policy.txt.
9. Text vs mechanics: famine desc ("peasants and laborers make up at least 40%"), crisis desc (exit also needs no drought/flood and no engine famine), Price Supports desc ("Strategic Grain Reserves buy grain...").
10. Text style: toast title case consistency; "price of food" instead of "price of bread"; famine option c "keep up deliveries" assumes procurement.
11. Release gating is "a crisis anywhere in the owner's country" (judge recommended "in the same market"): record as [default] in PROGRESS.

## Could not confirm (launch)
change_variable counted as a set; set_variable years = script value; add_treasury = scope:<saved value>; sg:grain reads in every state; Export Subsidies expense size and budget line; where a government-funded building's Release output sells; on_production_method_changed for scripted switches; the journal entry reopening via possible; the `#n` text style; a state-panel screenshot.
