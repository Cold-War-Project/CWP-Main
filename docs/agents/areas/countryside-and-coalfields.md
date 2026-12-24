# The empty decades: the countryside and the coalfields

Sprint 2, task 3d. Journal entries for the 1950s to 1980s that open for any country that fits. **Untested in game.** Prefixes `cwp_cs_` (countryside) and `cwp_coal_` (coalfields); files are named `cwp_eur_countryside*` and `cwp_eur_coalfields*`.

## Leaving the Village: `je_cwp_eur_countryside`

Pattern: territory and the map. Three rural regions are marked, and each settles by itself. The player works in the construction panel; there is no bar.

- **Opens once** (`cwp_cs_can_open`): not communist, not a subject, minor power or better, literacy 50%, a third of the people peasants, no state with 10% devastation, one incorporated state with 20 manufacturing levels, three incorporated states outside the capital with 500,000 people of whom half are peasants, no developmental state entry. Tags only choose the title.
- **Marked:** the three such states with the largest share of peasants. Of the other states, the one with most factories is the "main industrial state".
- **Built up:** 8 more manufacturing levels than at the start. **Emptied:** the state's share of the population of the incorporated states held at the start (colonies left out) has fallen to 95%. The first one reached is final; factories are read first.
- **Policy** (`cwp_cs.1`, changeable once after two years): public works, land to those who work it, let them go (the default).
- **Endings:** two built, two emptied, or 20 years without either.

The design asked for "peasants under 35%" and "population under 90% of the start". The two saves of the observer run rule both out: between 1950 and 1958 every rural state grew by 10 to 30% and its share of peasants moved by a few points (Calabria 87% and 87%, Extremadura 95% and 89%). What does move is the state's share of the national population (0.95 to 1.00 in eight years without any policy) and its factories (+4 in Calabria, +14 in Guyenne, 0 in Extremadura).

**Tuning:** the numbers 8 and 95 are in `cwp_cs_measure_state`, and in the texts `cwp_cs_two_built_tt`, `cwp_cs_two_emptied_tt`, `cwp_cs_regions_tt` and `cwp_cs_map_*`.

**Seam:** when `je_cwp_eur_isolation` is on the same branch, add `NOT = { has_journal_entry = je_cwp_eur_isolation }` to `cwp_cs_no_plan_tt` in `cwp_cs_can_open` and name it in the text.

**Check in game:** the three regions and their colors on the map; the status line's tooltip (names and numbers of three states); the two-line title of the longest names; that migration attraction really moves the population share.

## The Pits and the Mills: `je_cwp_eur_coalfields`

Pattern: competing checklists over marked states. Up to three coalfields, one decision each, half a year apart; the labor market shows afterwards what the decision was worth. No bar, no buttons. It leaves unions, strikes and wages to other entries.

- **Opens once** (`cwp_coal_can_open`): no command economy, not communist, not a subject, two incorporated states with 10 levels of coal mines and 15 together with steelworks, no energy crisis entry open, and coal has not paid for 12 months. "Does not pay" is coal 20% under its base price in our market, or two coalfields whose mines run at a loss. A country on_action counts the months; a good month takes one off.
- **Decision** (`cwp_coal.1`, largest coalfield first; ignored = the market): keep the pits (game subsidies plus `cwp_cost_s` for 10 years), close them in order (mines -60% throughput and construction +15% for 3 years, `cwp_cost_m`, or `cwp_cost_s` for a member of the Communities), let the market decide (mines -40% for 5 years, so the coal price decides which survive).
- **A coalfield settles** once its decision is made: 60% of its mining jobs left and unemployment under 10% = new work; 60% left and 10% or more = closed down; 10 years later with 80% of its mine levels = kept.
- **Endings:** two coalfields the same way (`new_work`, `pits_kept`, `closed_down`), or `mixed`: every coalfield has settled and no two alike, or 15 years without two alike. In `closed_down` and `mixed` each coalfield that closed down is penalized; one that never settled is not.

**Why these numbers.** In both saves every large coal mine makes a profit and has full reserves, so subsidies alone cost nothing and mines never shrink by themselves: hence the price for keeping, and the throughput cuts for closing. Losses empty a mine's reserves, then it dismisses people, then the game removes empty levels. Coal against its base price in 1950 and 1958: Britain -16% and -19%, West Germany +2% and -24%, Japan +2% and -27%, South Africa -16% and -19%, the United States +2% and +11%, France +11% and +20%. At the design's 25% only Japan would qualify in 1958; at 20% West Germany and Japan do, with Britain at the door. The pool of countries with two coalfields is Britain, West Germany, Japan and the United States, with South Africa and Colombia close and the eastern bloc if it leaves the command economy. So 3 to 6 openings by 1985 is a guess, not a measurement.

**Tuning:** the price in `cwp_coal_does_not_pay`, the field size in `cwp_coal_is_field`, the settling numbers in `cwp_coal_measure_state`, the cuts in `cwp_eur_coalfields_modifiers.txt`. Each number also stands in the texts.

**Check in game:** that a cut of 60% really shrinks the mines within three years; that `set_subsidized` works (used here for the first time); the status tooltip with two and with three coalfields; the national coal and steel supply while three coalfields close.
