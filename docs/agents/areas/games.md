# The Games (cwp_games_)

A four-year sporting cycle: bids, a host, protest, boycott, a medal table. The calendar only sets when Games open (years divisible by four, from 1948); who hosts and who wins come from game state and luck.

## Files
`common/{on_actions,scripted_effects,scripted_triggers,script_values,customizable_localization,decisions,journal_entries,static_modifiers,messages}/cwp_games*`, `events/cwp_games_events.txt`, `localization/english/cwp/games/`.

## Cycle
- First yearly pulse: sets the next Games year and appoints a host without bids.
- Opening year (yearly pulse): medals, host checklist, then up to four countries are asked to bid for the Games four years later. Humans get `cwp_games.1`, the AI rolls. Judged five monthly pulses later (the popup lasts three months); the best bid wins, luck included. With no bid, the best-scoring eligible AI country that did not decline is appointed (a human is never made host without bidding).
- Year before: protests (`cwp_games.5`) if capital turmoil is 15% or more or a protesting movement has 10% support; boycott offer (`cwp_games.6`, then `.7`).
- A host that is annexed, a subject, in civil war or revolution, below minor power, or at war with a major power is replaced by the runner-up, else the previous host (AI only), else the Games are cancelled (toast). A boycott of the old host lapses.

## Rules and numbers to tune
- Bidding: at peace, not in default, minor power or higher, GDP 5M, literacy 40%, has not hosted in 20 years, has taken part in the Games before (below).
- The Soviet Union starts outside the Olympic movement (`cwp_games_outside`, set on the first pulse if it is a council republic). It sends no athletes, calls no boycott and can't host until it funds the state sports programme or gives up the council republic law; it then takes part in the next Games and loses the mark. The AI rolls 20% a year for it from the second pulse on, if its budget allows, so it is about even that it has joined after three years (in history it joined in 1951 and first competed in 1952). The first roll comes just before the 1948 Games, so in up to one run in five it already competes there. A save made before this rule never gets the mark. Not known: whether the mark survives a revolution that replaces the country.
- Bid score: luck 0-40, rank 8/14/20, literacy x10, never hosted +10, friendly camp leader +5 each, turmoil x-50.
- Host checklist: capital infrastructure not overloaded, capital calm, and either at peace or not in default. Success: prestige +5% and tourism throughput +10% for 4 years, times 1 - 5% per absentee (floor 30%). Failure, which is what a host that ignores the checklist risks: prestige -5% and legitimacy -5 for 3 years, on top of the money spent on preparation. A country that steps in on opening day is spared this.
- Preparation: `cwp_cost_s` a week for 3 years (1 year if appointed late). Bid: bureaucracy -5% for a year.
- Boycott grounds: host started a war in the last 3 years, minority rule, racial segregation, or is a camp leader at war with or at -30 relations with the other. Each boycotter: -10 relations with the host.
- Medal score (`cwp_games_medal_score`, one script value `cwp_games_pts_*` for each part): population per 10M (max 20) + literacy x15 + SoL (max 40) + health system level + sports programme 5 to 15 + drugs 8 + host 10 + luck 0-20, times population / 5M (max 1). Players read the parts, and the scores of the last winner, fifth and tenth, on the page `cwp_games.22`. First/second/third place prestige +5/3/2%; the camp leader placing above its rival +2%.
- Medals: `cwp_games_events_value` gold medals (136 in 1948, 262 in 1988, 300 in 2000, then +1 a year; the real numbers were 136, 241 and 300) and as many silver and bronze. Each colour is shared out by the fourth power of the score with 25% luck either way; whole medals first, the ones left over one each to the countries closest to another, with luck. So the counts always add up. In a rough simulation of 1948 the first country wins 17-35 of 136 and a third of the countries nothing. Raising the power favours the strongest teams.
- Sports programme: decision, standing stance, `cwp_cost_s`; AI great powers and communist states. 5 points at the start, +1.25 for every year it runs (`cwp_games_sport_age`), 15 after eight years; ending it loses the years. Because medals follow the fourth power of the score, 15 points on 45 triple a country's medals.
- Drugs: once for each programme of two years or more, 50% in the year before Games, the team doctors ask (`cwp_games.40`). Yes: +8 (`cwp_games_doping`). Tests exist once the host has the technology valium (era 4) or a government asks for them (option c): then a doping country with a gold medal is caught with 30%, or 60% after it denied an earlier case. At most one country is caught at each Games, the one with the most gold; it loses half its gold medals (rounded up) to the countries with the most silver, before the ranking, and chooses in `cwp_games.41`: deny, dismiss the doctors (-4 years of programme) or close the programme.
- Volume: a player gets at most two stories for each Games (`cwp_games_room`, counted in `cwp_games_stories`, cleared when the Games have opened).

## Records
- On the country, updated at every Games (`cwp_games_record`): `cwp_games_all_g`, `_all_t` (gold and all medals), `_teams` (Games attended), `_best` and `_best_in_cc/_yy` (best place with a medal, and its year), `_times_hosted`, `_hosted_in_cc/_yy`. A year is two numbers (19 and 48) because the game may print 1,948.
- In globals: the last eight Games `cwp_games_e1` (newest) to `_e8`, each `_cc _yy _host _win _g`; the all-time table `cwp_games_a1` to `_a5`, each with `_g _t`, for countries on the map when the last Games ended.
- Read them at the decision "See the Olympic Records" (players only, after the first Games) or from the medal report: `cwp_games.20` and `.21`.
- A country that no longer exists keeps its name in the list of earlier Games if the game still knows it, else the line says "a country that no longer exists". A revolution's winner takes over the old country's record and its place in the lists (`cwp_games_take_record`, `cwp_games_repoint_all`). A state that breaks away starts with no record.
- A country outside the first three that beats its own best place gets prestige +1% for four years (`cwp_games_best_result`).

## Defaults chosen
No continent rotation. The 1948 host is appointed without bidding. Germany and Japan, not invited in 1948, do compete if they meet the general conditions. Subjects of minor rank compete; decentralized and revolutionary countries do not. The medal window goes to human hosts, bidders, boycotters and the first five; other players get a toast. Reports and bid requests can each be switched off for 20 years.

## Launch checks
No new error.log lines. `event cwp_games.90` (next Games one year off: protest and boycott step), `event cwp_games.92` (judge pending bids), `event cwp_games.91` (open now), `event cwp_games.93` (own programme of eight years, the doctors' request), `event cwp_games.94` (own team caught at the last Games). Fire `.91` three times (the same year each time is fine) to fill the records. Screens: host journal entry, `cwp_games.20/.21/.22/.40/.41` (years read 1948, not 19 48; eight lines fit), `cwp_games.1/5/6/7/10` (`.10`: five rows with flags, names and three numbers each, the player's own row below them if it is not among the five, line breaks; add up a colour on a small save: it must not exceed the total in the first sentence), the two decisions, the toasts, the modifier tooltips.

## Not built
Winter Games, a map marker for the host.
