# Reform or Revolution (`je_cwp_rfr_example`, prefix `cwp_rfr_`)

A country with a communist movement (5%), and with estate laws or no free vote (a single-party state counts as none), hears of a revolution that has just won nearby. Pattern: competing checklists (je-design-patterns.md, 2). Untested in game.

**Opens** from `cwp_rfr_on_yearly` (35% a year) if `cwp_rfr_can_open`: eligible country below great power, not communist, at least 1 million people for the AI, no more than five AI entries, 15-year cooldown, no `je_cwp_rvp_revolution` entry of its own. The example must be sovereign, communist, below great power, within earshot, and carry `cwp_latam_rx_cd` (set for five years by the detector in `cwp_latam_on_actions.txt`), so states communist since 1946 do not count (one that stops being communist carries it for five years). Earshot: a shared border, or both capitals in Latin America, or both in Southeast Asia.

**Roads.** Reform: each enactment behind reforms 1 to 4 gets `cwp_rfr_reform_bill` once (land is left to `je_cwp_latam_agrarian_reform` while that is open). Pacification: 36 months, recruits for every communist movement, and suppression costs a movement more support (`country_suppression_attraction_factor`): the army makes the game's own Suppress action work. Turning to reform always angers the landowners, and the officers if they are in government. One change of course per entry. Neglect (`cwp_rfr_neglected`): no road for 24 months, or 48 months of reform without a new one.

**Reforms.** `cwp_rfr_ticks` (count) and `cwp_rfr_ticks_at_least` (panel) hold the same five conditions; change both. The goal is two more than at the opening, at most five.

**Endings** (first true wins): `revolution`, `coup`, `peaceful_revolution`, `pacified`, `faded`, `void`. Levers: movement thresholds (8% and 5%), the 36-month clock, AI weights in `cwp_rfr.1`, `cwp_rfr_recruits`.

**Western aid.** `cwp_rfr.3` asks the Western leader; `.5` lets the recipient accept or refuse the advisers, `.6` tells it about the money.

**Decisions.**
- `revolution` reads `cwp_rfr_revolt_at_home`, not `cwp_tmpl_in_civil_war`: the latter is also true for a country that takes a side in a neighbor's revolution. Secessions do not count.
- The AI cap counts `cwp_rfr_opened`, because all yearly pulses can run on one day.
- `cwp_rfr_couped` is set only by a coup on the reform road.
- `cwp_rfr_ai_wants_law` works only once it is listed in `cwp_je_ai_wants_law`.

**Test:** `event cwp_rfr.90 TAG` skips every condition.
