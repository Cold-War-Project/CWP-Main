# Journal entry design patterns: not everything is a bar

Written 2026-11-18 after feedback from Jack's team: CWP journal entries had become the same game every time (one or two scripted bars, a row of buttons that push them, an outcome at 100). Bars are good when they model a continuous quantity, but most content should use other mechanics, and **each JE should have a twist of its own**. Everything stays diegetic: the player acts through the simulation (laws, buildings, wars, characters, IGs), not only through buttons. The no-forced-outcomes rule ([AGENTS.md](../../AGENTS.md)) still applies to every pattern below.

## Where we are

| | Vanilla 1.15.1 | CWP (CWP2, 2026-11-18) |
|---|---|---|
| Journal entries | 445 | 30 (excluding the 21 objective JEs) |
| With scripted progress bars | 53 (12%) | 25 (83%) |
| With no bar of any kind | 327 (73%) | 5 |
| Bars moved only by buttons | rare | 3 (the UN proposals, where the bar is a vote tally, which is fine) |

Counted with a script over `common/journal_entries` (scripted_progress_bar and `progressbar = yes`).

## The patterns, and where vanilla does them best

Paths are under the Victoria 3 install's `game/` folder.

| # | Pattern | What the player does | Good for | Vanilla exemplar |
|---|---|---|---|---|
| 1 | **Condition checklist** | Meet a visible list of conditions (laws, buildings, ranks, relations, IG states). Each condition is a `custom_tooltip`, so the JE panel shows ticks | Reforms, state-building, "become X" goals | `common/journal_entries/07_zaibatsu.txt` (je_zaibatsu), `04_india_railway.txt`, `06_iberia.txt` |
| 2 | **Competing checklists** | Two or three outcomes, each its own list; whichever list completes first wins | Political struggles with several endings | `common/journal_entries/05_danubian_federation.txt` (je_danubian_federation_observer), `08_russification.txt` |
| 3 | **Mission, then a button** | Fulfil the conditions, then press a button whose `possible` is the checklist. The player chooses the moment | Treaties, declarations, ceremonies | the reform pool in `common/journal_entries/08_tsarpoints.txt` (je_tp_pool_*) with `common/scripted_buttons/08_tsarpoints_buttons.txt` |
| 4 | **Pick a path, get a sub-JE** | A master JE offers branches; choosing one adds a follow-up JE with its own goals | Programmes with several strategies | `common/journal_entries/06_economic_regeneration.txt` (master plus six branches), `06_portugal_politics.txt` |
| 5 | **Build it** | Construct a specific building or reach a level in a state | Monuments, infrastructure, industry | `common/journal_entries/06_iberian_twilight_monuments.txt`, `05_national_awakening_monument.txt` |
| 6 | **Target-scoped** | The JE is about one state, country, building or IG saved as `scope:target` | Per-region or per-actor content from one template | `common/journal_entries/00_player_objectives_economic_dominance.txt` (target building), `00_ig_agendas.txt` |
| 7 | **Character-bound** | The JE lives and dies with a character: a favourite, a demagogue, a leader in exile | Personal politics | the favourites in `common/journal_entries/08_tsarpoints.txt` (je_tp_fav_*) |
| 8 | **Territory and the map** | Own, control or occupy specific states; `map_color` shows them | Wars, partitions, unifications | `common/journal_entries/09_forest_of_bayonets.txt`, `06_spanish_africa.txt` |
| 9 | **Pressure with a cost** | While the JE is open, `modifiers_while_active` drains something; the player works to close it | Crises | `common/journal_entries/07_tenpo_crisis.txt` |
| 10 | **Race between countries** | A contextless JE; the first involved country to meet its list wins | Rivalries, scrambles | `common/journal_entries/01_ryukyu_rivalry.txt`, `00_player_objectives_great_game.txt` |
| 11 | **Native progress bar on a real quantity** | `current_value` reads a game value (GDP, literacy, an army's size); no scripted bar | Growth targets | the objective JEs, `common/journal_entries/00_belle_epoque.txt` |
| 12 | **Scripted bars** | Bars with explained monthly drift, pushed by buttons and events | Continuous, invisible quantities: morale, legitimacy of a regime, a balance of forces | `common/scripted_progress_bars/00_ip5_bolshevik_bars.txt`, `00_ep2_ryukyu_rivalry_progress_bars.txt` |

**Long conflicts with several steady states** (Korea, Taiwan, Vietnam) are chapter graphs: one entry whose chapters are states, exits by conditions held over months, endings as the only outcomes. Contract: [areas/situations.md](areas/situations.md).

## When a bar is excessive

A scripted bar earns its place only if it models something **continuous that the game has no number for**. Replace it when:

1. **It is a proxy for a game value.** If the bar's monthly drivers are GDP, war support, a movement's support, IG clout, liberty desire or relations, read that value directly as a condition or as `current_value`. The player then acts on the real thing.
2. **It just sums a checklist.** If every driver is "law X: +1", "building Y: +1", "occupier present: +2", the bar hides a checklist. Show the list (pattern 1 or 3).
3. **It is a button currency.** If only buttons move it, the buttons are the game, so make them missions with real conditions (pattern 3).
4. **It repeats a neighbour.** Several JEs with the same bar shape (a vote bar plus a pressure bar; self-rule plus metropole will) feel like one game. Give each a different pattern.

One bar per JE is a sensible ceiling unless the content is a genuine tug-of-war (pattern 12 with two sides).

## Checklist for a new JE

- Which pattern is it, and which vanilla JE is it modelled on? Write both in the area doc.
- What does the player do **in the simulation** (pass a law, build, fight, appoint, court an IG), not only in the JE panel?
- Is it different from the last three CWP JEs? If it uses a bar, why can't a game value or a checklist do the job?
- What does it cost to ignore it? A problem left alone must cost something through a game system ([areas/je-neglect.md](areas/je-neglect.md)); a tracker or a voluntary opportunity need not.
- Are its outcomes conditions the player can see (`custom_tooltip`), and does no outcome follow from the calendar?
- Guard every `je:<key>` in an event option with `has_journal_entry`: an AI can resolve an event after the JE has concluded.

## Costs, benefits and stages

Jack, 2026-11-28; loosened 2026-12-19. **These are guidelines, not hard rules.** A button usually pays a price, buys something the player wants, and says in one line what it does to the JE, but a free button, a reward button or an unusual cost can be right for a particular entry. Costs can be extremely varied: the tables below say how a cost should apply *when that kind of cost is used*, not that every button must carry one. Plan and per-button mapping: project files `notes/je-costs/plan.md`.

**When an act has a price, it is what the act really uses up.**

| The act uses up | Price |
|---|---|
| Diplomatic standing: mediation, pressure on another state, recognition, treaties, sponsoring a resolution | Influence, as `country_influence_mult` -5% or -10%. **Influence is never the price of anything else** |
| Domestic administration: elections, constitutions, land and currency reform, purges, loyalty boards, rationing | Bureaucracy, `country_bureaucracy_mult` -5% or -10% |
| The executive's political capital: campaigns, decrees, emergency rule | Authority, `country_authority_mult` -5% or -10% |
| Money: troops, cash aid, subsidies, development, buyouts | A timed weekly expense (below) |
| Arms and materiel handed over | Donor `country_military_goods_cost_mult` +10%, plus the 2% expense. Script cannot move goods without a receiving market |
| A decision whose real cost was political | Prestige, legitimacy or IG approval |

**When the price is money, make it a timed weekly expense rather than a one-time treasury hit.** Use its own modifier holding only `country_expenses_add = 1`, applied with `months = N multiplier = cwp_cost_xs|s|m|l` (`common/script_values/cwp_cost_values.txt`). The tiers are 0.5%, 2%, 5% and 10% of realized weekly revenue (`cwp_revenue_week`: recurring government income, without the temporary investment-pool transfer), rounded to two significant figures. Size by the real act's share of the budget: 0.5% for what no real budget noticed (covert funds, state sport, advisers, one client's aid), since a great power carries many at once and each 2% of Soviet income is 1% of its GDP (real shares with sources: `areas/economy-overhaul-builders.md`, C); 10% is for what really dominated a budget (the Marshall Plan as a whole, fuel subsidies, an energy programme); a colonial war is 5%, since several can run at once. The cost lasts as long as the benefit. `multiplier` scales every line of a modifier, so a cost modifier holds nothing else. A named script value is evaluated where it is used: apply the cost inside the paying country's scope. Prefer this to `money_amount_multiplier_*`, `gdp` or `add_treasury`; another form of cost is fine where the act calls for it. An AI country that already carries programs pays less for the next one (`cwp_cost_ai_room`); a player pays the full share. So `cwp_cost_*` is only for a price the reader pays for its own program: money received or saved, penalties, thresholds, and sums that two countries agree on or a text states use `cwp_sum_s|m|l`, which never shrink.

**A benefit is best felt outside the JE.** Moving a bar is not a benefit; it is the JE line. The benefit lasts as long as the price: unit offense or defense for operations, turmoil or authority for policing, throughput or a lobby's approval for development, relations with the client for aid, legitimacy or an IG's approval for reform. A button that is itself an outcome needs none.

**One modifier** (Jack, 2026-12-23; in general, for events and effects as well as buttons). What one act does to the same country (or interest group, or state) for the same time is one modifier, named for the act: its price in authority, bureaucracy or influence and its benefit are lines of the same definition. Two modifiers are right only when they last different times, sit on different objects, or need different multipliers. A money cost is the usual case of the last: `multiplier` would scale the benefit too. `.claude/tools/check_modifiers.py` (run by `check_mod.py`, rule 8) warns about the rest; mark a deliberate exception `# cwp-mods-ok: <reason>`. When a scripted effect and its caller both add one, let the caller add it (`cwp_iq_result_modifiers`).

**One line each.** The engine draws the benefit from its modifier. The money price is one line: put the cost `add_modifier` in `hidden_effect` and add `custom_tooltip = cwp_cost_<xs|s|m|l>_<N>m_tt` (`cwp_save_...` for savings), which reads "Costs [amount] a week for [duration]" (keys in `cwp_event_choices_l_english.yml` for the durations in use; add one for a new duration). It reads the viewer's own value, so a cost charged to another country gets its own line. Add at most one `<button>_je_tt` line saying what it does to the JE. Four effect lines at most; flags, once-gates and event triggers go in `hidden_effect`. No numbers in `desc`.

**Conditions.** Every priced button has a game-state condition besides any once-gate: the act's real precondition (war, subject status, a law, an IG), or a minimum on the quantity it counters. No `possible = { always = yes }`.

**Stages are checkboxes.** Discrete milestones, such as recovery from devastation (`cwp_recovery_begun`: no state at 50% or more; `cwp_recovery_complete`: none at 10% or more; the trigger reads devastation on a 0-1 scale, `common/scripted_triggers/cwp_stage_triggers.txt`), are `autocomplete = yes` buttons with `selected = { has_variable = <stage var> }`, the done-check in `hidden_trigger`, `ai_chance = 100`, and a small reward. They come first in the JE's `scripted_button` list, which is the highlight (vanilla pattern: `08_tsarpoints_buttons.txt`). At most four per JE. Stages mirror existing conditions; they do not gate new things. Recovery stages appear only for a country that had a state at 50% or more while the JE ran: the JE's monthly pulse calls `cwp_note_war_damage` (in a contextless JE, inside `scope:journal_entry = { every_scope_je_involved = { ... } }`).

**Free by rule:** votes, sign/decline and consents in the international organizations, withdrawals (they remove the running cost instead), war declarations, and buttons that only open an event or sub-JE carrying its own price.

## Grind buttons (a strong guideline)

Jack, 2026-12-18; a guideline rather than a hard rule since 2026-12-19, but **violate it only in very strong extenuating circumstances** (`check_mod.py` only warns, so the warning is the reviewer's cue, not permission): "Never repeatedly hit a button on a set cycle in order to maximize some arbitrary number. A journal-entry button either changes some kind of state, or it is a reward after accomplishing something in the game simulation. Optimal play should feel fun, not a chore." The test: if the best player would press it the day it comes off cooldown, it is a chore. Three shapes are allowed.

1. **A standing stance.** One toggle button (`selected = { has_variable = cwp_stance_<x> }`; pressing it again ends the stance). The benefit modifier holds with no duration. The money price is renewed monthly from the JE's pulse with `cwp_stance_renew_cost` (`common/scripted_effects/cwp_stance_effects.txt`: remove, then add for 2 months at today's revenue), shown as `cwp_cost_<s|m|l>_standing_tt` ("a week while in force"). A capacity price (authority, bureaucracy, influence) is a line of the benefit modifier; `cwp_stance_close` then takes that modifier as its `COST`. The stance ends when the player switches it off, when its occurrence ends (the war, the crisis, the JE) or when the country defaults; then `cwp_stance_close` sets a 12-month lockout. One-off effects of adopting it (relations, infamy, a milestone flag) fire only on the first adoption (`cwp_stance_<x>_used`). The lapse condition is the occurrence, never a threshold on the number the stance moves, or the stance flaps and invites re-pressing. AI: the old weight to adopt; 0 to end it, plus 50 for a money stance at `scaled_debt > 0.75`.
2. **Once per occurrence.** A gate variable with no duration: on the JE scope (`scope:journal_entry = { set_variable = ... }`) for once per JE, which also makes per-plot and per-target template JEs once per occurrence; on the target for once per target; or a country variable cleared by the simulation event that ends a war or an outbreak. Never a timer.
3. **A reward.** `possible` is the checklist of things the simulation achieved, and the button fires once.

A button has no native `cooldown`, no `_cd` variable and no `NOT = { has_modifier = X }` gate on a modifier its own effect adds with a duration. A repeatable button never calls `add_progress`. A button that answers a recurring event, or targets a new object each press, says so with a `# cwp-grind-ok: <reason>` comment in its block. `.claude/tools/check_mod.py` (rule 7) warns about it, never fails the build; `.claude/tools/grind_baseline.txt` lists known offenders to silence. The sweep that introduced the rule: project files `je-grind-sweep/judged.md`.

## Buttons that duplicate the game's own actions (a strong guideline)

Jack, 2026-12-18; a guideline rather than a hard rule since 2026-12-19, but **violate it only in very strong extenuating circumstances**: "I don't want any buttons in journal entries which do the job of other buttons already in the game." A JE should not offer its own version of an action the player already has: enacting a law, declaring independence or asking for autonomy, a diplomatic play or war goal, joining a war, a treaty or pact (including this mod's diplomatic actions, such as `cwp_cw_economic_aid`, `cwp_coup_covert_backing`, `cwp_extend_recognition`), recognition, a peace. The JE incorporates the built-in action instead, the way vanilla's Reconstruction and tsarpoints entries read laws: it names the action as a goal, may make it easier while its conditions hold (an enactment modifier, a play made selectable in the lens with the JE's conditions), and detects it (a monthly pulse, an outcome trigger, an on_action) to apply its reward once. If the AI would not take the action on its own, raise the AI weight in the built-in object under the JE's conditions (`cwp_je_ai_wants_law` for laws, the pact's or play's AI scores), never a button. A button stays only for an act the game has no action for. The sweep that applied this: project files `je-grind-sweep/dup-inventory.md`. **Law levers (Jack, 18 Dec 2026):** the lever a JE uses on a law is enactment speed (`add_enactment_modifier` with a `country_law_enactment_success_add` of 0.20 or less, vanilla's largest step), applied while the country `is_enacting_law` and the JE's conditions hold, once per enactment: a variable set with the modifier and cleared when `is_enacting_law` is false again, so a retried vote gets it again. Costs that are no enactment lever (bureaucracy, authority, legitimacy, IG concessions) are dropped, or paid once per JE when the law is in force (`has_law_or_variant`), never when the vote starts. The JE text names the law and says the entry speeds the vote. State and Revolution (`REPLACE:je_state_and_revolution` in `zz_vanilla_journal_entries.txt`): `cwp_sr_command_economy` (+0.15, `common/static_modifiers/cwp_je_law_lever_modifiers.txt`) while the command economy is enacted, `cwp_sr_command_economy_lever` as the per-enactment variable, a status line in `localization/english/cwp/journal_entries/cwp_je_law_levers_l_english.yml`; the vanilla loc of the plan button's description may still promise to enact the command economy (check on Forge).

## What each panel element is for

Every element of the journal entry panel serves the purpose it has in vanilla and no other (Jack, 2026-11-23): see [je-gui-purposes.md](je-gui-purposes.md). In particular, a scripted bar is never a currency that buttons spend, `flags = { historical }` only marks the real branch of a JE with several endings, and gold/blue outcome colors mean good/bad for the owner.

## Names and status text

Use terms from the academic, historical and strategic literature; do not invent them (Jack, 2026-11-18). Journal entry titles, bar names, status lines, event titles, modifier names and buttons should use the phrase historians, political scientists or strategists actually use (Wikipedia-level sources are fine: "containment", "salami tactics", "positive neutralism", "decolonization", "chilling effect"), or a real period slogan or quotation. Avoid invented, AI-sounding phrases such as "Containment holds", "The Line Holds", "The Tide Rises" or "China at the Crossroads". When no established term exists, describe the situation plainly. Status lines describe the state of affairs ("A ceasefire is in force", "Decolonization is accelerating"); they do not editorialize ("An uneasy truce holds", "The colonial order is collapsing"). A sweep on 2026-11-18 replaced 67 such labels across the CWP loc.

## Recommended twists for the current CWP journal entries

Owners: decolonization, Germany, Korea, China, minor content (constitutional transitions, sovietization, Newfoundland, nuclear), intl-orgs. These are suggestions for the owning threads, not changes made here.

| JE | Now | Bar excessive? | Suggested twist (pattern) |
|---|---|---|---|
| `je_cwp_winds_of_change` | 1 bar, 8 buttons | Partly: driven by real events (independences, wars) | Keep as the one global bar, but show the count of new nations as a native `current_value` (11) so the tide is a visible tally |
| `je_cwp_india_transfer_of_power` | 2 bars | Self-rule bar duplicates liberty desire | Read liberty desire directly; make partition **territorial** (8): each contested province state is a choice saved as `scope:target`, coloured on the map |
| `je_cwp_indonesian_revolution` | 1 bar | Yes, mostly diplomacy flags | **Mission, then a button** (3): win UN referral, US pressure on the Netherlands and a ceasefire, then the Round Table follows when the war ends in a peace |
| `je_cwp_indochina_war` | 1 bar (13 drivers) | Yes, it is a war | **Territory** (8): outcomes from occupied states (Tonkin, the delta, Dien Bien Phu's state) and war support, no bar |
| `je_cwp_algerian_question` | 2 bars | Keep one (insurgency) | **Character-bound** (7): the settlers' and generals' revolt as an Armed Forces IG turning radical; a strongman character who can end it either way |
| `je_cwp_gold_coast` | 1 bar | Yes | **Condition checklist** (1): a new constitution, elections won by the nationalist party, the leader released from prison; then request independence (3) |
| `je_cwp_kenya` | 2 bars | Settler bar can go | **Character-bound** (7): the detained leader; the emergency ends when he is released or dies in detention |
| `je_cwp_belgian_congo` | 1 bar | Yes | **Pressure with a cost** (9): a short, accelerating crisis; after independence a **target-scoped** secession sub-JE for the mineral-rich state (6) |
| `je_cwp_portuguese_africa` | 2 bars | Exhaustion bar duplicates war support | Read war support and Armed Forces IG approval in Portugal; the end comes from a coup in Lisbon (2: competing checklists, coup vs. withdrawal) |
| `je_cwp_german_question` | 3 bars, 13 buttons | The unity bar is a checklist | Keep the two zone bars (a true tug-of-war); turn unity into **competing checklists** (2): neutral unity vs. Basic Law |
| `je_cwp_two_germanies` | 1 bar, 3 chapters | Built: chapters inside one entry ([areas/germany.md](areas/germany.md)) | The legitimacy of the GDR; a path choice (4), Hallstein or Ostpolitik; Die Wende as a chapter with four consents (3). A failed rising returns to the cold chapter |
| `je_cwp_austrian_state_treaty` | 1 bar | Yes, four consents plus neutrality | Same as Die Wende: four consents and a neutrality law, then sign (3) |
| `je_cwp_saar` | none | — | Already distinct (referendum); keep |
| `je_cwp_divided_peninsula` | 2 bars, 19 buttons | Commission bar reads relations | Read USA-USSR relations directly as conditions; trim buttons; keep the balance bar as the one tug-of-war |
| `je_cwp_chinese_civil_war` | 1 bar, 14 buttons | Partly, it is a war | **Territory** (8): Manchuria, the Yangtze and the capital as the decisive states; fewer buttons |
| `je_cwp_institutional_question` | 2 bars | Pressure bar is a checklist | **Mission, then a button** (3): the government calls the referendum when its conditions are met; keep the vote bar only |
| `je_cwp_japan_postwar_constitution` | 2 bars | Yes | **Condition checklist** (1): the occupier's required articles as amendments; promulgate when they are all in (3) |
| `je_cwp_fra_constituent_assembly` | 2 bars | Same shape as Italy and Newfoundland | **Two rounds** (2): a first draft that can be rejected, then a second assembly with different conditions |
| `je_cwp_newfoundland_future` | 2 bars | Same shape as Italy | **Three options and a runoff** (2): Commission, Responsible Government, Confederation; the weakest drops out |
| `je_cwp_peoples_democracy` | 2 bars | Keep control; resistance is fine | Add a **target-scoped** salami step (6): each opposition IG is a target to marginalise in turn |
| `je_cwp_nuclear_programme` | 2 bars | Yes: reactors, uranium and scientists are game things | **Build it, then a button** (5, 3): a reactor, a uranium supply and a test site state, then "Test the device" |
| `je_cwp_ending_the_occupation` | 1 bar, no buttons | Yes: it sums conditions | **Condition checklist** (1): constitution, stable government, an ally |
| `je_cwp_atomic_monopoly`, `je_interstate_highway_system`, the UN JEs | none or a vote tally | — | Already distinct; keep |
| `je_cwp_red_scare` (this thread) | was 2 bars | Purge bar was a button currency | Done: one fear bar; the purges are the four measures in force; witch hunt is a condition-list failure; early ending if the accusers are censured |
| `je_cwp_civil_nuclear_programme` (civil nuclear) | none | — | Competing checklists (2): indigenous development against technology transfer through a consent pact in the diplomacy panel; [areas/civil-nuclear.md](areas/civil-nuclear.md) |
| `je_cwp_space_program` (space race) | one | launch readiness | Build it (5), then a decision under uncertainty: launch at the odds shown or test on while a rival may go first; [areas/space.md](areas/space.md) |
| `je_cwp_energy_crisis` (this thread) | was 1 bar | Anger bar was a proxy for price | Done: no bar; condition-list outcomes, a mission (build clean power and refining, then declare independence), riots as a condition list |
