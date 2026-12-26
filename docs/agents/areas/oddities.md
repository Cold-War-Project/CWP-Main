# Strange but true stories (`cwp_odd`)

Fifteen rare events built on the strangest true episodes of the Cold War. Written 25 Dec 2026, untested in game.

## Rules

- **They tell what could happen to any country that meets the conditions.** No tags, no dates, no fixed outcome. The gates are game state: a declared rivalry, a shared border, a bloc partner, laws, technologies, the bomb. The text never says that the episode already happened to someone else.
- **Every option does something small.** One modifier of 15 months (`cwp_half_short_modifier_time`; not fading, see [performance-trade.md](performance-trade.md)) and at most a relations change of 5 to 20. Money (`cwp_cost_s`, a year) appears twice, scaled apart from the rest.
- **Tone.** The facts are odd enough. Report them straight, as in [loc-style.md](../loc-style.md); no winks at the player.
- **Rare and cheap.** `cwp_oddities_on_actions.txt` chains one draw into `on_yearly_pulse_country` for **player countries only** (`is_player`), because nobody sees an AI country's story and performance comes first. 25% a year, then nothing for five years (`cwp_odd_recent`), and each story once per country (`cwp_odd_told_<n>`). An observer run therefore never fires them: test with `event cwp_odd.<n> <TAG>`.
- Because only players draw them, the options have no `ai_chance`.

## Stories, gates and sources

The article in the last column was read for the facts on 25 Dec 2026.

| Event | True story | Gate (besides peace) | What the text changes | Source |
|---|---|---|---|---|
| `.1` | 1989: PepsiCo's Soviet trade is settled partly in 17 submarines, a cruiser, a frigate and a destroyer, all for scrap | Command economy, coast, major power, submarines, no Muslim state religion | "Sixth largest navy" is a legend, so the flavor only says "on paper" | [Foreign Policy](https://foreignpolicy.com/2021/11/27/pepsi-navy-soviet-ussr) |
| `.2` | 1945: Soviet Young Pioneers give the American ambassador a carved Great Seal with a passive bug inside; it hangs in the residence for seven years | Rival, radio | | [Wikipedia](https://en.wikipedia.org/wiki/The_Thing_(listening_device)) |
| `.3` | 1976: two American officers are killed over a poplar in the Korean demilitarized zone; the tree is then felled in force, with B-52s in the air | Adjacent rival, military aviation | | [Wikipedia](https://en.wikipedia.org/wiki/Panmunjom_axe_murder_incident) |
| `.4` | 1959: Nixon and Khrushchev argue in the model kitchen of the American exhibition in Moscow | Not communist, communist rival, household appliances | | [Wikipedia](https://en.wikipedia.org/wiki/Kitchen_Debate) |
| `.5` | 1972: Fischer does not fly to Reykjavik until a banker doubles the prize and Kissinger telephones | Rival, television | | [Wikipedia](https://en.wikipedia.org/wiki/World_Chess_Championship_1972) |
| `.6` | 1960s: the CIA's Acoustic Kitty. Whether a taxi hit the cat is disputed, so the text leaves it out | Rival, intelligence agency or secret police, transistors | 20% chance that the cat works; it never did | [Wikipedia](https://en.wikipedia.org/wiki/Acoustic_Kitty) |
| `.7` | 1987: Mathias Rust lands beside Red Square; the defense minister and hundreds of officers are dismissed | Major power, rival, civilian airlines, military aviation | | [Wikipedia](https://en.wikipedia.org/wiki/Mathias_Rust) |
| `.8` | 1962: Vasily Arkhipov refuses to agree to fire a nuclear torpedo from B-59 | Nuclear, coast, submarines, brinkmanship; coastal major-power rival with submarines | Told as the government learns of it, after the danger | [Wikipedia](https://en.wikipedia.org/wiki/Vasily_Arkhipov) |
| `.9` | 1983: Stanislav Petrov reports five missiles as a false alarm, and is later faulted for his logbook | Nuclear, satellites, nuclear rival | | [Wikipedia](https://en.wikipedia.org/wiki/Stanislav_Petrov) |
| `.10` | 1966: a hydrogen bomb is lost off Palomares; a fisherman knows where; the ambassador swims for the press | Nuclear, heavy jet engines, coastal bloc partner | The bombs fall on an ally by design, as Spain was: tankers fly over partners | [Wikipedia](https://en.wikipedia.org/wiki/1966_Palomares_B-52_crash) |
| `.11` | 1979: the Strelzyk and Wetzel families fly over the inner German border | Communist, closed or controlled borders, synthetic polymers, adjacent non-communist country with a higher standard of living (the highest is chosen) | | [Wikipedia](https://en.wikipedia.org/wiki/East_Germany_balloon_escape) |
| `.12` | 1958: the United States Air Force studies a nuclear explosion on the Moon (Project A119) | Nuclear, rocketry, rival with rocketry | | [Wikipedia](https://en.wikipedia.org/wiki/Project_A119) |
| `.13` | 1984: Canada and Denmark leave each other whisky and schnapps on Hans Island | Coastal neighbor on cordial terms; neither has a Muslim state religion | | [Wikipedia](https://en.wikipedia.org/wiki/Whisky_War) |
| `.14` | 1959: the CIA takes apart a touring Soviet Lunik overnight and puts it back | Rocketry; rival with guided missiles | | [Space.com](https://www.space.com/how-the-cia-kidnapped-a-soviet-moon-probe-during-the-space-race) |
| `.15` | 1950: East Germany blames American aircraft for the Colorado beetle | Communist or without free speech, in Europe, rival with military aviation | The text never says that the aircraft did it | [Wikipedia](https://en.wikipedia.org/wiki/War_against_the_potato_beetle) |

None of the stories existed in the mod before (searched 25 Dec 2026).

## To check in game

- The console skips an event's trigger. Use a country that meets the gate, or the other country's name is blank (`.4` never comes to a communist country, so the USSR shows NULL_STATE).
- The popup for `.3` and `.12`, the longest descriptions.
- `.2`, `.4`, `.6` and `.15`: the other country's adjective and capital read correctly.
- Tooltip of `.6` option one (a `random_list`), and the money line of `.1` and `.12`.
- Pictures are vanilla footage. None shows a cat, a chessboard or a beetle.
