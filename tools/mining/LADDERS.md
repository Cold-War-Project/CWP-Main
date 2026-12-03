# Mining rework: extraction ladders (generated)

Written by `tools/mining/gen_ladders.py` from `tools/mining/ladders.json`; do not edit by hand. Values per building level at full staffing and base prices (`common/goods`). Wages are not deducted.

Columns: **out** units of the mined good; **jobs** total (laborers/machinists/engineers); **in/unit** input value per unit of output; **ratio** input value / output value; **VA** output value - input value; **prod** output per worker as a multiple of r1; **vs CWP2** the CWP2 rung the anchor compares with (r2 bucket wheel, r3-r4 borehole, r5-r8 deep vein) as out / in-per-unit; **step** the comparison with the rung below (method rungs: added output value / added input value, must be >= 1.5; r7: break-even machine/output price ratio at zero wage, 1.5 by Jack's rule, against r6; r8 is built on r6).

## How the numbers are derived

- Output index (x r1 units): JUDGE 2.4.1, r5 flattened from 3.15 to 2.8 (REVIEW M8).
- Jobs index (x r1 jobs): chosen so labour productivity (output index / jobs index) tracks history. The 1980s rung (r5) gives 3.1x r1 in the base group alone (US coal ~2.5x 1946-1980, RESERVES.md); r6 (late 1990s) 6.9x as JUDGE (US coal 1950-2000 ~9.2x with the process and transport groups). JUDGE's 0.93/0.83/0.73/0.63 gave 5.0x at r5, which REVIEW M8 flags as an overshoot.
- L/M/E shares: JUDGE 2.4.1. Laborers never fall below laborer_floor, the 600 that double-stack containers (pm_double_stack_containers_mines) remove, so no combination goes negative.
- Input mix: JUDGE (B's lists) with computers 1 in r5/r6 replaced by electricity 3 (same value, 90): a method rung that cuts jobs and adds computers would read as a labour-replacing rung and break the automation rule; only r7 carries machine goods.
- Input VALUE per rung comes from the ratio path in gen_ladders.py (see ratio_path), not from the mix: the mix only splits it between goods.
- On CWP2's current tech tree (before the decade-era re-point) deep_subterranean_mining (r5) is era 4, so r5 (about 2.8x r1) replaces CWP2's 6x deep vein in the 1960s and output per level from era 4 to 6 sits 28-53% below CWP2 (gold 68%); the metal pools make up the capacity, capped sulfur does not. longwall_mining (r4 of coal and sulfur) is era 5, after r5, so it is a dead rung there. The rungs are meant for the decade-era tree (r5 era 6, r6 era 7).
- Input value per unit of output (as a share of output value at base prices), r1 = the family's CWP2 r1 (450 / r1 output value).
- Anchor (REVIEW M4): no rung is dearer per unit than the CWP2 rung it replaces at the same tech. Rung order maps r2 -> CWP2 bucket wheel, r3 and r4 -> CWP2 borehole (in the decade-era tree deep_subterranean_mining is era 6, after every r4 tech), r5-r8 -> CWP2 deep vein.
- r6 is capped so that r7 (r6 plus its machine bundle, sized 1/1.25 of its added output, the pre-3-Dec-2026 sizing kept so r2-r6 do not move) still fits under the deep-vein anchor; r6 is also capped at 0.70 x r1 (JUDGE's r6 inputs/output index).
- Between r1 and r6 the ratio falls geometrically; r2-r5 input value never falls below the rung before it unless the anchor forces it.
- anchor_margin keeps rounding (inputs to 0.5 units) under the anchor.
- Gold is fixed-price, so it takes half the gains (JUDGE 2.4.1, REVIEW m8): output index = 1 + 0.5 x (template - 1). Jobs follow the template from CWP2's 7,000.
- Not anchored to CWP2: CWP2's deep vein gives 180 gold (6x r1) for 1,100 of inputs; half gains cannot match it per unit. Input value per unit is held at gold's r1 share (0.15) on every method rung instead of falling (the deep-gold cost rise JUDGE calls real is carried by the halved output gains).
- r7's machine bundle is sized to gold's own added output so it breaks even at 1.5 like every other mine (REVIEW m8 noted that scaling the template bundle by 2.17 left gold at ~0.62, never automating).

| Rung | Output x r1 | Jobs x r1 | L/M/E % | Input mix (split of the input value) | Tech |
|---|---|---|---|---|---|
| r2 | 1.45 | 0.97 | 66/29/5 | tools 4, explosives 6, engines 3 | bucket_wheel_excavators |
| r3 | 1.92 | 0.95 | 56/36/8 | tools 4, explosives 6, engines 4, electricity 4 | tunnel_boring |
| r4 | 2.5 | 0.92 | 45/43/12 | tools 5, explosives 6, engines 4, electricity 6 | family (below) |
| r5 | 2.8 | 0.9 | 37/47/16 | tools 5, explosives 6, engines 5, electricity 11 | deep_subterranean_mining |
| r6 | 3.91 | 0.57 | 29/50/21 | tools 5, explosives 7, engines 6, electricity 11 | ultra_class_haul_trucks |
| r7 | 4.17 | 0.43 | 19/50/31 | r6 + computers/electronics worth (added output)/1.5 | autonomous_haulage_systems |
| r8 | 4.38 | 0.55 | 25/50/25 | r6 with engines x1/3, electricity x2.25 | battery_electric_mining_equipment |

## coal (coal, cost 30)

r1 ratio 0.326.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_coal` | 46 | 3000 (2400/600/0) | tools 5, explosives 5 | 9.8 | 0.326 | 930 | 1.00 | 46 / 9.8 / 0.326 |  |
| r2 | `pm_bucket_wheel_excavators_coal` | 66.5 | 2900 (1900/850/150) | tools 3.5, explosives 5.5, engines 2.5 | 8.5 | 0.283 | 1,430 | 1.50 | 55 / 13.6 / 0.455 | 5.3x vs r1 |
| r3 | `pm_borehole_tunneling_coal` | 88.5 | 2850 (1600/1000/250) | tools 3, explosives 4.5, engines 3, electricity 3 | 6.9 | 0.232 | 2,040 | 2.03 | 80 / 11.2 / 0.375 | 13.2x vs r2 |
| r4 | `pm_longwall_mining_coal` | 115 | 2750 (1250/1150/350) | tools 4, explosives 4.5, engines 3, electricity 4.5 | 6.1 | 0.203 | 2,750 | 2.73 | 80 / 11.2 / 0.375 | 9.4x vs r3 |
| r5 | `pm_deep_vein_mining_coal` | 129 | 2700 (1000/1250/450) | tools 3, explosives 4, engines 3, electricity 7 | 5.5 | 0.183 | 3,160 | 3.12 | 180 / 6.1 / 0.204 | 42.0x vs r4 |
| r6 | `pm_ultra_class_haulage_coal` | 180 | 1700 (600/750/350) | tools 3.5, explosives 5, engines 3.5, electricity 7.5 | 4.6 | 0.153 | 4,575 | 6.91 | 180 / 6.1 / 0.204 | 13.3x vs r5 |
| r7 | `pm_autonomous_haulage_coal` | 192 | 1300 (600/450/250) | tools 3.5, explosives 5, engines 3.5, electricity 7.5, computers 1.65, electronics 1.5 | 5.5 | 0.185 | 4,696 | 9.63 | 180 / 6.1 / 0.204 | break-even 1.51 |
| r8 | `pm_battery_electric_mining_coal` | 201.5 | 1650 (600/700/350) | tools 3.5, explosives 5, engines 1, electricity 17 | 4.8 | 0.159 | 5,085 | 7.96 | 180 / 6.1 / 0.204 | 4.8x vs r6 |

## iron (iron, cost 40)

r1 ratio 0.250.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_iron` | 45 | 5000 (4000/1000/0) | tools 5, explosives 5 | 10.0 | 0.250 | 1,350 | 1.00 | 45 / 10.0 / 0.250 |  |
| r2 | `pm_bucket_wheel_excavators_iron` | 65 | 4850 (3200/1400/250) | tools 3.5, explosives 5, engines 2.5 | 8.3 | 0.208 | 2,060 | 1.49 | 60 / 12.5 / 0.312 | 8.9x vs r1 |
| r3 | `pm_borehole_tunneling_iron` | 86.5 | 4750 (2650/1700/400) | tools 3, explosives 4.5, engines 3, electricity 3 | 7.1 | 0.178 | 2,845 | 2.02 | 80 / 11.2 / 0.281 | 11.5x vs r2 |
| r4 | `pm_taconite_pelletizing_iron` | 112.5 | 4600 (2050/2000/550) | tools 3.5, explosives 4.5, engines 3, electricity 4.5 | 6.0 | 0.151 | 3,820 | 2.72 | 80 / 11.2 / 0.281 | 16.0x vs r3 |
| r5 | `pm_deep_vein_mining_iron` | 126 | 4500 (1650/2150/700) | tools 3, explosives 3.5, engines 3, electricity 6.5 | 5.3 | 0.133 | 4,370 | 3.11 | 180 / 6.1 / 0.153 | inputs fall vs r4 |
| r6 | `pm_ultra_class_haulage_iron` | 176 | 2850 (850/1400/600) | tools 3, explosives 4, engines 3.5, electricity 6.5 | 4.1 | 0.103 | 6,315 | 6.86 | 180 / 6.1 / 0.153 | 36.4x vs r5 |
| r7 | `pm_autonomous_haulage_iron` | 187.5 | 2150 (600/950/600) | tools 3, explosives 4, engines 3.5, electricity 6.5, computers 2.15, electronics 1.9 | 5.5 | 0.138 | 6,468 | 9.69 | 180 / 6.1 / 0.153 | break-even 1.50 |
| r8 | `pm_battery_electric_mining_iron` | 197 | 2750 (700/1350/700) | tools 3, explosives 4, engines 1, electricity 14.5 | 4.1 | 0.103 | 7,065 | 7.96 | 180 / 6.1 / 0.153 | 9.3x vs r6 |

## copper (copper, cost 40)

r1 ratio 0.375.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_copper` | 30 | 3000 (2400/600/0) | tools 5, explosives 5 | 15.0 | 0.375 | 750 | 1.00 | 30 / 15.0 / 0.375 |  |
| r2 | `pm_bucket_wheel_excavators_copper` | 43.5 | 2900 (1900/850/150) | tools 3, explosives 5, engines 2.5 | 12.0 | 0.299 | 1,220 | 1.50 | 45 / 16.7 / 0.417 | 7.7x vs r1 |
| r3 | `pm_borehole_tunneling_copper` | 57.5 | 2850 (1600/1000/250) | tools 2.5, explosives 4, engines 2.5, electricity 2.5 | 9.1 | 0.228 | 1,775 | 2.02 | 80 / 11.2 / 0.281 | 112.0x vs r2 |
| r4 | `pm_heap_leaching_sx_ew_copper` | 75 | 2750 (1250/1150/350) | tools 3, explosives 3.5, engines 2.5, electricity 3.5 | 7.3 | 0.183 | 2,450 | 2.73 | 80 / 11.2 / 0.281 | 28.0x vs r3 |
| r5 | `pm_deep_vein_mining_copper` | 84 | 2700 (1000/1250/450) | tools 2, explosives 2.5, engines 2, electricity 4.5 | 5.5 | 0.137 | 2,900 | 3.11 | 180 / 6.1 / 0.153 | inputs fall vs r4 |
| r6 | `pm_ultra_class_haulage_copper` | 117.5 | 1700 (600/750/350) | tools 2, explosives 3, engines 2, electricity 4.5 | 4.1 | 0.103 | 4,215 | 6.91 | 180 / 6.1 / 0.153 | 53.6x vs r5 |
| r7 | `pm_autonomous_haulage_copper` | 125 | 1300 (600/450/250) | tools 2, explosives 3, engines 2, electricity 4.5, computers 1.4, electronics 1.25 | 5.5 | 0.137 | 4,314 | 9.62 | 180 / 6.1 / 0.153 | break-even 1.49 |
| r8 | `pm_battery_electric_mining_copper` | 131.5 | 1650 (600/700/350) | tools 2, explosives 3, engines 0.5, electricity 10 | 4.3 | 0.106 | 4,700 | 7.97 | 180 / 6.1 / 0.153 | 7.5x vs r6 |

## ferroalloy (ferroalloys, cost 50)

r1 ratio 0.375.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_ferroalloy` | 24 | 3000 (2400/600/0) | tools 5, explosives 5 | 18.8 | 0.375 | 750 | 1.00 | 24 / 18.8 / 0.375 |  |
| r2 | `pm_bucket_wheel_excavators_ferroalloy` | 35 | 2900 (1900/850/150) | tools 3, explosives 5, engines 2.5 | 14.9 | 0.297 | 1,230 | 1.51 | 36 / 20.8 / 0.417 | 7.9x vs r1 |
| r3 | `pm_borehole_tunneling_ferroalloy` | 46 | 2850 (1600/1000/250) | tools 2.5, explosives 4, engines 2.5, electricity 2.5 | 11.4 | 0.228 | 1,775 | 2.02 | 64 / 14.1 / 0.281 | 110.0x vs r2 |
| r4 | `pm_large_scale_concentrators_ferroalloy` | 60 | 2750 (1250/1150/350) | tools 3, explosives 3.5, engines 2.5, electricity 3.5 | 9.2 | 0.183 | 2,450 | 2.73 | 64 / 14.1 / 0.281 | 28.0x vs r3 |
| r5 | `pm_deep_vein_mining_ferroalloy` | 67 | 2700 (1000/1250/450) | tools 2, explosives 2.5, engines 2, electricity 4.5 | 6.9 | 0.137 | 2,890 | 3.10 | 144 / 7.6 / 0.153 | inputs fall vs r4 |
| r6 | `pm_ultra_class_haulage_ferroalloy` | 94 | 1700 (600/750/350) | tools 2, explosives 3, engines 2, electricity 4.5 | 5.2 | 0.103 | 4,215 | 6.91 | 144 / 7.6 / 0.153 | 54.0x vs r5 |
| r7 | `pm_autonomous_haulage_ferroalloy` | 100 | 1300 (600/450/250) | tools 2, explosives 3, engines 2, electricity 4.5, computers 1.4, electronics 1.25 | 6.9 | 0.137 | 4,314 | 9.62 | 144 / 7.6 / 0.153 | break-even 1.49 |
| r8 | `pm_battery_electric_mining_ferroalloy` | 105 | 1650 (600/700/350) | tools 2, explosives 3, engines 0.5, electricity 10 | 5.3 | 0.107 | 4,690 | 7.95 | 144 / 7.6 / 0.153 | 7.3x vs r6 |

## rare earth elements (rare_earth_elements, cost 40)

r1 ratio 0.375.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_rare_earth_elements` | 30 | 3000 (2400/600/0) | tools 5, explosives 5 | 15.0 | 0.375 | 750 | 1.00 | 30 / 15.0 / 0.375 |  |
| r2 | `pm_bucket_wheel_excavators_rare_earth_elements` | 43.5 | 2900 (1900/850/150) | tools 3, explosives 5, engines 2.5 | 12.0 | 0.299 | 1,220 | 1.50 | 45 / 16.7 / 0.417 | 7.7x vs r1 |
| r3 | `pm_borehole_tunneling_rare_earth_elements` | 57.5 | 2850 (1600/1000/250) | tools 2.5, explosives 4, engines 2.5, electricity 2.5 | 9.1 | 0.228 | 1,775 | 2.02 | 80 / 11.2 / 0.281 | 112.0x vs r2 |
| r4 | `pm_solvent_extraction_separation_rare_earth_elements` | 75 | 2750 (1250/1150/350) | tools 3, explosives 3.5, engines 2.5, electricity 3.5 | 7.3 | 0.183 | 2,450 | 2.73 | 80 / 11.2 / 0.281 | 28.0x vs r3 |
| r5 | `pm_deep_vein_mining_rare_earth_elements` | 84 | 2700 (1000/1250/450) | tools 2, explosives 2.5, engines 2, electricity 4.5 | 5.5 | 0.137 | 2,900 | 3.11 | 180 / 6.1 / 0.153 | inputs fall vs r4 |
| r6 | `pm_ultra_class_haulage_rare_earth_elements` | 117.5 | 1700 (600/750/350) | tools 2, explosives 3, engines 2, electricity 4.5 | 4.1 | 0.103 | 4,215 | 6.91 | 180 / 6.1 / 0.153 | 53.6x vs r5 |
| r7 | `pm_autonomous_haulage_rare_earth_elements` | 125 | 1300 (600/450/250) | tools 2, explosives 3, engines 2, electricity 4.5, computers 1.4, electronics 1.25 | 5.5 | 0.137 | 4,314 | 9.62 | 180 / 6.1 / 0.153 | break-even 1.49 |
| r8 | `pm_battery_electric_mining_rare_earth_elements` | 131.5 | 1650 (600/700/350) | tools 2, explosives 3, engines 0.5, electricity 10 | 4.3 | 0.106 | 4,700 | 7.97 | 180 / 6.1 / 0.153 | 7.5x vs r6 |

## bauxite (bauxite, cost 40)

r1 ratio 0.250.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_bauxite` | 45 | 3000 (2400/600/0) | tools 5, explosives 5 | 10.0 | 0.250 | 1,350 | 1.00 | 45 / 10.0 / 0.250 |  |
| r2 | `pm_bucket_wheel_excavators_bauxite` | 65 | 2900 (1900/850/150) | tools 3.5, explosives 5, engines 2.5 | 8.3 | 0.208 | 2,060 | 1.49 | 60 / 12.5 / 0.312 | 8.9x vs r1 |
| r3 | `pm_borehole_tunneling_bauxite` | 86.5 | 2850 (1600/1000/250) | tools 3, explosives 4.5, engines 3, electricity 3 | 7.1 | 0.178 | 2,845 | 2.02 | 80 / 11.2 / 0.281 | 11.5x vs r2 |
| r4 | `pm_large_scale_concentrators_bauxite` | 112.5 | 2750 (1250/1150/350) | tools 3.5, explosives 4.5, engines 3, electricity 4.5 | 6.0 | 0.151 | 3,820 | 2.73 | 80 / 11.2 / 0.281 | 16.0x vs r3 |
| r5 | `pm_deep_vein_mining_bauxite` | 126 | 2700 (1000/1250/450) | tools 3, explosives 3.5, engines 3, electricity 6.5 | 5.3 | 0.133 | 4,370 | 3.11 | 180 / 6.1 / 0.153 | inputs fall vs r4 |
| r6 | `pm_ultra_class_haulage_bauxite` | 176 | 1700 (600/750/350) | tools 3, explosives 4, engines 3.5, electricity 6.5 | 4.1 | 0.103 | 6,315 | 6.90 | 180 / 6.1 / 0.153 | 36.4x vs r5 |
| r7 | `pm_autonomous_haulage_bauxite` | 187.5 | 1300 (600/450/250) | tools 3, explosives 4, engines 3.5, electricity 6.5, computers 2.15, electronics 1.9 | 5.5 | 0.138 | 6,468 | 9.62 | 180 / 6.1 / 0.153 | break-even 1.50 |
| r8 | `pm_battery_electric_mining_bauxite` | 197 | 1650 (600/700/350) | tools 3, explosives 4, engines 1, electricity 14.5 | 4.1 | 0.103 | 7,065 | 7.96 | 180 / 6.1 / 0.153 | 9.3x vs r6 |

## uranium (uranium, cost 40)

r1 ratio 0.375.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_uranium` | 30 | 3000 (2400/600/0) | tools 5, explosives 5 | 15.0 | 0.375 | 750 | 1.00 | 30 / 15.0 / 0.375 |  |
| r2 | `pm_bucket_wheel_excavators_uranium` | 43.5 | 2900 (1900/850/150) | tools 3, explosives 5, engines 2.5 | 12.0 | 0.299 | 1,220 | 1.50 | 45 / 16.7 / 0.417 | 7.7x vs r1 |
| r3 | `pm_borehole_tunneling_uranium` | 57.5 | 2850 (1600/1000/250) | tools 2.5, explosives 4, engines 2.5, electricity 2.5 | 9.1 | 0.228 | 1,775 | 2.02 | 80 / 11.2 / 0.281 | 112.0x vs r2 |
| r4 | `pm_in_situ_leach_mining_uranium` | 75 | 1200 (600/450/150) | chemicals 8.5, electricity 4.5 | 5.2 | 0.130 | 2,610 | 6.25 | 80 / 11.2 / 0.281 | inputs fall vs r3 |
| r5 | `pm_deep_vein_mining_uranium` | 84 | 2700 (1000/1250/450) | tools 2, explosives 2.5, engines 2, electricity 4.5 | 5.5 | 0.137 | 2,900 | 3.11 | 180 / 6.1 / 0.153 | 5.1x vs r4 |
| r6 | `pm_ultra_class_haulage_uranium` | 117.5 | 1700 (600/750/350) | tools 2, explosives 3, engines 2, electricity 4.5 | 4.1 | 0.103 | 4,215 | 6.91 | 180 / 6.1 / 0.153 | 53.6x vs r5 |
| r7 | `pm_autonomous_haulage_uranium` | 125 | 1300 (600/450/250) | tools 2, explosives 3, engines 2, electricity 4.5, computers 1.4, electronics 1.25 | 5.5 | 0.137 | 4,314 | 9.62 | 180 / 6.1 / 0.153 | break-even 1.49 |
| r8 | `pm_battery_electric_mining_uranium` | 131.5 | 1650 (600/700/350) | tools 2, explosives 3, engines 0.5, electricity 10 | 4.3 | 0.106 | 4,700 | 7.97 | 180 / 6.1 / 0.153 | 7.5x vs r6 |

## lead (lead, cost 40)

r1 ratio 0.375.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_lead` | 30 | 3000 (2400/600/0) | tools 5, explosives 5 | 15.0 | 0.375 | 750 | 1.00 | 30 / 15.0 / 0.375 |  |
| r2 | `pm_bucket_wheel_excavators_lead` | 43.5 | 2900 (1900/850/150) | tools 3, explosives 5, engines 2.5 | 12.0 | 0.299 | 1,220 | 1.50 | 45 / 16.7 / 0.417 | 7.7x vs r1 |
| r3 | `pm_borehole_tunneling_lead` | 57.5 | 2850 (1600/1000/250) | tools 2.5, explosives 4, engines 2.5, electricity 2.5 | 9.1 | 0.228 | 1,775 | 2.02 | 80 / 11.2 / 0.281 | 112.0x vs r2 |
| r4 | `pm_large_scale_concentrators_lead` | 75 | 2750 (1250/1150/350) | tools 3, explosives 3.5, engines 2.5, electricity 3.5 | 7.3 | 0.183 | 2,450 | 2.73 | 80 / 11.2 / 0.281 | 28.0x vs r3 |
| r5 | `pm_deep_vein_mining_lead` | 84 | 2700 (1000/1250/450) | tools 2, explosives 2.5, engines 2, electricity 4.5 | 5.5 | 0.137 | 2,900 | 3.11 | 180 / 6.1 / 0.153 | inputs fall vs r4 |
| r6 | `pm_ultra_class_haulage_lead` | 117.5 | 1700 (600/750/350) | tools 2, explosives 3, engines 2, electricity 4.5 | 4.1 | 0.103 | 4,215 | 6.91 | 180 / 6.1 / 0.153 | 53.6x vs r5 |
| r7 | `pm_autonomous_haulage_lead` | 125 | 1300 (600/450/250) | tools 2, explosives 3, engines 2, electricity 4.5, computers 1.4, electronics 1.25 | 5.5 | 0.137 | 4,314 | 9.62 | 180 / 6.1 / 0.153 | break-even 1.49 |
| r8 | `pm_battery_electric_mining_lead` | 131.5 | 1650 (600/700/350) | tools 2, explosives 3, engines 0.5, electricity 10 | 4.3 | 0.106 | 4,700 | 7.97 | 180 / 6.1 / 0.153 | 7.5x vs r6 |

## sulfur (sulfur, cost 50)

r1 ratio 0.300.

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_sulfur` | 30 | 4000 (3200/800/0) | tools 5, explosives 5 | 15.0 | 0.300 | 1,050 | 1.00 | 30 / 15.0 / 0.300 |  |
| r2 | `pm_bucket_wheel_excavators_sulfur` | 43.5 | 3900 (2550/1150/200) | tools 3, explosives 4.5, engines 2.5 | 11.4 | 0.228 | 1,680 | 1.49 | 45 / 16.7 / 0.333 | 15.0x vs r1 |
| r3 | `pm_borehole_tunneling_sulfur` | 57.5 | 3800 (2150/1350/300) | tools 2.5, explosives 3.5, engines 2.5, electricity 2.5 | 8.7 | 0.174 | 2,375 | 2.02 | 80 / 11.2 / 0.225 | 140.0x vs r2 |
| r4 | `pm_longwall_mining_sulfur` | 75 | 3700 (1650/1600/450) | tools 2.5, explosives 3, engines 2, electricity 3 | 6.1 | 0.123 | 3,290 | 2.70 | 80 / 11.2 / 0.225 | inputs fall vs r3 |
| r5 | `pm_deep_vein_mining_sulfur` | 84 | 3600 (1350/1700/550) | tools 2, explosives 2.5, engines 2, electricity 5 | 5.7 | 0.113 | 3,725 | 3.11 | 180 / 6.1 / 0.122 | 30.0x vs r4 |
| r6 | `pm_ultra_class_haulage_sulfur` | 117.5 | 2300 (650/1150/500) | tools 2, explosives 2.5, engines 1.5, electricity 4 | 3.5 | 0.071 | 5,460 | 6.81 | 180 / 6.1 / 0.122 | inputs fall vs r5 |
| r7 | `pm_autonomous_haulage_sulfur` | 125 | 1700 (600/700/400) | tools 2, explosives 2.5, engines 1.5, electricity 4, computers 1.75, electronics 1.55 | 5.3 | 0.106 | 5,584 | 9.80 | 180 / 6.1 / 0.122 | break-even 1.50 |
| r8 | `pm_battery_electric_mining_sulfur` | 131.5 | 2200 (600/1050/550) | tools 2, explosives 2.5, engines 0.5, electricity 9 | 3.8 | 0.077 | 6,070 | 7.97 | 180 / 6.1 / 0.122 | 7.8x vs r6 |

## gold (gold, cost 100)

r1 ratio 0.150. Gold: half gains, not anchored (see above).

| Rung | PM | out | jobs (L/M/E) | inputs | in/unit | ratio | VA | prod | vs CWP2 (out / in/unit / ratio) | step |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | `pm_mechanized_extraction_gold` | 30 | 7000 (5600/1400/0) | tools 5, explosives 5 | 15.0 | 0.150 | 2,550 | 1.00 | 30 / 15.0 / 0.150 |  |
| r2 | `pm_bucket_wheel_excavators_gold` | 37 | 6800 (4500/1950/350) | tools 3.5, explosives 5, engines 2.5 | 14.6 | 0.146 | 3,160 | 1.27 | 45 / 16.7 / 0.167 | 7.8x vs r1 |
| r3 | `pm_borehole_tunneling_gold` | 44 | 6650 (3700/2400/550) | tools 3, explosives 5, engines 3, electricity 3 | 14.5 | 0.145 | 3,760 | 1.54 | 80 / 11.2 / 0.113 | 7.0x vs r2 |
| r4 | `pm_heap_leaching_gold` | 52.5 | 6450 (2900/2800/750) | tools 4.5, explosives 5, engines 3.5, electricity 5 | 15.0 | 0.150 | 4,460 | 1.90 | 80 / 11.2 / 0.113 | 5.7x vs r3 |
| r5 | `pm_deep_vein_mining_gold` | 57 | 6300 (2350/2950/1000) | tools 4, explosives 4.5, engines 4, electricity 8.5 | 15.4 | 0.154 | 4,820 | 2.11 | 180 / 6.1 / 0.061 | 5.0x vs r4 |
| r6 | `pm_ultra_class_haulage_gold` | 73.5 | 4000 (1150/2000/850) | tools 4.5, explosives 6, engines 5.5, electricity 10 | 15.1 | 0.151 | 6,240 | 4.29 | 180 / 6.1 / 0.061 | 7.2x vs r5 |
| r7 | `pm_autonomous_haulage_gold` | 77.5 | 3000 (600/1500/900) | tools 4.5, explosives 6, engines 5.5, electricity 10, computers 1.85, electronics 1.65 | 17.7 | 0.177 | 6,374 | 6.03 | 180 / 6.1 / 0.061 | break-even 1.51 |
| r8 | `pm_battery_electric_mining_gold` | 80.5 | 3850 (950/1950/950) | tools 4.5, explosives 6, engines 2, electricity 22.5 | 15.8 | 0.158 | 6,775 | 4.88 | 180 / 6.1 / 0.061 | 4.2x vs r6 |

## Mining processes group (`pmg_mining_processes_<mine>`)

- pmg_mining_processes_<mine>: structure from econ/automation-rule (engineers only: +100/+200/+300/+400 per level, no machinist cuts, so manual extraction + blasting can never leave negative machinists). Its input lists are kept.
- REVIEW M6: every rung has VA >= 0 at base on its own goods. conventional and bulk outputs are automation's except where VA < 0 (coal conventional 8 -> 9, rare earths bulk 10 -> 15, gold bulk 5 -> 15).
- Machine-goods rungs follow Jack's automation rule against bulk explosives (the best rung without machine goods): output value = bulk output value + extra explosives at cost + 1.5 x machine-goods value. They break even at a 1.5 machine/output price ratio at zero wage and lose to bulk explosives when machine goods sit at 1.75x.
- Coal's bulk rung keeps explosives 5 (automation's list): it is the 1946 start PM on 68 coal mines, and its numbers stay as they are.

| Mine | PM | inputs | output | engineers | VA | break-even vs bulk |
|---|---|---|---|---|---|---|
| coal | `pm_conventional_blasting_coal` | explosives 5 | coal 9 | 100 | 20 | - |
| coal | `pm_bulk_explosives_coal` | explosives 5 | coal 10 | 200 | 50 | - |
| coal | `pm_safe_mining_explosives_coal` | explosives 5, electronics 5 | coal 25 | 300 | 200 | 1.50 |
| coal | `pm_computer_aided_mine_planning_coal` | explosives 10, computers 5 | coal 40.85 | 400 | 276 | 1.50 |
| iron | `pm_conventional_blasting_iron` | explosives 5 | iron 8 | 100 | 70 | - |
| iron | `pm_bulk_explosives_iron` | explosives 10 | iron 15 | 200 | 100 | - |
| iron | `pm_safe_mining_explosives_iron` | explosives 10, electronics 5 | iron 26.25 | 300 | 250 | 1.50 |
| iron | `pm_computer_aided_mine_planning_iron` | explosives 15, computers 5 | iron 38.1 | 400 | 324 | 1.50 |
| copper | `pm_conventional_blasting_copper` | explosives 5 | copper 8 | 100 | 70 | - |
| copper | `pm_bulk_explosives_copper` | explosives 10 | copper 15 | 200 | 100 | - |
| copper | `pm_safe_mining_explosives_copper` | explosives 10, electronics 5 | copper 26.25 | 300 | 250 | 1.50 |
| copper | `pm_computer_aided_mine_planning_copper` | explosives 10, computers 5 | copper 31.9 | 400 | 326 | 1.50 |
| ferroalloy | `pm_conventional_blasting_ferroalloy` | explosives 5 | ferroalloys 6.4 | 100 | 70 | - |
| ferroalloy | `pm_bulk_explosives_ferroalloy` | explosives 10 | ferroalloys 12 | 200 | 100 | - |
| ferroalloy | `pm_safe_mining_explosives_ferroalloy` | explosives 10, electronics 5 | ferroalloys 21 | 300 | 250 | 1.50 |
| ferroalloy | `pm_computer_aided_mine_planning_ferroalloy` | explosives 10, computers 5 | ferroalloys 25.5 | 400 | 325 | 1.50 |
| rare_earth_elements | `pm_conventional_blasting_rare_earth_elements` | explosives 5 | rare_earth_elements 8 | 100 | 70 | - |
| rare_earth_elements | `pm_bulk_explosives_rare_earth_elements` | explosives 10 | rare_earth_elements 15 | 200 | 100 | - |
| rare_earth_elements | `pm_safe_mining_explosives_rare_earth_elements` | explosives 10, electronics 5 | rare_earth_elements 26.25 | 300 | 250 | 1.50 |
| rare_earth_elements | `pm_computer_aided_mine_planning_rare_earth_elements` | explosives 15, computers 5 | rare_earth_elements 38.1 | 400 | 324 | 1.50 |
| bauxite | `pm_conventional_blasting_bauxite` | explosives 5 | bauxite 8 | 100 | 70 | - |
| bauxite | `pm_bulk_explosives_bauxite` | explosives 10 | bauxite 15 | 200 | 100 | - |
| bauxite | `pm_safe_mining_explosives_bauxite` | explosives 10, electronics 5 | bauxite 26.25 | 300 | 250 | 1.50 |
| bauxite | `pm_computer_aided_mine_planning_bauxite` | explosives 10, computers 5 | bauxite 31.9 | 400 | 326 | 1.50 |
| uranium | `pm_conventional_blasting_uranium` | explosives 5 | uranium 8 | 100 | 70 | - |
| uranium | `pm_bulk_explosives_uranium` | explosives 10 | uranium 15 | 200 | 100 | - |
| uranium | `pm_safe_mining_explosives_uranium` | explosives 10, electronics 5 | uranium 26.25 | 300 | 250 | 1.50 |
| uranium | `pm_computer_aided_mine_planning_uranium` | explosives 10, computers 5 | uranium 31.9 | 400 | 326 | 1.50 |
| lead | `pm_conventional_blasting_lead` | explosives 5 | lead 8 | 100 | 70 | - |
| lead | `pm_bulk_explosives_lead` | explosives 10 | lead 15 | 200 | 100 | - |
| lead | `pm_safe_mining_explosives_lead` | explosives 10, electronics 5 | lead 26.25 | 300 | 250 | 1.50 |
| lead | `pm_computer_aided_mine_planning_lead` | explosives 10, computers 5 | lead 31.9 | 400 | 326 | 1.50 |
| sulfur | `pm_conventional_blasting_sulfur` | explosives 5 | sulfur 8 | 100 | 150 | - |
| sulfur | `pm_bulk_explosives_sulfur` | explosives 10 | sulfur 15 | 200 | 250 | - |
| sulfur | `pm_safe_mining_explosives_sulfur` | explosives 10, electronics 5 | sulfur 24 | 300 | 400 | 1.50 |
| sulfur | `pm_computer_aided_mine_planning_sulfur` | explosives 15, computers 5 | sulfur 33.5 | 400 | 475 | 1.50 |
| gold | `pm_conventional_blasting_gold` | explosives 5 | gold 8 | 100 | 550 | - |
| gold | `pm_bulk_explosives_gold` | explosives 15 | gold 15 | 200 | 750 | - |
| gold | `pm_safe_mining_explosives_gold` | explosives 20, electronics 5 | gold 22 | 300 | 900 | 1.50 |
| gold | `pm_computer_aided_mine_planning_gold` | explosives 25, computers 5 | gold 26.75 | 400 | 975 | 1.50 |

## Oil rig, gas well, oil platform

- JUDGE 2.4.2 (oil rig, gas well, oil platform) with REVIEW M5/m6/m11. Jobs fall from 10,000 (oil, platform) and 5,000 (gas, audit fixes) to 1,500-4,000.
- Inputs per level follow the JUDGE ratios (value of inputs / value of main output) at the pre-P1-3 crude output; goods mixes are CWP2's per building, scaled. Since crude_output_scale (below) the written ratios are JUDGE / 2.5 on purpose: crude is a large good and the extra value is oil rent, so inputs are not scaled with it (scaling them would add ~2,050 engines and ~4,100 tools a week in 1946; engines cannot take that). Computers come out of the method rungs (geosteering, tension leg, integrated deepwater) for the same reason as the mines: only the labour-replacing rungs carry machine goods.
- pm_rotary_drilling keeps CWP2 inputs (only jobs change, 1946 intact apart from the job cut JUDGE asks for); its output 55 is written x crude_output_scale (137.5).
- Labour-replacing rungs (pm_automated_drilling, pm_subsea_production_systems) = the rung below plus a machine bundle worth 1/1.5 of the added output: break-even 1.5, lose at 1.75.
- Pad drilling (oil and gas) is built on geosteering / shale, never on automated drilling: no machine goods (REVIEW M5).
- pm_natural_gas_fracking is the shale rung (REVIEW m6), on shale_gas_fracturing in the 2046 tree. pm_integrated_deepwater_systems stays in the platform ladder after tension leg.
- Laborers never fall below 1,000, the most a land pipeline or a shuttle tanker now removes.
- Gas ladder order (agreed with the tech tree thread, 3 Dec 2026): pm_dense_natural_gas_pumping on long_distance_pipelines (era 3, set on this branch), pm_seismic_gas_field_development on three_dimensional_seismic (era 6), pm_natural_gas_fracking on shale_gas_fracturing (era 8), pad drilling (era 9).
- crude_output_scale 2.5 (econ/refinery-yield, audit rule P1-3): refineries make 1.00-1.25 fuel per crude instead of 2-11, so every crude output listed here is written x2.5 (pm_rotary_drilling 55 -> 137.5), which keeps 1946 world crude supply level with the new refinery demand at full staffing (static check 1.04). Inputs and jobs per level stay as listed. The labour-replacing rungs' machine bundles scale with the added crude, so break-even stays 1.5. Cross-check: the US ratio in docs/agents/areas/start-situation.md (2.5 Mt a rig level, 0.4 Mt of runs a refinery level) gives 2.2.
- Pipelines and shuttle tankers remove a quarter of what they did (-500/-800/-1,000 laborers), because wells now employ 1,500-4,000 instead of 5,000-10,000. Their inputs keep the same extra cost per laborer removed over the plain rung (tanker trucks: 500 of automobiles; tanker barges: clippers 5): pipelines 0.11 (was 0.12), high-density 0.24 (0.24), long-distance 0.15 (0.15), shuttle 0.075 (0.075), dynamic positioning 0.075 (0.075).

| PMG | PM | out | jobs (L/M/E) | inputs | ratio | VA | step |
|---|---|---|---|---|---|---|---|
| pmg_base_conventional_oil_well | `pm_rotary_drilling` | oil 137.5 | 4000 (2600/1200/200) | tools 10, engines 5 | 0.127 | 4,800 |  |
| pmg_base_conventional_oil_well | `pm_waterflooding_recovery` | oil 212.5 | 3500 (2100/1150/250) | tools 10.5, engines 7, electricity 3.5 | 0.111 | 7,555 | 12.2x vs pm_rotary_drilling |
| pmg_base_conventional_oil_well | `pm_enhanced_oil_recovery` | oil 287.5 | 3000 (1750/1000/250) | tools 12.5, engines 9.5, electricity 6 | 0.109 | 10,250 | 9.8x vs pm_waterflooding_recovery |
| pmg_base_conventional_oil_well | `pm_seismic_field_development` | oil 350 | 2600 (1450/850/300) | tools 13.5, engines 11, electricity 8.5 | 0.104 | 12,545 | 12.2x vs pm_enhanced_oil_recovery |
| pmg_base_conventional_oil_well | `pm_geosteering_precision_recovery` | oil 412.5 | 2200 (1150/750/300) | tools 15.5, engines 13, electricity 10 | 0.103 | 14,800 | 10.2x vs pm_seismic_field_development |
| pmg_base_conventional_oil_well | `pm_automated_drilling` | oil 437.5 | 1700 (1000/350/350) | tools 15.5, engines 13, electricity 10, computers 4.25, electronics 4.75 | 0.135 | 15,132 | break-even 1.50 vs pm_geosteering_precision_recovery |
| pmg_base_conventional_oil_well | `pm_pad_drilling` | oil 487.5 | 1500 (1000/250/250) | tools 20.5, engines 17.5, electricity 13 | 0.116 | 17,240 | 5.4x vs pm_geosteering_precision_recovery |
| pmg_base_conventional_gas_well | `pm_natural_gas_pumps` | natural_gas 50 | 3000 (2150/650/200) | tools 7, engines 4 | 0.260 | 1,480 |  |
| pmg_base_conventional_gas_well | `pm_dense_natural_gas_pumping` | natural_gas 85 | 2600 (1700/650/250) | tools 9, engines 6.5, electricity 4.5 | 0.260 | 2,515 | 3.8x vs pm_natural_gas_pumps |
| pmg_base_conventional_gas_well | `pm_seismic_gas_field_development` | natural_gas 120 | 2200 (1350/550/300) | tools 12.5, engines 9.5, electricity 6 | 0.260 | 3,550 | 3.8x vs pm_dense_natural_gas_pumping |
| pmg_base_conventional_gas_well | `pm_natural_gas_fracking` | natural_gas 160, sulfur 2 | 1900 (1150/450/300) | tools 19, engines 13, electricity 6.5 | 0.267 | 4,765 | 3.5x vs pm_seismic_gas_field_development |
| pmg_base_conventional_gas_well | `pm_pad_drilling_gas` | natural_gas 185, sulfur 2 | 1500 (1000/250/250) | tools 22, engines 15, electricity 7.5 | 0.267 | 5,495 | 3.7x vs pm_natural_gas_fracking |
| pmg_base_conventional_oil_platform | `pm_fixed_steel_platforms` | oil 175 | 3000 (1800/1000/200) | tools 6.5, engines 6.5, steel 13 | 0.186 | 5,700 |  |
| pmg_base_conventional_oil_platform | `pm_floating_semi_submersibles` | oil 300 | 2700 (1500/950/250) | tools 11, engines 5.5, steel 22 | 0.156 | 10,130 | 8.8x vs pm_fixed_steel_platforms |
| pmg_base_conventional_oil_platform | `pm_tension_leg_platforms` | oil 462.5 | 2400 (1300/800/300) | tools 17, engines 11, steel 28 | 0.148 | 15,760 | 7.5x vs pm_floating_semi_submersibles |
| pmg_base_conventional_oil_platform | `pm_integrated_deepwater_systems` | oil 512.5 | 2400 (1300/800/300) | tools 18.5, engines 14, steel 32.5 | 0.156 | 17,295 | 4.3x vs pm_tension_leg_platforms |
| pmg_base_conventional_oil_platform | `pm_subsea_production_systems` | oil 550 | 1800 (1000/450/350) | tools 18.5, engines 14, steel 32.5, computers 4.12, electronics 10.5 | 0.191 | 17,794 | break-even 1.50 vs pm_integrated_deepwater_systems |

| Transport PM | inputs | laborers |
|---|---|---|
| `pm_pipelines` | steel 7.5, engines 3 | -500 |
| `pm_high_density_pipelines` | steel 8.5, engines 4.5 | -800 |
| `pm_long_distance_pipelines` | steel 8.8, engines 3.5 | -1000 |
| `pm_shuttle_tankers` | clippers 6.25 | -500 |
| `pm_direct_positioning_shuttle_tankers` | clippers 7.5 | -1000 |

## Checks

- all passed: anchors, method-rung pay >= 1.5x, break-even per spec +- 0.05, no win at machine x1.75, laborer floors, VA >= 0 in the processes group

