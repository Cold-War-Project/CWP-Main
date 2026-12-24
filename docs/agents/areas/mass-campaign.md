# The mass campaign (`cwp_camp`)

A rapid industrial campaign a party state or command economy can order. It speeds construction and heavy industry, takes labor off the farms, and ends in one of five ways. The death toll is small, exactly sized and visible. Nothing here has been run in game.

Below it: the party purge (`cwp_purge`), which works alone, and the leadership struggle (`cwp_line`), which answers a failed campaign or a purge that spread fear. What other features may call is under "Public interface" at the end.

## Files
`common/{customizable_localization,scripted_triggers,script_values,scripted_effects,static_modifiers,on_actions,decisions,scripted_buttons,journal_entries,messages}/cwp_camp*`, `events/cwp_camp_events.txt`, `localization/english/cwp/camp/`. One shared file is touched: `00_on_actions_yearly.txt`, a trigger on `famine_yearly_events` (no generic political famine events during a campaign and for 24 months after; `cwp_camp_famine_yearly` keeps the migration and donation events).

## Who and when
`cwp_camp_eligible`: single party, council republic or command economy without protected speech; independent; at peace; no revolution or civil war; not in default; 3M people; half peasants; GDP per capita below the world average; never run one. The decision shows to party states and command economies that have not run one; the other tests show as requirements. A player takes it. The AI rolls yearly from its third eligible year in a row: 4% (about a third within ten years of rolls), 10% under a vanguardist or Maoist ruler (about two thirds), 0 with high debt, famine or SoL under 10. The SoL gate needs tuning (18 on the old living standards scale, where sampled candidates sat at 18 to 28, lowest country 14). A running campaign drops the speech test, so protected speech reveals the figures instead of ending it.
`cwp_camp_eligible`: single party, council republic or command economy without protected speech; independent; at peace; no revolution or civil war; not in default; 3M people; half peasants; GDP per capita below the world average; no drought entry open (`je_cwp_drought`; in turn no drought story opens during a campaign or for 24 months after); never run one. The decision shows to party states and command economies that have not run one; the other tests show as requirements. A player takes it. The AI rolls yearly from its third eligible year in a row: 4% (about a third within ten years of rolls), 10% under a vanguardist or Maoist ruler (about two thirds), 0 with high debt, famine or SoL under 18. The SoL gate needs tuning (sampled candidates sit at 18 to 28, lowest country 14). A running campaign drops the speech test, so protected speech reveals the figures instead of ending it.

## How it runs (monthly)
- Strain +2, +1 outlawed dissent, -1 eased, -1 inspected, -3 with mechanized staple farms (not below 0). Stage 2 at 24, stage 3 at 48; stages never fall. Outlawed dissent reaches them at months 8 and 16, others at 12 and 24.
- Farms are "ready" when at least half of all incorporated states have a rice, wheat, rye, maize or millet farm with a harvesting method above manual. States without such a farm count against it, so a large country has to build farms (cheap, but many) as well as switch methods.
- Hunger counts months in stage 2 or 3. Official figure +1 a month (+2 outlawed dissent) from 105; the real estimate is 95, 85, 70 by stage (105 mechanized). The status line shows both once inspected, admitted or under protected speech.
- Grain procurement units (-1% food security, -2% births each): 0 / 5 / 10 by stage, +5 outlawed dissent, +3 exporting; 0 while inspected, eased or relieved.
- Events: month 5 record harvests, month 7 grain for machinery, hunger 1 reports, hunger 6 the official, hunger 20 in stage 3 famine. Call off button from month 6; ask for grain from stage 2.

## Death arithmetic
Passes at hunger 4, 10, 16, 22, 28, 34 only, on peasants: 0.4% in stage 2; 0.8% in stage 3 (0.4% if the engine already has famine, and always at hunger 34); 0.2% while grain relief, inspectors or easing suspend procurement. With peasants at 96% of the population (China and North Korea have 94 to 98%):

| Case | Passes (% of peasants) | Share of whole population |
|---|---|---|
| Stopped before shortage | none | 0 |
| No outlawed dissent, stopped month 30 | 0.4+0.4+0.8 | 1.5% |
| Outlawed dissent, stopped month 26 | 0.4+0.8+0.8 | 1.9% |
| No outlawed dissent, to 48 | 0.4x2+0.8x3+0.4 | 3.5% |
| Outlawed dissent, to 48 | 0.4+0.8x4+0.4 | 3.8% |

Engine starvation comes on top (unknown; guess under 1 point, so under 5% in all). If tests overshoot, cut the procurement quota first, then the 0.8% pass.

## Endings (`cwp_record_ending`, `JE = mass_campaign`; targets in `outcome-targets.tsv`)
overtaken (checked first), called off (stage 1 or 2, or 48 months without hunger on farms not ready), retreat (stage 3), succeeded (36+ months, farms ready, no hunger), carried through (48 months with hunger). Page `cwp_camp.8` states the ending; overtaken has none.

## Choices made where the plan was silent or did not fit
- `.3` option keys are `.a .b .c .e` (`.d` is the description). Timeout defaults are the mildest option.
- `.8` mentions deaths only if a pass has happened (`cwp_camp_had_deaths`).
- The farm share is over all incorporated states, so a country cannot switch the famine off by changing a method in two states.
- The called-off conclusion text is picked by custom localization (`cwp_camp_called_off_text`), by whether any death pass ran.
- A grain request with no answer after four months counts as refused; it can be repeated after 12 months.
- The decision has no waiting period for players; the three-year wait is the AI's.
- Relief lasts 24 months; procurement returns when it ends.

## Unproven
Whether building-group throughput reaches subsistence farms; how strongly grain prices react; engine starvation on top of the passes; whether peasants are over half in the likely countries (above all the PRC in the 1960s); whether the kill percentage counts dependents; which variables a civil war copies; AI rates and ending shares; that `ordered_country` accepts `cwp_camp_donor_warmth`.
Not built: moving real grain between markets.

## In-game test list
Debug events (hidden, console only): `event cwp_camp.90 TAG` starts, `.91` jumps to shortage, `.92` to famine. The country needs a party state or command economy, or it ends as overtaken at once.
1. No new error.log lines. The decision shows for an eligible country (Yugoslavia as the test case, North Korea, the PRC after its civil war; Mongolia is under the 3M floor); read peasant share and wealth ratio.
2. `.90`: journal entry, status line on one line, modifiers and their icons. Farm output falls (subsistence too) and grain gets dearer.
3. `.91`, then `.92`: each event and option, screenshot each; population before and after one death pass.
4. Inspectors: both figures. Ask for grain, accept and decline; annex the donor before it answers.
5. Each ending, then no campaign modifier left. A civil war during a campaign, both sides.
6. No `famine_political` event during a campaign or for two years after.
7. Observer runs: campaigns per run (expected 0 to 4, about 2 on average: a guess from some five candidate countries with 10 to 20 eligible years each), length, ending shares, total deaths, AI finances.

# The party purge (`cwp_purge`)

The ruler of any party state (single party or council republic, `cwp_ebloc_is_party_state`) can turn the security organs on office holders. One decision, then a journal entry with a standing course and one named case at a time. No tags, no dates, no bar.

Files: `common/{decisions,journal_entries,on_actions,script_values,scripted_buttons,scripted_effects,scripted_triggers,static_modifiers}/cwp_purge*`, `events/cwp_purge_events.txt`, `localization/english/cwp/camp/cwp_purge_l_english.yml`. No shared file.

## How it runs
- **Length:** at most 36 months. It also ends when nobody is left to name, at the third dropped case, when the ruler ends it, or when it turns on its makers. Cooldown ten years, players too.
- **Who can be accused** (`cwp_purge_can_be_accused`): generals and admirals (at most three in one purge, never in wartime), leaders of non-marginal interest groups (each group's leader once per purge, a successor included), agitators. Never the ruler or heir, never the same person twice in ten years. One case is open at a time.
- **Real opposition** (`cwp_purge_is_threat`), all of it visible in game: leads a coup plot (`golpista_var`); a commander with loyalty below 0 whose group is at approval -5 or lower, or with loyalty -25 or lower; the leader of a group with 15% clout at approval -5 or lower; an agitator with popularity 30 from such a group.
- **Course:** narrow names a real opponent every 4 months. Broad names anybody every 2 months, the most powerful first, and gives +10% authority and enactment speed while it runs. The toggle changes the course at any time.
- **The truth is not shown** (`cwp_purge_open_file`). Whether the accused conspires is rolled when the file opens: 100% for a known plotter, 60% for real opposition, 20% with only a motive (group approval below 0, commander loyalty under 25), 5% otherwise. The security organs then report a conspiracy or none, by law and level of home affairs. The event shows the person's figures, the report and all three percentages; the AI weighs the same things and never reads the truth.

| Security law | Finds a real conspirator | Accuses an innocent person | per level (up to 5) |
|---|---|---|---|
| none | 55% | 40% | |
| National Guard | 60% | 35% | +3 / -3 points |
| Domestic intelligence | 75% | 20% | +3 / -3 (floor 5%) |
| Secret police | 85% | 40% | +3 / -3 (ceiling 95%) |

| Choice (`cwp_purge.2`) | Was conspiring | Was innocent | Either way |
|---|---|---|---|
| Expel | consolidation +1 | fear +1 | group -20% strength, -2 approval; office lost |
| Exile (politicians, agitators) | nothing | nothing | group -10% strength, -1 approval; office lost |
| Distant command (officers) | 50% acts later | nothing | group -10% strength, -1 approval; weaker plotter |
| Public trial | consolidation +2, fear +1 | fear +3, radicals | group -30% strength, -4 approval; office lost |
| Drop the case | acts later | nothing | group +2 approval, fear -1, authority -5% while the purge runs |

Consolidation: legitimacy +3, enactment speed +5% per step, at most 3 steps. Fear: legitimacy -3, innovation -3% per point, at most 5. Office lost: bureaucracy -3% per politician (at most 4), offense and defense -3% and coup resistance -0.5 per officer (at most 3). All last until five years after the purge. A toast tells after an expulsion or trial whether the case was real.

- **A conspirator let go** (`cwp_purge.4`, 18 months later) leads a coup plot if the coup system allows one, else a leadership struggle as the rival, else the group (+25% strength, -3 approval, five years) and the movement that fits. We refuse, or give in (legitimacy -5, group +15% strength and +2 approval). `cwp_purge_spared_conspirator` stays readable until then; `cwp_line_pick_rival` prefers such a person.
- **It turns on its makers** (`cwp_purge.3`) at fear 5, or two officers with the Armed Forces at approval -10. The ruler blames the security organs (fear down by up to 2, authority -10%, Bureaucrats weaker), or stands by the purge (authority and enactment speed +10%, legitimacy -5, radicals, and a plot).
- **Coup system:** read only through its public API; plots open through `create_coup_from_character`. They may open in a communist state (allowed by Jack), but only when `cwp_purge_coup_system_open` and the plotter-candidate test pass: no subject, no war, player switch, no caretaker, no plot running, no cooldown.
- **AI:** 2% a year, 6% under a vanguardist or Maoist ruler, only with real opposition present, not in default, not during `je_cwp_ebloc_succession`. It ends the purge at two people removed for cause, two without (narrow purge only), 24 months, war or default. With a report and real opposition it expels in three cases of five, without either it drops six in seven; in a broad purge it expels more. A dry simulation of these weights (no game): narrow purges last 5 to 12 months and end consolidated in 35 to 60% of cases, else spent; broad ones last 9 months and end in terror in 11 to 14%.

Endings: consolidated (more people for cause than without, and either two for cause or no real opponent left to accuse; +10% authority for five years), spent, terror, overtaken.

## In-game test list
Debug: `event cwp_purge.90 TAG` starts a broad purge, `.91` opens the next case at once, `.92` makes the purge turn with the next month, `.93` makes the strongest group leader a conspirator who was let go and acts at once.
1. The decision shows for the Soviet Union in 1946; `cwp_purge.1` counts files and opponents plausibly (tune the 15% clout, -5 approval and popularity 30 if every country shows none or a dozen).
2. A case for a commander, a group leader and an agitator, with and without a report: percentages filled in, text fits, no tooltip gives the truth away; the toast after a removal.
3. An expelled leader is replaced by a new one, who is not accused in this purge; the expelled politician is an agitator without errors.
4. The status line stays on one line; both buttons; the broad toggle shows as selected.
5. Turning, both options; the plot opens `je_cwp_coup`, in a communist state too.
6. `.93`: each of the three texts (commander, leader in government, leader outside it), both options.
7. A war during a purge: no commander's case, open ones close. The purge ends by month 36.
8. Observer: purges per run (expected 10 to 25 worldwide by 1991), their length (most under two years) and endings.

# The leadership struggle (`cwp_line`)

After a famine in the mass campaign, or a purge that turned on its makers or left fear at three or more, the strongest group leader in the government may challenge the ruler. `je_cwp_line_struggle` has no bar: it shows two standings read from the game and a vote after a year.

Files: `common/{decisions,journal_entries,on_actions,script_values,scripted_buttons,scripted_effects,scripted_triggers,static_modifiers}/cwp_line*`, `events/cwp_line_events.txt`, `localization/english/cwp/camp/cwp_line_l_english.yml`. It reuses the purge's effects for expulsions and trials, so it needs the purge.

## How it runs
- **Opening:** `cwp_line_note_failure` starts a hidden test (`cwp_line.10`) after three months and then every six months for two years. The rival acts when the rival's standing is at least 60% of the ruler's. Only the ruler who ordered the campaign or purge answers for it (`cwp_camp_ruler`, `cwp_purge_last_ruler`); a successor does not. Not in monarchies, during a purge, a coup plot, a leadership coup (`je_cwp_party_coup`) or a self-coup, or during `je_cwp_ebloc_succession` or `_perestroika`; the test is made again six months later. After a struggle no leadership coup comes for eight years. After a leadership coup a struggle can still come if the leader who survived it is to blame for a failure. Eight years between struggles.
- **Ruler's standing:** half of legitimacy, half the clout of the ruler's group, Armed Forces approval x1.5 (at most 20 either way), popularity / 5, famine -15, last purge +3 per person for cause and -4 per person without (famine and purge count only against the ruler who ordered them), plus the youth.
- **Rival's standing:** clout of the rival's group, +10 if powerful, popularity / 5, +5 per angry group (approval -5 or lower, at most 20), +10 if the Armed Forces are angry. Hovering the numbers shows the breakdown.
- **The vote** comes at month 12, or from month 3 when one side leads by 30. The player moves it by ordinary play: legitimacy, laws the army likes, bolstering and suppressing groups. If the rival dies, is exiled or loses the group, the ruler prevails, even after the vote.
- **Self-criticism:** the ruler stays as a figurehead (authority -15%, farm throughput +10%, legitimacy +5; the rival's group +20% strength), cannot order purges or mass campaigns, for eight years at most. In a communist state the ruler may return after two years through the decision "Bring the Ruler Back".
- **Appeal to the youth** (communist states only, 20% literacy, peace): +15 standing and a new year on the clock, for bureaucracy -20%, innovation -25%, radicals and five years of anger in the attacked groups. `cwp_line.5` and `.6` raise the stakes: students take away the rival's aides; armed factions fight, and the army, the villages or nobody ends it. The army backs the ruler only at approval 0 or better.
- **After it:** the winner decides the loser's fate; a new ruler keeps, corrects or condemns the old line (`cwp_line.4`).
- **AI:** fights in about nine cases of ten, three of four when far behind; later presses self-criticism (weight 1, from month 6, behind by 10) or, as a losing vanguardist or Maoist, the youth (weight 2, never in default). `ai.md` measured 1 at about a third and 3 at half within ten months. A sidelined vanguardist or Maoist comes back at 8% a year.

## The party splits
An ending of the same entry, not a second system. If the standings are less than 10 apart at the vote and both leaders' own groups hold 15% clout (two different groups), nobody wins and `cwp_line.7` asks:
- **Collective leadership:** both stay; legitimacy +8 and authority -10% for eight years, both groups content.
- **Expel the rival's camp:** authority and enactment speed +10%, legitimacy -5; the group leaves the government and the party, the rival may return as an agitator, and the losers strengthen the existing movement that fits the rival's ideology (`cwp_line_losers_*`: peasant revolutionary, orthodox communist or reform communist; else radicals). If the ruler of a communist great power shares the losers' doctrine (Maoist or Marxist-Leninist) against ours, the shared communist-schism entry opens with that country, 40% chance, through `cwp_tmpl_cs_open`.
- **Let them leave:** the same departure without the anger and without a break abroad; the rival leads the opposition.

`remove_ig_from_party` is in the script docs but no vanilla or mod script uses it: check that the group stays out of the only legal party.

## Seams
- **The gate:** every way of opening a struggle passes `cwp_line_can_open`; `cwp_line_open` and `cwp_line_come_back` test it themselves. While the founder and succession entry runs (`cwp_ls_opened`, link commit) no struggle opens, a running one ends as overtaken, and `cwp_line_seat_ruler` seats nobody; a failed campaign is then a setback for the founder (`cwp_ls_setback_now`, link 41). Another feature that must keep the struggle shut adds one line there.
- **The seat:** `cwp_line_seat_ruler` is the only effect here that names a new ruler.
- `cwp_camp_end` calls `cwp_line_note_failure` when people died and the ruler who ordered the campaign still rules; the purge's hook `cwp_purge_on_ended` does so after a purge that left fear.
- While a struggle runs it holds `je_cwp_ebloc_succession` shut by setting that entry's `cwp_ebloc_succession_cooldown_var` (if not set already; mark `cwp_line_holds_succession`), and `cwp_line_cleanup` lifts it.
- When the rival takes office in a communist state, `cwp_ebloc_succession_cooldown_var` (15 years) and `cwp_ebloc_succession_settled_var` are set, so the succession entry does not reopen the same question. Condemning the predecessor sets `cwp_ebloc_destalinized_var`, which the satellites' reform crisis reads, and lowers relations with friendly communist states, which can feed the communist-schism template.

## In-game test list
Debug: `event cwp_line.90 TAG` opens a struggle, `.91` holds the vote next month, `.92` makes the ruler lose, `.93` starts the youth campaign, `.94` splits the party.
1. The status line fits on one line; both hover breakdowns list their sources.
2. Each ending. `cwp_line.3` and `.4` come a day later. After a removal the rival is ruler and stays ruler, the old ruler still exists until `cwp_line.3`, and the group has a leader.
3. Self-criticism, then the decision two years later. The figurehead modifier goes when the ruler dies (yearly check).
4. Youth campaign: both events, then no "Cultural Revolution" modifier left.
5. `je_cwp_ebloc_succession` does not open during a struggle (ruler over 72) or in the 15 years after a removal, and can open again after a struggle the ruler won.
6. A split: each option; the group leaves government and party, the movement exists and is not disbanded the next week, a removed leader becomes an agitator.
7. Observer: struggles per run (guess: 2 to 8) and their endings; tune the 60% opening ratio and the famine -15.

# Public interface

All country scope, no tags, safe to test in any country. Anything not listed is internal.

| Question or act | Name |
|---|---|
| A mass campaign may start / is running | `cwp_camp_eligible`, `cwp_camp_running` |
| It caused deaths; how it ended | `has_variable = cwp_camp_had_deaths`; `var:cwp_camp_ending` (1 called off, 2 retreat, 3 carried through, 4 succeeded), both kept |
| Start a mass campaign | `cwp_camp_start = yes` (test eligible first) |
| A purge may start / is running / is broad | `cwp_purge_eligible`, `cwp_purge_running`, `cwp_purge_is_broad` |
| A purge ended in the last three years; it left fear | `cwp_purge_ended_recently`, `cwp_purge_left_fear` (turned, or fear 3+); `cwp_purge_last_by_ruler` (the present ruler ordered it) |
| Start or end a purge | `cwp_purge_start = { BROAD = yes/no }` (test eligible first), `cwp_purge_stop = yes` |
| This person has the power and anger to threaten the ruler; can be accused; was a conspirator let go (character scope) | `cwp_purge_is_threat`, `cwp_purge_can_be_accused`, `cwp_purge_spared_conspirator` |
| Something should happen when a purge ends | append to the on_action `cwp_purge_on_ended` |
| The party is deciding about its leader (struggle or leadership coup): nothing else may remove the ruler | `cwp_line_leadership_contested` |
| A struggle can open / is running / the youth are in the streets | `cwp_line_can_open`, `cwp_line_struggle_running`, `cwp_line_youth_running` |
| The leader is sidelined | `cwp_line_leader_sidelined` |
| Who won the last struggle | `cwp_line_ruler_prevailed`, `cwp_line_rival_prevailed`; `var:cwp_line_last_result` (1 prevailed, 2 removed, 3 sidelined, 4 stepped down, 5 overtaken, 6 the party split) |
| Ruler and rival govern together | `cwp_line_collective_leadership` |
| The two people | `var:cwp_line_ruler`, `var:cwp_line_rival` (characters, kept until the next struggle; test `exists`) |
| Standings | script values `cwp_line_ruler_standing`, `cwp_line_rival_standing`, `cwp_line_lead` |
| A policy of the ruler has failed badly | `cwp_line_note_failure = yes`; or open at once with `cwp_line_open = yes` (tests `cwp_line_can_open` itself) |
| Something should happen when a struggle ends | append to the on_action `cwp_line_on_ended` |
