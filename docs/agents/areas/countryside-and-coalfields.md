# The empty decades: the countryside and the coalfields

Sprint 2, task 3d. Journal entries for the 1950s to 1980s that open for any country that fits. **Untested in game.** Prefixes `cwp_cs_` (countryside) and `cwp_coal_` (coalfields); files are named `cwp_eur_countryside*` and `cwp_eur_coalfields*`.

## Leaving the Village: `je_cwp_eur_countryside`

Pattern: territory and the map. Three rural regions are marked, and each settles by itself. The player works in the construction panel; there is no bar.

- **Opens once** (`cwp_cs_can_open`): not communist, not a subject, minor power or better, literacy 50%, a third of the people peasants, no state with 10% devastation, one incorporated state with 20 manufacturing levels, three incorporated states outside the capital with 500,000 people of whom half are peasants, no developmental state entry. Tags only choose the title.
- **Marked:** the three such states with the largest share of peasants. Of the other states, the one with most factories is the "main industrial state".
- **Built up:** 8 more manufacturing levels than at the start. **Emptied:** the state's share of the population of the states held at the start has fallen to 95%. The first one reached is final; factories are read first.
- **Policy** (`cwp_cs.1`, changeable once after two years): public works, land to those who work it, let them go (the default).
- **Endings:** two built, two emptied, or 20 years without either.

The design asked for "peasants under 35%" and "population under 90% of the start". The two saves of the observer run rule both out: between 1950 and 1958 every rural state grew by 10 to 30% and its share of peasants moved by a few points (Calabria 87% and 87%, Extremadura 95% and 89%). What does move is the state's share of the national population (0.95 to 1.00 in eight years without any policy) and its factories (+4 in Calabria, +14 in Guyenne, 0 in Extremadura).

**Tuning:** the numbers 8 and 95 are in `cwp_cs_measure_state`, and in the texts `cwp_cs_two_built_tt`, `cwp_cs_two_emptied_tt`, `cwp_cs_regions_tt` and `cwp_cs_map_*`.

**Seam:** when `je_cwp_eur_isolation` is on the same branch, add `NOT = { has_journal_entry = je_cwp_eur_isolation }` to `cwp_cs_no_plan_tt` in `cwp_cs_can_open` and name it in the text.

**Check in game:** the three regions and their colors on the map; the status line's tooltip (names and numbers of three states); the two-line title of the longest names; that migration attraction really moves the population share.
