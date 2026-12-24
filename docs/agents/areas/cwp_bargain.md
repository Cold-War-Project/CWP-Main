# The Communal Bargain (`je_cwp_bargain_compact`, prefix `cwp_bargain_`)

Task 9, piece 7. Built 24 December 2026, untested in game. Stands alone: no shared script is edited.

**What it is.** Two communities share a new state and neither can govern alone. Three clauses hold the settlement together, and every five years GDP growth decides whether the quota is paid from a growing economy. Pattern 2 (competing checklists) with live ticks. No tag, culture key or date.

**Rule for the text.** The save shows no richer minority, so nothing here reads or states the wealth of a people. Claims belong to parties and politicians. No option rewards violence: blaming one community's leaders costs construction, migration and radicals.

**Opens** (`cwp_bargain_candidate`, yearly, once per country, AI cap 4): `cwp_former_colony` or `cwp_coup_new_state`; eligible, a million people or a player; not communist, no minority rule, no civil war; no `je_cwp_afr_minority_rule`, `je_cwp_mena_confessional` or `je_cwp_partition`; primary cultures 35 to 75% of the people; one other culture with 10 to 40%, no homeland in our states, not the former ruling power's. Malaya fits (and possibly Somalia); Singapore does not, because its largest community is the majority, nor does any country that has had the city-state entry. The largest such culture is kept in `var:cwp_bargain_culture`.

**Clauses** (ticks): citizenship (`law_cultural_exclusion` or `law_multicultural`), countryside (Rural Folk in government or the quota), towns (Petty Bourgeoisie or Industrialists in government). All three: legitimacy +5. `majority_rule` needs fewer than two clauses for 24 months in a row, `bargain_holds` at 15 years needs all three for 60. Fewer than two for 24 months: legitimacy -3 until two hold.

**Ticks.** Three `autocomplete` buttons whose `selected` reads the clause and whose `possible` holds a hidden `always = no`, so the engine never completes them and a lost clause loses its tick. No other entry does this yet: check on screen.

**Quota policy.** Standing stance `cwp_stance_bargain_quota` (`cwp_cost_m`, ends in default). Penalty on the Industrialists -2, or -4 while `cwp_bargain_zero_sum` runs; `cwp_bargain_firms_update` keeps exactly one of the two.

**Growth test** (`cwp_bargain_growth_test`, every 60 months): 20% or more gives Industrialists +2 and, unless another acceptance modifier of ours still runs, acceptance +5 for five years. Less gives legitimacy -5 and +0.10 activism on the community's movements for five years.

**Endings**, first true wins: `broken`, `equal_citizens`, `growth_and_quota`, `bargain_holds`, `quotas_stay`, `majority_rule`, hidden `void` (subject, communist state, or the community became a primary culture). `bargain_holds` has a second road (25 years, two clauses, no quota), because otherwise a country with two clauses never ended.

**Levers if shares miss:** the 20% line, the 5% monthly riot chance, the quota button's AI weight (10, +40 after riots).

**Console:** `event cwp_bargain.90 TAG` opens it with conditions and cap skipped (the largest non-primary culture is taken). A subject closes it at once.
