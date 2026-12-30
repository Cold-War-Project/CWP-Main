# Nuclear forces: arsenals, deterrence, crises, use

Design: project files `sprint-designs/nuclear-weapons/design.md`. Prefix `cwp_nw_` (the weapons programme keeps `cwp_nuc_`). Built on its own branch, one commit per part. **Untested in game.**

## Who builds the bomb

The run of 24 December 2026 (build 5a096d598) had eight nuclear powers in February 1958: Turkey, Iran, Austria and Korea on top of the historical four (France came early).

**Cause, from the saves.** A small country could start with one rival on its border. The rule was meant to ask for a neighbor of three times its population or for two rivals, but one rival of the same size passed: Turkey started 4 days after Iran's declaration of rivalry, Austria and Switzerland 10 and 17 days after Switzerland's. The most likely fault is the inline population ratio (`{ value = root.total_population multiply = 3 }`); the file reading does not prove it, so no ratio is computed any more. The rest made it certain: 5 million GDP was enough, an AI weight of 8 fires within a year, everyone made fissile material at the same speed, and the cost was 5% of revenue for any size.

**Now** (`cwp_nuclear_triggers.txt`, `cwp_nuclear_values.txt`, `cwp_nuc_spread_effects.txt`):

- **Threat.** A smaller country needs a hostile rival with the bomb on its border, or a shooting war in the last fifteen years (`cwp_nuc_fought_neighbor`, `cwp_nuc_fought_nuclear`) and enemies that are still there. For a smaller country rivalry alone does nothing; a major power that is the rival of a nuclear power gets 1% a year before the brakes.
- **Science and industry.** A level 4 university or civil reactors, and GDP 20 million or 60% literacy. Fissile material: 0.3 a month plus GDP steps (25, 75, 200 million), a level 7 university, civil reactors, uranium, espionage. Design: 6 years with GDP 100 million and a level 7 university, otherwise 9; spies, help or wartime work save 3.
- **Cost.** `cwp_nuc_cost`: 2% of weekly revenue from a GDP of 200 million, 5% from 100 million, 10% from 25 million, 15% below that; a crash program doubles it.
- **AI decision.** Once a year (`cwp_nuc_spread_monthly`) with the odds in `cwp_nuc_ai_odds`, tenths of a percent. The decision's own AI weight is only 0 or 100. The engine rounds a fractional chance down, so odds under 10% are rolled in two steps.
- **Protection and pressure.** `cwp_nw_shield` cuts the odds to 5%, 10% or 40% of their value, and makes an AI end a program (`cwp_nuc_ai_abandon_chance`). A friendly nuclear power finds a program out at 25 fissile material and asks for its end (`cwp_nuc.5`), players included; giants and bloc leaders are left alone, and debt does not make them quit.
- **Austria** (`cwp_nuc_barred_by_treaty`): no program under occupation, under the State Treaty (its Article 13 forbids atomic weapons) or while neutral; a running one closes. The decision names the bar.
- An AI program without a laboratory founds one after three years (a smaller university in its largest state makes way): China had no university at all in 1958.

France is at war in Indochina in the simulation until mid-1954.

**Expected**, from a simulation with the saves' economies and guessed rivalries and wars (4,000 runs, not a game run):

| | Share of runs | Median year |
|---|---|---|
| Nuclear powers in February 1958 | 3 in 55%, 4 in 44%, 5 in under 1% | |
| Soviet Union, Britain | all | 1949, 1951 |
| France by 1991 | 99% (43% by 1958) | 1959 |
| China by 1970 | 91% | 1964 |
| India by 1991 | 74% | 1972 |
| Pakistan by 1991 | 37% | 1976 |
| Israel by 1980 | 29% (target 60 to 80) | 1973 |
| Any other country by 1991 | 8% | |

Israel stays under its target because the run gives it an economy of under 1 million and no university; that is a matter for its start, not for this rule.

Watch in an observer run: variables `cwp_nuc_ai_decided`, `cwp_nuc_programme_var`, `cwp_nuc_pressed`, `cwp_nuc_talked_out_of_it`, and the start date of each `je_cwp_nuclear_programme`.

## Arsenals and deterrence

- `je_cwp_nw_balance` (contextless, opened by `cwp_nw_monthly_pulse`) runs everything once a month through `cwp_nw_world_monthly`: rival, AI goal, growth, survival, level, then protection. AI terms only read stored numbers.
- Country variables: `cwp_nw_warheads`, `cwp_nw_goal` (1 to 3), `cwp_nw_survivors`, `cwp_nw_tier` (own level 1 to 3), `cwp_nw_rival`, `cwp_nw_cap`; on any country `cwp_nw_shield` (protection level), `cwp_nw_guarantor`, `cwp_nw_shield_doubted`, `cwp_nw_host`.
- Levels by surviving warheads: under 10, 10 to 199, 200 and more.
- AI terms in `common/ai_strategies`: `cwp_nw_aggression_factor` closes each of the 13 `aggression` blocks (aggression adds across strategies); `cwp_nw_survival_factor` and `cwp_nw_limited_factor` follow the caps in `wargoal_scores`; `CWP_NW_PLAY_DETERRED` in `diplomatic_play_support`. A new strategy with an `aggression` block needs the same line.
- Exempt (`cwp_nw_deterrence_exempt`): the halves of a divided nation (the shared template, and by name Korea, China and Vietnam, whose own entries do not use it), and rebels against their government. Without this the American guarantee would switch off the Korean War.
- Nothing may depend on Cold War camp leaders alone: `cwp_cw_*_leader` freeze when `je_cwp_cold_war` closes. Use `cwp_nw_rival`.
- An AI government in default leaves superiority at once (`cwp_nw_ai_retrench`) and takes it up again only when its debt is under three quarters of its limit.
- Aircraft reach is the bomber coverage below (`cwp_nw_can_reach`), not `military_reach`, which measures an army's route.
- Old saves: a nuclear power without `cwp_nw_warheads` gets a stock from `cwp_nw_setup` on the first pulse.
- Technology `intercontinental_missiles` (era 3) is shared with the space design.

## Buildings

Three state-owned buildings of the group `bg_nuclear_weapons`, only for nuclear powers (`common/buildings/cwp_nw_buildings.txt`, `cwp_nw_sites_*`):

| Building | One level | Later methods |
|---|---|---|
| Nuclear Weapons Plant | 1 warhead a month | 2, then 10 with `guided_missiles` |
| Strategic Air Base | 45 warheads on bombers | 90 `heavy_jet_engines`, 270 `cruise_missiles` |
| Missile Field (`intercontinental_missiles`) | 50 warheads on missiles | 150 `electronic_command_and_control` |

- The force goal says how many warheads a government wants, the plants how many it gets: growth is the smaller of `cwp_nw_growth_wanted` and `cwp_nw_output`. Every site has a "Closed" method.
- **Loaded** is what can be launched: submarines first (16 each), then fields, then bombers; the rest waits in store. No order is larger than `cwp_nw_loaded`. Survivors of a surprise attack are counted arm by arm: 50% of submarines, 15 to 35% of missiles, 5 to 15% of bombers (10 points more with early warning satellites).
- The goal costs 1, 2 or 5% of revenue (it was 2, 5 and 10); the buildings pay their own wages and goods.
- A new nuclear power is given one plant and one base (`cwp_nw_found_sites`, once); for a year, while they hire, all warheads count as loaded (the journal entry then shows as many places as loaded warheads, `cwp_nw_places_shown`). Others' estimates (`cwp_nw_estimate`) err only from 50 warheads on. The United States of 1946 gets plants in Tennessee and Washington and a base in New Mexico at the first monthly pulse.
- The AI orders sites itself every three months (`cwp_nw_ai_order_sites`): `ai_value` is 0 so that nothing else does. Up to five levels stand in one state, never by choice where fewer than 500,000 people live, and no new level is ordered while one lacks half its staff. `cwp_nw_ai_idle_sites` closes plants while the arsenal is full, frozen or too expensive, bases for half a year in default and for two years once missiles and submarines carry enough, and orders none meanwhile.
- To check in a launch: whether the game's own choice of methods for an AI undoes the script's ("Closed", interceptors), and whether variables on buildings work in `cwp_nw_count_sites` (look for `cwp_nw_output` in a save).
- The buildings close with the arsenal (`cwp_nw_clear`), and `cwp_nw_dismantle_lost_sites` removes captured ones.
- Expected from a paper simulation of the script's numbers (history in brackets): United States 235 in 1950 (299), 1,900 in 1955 (2,400), 9,700 in 1960 (18,600), 31,900 in 1970 (26,000); Soviet Union 230 in 1955 (200), 1,350 in 1960 (1,600), 12,800 in 1970 (11,600). Survivors pass 200, the third level, in 1965 and 1967.

## Coverage

- `tools/nuclear/coverage.py` measures the distances between the 36 strategic regions on land (`region_distances.tsv`) and writes two generated files. Run it with `--measure` after a change of state or strategic regions, and with `--check` to see whether the files are current.
- Range: 3,000 km, 5,000 with `heavy_jet_engines`, 7,000 with `cargo_jets` (tankers), 10,000 with `cruise_missiles`. A region in range counts 1, one up to a quarter beyond 0.5.
- Bombers start from states with a manned Strategic Air Base and from the capitals of subjects and hosts (`cwp_nw_host`); from the capitals of bloc partners they count half. So stationing weapons in an ally's country, or a partner leaving the bloc, moves the edge of the map.
- Each nuclear power carries `cwp_nw_r_<region>` (0 to 1), counted monthly by `cwp_nw_measure_coverage`. Read a state's value with `cwp_nw_reach_here` (state scope, `scope:cwp_nw_att` = the bombers' owner).
- Links to air power and rented bases (branch elg7y0) go through stored variables only, so either branch works without the other: the global list `cwp_air_bases` with `cwp_air_wg` and `cwp_air_ad` on its states (`cwp_nw_count_home_air`), and the list `cwp_basing_states` with `cwp_basing_power` (`cwp_nw_measure_coverage`). Until both are in one build the log says these variables are never set.
- What arrives: missiles and submarines always, less the share stopped in orbit and then the interceptors on the ground; bombers by coverage and air defense (`cwp_nw_air_defense`: 10, 30 or 50% shot down, up to 30 points more where tactical air bases cover the country, half as many against stealth aircraft and cruise missiles). Heavy jets under superiority reach everywhere, a quarter of them at least.
- `cwp_nw_can_reach`: missiles, submarines, heavy jets under superiority, neighbors, or bombers that cover the target's capital by half or more.
- Interceptors stand in missile fields (second group of methods): 10 a level with `ballistic_missile_defense`, 30 with `glide_phase_interception`; each stops one missile of an order. `hypersonic_missiles` pass the first kind. Under a signed limit 20 of each kind count. The AI switches them on when its rival has fewer than 350 warheads and off again at 900, and sufficiency aims higher against a rival with 10 or more.
- An order takes warheads from submarines first, then missiles, then bombers (`cwp_nw_draw_arms`).

## Target plan

- A plan (`cwp_nw_plan_effects.txt`) belongs to one country and names up to ten states of one enemy (list `cwp_nw_plan`), an aim and a number of weapons for each state (1, 3, 10, or everything at every state). The window and the AI fire it the same way, with `cwp_nw_fire_plan`.
- Aims: **cities** (all the dead); **forces** (a quarter of the dead, twice the fallout, one warhead destroyed on the ground for each that arrives, 100 places there out of action for two years through the state variable `cwp_nw_site_hit`, a share from 0 to 1); **industry** (half the dead, manufacturing at half throughput, fading over five years). Cities and industry destroy a quarter of a warhead each.
- More than 25 weapons count as a general strike (once a year).
- The AI aims at forces when 20 or more enemy warheads would not survive (`cwp_nw_stands_open`), otherwise at cities.
- `cwp_nw_order_aim` exists only while an order is carried out or counted; without it the old rules hold (all the dead, one warhead for one weapon).
- The event chain `cwp_nw_use.2` to `.4` stays as a second way to give an order, for as long as the window is untested.

## The window

- `gui/cwp_nw_board.gui`, scripted guis `cwp_nw_board_sguis.txt`; the map's shapes and spots are generated by `tools/nuclear/coverage.py`; pictures are `tools/nuclear/art/*.svg`, drawn to `gfx/interface/cwp_nw` by `tools/nuclear/draw_board.mjs`. It needs the shared pieces of the screens branch h8opmf (`cwp_ui_board`, `cwp_ui_world`, `cwp_ui_lamp`, `cwp_ui_chosen`, `cwp_ui_hud_red_button` and the pictures in `gfx/interface/cwp_ui/button`). Draw it without the game with that branch's `tools/gui_preview`.
- The button beside the Cold War clock, below the date, shows the radiation sign in peace, the red button once we may lift the cover, and the open cover after that. The small dull button of the first build was overlooked in game (24 Dec 2026); left of the map lens bar, where the next one stood until 30 Dec 2026, it passed for a lens in another style. A country gets it with its first monthly count: the USA on 1 February 1946.
- Order of acts: lift the cover (`cwp_nw_authorize_release`, public, two weeks), turn both keys (interface variables only), press. The tooltip of each says what is missing.
- `cwp_nw_refresh_board` counts everything the window shows: on opening, after every click, and monthly for a player who opened the window in the last five years (`cwp_nw_board_used`).
- Running cost: a closed window compares `cwp_window` and nothing else. The open one reads stored numbers (`cwp_nw_show_*`, the marks per region); each map layer has one condition; whether we may fire is asked only while the cover is open. The button on the main screen reads `cwp_nw_enemy_now`, noted weekly for players (`cwp_nw_note_enemy`), because asking for an enemy goes through every country.
- The help screen is `gui/cwp_nw_help.gui` (the question mark in the head; [screens.md](screens.md), "The help screen of a window"), its texts `cwp_nw_help_*` in `cwp_help_windows_l_english.yml`. They repeat rules in words and change with them: two weeks for the release, what survives a surprise attack, the number of targets, the price of a first strike.
- The threat key (the eye) shows the reach of `cwp_nw_rival`, the hostile country with the most warheads. The flag below the map is `cwp_nw_plan_foe`, the country our plan aims at; the two can differ. Without a rival the key is dead and its tooltip says why, and each opening starts with our own reach.
- In peace a lock lies over the button and its tooltip says why (`cwp_nw_cover_locked_tt`). Lock, picture and button all ask the act itself (`cwp_nw_lift_cover_sgui`), so a war that starts while the window is open unlocks it at once. In peace that ends at `is_at_war`; in war it goes through the countries, only while the window is open and the cover shut.
- With the space program: early warning satellites (`cwp_sp_has_warning`) add 10 points to what survives of missiles and bombers; orbital defenses stop `cwp_sp_shield_percent` of an attacker's missiles (`cwp_nw_past_orbit`) before the interceptors on the ground, hypersonic ones included, and make a rival whose goal is a secure second strike build the larger force.
- In peace the plan starts against the rival with nuclear weapons, otherwise the largest hostile major power. With no hostile country only the empty flag shows, and the aims are hidden. Only regions with states of the country aimed at can be clicked.
- Words on the screen: the title and names of states. Everything else is a picture, a number or a tooltip.

## At home and before the bomb

- Peace marches (`cwp_nw_home.1`): once for each cause (weapons of another country on our soil, a nuclear crisis, tests in the open air), three years apart, only with right of assembly or protected speech. Giving in sends the weapons home, or stops building and testing for three years (`cwp_nw_freeze`).
- Air raid on a program (`cwp_nw_home.2`): a hostile country with heavy jets next door, in the same strategic region or with nuclear bombers in reach is asked once the program has 40% of its fissile material. Chance 80% times what air defense lets through; a hit takes 50 points. Once in each program; publishing the evidence also ends the danger. Expected: tried by an AI in 10 to 25% of runs by 1991.

## Agreements

- Signing in `je_cwp_usa_arms_control` also writes a common ceiling (`cwp_nw_sign_ceiling`, called by `cwp_usa_arms_sign_pending`): SALT I 1.2 times the larger arsenal, SALT II 1.0, INF 0.8 and the weapons next to the other's core leave. It never raises an older ceiling.
- `je_cwp_nw_reductions`: two arsenals above 1,000, relations neutral or better, both with reconnaissance satellites (`cwp_space_has_reconnaissance`; without the space race, `satellite_communication`); halves the larger arsenal, floor 1,500, once in eight years.
- A ceiling ends in war, or a year after notice (`cwp_nw_notice_button`; the collapse ending of the limitation entry counts as notice).

## Crises

- A crisis is an ordinary diplomatic play with a nuclear power on each side, both in reach of each other, one of them with a stake of 2 or 3. `cwp_nw_crises_weekly` (weekly pulse of the world entry) finds it, saves the two principals and runs the turns; the target's side drives (`cwp_nw_cr_turn`). The variables are listed at the top of `cwp_nw_crisis_effects.txt`.
- AI moves are a `random_list` over `cwp_nw_crisis_values.txt`; events 1 to 4 are for players, whose silence for a week is a hold.
- Two things open a play of their own (`cwp_nw_open_ultimatum`, `dp_humiliation` at escalation 30): weapons stationed next to a rival (`cwp_nw_crisis.5`) and a protected ally losing a war (`cwp_nw_clients_monthly`).
- First launch (24 Dec 2026, combined build): `random_*` weights take numbers only; `position` with `max` picks one item; `type = { }` on a law reads as a building type; `_goal` text is only for an entry with `is_goal_complete`; a lens action needs `lens_toolbar_icons/<key>.dds`.
- Launch of 25 Dec 2026 (1ce67130f): a building holds no variables ("This scope doesn't support variables"), so plants made nothing and bases and fields gave no places. Use `set_local_variable` and `local_var:` in building scope.
- `escalation` is documented as a test, so `cwp_nw_measure` reads it by testing steps of five.
- Giving way (own move, vanilla back-down, the engine's AI back-down, or leaving the side one supports, through `on_diplo_play_back_down` and `on_diplo_play_abandon_side`) sets `cwp_nw_broken_word`: one level less protection for every ally for five years (none, if there was only one). Six months of rest follow every crisis.
- A crisis leaves one modifier (`cwp_nw_crisis_aftermath`), and the next crisis that leaves one replaces it: `cwp_nw_withdrew`, `cwp_nw_prevailed`, either with `_scare` after increased readiness, or `cwp_nw_scare` alone when nobody gave way. Script that asks about a recent scare reads the variable `cwp_nw_scared`, not a modifier.
- "Armistice" ends a war with `end_play` on it: no land changes hands. The game has no known way to end a war on the present front line.

## Use in war

- Two acts: **release** (`cwp_nw_release_button`, public, 5% of revenue, two weeks, at once from readiness 3), then an **order** (the window, or `cwp_nw_strike_button`: country, state, size in events `cwp_nw_use.2` to `.4`; one a month; a general strike once a year). Release ends when no foreign enemy is left in reach, and for an AI when its homeland is no longer overrun. The target is picked in events because it is not known whether a diplomatic action with a target state is offered against a country at war with us.
- Damage: `cwp_nw_hit_percent` in `cwp_nw_use_values.txt`. The dead are taken in fixed steps (`cwp_nw_hit_state`), because `kill_population_percent_in_state` is documented with a plain decimal only.
- Answers after 3, 6 and 9 days (`cwp_nw_use.5` to `.7`), three rounds at most.
- AI first use only when a foreign enemy holds a quarter of the country, by `cwp_nw_ai_war_monthly`; game rules `cwp_nw_ai_first_use` and `cwp_nw_hunger`.
- War support: `cwp_nw_war_support`, one line in `war_support_from_journal_entries`.
- Thermonuclear weapons: event `cwp_nw_use.11`, once, with `guided_missiles`, five years of the bomb and a goal above minimum.

## Stranded weapons

- `cwp_frag_successor_setup` marks each new state (`cwp_nw_mark_successor`); the next monthly count shares the old state's warheads by population (`cwp_nw_share_arsenal`), at least 5% of the people. Only the break-up system does this: a freed colony or a won secession gets nothing.
- When the National Question rework lands too, carry over from the trial build (6848b6cb2): `cwp_frag_in_secession_war_with` in `cwp_nw_deterrence_exempt` and `cwp_nw_valid_enemy`, so a state does not use the weapon on a nation breaking away from it, and the check in `cwp_nw_inheritance_monthly` that nobody returns warheads to a country it is fighting. The trigger exists only there.
- The holder has `cwp_nw_stranded` and `cwp_nw_stranded_owner` and is **not** a nuclear power. Event `cwp_nw_legacy.1`: return them (event 2 asks the old state, which pays aid and guarantees), take control (needs `cwp_nuc_has_minimal_capacity`), or bargain for two years and twice the aid.
- Control taken: the old state may send an ultimatum (`cwp_nw_open_ultimatum` with `KIND = 4`). If the taker gives way or settles, `cwp_nw_yield_arsenal` hands the warheads back. If the ultimatum becomes a war, the war alone does not return them.

## Treaties

- Both are offered by one of the two largest arsenals to the other from `je_cwp_nw_forces`, and are self-contained: the UN branch can set or read `cwp_nw_test_ban` and `cwp_nw_npt` (global) and `cwp_nw_tb_member`, `cwp_nw_npt_member`, `cwp_nw_npt_power` (country).
- Test ban: needs thermonuclear weapons on both sides or a shared scare. Until a power joins, its growing arsenal puts `cwp_nw_test_fallout` on its test site. Members lose that and build a quarter more slowly under superiority.
- Infamy of tests (Jack, 24 Dec 2026). First test (`cwp_nuc.1`): 10 announced, 5 kept quiet; 5 more while others keep to a test ban, 10 more for a member of the non-proliferation treaty (`cwp_nw_first_test_breach`). Thermonuclear test: 5 at the remote site, 10 in the open air at home, 5 more against a ban. Routine tests give no monthly infamy, because nothing on screen would announce it: `cwp_nw_open_air_tests` slows its fading by 20%, `cwp_nw_open_air_defiance` by 40% under a ban. Both apply only while warheads are really added (`cwp_nw_is_testing`). The United States carries the 20% from early 1946: check in observer runs that it stays affordable.
- Non-proliferation: needs four nuclear powers, or three once a test ban is in force. AI countries are asked every five years (`cwp_nw_npt_join_chance`), players by event and later by decision. Members have safeguards on civil reactors, and the yearly odds of the weapons decision are cut to a tenth. A member that builds leaves openly or hides it (15% a year to be found out; a test always gives it away).

## Giving weapons up

- `cwp_nw_give_up_button`, under minimum deterrence only: peace, no hostile nuclear neighbor, and a protector at level 2 or a new government within five years (`cwp_nw_new_government`: coup, revolution, or a new law on the form of government or the basis of power). `cwp_nw_disarm` is the one way out of being a nuclear power.

## Accidents

- `cwp_nw_accidents_monthly`: a weapon lost over a host country, an explosion of waste at home; each at most once in ten years for a country. Both ask whether to admit it.
- `cwp_nw_add_fallout` is the only way to put fallout on a state. It adds to `cwp_rad_dose` on the state region (ten years); the harvest condition Fallout and the contaminated land follow from it ([fallout.md](fallout.md)).

## Check in game

1. After a month: both entries exist for the USA, numbers show, the map mode colors and its tooltip read well.
2. A long observer run: arsenal sizes against the table in the design, and `cwp_nw_peak_arsenal`, `cwp_nw_power_count` in saves.
3. Do the dampers stop an AI from opening plays, and from adding the same goal later in one?
4. The Korean war still happens at its target rate.
5. Crises (needs a player as one side, `debug_mode`): does an ultimatum open a humiliation play at escalation 30; do `end_play`, `resolve_play_for` and `add_escalation` work on a running play; does `leave_plays_supporting` also pull the country out of an unrelated war beside the same ally?
6. Strikes: do the dead shown match the fall in the state's population; does `percent = 0.0006` work; how long does a general strike on about 100 states take?
7. Screens: both entries, the crisis bar, every event window with four or more options, the war support tooltip, the two game rules.
8. A break-up (console: the fragmentation test events) of a nuclear state: the warhead shares add up, event `cwp_nw_legacy.1` appears within three months, the guarantee treaty is created without a log line, and aid paid to two countries at once costs twice (or once, if equal modifiers do not add).
9. Treaties: AI signs a test ban in most runs, but not before both sides have tested for some years; how many countries join non-proliferation; the four buttons do not crowd the forces entry; the two new lines fit in the world entry.
10. Giving up: the entry closes, the modifier `cwp_nuclear_power` is gone, hosts lose the weapons.
11. Accidents: about one of either kind in ten years for a superpower.
12. Who builds: by 1960 nobody outside the USA, USSR, Britain and France; the decision text and its long tooltip fit; event `cwp_nuc.5` names the right country.

## Entries that come back

The engine never opens a concluded journal entry a second time by itself (seen in the saves of run 5a096d598). `cwp_nw_reopen_entries` (`common/on_actions/cwp_nw_reopen_on_actions.txt`, monthly) adds `je_cwp_nw_forces`, `je_cwp_nw_reductions` and `je_cwp_rad_safety` again when their conditions hold: every ending sets `cwp_nw_forces_closed`, `cwp_nw_reductions_closed` or `cwp_rad_safety_closed`. Reductions wait eight years after a signature and two after broken off or void talks. A new nuclear entry that should return needs both parts. Untested in game.

## Orders stand in hidden events

While an event window is open, or a button with `ExecuteTooltip` is under the mouse, the game walks through the option's effects to write the tooltip, `hidden_effect` and the inside of `custom_tooltip` included, without carrying them out. A variable that the effect sets first is then missing when the effect reads it, and error.log fills (run 60269e37e, January 1962: about 2,000 lines a second from `cwp_nw_use.11`). So an option or button never sets a variable and reads it in the same effect. Orders stand in `events/cwp_nuclear/cwp_nw_act_events.txt`, and the option calls the hidden event; the window's keys have plain texts, and the red button reads its text from `cwp_nw_fire_tip_sgui`.
