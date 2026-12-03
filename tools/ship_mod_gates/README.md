# ship_mod_gates

`gen.py` writes `unlocking_technologies = { <tech> }` into every mod in `common/ship_modifications/cwp_*.txt`
and rewrites `gates.csv` (hull, slot, tier, key, loc name, tech, tech era). Run it from anywhere; it is idempotent
(an existing line is replaced, free mods get none). `--check` asserts without writing.

Rule: tier 1 of every slot, tier 2 of armor and propulsion, and 38 plain utility mods are free. Every other
tier takes the tech in the `MATRIX` table at the top of `gen.py` (tier x slot). Gun batteries use the control column,
carrier air wings the air-wing column, submarine weapons T7 `autonomous_swarms`, and 18 utility mods are gated by
content (`UTILITY`). Per-mod exceptions go in `OVERRIDES`.

Asserts: every tech exists; per hull and slot the tech era never falls going up a tier; a hull's lowest tier per slot
is free or no later than the hull's own ship-type tech. Slot, tier and hull come from the key
(`ship_mod_<hull>_<slot>_tier_<n>`); the weapon kind from the loc name ("Gun Battery", "Air Wing", "Strike Wing").
Ship types themselves are gated by hand (`unlocking_technologies` in `common/ship_types/cwp_*.txt`).
