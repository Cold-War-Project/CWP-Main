# The worldwide coup system (`cwp_coup.*`, `je_cwp_coup`)

Prefix `cwp_coup_`. Built 2 December 2026 on vanilla's revived coup pipeline (branch `feat/cold-war-coups`); **rebuilt 3 December 2026 as a DLC-free system** of its own (branch `feat/coups-no-dlc`, worktree `~/forge/worktrees/coups-nodlc`) from a judged plan (two plans, one judge). Jack (3 Dec 2026): "Coups are too important to leave to DLC content ... take what vanilla does, add our own spin ... make it meaningfully transformative enough that we can ship it without the DLC requirement." Jack's earlier decisions (2 Dec 2026): coups work globally, and the player's own country can be couped, as in vanilla.

Outcomes come from game values only: the plotter's `commander_coup_strength` against the country's `country_coup_resistance` (bars and roll), the officers' grievance (`cwp_coup_pressure`), the evidence the government's services gather, and the choices of the government, the new rulers, the sponsor and the camp leaders. Nothing is gated by date, tag or region.

## The design: two bars and five levers

`je_cwp_coup` "Military Conspiracy" (`common/journal_entries/cwp_coup.txt`) is pattern 12 with two sides ([je-design-patterns.md](../je-design-patterns.md)): a race between two hidden continuous quantities, modelled on vanilla `je_ip4_coup` with the Ryukyu rivalry's cross-bar read.

- **`cwp_coup_plot_bar` "Coup Preparations"** (`default_bad`, start 10, weekly): vanilla's drift (plotter strength minus coup resistance, minus loyalty/10 for an appeased plotter) plus the grievance `(cwp_coup_pressure - 3) x 0.25`, foreign money +1 (labelled "unexplained funds" until the government suspects foreign backing, `cwp_coup_foreign_backing_known`), civilian conspirators (Industrialists or Landowners at -5 approval or worse, out of government) +0.5, the officers' pay raise -1, foreign backing withdrawn -3.
- **`cwp_coup_evidence_bar` "Evidence Against the Plotters"** (`default_green`, start 0, weekly): informers +1; interior ministry +0.5 at investment 2 and again at 4; secret police +1, paramilitary security (`law_national_guard`) +0.5, outlawed dissent +1; an investigation +3; an informant +1; foreign money +1 ("unexplained payments to officers" until suspected); the plot past 60 +1; conspirators in government (the Armed Forces governing) -1.
- **Outcomes**, in order (a tie goes to the officers): plot 100 with the plotter still here (a `golpista_var` character not in exile): the officers move (`cwp_coup_strike_now`; a plotter who died or left that week makes it a collapse instead); evidence 100: the plot is uncovered (`cwp_coup.12`, where a public trial proves a sponsor); plot 0 or plotter gone: the plot collapses (`cwp_coup.12` if the plotter is still here); timeout 730 days: as a collapse; hidden: the plot already resolved elsewhere (`cwp_coup_resolved` / `cwp_coup_rolling`, see `cwp_coup_plot_live`), or the plotting group is gone or secessionist.
- **Buttons** (`common/scripted_buttons/cwp_coup_buttons.txt`, prices per je-design-patterns.md): *Order an Investigation* (needs secret police, paramilitary security or a funded interior ministry; bureaucracy -5% for 6 months, coup resistance +0.5, evidence +3 a week); *Rotate the Commands* (the plotter holds a command, 180-day cooldown; authority -5% for 12 months, coup resistance +1, Armed Forces grievance, plot -15); *Raise the Officers' Pay* (not in default, Armed Forces approval below 5; 5% weekly expense for 12 months, Armed Forces concession, plot -1 a week); *Arrest the Ringleaders* (evidence 50 or more; authority -10% for 12 months; evidence 90: arrested, 70: 75/25, else 50/50, a plot at 80 or more moves one tier down; failure means the officers strike at once with vanilla's `modifier_preempetive_coup`); *Appeal to Our Patron* (members of a camp other than its leader, relations with the leader at least cordial; influence -5% for 12 months, `cwp_coup_patron_appeal`, a diplomatic appeal; opens `cwp_coup.19`, whose guarantee is the benefit). The sixth lever is vanilla's: exiling, retiring or arranging an accident for the plotter makes him strike at once (`character_execute_immediate_coup`).
- **Two-tier exposure.** *Suspected* (`cwp_coup_suspect_sponsor`): relations with the sponsor -20, status line "foreign backing suspected"; no infamy, does not use up the one-time proof. *Proven* (`cwp_coup_expose_sponsor`): `cwp_coup.4` to the sponsor (deny: infamy by rank, x1.5 after false assurances; acknowledge: prestige malus, the pact broken), the target gets `cwp_coup_backlash_west` (communist appeal +15%) or `_east` (-15%) for 5 years, `cwp_coup_exposed_by` (10 years), vanilla's `catalyst_orchestrate_coup_failed`, and the hook `cwp_coup_on_exposed`. Tiers: coup crushed with evidence 50+ when the officers moved: proven, else suspected; public trial in `.12` after the plot was uncovered or with evidence 50+: proven, else suspected; denounce in `.11`, the rival's tip-off, tracing the money in `.15`, a sponsor breaking the pact at evidence 75+: suspected.
- **The superpowers in someone else's coup.** Monthly, a 10% chance that the other camp's leader learns of a sponsored plot (`cwp_coup.18`: warn the government, evidence +25, or stay silent). A government in a camp can appeal to its leader (`cwp_coup.19`): an uninvolved leader guarantees (target coup resistance +2 for 2 years, the patron pays influence -5% for 2 years) or declines; a leader who is secretly the sponsor calls the operation off (pact broken, `coup_sponsor` removed: the plot loses the sponsor terms, +1 plot, +1 evidence, +2 pressure, and takes the withdrawal term, plot -3 a week for a year, so -4 a week net; the former sponsor can no longer be proven), declines, or gives false assurances (coup resistance -1 for 6 months, `cwp_coup_lied`; the modifier shows the same name as the honest guarantee, "Foreign Guarantee", so the target cannot tell from the name alone).
- **After a success.** The new rulers choose caretaker, junta or strongman (`cwp_coup.1`). A caretaker promise brings `cwp_coup.5` three years later if the Armed Forces still govern without a strongman: hand power back (election, or the Armed Forces leave the government; legitimacy +10 for 2 years) or postpone (legitimacy -10 for 5 years, pressure +1). A sponsor present at the coup presents its terms ten days after (`cwp_coup.6`): honour the bargain (obligation, relations +40, `cwp_coup_client_of`) or keep it at arm's length. The coup trap: `cwp_coup_trap` (10 years) adds pressure +1 (Londregan and Poole 1990).

## Flow

```
on_monthly_pulse_country
  -> cwp_coup_pulse_base / cwp_coup_pulse_high (cwp_coup_on_actions.txt; gate + pressure tier; weighted roll)
       -> cwp_coup.10 reports of a plot [flavor 1]: officers into the cabinet | raise pay | watch them -> je_cwp_coup
     (ip4_coup.1 is a hidden forwarder to cwp_coup.10)
Sponsor a Coup / JE7's covert button
  -> var:coup_sponsor on the target -> cwp_coup_begin_sponsored_plot -> create_coup_event_from_character
       -> cwp_coup_open_sponsored_plot -> cwp_coup.11 foreign-backed plot: stand firm -> JE | denounce -> JE + suspicion
Europe cwp_eur_tr.3, Portugal decision, Eastern Bloc putsch
  -> create_coup_from_character -> cwp_coup_open_plot -> je_cwp_coup
je_cwp_coup (two bars, five buttons; monthly beats cwp_coup.14-.17, rival tip-off cwp_coup.18; patron cwp_coup.19)
  plot 100 / failed arrest / exile-retire-accident -> cwp_coup_strike_now -> cwp_coup.13 the officers move [flavor 2]
       loyal garrisons | workers' militias -> cwp_coup.2 (hidden roll, 7 days) | step down
            -> cwp_coup_succeed -> cwp_coup.1 new rulers [flavor 4] (-> cwp_coup.5 after 3 years; sponsor: cwp_coup.6)
            -> cwp_coup_fail    -> cwp_coup.3 crushed    [flavor 5] (+ sponsor proven or suspected; proven: cwp_coup.4)
  evidence 100 / arrest succeeds -> cwp_coup.12 uncovered: retire quietly | public trial (exposure) | security services
  plot 0 / plotter gone / timeout -> cwp_coup.12 (if the plotter is here) or close
```

- **Plot start (rework 10 Dec 2026, Free Officers pattern).** `cwp_coup_can_start_plot`: at peace, no caretaker promise running, eligible (`cwp_coup_country_eligible`: not a subject, not revolutionary, not decentralized, not a communist state, player switch), no plot under way, no cooldown, no free government reform, **a grievance channel**, pressure 3 or more (tested after the cheap gate; the pulse checks the gate before the tier), and a plotter candidate. `cwp_coup.10` and `ip4_coup.1` re-check it. Either channel opens the gate:
  - **Channel 1, disaffected army** (`cwp_coup_army_disaffected`): Armed Forces approval -5 or lower, or insurrectionary.
  - **Channel 2, ambitious army against a discredited government** (`cwp_coup_ambitious_army`): an army with weight (`cwp_coup_army_has_weight`: Armed Forces clout 5% or more, 2% or more where the regime is unelected (`cwp_coup_regime_unelected`), or powerful; was 10%, changed 19 Dec 2026); the ruler is not an Armed Forces man (`cwp_coup_army_rules = no`); the government is discredited (`cwp_coup_regime_discredited`: legitimacy below 40, `recently_lost_war`, default, `scaled_debt >= 0.75`, or `radical_fraction >= 0.15`); not a consolidated democracy. It works whether or not the army sits in the government (the run's Egypt: a governing army never turned on an unpopular monarchy). No falling-standard-of-living term: the engine has no cheap country-scope trigger for it (`standard_of_living` is pop scope, `average_sol_for_*` reads a level, not a trend).
  - **Democracy damping (graded).** An electoral democracy (`cwp_coup_electoral_democracy`: universal suffrage or census voting, and no successful coup in 20 years, `cwp_coup_past_coup` set by `cwp_coup_succeed`) takes pressure -1 at legitimacy 40-49, -2 at 50-59 and -3 at 60 or more. Only the top band (`cwp_coup_consolidated_democracy`, legitimacy 60+) is shut out of Channel 2. A coalition democracy at 55 with the left in power, a 10%-clout army and 75% debt scores 2 + 1 + 1 - 2 = 2 and does not plot.
- **Plotter** (`cwp_coup_is_plotter_candidate`): a general, an admiral or the Armed Forces IG leader (IG not marginal), alive, free, not the ruler, `commander_coup_strength` at least 0.9 times the resistance, and **either** an Armed Forces officer who is disloyal (loyalty below uncertain, Armed Forces approval -5 or lower, or, under Channel 2, loyalty below neutral, or below reliable (75) while Armed Forces approval is below 5, so a content governing army can still produce a Free Officer) **or**, only while Channel 1 is open (`cwp_coup_army_disaffected`), an officer of another group whose own IG approval is -5 or lower. Under Channel 2 alone the plotter is always an Armed Forces officer. The gate reads the officers' grievance, so another group's content general can no longer carry it (the run's Intelligentsia general who led an Armed Forces coup and put the Intelligentsia in power). `cwp_coup_begin_plot` orders by `cwp_coup_plotter_rank` (strength, +100 for Armed Forces officers, minus loyalty/2, so the least loyal come first). The plot bar's vanilla "won back" term (loyalty/10 a week at loyalty 50+) applies at 50+ only while the Armed Forces are disaffected; otherwise from reliable loyalty (75+), or it would collapse nearly every Channel 2 plot, so an Armed Forces plotter comes first. `create_coup_from_character` (explicit caller choice) is unchanged. Sponsored plots: `cwp_coup_is_sponsored_candidate` (below neutral, approval below 0, ratio 0.75) plus `cwp_coup_fits_sponsor` (below).
- **Pressure** (`cwp_coup_pressure`; gate 3, high tier 6):

| Group | Term | Points |
|---|---|---|
| Grievance | Armed Forces approval -5 or lower / -10 or lower | +2 / +1 more |
| Grievance | Armed Forces insurrectionary | +2 |
| Ambition | an army with weight (clout 5%, or 2% under an unelected regime) / powerful | +1 / +1 more |
| Ambition | a monarch without universal or census suffrage, or an unelected civilian, rules the officers (no franchise; not an Armed Forces ruler) | +1 |
| Discredit | legitimacy below 40 / below 20 | +1 / +1 more |
| Discredit | default, else debt at 75% of the ceiling | +2, else +1 |
| Discredit | a lost war (`recently_lost_war`, 5 years) | +2 |
| Discredit | radicals 15% of the population or more | +1 |
| Other | the left in power (does not open Channel 2) | +2 |
| Other | the army opposes the bill being enacted | +1 |
| Sponsor | a foreign sponsor (`coup_sponsor`) | +2 |
| Other | the coup trap (10 years) / postponed elections / a communist insurgency | +1 each |
| Damping | electoral democracy (broad franchise, no coup in 20 years) at legitimacy 40-49 / 50-59 / 60+ | -1 / -2 / -3 |

  Approval -5 alone (+2) plus any one aggravating term reaches 3. Channel 2 needs clout (+1), one discredit term and one more point (a monarchy or unelected ruler, a powerful army, a second discredit term), so a strong army facing a discredited king after a lost war scores 4.
- **Cooldowns (rework 10 Dec 2026).** The mod's cooldowns set the pace; vanilla's five-year `coup_cooldown_var` from `ip4_coup_cleanup_effects` is removed in `cwp_coup_close_plot` and `cwp_coup_succeed`: success 3 years (was 5), crushed 3, uncovered, collapsed or timed out 2, defused in `cwp_coup.10` 1 (cabinet or pay; the concession itself usually lifts the approval out of Channel 1), a vanished plotter at the roll 1. `cwp_coup.10` AI weights: cabinet 1, pay 1 (each x0.5 at pressure 6+), let the plot run 3 (+2 with a franchise and the unions in government). Side effect: `cwp_coup_can_be_sponsored` and `cwp_latam_land.3` test `cwp_coup_cooldown`, so they are now also closed for 2 years after an uncovered or collapsed plot (intended: the officer corps has just been through a purge or a scare).
- **Stale plot event.** `cwp_coup_is_under_way` counts `coup_event_active` only while a character with `golpista_var` (not in exile) exists, so a cancelled `cwp_coup.10` (its `after` does not run) stops blocking plots once the plotter is gone.
- **Takeover**: vanilla's `ip4_coup_victory_effect`, reused unchanged (government effects through the `REPLACE` in `zz_vanilla_scripted_effects.txt`); its sponsor branch tests the retired `orchestrate_coup` pact and stays inert, so `cwp_coup_succeed` runs the sponsor branch itself (covert-success modifier, `catalyst_orchestrate_coup_successful`, bloc leverage, `cwp_coup.6`).
- **Cleanup.** `cwp_coup_close_plot` = vanilla's `ip4_coup_cleanup_effects` + `cwp_coup_clear_vars` + `cwp_coup_clear_plot_vars`, and sets `cwp_coup_resolved` (30 days), which a new plot removes. `cwp_coup_plot_live` (neither `cwp_coup_resolved` nor `cwp_coup_rolling`) guards the visible outcomes and the arrest button, so a plot that is being resolved by an event closes silently and the event cleans up.

## Sponsor a Coup (`cwp_coup_covert_backing`, `common/diplomatic_actions/cwp_coup_actions.txt`)

**No DLC gate.** Built from the former `orchestrate_coup` body: `potential` a weaker, non-communist target; `possible` the target is open (`cwp_coup_can_be_sponsored`: at peace, no caretaker promise running, eligible, no plot or cooldown, a fitting officer), no other sponsor, not the leader of our camp, not at war, diplomatically relevant. Influence only: pact `cost = 100`; while it runs the target has `country_coup_resistance_mult` -0.25. Breaking it (manually or automatically) during a plot sets `cwp_coup_backing_withdrawn` (plot -3 a week, one year), at evidence 75+ suspicion, and then removes `coup_sponsor` from the target (net plot -4 a week; the sponsor can no longer be proven). Text the target can read never names the sponsor. AI: camp leaders evaluate at 0.05, camp majors at 0.02; the West against left-led governments, the East against Western-aligned governments not led by the left, or anyone against an ideological opposite; +30 when the target's pressure is 6+; never a friendly (cordial) member of its own camp; **a Western sponsor never a Western-aligned (`cwp_cw_in_west`) government unless the left governs it, an Eastern sponsor never a country of the Eastern camp** (10 Dec 2026, after the run's British-backed coup in a Western-core Cuba); never its own client (`cwp_coup_client_of`) or a government that proved its last plot (`cwp_coup_exposed_by`); one sponsorship per 4 years (`cwp_coup_ai_sponsor_cd`), 6 after a proven exposure; `max_influence_spending_fraction = 0.15`. No `texture` line: the lens icon is looked up by key (`gfx/interface/icons/lens_toolbar_icons/cwp_coup_covert_backing.dds`, a byte copy of the base game's `orchestrate_coup.dds`, placeholder).

**Plotter fits the sponsor** (`cwp_coup_fits_sponsor = { SPONSOR = ... }`, character scope): a Western sponsor never backs a communist (`cwp_party_state_communist_leader`: Marxist-Leninist, neocommunist, market socialist, Maoist, communist, vanguardist); an Eastern sponsor never backs a fascist or integralist (`ideology_fascist`, `ideology_integralist`); a sponsor outside both camps backs anyone. `cwp_coup_can_be_sponsored` reads `ROOT` as the sponsor (the action's actor, the button's owner) and so filters both the action's `possible` and JE7's button; `cwp_coup_begin_sponsored_plot` filters with `var:coup_sponsor`. The East rule is deliberately narrow: an Armed Forces officer of no stated far-right ideology stays acceptable, as with the Soviet-backed officers of the period.

JE7's covert action button (`cwp_latam_int_covert_button`) is unchanged: it keeps its money cost, sets `coup_sponsor` and calls `cwp_coup_begin_sponsored_plot`; both bars read `coup_sponsor`, so it behaves like the pact without the resistance malus.

## DLC audit (3 Dec 2026)

- In 1.15.3 every coup script and loc file is in the base game (`game/common`, `game/events`, `game/localization`); `game/dlc/` holds only assets. The one hard gate in the coup path was `has_dlc_feature = ep2_content` in `orchestrate_coup` (The Great Wave, dlc018, per `dlc_metadata/00_dlc_metadata.txt`; not Sphere of Influence). It is gone with the retired action.
- Static check on the coup path, empty: `git grep -nE "has_dlc_feature|votp_|1\.3_ip1|/dlc/" -- events/cwp_coup common/*/cwp_coup* common/journal_entries/01_coup.txt events/iberia_events/ip4_coup_events.txt common/diplomatic_actions/57_orchestrate_coup.txt localization/english/cwp/coup`.
- Remaining `has_dlc_feature` lines in the SHARED files are outside the coup path: the exile, retire and accident interactions only wrap the `doing_coup_for_player_tt` tooltip in `OR = { voice_of_the_people_content ip4_content }` (without DLC the line is skipped, nothing is blocked); `send_to_jail` (`ip2_content`) is not used by the coup system; the Portugal decisions are vanilla's `ip4_content` content.
- Assets, all base game: videos `event_window_1char_tabloid` (gui), `middleeast_courtroom_upheaval`, `middleeast_police_breaking_door` (was `votp_prison`), `europenorthamerica_capitalists_meeting` (was `votp_conspiring`), `unspecific_politicians_arguing`, `europenorthamerica_political_extremism`, `europenorthamerica_before_the_battle`, `unspecific_signed_contract`, `unspecific_military_parade`; sound `event:/SFX/Events/misc/2Characters` (base `Events.bank`); icons `event_portrait`, `event_military`, `event_newspaper`, timed modifier icons `modifier_documents_*`, `modifier_rifle_*`, `modifier_fist_*`, `modifier_flag_*`.
- Reused base-game pieces: script values `commander_coup_strength`, `country_coup_resistance`; modifier types `country_coup_resistance_add/_mult`, `character_coup_strength_add/_mult`; `ip4_coup_victory_effect` and sub-effects; `ip4_coup_get_*_pronunciamento_state`; markers `golpista_var`, `golpista_ig_var`, `coup_sponsor`, `coup_event_active`, `coup_reason_var`, `coup_loc_*_var`; `character_get_and_save_coup_reason`, `get_coup_je_text`; static modifiers `coup_resisted`, `failed_coup`, `incompetent_coup_attempt`, `modifier_super_failed_coup`, `modifier_preempetive_coup`; catalysts `catalyst_orchestrate_coup_successful/_failed/_fizzled`; messages `successful_coup_in_country`, `failed_coup_in_country`, `*_orchestrated_coup_in_country`; concepts `concept_coup`, `concept_coup_resistance`.
- Not verified without DLC: the failed/fizzled catalysts create a political lobby (`lobbies` is a DLC feature flag); worst case no lobby appears.

## Stable API

| Kind | Names |
|---|---|
| Events | `cwp_coup.10` (start a plot; re-checks `cwp_coup_can_start_plot`), `ip4_coup.1` (permanent forwarder to `.10`), `cwp_coup.11` (foreign-backed plot), `cwp_coup.12` (uncovered or collapsed), `cwp_coup.13` (the officers move), `cwp_coup.1` (new rulers), `cwp_coup.2` (hidden roll), `cwp_coup.3` (crushed), `cwp_coup.4` (sponsor exposed), `cwp_coup.5` (promised elections), `cwp_coup.6` (the sponsor's terms), `cwp_coup.14`-`.17` (plot beats), `cwp_coup.18` (rival's warning), `cwp_coup.19` (appeal to the patron); `ip4_coup.2`/`.3`/`.11` hidden forwarders |
| Journal entry, bars | `je_cwp_coup`; `cwp_coup_plot_bar`, `cwp_coup_evidence_bar` (read with `je:je_cwp_coup ?= { "scripted_bar_progress(<bar>)" >= N }`) |
| Triggers | 10 Dec: `cwp_coup_army_rules`, `cwp_coup_army_disaffected`, `cwp_coup_regime_discredited`, `cwp_coup_consolidated_democracy`, `cwp_coup_ambitious_army`, `cwp_coup_fits_sponsor = { SPONSOR }` (character); `cwp_coup_player_allowed`, `cwp_coup_country_eligible`, `cwp_coup_is_under_way`, `cwp_coup_on_cooldown`, `cwp_coup_left_in_power`, `cwp_coup_army_opposes_bill`, `cwp_coup_is_plotter_candidate` / `cwp_coup_is_sponsored_candidate` (character), `cwp_coup_has_plotter`, `cwp_coup_can_start_plot`, `cwp_coup_can_be_sponsored`; new `cwp_coup_is_sponsored`, `cwp_coup_civilian_conspirators`, `cwp_coup_plot_live` |
| Effects | `cwp_coup_begin_sponsored_plot` (set `coup_sponsor` on the target first, `years = 3`), `cwp_coup_succeed`, `cwp_coup_fail`, `cwp_coup_save_scopes`, `cwp_coup_clear_vars`, `cwp_coup_defuse = { YEARS = n }`, `cwp_coup_expose_sponsor` (proof), `cwp_coup_save_cold_war_reason`; new `cwp_coup_suspect_sponsor`, `cwp_coup_open_plot = { CHARACTER }`, `cwp_coup_open_sponsored_plot = { CHARACTER }`, `cwp_coup_strike_now`, `cwp_coup_close_plot`, `cwp_coup_clear_plot_vars`, `cwp_coup_end_quietly`, `cwp_coup_arrest_succeeds/_fails`; vanilla `create_coup_from_character = { CHARACTER = scope:x }` (does nothing while `cwp_coup_is_under_way`; callers should still check `cwp_coup_is_under_way = no` and usually `cwp_coup_on_cooldown = no`) and `create_coup_event_from_character` |
| on_actions (hooks) | `cwp_coup_on_plot_started`, `cwp_coup_on_succeeded`, `cwp_coup_on_failed`, `cwp_coup_on_exposed` (root = the country) |
| Variables (country) | `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the caretaker promise), `cwp_coup_trap` (10 years after a success; removed when power is handed back), `cwp_coup_client_of` (10 years, the sponsor whose terms the new rulers accepted), `cwp_coup_exposed_by` (10 years, the proven sponsor), `cwp_coup_cooldown`, `coup_sponsor` (vanilla's; 3-year backstop), `cwp_coup_rolling` (14 days, roll pending), `cwp_coup_plotter` / `cwp_coup_leader` (30 days), `cwp_coup_past_coup` (20 years after a success; bars the consolidated-democracy damping) |
| Modifiers | `cwp_coup_patron_guarantee` (readable: a camp leader stands behind the government), `cwp_coup_patron_appeal` (the appellant's price) |
| Script values | `cwp_coup_pressure`, `cwp_coup_bar_grievance`, `cwp_coup_plotter_rank` (character), `cwp_coup_strength_ratio` (0.9), `cwp_coup_sponsored_ratio` (0.75), `cwp_coup_infamy_<5/7/10/15>` |
| Coup reasons (JE text) | vanilla 1-7 where they apply, else 10 economic crisis, 11 defeat in war, 12 the left in government, 13 a government without authority, 14 the army's grievances (`cwp_coup_reason_<n>`, through `get_coup_je_text`) |

## Retired vanilla pieces (same-name overwrites the coup system owns)

| File | Now |
|---|---|
| `events/iberia_events/ip4_coup_events.txt` | five hidden forwarders (`orphan = yes`): `.1` -> `cwp_coup.10` (permanent public API), `.2` -> `cwp_coup_strike_now` while `je_cwp_coup` runs, `.3` -> `cwp_coup.12`, `.11` -> `cwp_coup.11`, `.4` -> `always = no` |
| `common/journal_entries/01_coup.txt` | `je_ip4_coup` adoption stub: one hidden outcome hands a live plot (a `golpista_var` character, no `je_cwp_coup`, no roll) to `je_cwp_coup`, else `cwp_coup_close_plot` |
| `common/diplomatic_actions/57_orchestrate_coup.txt` | `orchestrate_coup` dead key (lobby appeasement factors and the vanilla victory effects name it): `potential`/`possible` `always = no` |
| `common/scripted_effects/00_victoria_ip4_scripted_effects.txt` | `create_coup_from_character` (guard kept) -> `cwp_coup_open_plot`; `create_coup_event_from_character` -> `cwp_coup_open_sponsored_plot`; `character_execute_immediate_coup` reads `je_cwp_coup` and calls `cwp_coup_strike_now`; `ip4_coup_cleanup_effects` breaks `cwp_coup_covert_backing` and removes `cwp_coup_backing_withdrawn` |
| `events/agitators_events/coup_events.txt` | `coup_pulse_events.1`-`.10` kept, marked `orphan = yes`, never fired (they used DLC videos); `je_cwp_coup` has its own beats |
| Vanilla loc `je_ip4_coup*`, `cwp_coup_squeeze.*` | unused; `cwp_coup_squeeze.*` orphan for one cycle |

Vanilla's `je_ip4_coup_progress_bar` (`00_ip4_victoria_progress_bars.txt`) still loads and reads `orchestrate_coup_aborted`; the dead `orchestrate_coup` keeps a setter in its never-run `manual_break_effect`, and `ip4_coup_cleanup_effects` still removes it for old saves, so the variable checker sees both sides.

## Callers (3 Dec 2026)

| Caller (file) | Owner | Uses | Status |
|---|---|---|---|
| `events/cwp_europe/cwp_eur_south_events.txt:215` (`cwp_eur_tr.3`) | `cwp_eur_` | `create_coup_from_character` | works as is |
| `events/cwp_europe/cwp_eur_south_events.txt:189` | `cwp_eur_` | `cwp_coup_is_under_way = no` | works as is; the comments at `cwp_eur_south_events.txt:162` and `cwp_eur_south.txt:145` still name `je_ip4_coup` (owner) |
| `common/journal_entries/cwp_ebloc.txt:836-872` (on CWP2) | `cwp_ebloc_` | `cwp_coup_is_under_way`, `_on_cooldown`, `_is_plotter_candidate`, `create_coup_from_character`, both hooks | works as is; the plotter rule of 10 Dec (Armed Forces officer, or another group's officer only while the Armed Forces are disaffected) now also applies to the putsch |
| `common/decisions/ip4_portugal_decisions.txt:77,150` | vanilla overwrite | `je_ip4_coup`, `create_coup_from_character` | changed here (77 -> `cwp_coup_is_under_way = yes`); 150 works as is |
| `common/scripted_buttons/cwp_latam_cold_war_buttons.txt:111-115` | `cwp_latam_` | `coup_sponsor` + `cwp_coup_begin_sponsored_plot` | works as is |
| `events/cwp_latam/cwp_latam_politics_events.txt:310`, `cwp_latam_coup.1` | `cwp_latam_` | `ip4_coup.1` | works as is (permanent forwarder); optional later: `cwp_coup.10` |
| `cwp_latam_politics_buttons.txt:239,256`, `cwp_latam_politics_events.txt:258-266`, `cwp_latam_politics.txt`, `cwp_latam_conflict.txt`, `cwp_latam_on_actions.txt` | `cwp_latam_` | `cwp_coup_has_plotter`, `_is_plotter_candidate`, `_is_under_way`, `cwp_coup_recent`, `cwp_coup_on_succeeded` | works as is. **Follow-up after both branches land:** the reshuffle button and `cwp_latam_land.3` pick "the" plotter by `commander_coup_strength`; they should order by `cwp_coup_plotter_rank`, as `cwp_coup_begin_plot` does, or they can remove a different officer from the one who would lead |
| `cwp_bureaucratic_authoritarianism.txt`, `cwp_ig_ideology_effects.txt`, `cwp_ideology_drift_events.txt` | various | `recent_coup_or_revolution_var` | works as is (set by the reused victory effect) |
| `feat/asia-coup-flavor`, `cwp_mena_coup_flavor_on_actions.txt`, `local/afr-coup-flavor` | `cwp_asia_`, `cwp_mena_`, `cwp_afr_` | switch, selector, 8 keys | works as is; optional: comments naming `ip4_coup.1/.2` -> `cwp_coup.10/.13` |
| Character interactions (`00_`, `01_additional_`, `zz_vanilla_`), `08_tsarpoints_buttons.txt`, `zz_vanilla_scripted_buttons.txt` | vanilla overwrites | `je_ip4_coup` | changed here (`je_cwp_coup`) |

## Frequency target

Successful coups per year, from Powell & Thyne-type counts. Untested; tune from an observer run counting the vanilla globals `num_coups` (journal entries opened), `successful_coups` and `failed_coups`.

| Period or region | Target |
|---|---|
| Worldwide, 1946-59 | 2-4 |
| Worldwide, 1960-79 | 4-7 |
| Latin America, 1960s | 1-2 |
| Africa, 1965-80 | 2-4 |
| Communist states | about 0 (excluded by rule) |
| Stable Western democracies | about 0 (low pressure) |
| After 1990 | 1-3 (falls only through game state) |

Failed, uncovered and abandoned plots run at about 1.5-2 times the successes. Rates: plot +1 to +4 a week, evidence +2 to +4 (+3 more under investigation); a strong plotter in a weak state strikes in about 6 months, a police state uncovers a weak plot in about 8.

### Run evidence (observer run 1946-1991.3 on CWP2 b66e35e3d, old coup system, same gate, pressure and plotter logic)

- 109 plot journal entries in 45 years (about 2.4 a year; 30-60 planned), 40 successes (0.37 per plot; about 0.18 planned): 0.4 a year 1946-59 (target 2-4), 1.05 a year 1960-79 (target 4-7), 1.2 a year 1980-91.
- Countries with Armed Forces approval -5 or lower: 20 (1950), 33 (1960), 43 (1970), 46 (1980) of about 135; -10 or lower: 5 / 14 / 23 / 23. Strong armies (clout 10%+) under a non-army ruler: 10 / 16 / 20 / 18, nearly all content (approval above -5), often in government, so they never plotted (Egypt kept its monarchy to 1990).
- Stable democracies couped: Iceland 1955 and West Germany 1973 (through the Eastern Bloc putsch, see below), Luxembourg 1957, Japan 1976, Norway 1981 (regular).
- Cuba: an Intelligentsia general (a figure-pool agitator the AI had made a general) led an Armed Forces-grievance coup in 1979 and put the Intelligentsia in power; Britain (West) sponsored him again in 1990 against a Western-core government and got a Marxist-Leninist strongman.
- Outcomes: junta 21, strongman 11, caretaker 4.
- Not ours, reported to owners: `cwp_country_has_communist_leadership` (ruler ideology alone makes a communist state, which flips the camp and makes the country coup-proof; `cwp_amendment_triggers.txt`); the Eastern Bloc perestroika putsch fires in democracies whose ruler is Marxist-Leninist (11 of 36 successes; `cwp_ebloc.txt` ~825-865); vanilla power-bloc membership survives a regime change.

### Frequency arithmetic (10 Dec 2026)

Weights: base tier (pressure 3-5) `100 = 0` / `15 = cwp_coup.10`, 13.0% a month (r = 1.57 a year, taken as 12 x the monthly chance; the hazard is slightly higher); high tier (6+) `100 = 0` / `30 = cwp_coup.10`, 23.1% a month (r = 2.77). Assumptions, not measured (legitimacy is not in the save): an angry army reaches pressure 3 with probability p_P = 0.7, a plotter passes the strength test with p_S = 0.5, a journal entry succeeds 0.30-0.37 of the time (the run's 0.37 less the evidence bar).

`cwp_coup.10` (AI weights cabinet 1, pay 1, plot runs 3; defuse x0.5 at pressure 6+): with both defuse options open 40% defused, with the Armed Forces already in government 25%, at pressure 6+ 14-25%. Taken as 30% defused, 70% journal entry (it was 55/45 at weights 2/2/3).

Lockout after a `cwp_coup.10`: defused 1 year; journal entry about 0.7 years plus 2-3 years of cooldown (success 3, crushed 3, uncovered or collapsed 2: mean about 2.6). L = 0.3 x 1 + 0.7 x 3.3 = **2.6 years** (2.8 at the previous commit, about 3.9 with vanilla's five years).

A country that keeps qualifying fires `1 / (1 / (r x p_P x p_S) + L)` = 1 / (1.82 + 2.6) = 0.23 `cwp_coup.10` a year and 0.7 x 0.23 = **0.16 journal entries a year** (0.10 at the previous commit). Pool: the run's angry armies plus about 2-5 effective Channel 2 countries: about 24 (1950), 38 (1960), 48 (1970-80).

| Period | `cwp_coup.10` a year | Journal entries | Successes (x0.30-0.37) | Run (regular) | Target |
|---|---|---|---|---|---|
| 1946-59 | about 5.5 | about 3.8 | 1.1-1.4 | 0.3 | 2-4 |
| 1960-79 | 9-11 | 6-7.6 | 1.8-2.8 | 0.75 | 4-7 |

Back-test: the old weights (r = 0.57) with p_P about 0.5 give 0.09 plots a year per angry country, 1.8-4.2 a year for 20-46 countries, against the run's 2.4 journal entries a year, so the model is in the right range. The run's success counts include the Eastern Bloc putsch (11 of 36 identified successes, outside `cwp_coup.10`); regular plots succeeded about 0.29 of the time, about 0.3 a year in 1946-59 and 0.75 in 1960-79.

Expected: about 3-4 times the run's regular coups, close to but still under the lower end of the target. Caveats, both of which push the real figure down: a defused plot usually lifts the Armed Forces' approval (cabinet seats, pay) and closes Channel 1, so the 1-year lockout is rarely the binding one; and p_S is a guess. The structural ceiling is 1/L = 0.38 plots a year per country with 20-50 qualifying countries at once. Read the next observer run for p_S (plotter-test failures), the defuse share and the pool, then turn the knobs below. Sponsored coups (about 0.2 a year in the run) come on top. Democracies: graded damping, and Channel 2 closed at legitimacy 60+, so stable democracies about 0.

## Knobs, in order

1. The two pulse weights (`common/on_actions/cwp_coup_on_actions.txt`); the cooldowns (L above) and `cwp_coup.10`'s AI weights.
2. The evidence base (+1) and the police terms (`cwp_coup_bars.txt`).
3. `cwp_coup_strength_ratio` (and `cwp_coup_sponsored_ratio`); the tier thresholds 3 and 6; the Channel 2 clout floors (0.05, and 0.02 under an unelected regime) and the democracy damping bands (-1/-2/-3).
4. The arrest tiers (`cwp_coup_btn_arrest`).
5. The plot bar's sponsor term; the pact's `second_modifier` (-0.25).

## Outcome-variance changes (19 Dec 2026)

From the regime diagnosis (outcome-variance thread, Findings 1 and 2). No tags, no dates; every rule reads game state.

1. **Officers' revolution** (`cwp_coup.1` option `e`, `events/cwp_coup/cwp_coup_events.txt`). Offered when the country has `law_monarchy`, the monarch governs (`cwp_country_has_parliamentary_crown = no`), the crown is the country's own (`cwp_crown_is_dominion_realm = no`) and the plotter is alive. It activates `law_presidential_republic`, seats the plotter (as the strongman option does), runs `cwp_crown_depose` (royal family exiled, pretender remembered) and exiles the old monarch if he is no longer ruler; the Armed Forces get a concession, the groups that approve the monarchy a grievance (5 years). AI weight (motives, exempt): base 3, +12 for a republican, nationalist, socialist, Kemalist, Ba'athist or Gaullist plotter, x0 for a plotter whose ideology approves the monarchy (`cwp_ai_approves_monarchy`), +4 against a discredited crown, x0.3 when the Armed Forces approve (0 or more) and legitimacy is 50 or more, so a crown that holds the army's loyalty mostly survives. Parliamentary crowns (Thailand, Greece, Scandinavia) and shared-crown realms never see the option.
2. **Clout floor** (`cwp_coup_army_has_weight`, `cwp_coup_regime_unelected` in `common/scripted_triggers/cwp_coup_triggers.txt`; the ambition term in `common/script_values/cwp_coup_values.txt`). The 10% floor of Channel 2 shut it for nearly every 1946 army (setup clout: Egypt 2.7%, Iraq 2.8%, Thailand 1.4%, Turkey 4.5%, Afghanistan 4.9%, Ethiopia 5.0%, Libya 7.9%). Now 5%, or 2% where nobody votes or a monarch rules without universal or census suffrage (clout understates the one organised body outside the court there). Plot weight is unchanged: the pressure score still needs grievance, discredit and ambition, so legitimacy, officer grievance and army strength still set the rate. Thailand (1.4%) still enters through Channel 1 and, with change 4, through its coup history.
3. **Coup map** (`commander_coup_strength`, `country_coup_resistance` and their display copies in `common/script_values/ip4_je_values.txt`; helpers in `common/script_values/cwp_coup_values.txt`). Vanilla's rank term (rank / sum of all generals' ranks x 5) gave a lone general of a tiny army the full +5 (Burma, Ceylon, Luxembourg, new states after the handover) and a big officer corps almost nothing. Now rank / the top general's rank (`cwp_coup_top_army_commander_rank`, `_navy_`, at least 1) x 3, plus an army-size term (battalions / 50, capped at 2; navy: ships / 30), so the maximum is still 5 but a micro-army no longer reaches it. Resistance gains `cwp_coup_civilian_control`: +2 in a consolidated democracy (broad franchise, no coup in 20 years, legitimacy 60+), +1 in an electoral democracy at legitimacy 50-59. Channel 1 is closed in a consolidated democracy unless the government is also discredited (`cwp_coup_army_disaffected` now reads `cwp_coup_consolidated_democracy` and `cwp_coup_regime_discredited`; the legitimacy term cannot hold at 60+, so a lost war, default, heavy debt or many radicals are what reopen it). The gate, the plotter test, the plot bar and the coup reason all read that one trigger. Unverified in game: the `ordered_scope_character ... max = 1` form inside a script value, and `army_size_including_raised_conscripts` units (battalions per the engine reference) against the 50 divisor.

## Files

New: `common/journal_entries/cwp_coup.txt`, `common/scripted_progress_bars/cwp_coup_bars.txt`, `common/scripted_buttons/cwp_coup_buttons.txt`, `common/diplomatic_actions/cwp_coup_actions.txt`, `gfx/interface/icons/lens_toolbar_icons/cwp_coup_covert_backing.dds`, `localization/english/cwp/coup/cwp_coup_race_l_english.yml`, `localization/english/replace/cwp_coup_replace_l_english.yml` (vanilla coup reasons 2 and 3). Coup system files: `common/on_actions/cwp_coup_on_actions.txt`, `common/scripted_triggers/cwp_coup_triggers.txt`, `common/script_values/cwp_coup_values.txt`, `common/scripted_effects/cwp_coup_effects.txt`, `common/static_modifiers/cwp_coup_modifiers.txt`, `events/cwp_coup/cwp_coup_events.txt`, `common/customizable_localization/cwp_coup_flavor.txt`, `localization/english/cwp/coup/cwp_coup_l_english.yml`. Overwrites: the table above and [vanilla-updates.md](vanilla-updates.md).

## Notes

- `cwp_coup.13` options a and b defer the outcome to the hidden roll `cwp_coup.2` seven days later, so their modifiers count. The plotter is kept in `cwp_coup_plotter`, because cleanup can remove `golpista_var` before the roll; the roll aborts (cleanup, one-year cooldown) if the real plotter is gone.
- `cwp_coup_strike_now` reads the evidence bar before the journal entry closes: at 50+ it sets `cwp_coup_evidence_high` (30 days, read by `cwp_coup_fail` for the proof tier) and gives `cwp_coup_forewarned` (coup resistance +2 for 30 days).
- `cwp_coup.16` picks the Industrialists if they qualify, else the Landowners (not strictly the angrier of the two).
- **Reason 6 (foreign-backed):** `get_coup_je_text` shows `cwp_coup_reason_6` ("with the promise of foreign backing") only once the government suspects foreign backing (`cwp_coup_foreign_suspected`); before that `cwp_coup_reason_6_unknown` ("For reasons that remain unclear"). The sponsor is never named. **Reason 15** (`cwp_coup_reason_15`, "Convinced that the government can no longer keep order"): a plot opened by an ambitious army (Channel 2) with no lost war, debt, left government or low legitimacy to cite.
- `cwp_cw_east` is set only for communist states (`cwp_cw_update_camps`, both passes test `cwp_cw_is_communist_state`), so `cwp_coup_backlash_east` ("Anti-Communist Backlash") names the camp correctly.
- Vanilla reasons 2 and 3 (petitions, failed negotiations) are reworded in `localization/english/replace/cwp_coup_replace_l_english.yml`; 4, 5 and 7 cannot fire here (their traits and modifiers do not exist in the mod).
- `cwp_coup_strike_now` runs only while `cwp_coup_plot_live` holds, so an exile, retirement or accident after a strike or an arrest cannot fire a second `.13`. `.11`, `.12` and `.13` have no cancellation trigger (their `after` blocks and the roll do the cleanup); `.10` keeps vanilla's, and a cancelled `.10` (which skips its `after`) no longer blocks plots: see Stale plot event above.
- Exposure to the sponsor reads what the target country can see: `cwp_coup_suspect_sponsor`'s relations hit and the sponsor's covert-success modifier run in `hidden_effect`, so no tooltip of the target names the sponsor.
- `cwp_coup_lied` is one flag per sponsor (2 years), not per target; `cwp_coup_exposed_in` is one slot (two proofs within 30 days overwrite it). Acceptable at today's rates.
- `cwp_coup.13` a devastates the plotter's state only if we own it (the base can lie abroad). `cwp_coup.19` b (decline) is open to every patron and is the one default option.
- `cwp_coup_fail` leaves out vanilla's `exile_golpista_var` / `retire_golpista_var` branches (nothing in the mod sets them).

## Open checks (in game, not yet run)

- No-DLC launch (every DLC disabled in the launcher playset; confirm in game.log): error.log clean of `cwp_coup`, `ip4_coup`, `orchestrate_coup`, `coup_pulse`, `je_ip4_coup_progress_bar`.
- `event cwp_coup.10 <TAG>` with low Armed Forces approval: all three options; the flavor title resolves for a LatAm and a MENA country.
- `je_cwp_coup`: both bars show their factors (the scope of `progress_condition` inside `owner = { }`, the cross-bar read); raise evidence to 50 and press Arrest; raise the plot to 100 -> `.13` -> roll -> `.1` (each option).
- Exile the plotter through the interaction -> `.13` at once; the journal entry then closes silently.
- As the USA, **Sponsor a Coup** against a left-led minor: the action shows with no DLC, the lens icon resolves by key, influence is charged, the target gets `.11`; force `.18` and `.19` with `event`; crush the coup with evidence 50+ -> `.4` to the USA and the backlash on the target; record whether the target sees the pact in its outliner, and whether the diplomatic-action notification it receives when the pact starts ("Foreign contacts with our officers") shows the sponsor's flag or name. The engine has no field to suppress that notification for the target; if it names the sponsor, the covert design leaks from day one and needs a message override.
- The failed/fizzled catalysts without the lobby DLC feature; `set_owes_obligation_to` in `.6` outside a power bloc.
- `cwp_coup.5` a: `call_election` under a franchise; `remove_ruling_interest_group` with another IG governing.
- `cwp_eur_tr.3`, JE7's covert button and (if merged) the Eastern Bloc putsch reach `je_cwp_coup`; an old save with a running `je_ip4_coup` is adopted.
- GUI screenshot: bar labels, status line, button names, outcome headers.
- Observer run 1946-1970 counting `num_coups`, `successful_coups`, `failed_coups` against the targets above.

## Pending Jack decisions

- **Subjects:** `cwp_coup_country_eligible` excludes every subject. Allow coups in client states and exclude only colonial and chartered types?
- **Old LatAm ids:** removing the `cwp_latam_coup.1`-`.6` stubs and the `cwp_latam_` wrappers once no other thread uses them (CLAUDE.md rule 10).

## v2 ideas (not built)

The sponsor's own operation journal entry with scope levels and a Signal button; a presidential guard lever; a regional variant suffix set (`_12`, `_14`) in a contract v4.

## Flavor hook

The selector ships with the `latam` and `mena` blocks and the fallback `cwp_coup_generic_`; the 8 suffix entries are `cwp_coup_flavor_1_t` ... `cwp_coup_flavor_5_d` (`parent = cwp_coup_flavor`). Published verbatim from the judged plan.

### Coup flavor-hook contract (v3, 3 December 2026)

The worldwide coup system (`cwp_coup.*`; owner: the coup system, `docs/agents/areas/coups.md`) reads regional text for four of its events through the selector `cwp_coup_flavor` (`common/customizable_localization/cwp_coup_flavor.txt`). Version 3 changes only the event mapping (point 3) and adds two hooks (point 7). The switch, the selector, the key names and the scopes are unchanged from v2. **No region has to change any text or script.**

1. **Add your region in one commit:** (a) set the switch from your own script (your own on_action or effect) on each country that should read your text: `set_variable = cwp_coup_flavor_<region>` (e.g. `asia`, `eur`, `ebloc`, `mena`, `usa`, `afr`); (b) add your block to the selector, directly before the generic fallback: `text = { trigger = { has_variable = cwp_coup_flavor_<region> } localization_key = cwp_<region>_coup_ }`; (c) write your keys (point 2). Nothing reads a region variable before something sets it. Remove your switch if your text stops fitting.
2. **Write all eight keys** in your own loc file (a missing key shows raw): `cwp_<region>_coup_1_t`, `_1_d`, `_2_t`, `_2_d`, `_4_t`, `_4_d`, `_5_t`, `_5_d`, plus the stem `cwp_<region>_coup_: "template"` (vanilla defines selector stems as loc keys).
3. **Event mapping:** `_1` = `cwp_coup.10` (reports of a plot reach the government; options: officers into the cabinet, raise military pay, watch them, which opens the plot journal entry; the plot then races the evidence, so `_1` should speak of reports or rumours, not of a plot known for certain); `_2` = `cwp_coup.13` (the officers move; options: loyal garrisons, workers' militias, step down); `_4` = `cwp_coup.1` (the armed forces have taken power; the next choice is caretaker government, junta or strongman, so `_4_t` must fit all three); `_5` = `cwp_coup.3` (the coup has been crushed; options: purge or amnesty). Generic only: `cwp_coup.11` (foreign-backed plot), `cwp_coup.12` (the plot is uncovered or collapses), `cwp_coup.14`-`.17` (plot beats), `cwp_coup.18` (a rival service's warning), `cwp_coup.19` (appeal to the patron), `cwp_coup.5` (promised elections), `cwp_coup.6` (the patron's price), `cwp_coup.4` (sponsor exposed). The old ids `ip4_coup.1` and `ip4_coup.2` are hidden forwarders to `cwp_coup.10` and `cwp_coup.13`.
4. **Scopes:** `ROOT` is the couped country (`[ROOT.GetCountry.GetNameNoFlag]`). In `_1_d` and `_2_d` the plotter is `[SCOPE.sCharacter('golpista_general').GetFullName]`. In `_4_d` the new leader is `[SCOPE.sCharacter('cwp_coup_leader').GetFullName]`. Do not use the plotter in `_5_d`: he may already be dead or in exile. For several countries in your region with different text, make each key call your own country selector, ending in a fallback to `cwp_coup_generic_<n>_<t|d>`.
5. **Rules:** titles 39 characters or fewer, descriptions 80 words or fewer; no dates and no later outcome stated as fact (coups fire from game state at any time); dynamic names; no invented quotations; Wikipedia-style period voice per `docs/agents/loc-style.md`; no personified objects.
6. **In the selector, touch only your own block.** Regions are listed in the order they land; the generic fallback stays last. Do not edit another region's block, the suffix entries or the generic keys (`localization/english/cwp/coup/cwp_coup_l_english.yml`); ask the coup system's owner.
7. **Hooks for game logic (not text):** the system fires the on_actions `cwp_coup_on_plot_started` (a plot journal entry opens; root = the country, `scope:golpista_general` saved), `cwp_coup_on_succeeded` (after a successful coup), `cwp_coup_on_failed` (after a crushed coup) and `cwp_coup_on_exposed` (a foreign sponsor is proven; root = the target, `var:cwp_coup_exposed_by` = the sponsor). Append to them from your own on_action file: `cwp_coup_on_succeeded = { on_actions = { cwp_<region>_on_coup_succeeded } }`. Never add an `effect` or `trigger` block to them. Readable state: `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the new rulers promised civilian rule), `cwp_coup_trap` (10 years after a success), `cwp_coup_client_of` (the new rulers accepted their sponsor's price), `cwp_coup_is_under_way = yes` and `cwp_coup_has_plotter = yes` (triggers). To start a plot, fire `cwp_coup.10` (it re-checks `cwp_coup_can_start_plot`; `ip4_coup.1` still forwards). For a foreign-backed plot, set `coup_sponsor` on the target to the sponsor country, then call `cwp_coup_begin_sponsored_plot = yes` in the target's scope. For a plot led by a given character, call `create_coup_from_character = { CHARACTER = scope:x }`.
