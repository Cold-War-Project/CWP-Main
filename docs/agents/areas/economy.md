# Economy area: production-method rules

These rules cover production methods (PMs) in general, not one ladder. Each one is a consistent rule from the economy audit of 3 Dec 2026 (`/mnt/project-files/reports/econ-audit-2026-12-03/SUMMARY.md`).

## State modifiers on production methods (P1-4, Dec 2026)

**Rule.** Only monuments give a production method a state-wide throughput modifier. Government and administration PMs raise only their own building's throughput, and so does every other PM that raises output: `building_modifiers` → `unscaled` → `building_throughput_add`. A `workforce_scaled` multiplier in `state_modifiers` counts once per staffed level, so it grows without bound as the building expands. Do not add one to any expandable building.

A PM may still carry `state_modifiers` for its building's own vanilla-style function, or for a negative externality:

| Building | Allowed state modifiers |
|---|---|
| Government administration, universities | tax capacity, education access, qualifications |
| Railways, ports, airports, urban-center public transport | `state_infrastructure_add` |
| Trade centers | trade capacity, weekly trades, trade quantity; migration pull pending (see below) |
| Naval bases and fortifications | blockade resistance, naval fortification |
| Construction sector | `state_construction_mult` (sized in `13_construction.txt`; per level and uncapped, so revisit with P1-6) |
| Manor houses | aristocrat investment-pool efficiency |
| Any building | negative externalities: `state_pollution_generation_add` (per level), `state_turmoil_effects_mult` (`unscaled`, once per building) |

Monuments cannot be expanded, so each has one level and a `workforce_scaled` state modifier on one is at most 1×. They keep their state modifiers as in vanilla: building-group throughput (tourism, and the White House's government administration) and Big Ben's +1% throughput. A PM holds only one block per modifier scope. A repeated `state_modifiers` key is not reliably merged.

Applied (branch `econ/state-modifiers`):

| PM | Before | After |
|---|---|---|
| `pm_internet_servers` (telecommunications, switching) | +5% throughput to every building in the state per staffed level | +10% own throughput, `unscaled` |
| `pm_satellite_internet_constellations` | the same state modifier, plus +15% own throughput | +25% own throughput, `unscaled` |
| `pm_international_airport` | +25% tourism throughput in the state | removed; the PM still beats `pm_regional_airport` on net goods value (3,900 vs 3,100 a level, 5,000 jobs each) |
| `pm_hotel_casinos` | turmoil effects +5% in the state per staffed level | +5% once per building (`unscaled`) |
| `pm_trade_center` | two `state_modifiers` blocks | merged into one block, values unchanged |
| `pm_default_building_interstate_highway_system` | two `state_modifiers` blocks | merged into one block, values unchanged |

Sizing: each switching rung beats the one before it at every base rung where they meet. Internet servers beat digital switchboards on inputs (690 vs 720) and jobs (250 vs 1,500) even before their throughput bonus. Satellite internet (1 missile in, after the merge with `econ/p0-ladders`) nets 5,913 a level against 5,401 for internet servers at 3G broadband, and 7,288 against 6,611 at 5G. With 2 missiles it would still beat servers at those base rungs, but `check_ladders.py` (throughput valued on the cheapest base PM, copper lines) would score it below servers (-600 vs -510), a backward rung; with 1 it scores -420.

## Trade centers (P2-7, Dec 2026): merge only

`pm_trade_center` had two `state_modifiers` blocks. They are merged and the values are unchanged: trade capacity +10 and weekly trades +1 per staffed level, and migration pull +25% (`unscaled`). Whether trade capacity follows trade demand still needs a run that compares 1946 capacity with traded volume. No capacity number was rebalanced.

The engine may have read only one of the two blocks, so the merge may switch the +25% migration pull on for the first time. Migration pull is not part of the trade function; whether trade centers keep it is Jack's call.
