# Minor content (quality-audit follow-up)

Thread started 2026-11-17 to bring back the smaller items of the quality audit ([quality-audit.md](../quality-audit.md)) plus short constitutional-transition content for the countries that start 1946 as monarchies (#785). Korea, Germany, decolonization (including India, Algeria, Indochina, French West Africa), the international organisations (UN, NATO, Warsaw Pact, IMF) and the bloc objectives belong to other threads.

## Shared pattern

Every piece follows the core rule: nothing fires on a date. A journal entry opens from the country's state (tag, laws, occupation), and the result comes from bars driven by interest groups, laws, the occupier and the player's buttons.

- **Opinion bars chase a pivot.** A script value (`cwp_*_pivot`) adds up the factors with a `desc` for each, and the bar moves 15% of the gap each month (model: vanilla `je_two_spains_tension_bar` / `two_spains_tension_pivot`). The JE mirrors the bar into a country variable every month so events and buttons can read it.
- **Process bars** (assembly, convention, pressure) fill at a steady rate with modifiers; when full they put the question to a vote, they do not decide it.
- **Votes** add a random swing of -6 to +6 points to the bar on polling day, so a narrow lead can lose. Result variables feed custom loc in the result event.
- Campaign buttons move a capped campaign variable that the pivot reads (each press scales its approval price modifier with the press counter, and the AI waits while a press is running); they cost approval with the interest groups on the other side.

## Pieces

| Branch | Content | Countries | Notes |
|---|---|---|---|
| `feat/constitutional-transitions` | `je_cwp_institutional_question` (vote and pressure bars, campaign, heir, rig and forced-abdication buttons), `je_cwp_japan_postwar_constitution` (reform and occupation bars, the cabinet's draft, the occupier's draft, amendments *Symbol of the State*, *Article 9* and its Ashida reading) | ITA, BUL, ROM, GRE; JAP | Needs #785 (monarchy laws). Rigging and forced abdication need a council-republic occupier and the secret police (#792 gives BUL and ROM that) |
| `feat/sovietization` | `je_cwp_peoples_democracy`: communist control vs resistance; salami tactics, party merger, land reform, show trials, appeal to the West | Soviet-occupied countries except DDR and AUS, and (19 Dec 2026) unoccupied countries with a communist-led group in government that border a council-republic great power (`cwp_sov_unoccupied_orbit`; CZH starts unoccupied, as after the Red Army left in December 1945) | Outcome odds (Jack, 19 Dec 2026, proposal "Eastern Bloc outcome odds"): occupier pull +2 under military occupation, +1 under a control commission or puppet, 0 with none; opposition drag -4 x clout at full strength below control 50, fading above; new ending when control stays under 40 for 24 months (`cwp_sov_low_control_months_var`, `cwp_sov_democracy_survives` 10 years, patron relations -30); an unoccupied country that completes it becomes the patron's puppet, so the bloc-crisis entries reach it; a released satellite with communists still in the cabinet stays on the unoccupied path (occupier pull 0), and one without them ends at once; uprising concession weights rise when the patron is at war, legitimacy is under 50 or no communist-led group is in government; the occupier's State Treaty answer: see "Leaving the Soviet sphere" below. Targets: POL/ROM/BUL/HUN 85-90% people's republic, CZH 60-70%, FIN neutral 85-90%. A crown only slows control slightly (-0.5 a month); it no longer blocks completion (#855). Control grows with communist-led groups and Organized Labor in government and a secret police or intelligence agency; it falls with opposition clout, the clout of other non-communist groups and an independent judiciary. On completion (`cwp_sov.2`, single-party option) the strongest communist-led IG with a party, else Organized Labor, becomes the only legal party through vanilla's `sps_dominant_party_ig_var` (#858; same rule as `cwp_party_state_pick_lead_ig`); with no such IG the law falls back to the ruler's IG. Built for #792's pre-Soviet start laws |
| `feat/constitutional-transitions` (France) | `je_cwp_fra_constituent_assembly`: draft support and assembly bars, second-chamber and Bayeux buttons, up to three referendums | gated by France's start-state marker fra_republic_counter (no tag check) | Algeria and Indochina stay with decolonization. Resets `fra_republic_counter` to 4 after activating the parliamentary republic |
| `feat/postwar-settlements` | Spain's Law of Succession (decision); `je_cwp_ending_the_occupation` (case for sovereignty, occupier signs or refuses), Newfoundland | SPA; JAP; NEW | Korea, Germany and Austria (#840) have their own occupation content |
| `feat/nuclear-programme` | `je_cwp_atomic_monopoly` (any sole nuclear power; the 1946 American bomb is start state in common/history/global/cwp_nuclear_1946.txt), decision and `je_cwp_nuclear_programme` (fissile and design bars, uranium, espionage, foreign help, test), world reaction | any major power | Other content tests nuclear status with `cwp_is_nuclear_power` |
| `econ/civil-nuclear` | Decision, `je_cwp_civil_nuclear_programme`, `cwp_nuclear_cooperation` pact, `cwp_civnuc.*` events: civil reactors need an established program | any country | Reads the weapons triggers only; see [civil-nuclear.md](civil-nuclear.md) |
| `feat/royal-question` | `je_cwp_royal_question`: support for Leopold III's return (Catholic/Flemish vs Socialist/liberal IGs), consultation pressure, the vote, then the strikes: with powerful unions the King abdicates for Baudouin | BEL | Built 2026-11-18 |
| `fix/victorian-decision-leaks` | `[shared]` ten more REPLACE stubs in `zz_vanilla_decisions.txt` (audit R2) | | |

## Deferred, with reasons

- **Generic situations** (audit #12): master's generic economy JEs are building-count goals tied to its 2023 economy; the rebuild's economy is different. Needs a design with the economy thread.
- **Libya and the 1969 coup** (#14): needs an independent Libya, which decolonization produces. Build after #793.
- **Dynamic ideology events** (#13): waits for the ideology pack (#777).
- **Music** (#18): three CWP tracks by Arcady on master (about 100 MB of WAV). Presentation call for gui-art and Jack.
- **Game rules** (#18): master's two rules (central bank control, chaos mode) have nothing to switch on the rebuild. Dropped.
- **Corruption and readiness** (#17): master's versions are scripted-GUI systems; vanilla 1.15 has no equivalent, and a rebuild needs a design first.

## Tuning round 2 (2026-11-18, branch `fix/minor-tuning`)

The 1946-1960 shared run (e638a85ce) showed two structural faults, both fixed in mechanics:

- **Satellites stalled** at 20-55% control for fourteen years: occupier and ministries exactly balanced the opposition. The opposition drag now shrinks with control (`cwp_sov_opposition_drag` times the share of the state not yet held), and above 50% the party consolidates by +1 a month, so the bar tips one way or the other.
- **The USSR never built a bomb**: the AI looked for a nuclear power with `cold` relations, and US-Soviet relations start at -22 and warm up. Programmes now follow bloc rivalry (`cwp_nuc_faces_outside_nuclear_power`) and protection (`cwp_nuc_under_nuclear_umbrella`): a superpower starts at once, an unsheltered great power sometimes, a sheltered ally never. National pace is slower, and foreign help needs the overlord or a friendly nuclear bloc leader.
- **Italy built a bomb in every run** (2026-11-21, from the AI thread): Italy left the West bloc in March 1946 and then took the +20 weight for an unaligned great power facing a hostile nuclear power. That branch now also needs `NOT = { cwp_nuc_has_nuclear_protector = yes }`: no nuclear power on amicable terms, or bound to it by an alliance, a defensive pact or a guarantee of independence. Bloc leaders' branches are unchanged, so Britain and France can still want an independent deterrent. The treaty test runs from the nuclear power's side (`any_scope_treaty = { binds = root ... }`): the vanilla `has_treaty_*_with = { TARGET = prev }` macros paste `prev` inside `any_scope_treaty`, where it means root, so they matched any treaty with anyone (independent review, 2026-11-21). This alone won't stop Italy in current runs: in run c2e58ecc0 USA-Italy relations sit at -30 from 1946 to 1962, so the USA itself is the hostile nuclear power Italy builds against. That needs the relations cause fixed (AI or history threads).

## Each JE has its own shape (team feedback, 2026-11-18)

Not every JE is bar management. Current shapes:

| JE | Shape |
|---|---|
| Institutional Question | Vote bar against a pressure bar. Soviet-zone governments can rig the count or force an abdication instead |
| Japan's constitution | Race between Japanese reformers and the occupier's patience. Three drafts (cabinet, occupier, home-grown), each ending in a different amendment |
| French constituent assemblies | Up to three referendums; every rejected draft returns more balanced |
| Newfoundland | A convention, then a vote, then a second country (Canada) decides whether to accept |
| People's Democracy | Tug of war between control and resistance that tips once either side passes the middle |
| Ending the Occupation (Japan) | No bar: a checklist of the occupier's conditions, then a treaty request that can be refused |
| Royal Question (Belgium) | No bar: a checklist (Catholics in government, a year of regency, a won consultation with the poll shown in the status text, then a country that accepts it) |
| Nuclear programme | Two parallel tracks (fissile material, weapon design), helped by espionage or an ally, then the government's call to test |
| Spain's Law of Succession | A single decision |

## Relief in occupied Japan (Jack, 2026-11-28, branch `history/start-situation`)

`je_cwp_ending_the_occupation` (moved from the constitution JE, which can end before devastation clears): monthly, while any devastated state lacks the Emergency Relief decree (authority carried by the occupier; start-situation.md), Japan holds `cwp_jap_food_crisis` (legitimacy -5, Trade Unions political strength +10%; 45 days, renewed monthly, so it lapses if the JE goes away), removed when relief covers every devastated state (it runs out within 45 days after the JE ends); status line `_status_food_crisis` ("Food crisis; states without SCAP relief: N") ranks after "refused".

## AI fallback for mission-then-button JEs (2026-11-30)

Observer run batch-0aa7: Japan met every occupier demand by autumn 1946 but the AI never pressed "Promulgate", so the JE stalled to 1960. General rule now: where a JE's final step is a scripted button, the JE's monthly pulse calls `cwp_ai_mission_wait` (`common/scripted_effects/cwp_ai_mission_fallback.txt`) with a ready trigger mirroring the button (`common/scripted_triggers/cwp_ai_mission_ready_triggers.txt`). Once an AI country has met the conditions for the patience period (90 to 365 days), the JE runs the button's effect itself. Players are unaffected. Covered: Japan's promulgation and treaty request, Newfoundland's London delegation and Convention report, Belgium's consultation, the nuclear test site and test. The many `je_cwp_japan_postwar_constitution` records in a save are not re-instancing: the save keeps an inactive record for every country the JE could apply to.

## General occupation exit (2026-12-10, branch feat/occupation-exit)

Built from `docs/agents/proposals/occupation-exit.md` with Jack's eight recommendations. `je_cwp_ending_the_occupation` now opens for every military occupation that no other content owns (`cwp_occ_handled_elsewhere`: the German question, Austria's State Treaty, the Korea JE while active, decolonization's colonies, the Eritrean question). Requests: a peace treaty (non-communist occupier), a Treaty of Friendship, Cooperation and Mutual Assistance (communist occupier and state, not while being sovietized), and a State Treaty after a neutrality pledge (any occupier). The occupier answers in `cwp_occ.1`: peace treaty with a security treaty (military access plus a defensive pact, created a day later in `cwp_occ.2`), full sovereignty, state treaty, friendship (sovereignty and alliance), union of a 1946 fragment with its parent (Fezzan with Libya), or not yet (liberty desire grows with each refusal). The occupier can also offer first (`cwp_occ_offer_settlement_decision`). All occupation pacts now have `will_break = { always = no }`; Eritrea's 1948 date became two years of occupation. Untested in game beyond a launch test (sprint mode, 10 Dec): check the treaty's military-access direction, `create_treaty` a day after independence, and that Fezzan, a Korea on feat/korea-template and Japan all leave by about 1950-53.

**Leaving the Soviet sphere (2026-12-29, player report: Romania left in 1952 on a neutrality pledge alone).** Applies to a country that a communist occupier holds alone (`cwp_occ_meant_for_bloc`: every one except the four-power questions, `cwp_sov_is_four_power_question`). Untested in game.

- **Asking for a State Treaty** also needs a failed takeover (`cwp_occ_takeover_failed`): neither Organized Labor nor a communist-led group in government, and either control under 40 with the opposition at 40% clout (people's democracy entry running) or no communist or single-party state (entry over). The pledge, four years and neutral relations are still needed.
- **The occupier's answer** (`cwp_occ.1`, AI weights). Signs: 2, +2 at war, +2 short of influence, +3 cordial relations, +5 after de-Stalinization or under a reformer, +30 after renouncing intervention. Refuses for two years: 10, +10 with over 20% radicals. Steps in (option i, not while at war or after renouncing intervention): 10, +10 under a hardliner, -6 after de-Stalinization or under a reformer. So it signs about 1 request in 11 at the start and 1 in 3 after a thaw; before this change it was about 4 in 5.
- **Stepping in** voids the pledge. In `cwp_occ.4` the occupied government brings Organized Labor in (control +15, or the people's democracy entry opens again if it had ended) or refuses (intervention modifier for five years, radicals, relations -30).
- **The Treaty of Friendship** makes such a country a puppet instead of a sovereign ally, except the Korean halves (`cwp_occ_friendship_makes_satellite`). Otherwise enacting a council republic would be the next easy way out.
- **Unchanged:** Austria (own entry) and Western occupiers. The old +15 for a failed takeover is gone, because only the countries above could get it.
- **Launch must check:** the ultimatum event and its picture, Organized Labor joining the cabinet, the people's democracy entry opening again (by itself or added by script; each conclusion counts once more in the ending ledger), and how the State Treaty button's long tooltip fits.

**Sovietization, no grind buttons (2026-12-18).** Show trials and the appeal to the West are once per people's democracy journal entry (`cwp_sov_show_trials_done`, `cwp_sov_appeal_west_done` on the JE). Salami tactics slices each opposition interest group once: `cwp_sov_salami_target` has no duration and is the per-group flag (the picker and `cwp_sov_has_opposition_target` skip sliced groups); `cwp_sov_salami_clear` lifts the slices in every outcome. The next slice waits until the groups sliced so far are marginal, or two years from the last slice (`cwp_sov_salami_pending`, 2026-12-21), so a group that keeps its clout cannot lock the button for good. Land Reform puts its own `cwp_sov_land_reform_landowners` on the Landowners and does not count as a slice, so the Landowners can still be sliced afterwards.

**Referendum campaigns and abdication popups (2026-12-21).** The campaign buttons (Institutional Question, France, Belgium, Newfoundland) work out `scope:cwp_press_n` before they move the press counter, so the tooltip shows what the press does. *Force Abdication*, *Promulgate* and Belgium's abdication button hide while their popup waits (`cwp_iq_abdication_pending_var`, `cwp_jap_promulgating_var`, `cwp_rq_abdication_pending_var`).
