# Espionage

Built 24 Dec 2026 on top of the intelligence service of 23 Dec, whose journal entry (`je_cwp_intelligence`) is gone. **Untested in game.** Nothing here lands until Jack has seen it. Foreign coups are their own commit; they hand over to [coups.md](coups.md).

It works like naval construction: buildings with staff give capacity, a project buys materials month by month, and then it is launched.

## Rules

| Piece | Rule |
|---|---|
| **Capacity** | Staffed levels of the government-owned `building_cwp_intelligence_directorate`, times 1 to 2 by production method (`country_cwp_spy_capacity_add`). Missions use it first, operations hold theirs until they end. While missions need more than there is, the service gives up one country a month with everything in it |
| **Work** | Staffed levels of `building_cwp_black_site` = work a month at each busy desk. Halved if the market is badly short (over 33%) of a good that the desk's hall buys, times 0.6 when quiet, none while the hall is set to No Operation or missions and operations need more officers than we have |
| **Limits** | Black sites in the whole country: superpower 12, great power 8, major power 4, others 2. Desks: one from level 1, two from 4, three from 8 |
| **Materials** | A black site has one hall (production method group) per desk. `cwp_spy_set_methods` switches it to the recipe of the operation. A player who sets the hall to No Operation in every black site pauses the operation |
| **Size of the target** | Capacity: x1, major power x1.5, great power x2, superpower x3. Work: x1, 1.25, 1.5, 2 |
| **Attack, defense** | `cwp_intel_attack` = capacity / 5 (6 at most), `cwp_intel_defense` = capacity / 10 (3 at most), both plus `cwp_intel_tradecraft` (security law, home affairs, late technology, patron). A mole hunt costs 2 attack. Defense also +2 secret police, +3 mole hunt, +2 liaison (both sides) or advisers |
| **Suspicion** a month | Noise x (3 + 0.3 for each point their defense exceeds our attack, 1 to 8), x0.4 when quiet. At 25 the target's lamp lights, at 50 it chooses between two suspects, at 75 it has found the network, at 100 it breaks it up with proof |
| **Odds** | Base + 3 x (attack - defense) - half of what is missing from the stores in percent, 5 to 90. Palace coup +10 if the target's legitimacy is under 40, uprising +15 at 20% radicals. The number on the button is the number rolled, with three exceptions: an officers' coup is decided by the coup system and the number (+30, at most 45) is its head start, a loyal army can put down an uprising that worked (`cwp_spy.31`), and air cover adds 20 to a landing after the order. Launch from 60% of the stores |
| **Proof** | Chance = suspicion after a failure, half of it after a success. Infamy and lost relations only with proof |

**Missions** (standing, `cwp_spy_m_<mission>` lists on the sponsor): station (signals, science, party money and active measures need one, and so do all operations but the counter-coup), signals, science, party money, active measures, liaison and security advisers (friends). They grow for a year, so shuffling them loses.

**Operations** and their numbers (work, capacity, base odds, noise) stand in the `cwp_spy_begin_<operation>` effects. Without foreign coups: weapon design, defector, cable tap, forged letters, election money, sabotage, network attack, assassination. Foreign coups: officers' coup, counter-coup, palace coup, uprising, landing.

**The old service** lives on inside the missions: `science` and `signals` bring the reports of `cwp_intel_events.txt` (designs, defectors, warnings), turned sources and the mole hunt work as before.

**After a change of government** the sponsor stands in the target's `cwp_spy_file` for 25 years. A later government on bad terms opens the archives (20% a year); where speech is protected, the story also comes out at home (4% a year).

**AI:** `cwp_spy_ai_effects.txt`. A change of government abroad: superpower 12% a month, great power 4%, major power 2%, only for countries in one of the camps. Other operations 10%, missions 25%. It keeps 40% of its capacity free of missions and gives up hopeless operations.

## Files

`common/*/cwp_spy_*.txt`, `events/cwp_spy_events.txt`, `gui/cwp_spy_window.gui`, `gfx/interface/cwp_espionage/`, and the older `cwp_intel_*`. The variables are listed at the top of `cwp_spy_effects.txt`. Script and text were generated once from tables; the files in the repo are the source from now on.

**The window** is built from the shared pieces in `gui/00_cwp_ui_parts.gui` (`cwp_ui_*`), merged here from the screens branch. `tools/gui_preview` draws it. It opens with the interface variable `cwp_window` = `intel`. It asks no script while it is open, except two short questions per flag shown (24 at most) and one for the sidebar button: `cwp_spy_look` (`cwp_spy_window_effects.txt`) works all answers out and stores them as `cwp_spy_w_*`, when the window opens, after each click in it, after our events, and once a month for a player who has opened it within a year or has a busy desk. The AI never runs it. A stored answer can be up to a month old, so every button asks its condition again when clicked. A new lamp or button needs its line in `cwp_spy_look`.

**The help screen** (`gui/cwp_spy_help.gui`, the question mark in the head): [screens.md](screens.md), "The help screen of a window". It repeats rules of the table above in words, so it changes with them.

**Missions and operations.** A line parts the keys of the missions from those of the operations, and the desk at its end says that each operation below takes a desk (`cwp_spy_desk_row_tt`). While an operation waits for our answer in an event, its keys are dead and say so (`cwp_spy_miss_answer_tt`).

**Red Scare:** a public trial during `je_cwp_red_scare` raises fear by 8 if the spy worked for the Eastern camp. The combined build changes this call to `cwp_rs_move_fear` with `TT`.

## Unproven, check in the first launch

| # | Question | If it fails |
|---|---|---|
| E1 | Do the great powers of 1946 start with their buildings (`on_game_started_after_lobby`), and is `modifier:country_cwp_spy_capacity_add` above 0 a month later? | Move the start to `common/history/buildings` |
| E2 | Does choosing a flag in the window work (`AddScope('cwp_spy_pick', Country.MakeScope)`)? | Build the scope in the list instead |
| E3 | Do the halls switch recipe within a month, and do the goods show in the market? | See the mission engine notes of the space content |
| E4 | Does an event nobody answers run its default option? If not, desks free themselves after 6 months | Shorten that time |
| E5 | How many operations and changes of government does an observer run to 1989 have? Wanted: 14 to 24 attempts at a change of government worldwide, 30 to 45% of them successful | `cwp_spy_ai_month` chances first, then base odds |
| E6 | Can a turned source be told apart before it ends? | Hide the difference |
