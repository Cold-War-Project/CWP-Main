# The Secretary-General of the United Nations (`cwp_unsg_`)

Built 24 December 2026 (part of the UN work: un-security-council.md, un-assembly-questions.md, intl-orgs.md). **Untested in game.** To remove it, delete the `cwp_unsg` files and the `unsg` rows in `outcome-targets.tsv`; grep `unsg` first, because the organizations window may read its variables.

One contextless entry, `je_cwp_unsg`, active the whole game; every member is involved. It has no bar and no vote: an election is a short exchange of names with vetoes shown. State layout: head of `common/scripted_effects/cwp_unsg_effects.txt`.

## Election

1. The post opens at the start of the game, three months before a term ends, or when the holder dies, retires or loses their home country.
2. Two weeks to put nationals forward (players get `cwp_unsg.1` and a button; -5% influence for six months, +20 in the ranking).
3. `cwp_unsg_score_countries` ranks every eligible member: independent, at peace, below great power, no permanent member, no bloc leader. A quarter of its relations with each permanent member, -25 for each it is on poor terms with, +10 outside a permanent member's bloc, +15 if it borders a permanent member of the other camp, +20 for a diplomat (trait) who leads nothing, +20 for another continent than the last holder, -60 if it held the post in the last 25 years, and 0 to 24 at random.
4. One name a week. AI permanent members decide at once; the first objection strikes the name and costs -10 relations. Reasons: war, poor relations, the candidate's bloc leader is on poor terms with them (so blocs do not matter before the camps are at odds), lost confidence, holding on to the present holder, or no stated reason (12% for the first name, 2 points less for each further one, never with cordial relations). From the eighth name on only war and cold relations count. Players are asked by `cwp_unsg.2` only when no AI objects.
5. No veto: the Assembly appoints for 60 months. The person is an existing background politician, or a new character aged 52.

In a first term the holder is the first name. If a permanent member vetoes them (AI: standing with its camp below 30), others are tried; other powers whose camp is content object to those with a 50% chance. After five names without a result the Assembly extends the term by 36 months and the vetoing AI power begins a boycott (Lie, 1950). If another name passes, that is Boutros-Ghali, 1996.

**Norway in 1946 is not scripted.** By the starting relations Norway leads the ranking (relations about 35, Trygve Lie's diplomat trait, the Soviet border). Estimate from the numbers, not a run: Norway in about half of runs.

## Standing and room to act

Standing with each camp starts at 50 and returns toward 50 by 0.5 a month. A Council condemnation of a country costs -15 with its camp, one adopted by the Assembly after a veto -10 more, forces sent -10 more; if the aggressor is the holder's own country, -15 with both. Accepted mediation: +10 with both. Room to act is the lower of the two, halved while a permanent member boycotts.

- **Good offices** (room 30 or more, at most once in 12 months, monthly chance half the room, certain if a side asks): a war of three months between governments, a crisis before war, or a divided nation with tension of 50. Both sides answer `cwp_unsg.4` within four weeks. Both accept: `end_play`, a five-year truce and, after a war, the emergency force of `cwp_unq`; for a divided nation -25 tension on both halves. Refusing: -5% prestige for 12 months. Both sides are then left alone for two years after a failure and five after a success. The button to ask shows only in a dispute that fits.
- **Boycott:** a permanent member whose camp's standing is below 25 (AI, 15% a month; players may from below 40, by button). -5% prestige for it. The AI ends it at 40. After 24 months the holder resigns with 5% a month.
- **Home country** (`cwp_unsg.3`): +10 prestige and +25% infamy from its own actions if it leaves the holder independent; or +10 prestige and +5% influence, at -20 standing with the other camp.

## Endings (`info` rows, JE key `unsg`)

appointed, second_term, refused_second_term, term_extended, resigned, mediation_accepted, mediation_refused. Guesses to tune by 1991: 6 to 10 appointments, 2 to 5 second terms, 0 to 3 refused second terms, 1 to 8 accepted mediations.

## Check in a launch

A holder by February or March 1946 with the role shown on the character; the role gone after they leave; toasts with names and reasons; no name twice in one election; a crisis that ends by mediation leaves no war goals; status lines fit on one line. Placeholder icon: the role uses the ruler icon.

## Sources

[1946 selection](https://en.wikipedia.org/wiki/1946_United_Nations_Secretary-General_selection), [1950 selection](https://en.wikipedia.org/wiki/1950_United_Nations_Secretary-General_selection). From general knowledge, not checked: the troika proposal (1960), Boutros-Ghali (1996), Lie's resignation (November 1952).
