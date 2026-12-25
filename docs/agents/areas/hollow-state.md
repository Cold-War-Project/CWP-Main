# The slide into corporate rule ("The Hollow State")

A country can hand its public services to private firms one law at a time, and take each back the same way. Nothing
forces it. First launch 25 Dec 2026 (USA, 1946): laws, entry, events and near-future pieces work; the debt modifier
and the government type did not and were changed after it.

## The seven services

`cwp_slide_count_now` counts them; `cwp_slide_recount` stores the count in `cwp_slide_count_var` when a law is
activated and once a year, only for countries with `economic_globalization`.

| Service | Private law | Public answer |
|---|---|---|
| Hospitals | `law_private_health_insurance` | any other health law |
| Schools | `law_private_schools` | any other school law |
| Lobbying | `law_corporatized_lobbying` | any other lobbying law |
| State industry | `law_corporate_deregulation` (needs laissez-faire) | any other corporate law |
| Police | `law_cwp_contract_policing` | `law_dedicated_police` and others |
| Army | `law_cwp_contract_army` | `law_professional_army` and others |
| Records | `law_cwp_contracted_administration` | `law_appointed_bureaucrats` and others |

## What moves a country

- **Toward private hands:** debt over half the limit (`cwp_slide_fiscal_crisis`, +10% enactment) or default
  (`_deep`, +20%), and the industrialists' political strength, which all seven laws raise (a weak push: +5% to +10%
  on top of the +150% that Corporatized Lobbying alone gives).
- **Back:** the stances in `common/ideologies`, and a contractor that goes under. A country with a contract law, in
  default or in a year in which GDP fell 7%, has a 35% chance a year of `cwp_slide.1` to `.3`, at most once in 10 years.
- **AI:** `cwp_slide_ai_private_weight` and `cwp_slide_ai_public_weight` are added to the law weights, the public one only
  to the public law of a service that is in private hands. AI strategies also cap the size of one regressive step
  (areas/regime-change.md), so the new laws sit 5 points from their public neighbour. Corporatized Lobbying is 100
  points from Regulated Lobbying, which only the reactionary strategy can take: AI countries rarely reach seven.
- **Stances:** the Devout have none on the three new laws, Rural Folk none on police and records, and the Petty
  Bourgeoisie none on records. The Industrialists and Trade Unions judge only the private version of the groups added.
- **Far end:** all seven private makes an independent republic a Corporatocracy
  (`common/government_types/cwp_0000_corporatocracies.txt`). The ruler and the way power changes hands stay. Military
  rule, minority rule, Switzerland, monarchies and subjects keep their own type. A country leaves its government type only when that
  type's own `possible` fails (seen in the first launch, and in India, which kept a governor-general for decades), so
  every ordinary republic type starts with `cwp_slide_is_named_corporatocracy = no`: a new republic type needs that
  line too. The file name must sort before the others: of the valid types, the first wins.

`je_cwp_hollow_state` opens at two services and shows which is where. It is opened by script and may come back, so it
must not declare `is_shown_when_inactive` or `possible`. The legitimacy for taking everything back comes once a game.

The contractor is never named: the mod has real companies.

## Near-future pieces (one commit each)

The same tool does something else depending on who holds the service.

| Piece | Technology | In public hands | In private hands |
|---|---|---|---|
| Citizen scoring | `machine_learning` | Social Credit System amendment | Consumer Scoring amendment |
| Patrol robots | `autonomous_vehicles` | a decree, state by state (Order family) | a country modifier, everywhere, half as strong |
| Drones | `infantry_combat_drones` | Combat Drones (existing) | Contract Drones as well |
| Arcology | `hyperdense_urbanism` | Public Housing | Company Town |
| Life extension | `gene_therapies` | lower mortality | longer lives for politicians, resentful poor |

Speed: everything runs on a yearly pulse behind a technology check, or when a law changes. No monthly script.

## Not built

A company that is given a port city and becomes a country of its own. It waits for console tests of company countries.

## To check in game

1. Private laws show their tooltips; the contractor warning shows.
2. The entry opens at two, its two lists fit, its status line shows the right number.
3. All seven: the name and ruler title change, the ruler and election date do not.
4. The three contractor events: money, law change, approval.
5. Observer run 1991 to 2021: countries at 0 to 7, moving in both directions.
