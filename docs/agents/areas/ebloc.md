# Communist states and their blocs (the Eastern Bloc thread), 1946-1991

Started as nominal Soviet and Eastern Bloc content (Jack, 2 Dec 2026: "some nominal content in there through the Cold War"; testing waived to a startup check). Branch `feat/ebloc-content`. Prefix `cwp_ebloc_`, event namespace `cwp_ebloc`.

**Jack's rule (2 Dec 2026, 3:31 PM ET):** "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." A review of the first version found 29 general and 17 scripted items. That version had the USSR, Hungary, Poland, Yugoslavia and Afghanistan by tag, date gates, and a scripted release of 14 republics. Every scripted item was cut or generalized. A second fresh review of the result found 0 scripted items, and the two borderline items it flagged were fixed. Nothing here checks a tag, a date or a named person. Historical names appear only where dynamic loc fits any country in the situation.

## Files

| File | What |
|---|---|
| `common/journal_entries/cwp_ebloc.txt` | five journal entries (group `je_group_cwp_cold_war`) |
| `common/scripted_buttons/cwp_ebloc_buttons.txt` | five buttons |
| `events/cwp_ebloc_events.txt` | 17 events, each with two or three options |
| `common/decisions/cwp_ebloc_decisions.txt` | three decisions |
| `common/customizable_localization/cwp_eur_south_custom_loc.txt` | Europe's file: our two `text` entries in its transition selectors (coordinated shared edit) |
| `common/on_actions/cwp_ebloc_on_actions.txt` | yearly: leader and growth tracking for communist states, template flavor switches |
| `common/static_modifiers/cwp_ebloc_modifiers.txt` | modifiers; costs follow the JE costs rule |
| `common/scripted_triggers/cwp_ebloc_triggers.txt`, `common/scripted_effects/cwp_ebloc_effects.txt` | helpers |
| `localization/english/cwp/cold_war/cwp_ebloc_l_english.yml` | all text, including the template flavor keys |

## Journal entries (general templates this thread owns)

| JE | Who gets it | Opens when | Ends when |
|---|---|---|---|
| `je_cwp_ebloc_succession` | any communist state | a leader who held office five years or more has gone (yearly tracking), or the ruler is 72 or older | One of three endings: denunciation of the cult (the button, plus a repressive law gone or the Thaw allowed, with the intelligentsia content); collective leadership (two years, no IG above 35% clout, legitimacy 50); or a hardline restoration. The first two modifiers (`cwp_ebloc_destalinized`, `cwp_ebloc_collective_rule`, 10 years) give +15% enactment success for `law_single_party_state` and +300 AI enact weight (in the law's `ai_enact_weight_modifier`), so personal rule (`gov_soviet_dictatorship`) usually gives way to party rule after a party-led succession, but nothing forces it (Jack, 19 Dec 2026, outcome odds). It lapses ten years after the transfer of power and can return after 15 years. Opened by age with the ruler still in office five years later, it lapses without a cooldown, and that ruler cannot reopen it by age |
| `je_cwp_ebloc_bloc_crisis` | any communist subject of a communist overlord | radicals reach 15% and an opposition movement 20%. The movement threshold drops to 15% after the overlord denounced the cult, or after a Helsinki Final Act | it is no longer a subject (the game's independence mechanics); the overlord's troops crush it; order is restored after holding the line; the overlord accepts its reforms; or goulash communism |
| `je_cwp_ebloc_labour_unrest` | any communist state | radicals 10%, unions 10% clout, an opposition movement 15% | an accord with a registered free union; the strikes end without concessions; the overlord crushes it; or it is no longer a subject |
| `je_cwp_ebloc_stagnation` | any communist command economy | for three years running, living standards have not risen or have risen less than the western camp leader's, with peasants under 40% of the people (yearly tracking) | living standards rise by 1.5 (native bar on `average_sol`), or fall below the start for two years with debt or low legitimacy |
| `je_cwp_ebloc_perestroika` | any communist state | history and pressure (see "When the reform course opens") | renewal (laws on speech, religion, ownership and universal suffrage, with legitimacy 50), or a hardline coup that the worldwide coup system decides (see below); closes quietly when the state is no longer communist, unless renewal holds that tick or a coup is under way |

General triggers:
- `cwp_ebloc_is_satellite`: a communist subject of a communist overlord.
- `cwp_ebloc_is_communist_overlord`
- `cwp_ebloc_reform_ideology` (character)
- `cwp_ebloc_reformer_ruler`
- `cwp_ebloc_reform_led_government`
- `cwp_ebloc_hardline_ruler`
- `cwp_ebloc_intervention_prevails`

## When the reform course opens

A 1946-1991 observer run (AAR b66e35e3d) never reached `je_cwp_ebloc_perestroika`: the 15-year succession cooldown it read as history expired before a reformer appeared, military rulers never qualify, strict non-rising living standards rarely happen in a growing economy, and a succession opened by an old ruler could not lapse while he lived, blocking stagnation and the reform course. One rule now:

- **History** (none can hold at game start, each needs a journal entry to have run): a succession in which a new leadership took over (permanent `cwp_ebloc_succession_settled_var`, set by `cwp_ebloc_end_succession`; the timed cooldown stays for the succession's own re-opening), or stagnation ended in decay or reform.
- **Pressure**, any of: a reformer ruler (`cwp_ebloc_reformer_ruler`); a powerful governing IG led by a reform-ideology leader (`cwp_ebloc_reform_led_government`); a sustained decline against the western camp leader (`cwp_cw_west_leader`) on three five-year reviews in a row, so the 1946 baseline cannot set it before about 1961 (`cwp_ebloc_fell_behind_var`); stagnation ended in decay; a ruler under 60 after an economic reform.
- **Falling behind** (`cwp_ebloc_on_actions.txt`): every five years a communist state compares its GDP per capita as a share of the western leader's (`country_gdp_per_capita`) and its living-standards gap with the last review. A review counts as a decline only if the share (while behind) fell by 5% or more of its value, or the gap widened by 1 or more; three declining reviews in a row (`cwp_ebloc_behind_checks`) set the marker for six years, and any review without a decline clears both.
- **Change of western leader:** the stored rival snapshot (`cwp_ebloc_rival_country`), its yearly rise, the review baselines, the decline count and the fell-behind marker are reset, so nothing compares two different countries.
- **Relative stagnation:** a year counts toward stagnation when living standards did not rise or rose less than the western leader's that year (with no western leader: strict non-increase), and peasants are under 40% of the people (23 Dec 2026, untested in game). Without the peasant line the entry opened in 1949-53 in eight observer runs of nine; replayed on the same runs with it, in 1968-84 in eight of nine.
- **Succession by age:** lapses after five years if the old ruler is still in office, with no cooldown and no settled marker; the ruler gets `cwp_ebloc_succession_outlasted_var` so age cannot reopen it, while his departure still opens it through the leader tracking.

## How an overlord answers a subject's crisis

A subject in crisis asks its overlord to decide when any of these happens:
- it takes the reform course;
- it declares neutrality;
- it holds the line but still faces a 35% opposition;
- in labour unrest, it faces a 35% opposition.

The subject then joins a queue on its overlord (`cwp_ebloc_crisis_targets`) and sends `cwp_ebloc.11`. The overlord can intervene, negotiate or tolerate. Intervening is hidden once the overlord has renounced intervention.

- **Intervention prevails** if the overlord's legitimacy is 30 or more, it is not at war, and its Armed Forces approve. Otherwise the subject's liberty desire rises by 50.
- **Tolerating** adds 40 liberty desire to a neutral subject, 20 to any other.
- **Independence** comes from the game's subject mechanics, never from script.

The overlord's own state (denunciation, hardline restoration, doctrine of limited sovereignty, renunciation of intervention) is a country variable on the overlord, not a global.

## Interest groups (Jack, 2 Dec 2026)

The Bureaucratic Apparatus (`ig_bureaucrats`) is the nomenklatura and the party-state bureaucracy.
- **It gains from** backing the apparatus in a succession, a hardline restoration, normalization, plan coordination and a successful putsch.
- **It loses from** the denunciation of the cult, enterprise reform, promoting younger cadres and a defeated putsch.
- **Its displeasure or clout** can carry a putsch alongside the army.

Educated Professionals (`ig_intelligentsia`) appear only as pressure from below.

`ig_bureaucrats` is a mod IG with no `interest_group_ig_bureaucrats_approval_add` type, so its approval moves through IG-scoped modifiers (`cwp_ebloc_apparatus_pleased/_angered`).

## Shared templates (hooks, not our own mechanics)

- **Asia's `cwp_tmpl_` templates** (`docs/agents/areas/cold-war-templates.md` on `feat/asia-generalize`): communist states with a capital in Europe get `cwp_tmpl_<cs|na|sr|er>_flavor_ebloc` (communist schism, non-aligned leader, secessionist region, emergency rule), set yearly and removed if the state stops being communist. Loc: `cwp_ebloc_tmpl_<code>_<title|reason|open_t|open_d>`. These replace our own Tito-Stalin split, non-aligned conference, republic release and martial law; `je_cwp_ebloc_labour_unrest` is the lead-in to emergency rule. The schism template does its own relations drop.
- **Europe's transition to democracy** (`je_cwp_eur_transition`, opens for any post-communist state; `docs/agents/areas/western-europe.md`, "Hook"): a formerly communist state with a European capital or bloc history (`cwp_ebloc_was_bloc_var`) whose regime has fallen gets `cwp_tr_flavor_ebloc`. Our entries in Europe's selectors read it; loc `cwp_ebloc_tr_title`, `cwp_ebloc_tr_reason`. This branch sits on top of `feat/western-europe` and must land after it.
- **USA/Africa's proxy war** (`je_cwp_afr_proxy_war` on `feat/content-usa-afr`; contract in `docs/agents/areas/usa-africa.md`, "Proxy war: shared entry and flavor contract"): a government at war with its own rebels while a camp intervenes. It replaces our client-war entry. Communist states with a European capital get `cwp_proxy_war_flavor_ebloc` in the same yearly block; loc `cwp_ebloc_proxy_war_title`/`_reason` (the open event uses their generic fallback). Their selector (`cwp_proxy_flavor.txt`) is theirs; we do not edit it.
- **Worldwide coup system** (`docs/agents/areas/coups.md`, flavor contract v2): communist states with a European capital get `cwp_coup_flavor_ebloc` in the same yearly block, and our block in `cwp_coup_flavor.txt` reads it; loc `cwp_ebloc_coup_` plus `_1/_2/_4/_5` `_t/_d`. Communist states are excluded from domestic and sponsored plots by the coup system's own rule, so the text shows only for plots started directly, such as the reform-course coup below, and then only `_2`, `_4` and `_5` (`ip4_coup.1` re-checks the plot gate, so `_1` never shows for a communist state; the contract still requires the key). **Reform-course coup:** in a party-state (`cwp_ebloc_is_party_state`: one-party state or council republic) at peace, when the government's legitimacy is under 40, the army or the apparatus disapproves (approval -5 or lower) and speech or assembly has been freed (an election law alone does not count), `je_cwp_ebloc_perestroika` starts a plot on a 6% monthly roll through `create_coup_from_character`, led by the strongest officer who meets the coup system's own `cwp_coup_is_plotter_candidate`. If none qualifies, nothing happens. The coup system's bar and roll decide the result. Our hooks on `cwp_coup_on_succeeded` / `cwp_coup_on_failed` record it for the entry. They accept any coup while the plot marker `cwp_ebloc_putsch_var` is set, which in practice is ours. A plot that ends without a coup (abandoned or aborted, no hook) clears the marker on the entry's next monthly pulse. This replaces event .62, which decided the putsch by a clout check. Universal suffrage shares a law group with the single-party state, so the putsch window runs from glasnost (speech or assembly freed) until elections are enacted. The party-state test also gates the entry itself: before 10 Dec 2026 a communist ruler in a multi-party democracy opened it, and the putsch fired at once in Iceland, West Germany and Malawi in the 1991 AAR run (11 of 36 matched coups).

## Cut in the generalization pass

- the union crisis (`je_cwp_ebloc_union_crisis`, `cwp_ebloc.70`, the modifiers `cwp_ebloc_union_crisis`, `_union_treaty`, `_force_in_the_republics`, `_union_preserved`, the trigger `cwp_ebloc_separatist_movement` and their text), deleted on 12 December 2026 by the fragmentation branch with Jack's fold-in: it never fired (it needed a 20% minority movement, which only non-primary cultures form). The imperial collapse entry `je_cwp_frag_nations` (`docs/agents/areas/fragmentation.md`, "Two entries") covers multinational states, communist or not; it reads perestroika, `cwp_ebloc_putsch_failed_var`, `cwp_ebloc_stagnation_decay_var` and the ruler triggers, and listens on the coup hooks. Perestroika is unchanged;
- the Yugoslavia entry and its three events;
- the client-war entry, its decision, buttons and events .50/.51 (folded into the proxy-war template);
- the non-aligned conference and martial-law buttons (templates `na` and `er` instead);
- the Round Table event;
- the release of 14 named republics;
- the Virgin Lands decision;
- the Hungary and Czechoslovakia event variants;
- every `make_independent`;
- every tag, date and named-character gate;
- the stagnation malus that made stagnation self-fulfilling.

## Open

- Untested beyond the startup check (Jack waived testing). Thresholds are first guesses.
- An intervention is an event choice plus a condition check, not a war.
- The `cwp_tmpl_` flavor only shows once `feat/asia-generalize` lands, the proxy-war flavor once `feat/content-usa-afr` does. Europe's transition text and `cwp_eur_helsinki` come from `feat/western-europe`, which this branch is built on.

## AI exit gate

`cwp_ai_plan_holds` (AI only, `fix/ai-command-economy-exit`, ai.md item 23) keeps a planned communist party-state in the command economy until a path opens. It reads `je_cwp_ebloc_perestroika`, `cwp_ebloc_reform_led_government`, `cwp_ebloc_fell_behind_var`, `je_cwp_ebloc_stagnation`, `cwp_ebloc_stagnation_months_value`, `cwp_ebloc_stagnation_decay`, `cwp_ebloc_opposition_movement`, `cwp_cw_is_communist_state` (overlord) and `cwp_tmpl_cs_independent_line`; it writes `cwp_ai_plan_*` variables, one modifier (`cwp_ai_plan_reform_course`, no effect) and posts notifications.

Since 11 Dec a reform agent (a reform-current ruler, or `je_cwp_ebloc_perestroika` carried by a ruler not committed to the plan or by a powerful governing IG led by a reformer) opens the exit on its own at half weight, and the exit posts world-wide notices (ai.md item 23). Stagnation alone does not open it, and the fell-behind marker counts as stagnation, not as an agent: a reform course opened only by the decline under a committed ruler keeps the plan. The renewal outcome's ownership law is left to the AI, so the gate is what lets a carried course reach it; a council republic stays a party-state under universal suffrage (only `law_single_party_state` gives way to suffrage), so for the USSR the gate still applies after elections.

**No grind buttons (2026-12-18).** *Accelerate Growth* is a standing stance (`cwp_stance_ebloc_acceleration`, cost_m): the +5% throughput holds with no duration, the price renews from the perestroika JE's pulse, it lapses when the economic law no longer fits or in default, and every outcome ends it. *Reform the Enterprises* is once per stagnation entry (`cwp_ebloc_kosygin_done` on the JE); the 60-month cooldown is gone. Outcomes end the acceleration stance only if it was adopted, so no lockout is set otherwise.
