# Reactor accidents

Civilian nuclear power that can go wrong, up to a large part of a continent uninhabitable. Prefix `cwp_rad_`, event namespace `cwp_rad`. **Nothing here has been run in game.** Jack, 23 Dec 2026: "nuclear power should be able to go horribly wrong. Think rendering large portions of the map uninhabitable", in the spirit of "able to go historically, but also go a little crazy". Two independent plans and a judge; the build follows the judge.

It extends [civil-nuclear.md](civil-nuclear.md) and uses nothing of the weapons content ([nuclear-forces.md](nuclear-forces.md)); the weapons content uses its land levels. To leave it out: delete the `cwp_rad_*` files and the three state trait icons, the line `cwp_rad_can_build_reactor_here = yes` in `common/buildings/06_urban.txt`, the reads of `cwp_rad_clean` and `state_trait_cwp_rad_dead` in the files under "Other systems", and the rows `rad_*` in `outcome-targets.tsv`.

## How it works

1. **Faults.** Every state with a plant has faults (`cwp_rad_faults`, `common/script_values/cwp_rad_values.txt`): old kind of reactor, too few staff, no fuel, low literacy, no workplace safety institution, censorship, unrest, bankruptcy, devastation, occupation. 0-2 sound, 3-4 strained, 5-7 poor, 8+ critical. `je_cwp_rad_safety` opens when a plant is poor and lists the faults of the worst one. The remedies are laws, the institution, production methods, staffing, peace, `decree_cwp_rad_inspections` (2 faults less) and shutting a plant down (it makes no electricity for 5 years).
2. **Accident.** Rolled once a year per plant (`cwp_rad_roll`): contained, partial meltdown (the plant is lost) or major release.
3. **Emergency** (`je_cwp_rad_emergency`, one year). Four conditions: engineers (`light_water_reactors` and literacy, or foreign specialists), money, evacuation (at once, or by button in the first half year), order. Chance of losing the land with 4 / 3 / 2 / fewer met: 4, 15, 35, 65%.
4. **Land.** Three state traits, set only by `cwp_rad_set_level`: uninhabitable (40 years), exclusion zone (20), restricted farmland (10); each falls to the next lower one. Uninhabitable land loses its buildings and 95% of its farmland, and 12% of its people leave every month until 20,000 are left. A country's last habitable state stops at an exclusion zone. What happens to land once it is empty, and the harvest condition Fallout, are in [fallout.md](fallout.md).
5. **Spread.** When a state is lost, every neighboring region rises one level, so land between several lost plants dies too; a plant of 10 levels or more reaches two rings. The crews of all plants within two regions leave, and about four months later each is lost with 25 / 40 / 50 / 80% (sound / strained / poor / critical, war or bankruptcy), a quarter of that if it was shut down in time. At most 60 uninhabitable regions.
6. **After.** The owner cleans the zone (1.5 times as fast), leaves it alone or lets people return early (`cwp_rad.12`). `je_cwp_rad_zones` is the world map of contaminated land.

No date decides anything. The monthly pass over the land runs from `on_monthly_pulse`, not from the entry.

## The odds

Yearly chance of an accident for a plant of 3 to 5 levels: 1 in 2,000 / 600 / 160 / 30 by grade; x0.6 below 3 levels, x1.4 from 6, x2 from 12. Outcomes by grade (contained / meltdown / major): 88/11/1, 70/24/6, 50/30/20, 30/30/40.

A simulation outside the game (101 plants placed by hand on the mod's real state map, 1,200 runs to 2046) gave:

| World | Major release | A state lost | 4+ states lost | 20+ lost | States closed at the worst moment (median / 95th percentile) |
|---|---|---|---|---|---|
| Normal (60/30/9/1% of plants by grade) | 87% | 26% | 5% | 0% | 0 / 8 |
| Careless (15/35/35/15%) | 100% | 99% | 89% | 43% | 28 / 61 |
| Collapse (0/10/40/50%) | 100% | 100% | 100% | 97% | 63 / 92 |

By 1990 about 30% of normal worlds have had a major release, by 2000 about half. The number of plants, their grades and the AI's answers are guesses. Two later changes are not in the simulation and pull in opposite directions: engineers need `light_water_reactors`, and the AI may shut critical plants down. If the country that fights a fire is annexed, the zone stays an exclusion zone. **Count plants and `cwp_rad_grade` in an observer save first**, then tune the first chances in `cwp_rad_roll`, `cwp_rad_em_risk` and `cwp_rad_orphan_chance`.

## Check in game

1. A trait added in play with `add_state_trait` shows in the state panel with its icon and works, also after the state changes hands.
2. `state_construction_mult = -1` stops construction; whatever is finished anyway is removed once a year (`cwp_rad_swept`).
3. `remove_building` for about 75 types in one state, including foreign-owned buildings and queued ones.
4. `add_arable_land` with negative steps; the farmland comes back when the land recovers.
5. Evacuation: `move_partial_pop` every month, the load of 20 or more emptying states, and that the last people stay.
6. `random = { chance = <script value> }` for the second half of the yearly roll.
7. Map colors and tooltips of `je_cwp_rad_safety` and `je_cwp_rad_zones`; the fault and condition lists inside the two `_reason` texts; the status lines.
8. The contextless entry closes when the land is clean and opens again after a later accident.
9. Two claims or two cleanups at once: does the same cost modifier stack or replace the first?
10. A plant that was shut down for five years: does it hire staff again (missing staff is no fault for the first year)? Is `throughput_add = -1` enough against economy of scale?
11. AI building queues in uninhabitable states.
12. `any_neighbouring_state` from a region: does it cross straits?

To see it quickly: in a debug game run `effect = { random_scope_state = { limit = { cwp_rad_has_plant = yes } cwp_rad_major_release = yes } }` for a country with plants, and `state_region = { cwp_rad_lose_land = yes }` for the spread.

## Left out

Strikes on reactors as a war goal, waste accidents (weapons content has one), a safety treaty, sea contamination, a contamination bar. Refugees move with this system's own effect; it doesn't read the mass-migration, climate or disaster-relief content.

## Other systems

Content that picks a state must not pick land people are leaving: `cwp_rad_clean = yes` (no exclusion zone, not uninhabitable), or `NOT = { has_state_trait = state_trait_cwp_rad_dead }` where an exclusion zone is fine.

Done here: destinations of the mass migrations (`cwp_mig_effects.txt`), the immigration and the airlift to Israel (`cwp_isr_land_is_clean` in `cwp_isr_triggers.txt`), small earthquakes, floods and the like (`natural_disasters_events.txt`), and nuclear waste accidents (`cwp_nw_accidents_effects.txt`, only where the weapons content is present; a commit of its own).

Needed once these land too (written in the trial build `claude/project-thread-j3kjr3`, commits eb5dbf16e, 6a6c2b63b and dd0352653):

- Disaster relief: `cwp_dis_effects.txt`. Still open there: when the worst-hit state is uninhabitable, no relief opens for the others.
- Great dam: `cwp_dam_triggers.txt`, `cwp_great_dam.txt`.
- Space: `cwp_space_triggers.txt` (site choice, loss of the site), the clean-up in `cwp_space_effects.txt`, and `building_space_launch_complex` and `building_commercial_spaceport` in `cwp_rad_close_all`. `cwp_rad.8` tells the player that a launch site is given up; the space entry's own closing text should say so as well.
