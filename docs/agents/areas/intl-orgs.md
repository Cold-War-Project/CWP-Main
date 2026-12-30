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
| `cwp_io_app_effects.txt`, `_triggers.txt`, `_values.txt`; `common/scripted_guis/cwp_io_sguis.txt` | the ballots on applications, and the window's vote buttons |
| `common/scripted_effects/cwp_io_join_effects.txt` (and `_triggers`, `_values`) | UN, NATO and Warsaw Pact applications: how the AI votes, what admission and refusal do |
| `common/journal_entry_groups/cwp_intl_org_groups.txt` | the "International Organizations" group |

An organization is data:

- **Members**: country variable `cwp_io_member_<org>`. Variables die with the country and a victorious revolution inherits them, so there is no list to clean up.
- **Voting rule**: `cwp_io_setup_org = { ORG THRESHOLD ROTATING_PRESIDENCY }` stores the share of yes votes (of yes plus no; abstentions don't count) needed to pass. Unanimity is `THRESHOLD = 100`. The weight of one vote is the script value `cwp_io_vote_weight_<org>` (1 for one state one vote, `cwp_io_economic_weight` for weighted organizations).
- **Veto**: country variable `cwp_io_veto_<org>`. Each proposal says whether a veto applies (`VETO = yes/no`), because the UN Security Council's veto covers admissions and Council decisions, not General Assembly resolutions.
- **Presidency**: `ROTATING_PRESIDENCY = 0 / 1` is stored now; the rotation itself comes with NATO, whose North Atlantic Council presidency rotated yearly.

**Applications** (membership, IMF loans) are not proposals: each is a ballot of its own on the applicant (Applications run side by side, below). The European Communities still vote on one applicant at a time as a proposal.

A **proposal** is its own contextless JE, active only while its vote is open (`possible` reads `cwp_io_<prop>_open`, `can_deactivate = yes`). So several proposals run at once, votes are stored per proposal (`cwp_io_vote_<prop>` = `flag:yes/no/abstain`), and the tally is recomputed once a month in the JE's pulse, never from the UI. A proposal that fails is closed and gets a cooldown; a resolution that passes concludes its JE, and its effect is a `scaling_modifiers_while_active` on the organization JE, so it follows membership.

**AI** (except in the Security Council, un-security-council.md, where script casts its votes) acts only through scripted buttons (`ai_chance`): tabling proposals, voting, applying (a decision). There are no hidden AI voting events. Weights read laws, relations, war and power blocs, never tags.

**UI**: the vanilla JE panel, and one tab over every organization (next section). No vanilla GUI file is overwritten (crash-fix rule R9).

## The organizations tab (24 December 2026, untested in game)

One tab for twelve organizations: UN, NATO, Warsaw Pact, OAS, OAU, Arab League; IMF, World Bank, GATT, Comecon, Europe, ASEAN. The bar at the top holds emblems and no words; the page in view has a bright frame. A page of an organization we do not belong to starts with its emblem and name (`cwp_io_page_head`), unless we see its journal entry, which has the name in its header. An emblem is dim while we are not a member and carries an amber mark while a vote of ours is due. GATT shows only where the trade rounds of the economy branch exist (`cwp_trade_rounds_held`).

| File | Holds |
|---|---|
| `tools/intl_orgs/gen_window.py` | **edit this**: each page as data (`PAGES`), months per vote (`MONTHS`), and the rows |
| `tools/intl_orgs/window_types.gui`, `window_frame.gui` | **edit these**: the pieces, the frame, the sidebar place |
| `tools/intl_orgs/emblems.py` | draws `gfx/interface/cwp_orgs/*.dds` and six icons in `gfx/interface/icons/cwp_icons/` (UN, NATO, Warsaw Pact, IMF, IMF seal, central bank) from the masks in `tools/intl_orgs/art/`. Flat bone, thick lines and mipmaps, so they can be read at 32 px. The Warsaw Pact's is drawn in the script (a star and a handshake), not taken from `art/`. Needs Pillow |
| `gui/cwp_intl_orgs_window.gui`, `common/scripted_guis/cwp_io_window_sguis.txt`, `common/scripted_effects/cwp_io_window_effects.txt` | written by the generator |
| `common/scripted_guis/cwp_io_sguis.txt` | the vote buttons on applications |
| `gui/cwp_intl_orgs_je_widgets.gui`, `gui/scripted_widgets/cwp_scripted_widgets.txt` | the button inside the journal entries; startup registration |

- **A page**, from the top: the condition for founding (only before it exists), where we stand (UN and IMF, only outside), decisions (found, apply), one row per open application, open votes, the organization's own entry with its members and buttons. A country outside gets a card with the members only while the entry is not shown to it, so the list never stands there twice. The generator reads each entry's `should_show_when_not_involved` and has the answer stored weekly (`cwp_io_sees_<page>`); the UN, IMF and World Bank entries show to everybody, so their pages have no such card. Change that rule in an entry: run the generator again.
- **Words** are left only where nothing else works: names of entries, decisions and actions, founding conditions, where we stand. Votes are colored marks, months a clock, seats and chairs icons with flags. Reasons are tooltips on the flags. Before adding a label, try a mark with a tooltip.
- **Vote or action.** A scripted button with an `icon` is drawn as a mark, one without as a button with its name. So a new vote button needs `icon = "gfx/interface/cwp_orgs/vote_yes.dds"` (or `_no`, `_abstain`).
- **It draws the journal entries** of `je_group_cwp_international_organizations`, so votes run the same script as in the journal, for the player, the AI and multiplayer.
- **Who voted how**: global lists `cwp_io_<prop>_list_yes/_no/_abstain/_pending`; for applications the same lists on the applicant. Members: `cwp_io_<org>_members_list`, refreshed monthly by `cwp_io_count_members`; GATT's each January by `cwp_trade_yearly_world` (a large faint emblem until then). Display only.
- **Names that change** follow a state of the game, never a date (`common/customizable_localization/cwp_io_names.txt`, called without the article): eight concluded tariff rounds (`cwp_trade_rounds_held`) make the General Agreement the World Trade Organization, the common currency treaty (`cwp_eur_ec_stage` 4) makes the Communities the European Union. Do not put such a name in a decision's title that the page matches (`Decision.GetName`).
- **Small windows.** Below a scale of 0.95 the scrolled content ends with 110 empty units, so the last row can be scrolled clear of the map lens bar.
- **Running cost.** Amber marks and the number in the sidebar are stored on the player (`cwp_io_due_<page>`, `cwp_io_due_count`, written by the generator into `cwp_io_window_effects.txt`), refreshed weekly for players only and when one votes. Closed, the tab reads two variables. Open, only the page in view is drawn; the only questions to the script are six per application row (which of the three votes is ours, which we may cast). Do not add a scripted GUI or a `ScriptValue` to the sidebar place or the emblem bar.
- **Interface variables** `cwp_window` (`orgs`; shared by all our windows, so opening one closes the others) and `cwp_io_tab`. Local, not saved.
- **European Communities** votes are cast in an event, so that page has no vote buttons, no amber mark and is not in the count in the sidebar.
- **Both looks.** Only vanilla frame, button and bar templates are used, so the vanilla look and a skin that replaces textures both work without a second file. The tab opens from the shared sidebar (`cwp_ui_slot_orgs`; screens.md).
- **To add a vote**: call `cwp_io_list_pending` when it opens, add a row to the page and its months in `gen_window.py`, and a branch to `cwp_io_unanswered_votes`.

Read from files only, so check in a launch: every page as a member, as an outsider and in observer mode; functions vanilla does not use (`GetGlobalList`, `IsAnyPanelOpen`, `Decision.GetName` compared with `Localize`, `JournalEntryType.GetKey`); the frame around our own vote; five vetoers on one row; member flags at 60 to 190; the clock and bar lines; the sidebar place and its number; closing by another panel and by Escape; a save made during a vote.

**Uncontested admissions.** Every week each new applicant to the UN that no member opposes joins (`cwp_un_joins_without_vote`; reasons: war, poor relations, unrecognized breakaway, a hostile bloc's leader; for permanent members also the other camp). Contested ones, unrecognized states (membership ends the question of recognition) and governments that claim China's seat go to a vote. A player that is a member can ask for a vote on every applicant (`cwp_un_insist_on_vote_button`).

## Joining (24 December 2026, untested in game)

Jack asked for UN accession and joining the IMF to be easier to follow. The two journal entries tell a country outside how joining works, what it brings, where it stands (can apply, joins within a week, being voted on with the votes so far and the weeks left, months until it can apply again) and what each deciding member thinks of it: the five permanent members in the UN, the five largest votes in the IMF. The decisions show the same list. The admission entry names each permanent member's vote and the reason for a veto. The event for a failed application names who vetoed it and why, or the count of votes.

- Texts are chosen in `common/customizable_localization/cwp_io_join_texts.txt` through `GetPlayer`, and live in `cwp_io_join_l_english.yml`. Numbers and names they need are stored once a month by `cwp_io_join_effects.txt` (layout in its header).
- The reasons (`cwp_un_objects_*` in `cwp_io_join_triggers.txt`) are the ones the AI votes on (`cwp_un_roll_vote`).
- **Vetoes.** With every count, `cwp_un_admission_veto_check` stores on the applicant which permanent members veto it and why (`cwp_un_vetoer_1` to `_5`, `cwp_un_vetoed_1` to `_5`, `cwp_un_veto_count`), so any number of applicants keep their own. The event names them (in its title too, if there was one). They stay until the next application.
- **Permanent members** are listed by name in the UN entry, for members and outsiders, and in the decision. When China's seat changes hands every player gets a toast and the entry says so for five years.
- **Speed** (the lead developer, 24 December: "it's taking way too long to get into the UN or the IMF"). There is no line to wait in: see the next section. A refused country can apply again after one year, as in the 2024 version (three years in NATO and the Warsaw Pact).
- **Deadlock.** With yearly applications the old odds of a veto (93, 83, 68 percent) would have ended a deadlock in a third of the time. Now they fall by 1 per refusal, to 87 at the lowest (`cwp_un_vote_against_chance`). With one permanent member against, the chance to be still outside after 3 / 6 / 9 / 12 years is about 71 / 51 / 35 / 24 percent (before: 77 / 53 / 36 / 24). From the seventh refusal on, a member that objects only to the applicant's bloc or camp gives way: 10 less per refusal, to 20 at the lowest, so about 20 percent are still outside after 9 years and 2 after 12. War, poor relations and an unrecognized secession count in full. Without this the camp rule kept Eastern applicants out for good. Several permanent members against still keep a country out for longer: with three on camp grounds, about half after 12 refusals, before the two-thirds rule.
- A permanent member's AI votes against only for one of the listed reasons. In new games the bars are 66.6 and 50.1 percent, so that 20 votes to 10 is two thirds.
- **Recent aggression** (Jack, 24 December: Spain annexed Portugal and was still a plausible applicant). No rule read an applicant's conquests before; no law, universal suffrage included, plays a part in admission, except that a council republic and the other camp's permanent members object to each other. Now an applicant with 15 infamy or more (`cwp_un_aggressor_infamy`) never joins without a vote. Of the members without cordial relations or a shared bloc, a third vote against and a third for, so about three members in ten must be friends for the vote to pass; permanent members abstain, because their vote against would be a veto. Infamy weighs what was taken, already knows claims and unifications, and falls by about 5 a year. Giving a country its independence back does not lower infamy, so it does not clear this sooner.
- A council republic sees the IMF entry and decision with the condition it fails, instead of neither.
- The part for outsiders is longer than the loc-style ceiling and says "we", although the entry is shared: it addresses the one country that reads it. Members see one paragraph instead.
- The organizations tab shows only where we stand and who objects (`cwp_io_un_outside`, `cwp_io_imf_outside`); the steps are in the entry and the decision. Applicants nobody opposes join within a week, and the steps say so; `cwp_un_voter_opposes_applicant` now reads the `cwp_un_objects_*` reasons, so what the player is told is what decides whether there is a vote.

Check in a launch: both entries as a member, an outsider, a subject and a council republic; the decision text; an applicant's view during a vote; the event after a veto and after a lost vote; no error lines from `GetPlayer` in observer mode; text fits the panel; the UN and IMF tabs of the window as an outsider; the vote opening on the day a player applies; the toast when China's seat passes; no error lines from the decisions' tooltips.

## Applications run side by side (24 December 2026, untested in game)

Each application is a ballot stored on the applicant, so any number run at once. Layout in the header of `cwp_io_app_effects.txt`. `APP` = the kind of application (`un`, `nato`, `wp`, `imf`, `imf_loan`), `ORG` = the organization whose members vote.

**State** on the applicant: `cwp_app_<app>_open`, `_weeks`, `_weeks_left`, `_yes`, `_no`, `_share`, `_vetoed`, `_majority` and four variable lists `_list_yes/_no/_abstain/_pending`. Globally: the list `cwp_app_<app>_applicants`. The counts stay after the ballot closes, for the texts.

**Timing**

1. A player's application opens its ballot the same day (hidden events `cwp_intl_org_un.20`, `cwp_intl_org_nato.20` and `.21`), an AI country's at the next weekly pulse of the organization's journal entry. An applicant to the UN that nobody opposes gets no ballot and joins at that pulse.
2. All AI members vote on the day it opens. Every week the votes are counted again, new members are asked, and an AI member that votes against but no longer has a reason to votes again (`cwp_app_reconsider`; the UN, NATO and the Warsaw Pact only, a member of the IMF keeps its vote).
3. The ballot closes after 4 weeks, or after 8 while a player that is a member has not voted. A member without votes (in arrears to the IMF) holds nobody up. A player may change its vote until then.

**How the AI votes.** In script, with no button chances. UN: `cwp_un_roll_vote`. NATO and the Warsaw Pact: `cwp_<org>_applicant_is_opposed` (war, poor relations, the wrong camp) gives 85 percent against and 15 abstaining. Nobody else votes against: 90 percent of friends and 75 percent of the others vote in favor, the rest abstain. The old 2-in-42 chance of a vote against without a reason is gone, because one such vote blocked an applicant to NATO and nobody could see why.

**China.** `cwp_un_admission_veto_check` sets `cwp_app_un_majority` on the applicant: simple majority, no veto.

**The admission entries** (`je_cwp_<org>_admission`) work without the window. They are active while a player can vote on an application or has its own open (global `cwp_app_<org>_entry`). Each player sees one application, `cwp_app_<org>_next`: the oldest that waits for its vote, else its own, else the oldest, so that it can still change its vote. After a vote the entry moves on at once (`cwp_intl_org_un.21` counts again and calls `cwp_app_refresh_entry`). The IMF's two entries work the same way (`cwp_imf_refresh_ballots`).

**0.3.0 saves.** Nothing reads the old vote any more, so it ends by itself; the applicant keeps `cwp_io_applicant_<org>` and gets a ballot at the next weekly pulse. Earlier refusals are not counted toward the lower odds of a veto.

**To add an organization**

1. An `AI_VOTE` effect (a member's scope, `scope:cwp_app_applicant` = the applicant) that calls `cwp_app_cast`; `PASS` and `FAIL` effects (the applicant's scope), of which `FAIL` must remove `cwp_io_applicant_<app>`; a `VETO` effect, or `cwp_app_no_veto`. `cwp_app_note_opponent` stores the weightiest member against and why.
2. From the organization's `on_weekly_pulse`, in this order: `cwp_app_reconsider`, `cwp_app_weekly`, `cwp_app_open_new`, `cwp_app_refresh_entry` (model: `cwp_wp_applications_weekly`).
3. The decision calls `cwp_io_apply`; for a player it also fires a hidden event that calls `cwp_app_open` and `cwp_app_refresh_entry`.
4. A script value `cwp_io_vote_weight_<org>` and `cwp_io_setup_org` for the threshold.
5. A branch in `cwp_app_unanswered` and in `cwp_intl_org_un.21`, three scripted GUIs, the entry with its three buttons, and the texts `cwp_app_<app>_*`.

Check in a launch: three applications open at once as the United States, the entry moving on after each vote, the tooltips of the three buttons naming the applicant, a veto undone by a second vote, an applicant's entry with votes, vetoes and weeks left, the number on the organizations button, no error lines about variable lists, a 0.3.0 save made in the middle of an admission vote (its entry closes).

## The United Nations (first slice)

| JE | What |
|---|---|
| `je_cwp_un` | The organization. Active from the start with the 49 founding members that exist in 1946 (the Byelorussian and Ukrainian SSRs have no country). P5 veto: USA, RUS, GBR, FRA, ROC (China's veto follows the seat, below). Members get `cwp_un_member_modifier` (+5 prestige). Buttons: table a resolution, withdraw (players only). |
| `je_cwp_un_admission` | The applications a player still has to vote on, one shown at a time, or its own (Applications run side by side, above). Four weeks, two thirds, P5 veto. Refused applicants wait one year. |
| `je_cwp_un_res_human_rights` | Universal Declaration of Human Rights: tabled from June 1948, when the Commission on Human Rights finished its draft, two thirds, no veto. Abstentions come from council republics, segregationist and ethnostate laws, and absolute religious monarchies, the reasons behind 1948's eight abstentions. |
| `je_cwp_un_res_law_of_the_sea` | Geneva Conventions on the Law of the Sea: tabled from 1956, when the International Law Commission finished its draft articles, coastal states for, landlocked states abstain. Fishing +10% and oil rig +5% throughput for members. |

Historical results are likely, not forced: nothing fires on a date, the AI must table and vote, and a deadlocked admission (the 1946-1955 pattern, where each camp's permanent members vetoed the other's applicants) emerges from the veto weights.

## China's seat (2026-12-10)

AAR 1991 run b66e35e3d: the P5 veto was set once on USA, RUS, GBR, FRA, ROC, and the PRC never got China's seat. The seat belongs to the state, not to one government: `cwp_un_sync_china_seat` (`cwp_intl_org_effects.txt`, run monthly from `je_cwp_un`) gives `cwp_io_veto_un` to one claimant (`cwp_un_china_seat_claimant`: ROC, PRC or the formable CHI) and removes it from the others. Order: a member whose capital is on the mainland (`cwp_ccw_is_mainland_state`), the current holder first; else the current holder; else any member claimant; if no claimant is a member (the holder was annexed), the mainland government succeeds to China's membership and the seat. So the Nationalists keep the seat on Taiwan until the People's Republic is admitted by vote, and then it passes to Beijing (as in 1971; the ROC stays a member without the veto, unlike Resolution 2758). Membership is the country variable `cwp_io_member_un`; there is no separate seat record. A breakaway's former sovereign stops opposing its admission after ten years of effective control (decolonization.md, "Recognition").

Second review (AAR 1991 fixes): a claimant's application while another claimant holds the seat is a question of credentials, as the 1971 vote was: `cwp_un_admission_veto_check` (the ballot's VETO) skips the P5 veto and sets `cwp_app_un_majority`, so `cwp_app_would_pass` accepts a simple majority (over 50% of yes plus no) instead of the two-thirds threshold (`cwp_un_would_be_credentials`). Step 2 (no claimant is a member) no longer seats a claimant whose admission vote is open or that was rejected recently (`cwp_io_rejected_un`; `cwp_un_china_seat_may_succeed`). The removal step also takes the veto from any holder outside the current P5: the four other permanent seats carry the country variable `cwp_un_p5_seat_var` (set in `je_cwp_un`'s immediate for USA, RUS, GBR and FRA), which a revolution that takes over the country inherits like the veto.

## NATO and the Warsaw Pact (second slice, branch `feat/intl-orgs-nato`)

| JE | What |
|---|---|
| `je_cwp_nato_founding` | A founding conference, opened by `cwp_nato_call_conference_decision`: possible from 1948 (the Brussels Treaty) for a major power in Europe or North America (dominions included, for Canada) outside the eastern camp, when an eastern-camp bloc leader is cold or hostile to it. Every eligible country signs or declines within six months. **No bar: a checklist** (`cwp_nato_conf_succeeds`): at least five signatures, most of those answering signed, a North American signatory, a European great power. If it fails but three Europeans signed, they form a **Western Union** instead (`cwp_weu_member_modifier`), and NATO can be tried again after two years. Neutrals outside any power bloc tend to decline. |
| `je_cwp_nato` | The alliance. Consensus rule (`THRESHOLD = 100`: one vote against blocks, abstentions don't), rotating North Atlantic Council chair (`cwp_io_rotate_presidency`, yearly, fewest terms first), `cwp_nato_member_modifier`. **Article 5**: when a non-member starts a war against a member (`cwp_nato_under_attack`), the JE notes the invocation (`cwp_nato_article5_victim` and `cwp_nato_article5_attacker`, 180 days); each member decides as the treaty says. One call is one war: the button joins only that war, and the call ends with it (`cwp_nato_call_stands`). Wars the member started, wars it joined for someone else, civil wars, wars of independence, wars on its subject countries or to free one of its possessions, wars over land that aim at its overseas colonies only, `dp_contain_threat` coalitions and wars in which another member fights on the attacker's side do not invoke it (`cwp_nato_article5_triggers.txt`). The **Honor Article 5 button stays** (`cwp_nato_article5_button`): it is not a duplicate, because the game has no action to join a war that is already running (no pact or call to arms reaches a war that has started), so the button's `join_war` is the only way in for the player and the AI (`ai_chance`). NATO membership is a variable, not an engine pact. A dup-sweep fold-in that only rewarded members already fighting on the victim's side was reverted, so there is no second reward. Withdrawal button. |
| `je_cwp_nato_admission` | Accession votes, any number at once, four weeks each; applicants from `cwp_nato_apply_decision`. Members of the eastern camp are voted down. Each enlargement counts in `cwp_nato_enlargements`. |
| `je_cwp_wp_founding` | The eastern answer: `cwp_wp_call_conference_decision` for a power bloc leader of the eastern camp, only once NATO exists **and has enlarged** (historically the FRG in 1955). Eastern-camp countries in Europe are invited. **The caller proclaims the treaty** with a button once four have signed and most of those answering signed; the conference lapses after a year. |
| `je_cwp_wp` | The Pact. Votes weighted by `cwp_io_economic_weight`, majority 51%, so the strongest member decides. Withdrawal button (Hungary 1956, Albania 1968): AI leaves only after moving away from council-republic rule or falling out with the bloc leader. |
| `je_cwp_wp_admission` | Accession votes, the same way. |

"Eastern camp" (`cwp_io_in_eastern_camp`) is read from laws and power blocs, never from tags: a council republic, or a member of a power bloc led by one. Power blocs stay the camps; the organizations sit on top of them and can cut across them (Britain and France lead their own blocs and can still sign the North Atlantic Treaty).

Not yet: an intervention event when a member leaves the Warsaw Pact (leaving only the integrated command, as France did in 1966, is built: [nato-half-way.md](nato-half-way.md)); NATO infrastructure or standardization bars.

Each organization's founding has its own shape (Jack's team, 2026-11-18: not every JE should be bar management): the UN exists from the start and works through votes; NATO's conference is a checklist with a Western Union fallback; the Warsaw Pact is proclaimed by its leading member; the IMF's loans become a country programme judged on the borrower's own accounts.

### Attacks between members (2026-12-24)

Jack asked whether attacking a fellow NATO member has consequences. It had none beyond the game's ordinary costs of war, and any war with a member on the other side switched Article 5 off for the victim. The Article 5 button also joined every war of the victim, including wars it had started, and a revolt or a mere diplomatic play could count as an attack.

| Part | What |
|---|---|
| Warning | `cwp_nato_on_play_started` (chained to `on_diplomatic_play_started`): a member that opens a diplomatic play against another member, or another member's subject, gets `cwp_intl_org_nato.6`: withdraw (ends the play, a two-year truce, prestige -5% for a year) or stand by the demands. The AI usually withdraws, less often against a rival or a country it dislikes. |
| Expulsion | `cwp_io_expel_breachers`, monthly from `je_cwp_nato` and `je_cwp_wp`, before Article 5 is read: the attacker, and any independent member that chose its side, loses membership, cannot apply for ten years, gains 10 infamy and carries `cwp_io_breach_modifier` (prestige and influence -10%, ten years). |
| Article 5 | The expelled attacker is a non-member, so the victim can invoke Article 5 in the same pulse. The JE still handles one victim at a time, 180 days each; members not heard in the past year come first, so a second victim may wait. `cwp_nato_article5_triggers.txt`, shared with hotfix 0.3.1, decides which wars count and limits each call to one war; this branch adds that a war older than the membership does not count. AI members close to the attacker rarely join. |
| Other members | `cwp_intl_org_nato.7`: condemn the attack, or keep ties with the attacker at the victim's expense. The victim gets `cwp_intl_org_nato.10`. |
| Bystanders | `cwp_nato_bystander_check`, monthly: an independent member that could honor Article 5 for the ally invoking it and stays out for five months gets `cwp_nato_unmet_obligation` (prestige -10%, two years) and relations -20 with that ally. Joining, the end of the attack or a different call resets the count; a truce with an attacker excuses it, and it is charged at most once in two years. From the thread on ignored journal entries. |
| Warsaw Pact | The same expulsion, except for wars that a bloc leader of the eastern camp inside the Pact starts or backs, for it and the allies that march with it (Hungary 1956, Czechoslovakia 1968). Members' relations with the attacker fall by 20. No warning event, only the entry's text. The Pact still has no mutual defense button. |

Not a breach: revolutions, secessions, wars of independence, autonomy and annexation plays, plays between overlord and subject, leaving a power bloc, and `dp_contain_threat` (which does not invoke Article 5 either). Nor is a war older than either side's membership: `cwp_io_note_prior_wars` lists a new member's enemies in `cwp_io_prior_enemies_<org>` until they make peace, and in an older save all wars then running. The list is read on the first monthly pulse after joining, so a war that breaks out in those few weeks also counts as old. A member may still withdraw during the diplomatic play and then attack: it avoids the penalties, waits five years to reapply, and faces Article 5. A subject dragged in by its overlord keeps its membership. A war on a member's subject country expels the attacker but does not invoke Article 5; nor does a war for its unincorporated overseas land only. Design liberty: the real treaty has no expulsion clause.

To check in a launch: (1) error.log at load; (2) as a NATO member, start a play on another member: event 6 appears, withdrawing ends the play; (3) let it reach war: within a month the attacker is out, events 7 and 8 fire, the status line shows Article 5; (4) the button joins the victim's side of that war only, and the call ends within a month of the peace; (5) a colonial revolt invokes nothing. (6) a member that stays out for five months is charged once, a member that joined is not; (7) check that `any_scope_initiator_ally` still lists backers once the war runs, by joining a member's attack on another. Screens: events 6 to 10, the NATO entry's text and button tooltip.

## The IMF (third slice, branch `feat/intl-orgs-imf`, stacked on `feat/intl-orgs-nato`)

| JE | What |
|---|---|
| `je_cwp_imf` | The Fund, active from the start with the 29 members of its 27 December 1945 inaugural that exist in 1946 (the USSR attended Bretton Woods but never ratified). Votes weighted by quota, approximated as `cwp_io_economic_weight` plus 2.5 basic votes; ordinary decisions by 51% of the weighted votes cast. Buttons: request a stand-by arrangement, withdraw (AI only after turning to the eastern camp, as Poland 1950, Czechoslovakia 1954, Cuba 1964 did). |
| `je_cwp_imf_admission` | Membership votes, applicants from `cwp_imf_apply_decision` (council republics are not offered it). |
| `je_cwp_imf_loan` | A stand-by arrangement for a member in default, with debt at 40% of its ceiling (or stuck above 20%, see `foreign-debt.md`, part 5) or under a year from bankruptcy. If the weighted vote passes, the borrower gets 2% of its GDP (`cwp_imf_standby_amount`) in four half-yearly parts, repaid over five years, and a programme. Granted in the third month unless one of the five largest members votes no (see `foreign-debt.md`, part 3). |
| `je_cwp_imf_programme` | Country JE on the borrower, **conditions, not a bar**: conditionality (welfare halved, lower government and military wages, cheaper credit) while it runs. Completed after the two-year review if out of default, with debt under a quarter of the ceiling or with all four parts paid and home debt lower than at the start (the home lenders offer a settlement the country can refuse, see `foreign-debt.md`, part 5, or credit restored for five years); suspended if still in default after the grace year (dearer credit, prestige loss); otherwise expires after five years. No leaving the Fund meanwhile. |

Not yet: quota reviews; the World Bank.

## The OAS (23 December 2026, untested in game)

| JE | What |
|---|---|
| `je_cwp_oas` | Founded by decision (`cwp_oas_found_decision`: a major power in the Americas, at peace, with ten independent American states above poor relations). Membership is open to every independent American state (`cwp_oas_join_decision`); the AI stays out while its bloc is led from outside the hemisphere, as Canada did. Members get +3 prestige and +5% trade advantage. |
| `je_cwp_oas_suspension` | The OAS's own mechanic: a member that has become a council republic can be suspended by two thirds in a three-month vote (Cuba, 1962). It loses its seat, 15% trade advantage and 5% prestige, and returns when it is no longer a council republic. A country cannot leave while its suspension is being voted on, and council republics are not invited at the founding. Endings `oas_suspension`: `suspended`, `kept`. |

The AI votes in script with a visible reason (`cwp_oas_weigh`, `cwp_oas_reason`), as in the Security Council. Files: `cwp_oas_*` in scripted_effects, scripted_triggers, scripted_buttons, decisions, customizable_localization, events and loc; `common/journal_entries/cwp_intl_org_oas.txt`. Check: founded by the late 1940s in most runs, a council-republic member is suspended in most but not all cases, and it returns after a change of government.

## Not ported from master, and why

- The GUI panels (`gui/international_panel.gui`, `un_panel.gui`, the `information_panel_bar.gui` overwrite) and the scripted GUIs that rebuilt lists while open: 1.5 GUI overwrites, forbidden by R9. The 2026 tab is new files only.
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
- [imf.md](imf.md): the International Monetary Fund (`imf`): quotas, loans, arrears
- [un-package-deals.md](un-package-deals.md): package deals on UN admissions, bloc discipline

## Next slices

Built in December 2026: the tab, and every organization in the table above. Still open from the design: France's half-way status in NATO.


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

- The UN admitted nobody in 14 years: some permanent member vetoed every applicant. Fixed: the ideology veto now applies only to applicants already inside a rival power bloc, and each failed application makes a veto less likely (`cwp_un_rejections` since December 2026), a stand-in for the 1955 package deal that broke the real deadlock.
- No NATO conference was called (USA and USSR relations never fell to "cold"). The threat condition is now "no better than neutral" toward an eastern-camp bloc leader.
- The IMF grew from 29 to 46 members by 1960; a stand-by programme ran.

## Power blocs: the Western camp (branch `fix/west-bloc-cohesion`)

Observer run 47f9aa90e (1946-1952): Denmark, Norway, the Netherlands, Portugal and Italy left the USA's `WEST_BLOC` in 1946, Belgium joined another bloc in 1949, and by 1952 the bloc was the USA, Cuba and Mexico. The 1946.9.1 save shows the cause: `WEST_BLOC` cohesion 30 against the Eastern bloc's 91. Its identity was `identity_ideological_union`, whose cohesion subtracts the worst government-type progressiveness gap between members (constitutional monarchies and a presidential republic) and 2 per member, and the AI leaves a bloc when the `invite_to_power_bloc` acceptance score falls below `LEAVE_POWER_BLOC_SCORE_THRESHOLD` (-100), where low cohesion counts 1.5 times.

Fix: `WEST_BLOC` is now an `identity_military_treaty_organization` with `principle_defensive_cooperation_2` (kept: `principle_foreign_investment_1`). Its cohesion comes from the leader's share of the bloc's power projection, which for the USA is overwhelming, minus infamy, poor relations and national-militia members. The Eastern bloc stays an ideological union: its members share the council-republic form, so that identity fits it. NATO itself remains a separate journal entry on top of the camp.

## Wording (Jack, 2026-11-18)

Player-visible names and prose use terms from the literature, or plain description; no invented terms or invented quotations. Event flavour lines quote the founding texts (UN Charter preamble and Article 4, North Atlantic Treaty Article 5, the Warsaw and Brussels treaty titles, IMF Articles of Agreement Article I) or state the rule plainly. IMF terms follow Fund usage: stand-by arrangement, Fund-supported program, conditionality, program off track. Loc uses American spelling except in verbatim official titles.
