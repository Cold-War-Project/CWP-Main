# The national grid (local goods)

Jack, 28 Dec 2026: end "the endless clicking and doldrum of ensuring that local goods are balanced in every state" without "mega power plants on an island providing an entire empire's worth of electricity". Two plans and a judge; built for electricity only. **Untested in game.** Numbers, plans, scripts and the test plan: project files, `local-goods/`.

## What it does
Electricity stays a local good. Twice a year each country with `mass_electrification` evens it out between those of its states that are in one market area (connected by land or straits). France's mainland is one grid; Réunion is alone and gets no lines. The player builds plants anywhere on the landmass; there is no button and no window.

- Own supply P = the state's production less what the lines brought; own demand D = its consumption less what the lines took. Ratio r = sum of P / sum of D over the landmass.
- A state wants max(0, r x D - P) and can spare max(0, P - max(r, 0.65) x D). The smaller of the two sums moves; both sides are scaled to it. The 0.65 keeps healthy states out of the output penalty that starts at half of demand.
- Nothing is rewritten unless some state's flow changes by more than 5% of its demand (at least 3 units), or sent and received no longer match; then the whole landmass is, so what is sent equals what is received.

## How the power moves
Two buildings nobody can order, one level each, 100 laborers: `building_cwp_grid_export` turns electricity into `cwp_grid_power`, `building_cwp_grid_import` turns it back. Script sets the amount through their throughput (10 units for each 100%). `cwp_grid_power` is a national good with a fixed price of 35 and exists only to pay the sender with the receiver's money. Both lines are subsidized, renewed every pass. The treasury pays the losing end in full and gets only part of the other end's profit back as dividends, so moving power costs something whenever electricity is not at 1.17 times base.

- Lines are never removed (saves keep a record of every removed building); an idle one stands at a throughput of 0.
- `on_state_owner_change` and `on_state_created` idle a state's lines. Its old partners stay out of balance until their next pass.
- The good has its own file, `common/goods/zz_cwp_grid_goods.txt`, because saves refer to goods by number.
- Game rule "National Power Grids" keeps it out of a new campaign.

| File | Holds |
|---|---|
| `common/on_actions/cwp_grid_on_actions.txt` | The half-yearly pass and the change of owner |
| `common/scripted_effects/cwp_grid_effects.txt` | Landmasses, plan, lines |
| `common/script_values/cwp_grid_values.txt` | Every formula |
| `common/scripted_triggers/cwp_grid_triggers.txt` | A line no modifier sizes |

## What it doesn't do
- It doesn't cure a country that is short as a whole: in saves investors stop building plants at 1.4 to 1.6 times the base price. It turns many small shortages into one.
- No trade across borders, no losses, no technology steps. Subjects and customs partners are left out.
- Telecommunications would work the same way, with a good and two buildings of its own. Transportation has too much supply almost everywhere, and services are bought by households, so both stay local.

## Known and accepted
- State traits that raise electricity output (geothermal, +10%) also raise what a line delivers there, so a little power appears from nothing.
- General throughput bonuses add up to 1.5 units to a line.
- Colonial empires are slow to walk (landmasses times states), twice a year.

## Seams
- The Automatic Building panel (`cwp_auto_*`, branch qldzzv) orders power state by state. Where a grid exists it should order once for the landmass, at the best site.
- AI goods lists, company lists and construction lists must not name the grid's good or buildings.
