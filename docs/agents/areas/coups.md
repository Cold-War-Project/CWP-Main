# The worldwide coup system (`cwp_coup.*`, `je_cwp_coup`)

Prefix `cwp_coup_`. Built 2 December 2026 on vanilla's revived coup pipeline (branch `feat/cold-war-coups`); **rebuilt 3 December 2026 as a DLC-free system** of its own (branch `feat/coups-no-dlc`, worktree `~/forge/worktrees/coups-nodlc`) from a judged plan (two plans, one judge). Jack (3 Dec 2026): "Coups are too important to leave to DLC content ... take what vanilla does, add our own spin ... make it meaningfully transformative enough that we can ship it without the DLC requirement." Jack's earlier decisions (2 Dec 2026): coups work globally, and the player's own country can be couped, as in vanilla.

Outcomes come from game values only: the plotter's `commander_coup_strength` against the country's `country_coup_resistance` (bars and roll), the officers' grievance (`cwp_coup_pressure`), the evidence the government's services gather, and the choices of the government, the new rulers, the sponsor and the camp leaders. Nothing is gated by date, tag or region.

## Home coups (task 17, 24 Dec 2026, branch feat/coup-variants, not run in game)

Jack's rulings of 19 and 21 Dec 2026 on the judged redesign: the cause is visible before a coup and the consequence after it. Where older sections below disagree, this one wins.

### Coup risk before a plot

`cwp_coup_risk_update` (`common/scripted_effects/cwp_coup_risk_effects.txt`) runs monthly from `cwp_coup_risk_pulse`. It reads `cwp_coup_pressure` once (after the cheap gate `cwp_coup_risk_gate`) and stores `cwp_coup_pressure_now` and the tier `cwp_coup_risk`: 1 elevated (pressure 2), 2 high (3), 3 imminent (6). Every country carries the variables; only a player gets `je_cwp_coup_risk`: the kind of coup in the title (`cwp_coup_variant`), the tier in the status line, no buttons, and three condition lists.

- **The danger passes:** no channel has been open for 6 months in a row (`cwp_coup_calm_months`), or concessions or a recent plot hold the officers back.
- **Civilian control** (the reward): no cause, legitimacy 60, army approval 0, a civilian ruler, a security service, administration 3. Gives `cwp_coup_civilian_control` for 10 years: coup resistance +2, legitimacy +5, pressure -1.
- **A plot forms:** pressure 3, an officer able to lead, a warning ignored, and the monthly roll.

The coup pressure in the text has a tooltip with one line per term (`cwp_coup_term_*`, `common/customizable_localization/cwp_coup_risk_custom_loc.txt`). **Change it together with `cwp_coup_pressure`.**

`cwp_coup.10` is now the warning, not the plot. Cabinet seats or a first raise end the danger for a year, as before. Otherwise `cwp_coup_warned` (2 years) lets the monthly roll open the plot (`cwp_coup_open_domestic_plot`), which picks its leader again. A second raise still slows that plot by 0.5 a week. A player sees the risk entry for a month before any warning.

**Reform courses.** While `je_cwp_ebloc_perestroika` is open, `cwp_coup_risk_gate` is shut and the risk entry closes: the plot there is the hardliners' putsch, which an ordinary plot would otherwise displace (under way, then on cooldown).

**One question about the leader at a time.** While the party decides about its leader (`cwp_line_leadership_contested`: the leadership struggle `je_cwp_line_struggle` or the leadership coup `je_cwp_party_coup`, its last event included), `cwp_coup_risk_gate`, `cwp_coup_can_be_sponsored` and `cwp_self_coup_possible` are shut, the hardliners' putsch waits and the risk entry closes; it can open again afterwards. In turn neither of the two opens during a plot, a self-coup, a purge, a succession struggle (`je_cwp_ebloc_succession`) or a reform course. A plot that another module still opens by script ends the struggle as overtaken, the leadership coup as void, and a vote of the Politburo answered after somebody else took over seats nobody.

**A foreign operation that lands on an open warning** (the country counts as under way, so `coup_sponsor` is set and nothing opens): letting the officers go on, or a second raise, opens the plot at once under the marked officer (`cwp_coup_ignore_warning`). Seats or a first raise end the operation together with the warning, and the hook `cwp_coup_on_uncovered` reports it. `cwp_coup_sponsor_pulse` (monthly, only countries carrying `coup_sponsor`) fires the same hook and removes the variable when its plot vanished without an ending.

**Channel 3, divided officers** (`cwp_coup_divided_army`): a coup in the last ten years, an officer still rules, an army with weight, a discredited government. Rival officers below neutral loyalty can plot. Before this, a junta could fall only through channel 1.

**Communist states** are no longer excluded. A communist party-state never counts the left term. It takes -1, or -5 when the party controls the army (`cwp_coup_party_control`: not a new state, secret police or home affairs 3, administration 2).

**A covert backer** does not show in the title: kind 2 needs `cwp_coup_foreign_backing_known` or the announcement `cwp_coup.11`; a palace coup turns into kind 2 when the backer is suspected.

**Foreign sponsors** need pressure 2 (`cwp_coup_can_be_sponsored`), not 3; at 0 or 1 nobody can be bought (Jack, Q1).

### Variants

`cwp_coup_variant` is set when a plot opens (`cwp_coup_set_variant`; the risk entry previews it monthly). First match wins. It picks the journal entry's title, its last sentence, the two bar labels (`common/customizable_localization/cwp_coup_plot_custom_loc.txt`) and the event after a success (`cwp_coup_new_rulers_decide`). `cwp_coup_clear_vars` removes it. A takeover that comes neither from the roll nor while `je_cwp_coup` runs (a foreign landing that calls `cwp_coup_succeed`) forgets the risk entry's preview first, so it always leads to `cwp_coup.1` and records the old order.

| Value | Kind | Opens when | After a success |
|---|---|---|---|
| 8 | hardliners' putsch | the Eastern Bloc entry opens it (`cwp_ebloc_putsch_var`); text only | `cwp_coup.1` |
| 2 | foreign-backed | `cwp_coup.11` announced it, or the backing is suspected | `cwp_coup.1`, then `cwp_coup.6`: the patron's camp, an own course, or the other camp. Relations, obligation and leverage only; no bloc is forced |
| 3 | counter-coup | a coup within ten years and officers still rule, or the groups they removed have 10% clout outside the government (`cwp_coup_old_order_waits`). The evidence bar starts at 25 | restoration (`cwp_coup_restoration`): `cwp_coup_order.1`; rival officers: `cwp_coup_order.2` |
| 6 | officers' revolution | `cwp_coup_variant_revolution` | `cwp_coup_order.3`: the form of state always changes, with land reform, state industry or positive neutralism; in a party-state the party's monopoly ends or the officers take the party over |
| 4 | constitutional crisis | its own entry, not a plot: see "Constitutional crisis"; the value is not used in `cwp_coup_variant` | `cwp_crisis.4` or `.5` |
| 1 | palace coup | otherwise | `cwp_coup.1`; in a party-state option f keeps the party |

**The old order.** `cwp_coup_record_old_order` stores six law types in variables (`cwp_coup_old_governance`, `_power`, `_speech`, `_security`, `_economy`, `_land`; 20 years) and marks the groups in government with `cwp_coup_old_order`, before the takeover. A counter-coup does not overwrite the record. `cwp_coup_order.1` restores the constitution (four laws), everything, or only the ministers. A restored monarchy brings the exiled monarch home through the crown system. A realm of the shared crown returns to it (`cwp_coup_old_shared_crown`), if the crown country is still a monarchy.

**Autocracy and a parliamentary republic exclude each other** (`disallowing_laws`). Script never activates one next to the other: `cwp_coup_activate_autocracy` moves a parliamentary republic to a presidential one first, and the restorations order the two laws accordingly. Use the helper for any new regime that brings autocracy.

**The new order.** Each choice leaves one named five-year modifier (`cwp_coup_strongman` to `cwp_coup_changed_sides` in `cwp_coup_modifiers.txt`). AI countries get a matching strategy (`cwp_coup_ai_course`); whether the engine keeps a scripted strategy for long is not verified.

**Test events:** `event cwp_coup_order.91` restoration, `.92` rival officers, `.93` revolution, `.94` palace coup, `.95` backed by the leader of the Western camp. Each makes the leader of the Armed Forces win at once; the new rulers' event comes the next day.

### Leadership coup in a party-state

`je_cwp_party_coup` "Conspiracy in the Politburo" (kind 5; `je_cwp_line_struggle` is "The Leadership Struggle"; files `cwp_party_coup_*`). For communist party-states only (`cwp_coup_communist_party_state`), at peace, with no other plot, purge or self-coup, no `je_cwp_ebloc_perestroika` (the hardliners' putsch stays there), no `je_cwp_ebloc_succession`, and none for eight years after a leadership struggle (`cwp_line_recent`). It has its own motive, `cwp_party_coup_pressure`, because party control takes 5 off `cwp_coup_pressure`: a leader in office for less than 3 years +2, unpopular +1/+2, legitimacy below 50 +1, a discredited government +1, Armed Forces or Bureaucrats below 0 approval +1 each, a revered leader -2. From 3 points a conspiracy forms with a chance of 3% a month, from 5 with 6%.

Two bars and no buttons. Six beats (`cwp_party_coup.11`-`.16`) move them like the beats of a military plot. The rival is the leader of the strongest other group in the government. At 100 the Politburo votes (`.1`): the leader accepts, appeals to the Central Committee, or calls in the security troops (the army decides). When the security bar fills, the group is exposed (`.2`). A leader who falls is replaced by the rival; no law changes. If the leader dies, retires or is replaced first, or the rival becomes ruler by another road, the entry closes as void: the marker of the leader (`cwp_party_coup_leader`) stands still while it runs. A month later the new leadership chooses its course (`.3`): condemn, purge or silence. If the leader or the rival is gone when the vote is answered, nobody is seated, the ending is void and `.3` does not come.

**Succession entry.** `je_cwp_ebloc_succession` tells a natural death or an ordinary departure, not a coup. It and the leadership coup never run together, and a leader removed by the vote settles the question: `cwp_party_coup_leader_falls` sets `cwp_ebloc_succession_cooldown_var` (15 years) and `cwp_ebloc_succession_settled_var`, as the leadership struggle does. So no secret speech follows a leadership coup; condemning the predecessor is `.3` a. A leader who dies while the conspiracy runs ends it as void, and the succession entry can open.

**Test event:** `event cwp_party_coup.90` opens the entry.

### Self-coup

`je_cwp_self_coup` "State of Emergency" (kind 7; files `cwp_self_coup_*`). A player starts it with the decision `cwp_self_coup_decision` "Suspend the Constitution"; an AI ruler from the yearly `cwp_self_coup_ai_pulse` (12% a year, only with a motive: an authoritarian ruler, or an officer in office at legitimacy below 30).

Shown in a sovereign republic with an elected parliament that is not a long-established democracy. Possible at peace, with no plot under way, Armed Forces approval 5 or more, a crisis to invoke (legitimacy below 50, radicals 10%, default, a lost war or a communist insurgency), and no self-coup in ten years. A one-party state without a franchise has no parliament to suspend, so it does not qualify; a communist state with elections does.

Two bars, no buttons, seven beats (`cwp_self_coup.11`-`.17`). Emergency Powers at 100: a new constitution (`.1`: personal rule, a party of the state, or guided democracy). The old order is recorded and the coup trap opens, so a counter-coup can restore it; the distribution of power is the one from before the emergency (`cwp_self_coup_old_power`), because abolishing elections can win it. For 120 days after the entry closes (`cwp_self_coup_rolling`, its last event can stay open) no plot, constitutional crisis, leadership coup or leadership struggle opens. Constitutional Resistance at 100 (`.2`): the ruler resigns, repeals the decrees, or sends in the army (40%, or 54% with a very loyal army; else the ruler falls). A simulation with even choices gives about 60% powers, 40% resistance, after about 13 months (elections left out: a lost one moves some runs from powers to resistance).

**No free exit.** Elections still take place, and the entry says so. Another ruler in office, by election or a new government, is a visible ending ("The ruler leaves office"): `constitution_held` and `cwp_self_coup_humiliated` (legitimacy -15) for 5 years, as for repealing the decrees. A law that abolishes elections under the same ruler counts as powers won, with the coup trap. Void is only a military coup in the meantime (`cwp_self_coup_overthrown`, set by `cwp_coup_succeed`), no ruler at all, or a new ruler without elections. If every group of weight governs, a fallen ruler is replaced by the leader of the strongest group that is neither the ruler's nor the Armed Forces.

**Test event:** `event cwp_self_coup.90` starts it whatever the conditions.

### Constitutional crisis

`je_cwp_constitutional_crisis` (kind 4; files `cwp_crisis_*`, events `cwp_crisis.*`): a head of state tries to dismiss the head of government (Pakistan 1953, Iran 1953, Greece 1965). It is not a military plot: no plotter, no `je_cwp_coup`, no bars, no buttons.

**Who.** Two people of different interest groups, the head of government in the cabinet for a party (`cwp_crisis_find_actors`). `cwp_crisis_form` 1: a monarch or governor-general who reigns while the prime minister holds the ruler slot. 2: a monarch who governs, against the leader of the strongest other party in the cabinet. 3: a president, against the leader of the strongest cabinet party, if it has more clout than the president's own group; the texts call this person that and claim no parliamentary majority. The head of government is never an Armed Forces man: a general would return as the new premier. Parliamentary republics are out (the ceremonial president has no character), as are long-established democracies, Japan's symbol emperor and party-states.

**When.** Yearly, cheap gate first (`cwp_crisis_can_open`): peace, legitimacy below 50, elections, no other coup entry, no institutional or royal question open. Then a roll of 8%, and only then the search for the two people. The army must not approve of the government (approval below 5), and something must be at stake: a nationalization program, a bill the head of state's group opposes and the head of government's does not, a foreign camp leader owning 10% of the economy against a nationalist or socialist head of government, or disaffected officers outside the cabinet. Not again for 10 years (5 after a withdrawn decree).

**Three acts.** `.1` choose a side or have the decree withdrawn; the side decides every later option. If one of the two has left office before the answer, no crisis begins. `.2` (55 days) the dismissal is obeyed or defied, at the chance shown. Two of `.11`-`.15`, 85 days apart. `.3` the last act. `.4` or `.5` the settlement. Five supporters (decree, army, street, parties, business) stand at -1 (head of state), 0 or 1. Their base is read live from approval, popularity and the coalition; events move them by steps, and `cwp_crisis_push` cuts the stored steps to the limit, so a step always starts from the standing shown. **All five** on one side end the crisis at once, but only after a street event has been answered and before the last act (`cwp_crisis_can_end_early`). Otherwise the last act rolls at 50% plus 4 points per step of the balance. Foreign money (`coup_sponsor`) counts two steps against the head of government. Tanks or a referendum add 8 points if the army or the street is with you, and take 8 if not.

**Endings.** Each hard ending has one winner's modifier (5 years) if the player backed the winner; a player who backed the loser gets `cwp_crisis_defeat` instead (legitimacy -10, authority -10%, coup resistance -1). The mild ending is open only to the winner's backer.

| Winner | Option | What the winner's backer gets | Price |
|---|---|---|---|
| Head of state | personal rule (a crown loses the Constitutional Monarchy amendment, others get oligarchy) | authority +25%, law success +10% | legitimacy -5, coup resistance -1, counts as a coup (trap 10 years) |
| | a general runs the cabinet | authority +15%, a content army | the same, no law bonus |
| | elections, interim cabinet (3 years) | authority +10% | legitimacy -5, the loser's group resents it, a sponsor gets nothing |
| Head of government | powers cut: abdication (reigning monarch), new governor-general, crown without powers (ruling monarch), ceremonial presidency | legitimacy +10, law success +5% | authority -10%, coup resistance -1, army and head of state's group resent it |
| | republic, or in a republic the winner becomes president | legitimacy +5, law success +15% | prestige -5%, coup resistance -2, the same two groups |
| | reconciliation (3 years) | legitimacy +5, coup resistance +1 | authority -5%, the winner's own group resents it |

*Compromise:* neutral cabinet and elections, open at a balance of -2 to 2 or with a mediator; legitimacy +5, law success -20%, authority -5% for 2 years. *One leaves office:* legitimacy -10 for 3 years, so reshuffling the prime minister away is no free exit. The two that count as a coup record the old order, raise `cwp_coup_count` and fire `cwp_coup_on_succeeded` with or without a sponsor; they do not call `cwp_coup_wave_check`. `cwp_coup_old_crown_amendment` marks a crown that lost its amendment, not its law: `cwp_coup_restore_constitution` then restores the amendment, and `cwp_crisis.8` seats a prime minister.

**Foreign money.** The country whose companies are nationalized, or a camp leader owning 10%, gets `cwp_crisis.20`: finance, mediate or stay out. The entry counts as `cwp_coup_is_under_way`, so a plot cannot open beside it and an operation that lands now joins it through `coup_sponsor`. The hooks `cwp_coup_on_succeeded`, `_failed` and `_uncovered` fire for a crisis with a sponsor. Each sponsor is settled once: `cwp_crisis_settle_coup` (`_succeeded`, reward and terms), `cwp_crisis_sponsor_loses` (`_failed`, exposed) or `cwp_crisis_sponsor_leaves` (`_uncovered`: embassy closed, compromise, elections, withdrawn decree). `cwp_coup_is_under_way` also covers the open first event (`cwp_crisis_pending`) and the open settlement (`cwp_crisis_rolling`), 100 days each, so the monthly sponsor pulse cannot take the sponsor away early. Anything that polls `je_cwp_coup` to follow its operation should accept `je_cwp_constitutional_crisis` too, and must reach the bars with `je:je_cwp_coup ?=`.

**Odds for good play** (exact solution of the real beats and steps, supporters' base held still, best option each time): neutral start 68% for the head of state, 66% for the head of government; average over 36 starts 70% and 66%; with foreign money 75% and 60%.

**Expected AI endings** (Monte Carlo of the real AI weights; the starting positions, 25% foreign money and 3% lost office per step are guesses): head of state 47%, head of government 35%, compromise 12%, one leaves office 6%, 5.6 popups. The AI has the decree withdrawn in about one case in eight. About 20 of the 1946 countries can qualify by constitution, plus later kingdoms, realms and presidential republics; how many crises a run has is not measured (guess: 5-6 by 1991).

**Knobs:** the 8% in `cwp_crisis_pulse`, legitimacy 50, the 4 points per step and the 8 of the last act (`cwp_crisis_values.txt`; both are written out in the tooltips), the steps in the events.

**Test events:** `event cwp_crisis.90` opens a crisis if the country has two such people, `.91` lets the leader of the Western camp pay, `.92` brings the next step with the next month.

**Check in game:** Iran 1946 with `.90`: names, titles and the quarrel in the text; the two condition lists; the status line on one line. Personal rule in Iran makes the Shah the ruler; the ceremonial settlement in Egypt or Iraq makes the prime minister the ruler (`cwp_crisis.8`, three days later) and leaves the monarch on the throne; after personal rule in Iran, a restoring counter-coup makes a prime minister the ruler again; the republic settlement seats the prime minister and exiles the monarch. `set_character_as_ruler` in a parliamentary crown keeps its choice after a cabinet change. No modifier stays after the end.

**Not built:** Parliamentary republics, a crisis with a constitutional court, regional text.

### Coup wave

`cwp_coup_wave_check` runs only when a coup succeeds. It marks the country (`cwp_coup_wave_mark` 2 years, `cwp_coup_wave_past` 12 years) and looks at each area it lies in (Africa, Middle East, Latin America, Asia: `cwp_coup_wave_triggers.txt`). A wave starts when **four countries** of the area had a coup in the last two years **and that is three times the area's own rate** of the ten years before (recent >= 0.6 x older countries). Then every independent country of the area carries `cwp_coup_wave` for 3 years: +1 in `cwp_coup_pressure`, except in consolidated democracies. **It cannot feed itself:** coups during a wave do not renew it, they count as ordinary from then on (which raises the bar), and the area has no other wave for 12 years from its start (`cwp_coup_wave_pause_<area>`, global).

A player there gets `je_cwp_coup_wave` with one event (`cwp_coup_wave.1`) and, if no coup comes, legitimacy and prestige for 5 years. A country whose own coup is part of the wave gets no entry. Not counted: palace coups that another module runs without `cwp_coup_succeed`. **Test event:** `event cwp_coup_wave.90`.

Simulated at the target rates of 1960-79 (coups a year: Africa 2-3, Latin America 1.25, Asia 0.8, Middle East 0.6; a third of the countries has 60% of the coups; the wave raises the rate by 35%, a guess):

| Area | Share of time in a wave | Waves in 40 years |
|---|---|---|
| Africa | 11-12% | 1.4-1.6 |
| Latin America | 17% | 2.2 |
| Asia | 14% | 1.8 |
| Middle East | 9% | 1.2 |

Without the comparison to the usual rate (and a pause of nine years) the shares are 10-34%; the first version (three in four years, renewed by each coup) was permanent. The number of waves with and without the added pressure is the same, so nothing feeds back. Knobs: the count (5 instead of 4 brings Asia and the Middle East to 3-8%), the factor 0.6, the pause.

### Foreign operations: open points with the espionage branch

Every name in the seam holds. Three things belong to that branch and are only noted here:

- **Head start.** The preparations now start at 30, not 10. Espionage adds 5-90 on top (at its next monthly pulse, not a day after the opening), so a head start of 70 means a strike within a week. Simulated strikes by head start (suspicion as evidence 20): 5: 49%, 15: 57%, 30: 68%, 45: 81%, 60: 92%. Cap it at 45, or subtract 20.
- **The pressure floor.** `cwp_spy_can_coup` and `cwp_spy_launch_coup` should test `cwp_coup_can_be_sponsored` (or at least `cwp_coup_pressure >= 2` and no `cwp_coup_cooldown`): money lowers the grievance a plot needs, it does not replace it.
- **Joining a warning** that the government then buys off ends the operation at once: `cwp_coup_on_uncovered` fires with `coup_sponsor` still set, so the two months' wait is not needed.

### Frequency

Old roll per qualifying month: 13.0% (pressure 3-5) or 23.1% (6+), and the plot opened at once. Now two steps: warning 25% or 50%, then plot 25% or 40%. A simulation with the assumptions of "Frequency arithmetic" below (p = 0.35 a year, 30% bought off) gives plot entries per qualifying country and year:

| Pressure | Before | Now |
|---|---|---|
| 3-5 | 0.151 | 0.158 |
| 6+ | 0.215 | 0.214 |

Channel 3 adds perhaps 5 to 10 qualifying countries in 1960-79, about 1 more plot a year worldwide (a guess, not measured). Runs so far undershoot the target of 4-7 successes a year, so the direction is right. Knobs: the four chances in `cwp_coup_risk_roll`.

**How plots end.** A Monte Carlo of the real pool, sizes and AI weights (20,000 plots; assumed: 50% of plotters stronger than the resistance, 70% of countries with a security service, the AI rotates the commands once in 80% of plots and arrests at evidence 75; without the "loyal again" term, which adds collapses):

| Ending | Simulated | Plotter stronger / weaker | Target range (`outcome-targets.tsv`) |
|---|---|---|---|
| Officers strike | 43% (won perhaps 21-24%) | 73% / 13% | won 20-30, lost 15-25 |
| Uncovered | 22% | 17% / 27% | 15-25 |
| Collapsed | 31% | 8% / 52% | 20-30 |
| Timeout (3 years) | 5% | 2% / 8% | 5-15 |

- Length 17.5 months, 4.6 beats. With the warning before and the ending after it, a plot costs a player 6 to 7 popups (it was about 13).
- A security service: uncovered 30% instead of 5%, strike 41% instead of 48%. Suspected or not, a sponsor: strike 53%. Evidence 25 at the start (counter-coup): strike 35%, uncovered 36%.
- A player who always picks the option best for the bars: strike 32% against a stronger plotter, 4% against a weaker one.
- **The unknown is the share of stronger plotters.** A candidate needs 0.9 times the resistance, so it may well be above half: at 70% the strike share is 55% and the rest 19 / 22 / 4. Read it from a run before tuning. Resistance added after the opening (Rotate the Commands +1, a patron's guarantee +2, legitimacy) turns the drift around.
- Yearly rate: an uncovered, collapsed or timed-out plot holds the officers back for 1 year, not 2, because a plot lasts longer than the old 8 months. The simulation of the table above with these endings gives 0.17 plots a year per qualifying country in the base tier and 0.22 in the high tier (0.16 and 0.21 with the 19 months and 47% strikes assumed before).

## The design: two bars, beats and two levers

`je_cwp_coup` "Military Conspiracy" (`common/journal_entries/cwp_coup.txt`) is pattern 12 with two sides ([je-design-patterns.md](../je-design-patterns.md)): a race between two hidden continuous quantities, modelled on vanilla `je_ip4_coup` with the Ryukyu rivalry's cross-bar read.

- **`cwp_coup_plot_bar`** (`default_bad`, start 30): a small drift of +0.5 a week, **+0.3 more when the plotter is stronger than our coup resistance, 0.3 less when not** (`cwp_coup_plotter_stronger`: this is what "The odds favor ..." in the entry stands for); foreign money +0.25 (labelled "unexplained funds" until the government suspects foreign backing, `cwp_coup_foreign_backing_known`), a second raise at the warning -0.25, foreign backing withdrawn -1.5, a plotter who is loyal again -1.5. The label follows the kind of coup (`cwp_coup_plot_side`).
- **`cwp_coup_evidence_bar`** (`default_green`, start 0; 25 a day later for a counter-coup): +0.25 a week, +0.25 with a security service, foreign money +0.1. Label: `cwp_coup_gov_side`.
- **Beats** (24 Dec 2026, `cwp_coup_draw_beat`, `common/scripted_effects/cwp_coup_beat_effects.txt`): each month with no beat in the last 115 days, 85% draw one of 20 (`cwp_coup.14`-`.17`, `cwp_coup_beat.1`-`.16`), none twice in a plot. Each has two or three options that move the bars by 4 to 24; from the third beat on (`cwp_coup_plot_is_late`) by half as much again, with its own tooltip (`LATE_KEY`, `LATE_VALUE` of `cwp_coup_move_bar`). The plotter's strength against our coup resistance, pressure 6, a discredited government, a security service, the loyalty board and an informant change the weights; the journal entry lists what holds now (`cwp_coup_tilt_*`: change together). Beats 14 and 15 are for counter-coups only, 16 for the officers' revolution. The old buttons live on here: the loyalty board (.2), the officers' pay (.5, `cwp_coup_pay_officers`, so the two-raise rule holds) and the appeal to the patron (.4, which fires `cwp_coup.19`). AI countries pick by `ai_chance`, unseen.
- **Outcomes**, in order (a tie goes to the officers): plot 100 with the plotter still here (a `golpista_var` character not in exile): the officers move (`cwp_coup_strike_now`; a plotter who died or left that week makes it a collapse instead); evidence 100: the plot is uncovered (`cwp_coup.12`, where a public trial proves a sponsor); plot 5 or lower or plotter gone: the plot collapses (`cwp_coup.12` if the plotter is still here); timeout 1095 days: as a collapse; hidden: the plot already resolved elsewhere (`cwp_coup_resolved` / `cwp_coup_rolling`, see `cwp_coup_plot_live`), or the plotting group is gone or secessionist.
- **Buttons** (`common/scripted_buttons/cwp_coup_buttons.txt`): *Rotate the Commands* (the plotter holds a command, once per plot; authority -5% for 12 months, coup resistance +1, Armed Forces grievance, plot -18); *Arrest the Ringleaders* (evidence 50 or more; authority -10% for 12 months; evidence 90: arrested, 70: 75/25, else 50/50, a plot at 80 or more moves one tier down; failure means the officers strike at once with vanilla's `modifier_preempetive_coup`; the AI waits for 75). The third lever is vanilla's: exiling, retiring or arranging an accident for the plotter makes him strike at once (`character_execute_immediate_coup`).
- **Two-tier exposure.** *Suspected* (`cwp_coup_suspect_sponsor`): relations with the sponsor -20, status line "foreign backing suspected"; no infamy, does not use up the one-time proof. *Proven* (`cwp_coup_expose_sponsor`): `cwp_coup.4` to the sponsor (deny: infamy by rank, x1.5 after false assurances; acknowledge: prestige malus, the pact broken), the target gets `cwp_coup_backlash_west` (communist appeal +15%) or `_east` (-15%) for 5 years, `cwp_coup_exposed_by` (10 years), vanilla's `catalyst_orchestrate_coup_failed`, and the hook `cwp_coup_on_exposed`. Tiers: coup crushed with evidence 50+ when the officers moved: proven, else suspected; public trial in `.12` after the plot was uncovered or with evidence 50+: proven, else suspected; denounce in `.11`, the rival's tip-off, tracing the money in `.15`, a sponsor breaking the pact at evidence 75+: suspected.
- **The superpowers in someone else's coup.** Monthly, a 10% chance that the other camp's leader learns of a sponsored plot (`cwp_coup.18`: warn the government, evidence +25, or stay silent). A government in a camp can appeal to its leader (`cwp_coup.19`): an uninvolved leader guarantees (target coup resistance +2 for 2 years, the patron pays influence -5% for 2 years) or declines; a leader who is secretly the sponsor calls the operation off (pact broken, `coup_sponsor` removed: the plot loses the sponsor terms and takes the withdrawal term, -1.5 a week for a year; the former sponsor can no longer be proven), declines, or gives false assurances (coup resistance -1 for 6 months, `cwp_coup_lied`; the modifier shows the same name as the honest guarantee, "Foreign Guarantee", so the target cannot tell from the name alone).
- **After a success.** The new rulers choose caretaker, junta or strongman (`cwp_coup.1`). A caretaker promise brings `cwp_coup.5` three years later if the Armed Forces still govern without a strongman: hand power back (election; without a franchise the Armed Forces leave the government to civilians and, in a republic, a civilian leader replaces the general as head of state; legitimacy +10 for 2 years) or postpone (legitimacy -10 for 5 years, pressure +1). A sponsor present at the coup presents its terms ten days after (`cwp_coup.6`): honour the bargain (obligation, relations +40, `cwp_coup_client_of`) or keep it at arm's length. The coup trap: `cwp_coup_trap` (10 years) adds pressure +1 (Londregan and Poole 1990).

## Flow

```
on_monthly_pulse_country
  -> cwp_coup_risk_pulse -> cwp_coup_risk_update (tier; je_cwp_coup_risk for a player) -> cwp_coup_risk_roll
       -> cwp_coup.10 reports of a plot [flavor 1]: officers into the cabinet | raise pay | (second raise, or watch them) -> cwp_coup_warned
       -> next months: cwp_coup_open_domestic_plot -> je_cwp_coup
     (ip4_coup.1 is a hidden forwarder to cwp_coup.10)
Officers' coup or landing of a foreign service (cwp_spy_coup_effects.txt)
  -> var:coup_sponsor on the target -> cwp_coup_begin_sponsored_plot -> create_coup_event_from_character
       -> cwp_coup_open_sponsored_plot -> cwp_coup.11 foreign-backed plot: stand firm -> JE | denounce -> JE + suspicion
Europe cwp_eur_tr.3, Portugal decision, Eastern Bloc putsch
  -> create_coup_from_character -> cwp_coup_open_plot -> je_cwp_coup
je_cwp_coup (two bars, two buttons; beats cwp_coup.14-.17 and cwp_coup_beat.1-.16, rival tip-off cwp_coup.18; patron cwp_coup.19)
  plot 100 / failed arrest / exile-retire-accident -> cwp_coup_strike_now -> cwp_coup.13 the officers move [flavor 2]
       loyal garrisons | workers' militias -> cwp_coup.2 (hidden roll, 7 days) | step down
            -> cwp_coup_succeed -> cwp_coup.1 or cwp_coup_order.1-.3 new rulers [flavor 4] (-> cwp_coup.5 after 3 years; sponsor: cwp_coup.6)
            -> cwp_coup_fail    -> cwp_coup.3 crushed    [flavor 5] (+ sponsor proven or suspected; proven: cwp_coup.4)
  evidence 100 / arrest succeeds -> cwp_coup.12 uncovered: retire quietly | public trial (exposure) | security services
  plot 5 or lower / plotter gone / timeout -> cwp_coup.12 (if the plotter is here) or close
```

- **Plot start (rework 10 Dec 2026, Free Officers pattern).** `cwp_coup_can_start_plot`: at peace, no caretaker promise running, eligible (`cwp_coup_country_eligible`: not a subject, not revolutionary, not decentralized, player switch), no plot under way, no cooldown, no free government reform, **a grievance channel**, pressure 3 or more (tested after the cheap gate; the pulse checks the gate before the tier), and a plotter candidate. `cwp_coup.10` and `ip4_coup.1` re-check it. Either channel opens the gate:
  - **Channel 1, disaffected army** (`cwp_coup_army_disaffected`): Armed Forces approval -5 or lower, or insurrectionary.
  - **Channel 2, ambitious army against a discredited government** (`cwp_coup_ambitious_army`): an army with weight (`cwp_coup_army_has_weight`: Armed Forces clout 5% or more, 2% or more where the regime is unelected (`cwp_coup_regime_unelected`) or an executive monarchy, 1% with a coup record, or powerful; was 10%, changed 19 Dec 2026); the ruler is not an Armed Forces man (`cwp_coup_army_rules = no`); the government is discredited (`cwp_coup_regime_discredited`: legitimacy below 40, `recently_lost_war`, default or a foreign debt crisis, `scaled_debt >= 0.75`, or `radical_fraction >= 0.15`); not a consolidated democracy. It works whether or not the army sits in the government (the run's Egypt: a governing army never turned on an unpopular monarchy). No falling-standard-of-living term: the engine has no cheap country-scope trigger for it (`standard_of_living` is pop scope, `average_sol_for_*` reads a level, not a trend).
  - **Democracy damping (graded).** An electoral democracy (`cwp_coup_electoral_democracy`: universal suffrage or census voting, and no successful coup in 20 years, `cwp_coup_past_coup` set by `cwp_coup_succeed`) takes pressure -1 at legitimacy 40-49, -2 at 50-59 and -3 at 60 or more. Only the top band (legitimacy 60+) and the long-established democracies (next item), together `cwp_coup_consolidated_democracy`, are shut out of Channel 2. A coalition democracy at 55 with the left in power, a 10%-clout army and 75% debt scores 2 + 1 + 1 - 2 = 2 and does not plot.
  - **Long-established democracies (22 Dec 2026).** `cwp_coup_established_democracy`: an electoral democracy whose distribution-of-power law carries the Tradition of Free Elections amendment (at the start USA GBR CAN AST NZL IRE SWI SWE NOR DEN NET BEL LUX ICL FIN FRA, [amendments.md](amendments.md)). It counts as consolidated at any legitimacy: Channel 2 shut, damping -3, and the left in power adds nothing. Reason: Britain fell to a coup in 1948-49 in 3 of 6 test games (the one traced in the saves was a domestic plot), because the damping ended below legitimacy 40 while a Labour government always added +2. Channel 1 stays open: approval -10 (+3), an army with weight (+1), legitimacy below 40 (+1) and a brewing revolt (+1) score 6 - 3 = 3 and can plot (the Algiers 1958 and 1961 pattern). Repealing the amendment, a successful coup (20 years), or probably any change of voting law (the mod's laws do not call `inherit_free_elections_effect`, so the amendment should not carry over; not tested) ends the protection. A country that gains the amendment in play gains the protection at once; in the saves read up to 1962 only the 16 start holders had it. Foreign-sponsored plots need a pressure of 2 instead of 3 ("Coups from abroad"), and the lower pressure slows their plot bar. Italy, West Germany, Japan and other younger democracies keep the graded damping only.
- **Plotter** (`cwp_coup_is_plotter_candidate`): a general, an admiral or the Armed Forces IG leader (IG not marginal), alive, free, not the ruler, `commander_coup_strength` at least 0.9 times the resistance, and **either** an Armed Forces officer who is disloyal (loyalty below uncertain, Armed Forces approval -5 or lower, or, under Channel 2, loyalty below neutral, or below reliable (75) while Armed Forces approval is below 5, so a content governing army can still produce a Free Officer) **or**, only while Channel 1 is open (`cwp_coup_army_disaffected`), an officer of another group whose own IG approval is -5 or lower. Under Channel 2 alone the plotter is always an Armed Forces officer. The gate reads the officers' grievance, so another group's content general can no longer carry it (the run's Intelligentsia general who led an Armed Forces coup and put the Intelligentsia in power). `cwp_coup_begin_plot` orders by `cwp_coup_plotter_rank` (strength, +100 for Armed Forces officers, minus loyalty/2, so the least loyal come first). The plot bar's vanilla "won back" term (loyalty/10 a week at loyalty 50+) applies at 50+ only while the Armed Forces are disaffected; otherwise from reliable loyalty (75+), or it would collapse nearly every Channel 2 plot, so an Armed Forces plotter comes first. `create_coup_from_character` (explicit caller choice) is unchanged. Sponsored plots: `cwp_coup_is_sponsored_candidate` (below neutral, approval below 0, ratio 0.75) plus `cwp_coup_fits_sponsor` (below).
- **Pressure** (`cwp_coup_pressure`; gate 3, high tier 6):

| Group | Term | Points |
|---|---|---|
| Grievance | Armed Forces approval -5 or lower / -10 or lower | +2 / +1 more |
| Grievance | Armed Forces insurrectionary | +2 |
| Ambition | an army with weight (clout 5%; 2% under an unelected regime or an executive monarchy; 1% with a coup record or `cwp_coup_tradition`) / powerful | +1 / +1 more |
| Ambition | a monarch without universal or census suffrage, or an unelected civilian, rules the officers (no franchise; not an Armed Forces ruler) | +1 |
| Discredit | legitimacy below 40 / below 20 | +1 / +1 more |
| Discredit | default or a foreign debt crisis (`cwp_in_debt_crisis`), else debt at 75% of the ceiling | +2, else +1 |
| Discredit | a lost war (`recently_lost_war`, 5 years) | +2 |
| Discredit | a colonial war: 60 months or more / 120 or more (`cwp_emp_war_months`, which falls again without a front; empire-col.md) | +1 / +2 |
| Discredit | radicals 15% of the population or more | +1 |
| Other | the left in power (does not open Channel 2; not in a long-established democracy, not in a communist party-state) | +2 |
| Other | the army opposes the bill being enacted | +1 |
| Other | the patron left within 3 years (`cwp_px_patron_left`, [proxy-wars.md](proxy-wars.md)) | +1 |
| Grievance | paid off twice, and the second raise has run out (`cwp_coup_raise_2`, until 5 years after that raise) | +1 |
| Sponsor | a foreign sponsor (`coup_sponsor`) | +2 |
| Other | the coup trap (10 years) or the start `cwp_coup_tradition` (once if both) / postponed elections | +1 each |
| Other | a communist insurgency, else any other revolt or secession brewing (a civil war already fought puts the country at war, which shuts the gate; the term then only feeds plots already running) | +1 |
| Other | a new state (`cwp_coup_new_state`, 10 years after independence) | +1 |
| Other | the army already rules (`cwp_coup_army_rules`: counter-coups) | +1 |
| Other | a coup wave in the region (`cwp_coup_wave`), not in a consolidated democracy | +1 |
| Damping | communist party-state: the party controls the army / not yet | -5 / -1 |
| Damping | `cwp_coup_civilian_control` (the Coup Risk entry's reward) | -1 |
| Damping | electoral democracy (broad franchise, no executive monarch, no coup in 20 years) at legitimacy 40-49 / 50-59 / 60+; long-established democracy at any legitimacy | -1 / -2 / -3; -3 |

  Approval -5 alone (+2) plus any one aggravating term reaches 3. Channel 2 needs clout (+1), one discredit term and one more point (a monarchy or unelected ruler, a powerful army, a second discredit term), so a strong army facing a discredited king after a lost war scores 4. A military government in a new state needs only one grievance or discredit point more (Syria 1949). Jack's rule (19 Dec 2026): terms may be added only where conditions historically led to coups; the overall rate is tuned with the pulse weights. The other half of that rule (no stricter requirement may lower coup odds anywhere) was withdrawn by Jack later the same day: where coups did not occur, conditions should discourage them.
- **Cooldowns (rework 10 Dec 2026).** The mod's cooldowns set the pace; vanilla's five-year `coup_cooldown_var` from `ip4_coup_cleanup_effects` is removed in `cwp_coup_close_plot` and `cwp_coup_succeed`: success 3 years (was 5), crushed 3, uncovered, collapsed or timed out 2, defused in `cwp_coup.10` 1 (cabinet or a first pay raise, each once in five years; the concession itself usually lifts the approval out of Channel 1), a vanished plotter at the roll 1. `cwp_coup.10` AI weights: cabinet 1, pay 1 (each x0.5 at pressure 6+), let the plot run 3 (+2 with a franchise and the unions in government). Side effect: `cwp_coup_can_be_sponsored` and `cwp_latam_land.3` test `cwp_coup_cooldown`, so they are now also closed for 2 years after an uncovered or collapsed plot (intended: the officer corps has just been through a purge or a scare).
- **Stale plot event.** `cwp_coup_is_under_way` counts `coup_event_active` only while a character with `golpista_var` (not in exile) exists, so a cancelled `cwp_coup.10` (its `after` does not run) stops blocking plots once the plotter is gone.
- **Takeover**: vanilla's `ip4_coup_victory_effect`, reused unchanged (government effects through the `REPLACE` in `zz_vanilla_scripted_effects.txt`); its sponsor branch tests the retired `orchestrate_coup` pact and stays inert, so `cwp_coup_succeed` runs the sponsor branch itself (covert-success modifier, `catalyst_orchestrate_coup_successful`, bloc leverage, `cwp_coup.6`).
- **Cleanup.** `cwp_coup_close_plot` = vanilla's `ip4_coup_cleanup_effects` + `cwp_coup_clear_vars` + `cwp_coup_clear_plot_vars`, and sets `cwp_coup_resolved` (30 days), which a new plot removes. `cwp_coup_plot_live` (neither `cwp_coup_resolved` nor `cwp_coup_rolling`) guards the visible outcomes and the arrest button, so a plot that is being resolved by an event closes silently and the event cleans up.

## Coups from abroad

Since 24 Dec 2026 a foreign power overthrows a government through an operation of its intelligence service ([intelligence.md](intelligence.md)). The diplomatic action "Sponsor a Coup" (`cwp_coup_covert_backing`) is retired: `potential` is `always = no`, and the key and its text stay because cleanup effects and events name the pact.
**No DLC gate.** Built from the former `orchestrate_coup` body: `potential` a weaker, non-communist target; `possible` the target is open (`cwp_coup_can_be_sponsored`: at peace, no caretaker promise running, eligible, no plot or cooldown, a fitting officer), no other sponsor, not the leader of our camp, not at war, diplomatically relevant. Influence only: pact `cost = 100`; while it runs the target has `country_coup_resistance_mult` -0.25. Breaking it (manually or automatically) during a plot sets `cwp_coup_backing_withdrawn` (plot -1.5 a week, one year), at evidence 75+ suspicion, and then removes `coup_sponsor` from the target (the sponsor can no longer be proven). Text the target can read never names the sponsor. AI: camp leaders evaluate at 0.05, camp majors at 0.02; the West against left-led governments, the East against Western-aligned governments not led by the left, or anyone against an ideological opposite; +30 when the target's pressure is 6+; never a friendly (cordial) member of its own camp; **a Western sponsor never a Western-aligned (`cwp_cw_in_west`) government unless the left governs it, an Eastern sponsor never a country of the Eastern camp** (10 Dec 2026, after the run's British-backed coup in a Western-core Cuba); never its own client (`cwp_coup_client_of`) or a government that proved its last plot (`cwp_coup_exposed_by`); one sponsorship per 4 years (`cwp_coup_ai_sponsor_cd`), 6 after a proven exposure; `max_influence_spending_fraction = 0.15`. No `texture` line: the lens icon is looked up by key (`gfx/interface/icons/lens_toolbar_icons/cwp_coup_covert_backing.dds`, a byte copy of the base game's `orchestrate_coup.dds`, placeholder).

- **Officers' coup:** needs a disloyal officer (`cwp_coup_is_sponsored_candidate`), a pressure of 2 or more or a plot already under way (`cwp_spy_army_listens`, when preparation begins and at launch; a home-grown plot needs 3), weapons and officers of our own. At launch it sets `coup_sponsor` and `cwp_spy_coup_by` on the target and calls `cwp_coup_begin_sponsored_plot`. From then on this system decides it. The stores give the plot bar a head start of at most 45 and the target's suspicion becomes evidence. After four months the sponsor may recall it, let it run or commit openly.
- **Landing:** if it wins, the exiles' leader takes over through `cwp_coup_succeed`.
- **Palace coup and uprising** change the ruler or bring an opposition group to power without a plot.
- **Counter-coup:** another service warns the government and weakens a plot that is under way.
- **One Crown:** two countries that share a crown (`cwp_shared_crown_var`, either way or both to the same country) cannot do any of the four to each other (`cwp_spy_shares_crown`). In the run to 1962 Britain backed the officers who took India, its own dominion.
- All but the counter-coup respect `cwp_coup_cooldown` and `cwp_coup_caretaker`, when preparation begins and again at launch (`cwp_spy_target_ready`). `cwp_coup_on_succeeded` and `cwp_coup_on_failed` tell the sponsor how it ended; a plot that ends in neither way records `fizzled` (`cwp_coup_on_uncovered` once the coup system fires it, which it does not yet; until then the sponsor's monthly look) and frees the desk.

**Plotter fits the sponsor** (`cwp_coup_fits_sponsor = { SPONSOR = ... }`, character scope): a Western sponsor never backs a communist (`cwp_party_state_communist_leader`: Marxist-Leninist, neocommunist, market socialist, Maoist, communist, vanguardist); an Eastern sponsor never backs a fascist or integralist (`ideology_fascist`, `ideology_integralist`); a sponsor outside both camps backs anyone. `cwp_coup_can_be_sponsored` reads `ROOT` as the sponsor (the sponsoring country); `cwp_coup_begin_sponsored_plot` filters with `var:coup_sponsor`. The East rule is deliberately narrow: an Armed Forces officer of no stated far-right ideology stays acceptable, as with the Soviet-backed officers of the period.

JE7 (`je_cwp_latam_intervention`) has no covert action button since 2026-12-18: the foreign intervention uses the officers' coup. Its monthly pulse sees the target carrying `coup_sponsor` = the JE holder and, once, sets `cwp_latam_int_acted`, applies `cwp_latam_covert_cost` (12 months, cost_s) and gives the Armed Forces `cwp_latam_hawks_satisfied`.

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
| Triggers | 10 Dec: `cwp_coup_army_rules`, `cwp_coup_army_disaffected`, `cwp_coup_regime_discredited`, `cwp_coup_consolidated_democracy`, `cwp_coup_established_democracy` (22 Dec), `cwp_coup_ambitious_army`, `cwp_coup_fits_sponsor = { SPONSOR }` (character); `cwp_coup_player_allowed`, `cwp_coup_country_eligible`, `cwp_coup_is_under_way`, `cwp_coup_on_cooldown`, `cwp_coup_left_in_power`, `cwp_coup_army_opposes_bill`, `cwp_coup_is_plotter_candidate` / `cwp_coup_is_sponsored_candidate` (character), `cwp_coup_has_plotter`, `cwp_coup_can_start_plot`, `cwp_coup_can_be_sponsored`; new `cwp_coup_is_sponsored`, `cwp_coup_civilian_conspirators`, `cwp_coup_plot_live` |
| Effects | `cwp_coup_begin_sponsored_plot` (set `coup_sponsor` on the target first, `years = 3`), `cwp_coup_succeed`, `cwp_coup_fail`, `cwp_coup_save_scopes`, `cwp_coup_clear_vars`, `cwp_coup_defuse = { YEARS = n }`, `cwp_coup_expose_sponsor` (proof), `cwp_coup_save_cold_war_reason`; new `cwp_coup_suspect_sponsor`, `cwp_coup_open_plot = { CHARACTER }`, `cwp_coup_open_sponsored_plot = { CHARACTER }`, `cwp_coup_strike_now`, `cwp_coup_close_plot`, `cwp_coup_clear_plot_vars`, `cwp_coup_end_quietly`, `cwp_coup_arrest_succeeds/_fails`, `cwp_coup_pay_officers = { MONTHS }` (a number with a `cwp_cost_m_<n>m_tt` key), `cwp_coup_show_causes` (tooltip only); vanilla `create_coup_from_character = { CHARACTER = scope:x }` (does nothing while `cwp_coup_is_under_way`; callers should still check `cwp_coup_is_under_way = no` and usually `cwp_coup_on_cooldown = no`) and `create_coup_event_from_character` |
| on_actions (hooks) | `cwp_coup_on_plot_started`, `cwp_coup_on_succeeded`, `cwp_coup_on_failed`, `cwp_coup_on_exposed` (root = the country) |
| Variables (country) | `cwp_coup_raise_1` / `cwp_coup_raise_2` (5 years from the last raise), `cwp_coup_cabinet_offer` (5 years), `cwp_coup_pay_slow` (weekly plot term of a raise in the running plot, -1 or -0.5; cleared with the plot), `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the caretaker promise), `cwp_coup_trap` (10 years after a success; removed when power is handed back), `cwp_coup_client_of` (10 years, the sponsor whose terms the new rulers accepted), `cwp_coup_exposed_by` (10 years, the proven sponsor), `cwp_coup_cooldown`, `coup_sponsor` (vanilla's; 3-year backstop), `cwp_coup_rolling` (14 days, roll pending), `cwp_coup_plotter` / `cwp_coup_leader` (30 days), `cwp_coup_past_coup` (20 years after a success; bars the consolidated-democracy damping) |
| Effects | `cwp_coup_begin_sponsored_plot` (set `coup_sponsor` on the target first, `years = 4`), `cwp_coup_succeed`, `cwp_coup_fail`, `cwp_coup_save_scopes`, `cwp_coup_clear_vars`, `cwp_coup_defuse = { YEARS = n }`, `cwp_coup_expose_sponsor` (proof), `cwp_coup_save_cold_war_reason`; new `cwp_coup_suspect_sponsor`, `cwp_coup_open_plot = { CHARACTER }`, `cwp_coup_open_sponsored_plot = { CHARACTER }`, `cwp_coup_strike_now`, `cwp_coup_close_plot`, `cwp_coup_clear_plot_vars`, `cwp_coup_end_quietly`, `cwp_coup_arrest_succeeds/_fails`; vanilla `create_coup_from_character = { CHARACTER = scope:x }` (does nothing while `cwp_coup_is_under_way`; callers should still check `cwp_coup_is_under_way = no` and usually `cwp_coup_on_cooldown = no`) and `create_coup_event_from_character` |
| Variables (country) | `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the caretaker promise), `cwp_coup_trap` (10 years after a success; removed when power is handed back), `cwp_coup_client_of` (10 years, the sponsor whose terms the new rulers accepted), `cwp_coup_exposed_by` (10 years, the proven sponsor), `cwp_coup_cooldown`, `coup_sponsor` (vanilla's; 3-year backstop, 4 years when a foreign service sets it), `cwp_coup_rolling` (14 days, roll pending), `cwp_coup_plotter` / `cwp_coup_leader` (30 days), `cwp_coup_past_coup` (20 years after a success; bars the consolidated-democracy damping) |
| on_actions (hooks) | `cwp_coup_on_plot_started`, `cwp_coup_on_succeeded`, `cwp_coup_on_failed`, `cwp_coup_on_uncovered` (24 Dec 2026: the plot ended without a coup attempt; `coup_sponsor` is still set; also when a warning that a foreign operation had joined is bought off or lapses), `cwp_coup_on_exposed` (root = the country). Every plot fires exactly one of `_succeeded`, `_failed` and `_uncovered` |
| Variables (country) | `cwp_coup_raise_1` / `cwp_coup_raise_2` (5 years from the last raise), `cwp_coup_cabinet_offer` (5 years), `cwp_coup_pay_slow` (weekly plot term of a second raise at the warning, -0.25; cleared with the plot), `cwp_coup_recent` (2 years after a success), `cwp_coup_caretaker` (3 years after the caretaker promise), `cwp_coup_trap` (10 years after a success; removed when power is handed back), `cwp_coup_client_of` (10 years, the sponsor whose terms the new rulers accepted), `cwp_coup_exposed_by` (10 years, the proven sponsor), `cwp_coup_cooldown`, `coup_sponsor` (vanilla's; 3-year backstop, renewed to 4 years when `je_cwp_coup` opens, since a plot can last 3), `cwp_coup_rolling` (14 days, roll pending), `cwp_coup_plotter` / `cwp_coup_leader` (30 days), `cwp_coup_past_coup` (20 years after a success; bars the consolidated-democracy damping) |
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
| Communist states | about 0 where the party controls the army; a few in new or weak party-states |
| Stable Western democracies | about 0 (low pressure, long-established democracies protected at any legitimacy) |
| After 1990 | 1-3 (falls only through game state) |

Failed, uncovered and abandoned plots run at about 1.5-2 times the successes. How plots end now: "How plots end" above.

### Run evidence (observer run 1946-1991.3 on CWP2 b66e35e3d, old coup system, same gate, pressure and plotter logic)

- 109 plot journal entries in 45 years (about 2.4 a year; 30-60 planned), 40 successes (0.37 per plot; about 0.18 planned): 0.4 a year 1946-59 (target 2-4), 1.05 a year 1960-79 (target 4-7), 1.2 a year 1980-91.
- Countries with Armed Forces approval -5 or lower: 20 (1950), 33 (1960), 43 (1970), 46 (1980) of about 135; -10 or lower: 5 / 14 / 23 / 23. Strong armies (clout 10%+) under a non-army ruler: 10 / 16 / 20 / 18, nearly all content (approval above -5), often in government, so they never plotted (Egypt kept its monarchy to 1990).
- Stable democracies couped: Iceland 1955 and West Germany 1973 (through the Eastern Bloc putsch, see below), Luxembourg 1957, Japan 1976, Norway 1981 (regular).
- Cuba: an Intelligentsia general (a figure-pool agitator the AI had made a general) led an Armed Forces-grievance coup in 1979 and put the Intelligentsia in power; Britain (West) sponsored him again in 1990 against a Western-core government and got a Marxist-Leninist strongman.
- Outcomes: junta 21, strongman 11, caretaker 4.
- Not ours, reported to owners: `cwp_country_has_communist_leadership` (ruler ideology alone makes a communist state, which flips the camp and makes the country coup-proof; `cwp_amendment_triggers.txt`); the Eastern Bloc perestroika putsch fires in democracies whose ruler is Marxist-Leninist (11 of 36 successes; `cwp_ebloc.txt` ~825-865); vanilla power-bloc membership survives a regime change.

### Frequency arithmetic (10 Dec 2026)

(The roll itself changed on 24 Dec 2026: see "Home coups", Frequency.)

Weights: base tier (pressure 3-5) `100 = 0` / `15 = cwp_coup.10`, 13.0% a month (r = 1.57 a year, taken as 12 x the monthly chance; the hazard is slightly higher); high tier (6+) `100 = 0` / `30 = cwp_coup.10`, 23.1% a month (r = 2.77). Assumptions, not measured (legitimacy is not in the save): an angry army reaches pressure 3 with probability p_P = 0.7, a plotter passes the strength test with p_S = 0.5, a journal entry succeeds 0.30-0.37 of the time (the run's 0.37 less the evidence bar).

`cwp_coup.10` (AI weights cabinet 1, pay 1, plot runs 3; defuse x0.5 at pressure 6+): with both defuse options open 40% defused, with the Armed Forces already in government 25%, at pressure 6+ 14-25%. (Since 24 Dec 2026 each defuse option works once in five years: see "Paying off the officers".) Taken as 30% defused, 70% journal entry (it was 55/45 at weights 2/2/3).

Lockout after a `cwp_coup.10`: defused 1 year; journal entry about 0.7 years plus 2-3 years of cooldown (success 3, crushed 3, uncovered or collapsed 2: mean about 2.6). L = 0.3 x 1 + 0.7 x 3.3 = **2.6 years** (2.8 at the previous commit, about 3.9 with vanilla's five years).

A country that keeps qualifying fires `1 / (1 / (r x p_P x p_S) + L)` = 1 / (1.82 + 2.6) = 0.23 `cwp_coup.10` a year and 0.7 x 0.23 = **0.16 journal entries a year** (0.10 at the previous commit). Pool: the run's angry armies plus about 2-5 effective Channel 2 countries: about 24 (1950), 38 (1960), 48 (1970-80).

| Period | `cwp_coup.10` a year | Journal entries | Successes (x0.30-0.37) | Run (regular) | Target |
|---|---|---|---|---|---|
| 1946-59 | about 5.5 | about 3.8 | 1.1-1.4 | 0.3 | 2-4 |
| 1960-79 | 9-11 | 6-7.6 | 1.8-2.8 | 0.75 | 4-7 |

Back-test: the old weights (r = 0.57) with p_P about 0.5 give 0.09 plots a year per angry country, 1.8-4.2 a year for 20-46 countries, against the run's 2.4 journal entries a year, so the model is in the right range. The run's success counts include the Eastern Bloc putsch (11 of 36 identified successes, outside `cwp_coup.10`); regular plots succeeded about 0.29 of the time, about 0.3 a year in 1946-59 and 0.75 in 1960-79.

Expected: about 3-4 times the run's regular coups, close to but still under the lower end of the target. Caveats, both of which push the real figure down: a defused plot usually lifts the Armed Forces' approval (cabinet seats, pay) and closes Channel 1, so the 1-year lockout is rarely the binding one; and p_S is a guess. The structural ceiling is 1/L = 0.38 plots a year per country with 20-50 qualifying countries at once. Read the next observer run for p_S (plotter-test failures), the defuse share and the pool, then turn the knobs below. Sponsored coups (about 0.2 a year in the run) come on top. Democracies: graded damping, and Channel 2 closed at legitimacy 60+, so stable democracies about 0.

## Knobs, in order

1. The four chances in `cwp_coup_risk_roll` (`common/scripted_effects/cwp_coup_risk_effects.txt`); the cooldowns (L above) and `cwp_coup.10`'s AI weights.
2. The drifts, their tilt (+0.3 / -0.3, security service +0.25) and the plot bar's start (`cwp_coup_bars.txt`), in steps of 0.1; the pause between beats (115 days); the beats' weights and sizes (`cwp_coup_beat_effects.txt`, `cwp_coup_beat_events.txt`).
3. `cwp_coup_strength_ratio` (and `cwp_coup_sponsored_ratio`); the tier thresholds 3 and 6; the Channel 2 clout floors (0.05, and 0.02 under an unelected regime) and the democracy damping bands (-1/-2/-3).
4. The arrest tiers (`cwp_coup_btn_arrest`).
5. The plot bar's sponsor term; the pact's `second_modifier` (-0.25).

## Outcome-variance changes (19 Dec 2026)

From the regime diagnosis (outcome-variance thread, Findings 1 and 2). No tags, no dates; every rule reads game state.

1. **Officers' revolution** (`cwp_coup.1` option `e`, `events/cwp_coup/cwp_coup_events.txt`). Offered when the country has `law_monarchy`, the monarch governs (`cwp_country_has_parliamentary_crown = no`), the crown is the country's own (`cwp_crown_is_dominion_realm = no`) and the plotter is alive. It activates `law_presidential_republic`, seats the plotter (as the strongman option does), runs `cwp_crown_depose` (royal family exiled, pretender remembered) and exiles the old monarch if he is no longer ruler; the Armed Forces get a concession, the groups that approve the monarchy a grievance (5 years). AI weight (motives, exempt): base 3, +12 for a republican, nationalist, socialist, Kemalist, Ba'athist or Gaullist plotter, x0 for a plotter whose ideology approves the monarchy (`cwp_ai_approves_monarchy`), +4 against a discredited crown, x0.3 when the Armed Forces approve (0 or more) and legitimacy is 50 or more, so a crown that holds the army's loyalty mostly survives. Parliamentary crowns (Thailand, Greece, Scandinavia) and shared-crown realms never see the option.
2. **Clout floor** (`cwp_coup_army_has_weight`, `cwp_coup_regime_unelected` in `common/scripted_triggers/cwp_coup_triggers.txt`; the ambition term in `common/script_values/cwp_coup_values.txt`). The 10% floor of Channel 2 shut it for nearly every 1946 army (setup clout: Egypt 2.7%, Iraq 2.8%, Thailand 1.4%, Turkey 4.5%, Afghanistan 4.9%, Ethiopia 5.0%, Libya 7.9%). Now 5%, or 2% where nobody votes, a monarch rules without universal or census suffrage (`cwp_coup_regime_unelected`), or an executive monarchy of any franchise (`cwp_coup_executive_monarchy`: `law_monarchy` and no parliamentary crown). The last clause is for the floor only: the 1946 Egypt and Iraq packages give `law_monarchy` with `law_census_voting`, so `cwp_coup_regime_unelected` is false for them (fixed 19 Dec 2026, review). Clout understates the one organised body outside the court there. Plot weight is unchanged: the pressure score still needs grievance, discredit and ambition, so legitimacy, officer grievance and army strength still set the rate. Thailand (1.4%) still enters through Channel 1 and, with change 4, through its coup history.
3. **More coups where history had them, never fewer elsewhere** (Jack, 19 Dec 2026: raise putsch weights where conditions historically led to coups; do not make coups less likely through stricter requirements). An earlier change the same day (plotter strength by rank relative to the top general plus army size, civilian-control resistance in democracies, Channel 1 closed in consolidated democracies) was reverted: it lowered coup odds. Instead `cwp_coup_pressure` (`common/script_values/cwp_coup_values.txt`) gains three raise-only terms, +1 each: any revolt or secession brewing when it is not a communist one (a civil war already fought puts the country at war, which shuts the plot gate) (else-if after the communist term: Thailand, Algiers 1958, Pakistan 1958, Burma 1962); a new state, `cwp_coup_new_state` for 10 years after `on_become_independent` or `on_country_released_as_independent` (`common/on_actions/cwp_coup_on_actions.txt`) and at the start for SYR, LEB, ICL (`cwp_coup_history_1946.txt`, independent 1936 or later and not a subject in 1946); and the army already rules (`cwp_coup_army_rules`: counter-coups, Syria 1949-54, Iraq 1963-68, Bolivia, Benin, Nigeria 1966). No term was removed or lowered. (Jack withdrew the "never fewer" half later on 19 Dec 2026; see "Long-established democracies" above.)
4. **Coup history at start** (`common/history/global/cwp_coup_history_1946.txt`). Variable `cwp_coup_tradition` (value = year of the last coup, lasting until 15 years after it) on every country whose government fell to a successful coup in 1931-45: ARG BRZ BOL VNZ GUA ELS NIC ECU PRG CUB PNM CHL GRE BUL ROM YUG THA IRQ, one-line source in the file; ITA (25 July 1943) is added for consistency with ROM 1944 (the king and the army removing the head of government); PRG uses the August 1937 coup (1940 was not one); ELS 1944 overthrew interim president Menendez; ECU 1944 stays but is unsure (uprising with army support). Self-coups, foreign-imposed changes and civil-war victories are excluded, so Turkey and Syria (no coup in the window) and Spain (1936 rising became a civil war) get nothing. It counts like the coup trap in `cwp_coup_pressure` (+1, once if both) and lets an army with clout of 1% or more count as having weight (`cwp_coup_army_has_weight`). Thailand's last window coup is 1933, so its tradition ends in 1948.
5. **Shared-crown realms** (`cwp_coup_leave_shared_crown`, called first in `cwp_coup_succeed`, `common/scripted_effects/cwp_coup_effects.txt`). A junta or strongman in a realm of the shared British crown (Ceylon, Burma, Pakistan; `cwp_crown_is_dominion_realm`) left `law_monarchy` in place, so the realm fell to `gov_cwp_dominion_governor_general` and the governor-general ruled: the coup installed the crown's own type (Sri Lanka in four of seven runs). Now the plotters take the realm out of the shared crown: `law_presidential_republic`, `cwp_crown_depose` (governor-general recalled), `cwp_shared_crown_var` removed; the vanilla government step then seats the plotters' leader as in any republic and `cwp_coup.1` chooses caretaker, junta or strongman as elsewhere. The realm has no local monarch, so the officers' revolution option is not offered there.
6. **Instrumentation** (`cwp_coup_succeed`, `cwp_coup_fail`). Permanent country variables a save reader can count per country: `cwp_coup_count` (successful coups), `cwp_coup_first_year`, `cwp_coup_last_year` (the game year, `year`), `cwp_coup_failed_count` (crushed coups). The vanilla globals `num_coups`, `successful_coups` and `failed_coups` remain the world totals. The start variable `cwp_coup_tradition` is separate and is not counted.
7. **Review fixes (19 Dec 2026).** (a) An executive monarchy (`cwp_coup_executive_monarchy`) is never an electoral democracy for the coup system, so it gets no pressure damping, whatever its franchise. (b) The officers' revolution records the old monarch as `cwp_crown_pretender_var` when `cwp_crown_depose` had not (the monarch was still on the throne when it ran), as `cwp_crown_effects.txt` does; the Armed Forces get the concession but not the monarchy grievance.
8. **Watch in next runs:** the clout floors, the coup history and the three new pressure terms raise coup odds in unelected states, new states and military regimes. Check the per-country `cwp_coup_count` and `num_coups` in the next observer run against the frequency target. If the total runs high, tune the pulse weights (a rate knob) rather than adding conditions. Unverified: whether `on_become_independent` fires for the mod's scripted decolonization handovers (if not, only released and war-won states get `cwp_coup_new_state`).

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
- As the USA, launch an **officers' coup** from the intelligence window against a left-led minor: the target gets `.11`; force `.18` and `.19` with `event`; crush the coup with evidence 50+ -> `.4` to the USA and the backlash on the target; check that no text in the target names the sponsor before the proof.
- The failed/fizzled catalysts without the lobby DLC feature; `set_owes_obligation_to` in `.6` outside a power bloc.
- `cwp_coup.5` a: `call_election` under a franchise; otherwise `cwp_military_returns_power` (common/scripted_effects/cwp_presidency_effects.txt).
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

**No grind buttons (2026-12-18).** (Replaced on 24 Dec 2026 by the beat `cwp_coup_beat.2`.) *Order an Investigation* was a standing stance (`cwp_stance_coup_investigate`): the modifier has no duration, it lapses when the security service is gone (`cwp_coup_has_security_service`) and every outcome of the JE clears it (`cwp_coup_investigate_stance_clear`, without the 12-month lockout, since the next plot is a new occurrence); the evidence term still reads `cwp_coup_investigation`. *Rotate the Commands* is once per plot (`cwp_coup_rotate_done` on the JE, replacing the 180-day cooldown variable). *Raise the Officers' Pay* is once per plot too (`cwp_coup_pay_done` on the JE; still needs Armed Forces approval below 5).

**Plot beats (2026-12-21).** `cwp_coup.14`, `.15` and `.16` carry `cooldown = { days = normal_modifier_time }` (5 years), so a long plot does not repeat a popup.

## Paying off the officers (24 Dec 2026)

Jack, 24 Dec 2026: coups were too easy to avoid by constantly paying off the officers. *Raise military pay* in `cwp_coup.10` always ended the plot and bought a year without a new one, at 5% of revenue for two years, without limit. Now (`cwp_coup_pay_officers`, shared by the event and the journal entry's button):

| Raise within five years of the last | `cwp_coup.10` b (24 months) | `cwp_coup_beat.5` (12 months) |
|---|---|---|
| First | as before: approval +2, plot ends, 1 year without a new one | approval +2, plot -20 at once (-30 late in the plot) |
| Second | approval +1, the plot can open `je_cwp_coup` at -0.25 a week, with option c's `coup_resisted` | approval +1, plot -10 at once (-15 late) |
| Third | not offered; option c says why | not offered |

- After a second raise runs out, `cwp_coup_pressure` takes +1 until five years after that raise: the officers have come to expect the money.
- *Give the officers seats in the cabinet* also ends a plot only once in five years (`cwp_coup_cabinet_offer`), or giving and taking back seats would replace the pay loop.
- Lasting safety is the causes: `cwp_coup_show_causes` lists, in the tooltips of the raise (and of option c once raises are refused), which of the gate's conditions hold now. It repeats `cwp_coup_army_disaffected`, `cwp_coup_ambitious_army` and `cwp_coup_regime_discredited`: change them together.
- A successful coup clears the three markers. Military wages in the budget are untouched.
- A raise given before the plot no longer slows its bar (the term reads `cwp_coup_pay_slow`, not the modifier); its approval still counts.
- **AI.** Weight of a second raise x0.5. A throwaway simulation of the pulse with the arithmetic above gives an AI country that keeps qualifying 7% more plot journal entries in the base tier and 2% more in the high tier (0.150 to 0.161 and 0.214 to 0.219 a year), well inside the frequency targets, which runs so far undershoot. A player who always pays used to see no plot entry at all; now one opens about every 4 to 7 years while the causes last and a plotter is always available (rarer when no officer is strong enough). Two bought years in five remain (one raise, one set of cabinet seats), on purpose. Not measured in a run.
- **Check in game:** `event cwp_coup.10 <TAG>` three times within five years (first ends the plot, second opens the entry with "the officers' pay raise -0.5" on the bar, third has no raise and option c explains); the button after one and after two raises; tooltip lengths of the raise with all causes true.
