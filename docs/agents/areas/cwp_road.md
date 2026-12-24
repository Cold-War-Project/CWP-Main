# The Democratic Road to Socialism (`cwp_road_`, `je_cwp_road_socialism`)

Untested in game. A socialist government elected without a majority. Pattern: competing checklists, no bar, no button: laws, cabinet and elections are the player's tools. Any country; no tag, region or date.

- **Opens** (`cwp_road_can_open`; yearly, at the end of an election campaign and monthly for six months after it): universal or census voting without an executive monarch, not a long-established democracy, no `je_cwp_peoples_democracy`, a socialist at the head of the government, government clout under 50%, a center group in opposition, at most two of the four reforms in place. At most 3 AI entries at once; 15 years between two in one country.
- **Four reforms** (`cwp_road_plank_*`, counted by the script value `cwp_road_planks`): land; mines and banks; health and pensions; factories. Factory councils also count for the factories, because they replace the right to associate in the same law group. Property seized while the entry runs still counts after the owners are paid (`cwp_road_seized`). A command economy is no reform here: under a communist ruler it makes a communist state, which is the `rupture` ending.
- **Marks on interest groups:** `cwp_road_left` (the group that led when it opened) and `cwp_road_centre`. The center's name in the journal text comes from the selector `cwp_road_centre_name`.
- **Statute of guarantees:** `cwp_road_breach_start` holds the number of illiberal laws in force at the signature; a higher number later breaks it.
- **Wage rise:** the shortages come from the hidden event `cwp_road.6` after 18 months, even if the entry has ended.
- **Endings** in order: overthrown, rupture, voted_out, program_carried, historic_compromise, stalled, void. `voted_out` needs the left to lose the lead within 12 months after an election (or to be out when one is held) and three monthly checks in a row out of office after the vote. The left holds office while it leads or governs together with the marked center group (`cwp_road_left_holds`). `historic_compromise` also needs one new reform. A revolution that wins drops the entry; `cwp_road_heal` records `overthrown` only if the new country keeps the variables (not proven), so read that share as a minimum.
- **Approval modifiers** have one key per cause (`cwp_road_foe_*` and others), because adding a modifier twice may only renew it. The unions' gain is renewed on purpose.
- **Neglect:** 36 months without a new reform put `cwp_road_impatience` on the Trade Unions and `cwp_road_restless` on socialist and communist movements until the next one.
- **AI laws:** `cwp_road_ai_wants_law` is hooked by one line in `cwp_je_ai_wants_law`; without it the AI just follows the program less often.
- **Open question:** in which month after a vote clout moves (piece 6, `cwp_vote.md`, logs it).
- **Test:** `event cwp_road.90 CHL`.
