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

One bar with a switching label and `if` blocks; the counters in the status tooltip; whether `set_bar_progress` in the entry's `immediate` holds; the return from a failed rising; ending shares. Open: the merged zone's characters and relief decrees after the Bizone; a run without the USA gets no Deutsche Mark.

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

</details>
