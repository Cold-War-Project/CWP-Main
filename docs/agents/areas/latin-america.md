# Latin America and the Caribbean, and the global `cwp_latam_` module

Branch `feat/latam-cold-war-content`, worktree `~/forge/worktrees/latam`, prefix `cwp_latam_`. Built 2 December 2026 as ten Latin American JEs (two plans and a judge), then **reworked the same day** under Jack's rule below: what was a generalizable condition became a worldwide mechanic, what scripted history was rejected, and the regional voice moved into flavor text on the shared Cold War templates. See [cold-war.md](cold-war.md) for the global layer.

Jack's rule (2 December 2026): "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... check whether each journal entry, event, decision, or button is a generalizable condition, or if it's an attempt to script history. Reject anything that is an attempt to script history."

## Dependencies (landing order)

- **After `feat/asia-generalize`.** The template flavor switches `cwp_tmpl_<code>_flavor_latam` are only read by the `cwp_tmpl_` templates on that branch (contract: `docs/agents/areas/cold-war-templates.md` on that branch). Until it lands, the content checker reports them as set but never read: expected.
- **Europe's transition JE (`feat/western-europe`).** Redemocratization belongs to Europe's global "Transition to Democracy" template (`je_cwp_eur_transition`; contract in `docs/agents/areas/western-europe.md` on that branch). This branch builds no redemocratization of its own: it writes `cwp_latam_tr_title` / `cwp_latam_tr_reason` (`localization/english/cwp/latam/cwp_latam_tmpl_l_english.yml`); the names match Europe's contract. **Pending coordinated shared edits in Europe's files, not made here** (other thread's files; the coordinator decides who makes them, after `feat/western-europe` lands): (1) in `common/customizable_localization/cwp_eur_south_custom_loc.txt`, above the fallback of the selectors `cwp_tr_title` / `cwp_tr_reason`, add `text = { trigger = { has_variable = cwp_tr_flavor_latam } localization_key = cwp_latam_tr_title }` and the `_reason` twin; (2) if Latin American dictatorships that never were communist should get the JE, add a generic condition (no tag check, e.g. a region or regime rule) to `cwp_eur_tr_eligible` in `cwp_eur_south_triggers.txt`. (3) **The switch `cwp_tr_flavor_latam` is not set on this branch** (nothing would read it, a "set but never used" log line): the commit that adds edit (1) also adds `set_variable = cwp_tr_flavor_latam` to the flavor block of `cwp_latam_monthly_pulse` (`common/on_actions/cwp_latam_on_actions.txt`), so the read and the set land together. Until then the two loc keys are unused.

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
| `je_cwp_latam_debt_crisis` | sovereign debt crisis | debt 75% of the ceiling, default, or bankruptcy near | stabilized, passes, hyperinflation (a failed heterodox shock), prolonged default (a year in default) |
| `je_cwp_latam_nationalization` + `cwp_latam_expropriate_decision` | nationalization of foreign holdings: **the mod's worldwide nationalization template**. MENA's tag-specific Suez/Abadan content may later become flavor on it | the decision: a foreign major power owns 10% of GDP and the left or a corporatist/national-populist ruler governs, not a military regime | native bar on the investor's GDP share taken back (75%), reversed by a coup, or timeout |
| `je_cwp_latam_intervention` | a camp leader's (either camp) intervention file on one government anywhere | added only, by `cwp_latam_int.1` a: West or East leader whose investors are expropriated (land.1 a, JE9), the West leader when any country turns communist, the East leader when a communist state stops being one (detector below) | threat passed for 6 months (prestige only if a button was used), target 12 months in the holder's rival camp (`cwp_latam_int.11` "who lost it"), 10-year timeout |
| Coup chain `cwp_latam_coup.1`-`.6` | officers' coups on vanilla's roll | worldwide country pulse, see below | coup succeeds or fails |

JE7 notes: the threat is judged from the holder's side (`cwp_latam_int_threat`, target scope, root = holder): seized property for either leader; for the West, communists rule or share power; for the East, the target sits in the Western camp, is on cold terms, or is a non-communist country that had a coup in the last two years (`cwp_latam_couped_recently`; the coup chain itself never fires in a communist state). `cwp_latam_int.1` re-checks this threat from the receiver's side when it fires. The JE title is the static "Foreign Intervention"; the target is named in the reason and status. Rival camp: `cwp_latam_int_in_rival_camp`. Buttons: pressure (influence), covert action (starts `cwp_latam_coup.1` in the target only where `cwp_latam_coup_conditions` hold; the roll decides), arm the exiles (West: target must be communist-led, radicalizes landowners and petty bourgeoisie; East: target must not be, radicalizes unions and rural folk).

JE1/JE2 notes kept from the build: JE1 and JE2 ignore a coup that happened before they opened (`cwp_latam_land_prior_coup` / `cwp_latam_pop_prior_coup`). `cwp_latam_pop.2` (the clergy turn against the government) now fires from game state (Devout approval -5 or lower, or a freedom-of-conscience, total-separation or state-atheism law being enacted), no longer from the JE's age, and no longer schedules a coup: the coup pulse handles that.

### The communist-turn detector (`cwp_latam_monthly_pulse`, global pulse)

Notes each communist state anywhere, subject or not, once (`cwp_latam_rx_noted`; those existing on the first pulse silently). Events fire only for a sovereign country and at most once in five years per country (`cwp_latam_rx_cd`), so a ruler-ideology flip-flop or a subject released later does not spam. A new one: `cwp_latam_int.1` to the Western leader (target saved as `scope:cwp_latam_int_target`) and `cwp_latam_rx.1` to non-communist countries **adjacent** to it (`is_adjacent_to_country`), camp leaders excluded, with a communist movement of 5% or more and no `cwp_rx_recent`. A noted state that stops being communist: `cwp_latam_int.1` to the Eastern leader. The global Cold War layer already notifies the camp leaders of every fall (`cwp_cold_war.1`); a camp leader's *choice* about the fall beyond the intervention file belongs to the cold-war owner, not here.

### War support (`cwp_latam_war_support`)

- +5 for a camp leader at war with its JE7 target when the target sits in the rival camp (`cwp_latam_ws_rollback`), -5 otherwise (`cwp_latam_ws_reformist_target`);
- +10 for a country at war with a camp leader that holds a JE7 file on it (`cwp_latam_ws_hegemon_intervention`).

## Coup chain (worldwide; the only coup path in the mod)

- **Conditions** (`cwp_latam_coup_conditions`): eligible country, not communist, at peace, Armed Forces approval -5 or lower, an Armed Forces leader who is not the ruler and not busy, no cooldown, no plot under way, and `OR = { is_player = no cwp_latam_coup_player_allowed = yes }`. **Player switch:** `cwp_latam_coup_player_allowed` (`always = yes` by default, as vanilla treats players and AI alike); set it to `always = no` to spare players.
- **Pulse:** `cwp_latam_monthly_pulse_country`, trigger = the conditions, 2 in 100 a month. Reasoning (no game run): about one rumor every four years per qualifying country; roughly half reach the roll (the government can co-opt or pay the officers, retire the plotter, or approval recovers) and the roll is about even, so a qualifying country sees a successful coup about once a decade. With twenty to sixty countries qualifying at a time that gives two to six successful coups a year worldwide, the order of the post-1946 record. Retune from observer counts; the weight is the only knob.
- **Ways in:** the pulse, `cwp_latam_land.3` c (landowners court the officers), and JE7's covert action button (sets `cwp_latam_coup_sponsor` on the target first).
- **.1** rumors (co-opt, pay, or dismiss: the plot goes ahead in 30 days); **.2** the officers move (only if the plotter is alive, free, still Armed Forces leader and approval still 0 or lower; loyal garrisons, workers' militias, or resign); **.3** hidden roll: 1 + plotter's `commander_coup_strength` against 1 + `country_coup_resistance`; **.4** success: promise civilian rule, junta (`law_oligarchy`, modifier "Military Junta" `cwp_latam_military_junta`) or strongman (`law_autocracy`), the new rulers' choice; **.5** failure: purge or amnesty; **.6** to the sponsor of a failed coup.
- Success runs vanilla's live `ip4_coup_victory_effect` (mod copy in `00_victoria_ip4_scripted_effects.txt`).

### Coup chain entry points (stable API)

Other threads (Europe's military conspiracy JE) hook into these. **Do not rename them.**

| Kind | Names |
|---|---|
| Events | `cwp_latam_coup.1` (rumors; fire it to start a plot, it re-checks the conditions), `.2` (rising), `.3` (hidden roll), `.4` (success), `.5` (failure), `.6` (sponsor exposed) |
| Triggers | `cwp_latam_coup_conditions`, `cwp_latam_golpista_available`, `cwp_latam_coup_player_allowed` |
| Effects | `cwp_latam_execute_coup` (success), `cwp_latam_coup_failed` (failure), `cwp_latam_coup_save_scopes` (saves `scope:golpista_ig`, `scope:golpista_general`), `cwp_latam_coup_clear_vars` |
| Variables (country) | `cwp_latam_golpista` (character, 90 days), `cwp_latam_coup_sponsor` (country; set it on the target before firing .1 to make a foreign sponsor; 180 days), `cwp_latam_coup_under_way` (60 days), `cwp_latam_coup_cooldown` (5 years after success, 3 after failure, 2-3 after a defused plot), `cwp_latam_couped_recently` (2 years after success; read by JE1, JE2, JE9 and JE7's East threat) |
| Modifier type read | `country_coup_resistance_add` (through `country_coup_resistance` in the roll) |

### Coup flavor-hook contract

The titles and descriptions of `cwp_latam_coup.1`, `.2`, `.4` and `.5` are regional. They mirror the `cwp_tmpl_` contract:

1. **Add your region in one commit:** (a) set the switch from your own script (your own on_action or effect) on each country that should read your text, `set_variable = cwp_coup_flavor_<region>` (e.g. `asia`, `eur`, `ebloc`, `mena`, `usa`, `afr`); (b) add your own block to the selector `cwp_latam_coup_flavor` (`common/customizable_localization/cwp_latam_coup_flavor.txt`), directly before the generic fallback: `text = { trigger = { has_variable = cwp_coup_flavor_<region> } localization_key = cwp_<region>_coup_ }`; (c) write your keys (point 2). The selector ships with only `latam` and the fallback, so no region variable is ever read before something sets it (the game logs "used but never set" for each). Remove your switch if your text stops fitting.
2. **Write all eight keys** in your own loc file (a missing key shows raw): `cwp_<region>_coup_1_t`, `_1_d`, `_2_t`, `_2_d`, `_4_t`, `_4_d`, `_5_t`, `_5_d` (e.g. `cwp_eur_coup_2_t`), plus the stem `cwp_<region>_coup_: "template"`. Vanilla defines the stem of each parent selector as a loc key ("CustomLoc_BR_female_: \"template\" # not used in game", `localization/braz_por/ptbr_custom_loc_l_braz_por.yml:4`, for `BR_gender_template` in `99_br_custom_loc.txt`), so we do too (`cwp_latam_coup_`, `cwp_coup_generic_`). `_4_t` comes before a choice between a caretaker government, a junta and a strongman, so it must fit all three.
3. **Scopes:** `ROOT` is the country (`[ROOT.GetCountry.GetNameNoFlag]`); in `_1_d` and `_2_d` the plotter is `[SCOPE.sCharacter('cwp_latam_golpista').GetFullName]`. Several countries in your region with different text: make each key call your own country selector, ending in a fallback to `cwp_coup_generic_<n>_<t|d>`.
4. **Rules:** titles 39 characters or fewer, descriptions 80 words or fewer; no dates and no later outcome as fact (the coup fires from game state at any time); dynamic names; no invented quotations.
5. **In the selector, touch only your own block** (vanilla parent/suffix mechanism as in `99_br_custom_loc.txt`). Regions are listed in the order they land; the generic fallback stays last. Do not edit the `latam` block, the suffix entries or the generic keys (`localization/english/cwp/latam/cwp_latam_coup_flavor_l_english.yml`); ask this module's owner.

The selector reads only `cwp_coup_flavor_latam`, which this module sets: no "read but never set" lines.

## Flavor on the shared templates (`cwp_tmpl_`, owned by the Asia thread)

The monthly global pulse sets, once per Latin American country (guard `cwp_latam_flavor_set`): `cwp_tmpl_ac_flavor_latam`, `cwp_tmpl_dp_flavor_latam`, `cwp_coup_flavor_latam` (`cwp_tr_flavor_latam` is not set yet, see Dependencies). `cwp_tmpl_er_flavor_latam` and `cwp_tmpl_ds_flavor_latam` follow the regime: set while the country is not a communist state, removed while it is (the state-of-siege and import-substitution texts do not fit a communist government; `ds` opens for communist growth plans too). `dp` is democracy-only and `ac` excludes the communist outcome, so they need no regime rule. The template text is `cwp_latam_tmpl_<code>_title|_reason|_open_t|_open_d` in `localization/english/cwp/latam/cwp_latam_tmpl_l_english.yml`:

| Template | Replaces | Latin American title |
|---|---|---|
| `er` emergency rule | JE4 Military Rule's state of siege and decree rule | State of Siege |
| `ac` army vs communists | JE5 Counterinsurgency | The Armed Forces and the Communists |
| `dp` dominant party | JE2's one-party ending | The Official Party |
| `ds` developmental state | JE2's five-year plan theme (the button stays in JE2) | Import Substitution |

No `cwp_tmpl_` file is edited here and no template event is fired.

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

`common/scripted_triggers/cwp_latam_triggers.txt`, `common/scripted_effects/cwp_latam_effects.txt`, `common/script_values/cwp_latam_values.txt`, `common/script_values/cwp_latam_conflict_values.txt`, `common/on_actions/cwp_latam_on_actions.txt`, `common/customizable_localization/cwp_latam_coup_flavor.txt`, `common/static_modifiers/cwp_latam_*.txt`, `common/journal_entries/cwp_latam_{politics,conflict,cold_war}.txt`, `common/scripted_buttons/cwp_latam_*.txt`, `common/decisions/cwp_latam_conflict_decisions.txt`, `events/cwp_latam/*.txt`, `localization/english/cwp/latam/*.yml`.

## Findings

- **Vanilla coups do nothing in CWP.** `orchestrate_coup` (`common/diplomatic_actions/57_orchestrate_coup.txt`) leads to the stubbed `ip4_coup.11`; `je_ip4_coup`'s success effect sits only in a `show_as_tooltip`. This chain calls `ip4_coup_victory_effect` directly.
- **`gdp_ownership_ratio` is a ratio (0 to 1) in both forms**, so the 5%, 10% and 20% thresholds and the JE9 bar (current ratio over the ratio at the start) are correct as written. Evidence: the engine doc says "Compares the ratio of GDP the specified country owns in the scoped country" (`Claude-Vic3-Modding-Guide/reference/triggers.md`, `gdp_ownership_ratio`), and a separate trigger `gdp_owned_by` holds the absolute yearly amount (vanilla divides that one by `global_gdp`, `common/war_goal_types/06_force_nationalization.txt:51`); the trigger loc prints it as a percentage (`localization/english/triggers_l_english.yml:2642`, `$NUM|%2v$`); every vanilla comparison uses ratio thresholds, in the value form (`common/scripted_effects/00_victoria_on_actions_effects.txt:2096` `> 0.10`, `events/law_events/corporate_state_events.txt:330` `> 0.01`) and the block form (`common/journal_entries/06_cuba.txt:202` `>= 0.05`, `00_tutorial.txt:2149` `>= 0.2`). The one outlier, `common/ai_strategies/00_default_strategy.txt:10123`, divides the value by `root.gdp`, which on a ratio gives about zero: a vanilla slip (its comment "Max score at 10%+ of GDP" assumes a ratio), not evidence of an absolute value. Not yet confirmed in the console.
- `failed_coups` is dropped from `cwp_latam_coup_failed`: vanilla and the mod only increment it (`01_coup.txt`, `ip4_coup_events.txt`) and nothing reads it (the achievements that might are replaced).
- The decision's `is_shown` checks the cooldown and the open JE before `cwp_latam_foreign_stake`, which scans every country for each country shown.
- JE2 can linger up to two years when the founder has died, the unions are out and a coup happened in the last two years: neither the overthrow outcome (needs the founder alive) nor the quiet close (needs no recent coup) fires until `cwp_latam_couped_recently` expires. Left as is (harmless; the JE then closes quietly).
- JE9 ignores a coup that happened before it opened (`cwp_latam_nat_prior_coup`, the JE1/JE2 pattern); its variables are cleared by `cwp_latam_nat_cleanup` in every ending.

## Open (in game, not yet run)

- Coup gate: `event cwp_latam_coup.1 <TAG>` with Armed Forces approval low, option c; confirm ruler, government and laws change cleanly. Then an observer run counting coups per year worldwide; tune only the 2/100 weight.
- The custom-loc coup titles resolve (`GetCustom` in an event title) and `SCOPE.sCharacter('cwp_latam_golpista')` resolves inside the selected key.
- The intervention file opened by the Eastern leader (a communist state that stops being one) behaves; `cwp_latam_rx.1` reaches only adjacent countries.
- How many countries open JE1, JE2, JE8 worldwide in an observer run.
- GUI screenshot batch (JE7 title with long country names, status lengths).
