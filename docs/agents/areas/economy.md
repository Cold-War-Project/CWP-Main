# Economy area: production-method rules

Rules for production methods (PMs) that are not tied to one ladder. Each is a consistent rule from the economy audit of 3 Dec 2026 (`/mnt/project-files/reports/econ-audit-2026-12-03/SUMMARY.md`).

## State modifiers on production methods (P1-4, Dec 2026)

**Rule.** State-wide throughput comes only from government and administration buildings, as in vanilla. Any other PM that raises output raises its own building only (`building_modifiers`, `unscaled` `building_throughput_add`). A `workforce_scaled` throughput in `state_modifiers` counts once per staffed level, so it grows without bound as the building expands; no PM outside government buildings may carry one.

A PM outside government buildings may still carry `state_modifiers` for its building's own vanilla-style function:

| Building | Allowed state modifiers |
|---|---|
| Railways, ports, airports, urban-center public transport | `state_infrastructure_add`, pollution |
| Trade centers | trade capacity, weekly trades, trade quantity, migration pull |
| Naval bases and fortifications | blockade resistance, naval fortification |
| Construction sector | `state_construction_mult` (sized in `13_construction.txt`) |
| Manor houses | aristocrat investment-pool efficiency |
| Any industry | `state_pollution_generation_add` |

Monuments are unique, single-level buildings and keep their state modifiers as in vanilla, including building-group throughput (tourism, government administration) and Big Ben's +1% throughput.

Applied (branch `econ/state-modifiers`):

| PM | Before | After |
|---|---|---|
| `pm_internet_servers` (telecommunications, switching) | +5% throughput to every building in the state per staffed level | +10% own throughput, `unscaled` |
| `pm_satellite_internet_constellations` | the same state modifier, plus +15% own throughput | +25% own throughput, `unscaled` |
| `pm_international_airport` | +25% tourism throughput in the state | removed; the PM beats `pm_regional_airport` on transport alone (net 3,900 vs 3,100 a level, same jobs) |
| `pm_hotel_casinos` | turmoil effects +5% in the state per staffed level | removed |
| `pm_trade_center` | two `state_modifiers` blocks, so one was probably ignored | one block: trade capacity +10 and weekly trades +1 per staffed level, migration pull +25% `unscaled` |

Sizing: each switching rung beats the one before it at every base rung it meets. Internet servers beat digital switchboards on inputs (690 vs 720) and jobs (250 vs 1,500) before the throughput; satellite internet nets 5,688 vs 5,401 a level at 3G broadband and 7,063 vs 6,611 at 5G.

Trade capacity follows trade demand: capacity is `workforce_scaled`, so it comes from the trade-center levels that trade routes make the AI build, and no other building adds it per level.
