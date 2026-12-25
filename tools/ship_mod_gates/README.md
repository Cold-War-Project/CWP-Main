# ship_mod_gates

`gen.py` writes `unlocking_technologies = { <tech> }` into every mod in `common/ship_modifications/cwp_*.txt`
and rewrites `gates.csv` (hull, slot, tier, key, loc name, tech, tech era). Run it from anywhere; it is idempotent
(an existing line is replaced, free mods get none). `--check` asserts without writing.

Rule: tier 1 of every slot, tier 2 of armor and propulsion, and 37 plain utility mods are free. Every other
tier takes the tech in the `MATRIX` table at the top of `gen.py` (tier x slot). Gun batteries use the control column,
carrier air wings the air-wing column, submarine weapons T7 `autonomous_swarms`, and 18 utility mods are gated by
carrier air wings the air-wing column, submarine weapons T7 `autonomous_swarms`, and 19 utility mods are gated by
content (`UTILITY`). Per-mod exceptions go in `OVERRIDES`; two are in use. The three transports (troop ship, landing
ship, replenishment ship) have the second tier of every slot free. The ultracarrier (lowest tier 4) and arsenal ship
(lowest tier 5) get their lowest tier with the hull.

**Base designs.** Every hull has one uneditable base design per country, and the game fills each of its slots with the
second mod (`SHIP_TEMPLATE_DEFAULT_MODIFICATION_LEVEL = 2`) unless the ship type names another in
`default_modifications`. A design with an unresearched mod cannot be built, so with tier 2 gated every base design in the
world was locked in 1946 and only players who drew their own design (ship designer DLC) could build a ship. `gen.py`
therefore also writes `default_modifications` into every warship type: per slot, the highest tier whose tech is free, the
hull's own tech or a prerequisite of it. Rerun it after changing a hull's tech or the tree. A save keeps the base designs
it already holds, which is why the transports' second tier is free as well. The 1946 fleets use base designs, so they
start with parts their owners can build.

Asserts: every tech exists; per hull and slot the tech era never falls going up a tier; a hull's lowest tier per slot
is free or no later than the hull's own ship-type tech; every hull has a base design its own tech can build. Slot, tier and hull come from the key
(`ship_mod_<hull>_<slot>_tier_<n>`); the weapon kind from the loc name ("Gun Battery", "Air Wing", "Strike Wing").
Ship types themselves are gated by hand (`unlocking_technologies` in `common/ship_types/cwp_*.txt`).
