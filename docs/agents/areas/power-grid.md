# The national grid (local goods)

Jack, 28 Dec 2026: end "the endless clicking and doldrum of ensuring that local goods are balanced in every state" without "mega power plants on an island providing an entire empire's worth of electricity". Two plans and a judge; built for electricity only. **First game test 29 Dec 2026: loads cleanly and lines open where they should, but most lines were half empty. Second test, same day, with state funding: lines at least 20 weeks old carry what the plan asks (median 1.00, 81% within 15%). Money, prices, owner changes, screens and speed passed too (b03fe0eff); a run to 1991 led to the players-only rule below.** Numbers, plans, scripts and the test plan: project files, `local-goods/`.

## What it does
Electricity stays a local good. Twice a year each country a player leads, with `mass_electrification`, evens it out between those of its states that are in one market area (connected by land or straits). France's mainland is one grid; Réunion is alone and gets no lines. The player builds plants anywhere on the landmass; there is no button and no window.

- Own supply P = the state's production less what the lines brought; own demand D = its consumption less what the lines took. Ratio r = sum of P / sum of D over the landmass.
- A state wants max(0, min(r, 1) x D - P) and can spare max(0, P - max(r, 0.65) x D). The smaller of the two sums moves; both sides are scaled to it. The 1 is there because moving cheap power between states that have enough only costs money. The 0.65 keeps healthy states out of the output penalty that starts at half of demand.
- Nothing is rewritten unless some state's flow changes by more than 5% of its demand (at least 3 units), or sent and received no longer match; then the whole landmass is, so what is sent equals what is received.

## How the power moves
Two buildings nobody can order, one level each, 100 laborers: `building_cwp_grid_export` turns electricity into `cwp_grid_power`, `building_cwp_grid_import` turns it back. Script sets the amount through their throughput (10 units for each 100%). `cwp_grid_power` is a national good with a fixed price of 35 and exists only to pay the sender with the receiver's money. The treasury pays the losing end in full and gets only part of the other end's profit back as dividends, so moving power costs something whenever electricity is not at 1.17 times base.

- The lines' group is `is_government_funded` with `ignores_productivity_when_hiring`: the state pays the crew and hiring doesn't wait for a profit. Subsidies did not work: AI countries drop one as soon as the building earns a little (in the test 73 of 396 lines under half staff still had theirs). Without it a building hires freely only at a 15% margin, which both ends of a line rarely have, and pays low wages (0.4 of the government wage in 1972), so few people come. The buildings set no `ownership_type`: the game logs a fault for a funded building with any but `no_ownership`, the default. Airports are the model: funded by the state, they sell a good and stay full at a loss (88 of 88 in the 1946 save, 142 of 155 in 1972). New construction sectors, also funded, were full after 12 to 30 weeks.
- A crew is hired at 10% a week, so a new line needs ten weeks at best to carry its full amount, often twenty.
- A line is removed as soon as the plan has no use for it, also when a state turns from sender to receiver. About 25 a year were left over worldwide in the 1962 to 1972 test.
- `on_state_owner_change` and `on_state_created` remove a state's lines. Its old partners stay out of balance until their next pass.
- The good has its own file, `common/goods/zz_cwp_grid_goods.txt`, because saves refer to goods by number.
- Game rule "National Power Grids" keeps it out of a new campaign.

| File | Holds |
|---|---|
| `common/on_actions/cwp_grid_on_actions.txt` | The half-yearly pass and the change of owner |
| `common/scripted_effects/cwp_grid_effects.txt` | Landmasses, plan, lines |
| `common/script_values/cwp_grid_values.txt` | Every formula |
| `common/scripted_triggers/cwp_grid_triggers.txt` | Whether a state has a line, and a line without a plan or a modifier |

## What it doesn't do
- It doesn't cure a country that is short as a whole: in saves investors stop building plants at 1.4 to 1.6 times the base price. It turns many small shortages into one.
- No trade across borders, no losses, no technology steps. Subjects and customs partners are left out.
- Telecommunications would work the same way, with a good and two buildings of its own. Transportation has too much supply almost everywhere, and services are bought by households, so both stay local.

## Why players only
Two observer runs from 1946 (29 Dec 2026, 1d973c4a9, one each) with the grid for everyone and for no one:
- Countries' own plants covered 56% of the need in 1991 with the grid, against 63 to 64% in three runs without (59% against 63 to 65% leaving out the USSR). Power missing below half of need: 2.1% of the need against 0.3 to 0.7%, mostly in the USSR. States under half their need: 98 against 52, 70 and 96, so that count alone proves nothing.
- Likely cause, not shown: even prices take away the peaks that make investors build. It is one run with the grid; in 1960 it was no worse, and two of the three runs without are other builds.
- AI investors didn't gather their plants: 567 state regions had one with the grid, 543 without.
- The run with the grid was 5 to 12% slower from the 1960s, but the grid for everyone costs only 0.9% when timed on one and the same 1991 save (91.0 s against 90.3 s for players only). The rest came from the two worlds growing apart.

Played as the USA from the 1991 save (740818daa, hands off for 10 months): 36 lines, all American. Then 20 combustion plant levels were ordered in Indiana alone. Eight months later Indiana sent out 5,841 instead of 1,665, and Illinois, New Jersey and Kansas received more with one new plant level between them. States under half their need went from 4 to 1, but not through Indiana alone: it added 3,400 of the 14,600 in new output, and the mainland's need fell by 68,000. The test shows that power travels, not how many orders it saves.

An AI country's lines are removed at its next pass. An observer game has no grid, so test it by playing a country. If the cause is right, a player's own investors build less too: the player builds in fewer places, but may have to build more of the country's power.

## Known and accepted
- After a year (January 1947, one game each) 14 states with the grid and 16 without had under half the power they need, 32 against 62 paid over 1.25 times base, with the same number of plants. Taking the lines out of a save on paper overstates the difference (36), because countries adapt.
- Prices stay apart where power is plentiful: cheap surplus is left where it is.
- A split state that is reunited can bring a line without its variables; it carries about 10 units until the next pass removes it.
- A line's panel shows a throughput of up to several thousand percent, and Transmitted Power stands in the goods lists. Hiding either means overwriting whole vanilla screens, so they stay.
- Building names are short because the state's building grid cuts off after about 18 letters.
- State traits that raise electricity output (geothermal, +10%) also raise what a line delivers there, so a little power appears from nothing.
- General throughput bonuses add up to 1.5 units to a line.
- Colonial empires are slow to walk (landmasses times states), twice a year.

## Seams
- The Automatic Building panel (`cwp_auto_*`) orders power in one state a month on each landmass where the grid runs (`cwp_grid_runs`), in the most populous one that is short and can build.
- AI goods lists, company lists and construction lists must not name the grid's good or buildings.
