# Economy overhaul: the planning burden (23 December 2026)

**Nothing here has run in game.** Overview and test order: [economy-overhaul.md](economy-overhaul.md).

A command economy pays bureaucracy for coordinating its industry: with L levels of factories, mines, oil and gas wells and power plants (`cwp_planning_levels`), the burden is `L x (2 + L / 1000)`, set at the start, each January and when the law changes. It is `country_bureaucracy_cost_add` on the modifier `cwp_planning_burden`, for players and AI alike. The base game does the rest: a country that uses more bureaucracy than it makes wastes taxes and state dividends.

It replaces the flat +9 a level of `econ/command-bureaucracy`, which stopped binding once offices got computers. Laid over nine observer runs without any reaction by the AI, Soviet use of bureaucracy is 0.63-0.86 of what its offices make in 1960 and 0.55-1.29 in 1990: large plans run short, but not in every run. Small ones stay afloat (Poland 1946 0.84-0.93, East Germany 1946 0.89-0.99, Czechoslovakia 1960 0.79-1.10). With a base of 10 a level Poland and Czechoslovakia went up to 45% over.

**What helps:** offices, computerised administration, and *Reform the Enterprises* in the Era of Stagnation entry, which now takes 25% off the burden for ten years (it used to cost 10% of all bureaucracy). Leaving the command economy ends the burden at once.

**AI:** offices rank 1,000 higher while a command economy is short of bureaucracy (`common/buildings/07_government.txt`).

**Pass (three runs to 1991):** Soviet bureaucracy used / produced under 0.95 to 1960, above 0.85 at some point in 1970-90 in at least half the runs, never above 1.3 for five years; satellites under 1.1; no command economy in default in two or more runs; Western GDP within 3%.

**Launch checks:** the burden shows in the bureaucracy tooltip as one line with a sensible number (a multiplier of about 100,000 on this modifier type is untested); the enterprise reform lowers it at once; farms are not counted.
