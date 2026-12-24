# A new capital (`cwp_cap_`, `je_cwp_cap_capital`)

Task 9, piece 12. Untested in game. Pattern: build it, then a button. A ruler founds a capital; a successor may stop it.

**Decision** `cwp_cap_found_decision`, by geography and not by tag. The capital must stand in the first state and we must own the second: Rio de Janeiro and Goiás, Buenos Aires and Río Negro, Pegu and Mandalay, West Java and East Borneo. At peace, not in default, debt below half the limit, site incorporated, once per game (`cwp_cap_done`). AI: weight 2, only with a developmental state open, legitimacy 50 or more and debt below a quarter.

**Mission.** Added since the founding, in the site state: 5 Government Administration, 5 Railway or 1 Airport, 5 Construction Sector. The goals are stored on the country as today's levels plus these, because Goiás starts with 5 Railway and 2 Government Administration and Río Negro with 15 Railway. Meanwhile 5% of revenue a week and +15% construction efficiency in the site.

**The AI builds** through `cwp_cap_ai_build`: every four months it orders one level of each missing part in its own queue at the full price (`start_building_construction`). Without it no AI country would build offices there and every AI case would end as a white elephant.

**Buttons.** Inaugurate the Capital (three parts done): `set_capital` with a literal key per site. Only the capital moves, by `set_capital`; `set_market_capital` is not called. Abandon the Works: ends the entry, so a player is not tied to twelve years of bills.

**Events.** `.1` once, when the founder no longer rules: finish it, or stop. `.2` once, at debt 40%: print the money (no cost for 2 years, interest +15% for 5) or slow down (cost 2% instead of 5% and -15% construction efficiency for 3 years).

**Endings** (`cap_capital`): `founder` (prestige +10%, 10 years), `successor`, `white_elephant` (stopped or 12 years; legitimacy -5, 5 years), `void` (subject, site lost, or the capital reached the site another way).

`cwp_cap_site` and the goal variables stay after the end, for the text of the concluded entry. Other scripts read `capital`, so the move changes what they see. Test event: `event cwp_cap.90 BRZ`.

**Levers:** AI weight of the decision, the interval in `cwp_cap_ai_build`, the 60/40 split in `.1`, the 144-month clock.
