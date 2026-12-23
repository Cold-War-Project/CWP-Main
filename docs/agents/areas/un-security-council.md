# The United Nations Security Council

Built 23 December 2026 in Jack's sprint, on the organizations window (intl-orgs.md). **Untested in game.** Two plans were drafted independently and merged. Nothing lands until Jack has seen it.

## What it does

A war of one government on another can be brought before the Council. Eleven members vote within five weeks: the permanent members and bloc leaders in the first week, the rest in the third. Seven votes in favor are needed and a permanent member voting against blocks it. After a veto, a country that voted in favor can take the case to the General Assembly, where two thirds of those voting decide.

If the resolution is adopted, the attacker loses prestige and war support while the war lasts, and members can send a contingent (join the war on the defender's side). The Assembly's version is weaker.

| Role | What the player does |
|---|---|
| Attacked | Event at the start of the war: bring it to the Council, or not. Can offer aid to elected members outside both camps |
| Attacker | Votes if on the Council (and vetoes if permanent). Can make the same offer |
| Permanent member | Votes. May stay away over China's seat, losing vote and veto for at least six months |
| Elected member | Votes; may be offered aid for the vote |
| Any member | Can bring a pending war to the Council, vote in the Assembly, send a contingent, stand for a seat |

## Files

| File | Holds |
|---|---|
| `common/scripted_effects/cwp_unsc_effects.txt` | everything that runs; the state layout is in its header |
| `common/scripted_triggers/cwp_unsc_triggers.txt` | which wars count (`cwp_unsc_play_is_aggression`), who may vote, file, volunteer |
| `common/journal_entries/cwp_unsc.txt` | `je_cwp_unsc_case`, shown while a case is open |
| `common/scripted_buttons/cwp_unsc_buttons.txt`, `events/cwp_intl_orgs/cwp_unsc_events.txt` | player choices |
| `common/customizable_localization/cwp_unsc_reasons.txt` | the reason shown on each flag |
| `je_cwp_un` | weekly and monthly pulses, and the buttons for filing, contingents, candidacy and absence |

Shared files touched: `zz_vanilla_script_values.txt` (one line in `war_support_from_journal_entries`).

## Design notes

- **The Council is an organization of the template** (`ORG = unsc`), so votes, lists and the veto check are shared. A permanent member that stays away loses `cwp_io_member_unsc`, and with it the vote. That is how a case like Korea in 1950 can pass without a script.
- **The AI votes in script, not through button weights.** `cwp_unsc_weigh` picks one reason, the first rule that fits (party to the war, at war, subject, ally, bloc, bloc leader's vote, same Cold War camp as one side, aid accepted, relations, outside both camps, the Charter). `cwp_unsc_vote_on_reason` votes on it with some chance. The window shows the same reason on each flag, so the player reads what moved the vote.
- **One case at a time**, and 30 days between them. A war is noted once per attacker and defender until the defender is at peace. Both parties can use the case entry even outside the UN. A player who is attacked has 30 days to answer before friends file the complaint, and can keep the war out of the UN.
- **Not covered on purpose:** revolutions, secessions, wars between overlord and subject, and `dp_make_dominion` (the Indochina and Indonesia wars at the start). Reunification wars (`dp_cwp_tmpl_reunification`) do count.
- **Elected seats** run two years; half of the first six run one year. Regions: two each for the Americas and Europe before the rest, candidates first. At 100 UN members the Council grows to 15 seats and nine votes, on the condition, not on a date. The nine votes apply once the new seats are filled, and neither the size nor the members change during a case.
- **Contingents** are capped at eight, and the AI never sends one against a permanent member or into a war that a permanent member fights on the other side. Nobody can send one against its own ally.

## Starting shares to tune (guesses)

| Measure | Range |
|---|---|
| At least one resolution adopted by 1960, Council or Assembly | 40 to 70% of runs |
| Cases that meet a veto | 40 to 65% |
| A permanent member stays away at least once by 1960 | 25 to 50% of runs |
| Adopted cases with a contingent | 40 to 70% |

Endings are counted as `unsc_case` (`council`, `assembly`, `assembly_failed`, `vetoed`, `failed`, `lapsed`), as `info` rows in `outcome-targets.tsv`.

## Check in a launch

1. No new error lines after a year; `on_weekly_pulse` of `je_cwp_un` fires once a week.
2. A Council exists within a week, in a new game and in a 0.3.0 save (UN page, two seat rows).
3. Start a war on a neutral neighbor: the event to the country attacked, the case entry, votes in week 1 and 3, the result in week 5.
4. Hover a flag that has voted: the reason shows. Status lines fit.
5. As the Soviet Union, veto; then the Assembly vote runs.
6. Send a contingent: we join the war on the right side, and prestige and wages end with the war.
7. War support shows the "Named as the aggressor" line, about -1 a week from the Council, half from the Assembly.
