# Latin America and the Caribbean, and the global `cwp_latam_` module

Branch `feat/latam-cold-war-content`, worktree `~/forge/worktrees/latam`, prefix `cwp_latam_`. Built 2 December 2026 as ten Latin American JEs (two plans and a judge), then **reworked the same day** under Jack's rule below: what was a generalizable condition became a worldwide mechanic, what scripted history was rejected, and the regional voice moved into flavor text on the shared Cold War templates. See [cold-war.md](cold-war.md) for the global layer.

Jack's rule (2 December 2026): "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... check whether each journal entry, event, decision, or button is a generalizable condition, or if it's an attempt to script history. Reject anything that is an attempt to script history."

## Dependencies (landing order)

- **After `feat/asia-generalize`.** The template flavor switches `cwp_tmpl_<code>_flavor_latam` are only read by the `cwp_tmpl_` templates on that branch (contract: `docs/agents/areas/cold-war-templates.md` on that branch). Until it lands, the content checker reports them as set but never read: expected.
- **Europe's transition JE (`feat/western-europe`).** Redemocratization belongs to Europe's global "Transition to Democracy" template (`je_cwp_eur_transition`; contract in `docs/agents/areas/western-europe.md` on that branch). The shared edits in its files are made: juntas outside Western Europe can open it (`cwp_apt_regime`), with Latin American titles and reasons chosen by `cwp_tr_flavor_latam`, which `cwp_apt_track` sets. See [cwp_apt.md](cwp_apt.md).

## Rules this module holds to

- **Nothing is tag-locked, region-gated or date-driven.** Every JE opens from game state in any sovereign country (`cwp_latam_is_eligible_country`: not a subject, not revolutionary, not decentralized). The Latin America region trigger `cwp_latam_is_latin_american` (capital in vanilla `geographic_region_latin_america`) only chooses flavor text.
- **No `historical` outcome flags.** No ending is labelled as the intended one.
- **War support** only through `cwp_latam_war_support` (`common/script_values/cwp_latam_values.txt`), added to `war_support_from_journal_entries` in `zz_vanilla_script_values.txt` (one shared line).
- **Costs** follow [je-design-patterns.md](../je-design-patterns.md): every money modifier (`cwp_latam_*_cost`, `cwp_latam_*_savings`) holds only `country_expenses_add` and lives in `common/static_modifiers/cwp_latam_modifiers.txt`.

## What stayed: global mechanics this module owns

| Key | What it tracks | Opens on (any country) | Ends |
|---|---|---|---|
| `je_cwp_latam_agrarian_reform` | land reform against the great estates | a land-reform law (peasant proprietorship, homesteading, collectivization) being enacted while an estate law stands | carried out (law 24 months, estates surveyed, landowners not powerful), overthrown (coup after it began), hollowed out (60 months, landowners powerful or estates unsurveyed), abandoned (no bill, no law) |
| `je_cwp_latam_populism` | labor populism around one leader | a corporatist ruler from the Trade Unions with the unions in government | the movement outlives its founder (founder gone, unions governing under a franchise), the leader is overthrown (coup; `cwp_latam_pop.5` then exiles the leader or tolerates them in opposition), or a quiet close when the founder is gone and the movement no longer governs by vote. One-party rule is not an ending here: that is template `dp` |
| `je_cwp_latam_debt_crisis` | sovereign debt crisis | default, or six months in a row of deficit borrowing above 75% of the credit ceiling; not in a command economy, nor in a member of the European common currency while the union answers for its debts ([second-half.md](second-half.md)) | stabilized (a program, then debt under 60%, no deficit, no default), passes (no program, a year of the same), hyperinflation (a failed price freeze), prolonged default (a year in default), timeout after five years |
| `je_cwp_latam_agrarian_reform` | land reform against the great estates | a land-reform law (peasant proprietorship, homesteading, collectivization) being enacted while an estate law stands | carried out (law 24 months, estates surveyed, landowners not powerful), overthrown (coup after it began), hollowed out (60 months, landowners powerful or estates unsurveyed), abandoned (no bill, no law). Every ending clears `cwp_latam_expropriated` unless `je_cwp_latam_nationalization` is open, so an intervention file on the seized estates can end |
| `je_cwp_latam_populism` | labor populism around one leader | a corporatist ruler from the Trade Unions with the unions in government | the movement outlives its founder (founder gone, unions governing under a franchise), the leader is overthrown (coup; `cwp_latam_pop.5` then exiles the leader or tolerates them in opposition), or a quiet close when the founder is gone and the movement no longer governs by vote (a recent coup holds this back only while the overthrow ending can still fire: founder alive, coup since the entry opened). One-party rule is not an ending here: that is template `dp` |
| `je_cwp_latam_debt_crisis` | sovereign debt crisis | default, or six months in a row of deficit borrowing above 75% of the credit ceiling; not in a command economy | stabilized (a program, then debt under 60%, no deficit, no default), passes (no program, a year of the same), hyperinflation (a failed price freeze), prolonged default (a year in default), timeout after five years |
| `je_cwp_latam_nationalization` + `cwp_latam_expropriate_decision` | nationalization of foreign holdings: **the mod's worldwide nationalization template**. MENA's tag-specific Suez/Abadan content may later become flavor on it | the decision: a foreign major power owns 10% of GDP and the left or a corporatist/national-populist ruler governs, not a military regime | native bar on the investor's GDP share taken back (75%), reversed by a coup, or timeout |
| `je_cwp_latam_intervention` | a camp leader's (either camp) intervention file on one government anywhere | added only, by `cwp_latam_int.1` a: West or East leader whose investors are expropriated (land.1 a, JE9), the West leader when any country turns communist, the East leader when a communist state stops being one (detector below) | threat passed for 6 months (prestige only if a button was used), target 12 months in the holder's rival camp (`cwp_latam_int.11` "who lost it"), 10-year timeout |

JE7 notes: the threat is judged from the holder's side (`cwp_latam_int_threat`, target scope, root = holder): seized property for either leader; for the West, communists rule or share power; for the East, the target sits in the Western camp, is on cold terms, or is a non-communist country that had a coup in the last two years (`cwp_coup_recent`; the coup system never fires in a communist state). `cwp_latam_int.1` re-checks this threat from the receiver's side when it fires. The JE title is the static "Foreign Intervention"; the target is named in the reason and status. Rival camp: `cwp_latam_int_in_rival_camp`. Levers: pressure (button, a standing stance `cwp_stance_latam_int_pressure`: influence -5% on us, legitimacy -5 on the target, ended by every ending of the JE; toggle with a 12-month lockout), arm the exiles (button) and the diplomatic action Sponsor a Coup (`cwp_coup_covert_backing`; the JE has no button for it, its pulse notices when we are the sponsor and adds the cost of covert operations once; never against a communist state, see coups.md). Arm the exiles (West: target must be communist-led, radicalizes landowners and petty bourgeoisie; East: target must not be, radicalizes unions and rural folk).

JE8 notes (reworked 10 December 2026 after a 1946-1991 observer run: 55 spells, 3 in Latin America; it opened for new states and microstates in their first months, for rich countries in a short deficit, and in China, North Korea and Bulgaria; capital flight's +25% interest kept GNB open 10 years; "passes" fired 0 times in 29 endings):
- **Opening.** The weeks-to-bankruptcy branch is gone (it is a normal AI deficit state). `cwp_latam_monthly_pulse` counts `cwp_latam_debt_strain_months` on every country with `scaled_debt >= 0.75` and `taking_loans = yes`, removing it as soon as either lapses; the JE opens at 6, or on `in_default` (common currency members: see `cwp_sh_eu_answers_for_debts`).
- **Changed by foreign debt** (`foreign-debt.md`, part 3): the moratorium is now stopping payment to foreign lenders, without the old ten-year interest penalty, and foreign debt can open this entry, for command economies too.
- **Command economies are excluded** (`law_command_economy`) unless the crisis is over foreign debt. The JE's levers (capital flight, floating the currency, an IMF stand-by, a price freeze ending in a new currency, a moratorium with foreign banks) presuppose a market economy with a convertible currency. The hard-currency debt crises of planned economies (Poland 1981, Romania 1982) ran through rescheduling with Western banks and bloc aid; that would be a JE of its own. A country that adopts a command economy while the JE runs keeps it.
- **Capital flight** (`cwp_latam_capital_flight`, +15% loan interest, -3 legitimacy) is added once on opening, decaying over 24 months, and removed by `cwp_latam_debt_cleanup` at every ending; it is no longer `modifiers_while_active`. The moratorium's +50% interest for ten years stays: the player chose it. Stabilizing removes `cwp_latam_exchange_controls`, so the two interest cuts (-5% each since 24 December 2026) never stack ([interest-rates.md](interest-rates.md)).
- **Endings are exclusive by a program flag** `cwp_latam_debt_program`, set by the austerity button, by an IMF stand-by (`je_cwp_imf_programme` open during the JE) or by a price freeze that ends with debt under 60%. With the flag: "stabilized" fires as soon as debt is under 60%, with no deficit and no default (reward `cwp_latam_stabilized`). Without it: "passes" after 12 such months in a row, no reward. `timeout = 1825` closes any run after five years (no modifier). Every ending calls `cwp_latam_debt_cleanup` (clears the counters and flags, 10-year cooldown `cwp_latam_debt_cd`).
- Austerity (once per debt JE, `cwp_latam_austerity_used`) can be pressed only in default or while borrowing above 60% of the ceiling, so a country already recovering cannot buy the reward on the next tick. The moratorium can be used once in two years. Open, to count in the next observer run: how often "passes" fires given the IMF stand-by AI weight (20, 80 in default; the flag stays set even if the IMF programme then fails). Also open: the default opening has no minimum duration; the IMF flag persists after a failed programme.

JE1/JE2 notes kept from the build: JE1 and JE2 ignore a coup that happened before they opened (`cwp_latam_land_prior_coup` / `cwp_latam_pop_prior_coup`). `cwp_latam_pop.2` (the clergy turn against the government) now fires from game state (Devout approval -5 or lower, or a freedom-of-conscience, total-separation or state-atheism law being enacted), no longer from the JE's age, and no longer schedules a coup: the coup system's pulse handles that.

### The communist-turn detector (`cwp_latam_monthly_pulse`, global pulse)

Notes each communist state anywhere, subject or not, once (`cwp_latam_rx_noted`; those existing on the first pulse silently). Events fire only for a sovereign country and at most once in five years per country (`cwp_latam_rx_cd`), so a ruler-ideology flip-flop or a subject released later does not spam. A new one: `cwp_latam_int.1` to the Western leader (target saved as `scope:cwp_latam_int_target`) and `cwp_latam_rx.1` to non-communist countries **adjacent** to it (`is_adjacent_to_country`), camp leaders excluded, with a communist movement of 5% or more and no `cwp_rx_recent`. A noted state that stops being communist: `cwp_latam_int.1` to the Eastern leader. The global Cold War layer already notifies the camp leaders of every fall (`cwp_cold_war.1`); a camp leader's *choice* about the fall beyond the intervention file belongs to the cold-war owner, not here.

### War support (`cwp_latam_war_support`)

- +5 for a camp leader at war with its JE7 target when the target sits in the rival camp (`cwp_latam_ws_rollback`), -5 otherwise (`cwp_latam_ws_reformist_target`);
- +10 for a country at war with a camp leader that holds a JE7 file on it (`cwp_latam_ws_hegemon_intervention`).

## Coups: moved to the worldwide coup system

The officers' coup chain `cwp_latam_coup.1`-`.6` was migrated on 2 December 2026 into the worldwide coup system, rebuilt on 3 December 2026 as the DLC-free `je_cwp_coup` with its own `cwp_coup.*` events (`ip4_coup.1` is still a valid way to start a plot): flow, stable API, frequency target and the flavor-hook contract (v3; no LatAm change needed) are in [coups.md](coups.md). This module keeps the Latin American flavor text (`cwp_latam_coup_<n>_<t|d>` in `localization/english/cwp/latam/cwp_latam_coup_flavor_l_english.yml`, switch `cwp_coup_flavor_latam` set by the global pulse) and chains its prior-coup bookkeeping to the hook `cwp_coup_on_succeeded` (`cwp_latam_on_coup_succeeded` clears `cwp_latam_nat_prior_coup`, `_land_prior_coup` and `_pop_prior_coup`).

| Old (v1, this module) | New (coups.md) |
|---|---|
| event `cwp_latam_coup.1` | live forwarder to `ip4_coup.1` (one cycle) |
| events `cwp_latam_coup.2`-`.6` | hidden orphan stubs; `ip4_coup.2`, `cwp_coup.2`, `cwp_coup.1`, `cwp_coup.3`, `cwp_coup.4` |
| triggers `cwp_latam_coup_conditions`, `cwp_latam_golpista_available`, `cwp_latam_coup_player_allowed` | wrappers of `cwp_coup_can_start_plot`, `cwp_coup_has_plotter`, `cwp_coup_player_allowed` |
| effects `cwp_latam_execute_coup`, `cwp_latam_coup_failed`, `cwp_latam_coup_save_scopes`, `cwp_latam_coup_clear_vars` | wrappers of `cwp_coup_succeed`, `cwp_coup_fail`, `cwp_coup_save_scopes`, `cwp_coup_clear_vars` |
| vars `cwp_latam_couped_recently`, `cwp_latam_coup_under_way`, `cwp_latam_coup_cooldown`, `cwp_latam_coup_sponsor`, `cwp_latam_golpista` | `cwp_coup_recent`, trigger `cwp_coup_is_under_way`, `cwp_coup_cooldown`, `coup_sponsor`, `scope:golpista_general` |
| selector `cwp_latam_coup_flavor` | `cwp_coup_flavor` (owned by the coup system) |
| the eight `cwp_latam_` coup modifiers | `cwp_coup_` (`common/static_modifiers/cwp_coup_modifiers.txt`) |

Readers in this module now use the new names: JE1, JE2 and JE9 read `cwp_coup_recent`; JE1's status reads `cwp_coup_is_under_way`; `cwp_latam_land.3` checks `cwp_coup_has_plotter`, exiles the strongest plotter candidate in option a and fires `ip4_coup.1` in option c; JE2's wage decree (`cwp_stance_latam_wage_decree`) and five-year plan (`cwp_stance_latam_pop_plan`, money cost renewed from the JE pulse) are standing stances ended by `cwp_latam_pop_cleanup`; JE9's nationalist programme is the stance `cwp_stance_latam_nat_nationalism`, ended by `cwp_latam_nat_cleanup`; the exiles button is once per file (`cwp_latam_int_exiles_done` on the JE). JE2's officers button exiles the strongest plotter candidate; JE7's covert action button is gone, replaced by the diplomatic action Sponsor a Coup.

## Flavor on the shared templates (`cwp_tmpl_`, owned by the Asia thread)

The monthly global pulse sets, once per Latin American country (guard `cwp_latam_flavor_set`): `cwp_tmpl_ac_flavor_latam`, `cwp_tmpl_dp_flavor_latam`, `cwp_coup_flavor_latam` (`cwp_tr_flavor_latam` is set by `cwp_apt_track`, [cwp_apt.md](cwp_apt.md)). The `ac` and coup texts say "golpe", so those two switches are set only where a primary culture speaks Spanish or Portuguese (`cwp_latam_speaks_spanish_or_portuguese`: language traits `cwp_language_spanish`, `cwp_language_portuguese`); Haiti and the English-speaking Caribbean read the generic text. `cwp_tmpl_er_flavor_latam` and `cwp_tmpl_ds_flavor_latam` follow the regime: set while the country is not a communist state, removed while it is (the state-of-siege and import-substitution texts do not fit a communist government; `ds` opens for communist growth plans too). `dp` is democracy-only and `ac` excludes the communist outcome, so they need no regime rule. The template text is `cwp_latam_tmpl_<code>_title|_reason|_open_t|_open_d` in `localization/english/cwp/latam/cwp_latam_tmpl_l_english.yml`:

| Template | Replaces | Latin American title |
|---|---|---|
| `er` emergency rule | JE4 Military Rule's state of siege and decree rule | State of Siege |
| `ac` army vs communists | JE5 Counterinsurgency | The Armed Forces and the Communists |
| `dp` dominant party | JE2's one-party ending | The Official Party |
| `ds` developmental state | JE2's five-year plan theme (the button stays in JE2) | Import Substitution |

Several countries read their own text in place of these (Brazil, Colombia, Cuba, Central America, Mexico, Argentina, Chile, the Andes): [cwp_own_voices.md](cwp_own_voices.md).

No `cwp_tmpl_` file is edited here and no template event is fired.

## Patria Grande: the Latin American pan-national current

`cwp_latam_pan_latin_current` (`common/scripted_triggers/cwp_latam_pan_latin_hook.txt`, the only definition) is the current behind `PAN_LATIN` in the formables gate ([formables.md](formables.md)): not in a Cold War camp leader's own bloc, a powerful governing interest group led by a jingoist or corporatist leader, and a mass base (the National Popular Movement at 3%, or the Trade Unions in government). The same trigger is tier 2 of the current `latin` on the pan-national tracker; this area owns its registry entries, journal entry `je_cwp_pannat_latin` ("Patria Grande"), switch `cwp_pannat_flavor_latam` and text (`cwp_latam_pannat_*`). Design, files and the hook contract: [pan-national.md](pan-national.md). Why uncommon: a union needs the current in the initiator and every target at once.

Calibration: the plan's thresholds (movement 10%, or corporatized unions with the Trade Unions powerful) qualified no Latin American state at any date of observer run b66e35e3d. The trigger now uses variant V3 (movement 3% or the Trade Unions in government at any clout): 0-3 Latin American states at a time (ARG 1946 and 1950; NIC, CLM, ECU 1960; ELS, BRZ 1985; PER, ELS 1990), with a pair inside the PTG sphere only in 1960 (CLM, ECU). Movement support was a pop-weighted proxy read from the saves; a console read of the movement's support for ARG and CLM is needed before landing. V3 also loosens the formation gate, since `PAN_LATIN` calls the same trigger. Full table: [pan-national.md](pan-national.md), "Calibration".

## Rejected (removed with their events, buttons, modifiers, loc and war-support lines)

| Item | Why |
|---|---|
| JE10 Missile Crisis, `cwp_latam_request_missiles_decision`, `cwp_latam_mc.0`-`.3`, six buttons | A one-per-game staged replay of October 1962 (request, reconnaissance photographs, quarantine, pledge for withdrawal). Forward basing, if wanted, is a global Cold War mechanic for the cold-war owner |
| JE6 Revolutionary Government, `cwp_latam_rev.1/.3/.4` | A fixed Cuba 1959-61 checklist (literacy campaign, land, committees, patron, "declare the revolution socialist") marching to one result |
| JE3 Proscription and Exile, `cwp_latam_pro.2` | Models one person's arc (the Peronist proscription and the leader's return) |
| JE4 Military Rule, `cwp_latam_mil.*` | Generic mechanic with Argentine episodes; replaced by template `er` flavor and Europe's transition JE |
| JE5 Counterinsurgency, `cwp_latam_ins.*`, guerrilla-zone colors | The settlement was imposed by a button; replaced by template `ac` flavor |
| `cwp_latam_afp.1` | Named the Alliance for Progress and the School of the Americas, West-only |

## Files

`common/scripted_triggers/cwp_latam_triggers.txt`, `common/scripted_effects/cwp_latam_effects.txt`, `common/script_values/cwp_latam_values.txt`, `common/script_values/cwp_latam_conflict_values.txt`, `common/on_actions/cwp_latam_on_actions.txt`, `common/static_modifiers/cwp_latam_*.txt`, `common/journal_entries/cwp_latam_{politics,conflict,cold_war}.txt`, `common/scripted_buttons/cwp_latam_*.txt`, `common/decisions/cwp_latam_conflict_decisions.txt`, `events/cwp_latam/*.txt`, `localization/english/cwp/latam/*.yml`.

## Findings

- **Vanilla coups were stubbed in CWP until 2 December 2026** (`ip4_coup.*` were `always = no` stubs, so Orchestrate Coup led nowhere). The worldwide coup system revived them, and since 3 December 2026 runs on its own DLC-free journal entry, events and, since 24 December 2026, the foreign operations of the intelligence window; see [coups.md](coups.md).
- **`gdp_ownership_ratio` is a ratio (0 to 1) in both forms**, so the 5%, 10% and 20% thresholds and the JE9 bar (current ratio over the ratio at the start) are correct as written. Evidence: the engine doc says "Compares the ratio of GDP the specified country owns in the scoped country" (`Claude-Vic3-Modding-Guide/reference/triggers.md`, `gdp_ownership_ratio`), and a separate trigger `gdp_owned_by` holds the absolute yearly amount (vanilla divides that one by `global_gdp`, `common/war_goal_types/06_force_nationalization.txt:51`); the trigger loc prints it as a percentage (`localization/english/triggers_l_english.yml:2642`, `$NUM|%2v$`); every vanilla comparison uses ratio thresholds, in the value form (`common/scripted_effects/00_victoria_on_actions_effects.txt:2096` `> 0.10`, `events/law_events/corporate_state_events.txt:330` `> 0.01`) and the block form (`common/journal_entries/06_cuba.txt:202` `>= 0.05`, `00_tutorial.txt:2149` `>= 0.2`). The one outlier, `common/ai_strategies/00_default_strategy.txt:10123`, divides the value by `root.gdp`, which on a ratio gives about zero: a vanilla slip (its comment "Max score at 10%+ of GDP" assumes a ratio), not evidence of an absolute value. Not yet confirmed in the console.
- The decision's `is_shown` checks the cooldown and the open JE before `cwp_latam_foreign_stake`, which scans every country for each country shown.
- JE2 no longer lingers after a coup (fixed 24 December 2026): the quiet close waits for a recent coup only while the overthrow outcome can fire.
- `cwp_latam_pop.5` reads `scope:cwp_latam_pop_leader`, saved by the overthrow outcome; the variable of the same name goes in `cwp_latam_pop_cleanup` at every ending. The event does not fire for a leader who is dead or still rules.
- Endings are recorded with `cwp_record_ending` for `latam_agrarian_reform`, `latam_populism`, `latam_debt_crisis`, `latam_nationalization` and `latam_intervention` (rows in [outcome-targets.tsv](outcome-targets.tsv); the ranges of the first four are proposals of 24 December 2026).
- JE9 ignores a coup that happened before it opened (`cwp_latam_nat_prior_coup`, the JE1/JE2 pattern); its variables are cleared by `cwp_latam_nat_cleanup` in every ending.

## Open (in game, not yet run)

- Coup checks: see [coups.md](coups.md), "Open checks".
- The intervention file opened by the Eastern leader (a communist state that stops being one) behaves; `cwp_latam_rx.1` reaches only adjacent countries.
- How many countries open JE1, JE2, JE8 worldwide in an observer run.
- GUI screenshot batch (JE7 title with long country names, status lengths).
