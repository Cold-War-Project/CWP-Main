# The Games (cwp_games_)

A four-year sporting cycle: bids, a host, protest, boycott, a medal table. The calendar only sets when Games open (years divisible by four, from 1948); who hosts and who wins come from game state and luck.

## Files
`common/{on_actions,scripted_effects,scripted_triggers,script_values,decisions,journal_entries,static_modifiers,messages}/cwp_games*`, `events/cwp_games_events.txt`, `localization/english/cwp/games/`.

## Cycle
- First yearly pulse: sets the next Games year and appoints a host without bids.
- Opening year (yearly pulse): medals, host checklist, then up to four countries are asked to bid for the Games four years later. Humans get `cwp_games.1`, the AI rolls. Judged four monthly pulses later; no bid means the strongest eligible country is appointed.
- Year before: protests (`cwp_games.5`) if capital turmoil is 15% or more or a protesting movement has 10% support; boycott offer (`cwp_games.6`, then `.7`).
- A host that is annexed, a subject, in civil war or revolution, below minor power, or at war with a major power is replaced by the runner-up, else the previous host, else the Games are cancelled (toast).

## Rules and numbers to tune
- Bidding: at peace, not in default, minor power or higher, GDP 5M, literacy 40%, has not hosted in 20 years.
- Bid score: luck 0-40, rank 8/14/20, literacy x10, never hosted +10, friendly camp leader +5 each, turmoil x-50.
- Host checklist (3 of 4): capital infrastructure not overloaded, capital calm, at peace, not in default. Success: prestige +5% and tourism throughput +10% for 4 years, times 1 - 5% per absentee (floor 30%). Failure: prestige -3% for 2 years.
- Preparation: `cwp_cost_s` a week for 3 years (1 year if appointed late). Bid: bureaucracy -5% for a year.
- Boycott grounds: host started a war in the last 3 years, minority rule, racial segregation, or is a camp leader at war with or at -30 relations with the other. Each boycotter: -10 relations with the host.
- Medal score: population (max 20), literacy x15, SoL x2 (max 40), sports programme +15, host +10, luck 0-20. Gold/silver/bronze prestige +5/3/2%; the camp leader placing above its rival +2%.
- Sports programme: decision, standing stance, `cwp_cost_s`; AI great powers and communist states.

## Defaults chosen
No continent rotation. The 1948 host is appointed without bidding. No medal counts, places only. Subjects of minor rank compete; decentralized and revolutionary countries do not. The medal popup has an off switch, so does the bid popup.

## Launch checks
No new error.log lines. `event cwp_games.90` (next Games one year off: protest and boycott step), `event cwp_games.92` (judge pending bids), `event cwp_games.91` (open now). Screens: host journal entry, `cwp_games.1/5/6/7/10` (`.10` line breaks and names), the two decisions, the toasts, the modifier tooltips.

## Not built
Winter Games, medal counts, history records, a map marker for the host.
