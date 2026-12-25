# Fallout, empty land and settling it again

What radioactive fallout does to land, whether a reactor, a weapon, a test or nuclear waste released it. What has been seen in game is under "Seen in game". Jack, 25 Dec 2026: "a harvest condition for nuclear fallout, and that should apply for both civilian nuclear disasters and for post-nuclear war. With the ultimate consequence is, the province or state becoming uninhabited and able to be colonized later. And colonization should be open and enabled by default. I don't want to re-enable the colonization law group." It is meant as a quiet mechanic: no entry announces it, only the map, two events and the tooltips.

It is one scale, and no step on it is scripted to follow another:

1. **Cloud.** The harvest condition Fallout (`cwp_fallout`, `common/harvest_condition_types/cwp_harvest_condition_types.txt`), intensity 2, 4, 6 or 9 for 1, 2, 4 or 6 years. Only `cwp_rad_cloud` starts it. It never spawns by itself and has no radius: the script picks every region.
2. **Soil.** The three state traits of [reactor-accidents.md](reactor-accidents.md): restricted farmland, exclusion zone, uninhabitable.
3. **Empty.** On uninhabitable land 12% of the people leave every month. At 20,000 the government leaves too (`cwp_rad_give_up`, end of the monthly pass; the owner must be at peace and hold the state): the state falls to **NML, No Man's Land**, a decentralized country that is not on the map in 1946. The last owner keeps a claim.
4. **Settled again.** Any country can colonize NML with the game's own tool (map lens, Establish Colony).
5. **A remnant.** A country can lose any number of states, its capital included, and keeps claims on all of them. A reactor never takes its last habitable state (`cwp_rad_can_die`). Weapons do (Jack, 25 Dec 2026: "you can, in fact, end up with a game over if you get enough nukes"): `cwp_rad.16` tells the country, and when the last 20,000 people are left and it is at peace, its last state falls to No Man's Land and the country is gone. A player then gets the game's own end screen; other players get `cwp_rad.17`.

## Where fallout comes from

| Source | What it does |
|---|---|
| Reactor accident | `cwp_rad_raise_to`, `cwp_rad_lose_land` as before; the cloud follows the level (6 on an exclusion zone, 2 on restricted farmland, 9 on uninhabitable land) |
| Weapons, tests, waste | `cwp_nw_add_fallout = { AMOUNT }` on a state, 1 for weapons that would kill a fifth of the people in a state of 1.5 to 15 million, times the owner's share of the region's people. Adds to `cwp_rad_dose` on the region; the sum does not fade, but ends ten years after the last addition. From 0.4 the cloud has intensity 4; from 0.75 restricted farmland, from 1.5 exclusion zone, from 2.4 uninhabitable |

2.4 takes about 24 arriving thermonuclear weapons on a state, or 7 burst on the ground (aimed at forces). That is for one strike: the first weapons count most, so two strikes of 5 each reach it too. Kiloton weapons hardly reach it, so a war of the 1950s leaves restricted farmland, and an exchange with thousands of weapons empties whole countries. Land contaminated by weapons recovers twice as fast (`cwp_rad_from_war`), and the limit of 60 uninhabitable regions holds for reactors only.

The condition replaces the old state modifier `cwp_nw_fallout` and its monthly pass over every state.

## Colonizing without the colonial laws

It works (see "Seen in game"). From the game's files: the reasons the game gives for refusing a colony (`ESTABLISH_COLONY_*` in vanilla's loc) are no colonial growth, no interest of tier Engaged, out of range, the wrong rank, a truce, a treaty, a diplomatic play there, a technology that a state trait asks for, and another country's claim while that country has an interest there. The others are bureaucracy that does not cover the upkeep, a revolution, and the price of a port on a coast. No law and no institution is on the list. Against it: vanilla's texts for the colony concept and for No Colonial Affairs say that a colonizer needs the institution, and vanilla's AI only wants colonies with the technology and a colonial law. That may only describe a country without growth. Growth comes from `state_colony_growth_creation_factor`, which vanilla's institution gives and which vanilla also hands out through plain country modifiers. So `base_values` gives it to every country. If a launch shows "We do not produce any Colonial Growth", this is the place that failed.

- Speed, estimated from `NEconomy` in the defines (0.1 growth a day for each 10 million people at factor 1, never more than that, shared by all colonies; at most 0.02 of a province a day for each): with factor 1 a country of 10 million people settles a clean state of ordinary size in about 7 years, an exclusion zone in 14, uninhabitable land in 70, up to five at a time. Traits slow it (-50%, -90%).
- `country_tension_decay_mult` in `base_values` should keep the tension with NML low (a decay of about 1,000 points a year against up to 40 for each province taken), so no native uprising starts. NML is the only decentralized country in the mod.
- A new colony gets up to 4,000 settlers from the largest clean state (`cwp_rad_send_settlers`, `on_colony_created`) and `cwp_rad_settled`, so that it is not given up again.
- AI: `stance_colonize_region` in the default strategy, only for empty land that has become habitable, and far more for its own lost land, which a small remnant wants too.
- `cwp_rad.15` tells the last owner when its land can be lived on again: homesteads (+50% speed) or a wildlife reserve (no claim).

## Shared files touched

`zz_vanilla_static_modifiers.txt` (`base_values`), `00_code_on_actions.txt` (Fallout goes to the feed, not a toast), `00_default_strategy.txt` (stance), `cwp_nw_effects.txt`, `cwp_nw_use_*`, `cwp_nw_forces.txt`.

## Seen in game

25 Dec 2026, trial build 3770678c6, the USA in 1946: Establish Colony works on No Man's Land without a colonial law or institution (Tonga: port of level 1, 100K, then a growing colony, 622 days to go, no uprising). Changed after that run, not run yet: the label "Endless" for long conditions (now "Years-long"), the missing sound (`has_animation = no`), and the panel of No Man's Land (`gui/00_cwp_empty_land_panel.gui`, `gov_cwp_no_government`).

## Check in game

1. **The whole idea:** as any country beside empty land, the lens shows Establish Colony, it can be placed, and a day count runs on the colony. `colonial_growth_per_colony > 0` is the trigger to read.
2. NML appears with its name, grey flag and one state; no errors about laws, a ruler, or missing techs. In a save it always holds a ruler and interest group leaders: the engine makes them for every country, vanilla's decentralized ones too. The test is the country panel, which must not show them. A second state joins it; when the last one is settled it disappears, and it can be created again later.
3. A country that loses its **capital** gets a new one and does not break (market, power bloc, armies, government).
4. The claim is on the lost land, and another country with an interest there cannot settle it.
5. `finish_harvest_condition` and `start_harvest_condition_with_params` on the same day leave one condition with the new intensity and length.
6. The condition's icon, tooltip and map color; a strike on 50 states puts lines in the feed, not 50 toasts.
7. After a general exchange: how long the monthly pass takes with 100 to 200 contaminated regions.
8. Financial districts and company headquarters in a given-up state: who owns what they owned?
9. A country whose every state is uninhabitable after a strike: it ends once its people have left, with the game's own end screen for a player and no errors about a dead country.
10. AI countries found colonies only on habitable empty land.
