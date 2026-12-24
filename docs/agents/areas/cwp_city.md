# The City-State (`je_cwp_city_survival`, prefix `cwp_city_`)

Task 9, piece 9. Built 24 December 2026, untested in game. Stands alone: no shared script is edited.

**What it is.** A harbor with no farms, whose neighbor owns the water. Three needs (work, trade, a roof) shown as live ticks; the neighbor, player or AI, answers events about the city's water and its crossing. No tag, state key or date. No merger, expulsion or annexation by script.

**Opens** (`cwp_city_candidate`, yearly, once per country, AI cap 3): coastal, 3 levels each of ports and shipyards, 4 of trade centers, at most 2 states, at most 12 levels of farms and plantations, a capital whose state region another country partly owns, sovereign, 300,000 people, no state with more than 3 oil rigs, and an independent neighbor (adjacent, or owning part of the capital's state region). At the 1946 start only Singapore and Hong Kong pass the city test (`cwp_city_is_city`). Arable land is not read, because `arable_land_country` gave 0 in a load check ([population.md](population.md)). Oman, Gambia, Kuwait, Iceland, Zanzibar, Malta, Macau, Aden, Eritrea and Papua all have fewer than 3 shipyard levels, and most have fewer ports or trade centers. If Singapore closes shipyards before independence, it fails the test: read its levels in the first run. The million-person floor of the other task 9 entries does not apply. The most populous neighbor is kept in `var:cwp_city_neighbor` and picked again when it is gone or becomes a subject.

**Needs.** Work: capital unemployment under 8% and 10 levels of one industry. Trade: 8 port levels and a treaty with a major power that holds `trade_privilege` or `foreign_investment_rights`. Housing (`cwp_city_roof_*`): `decree_cwp_public_housing` in the capital for 60 months in all, or average living standard 18 (added because the AI seldom keeps the decree).

**Ticks.** Same device as [the communal bargain](cwp_bargain.md): `autocomplete` buttons that the engine can never complete.

**Protector.** `cwp_city_yearly` marks `cwp_city_had_protector` on every country that passes the city test and is a subject or has a great-power ally, also before the entry opens. Twelve months without one fire `cwp_city.3`, once.

**Water.** `cwp_city.1` goes to the neighbor from month 24, again after 10 years, and never after the city built reservoirs (`cwp_city_water`). Price: `cwp_cost_s` read in the city's scope, saved, and paid as the same sum to the neighbor.

**Neglect.** 12% unemployment in the capital for 24 months: legitimacy -4, Trade Unions +10% political strength, until it falls.

**Endings**, first true wins: `developed` (three needs, GDP per capita rank 40, five years), `client` (customs-union junior for 5 years, or a subject again), `entrepot` (15 years, trade held), `decline` (15 years, trade not held), hidden `void` (the city gained a hinterland: more than 25 levels of farms and plantations).

**Console:** `event cwp_city.90 TAG` skips conditions and cap. Without an independent neighbor the entry runs without the water events.
