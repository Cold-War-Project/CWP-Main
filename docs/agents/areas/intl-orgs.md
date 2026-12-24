# International organizations

Jack's decision (2026-11-17): port master's international organizations (UN, NATO, Warsaw Pact, IMF; Arkady, 2023) as **journal entries** for now, and revisit a dedicated system later. The design follows the recommendation in `docs/agents/proposals/nato-warsaw-pact.md` (PR #786): one organization template, power blocs stay the US- and Soviet-led camps.

## The template

Every organization is a **contextless journal entry** whose involved countries are its members. The shared machinery is in:

| File | Holds |
|---|---|
| `common/scripted_effects/cwp_intl_org_effects.txt` | setup, join/leave, open/advance/close a proposal, cast and tally votes (state layout in the header) |
| `common/scripted_triggers/cwp_intl_org_triggers.txt` | membership, can vote, proposal can open / would pass / passed |
| `common/script_values/cwp_intl_org_values.txt` | per-organization vote weight `cwp_io_vote_weight_<org>`, Arkady's GDP plus prestige weight, "resolution in force" values |
| `common/scripted_progress_bars/cwp_intl_org_bars.txt` | two bars reused by every proposal JE: the support tally and the voting period (`cwp_io_vote_period_bar`, 0 to 6 months; replaced the native bar on 2026-12-12, je-gui-purposes.md 7h). Both are set on the JE's monthly pulse, so a reopened vote shows the last vote's values for up to a month |
| `common/journal_entry_groups/cwp_intl_org_groups.txt` | the "International Organizations" group |

An organization is data:

- **Members**: country variable `cwp_io_member_<org>`. Variables die with the country and a victorious revolution inherits them, so there is no list to clean up.
- **Voting rule**: `cwp_io_setup_org = { ORG THRESHOLD ROTATING_PRESIDENCY }` stores the share of yes votes (of yes plus no; abstentions don't count) needed to pass. Unanimity is `THRESHOLD = 100`. The weight of one vote is the script value `cwp_io_vote_weight_<org>` (1 for one state one vote, `cwp_io_economic_weight` for weighted organizations).
- **Veto**: country variable `cwp_io_veto_<org>`. Each proposal says whether a veto applies (`VETO = yes/no`), because the UN Security Council's veto covers admissions and Council decisions, not General Assembly resolutions.
- **Presidency**: `ROTATING_PRESIDENCY = 0 / 1` is stored now; the rotation itself comes with NATO, whose North Atlantic Council presidency rotated yearly.

A **proposal** is its own contextless JE, active only while its vote is open (`possible` reads `cwp_io_<prop>_open`, `can_deactivate = yes`). So several proposals run at once, votes are stored per proposal (`cwp_io_vote_<prop>` = `flag:yes/no/abstain`), and the tally is recomputed once a month in the JE's pulse, never from the UI. A proposal that fails is closed and gets a cooldown; a resolution that passes concludes its JE, and its effect is a `scaling_modifiers_while_active` on the organization JE, so it follows membership.

**AI** (except in the Security Council, un-security-council.md, where script casts its votes) acts only through scripted buttons (`ai_chance`): tabling proposals, voting, applying (a decision). There are no hidden AI voting events. Weights read laws, relations, war and power blocs, never tags.

**UI**: the vanilla JE panel, and one window over every organization (next section). No vanilla GUI file is overwritten (crash-fix rule R9).

## The organizations window (23 December 2026, untested in game)

A round button under the left-hand icons, with the number of votes we can still cast, opens a window with a tab for the UN, NATO, the Warsaw Pact, the IMF, the Americas and Europe. Each organization's journal entry has an "Open the organizations window" button too.

| File | Holds |
|---|---|
| `gui/scripted_widgets/cwp_scripted_widgets.txt` | tells the game to create the two widgets at startup |
| `gui/cwp_intl_orgs_window.gui` | the window, the round button, and the pieces an entry is drawn from |
| `gui/cwp_intl_orgs_je_widgets.gui` | the button inside the journal entries (JE field `widget`) |

- **It draws the journal entries** of `je_group_cwp_international_organizations`: name, status, bars and scripted buttons. Votes cast there run the same script as in the journal, for the player, the AI and multiplayer.
- **Who voted how** comes from four global variable lists per proposal, `cwp_io_<prop>_list_yes/_no/_abstain/_pending`. `cwp_io_cast_vote` updates them, `cwp_io_tally_votes` rebuilds them monthly, opening and closing clears them. They are for display only. A save from before them fills in at the next monthly tally.
- **Interface variables** `cwp_io_window` and `cwp_io_tab` (GetVariableSystem) hold the open state and the tab. They are local and not saved.
- **European Communities** votes are cast in an event, so that page has no vote buttons.
- **To add a vote**: call `cwp_io_list_pending` when it opens, add a `cwp_io_vote_entry` to the page in the window file, and a branch to `cwp_io_unanswered_votes`.

Read from files only, so check in a launch: the button's position at 1080p and under other interface scales; the window closing when another panel opens and with Escape; `JournalEntryType.GetKey` comparisons (used by the Community Mod Framework, not by vanilla); flags wrapping at 60 to 190 members; the JE `widget` container; observer mode; a save made in the middle of a vote.

**Uncontested admissions.** Once a month `cwp_un_admit_unopposed` admits every applicant to the UN that no member opposes (`cwp_un_voter_opposes_applicant`: war, poor relations, unrecognized breakaway, a hostile bloc's leader; for permanent members also the other camp). Contested ones, unrecognized states (membership ends the question of recognition) and governments that claim China's seat, go to a vote (Joining, below). Reason: one vote at a time admitted about two states a year, so decolonization left a long queue. The player can bring the vote back for every applicant with a standing stance (`cwp_un_insist_on_vote_button`).

## Joining (24 December 2026, untested in game)

Jack asked for UN accession and joining the IMF to be easier to follow. The two journal entries tell a country outside how joining works, what it brings, where it stands (can apply, waiting and how many come first, being voted on, months until it can apply again) and what each deciding member thinks of it: the five permanent members in the UN, the five largest votes in the IMF. The decisions show the same list. The admission entry names each permanent member's vote and the reason for a veto. The event for a failed application names who vetoed it and why, or the count of votes.

- Texts are chosen in `common/customizable_localization/cwp_io_join_texts.txt` through `GetPlayer`, and live in `cwp_io_join_l_english.yml`. Numbers and names they need are stored once a month by `cwp_io_join_effects.txt` (layout in its header).
- The reasons (`cwp_un_objects_*` in `cwp_io_join_triggers.txt`) are the ones the AI votes on (`cwp_un_roll_vote`).
- **Vetoes.** While a vote is counted, `cwp_un_note_admission_vetoes` stores on the applicant which permanent members vetoed it and why, as it stood when they voted. The event names them (in its title too, if there was one), and the UN entry and decision keep naming them until the country can apply again.
- **Permanent members** are listed by name in the UN entry, for members and outsiders, and in the decision. When China's seat changes hands every player gets a toast and the entry says so for five years.
- **Speed** (Jack: "waiting in a queue that you can't see is no fun"). An applicant no member objects to joins at the next monthly pulse, unless a player that is a member has asked for a vote on every applicant (`cwp_un_insist_on_vote_button`). A contested application by a player opens its vote on the day of the application, or next if another vote is under way, and the vote lasts two months instead of six. Contested applications of AI countries are settled together each month by the same rules (`cwp_un_settle_ai_applications`), unless a player is a member and has a vote to cast; then they get open votes, players first, then the longest wait. The IMF keeps one vote at a time, two months each, players first. The entry shows the place in line and the months until the decision (`cwp_io_update_expected`).
- The AI members vote on the day a vote opens (`cwp_un_ai_members_vote`, `cwp_imf_ai_members_vote`), with about the odds their buttons had; their admission buttons have `ai_chance` 0.
- A permanent member's AI votes against only for one of the listed reasons. In new games the bars are 66.6 and 50.1 percent, so that 20 votes to 10 is two thirds.
- **Recent aggression** (Jack, 24 December: Spain annexed Portugal and was still a plausible applicant). No rule read an applicant's conquests before; no law, universal suffrage included, plays a part in admission, except that a council republic and the other camp's permanent members object to each other. Now an applicant with 15 infamy or more (`cwp_un_aggressor_infamy`) never joins without a vote. Of the members without cordial relations or a shared bloc, a third vote against and a third for, so about three members in ten must be friends for the vote to pass; permanent members abstain, because their vote against would be a veto. Infamy weighs what was taken, already knows claims and unifications, and falls by about 5 a year. Giving a country its independence back does not lower infamy, so it does not clear this sooner.
- A council republic sees the IMF entry and decision with the condition it fails, instead of neither.
- The part for outsiders is longer than the loc-style ceiling and says "we", although the entry is shared: it addresses the one country that reads it. Members see one paragraph instead.
- The organizations window shows the same steps on the UN and IMF tabs while we are outside (`cwp_io_join_steps` in `gui/cwp_intl_orgs_window.gui`). Applicants nobody opposes still join within a month, and the steps say so; `cwp_un_voter_opposes_applicant` now reads the `cwp_un_objects_*` reasons, so what the player is told is what decides whether there is a vote.

Check in a launch: both entries as a member, an outsider, a subject and a council republic; the decision text; an applicant's view during a vote; the event after a veto and after a lost vote; no error lines from `GetPlayer` in observer mode; text fits the panel; the UN and IMF tabs of the window as an outsider; the vote opening on the day a player applies; the place in line; the toast when China's seat passes; no error lines from the decisions' tooltips; a 0.3.0 save with an admission vote in progress (its entry was made with the six-month bar).

## The United Nations (first slice)

| JE | What |
|---|---|
| `je_cwp_un` | The organization. Active from the start with the 49 founding members that exist in 1946 (the Byelorussian and Ukrainian SSRs have no country). P5 veto: USA, RUS, GBR, FRA, ROC (China's veto follows the seat, below). Members get `cwp_un_member_modifier` (+5 prestige). Buttons: table a resolution, withdraw (players only). |
| `je_cwp_un_admission` | Contested applications only (see Uncontested admissions), one applicant at a time, picked from those who took `cwp_un_apply_for_membership_decision`. Two-month vote, two thirds, P5 veto (Joining, above). Rejected applicants wait three years. |
| `je_cwp_un_res_human_rights` | Universal Declaration of Human Rights: tabled from June 1948, when the Commission on Human Rights finished its draft, two thirds, no veto. Abstentions come from council republics, segregationist and ethnostate laws, and absolute religious monarchies, the reasons behind 1948's eight abstentions. |
| `je_cwp_un_res_law_of_the_sea` | Geneva Conventions on the Law of the Sea: tabled from 1956, when the International Law Commission finished its draft articles, coastal states for, landlocked states abstain. Fishing +10% and oil rig +5% throughput for members. |

Historical results are likely, not forced: nothing fires on a date, the AI must table and vote, and a deadlocked admission (the 1946-1955 pattern, where each camp's permanent members vetoed the other's applicants) emerges from the veto weights.

## China's seat (2026-12-10)

AAR 1991 run b66e35e3d: the P5 veto was set once on USA, RUS, GBR, FRA, ROC, and the PRC never got China's seat. The seat belongs to the state, not to one government: `cwp_un_sync_china_seat` (`cwp_intl_org_effects.txt`, run monthly from `je_cwp_un`) gives `cwp_io_veto_un` to one claimant (`cwp_un_china_seat_claimant`: ROC, PRC or the formable CHI) and removes it from the others. Order: a member whose capital is on the mainland (`cwp_ccw_is_mainland_state`), the current holder first; else the current holder; else any member claimant; if no claimant is a member (the holder was annexed), the mainland government succeeds to China's membership and the seat. So the Nationalists keep the seat on Taiwan until the People's Republic is admitted by vote, and then it passes to Beijing (as in 1971; the ROC stays a member without the veto, unlike Resolution 2758). Membership is the country variable `cwp_io_member_un`; there is no separate seat record. A breakaway's former sovereign stops opposing its admission after ten years of effective control (decolonization.md, "Recognition").

Second review (AAR 1991 fixes): a claimant's application while another claimant holds the seat is a question of credentials, as the 1971 vote was: `cwp_un_admission_veto_check` (the admission JE's VETO) skips the P5 veto and sets `cwp_io_un_admission_majority`, so `cwp_io_proposal_would_pass` accepts a simple majority (over 50% of yes plus no) instead of the two-thirds threshold (`cwp_un_admission_is_credentials`). Step 2 (no claimant is a member) no longer seats a claimant whose admission vote is open or that was rejected recently (`cwp_io_rejected_un`; `cwp_un_china_seat_may_succeed`). The removal step also takes the veto from any holder outside the current P5: the four other permanent seats carry the country variable `cwp_un_p5_seat_var` (set in `je_cwp_un`'s immediate for USA, RUS, GBR and FRA), which a revolution that takes over the country inherits like the veto.

## NATO and the Warsaw Pact (second slice, branch `feat/intl-orgs-nato`)

| JE | What |
|---|---|
| `je_cwp_nato_founding` | A founding conference, opened by `cwp_nato_call_conference_decision`: possible from 1948 (the Brussels Treaty) for a major power in Europe or North America (dominions included, for Canada) outside the eastern camp, when an eastern-camp bloc leader is cold or hostile to it. Every eligible country signs or declines within six months. **No bar: a checklist** (`cwp_nato_conf_succeeds`): at least five signatures, most of those answering signed, a North American signatory, a European great power. If it fails but three Europeans signed, they form a **Western Union** instead (`cwp_weu_member_modifier`), and NATO can be tried again after two years. Neutrals outside any power bloc tend to decline. |
| `je_cwp_nato` | The alliance. Consensus rule (`THRESHOLD = 100`: one vote against blocks, abstentions don't), rotating North Atlantic Council chair (`cwp_io_rotate_presidency`, yearly, fewest terms first), `cwp_nato_member_modifier`. **Article 5**: when a non-member starts a war against a member (`cwp_nato_under_attack`), the JE notes the invocation (`cwp_nato_article5_victim` and `cwp_nato_article5_attacker`, 180 days); each member decides as the treaty says. One call is one war: the button joins only that war, and the call ends with it (`cwp_nato_call_stands`). Wars the member started, wars it joined for someone else, civil wars, wars of independence, wars on its subject countries or to free one of its possessions, wars over land that aim at its overseas colonies only, `dp_contain_threat` coalitions and wars in which another member fights on the attacker's side do not invoke it (`cwp_nato_article5_triggers.txt`). The **Honor Article 5 button stays** (`cwp_nato_article5_button`): it is not a duplicate, because the game has no action to join a war that is already running (no pact or call to arms reaches a war that has started), so the button's `join_war` is the only way in for the player and the AI (`ai_chance`). NATO membership is a variable, not an engine pact. A dup-sweep fold-in that only rewarded members already fighting on the victim's side was reverted, so there is no second reward. Withdrawal button. |
| `je_cwp_nato_admission` | Accession votes, one applicant at a time, applicants from `cwp_nato_apply_decision`. Members of the eastern camp are voted down. Each enlargement counts in `cwp_nato_enlargements`. |
| `je_cwp_wp_founding` | The eastern answer: `cwp_wp_call_conference_decision` for a power bloc leader of the eastern camp, only once NATO exists **and has enlarged** (historically the FRG in 1955). Eastern-camp countries in Europe are invited. **The caller proclaims the treaty** with a button once four have signed and most of those answering signed; the conference lapses after a year. |
| `je_cwp_wp` | The Pact. Votes weighted by `cwp_io_economic_weight`, majority 51%, so the strongest member decides. Withdrawal button (Hungary 1956, Albania 1968): AI leaves only after moving away from council-republic rule or falling out with the bloc leader. |
| `je_cwp_wp_admission` | Accession votes. |

"Eastern camp" (`cwp_io_in_eastern_camp`) is read from laws and power blocs, never from tags: a council republic, or a member of a power bloc led by one. Power blocs stay the camps; the organizations sit on top of them and can cut across them (Britain and France lead their own blocs and can still sign the North Atlantic Treaty).

Not yet: an intervention event when a member leaves the Warsaw Pact; France's 1966 withdrawal from the integrated command as its own state; NATO infrastructure or standardization bars.

Each organization's founding has its own shape (Jack's team, 2026-11-18: not every JE should be bar management): the UN exists from the start and works through votes; NATO's conference is a checklist with a Western Union fallback; the Warsaw Pact is proclaimed by its leading member; the IMF's loans become a country programme judged on the borrower's own accounts.

## The IMF (third slice, branch `feat/intl-orgs-imf`, stacked on `feat/intl-orgs-nato`)

| JE | What |
|---|---|
| `je_cwp_imf` | The Fund, active from the start with the 29 members of its 27 December 1945 inaugural that exist in 1946 (the USSR attended Bretton Woods but never ratified). Votes weighted by quota, approximated as `cwp_io_economic_weight` plus 2.5 basic votes; ordinary decisions by 51% of the weighted votes cast. Buttons: request a stand-by arrangement, withdraw (AI only after turning to the eastern camp, as Poland 1950, Czechoslovakia 1954, Cuba 1964 did). |
| `je_cwp_imf_admission` | Membership votes, applicants from `cwp_imf_apply_decision` (council republics are not offered it). |
| `je_cwp_imf_loan` | A stand-by arrangement for a member in default, with debt at half its ceiling or under a year from bankruptcy. If the weighted vote passes, the borrower gets 2% of its GDP (`cwp_imf_standby_amount`) and a programme. |
| `je_cwp_imf_programme` | Country JE on the borrower, **conditions, not a bar**: conditionality (lower government and military wages, cheaper credit) while it runs. Completed after the two-year review if out of default with debt under a quarter of the ceiling (credit restored for five years); suspended if still in default after the grace year (dearer credit, prestige loss); otherwise expires after five years. No leaving the Fund meanwhile. |

Not yet: repayment of stand-by loans; quota reviews.

## The OAS (23 December 2026, untested in game)

| JE | What |
|---|---|
| `je_cwp_oas` | Founded by decision (`cwp_oas_found_decision`: a major power in the Americas, at peace, with ten independent American states above poor relations). Membership is open to every independent American state (`cwp_oas_join_decision`); the AI stays out while its bloc is led from outside the hemisphere, as Canada did. Members get +3 prestige and +5% trade advantage. |
| `je_cwp_oas_suspension` | The OAS's own mechanic: a member that has become a council republic can be suspended by two thirds in a three-month vote (Cuba, 1962). It loses its seat, 15% trade advantage and 5% prestige, and returns when it is no longer a council republic. A country cannot leave while its suspension is being voted on, and council republics are not invited at the founding. Endings `oas_suspension`: `suspended`, `kept`. |

The AI votes in script with a visible reason (`cwp_oas_weigh`, `cwp_oas_reason`), as in the Security Council. Files: `cwp_oas_*` in scripted_effects, scripted_triggers, scripted_buttons, decisions, customizable_localization, events and loc; `common/journal_entries/cwp_intl_org_oas.txt`. Check: founded by the late 1940s in most runs, a council-republic member is suspended in most but not all cases, and it returns after a change of government.

## Not ported from master, and why

- The GUI panels (`gui/international_panel.gui`, `un_panel.gui`, the `information_panel_bar.gui` overwrite) and the scripted GUIs that rebuilt lists while open: 1.5 GUI overwrites, forbidden by R9. The 2026 window is new files only.
- `effect_un_member` calls in country history: history is the history thread's; membership is set in the UN JE instead. Master also listed Indonesia, both Koreas, Vietnam and Portugal as founders, which they were not.
- The single global `pending_resolution` and per-country `is_supporting` flag: replaced by per-proposal JEs and votes.
- AI voting events `un_ai_voting.*` (several "TODO" weights): replaced by button `ai_chance`.
- Korea resolution: waits for the Korea work (#775).

## Organizations with their own document
- [world-bank.md](world-bank.md): the World Bank (`wb`), loans for one building project at a time per country
- [oau.md](oau.md): the Organization of African Unity (`oau`)
- [asean.md](asean.md): the Association of Southeast Asian Nations (`asean`)
- [comecon.md](comecon.md): the Council for Mutual Economic Assistance (`cmea`)
- [arab-league.md](arab-league.md): the Arab League (`arl`)
- [un-secretary-general.md](un-secretary-general.md): the Secretary-General of the UN
- [un-observers-elections.md](un-observers-elections.md): observers, the seat of the UN, elections in a divided country

## Next slices

Built in December 2026: the window, the Security Council (un-security-council.md), Assembly questions (un-assembly-questions.md), the OAS. Still open from the design: bloc discipline and package deals on admissions, and France's half-way status in NATO.


1. UN: decolonization resolution (1514), request for UN intervention as a Security Council decision with elected seats. (The China seat: done, above.)
2. NATO and the Warsaw Pact: done in `feat/intl-orgs-nato` (above).
3. IMF: done in `feat/intl-orgs-imf` (above).

## Tested on Forge (2026-11-17)

- Load: no new error.log lines over the CWP2 baseline (6 lines at the menu, none from this feature).
- In game, 1946-1947 as Sweden and Norway: the UN starts with 49 members, all listed as involved. AI countries take the application decision; admission votes run one applicant at a time (Italy: 37 for, 3 against, 3 abstaining, then turned down, which fits the Soviet veto of 1946-1955). A resolution and an admission vote ran at the same time, and the AI tabled and passed the Declaration of Human Rights. No error lines from this feature over about eighteen in-game months.
- Not yet done: a full 10-year observer run with speed and memory figures.

## Engine facts learned here (candidates for `.claude/rules/journal-and-content.md`)

- A contextless JE activates only when **both** `is_shown_when_inactive` and `possible` hold; `is_shown_when_inactive = { always = no }` means it never activates.
- `should_be_involved` is read only at activation. Countries that qualify later, or that the JE's own `immediate` sets up, must be added with `je:<key> ?= { add_involved_country = PREV }` from a country scope (`je:` needs a country scope; from no scope it logs "Wrong scope for effect: none"). Only involved countries can press the JE's buttons.
- The AI does press buttons in contextless JEs and takes decisions, through `ai_chance`.
- Scripted button `ai_chance` must be script-value style (`value = 10  if = { limit = { } add = 5 }`); `base` and `modifier` are parse errors there.
- A button's `effect` is evaluated for its tooltip, so it must not read a variable that only that effect sets ("Failed to fetch variable").
- Passing an argument a scripted effect no longer uses makes the whole effect fail to compile ("unknown arguments").

## Staging findings (observer 16ccecae3, 1946-1960)

- The UN admitted nobody in 14 years: some permanent member vetoed every applicant. Fixed: the ideology veto now applies only to applicants already inside a rival power bloc, and each failed application makes a veto less likely (`cwp_io_un_rejected_before` / `_twice`), which is how the 1955 package deal broke the real deadlock.
- No NATO conference was called (USA and USSR relations never fell to "cold"). The threat condition is now "no better than neutral" toward an eastern-camp bloc leader.
- The IMF grew from 29 to 46 members by 1960; a stand-by programme ran.

## Power blocs: the Western camp (branch `fix/west-bloc-cohesion`)

Observer run 47f9aa90e (1946-1952): Denmark, Norway, the Netherlands, Portugal and Italy left the USA's `WEST_BLOC` in 1946, Belgium joined another bloc in 1949, and by 1952 the bloc was the USA, Cuba and Mexico. The 1946.9.1 save shows the cause: `WEST_BLOC` cohesion 30 against the Eastern bloc's 91. Its identity was `identity_ideological_union`, whose cohesion subtracts the worst government-type progressiveness gap between members (constitutional monarchies and a presidential republic) and 2 per member, and the AI leaves a bloc when the `invite_to_power_bloc` acceptance score falls below `LEAVE_POWER_BLOC_SCORE_THRESHOLD` (-100), where low cohesion counts 1.5 times.

Fix: `WEST_BLOC` is now an `identity_military_treaty_organization` with `principle_defensive_cooperation_2` (kept: `principle_foreign_investment_1`). Its cohesion comes from the leader's share of the bloc's power projection, which for the USA is overwhelming, minus infamy, poor relations and national-militia members. The Eastern bloc stays an ideological union: its members share the council-republic form, so that identity fits it. NATO itself remains a separate journal entry on top of the camp.

## Wording (Jack, 2026-11-18)

Player-visible names and prose use terms from the literature, or plain description; no invented terms or invented quotations. Event flavour lines quote the founding texts (UN Charter preamble and Article 4, North Atlantic Treaty Article 5, the Warsaw and Brussels treaty titles, IMF Articles of Agreement Article I) or state the rule plainly. IMF terms follow Fund usage: stand-by arrangement, Fund-supported program, conditionality, program off track. Loc uses American spelling except in verbatim official titles.
