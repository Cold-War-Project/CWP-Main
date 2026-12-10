# Korea: the Korean Question (proposal option B)

Design brief for `je_cwp_divided_peninsula`, built from [the Korea proposal](../proposals/korea.md), option B (Jack, 2026-11-17).

## Shape

One contextless journal entry (group `je_group_global_international_situations`) shared by `NRK`, `STK`, `USA`, `RUS` and, once it exists and is not in civil war, `PRC`, plus any country that joins the Korean war. It runs from the 1946 start to an ending. Phases are global variables, not dates:

1. **Occupation and the Joint Commission** (from 1946). No bar: the commission reads the real state of US-Soviet relations (JE design guide, 2026-11-18). The neutral, unified Korea is a checklist: relations at 25 or more, both superpowers making concessions at the same time (`cwp_korea_commission_concessions_button`), and the question not taken to the UN. The commission collapses (`cwp_korea_partition`) when the US refers Korea to the UN (possible once relations are below 0) or when relations fall to -50.
2. **Two states** (after partition). Each occupier holds elections in its zone; when the government has been formed (270 days) the state is proclaimed automatically (ends the `military_occupation` pact, events cwp_korea.3/.4). Withdrawing troops is a separate choice. Bar `cwp_korea_balance_bar` (-50 South to +50 North, starts +5) moves monthly with: occupation troops present, Soviet arms for the KPA, US aid to the South, the PRC's transfer of Korean PLA divisions, southern insurgency, and the two armies' power projection. The balance is the chapter's one tug-of-war. Buttons (15 in all): RUS arms the KPA, USA aids the South, PRC returns the Korean divisions, RUS boycotts the Security Council over China's seat (it stays away until the situation ends), RUS green-lights an invasion (bar >= 25, US troops gone), NRK invades (green-light or no Soviet overlord, bar >= 25), STK marches north (bar <= -25), plus elections, withdrawals, land reform and the Chinese pledge. A southern-uprising event (Jeju, Yeosu-Suncheon) can fire from the pulse while the South has strong radicals.
3. **War** (`dp_cwp_korean_war`, started by the invasion or march-north button as an immediate war). Both buttons need both Koreas to be sovereign (no `military_occupation` pact left), because an occupation subject joins its overlord's wars and the war would become USA against RUS. Each side gets a `conquer_state` goal on every state of the other, so the native 1.15 stalemate (`WAR_STALEMATE_MONTHS`, both war leaders at minimum war support) freezes the line near the front: that is the main armistice. Events: the USA decides whether to intervene (through the UN only if the Soviets are boycotting the Security Council; otherwise unilaterally or not at all), friendly countries are asked to send contingents, the PRC enters if it pledged volunteers and the North is more than 40% occupied, and armistice talks (the earlier, negotiated route) open when neither Korea is more than half occupied and both war leaders' war support is below 0. Talks that both accept end the play with `end_play`.

## Endings

| Ending | Reached by | Historical? |
|---|---|---|
| Armistice | Talks accepted, or a war that ends with both Koreas still standing | yes |
| The line holds | Two sovereign states, no war, and for 24 months in a row each side held back by something real: the North by US troops, a US defence treaty or alliance with the South, or a balance of -15 or less; the South by Soviet troops, a Soviet treaty with the North, or a balance of +15 or more | no (a cold peace) |
| Unified under the North | STK gone, NRK holds the peninsula | no |
| Unified under the South | NRK gone, STK holds the peninsula | no |
| Neutral unified Korea | Good US-Soviet relations and concessions from both while the commission still sits | no (the 1946 trusteeship path) |
| (invalid, hidden) | Both Koreas gone, or the USA or RUS gone before partition | |

Armistice and the line holds leave `cwp_korea_dmz` and a 60-month truce on both Koreas. Later rivalry content can test `has_global_variable = cwp_korea_concluded` with both tags existing.

## Why the historical path is the likely one

No step has a date. The Joint Commission fails because US-Soviet relations start low and the AI rarely compromises while they are low; the Soviets build a stronger northern army from 1946 (bar starts north and Soviet arms push it); the US withdraws (AI weight) once it has proclaimed the ROK; the Soviets boycott the UN once the PRC holds the mainland and the ROC holds the seat; the green-light comes when the balance favours the North and the Americans have left; Chinese entry follows UN forces nearing the Yalu; the armistice follows exhaustion and a stalled front.

## Decisions

- Advisor review (2026-11-17): replaced a 60-month stalemate timeout with the deterrence ending (inaction must not decide the outcome); the armistice leans on the native stalemate instead of a "war is a year old" floor; the invasion is gated on both Koreas being sovereign; the Commission bar has player- and AI-movable inputs (concessions, AI weight 3, +10 while relations are 0 or better).
- Monthly logic and activation live in `common/on_actions/cwp_korea_on_actions.txt` (chained `on_monthly_pulse`), not in the JE pulse.
- USA-RUS start relations: the history thread proposes 0 with the existing rivalries pulling them down. The Commission bar does not depend on an exact value (anything from about -20 to +20 works).
- The war uses this PR's own play `dp_cwp_korean_war`, not #775's `dp_korean_unification`: nothing on dev starts that play, and its weekly pulse ends AI wars at 2.5M casualties and swaps split states back on war end, which would override this JE's armistice. #775 can drop it (told the events thread).
- Occupation-era country names for `STK`/`NRK` are start-state work for the history thread; not in this PR.
- The neutral ending merges the two Koreas into the more populous tag until #783's united Korea formable lands.

## Tuning after the first staging run (2026-11-17)

The first CWP2 staging save had the war start on 1947-08-15. The gates held (both Koreas were sovereign, and the Soviets had given the green light), but every step came within months of the one before. Historically: UN referral Sept 1947, ROK Aug 1948, DPRK Sept 1948, Soviet withdrawal Dec 1948, US withdrawal Jun 1949, invasion Jun 1950. The fix uses processes, not dates:
- Each occupier must first hold elections in its zone (`cwp_korea_*_elections_button`, a 270-day `cwp_korea_state_building` modifier) before it can proclaim the state.
- A proclaimed state gets `cwp_korea_new_army` for 365 days, and its patron cannot withdraw while it lasts.
- Lower AI weights for proclaiming, withdrawing and invading. The Soviet green light is multiplied by 0.1 while the PRC is still fighting the ROC, and goes up once the PRC has pledged volunteers.
- The US is less likely to stay out without a UN mandate (stay-out weight 20, against 60 for going in alone).

## Shared observer run, 1946-1960 (CWP2 e638a85ce, 2026-11-17)

- No Korea error lines in 14 years (`errors_korea.txt` empty).
- Commission bar at 0 and partition by 1947-09 (historical: autumn 1947). Both elections were held by 1947-09, the deterrence counter ran from early 1948, the US withdrew in early 1949 (counter at 16 of 24), the Soviets by 1950-12, and the green light and invasion came on 1951-08-17 (historical: June 1950).
- The US intervened with a UN mandate, and Colombia, India, Mexico and Japan sent contingents. The PRC had pledged volunteers but never entered, because the Chinese Civil War was still running in that game and the entry check needed the PRC to be at peace. The South won, and a united Korea (`KOR`, formable) existed by 1952-08.
- Change: the Chinese entry check now allows a PRC whose only war is against the ROC. Its AI is much less likely to choose entry while that war lasts (-40).

## Staging run d84f9452d (2026-11-18)

- The Nationalists won the Chinese Civil War by 1947-08, so there was no PRC and no Chinese entry. That is correct behaviour.
- With no war, the balance drifted to -50 (South) by 1949: the US troop and aid factors outweighed a Soviet Union that rarely armed the North. Both sides were deterred (the North by the South's lead, the South by Soviet troops), so "the line holds" fired in 1950.
- Change: US troops -2 to -1 and US aid -1.5 to -1 per month. Soviet arms AI 25 to 40, +20 while the balance favours the South. Historically the KPA was clearly the stronger army by 1950.

## Chapter 2: the two Koreas (`je_cwp_two_koreas`)

Opens when chapter 1 ends with both Koreas standing (armistice or the line holds), and never times out: a peninsula still divided in 2046 is a valid, historical result.
- **Tension on the DMZ** (0 to 100, starts 60). It rises with northern provocations, southern retaliation, the North's nuclear programme and bomb, and the South having no American guarantee. It falls slowly by itself, and faster with patron restraint, talks and southern engagement. At 80 either Korea may renew the war, but only with its gate open: for the North, no US forces or treaty and a stronger army; for the South, a North abandoned by its patrons, without the bomb, and a weaker army.
- **Reunification is a checklist, not a bar** (Jack's team, 2026-11-18: not every JE should be bar management). Each government can agree to reunify only once all five conditions hold: a summit has been held (both sides offered talks), the DMZ is calm (tension below 30), the North is taking southern engagement, the superpowers no longer hold the division in place (USA-RUS relations at 50 or more, or a North abandoned by its patrons), and the North has no bomb. Once both agree, the larger economy absorbs the smaller.
- **US forces** (`cwp_tkor_usfk`) start stationed if the US fought in the war or never withdrew. The AI almost never withdraws them.
- **The North's bomb**: `cwp_tkor_bomb_button` opens the shared `je_cwp_nuclear_programme` for NRK, bypassing that programme's major-power gate. Its AI weight is near zero unless the North has lost its patrons. The first test fires sanctions events for the South and the USA.
- Events: DMZ incident (cwp_korea.40), inter-Korean summit (.41), northern bomb test (.42).
- Endings: reunification by agreement, one Korea (war, collapse or annexation), and a hidden invalid ending.

## Files

`common/journal_entries/cwp_korea_divided_peninsula.txt`, `common/journal_entries/cwp_korea_two_koreas.txt`, `common/scripted_progress_bars/cwp_korea_two_koreas_bars.txt`, `common/scripted_buttons/cwp_korea_two_koreas_buttons.txt`, `common/scripted_progress_bars/cwp_korea_bars.txt`, `common/scripted_buttons/cwp_korea_buttons.txt`, `common/scripted_effects/cwp_korea_effects.txt`, `common/scripted_triggers/cwp_korea_triggers.txt`, `common/static_modifiers/cwp_korea_modifiers.txt`, `common/diplomatic_plays/cwp_korea_war_play.txt`, `common/named_colors/cwp_korea_colors.txt`, `common/on_actions/cwp_korea_on_actions.txt`, `events/cwp_korea_events.txt`, `localization/english/cwp/journal/cwp_korea_l_english.yml`.

## Not built yet / to tune

- Every bar rate, threshold and AI weight is a first guess; tune from observer runs.
- No Inchon event: amphibious landings are left to the war system.
- South Korean democratisation is left to the politics simulation; no scripted events yet.
- Occupation-era names for `STK`/`NRK` (history thread).

## Annex timer (2026-11-22)

Vanilla `annex_country` is occupation-timer enforceable (`mirrored_wargoal`): holding half of a Korea's three states for about 20 weeks annexed the whole country, which bypassed the stalemate armistice. The China thread found and fixed the same problem (fix/ccw-no-annex-timer). `dp_cwp_korean_war` now uses `cwp_korea_annex_country` (`common/war_goal_types/cwp_korea_war_goals.txt`), a copy of vanilla's goal without the mirror block, so annexation needs capitulation. The per-state `conquer_state` goals remain timer-enforceable on purpose: a frozen front hands over the states each side has held.

## Player-visible terms (Jack, 2026-11-18)

Use names from the historical and strategic literature, not invented ones. Applied: "The Korean Question" (UN usage, 1947), "Inter-Korean Military Balance", "Mutual Deterrence", "Neutralization of Korea", "Reunification by Force", "Inter-Korean Tension", "Armed Provocation", "Alliance Restraint", "Engagement Policy" (the Sunshine Policy is named in the description), "Inter-Korean Economic Cooperation", "Lost Credibility", "Communist Insurgency", "Rejection of the Armistice". "The Two Koreas" is Oberdorfer's title and the common term. Script keys are unchanged.

## Release run 43ec6372b (2026-11-27)

Two Koreas existed in only about 2% of the samples from 1946 to 1990. Trace:
- The US referred Korea to the UN by 1946-08 (historically September 1947), so partition came a year early.
- The balance reached +48 by 1949. The invasion came on 1949-04-22 (historically 25 June 1950).
- The US intervened under a UN mandate, joined by Japan and Italy. The South won: KOR was formed from STK (`previous_definitions={ STK }` in the 1950-05 save).
- China did not enter, even though it had pledged volunteers and was at peace (the civil war ended "divided"). `cwp_korea_prc_asked` was never set while the war ran, so the North collapsed before it was more than 40% occupied at a monthly check.

Changes:
- Chinese entry now triggers at 25% occupation, and the PRC AI enters at base 70.
- UN referral AI weight is 2, rising to 12 once US-Soviet relations are -25 or worse.
- `cwp_korea_prc_asked` is no longer cleared, so dumps show whether Beijing was asked.

Open (history thread): check the 1946 armies of NRK and STK. Historically the KPA had about 135,000 men and Soviet T-34s against a ROK army of about 98,000 without tanks, yet in this run the North collapsed within a year.

## Army build-up, 1946-1950 (2026-11-27)

Neither Korean army existed on 1 January 1946. The rebuilt start gives NRK about 4 barracks levels (Soviet-funded, exempt from the income cap) and STK none. The 1950 imbalance (KPA about 135,000 men with T-34s; ROK army about 98,000 without tanks) now comes from the patrons' choices, not from history files:
- Each "Arm the Korean People's Army" package (RUS) raises NRK's capital-state barracks to 7, then 10, then 13 levels, and cuts its military goods cost by 30% for two years.
- Each "Aid the Southern Government" package (USA) raises STK's to 3, then 6, then at most 8 levels, with a 15% cut. Washington withheld tanks and combat aircraft.
- `cwp_korea_army_buildup_effect` counts packages in the country variable `cwp_korea_army_stage`. `create_building` never lowers an existing level.
- No package is automatic. A Soviet Union that does not arm the North, or a US that arms the South, changes the balance.

## Relief in occupied areas (Jack, 2026-11-28, branch `history/start-situation`)

The Emergency Relief decree in devastated states (its authority is the occupier's under a military occupation; start-situation.md). Korea starts with no devastation, so these only act on battle damage: the chapter 1 terms are a dormant safety net (the bar stops at war, and a zone must still be occupied), the chapter 2 terms are the live ones after the war. Balance bar: a zone still under `subject_type_military_occupation` with a devastated state lacking the decree loses 1 a month (`cwp_korea_balance_south_unrelieved` +1, `_north_unrelieved` -1). Tension bar (chapter 2, both sovereign): -0.5 `cwp_tkor_tension_reconstruction` while every devastated Korean state has the decree (and one does), +0.5 `cwp_tkor_tension_unrelieved` while one lacks it.

## Release runs 43ec6372b, all three (2026-11-28)

These runs predate fix/korea-release-run and feat/korea-army-buildup. Two Koreas existed in 5% of samples.
- Run 1: the South won the war in 1950 and China did not enter. Addressed by fix/korea-release-run.
- Run 3: no war. Chapter 1 ended in mutual deterrence in 1949. Chapter 2 then reached reunification by agreement in about 1952: a summit was held, tension fell below 30, and both governments pressed the button. KOR was formed from STK.
- Run 2: the PRC was gone by 1950, and Korea concluded and unified around 1950.

The peaceful checklist was too easy, because `cwp_tkor_north_isolated` fired on any cool spell with Moscow.
- Isolation now means Moscow at -25 or worse and Beijing below 0 (or gone).
- The northern AI agrees to reunify only when it is isolated and its government legitimacy is below 30.
- Tension now fades at -0.25 a month (was -0.5).
