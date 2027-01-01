# Germany: the German question

Two contextless journal entries tell the German story, one after the other. Nothing in them reads the date.

| Entry | Covers | Ends |
|---|---|---|
| `je_cwp_german_question` | the occupation, the two proclamations, the end of the occupation statutes | for good; "two German states" hands over to the next entry |
| `je_cwp_two_germanies` | the Cold War of the two states, in three chapters: Hallstein, Ostpolitik, Die Wende | when Germany is one state, or nothing keeps the two states apart |

A contextless entry that has concluded can never come back, so everything that can return (a failed rising, a dropped Ostpolitik) is a chapter inside the second entry ([chapter-tools.md](chapter-tools.md)). There is no entry above the two, no Second Cold War chapter and no separate West Berlin entry. After either ending with two states left, the pair falls to the divided-nation template ("Afterwards" below). Occupation status, army and subject types: [germany-occupation-end.md](germany-occupation-end.md). Ending shares: `outcome-targets.tsv`.

## First entry: the occupation (`je_cwp_german_question`)

Involved: USA, GBR, FRA, RUS, the zones AOZ, BOZ, FOZ and DDR, and GER once proclaimed. Two bars pull against each other: `cwp_gq_western_bar` (Western Integration) and `cwp_gq_soviet_bar` (Sovietization); their factors are in `cwp_german_question_bars.txt`. From the Basic Law on (the bar is set to 60) the western bar measures how ready the occupiers are to end the Occupation Statute.

| Step | Condition | Who decides |
|---|---|---|
| Bizone, Trizone | USA and GBR both press *Merge the Zones*; FRA joins | the buttons |
| Deutsche Mark | the Bizone exists | USA |
| Blockade of West Berlin | the Deutsche Mark is in | RUS; the West answers with an airlift, talks or withdrawal |
| Basic Law | accord broken, Deutsche Mark, Trizone (or no FOZ), western bar 60 | the core zone |
| GDR | Soviet bar 60 with a Federal Republic, or 90 | DDR |
| Stalin Note | western bar 70, FRG not sovereign | RUS offers, GER answers, a human GDR is asked too |
| Sovereignty | each bar at 99; the GDR only after the FRG | the occupier |
| June uprising | GDR proclaimed, 15% radicals, worse off than GER | DDR: tanks or concessions |

**All-German government.** Each occupier backs it or not (`cwp_gq_backs_central_government`; at the start all but France do). If all four back it before the zones split and Germany has one currency, Germany is united and neutral. Washington and London drop it (AI) at Sovietization 25.

**Endings:** `two_states` (historical), `neutral` (Stalin Note), `all_german`, `united_west`, `united_east`, `void`.

**What it hands on:** the uprising within the last five years moves the GDR's starting legitimacy by 10 (tanks −10, concessions +10); a West that gave up Berlin (`cwp_gq_berlin_lost`) leaves the GDR no open city to lose people through, so its border starts closed.

**At most three buttons a country.** Later steps show when the step before them is done: the SED after the land reform, the antifascist bloc after the SED, the blockade after the Deutsche Mark (then Moscow no longer sees the land reform and the SED; the GDR still does), the second recovery milestone after the first.

**Marshall aid** is the game's Economic Aid pact (`cwp_cw_economic_aid`) from the USA; the monthly pulse turns it into `cwp_gq_marshall_aid`. **Dismantling** is a standing stance of RUS. **Relief:** the western bar gains 0.25 while every devastated West German state has the Emergency Relief decree and loses 0.25 while one lacks it; the Soviet bar loses 0.25 in the same way.

**On the map:** the Bizone and the Trizone are real mergers (`cwp_gq_merge_bizone`, `cwp_gq_merge_trizone`, `annex_with_incorporation`). The core is a player's zone, else AOZ, else BOZ. A zone a player holds is never absorbed before the Basic Law. Names: `common/dynamic_country_names/cwp_german_question_names.txt`. DDR owns all of STATE_BRANDENBURG, so Berlin is variables and modifiers, not territory.

## Second entry: the two Germanies (`je_cwp_two_germanies`)

Opens when both states are sovereign. Involved from the start: GER, DDR, USA, GBR, FRA, RUS (the engine reads `should_be_involved` only when an entry opens). Chapter: `global_var:cwp_sit_de_ch`. The status line names the chapter, and its tooltip lists the ways out with live counters.

### Chapters and ways out

| From | To | When |
|---|---|---|
| Hallstein | Ostpolitik | GER presses *Ostpolitik* (influence −10% for 2 years; not within 10 years of dropping it) |
| Ostpolitik | Hallstein | no Basic Treaty, and neither `ig_trade_unions` nor `ig_intelligentsia` in GER's government for 12 months |
| either | Die Wende | GDR legitimacy at 0; or 6 months of unrest: legitimacy 25 or less, 15% radicals in the GDR, living standards below GER's (blocked for 10 years after a failed rising) |
| Die Wende | back to the chapter it came from | the revolution falls to 0. Legitimacy restarts at 40, and the next rising starts 10 higher (30, 40, ... 60) |

| Ending | When |
|---|---|
| `unity` (historical) | Wende, revolution at 100, all four powers consent; a human GDR votes first (`cwp_die_wende.7`) |
| `two_democracies` | Wende, revolution at 100, and a power blocks for 12 months, or consent is missing for 36 months, or the human GDR votes no |
| `aligned` | outside the Wende, 12 months of `cwp_tmpl_dn_aligned`: same camp, both communist, both elected, or relations 50 without rival blocs |
| `one_state`, `void` | one state, or none, for 2 months |

Every ending names its cause through `common/customizable_localization/cwp_germany_custom_loc.txt`: `cwp_sit_de_cause` (what opened the Wende: Moscow, unrest, flight, living standards, the party), `cwp_sit_de_denied` (who withheld unity), `cwp_sit_de_alignment`, `cwp_sit_de_survivor`. A failed rising is no ending; the counter `two_germanies rising_crushed` records it, together with June uprisings put down by tanks.

Fifteen years after the entry opened, or after the last failed rising, Moscow is asked what the GDR is worth (`cwp_two_germanies.8`), and again every ten years: pay for it, or withdraw the guarantee. The count is `cwp_sit_de_review_months`; Ostpolitik and a return to Hallstein do not touch it. An AI that lives worse than the USA withdraws in about 22% of reviews, 30% after the Moscow Treaty.

Every ending also takes the Wall down (modifier and `cwp_tg_wall`), so the migration script counts the border as open.

### One bar with two meanings

The engine offers no way to hide a scripted bar, so there is one bar, `cwp_sit_de_bar`. In the cold chapters it is GDR Legitimacy, in the Wende the Peaceful Revolution; the chapter change sets the value, `desc` switches the label, and plain `if` blocks around the `progress_condition`s keep the other chapter's factors out. Effects go through `cwp_tg_shift_legitimacy` and `cwp_dw_shift_revolution`, which do nothing in the wrong chapter. The loc keys `cwp_tg_legitimacy_bar` and `cwp_dw_revolution_bar` are the names of the two meanings, not bars.

Legitimacy a month: open border −0.5; living standards below GER's −0.5, at least equal +0.5; Soviet backing +0.5; one-party rule −0.5; Hallstein −0.25; the Soviet Union in the GDR's bloc and poorer than the USA −0.5; Wall, Stasi, consumer socialism +0.5 each; Basic Treaty +0.5, and −0.5 while living standards are lower; 20% radicals −1; Moscow's guarantee withdrawn −2.

Revolution a month: 10% radicals, the open Wall, the guarantee withdrawn +1 each; the Round Table +1.5; a government with neither Round Table nor crackdown +0.5; the crackdown −3; Soviet troops −1. The halves are there so that no combination adds up to 0: the bar always moves, and the chapter always ends.

### Who can do what

| Country | Hallstein and Ostpolitik | Die Wende |
|---|---|---|
| DDR | the Wall (while people leave), Stasi, consumer socialism | open the border, Round Table, crackdown |
| GER | Ostpolitik, then one treaty at a time (Moscow, Warsaw, Basic Treaty); Freikauf | credits for Moscow |
| RUS | the Berlin ultimatum (Hallstein) | consent, wait, block |
| USA, GBR, FRA | events | consent, wait, block |

Stasi, consumer socialism, Freikauf, Round Table and crackdown are standing stances (`cwp_stance_*`); a change to or from the Wende ends those of the chapter that closes. The Warsaw Treaty is skipped if there is no Poland. The Moscow Treaty needs relations with the Soviet Union of −20 (they stood at −20 in the 1958 save, and adopting Ostpolitik adds 10). The Basic Treaty needs the Moscow Treaty, the Wall and Moscow's guarantee; a refused offer can be repeated after five years. The AI takes up Ostpolitik once the Wall stands, no Berlin crisis runs and `ig_trade_unions` or `ig_intelligentsia` governs. US-Soviet relations play no part: they stay far below zero in every run seen.

### Moscow's guarantee

The guarantee is the game's own treaty: a money transfer or military assistance article from RUS to the GDR. `cwp_tg_support_sync` reads it each month. The Sinatra Doctrine (`cwp_tg_support_withdrawn`) is Moscow's own withdrawal from it, set through `cwp_aid_treaty_on_actions.txt`; a treaty that returns ends it. Events can do the same (`cwp_tg_leave_guarantee`). The AI signs by a 25% monthly chance. It leaves by a 4% monthly chance while it lives worse than the USA under détente or has 20% radicals. After a withdrawal it does not sign again for fifteen years, and never during the Wende; a treaty the engine's own AI signs in that time does not bring the guarantee back. A human Soviet Union can. A Soviet Union that never signed counts as standing behind the GDR. If the GDR's patron renounces intervention in its whole bloc ([ebloc.md](ebloc.md)), that counts as a withdrawal and nothing restores the guarantee; if it leaves the GDR alone, `cwp_ebloc.14` asks whether that holds for all allies. A rising put down in the GDR counts as troops sent into an ally.

### The Berlin crisis

In the Hallstein chapter Moscow can demand, once per game, that the western powers leave West Berlin: East Germans must be leaving through it, legitimacy at 40 or less, relations with the USA −20 or lower. It costs influence and 20 relations with the USA, and more people leave (legitimacy −5).

- **The West** (`cwp_two_germanies.9`) stands firm (a garrison cost, Bonn +10) or offers talks (Moscow +10, Bonn −10). Only the USA can give the city up: prestige −20 for the three powers, Bonn −40, and the GDR closes the border.
- **Moscow** (`.10`), a month after Washington's answer, lets the GDR build the Wall, drops the demand (prestige −15, or no prestige loss if talks were offered; USA +20), or signs a separate peace (−20 with all three, GDR +20).

The Wall at any moment ends the crisis, and all parties hear of it (`.2`). If it ends otherwise, `.11` tells the two German states and the western powers how. The mod has no tension meter: US-Soviet relations are the measure, as in the other Cold War areas.

### Testing

Console: `event cwp_die_wende.90` makes both states sovereign and opens this entry; `event cwp_die_wende.91` empties legitimacy, so the next month opens Die Wende.

## Afterwards

`common/on_actions/cwp_germany_dn_hook_on_actions.txt` gives German countries the peaceful switch `cwp_tmpl_dn_unify`, so after `two_democracies` or `aligned` the two states can unite by consent through `je_cwp_tmpl_divided_nation` ([cold-war-templates.md](cold-war-templates.md)). While one of the two German entries involves both, the template stays out (`cwp_tmpl_pair_in_bespoke_je`).

When the GDR's player accedes, `cwp_gq_player_follows_gdr` moves them to the Federal Republic before the annexation, unless a human holds it.

## Siblings: the Austrian State Treaty and the Saar (`cwp_austria_saar.txt`)

**`je_cwp_austrian_state_treaty`** (AUS and the four powers) is a checklist: Austria pledges neutrality and buys back the Soviet-held assets, the Soviet Union and the USA consent, and no devastated Austrian state lacks the Emergency Relief decree. Moscow's AI consents once Austria has pledged and the FRG is sovereign or Germany is neutral.

**`je_cwp_saar`** (FRA and GER) opens once the FRG is proclaimed. When both agree to a referendum, the Saar votes: rejection 65 (+10 if the FRG is sovereign), the European statute 35 (+15 at relations of 50). The Saar is part of STATE_RHINELAND, so nothing changes on the map.

## Tuning lessons

- `ai_chance` acts per AI evaluation, and evaluations are frequent only in an entry's first months. A button meant for a condition that comes true years later needs about 25; a base weight of 1 can fire in the first months, so use 0 or 0.05.
- Deutsche Mark: 50 of 51 runs of 24-26 November got it, median June 1948. Early Marks came from a standalone Marshall aid bonus, since removed.
- In the saves of build 5a096d598 US-Soviet relations stayed near −57 to −77 through the 1950s, legitimacy stood at 62 in 1958 with an open border, and Soviet radicals were always few. Hence the poorer-patron factor, the fifteen-year rule after a withdrawal and the Moscow review.
- **How long Germany stays divided** (target 35-50% in 1991, and as much for unity) is an estimate from a simulation outside the game, on assumed rates. It depends most on how often Moscow renounces intervention for its whole bloc between 1975 and 1991, because that ends the guarantee without a review: never = 47% divided and 42% united, in 30% of runs = 37% and 52%. Measure that share in the first runs to 1991. The lever is the AI weight for paying in `cwp_two_germanies.8` (now 7): each step up keeps Germany divided in about 3% more runs.
- Names come from the literature or plain description (Jack, 18 November 2026).

## Untested in game (24 December 2026)

One bar with a switching label and `if` blocks; the counters in the status tooltip; whether `set_bar_progress` in the entry's `immediate` holds (in the regional struggles it did not: on 5 February 1946 the Middle East bar still stood at its start value, so `cwp_th_open_entry` has it set again a day later); the return from a failed rising; ending shares. Open: the merged zone's characters and relief decrees after the Bizone; a run without the USA gets no Deutsche Mark.

## Research brief (certainty: C certain, P probable)

| Fact | Certainty | Used in |
|---|---|---|
| Land reform in the Soviet zone from Sept 1945, estates over 100 ha, "Junkerland in Bauernhand" | C | land reform button |
| SED founded 21-22 April 1946 by merging KPD and SPD in the Soviet zone; Pieck-Grotewohl handshake | C | event .9 |
| Bizone in force 1 Jan 1947; French zone joined in 1949 (Trizone) | C | buttons, events .2/.3 |
| Currency reform in the western zones 20 June 1948; Soviet counter-reform days later | C | button, event .4 |
| Berlin blockade 24 June 1948 to 12 May 1949; Reuter's "Ihr Völker der Welt ... schaut auf diese Stadt!" speech, 9 Sept 1948 | C | events .5-.8 |
| Basic Law 23 May 1949; FRG provisional "until all Germans decide freely" (preamble paraphrased) | C | event .10 |
| GDR 7 Oct 1949, Pieck President, Grotewohl Minister-President; the People's Council became the provisional Volkskammer | C | event .11 |
| Stalin Note 10 March 1952: united, armed, neutral Germany; rejected by the West | C | button, event .12 |
| 17 June 1953 uprising after a 10% norm increase; put down by Soviet troops | C | event .18 |
| FRG sovereign 5 May 1955 (Paris Agreements), NATO 9 May 1955; USSR recognised GDR sovereignty 1954-55 | C | events .15-.17 |

Second entry: Hallstein Doctrine 1955, Berlin ultimatum November 1958, Wall 13 August 1961, Moscow and Warsaw Treaties 1970, Basic Treaty 21 December 1972, Monday demonstrations and opening of the Wall 1989, Two Plus Four Treaty 12 September 1990, accession 3 October 1990 (all C).

<details>
<summary>History of this area</summary>

- 17-21 November 2026: three separate entries, bars slowed by half, four-power unity bar replaced by the accord checklist, sovereignty given its own phase of the western bar.
- 23-28 November: Deutsche Mark weights, occupation statute, relief decrees.
- 10-18 December: Bizone on the map, divided-nation hook, stances instead of repeat buttons, the guarantee read from a treaty, Marshall aid as a pact.
- 21 December: a human GDR is asked before it is annexed.
- 24 December, after an independent review: Moscow's review counted from the opening (it never came in a game that changed chapters), the Wende bar made to move in every combination, eastern treaties freed from US-Soviet relations, `.11` added, the Wall removed at every ending.
- 24 December: `je_cwp_ostpolitik` and `je_cwp_die_wende` folded into `je_cwp_two_germanies`; the "lasting division" ending dropped (a stable division is the resting state); Berlin crisis added.

## East Germany's map color (Jack, 2026-12-26)

Puppets and occupied countries take their overlord's color. From its proclamation on (Soviet Control Commission, then sovereignty) the GDR shows its own, which was yellow, so while it is a communist state it is now a brick red of its own (`cwp_communist_east_germany` in `common/dynamic_country_map_colors/`, color in `cwp_cold_war_colors.txt`): reddish, but not the USSR's red.

## Chapter 2: the two Germanies (`je_cwp_two_germanies`)

Contextless, same group as chapter 1. Activates once chapter 1 has left both states sovereign (`cwp_gq_frg_sovereign`, `cwp_gq_gdr_sovereign`) and GER and DDR exist. Involved: GER, DDR, USA, RUS.

| Bar | Start | Up | Down |
|---|---|---|---|
| `cwp_tg_legitimacy_bar` GDR Legitimacy | 50 | DDR SoL at least GER's (+1), Soviet backing (DDR in a bloc RUS leads), the closed border, Stasi, consumer socialism, Basic Treaty recognition | Republikflucht (open border and lower SoL), lower SoL than GER, Moscow's guarantee withdrawn (−2), contact ≥ 60 (Western television), radicals ≥ 20% |

Buttons: DDR closes the border (only while East Germans are leaving for a better-off West; AI at legitimacy ≤ 35), Stasi, consumer socialism; GER Ostpolitik (AI likelier under détente or with the trade unions in government), Basic Treaty offer (a condition list, not a bar: Ostpolitik adopted, détente with US-Soviet relations ≥ 20, the GDR's border closed, Moscow still backing the GDR; the GDR may refuse), Freikauf; RUS withdraws or reaffirms its guarantee (AI weight only when the Soviet Union lives worse than the US under détente, or has many radicals).

While the border is open and the GDR lives worse, DDR carries `cwp_tg_republikflucht` and GER `cwp_tg_refugees`.

Outcomes: **Die Wende** (legitimacy 0, historical; adds radicals in the GDR; chapter 3 will take over from here), **a lasting division** (legitimacy 100, Basic Treaty, DDR SoL at least GER's), **one German state** (either state gone). The Wall, Ostpolitik and the collapse all come from choices and state; there is no date.

## Chapter 3: Die Wende (`je_cwp_die_wende`)

Contextless, same group. Activates when chapter 2 ends in the Wende outcome (`cwp_tg_wende`) and both states exist. Involved: GER, DDR, USA, GBR, FRA, RUS.

| Bar | Start | Up | Down |
|---|---|---|---|
| `cwp_dw_revolution_bar` Peaceful Revolution | 30 | DDR radicals ≥ 10%, the border opened, Moscow's guarantee withdrawn, the Round Table | the crackdown (−3), Soviet troops still guaranteeing the regime (−1) |

Buttons: DDR opens the border (once, not during a crackdown), holds a Round Table (stance, authority price, not during a crackdown), or cracks down (stance, only before the border is open); each of the four powers consents, waits or blocks (stance is a country variable `cwp_dw_consent` / `cwp_dw_block`); GER offers Moscow credits (raises the Soviet AI's weight to consent). AI: the US consents at once, Britain and France once the US has and the revolution is at 70, the Soviet Union mainly once it has withdrawn its guarantee and been paid.

Outcomes: **Unity** (revolution at 100 and every existing four power has pressed *Consent*, shown as a checklist: GER annexes DDR with incorporation, historical), **a democratic GDR** (the revolution has won but a power has blocked unity for 12 consecutive months, counted in `cwp_dw_deadlock_months`: the GDR enacts a parliamentary republic and universal suffrage), **the regime holds** (revolution at 0). Chapter 2 now also sets `cwp_tg_wende` on its Wende outcome.

## Siblings: the Austrian State Treaty and the Saar (`cwp_austria_saar.txt`)

**`je_cwp_austrian_state_treaty`** (contextless: AUS and the four powers). See "Austria: whole and nobody's subject" at the end of this file. **No bar: a checklist.** The older notes in this file that call Austria a Soviet subject describe builds before 23 Dec 2026.

**`je_cwp_saar`** (contextless: FRA and GER). It activates once the FRG is proclaimed, and France holds `cwp_saar_economic_union`. The Saar is part of STATE_RHINELAND on the vanilla map (it has no state of its own), so the JE is economic and political only. When both governments press *Agree to a Saar Referendum*, the Saar votes: rejection is weighted 65 (+10 if the FRG is sovereign) and acceptance 35 (+15 if French-German relations ≥ 50). Rejection (historical, 1955) returns the Saar's economy to Germany; acceptance keeps a European statute.

**Parent JE with a chapter widget: not built.** The chapters already follow each other through flags, and a custom widget adds GUI risk (crash-fix rule R9) for little gameplay. It can come later if the dev meeting wants it.

## Chapter 1 rework: the four-power accord as a checklist (2026-11-18)

Following `docs/agents/je-design-patterns.md` (pattern 2, competing checklists), `cwp_gq_unity_bar` is gone. Each occupier has a stance: the *All-German Government* button toggles `cwp_gq_backs_central_government` on the country. Potsdam sets the starting stances: the US, Britain and the Soviet Union back central administrations, and France (not a Potsdam party) does not. Two lists now compete:

- **An all-German government** (an outcome, its trigger shown as a checklist): all four powers back it, Germany still has one currency, and neither German state has been proclaimed. Germany is then united and neutral (event .21: the core zone proclaims, annexes the DDR and stays out of the blocs).
- **The Basic Law** (milestone): the accord has broken down, the Deutsche Mark is in, the Trizone exists (or there is no French zone), and Western integration is at 60 or more.

AI: Washington and London drop the accord once Soviet consolidation reaches 25. Paris rarely joins it (weight 0.2, and only after its reservations end). Moscow keeps backing it. The Bizone, Marshall aid and currency-reform AI now read the accord and the Soviet bar, not unity.

## One twist per situation (Jack's team, 2026-11-18)

Not everything should be bar management. Each situation now has its own shape: chapter 1 is a two-bar tug-of-war (Western integration against Soviet consolidation) with competing checklists for its ending and the Berlin crisis on top; chapter 2 has one bar (GDR legitimacy) and a path choice: the Hallstein Doctrine (the default; isolates the GDR abroad, −0.25 legitimacy a month) or Ostpolitik, which adds the sub-entry `je_cwp_ostpolitik` for GER, a mission list of three treaties (Moscow: relations with the Soviet Union at least 0; then Warsaw, accepting the Oder-Neisse line; then the Basic Treaty with its conditions); chapter 3 has the revolution bar plus a four-power consent checklist with a deadlock clock; Austria is a pure checklist with a buy-back mission; the Saar is a two-key referendum with no bar.

## Run 16ccecae3 (2026-11-18, 1946-1960): chapter 1 on schedule

Bizone 1946, the US and Britain drop the four-power accord in 1947, Deutsche Mark, blockade and airlift in 1948, both states proclaimed by October 1949, the Stalin Note in 1950 (rejected), the FRG sovereign in mid-1954 and the GDR in early 1955; chapter 2 then opens. Two fixes followed: Austria never got its treaty, because a subject belongs to its overlord's power bloc, so the "no bloc" condition and the neutrality button's bloc check could never pass (both removed; neutral Austria leaves any bloc on signing). And GDR legitimacy hit 100 by late 1956, so the Wall was never needed: living as well as the West now gives +0.5 (was +1), and one-party rule (`law_single_party_state`) costs −0.5.

## Names come from the literature (Jack, 2026-11-18)

Player-visible names use established terms from the historical and political literature, or plain description, never invented coinages. Applied here: the Soviet bar is *Sovietization*; Moscow's withdrawal and return of its guarantee are the *Sinatra* and *Brezhnev Doctrines*; flavour lines use period terms (Stunde Null, Bizonia, Trizonesia, Luftbrücke, Zwangsvereinigung, Arbeiter-und-Bauern-Staat, Bonn Republic, Paris Agreements, Volksaufstand, Systemkonkurrenz, Wandel durch Annäherung, Mauerfall, the Chinese solution, the third way, die kleine Wiedervereinigung) or sourced quotations.

## Occupations that never ended (2026-11-20/21, history-divergence review)

In runs to 1962 the FRG stayed occupied in 2 of 3 runs, Austria in 2 of 3, and the GDR with it, since its sovereignty waits for the FRG's. In those runs the −2 a month Occupation Statute cancelled the always-on factors (Bizone, Trizone and Deutsche Mark, +1.5) and the bar stalled near 97 below its threshold of 100.

**First fix** (f7b5bdc8e): the statute was graded by Bonn's legitimacy, and the buttons' AI weights were raised. Batch run 1120211108-batch-1f23 overshot. Saves show GER's legitimacy at 92 to 98, so the light −0.5 statute applied; the FRG was sovereign in October 1950 and the GDR in February 1952. Raising the button weights had Austria pledge, buy back the assets and sign in 1946, because Moscow's consent no longer waited for anything. So the AI does press these buttons, and the earlier stall came from weights that were too low.

**Third shape** (after batch d204: with the second fix the bar fell from 58 to 13 between 1952 and 1958, because radicals and allied quarrels outweighed the always-on inputs; France also joined the Trizone only in 1950):
- **FRG.** The western bar has two phases. Before the Basic Law, the zones' integration drives it: the Bizone, Trizone, Deutsche Mark, Marshall aid, Länder governments and recovery count only in this phase. At the Basic Law the bar is set to 60. After it, the bar measures the occupiers' readiness to end the Occupation Statute (the bar's tooltip says so). The inputs then are: a stable Bonn democracy +0.5 (GER legitimacy at least 50; a shaky Bonn gets nothing, so the bar stalls rather than reverses), fear of Soviet expansion +0.25 (Sovietization at least 50; it carries on from the first phase, as Korea and the rearmament debate did), allies agreeing +0.25, European integration +0.25 (relations with France at least 25), and an airlift +0.5 if a blockade comes late. Against them: radicals −0.25, allied quarrels −0.25, an abandoned Berlin −1, and the one-off events (Stalin Note rejected +5 but only from 70, sovereignty refused −20). The net is best +1.25 (about 32 months from 60 to 99), typical +0.5 to +0.75 (52 to 78 months, so 1953 to 1956 for a 1949 Basic Law), +0.25 in the state run d204 showed (stable Bonn, fear, radicals, quarrel), and 0 with an unstable Bonn and no other inputs. Both sovereignty milestones fire at 99.
- **France** joins the Trizone (AI) once western integration is at least 15 and Sovietization at least 30, down from 25. Since 22 Dec 2026 the weight rises by a further 25 once the Deutsche Mark circulates in the western zones: at weight 11 France joined by mid-1948 in 6 of 9 release-candidate runs, by early 1950 in two more and in 1950-52 in the last, and never by 1956 in run 907683274, which left West Germany under occupation (the Basic Law needs the Trizone). Untested in game.
- **Austria.** Moscow's consent AI is +25 once Austria has pledged neutrality and either the FRG is sovereign or Germany was unified as a neutral state, the 1955 sequence. There is a +0.02 long-run fallback after the pledge. Washington's weight is 15. Austria's neutrality weight is 1, or 6 once the FRG exists, and the pulse shim (10% a month for an AI Austria, under the buttons' conditions) is in practice the main path. The buy-back is 0, or 25 once Moscow consents. The treaty is expected within months of the FRG's sovereignty.
- **GDR legitimacy** still reached 100 by 1954 because the East's SoL is at or above the West's (economy divergence 8). Consumer socialism now gives +0.5 instead of +1. The SoL inversion itself belongs to the economy thread.

## The Saar never voted (run 8c95, 2026-11-21)

In batch 8c95 (1946-1962) the Saar journal entry was active from 1948 but neither France nor the FRG ever pressed *Agree to a Saar Referendum*. Their AI weights were 1 plus 5, and in these runs no button with a weight below about 10 was ever acted on; every button the AI did press carried 11 or more. Both now weigh 0.05 plus 25 once the FRG is sovereign (the Paris Agreements paired sovereignty with a Saar statute) or Germany was unified as a neutral state. **The AI thread's probe (2026-11-21) explains it:** `ai_chance` acts like a chance per AI evaluation, and evaluations are frequent only in a journal entry's first months. A button meant to fire on a condition that comes true years later needs about 25. Applied here: the Saar statute (+25 after FRG sovereignty or neutral unity), Moscow's Austria consent (+25 after the FRG's sovereignty), Austria's buy-back (+25 after Moscow consents), the Wall (base 0, +25 at legitimacy 25 or less), opening the border in 1989 (base 0, +25 at revolution 50 or more), the three Ostpolitik treaties (25, reachable only inside the Ostpolitik sub-entry), and the Ostpolitik choice itself (0.05, +25 once the Wall stands and US-Soviet relations are at least 20, +5 more with the trade unions in government). Base weights of 1 were cut to 0 or 0.05 where they would fire in a journal entry's busy first months. Austria's neutrality pledge keeps its pulse shim. The chapter 2 buttons that are pressed early (Stasi 5, consumer socialism 2+5, Freikauf 3) are still to be checked in a run that reaches the 1960s.

## The Deutsche Mark never came (runs of batches f070 and 0d86, 2026-11-23)

On branch fix/gq-currency-reform-ai. In 2 of the 6 staging-batch runs of 23 Nov (f070, 0d86, 1946-1952) the Basic Law never fired: the western bar reached 100, but `cwp_gq_currency_reform` was never set, so no FRG was proclaimed. The USA's Deutsche Mark weight was 1, +5 without the four-power accord, +5 with Marshall aid (11 at most), and the USA's weight to drop the accord was 10 (in 0d86 it backed the accord through 1952). Both follow the rule above now: the currency reform is base 0.05, +25 once the USA has dropped the accord, or Sovietization is at 40 or more (the "two economies" state), or Western integration is at 40 or more with Marshall aid flowing (the London programme), Marshall aid +5 kept (dropped in fix/gq-mark-timing); Washington's and London's weight to drop the accord is 25 once Sovietization is at 25. Nothing reads the date, and a player USA can still keep the accord and the Reichsmark. In the runs where the Basic Law fired (e.g. ba1f) the USA pressed the currency reform early. Risk to check: Sovietization can reach 25 by mid-1947, so the Deutsche Mark may now come before 1948; a Germany measure to 1952 (Deutsche Mark and Basic Law year, FRG/GDR status per run) was checked in the 26 Nov runs: see "Mark timing" below. Dropping the accord sooner also makes the neutral-unity outcome rarer. Still open: the button is visible only to the USA, so with no USA there is no currency reform (the blockade code already falls back to GBR).

**Mark timing (2026-11-26, branch fix/gq-mark-timing).** The 51 staging-batch runs of 24-26 Nov that carried fix/gq-currency-reform-ai (1946-1952): the Deutsche Mark came in 50 of 51 (median June 1948), the FRG in 49 of 51 (median November 1949), the GDR in 49 of 51 (median July 1950); before the fix the FRG came in 4 of 6. But 11 of 51 Marks came before 1948 (4 in 1946). In 9 of those 11 the USA still backed four-power government and both bars were below 40 at the next sample, so they came from the base weight plus the standalone Marshall aid +5, with Marshall aid already flowing in 1946 in the runs checked (the Marshall button is weight 1 in the JE's first months). Change: the standalone Marshall +5 is gone; Marshall aid still counts through the western path (western bar 40 or more). The accord drop stays at Sovietization 25: in 38 of the 39 Marks from 1948 on, the USA had already dropped the accord, so that drop is what times the historical Mark, and moving it to 35 (considered) would push the median late. Note that the Marshall modifier lasts 5 years, so a 1946 Marshall aid keeps the western path armed until 1951 and in practice it reads "western bar 40 or more"; the 2 remaining early Marks came after an early accord drop or a fast western bar. Still open: the Marshall aid and Trizone buttons can fire in 1946 at weight 1; if early Marks persist, cut their base to 0.05. Measure also the runs with no Mark by 1950 (the stall case of f070/0d86 now rests on the 0.05 base when Sovietization stays below 25 and the western bar below 40).

**Open: occupation status after proclamation.** In 3 of those 6 runs the FRG and GDR were proclaimed on time (1949) but stayed `subject_type_military_occupation` until sovereignty, so `gov_military_occupation` overrides the Basic Law's laws (a US general rules Bonn) and the econ_bench milestone "West Germany a pluralist democracy" reads them as occupied. A separate "occupation statute" subject type is a design thread of its own (about 20 files reference the occupation type); not in this branch.

## Known gaps and decisions for review

- **Tuning (2026-11-17, shared observer run c609c12fb, 1946-1956):** the first rates were about twice too fast (Bizone 1946, blockade over in 1947, both states proclaimed in 1948, both sovereign by 1949, chapter 2 active in 1949). Every bar factor was roughly halved, the Occupation Statute drag raised to −2, one-off unity hits reduced, and Moscow's AI now recognises GDR sovereignty almost only after the FRG is sovereign. Target: Bizone around 1947, Basic Law and GDR around 1949, sovereignty around 1955. Re-check on the next shared run.
- **Pacing round 2 (2026-11-18, shared run e638a85ce, 1946-1960):** after round 1 the AI spammed four-power talks (Moscow and London), unity climbed from 37 to 74, and the Basic Law (needs unity < 50) never fired, so the currency reform waited until 1955 and Austria and the Saar never started. Talks now add +1 only while unity is below 50 (+0.25 above), a new "two economies" factor (Bizone with Soviet consolidation at 40 or more) pulls unity down, the talks AI is mostly Moscow's and only while unity is below 50, and the currency-reform AI acts at unity 40 or less. GDR sovereignty becomes possible only after the FRG's (or with no West left); in the run the GDR was sovereign in 1953 with the West still occupied. Austria: Moscow's USIA AI weight lowered (it cancelled the talks factor) and a small Soviet consent weight once neutrality is pledged.
- **The Basic Law sets laws:** parliamentary republic, universal suffrage, independent judiciary, and adds the amendment `cwp_amendment_basic_law` (militant democracy) to the governance law (format from #841). In the observer run the FRG kept the occupation package's presidential autocracy.
- **The FRG joined the US in a Korean war (1949)** through its bloc. That is a NATO/bloc question for the blocs thread, not a German one.
- **The western zones own Austrian states** in the 1946 history (AOZ in STATE_AUSTRIA and STATE_TYROL, BOZ in STATE_STYRIA and STATE_TYROL, FOZ in STATE_TYROL). Agreed with the history thread: AUS will own all Austrian land at start, so chapter 1 moves no states. Until that lands, those states go to the Federal Republic at the Basic Law.
- **GER is tier `empire`** in its country definition; the dynamic names cover the name, but check ruler titles in game.
- **Chapter 2 hand-off:** copy the final bar values to globals when chapter 2 exists to read them (not now: an unread variable is a log line).
- **Berlin is not divided on the map**: DDR owns all of STATE_BRANDENBURG. The blockade is therefore modelled through variables and modifiers, not territory.
- **GER formable** (#783 makes GER formable by any north German country with 63% of its culture states). A western zone or the DDR could form GER outside this JE. The formable should require the German question to be concluded, or not be a zone (to settle with the history thread).
- Not built yet: the parent JE with a chapter-list widget (see above).

## Relief in occupied areas (Jack, 2026-11-28, branch `history/start-situation`)

Jack: the military occupation works with decrees, and the occupation JEs reward keeping them up. The Emergency Relief decree's authority falls on the occupier (start-situation.md, "Relief in occupied areas"); "devastated" is the decree's own test (`devastation > 0.2`), so every term below ends by itself as devastation clears (the trigger reads a fraction, so about 1.3 years from 60; confirmed in game 4 Dec 2026, decrees.md).
- **German question:** western bar +0.25 (`cwp_gq_western_bar_garioa`) while every devastated West German state has the decree and at least one does, -0.25 (`_unrelieved`) while any lacks it; Soviet bar -0.25 (`cwp_gq_soviet_bar_unrelieved`) while a devastated Soviet-zone state lacks it.
- **Austrian State Treaty:** the relief condition was replaced by "reconstruction begun" (`cwp_recovery_begun`) on 2026-12-23, when Austria stopped being a subject.

## Reunification after the chapters (2026-12-10)

Jack (10 Dec 2026): aligned Germanys should reunify. Once the German chapters have ended, a German pair falls to the shared divided-nation template (`je_cwp_tmpl_divided_nation`, docs/agents/areas/cold-war-templates.md). `common/on_actions/cwp_germany_dn_hook_on_actions.txt` gives every country with German primary culture the peaceful-union switch `cwp_tmpl_dn_unify` (no escalation switch), so aligned halves can unite by consent through the template's "Propose a Union". The Wende bar's Soviet-troops factor applies only while the GDR is in Moscow's bloc (fix/wende-soviet-troops).

**No grind buttons (2026-12-18, rule in je-design-patterns.md; sweep plan: project files `je-grind-sweep/judged.md`).** *Chapter 1:* Länder elections and the antifascist bloc are once-only (global flags `cwp_gq_self_government_done`, `cwp_gq_antifascist_bloc_done`; the Western bar term for self-government stops at the FRG's proclamation and the Soviet term for the antifascist bloc at the GDR's). Reparations dismantling is a standing stance on RUS (`cwp_stance_gq_dismantling`): `cwp_gq_reparations` on RUS and `cwp_gq_dismantling` on the DDR hold with no duration; it lapses with `cwp_gq_dismantling_valid` (Soviet zone held, GDR not proclaimed) and every outcome ends it (`cwp_gq_stances_end`). The first adoption costs the Western occupiers 10 relations. *Chapter 2:* Stasi (capacity price), consumer socialism (cost_m) and Freikauf (cost_s) are standing stances (`cwp_stance_tg_*`); prices renew from the JE pulse, every outcome calls `cwp_tg_stances_end`, and Freikauf ends with the GDR. *Chapter 3:* the Round Table (authority price, blocked while a crackdown holds) and the crackdown (legitimacy -20 while in force; blocks opening the border while it holds; lapses when Moscow withdraws its support (`cwp_tg_support_withdrawn`), the AI then drops it; first adoption raises radicals, clears the streets for 12 months and sends event .3) are stances (`cwp_dw_stances_end` in every outcome); credits for Moscow are once per JE (`cwp_dw_credits_done`); the crackdown cannot be adopted once Moscow has withdrawn, nor during a round table (and the round table not during a crackdown). *Chapter 2, Moscow's guarantee (18 Dec, Jack: no JE button that duplicates a game action):* the Sinatra and Brezhnev buttons are gone; the guarantee is the game's own treaty with a money transfer or military assistance article from RUS to the GDR (`cwp_aid_treaty_flows`). `cwp_tg_support_sync` (`common/scripted_effects/cwp_two_germanies_effects.txt`) runs from the pulse of this JE and, once it has concluded, of Die Wende: the first treaty sets `cwp_tg_support_seen`. The Sinatra Doctrine is Moscow's own withdrawal only: `common/on_actions/cwp_aid_treaty_on_actions.txt` chains `on_country_withdrawn_from_treaty` and `on_country_broke_treaty` (root treaty, `scope:withdrawing_country`, `scope:non_withdrawing_country`) into `cwp_aid_treaty_withdrawn`, which sets the global `cwp_tg_rus_withdrew` when RUS leaves a treaty with the DDR (the scripted AI withdrawal sets it too, so the pulse does not depend on the on_action). The pulse then sets `cwp_tg_support_withdrawn` (the flag and the prestige modifier on RUS the Wende and the legitimacy bar read) only while the withdrawing flag is set and no aid treaty flows, and sends the GDR event .5 the first time; a treaty that returns clears them, with +20 relations the first time (`cwp_tg_reaffirm_used`). A treaty that vanishes otherwise (the GDR withdrew, `requirement_to_maintain` failed) is no Soviet decision: the AI Soviet Union signs again, never when the GDR withdrew (`cwp_aid_declined_ddr`). Die Wende's outcomes remove the prestige modifier (`cwp_dw_stances_end`), since the sync stops with the GDR. A Soviet Union that never signs counts as still standing behind the GDR; a player Soviet Union must sign first (diplomacy panel) and then withdraw, and the JE text says so. The savings stance and the 24-month cost modifier are gone: the treaty carries the cost. AI: the AI Soviet Union signs a military assistance treaty (`cwp_aid_treaty_ai_sign`, `binding_period` 5 years, a 25% monthly chance once the GDR exists), withdraws only from a treaty that holds aid articles alone (`withdraw` with break penalties) by a 4% monthly chance while it lives worse than the US under detente or has 20% radicals, and signs again by the same chance once its radicals are under 10%; all untested in game. *Austria:* USIA is a stance on RUS (`cwp_stance_at_usia`, valid while Austria is held and the assets are not bought back; buying them back ends it); first adoption costs Austria 10 relations.

**Marshall aid is a pact (2026-12-18).** The button is gone: the USA proposes the Economic Aid pact (`cwp_cw_economic_aid`) to a western zone or the Federal Republic (`cwp_cw_aid_situation`: AI +60, accept +30). While the pact runs the German question's monthly pulse refreshes `cwp_gq_marshall_aid` on the recipient and `cwp_gq_marshall_aid_donor` on the USA (2 months each); the Western bar term reads the modifier as before. The price is the pact's income transfer.

## A human GDR is asked before it is annexed (2026-12-21)

An AI GDR behaves as before. A human one gets a choice:

- **Die Wende:** once the revolution is at 100 and the four powers consent, the monthly pulse fires `cwp_die_wende.7`. Accept sets `cwp_dw_gdr_accedes`, which the accession outcome then needs. Refuse sets `cwp_dw_gdr_refuses`, which ends the entry in the democratic GDR outcome (recorded as `reformed_gdr`), at the price of `cwp_dw_accession_refused`, radicals and relations with Bonn.
- **Stalin Note:** if Bonn accepts (`cwp_german_question.12` b), the GDR answers in `.22`. Accept unites Germany through the hidden `.23`; refuse costs relations with Moscow and Bonn, `cwp_gq_note_refused` and Sovietization, and chapter 1 goes on as if Bonn had rejected the note.
- **Continuing as Germany:** `cwp_gq_player_follows_gdr` runs `play_as` for the GDR's player just before the annexation, unless a human holds the Federal Republic. It also covers the all-German government (`.21`), which has no choice: the four powers decide there. The order is copied from `05_austria_buttons.txt`; untested in game.
- **Buttons:** *Credits for Moscow* also opens when the Wall was never built; *Block Unity* improves relations with the GDR once per country (`cwp_dw_block_thanked`).

## Austria: whole and nobody's subject (Jack, 2026-12-23)

Jack objected that all of Austria started Soviet: one overlord cannot stand for four occupiers. Three plans were judged (partition, an Allied Commission subject type, a sovereign Austria); he picked "Whole and independent". Untested in game.

- **Start.** AUS owns all Austrian land, has its own map color, market and elected government, and no overlord. The occupation is a status, `cwp_at_occupied` (AUS, not a subject, `cwp_at_concluded` unset). Its name is then "Allied-Occupied Austria". `cwp_at_game_start` (`common/on_actions/cwp_austria_saar_on_actions.txt`) puts relief decrees in devastated states and starts the protection.
- **Protection.** `cwp_at_protect` (start and monthly): the `cwp_at_allied_council` modifier and 60-month truces with the four powers and every neighbor. A distant country is not covered. `cwp_at_relief_update` refunds the authority of relief decrees; no single power is charged.
- **Blocs.** Vanilla's `country_cannot_join_power_bloc_bool` is script-only and nothing reads it, so the rule is `cwp_at_barred_from_blocs` (occupied or `cwp_at_neutrality`), read by the two bloc actions, the bloc, alliance and defensive pact articles, NATO eligibility and the communist bloc template. A regime that rebels with a foreign backer put in power drops the neutrality when it takes the backer's side (`cwp_at_drop_neutrality`). Before this a neutral Austria joined the French, British or Western bloc in 4 of 7 runs. A later Austrian government can take `cwp_at_renounce_neutrality_decision` (AI never does). While occupied, Austria is also left out of the United Nations, the Schuman plan and coups; the European Recovery Program can reach it, as in 1948.
- **Terms of every treaty** (`cwp_at_treaty_terms_met`): the German assets bought back, the consent of all four powers (a power that is gone is not waited for), and reconstruction begun. Neutrality is Austria's choice, not a term.
- **Moscow's AI** consents by its button (+25) after a pledge and the German settlement, as before. The monthly pulse adds two rarer routes that need no pledge, once reconstruction has begun: 3% a month under détente (`cwp_eur_detente`), and 0.3% a month until a Federal Republic is proclaimed (the foreign ministers' talks of 1947-49; about one run in ten over 40 months). They also stop a stuck German question from holding Austria for good.
- **Endings** (targets in outcome-targets.tsv): `state_treaty` 70-82, `treaty_no_neutrality` 8-16, `peoples_republic` 2-8, `void` 0-2, still open 4-12.
- **Trade route.** Austria trades through Italy. When the US bloc merges its markets that route closes and the economy collapses (4 of 15 archived runs show the pattern, 1953-58). Before, joining the US bloc was the way out, which this design closes, so the general rule in `start-situation.md`, "Transit rights when a market is merged", matters most here.
- **Old saves:** Austria is still a Soviet subject there, so the entry ends as void and the general occupation exit takes over.
- **Check in game:** truces stop plays by the USSR, USA, Italy and Yugoslavia (fallback: a guard in the scripted rule `can_start_diplomatic_plays_against`); the name changes when the treaty is signed; bloc invitations are refused with the tooltip; authority and the economy hold for a year; a revolution in Austria leaves the entry running. If Austria is overrun too often, fall back to a Soviet subject type with its own color and government.
</details>
