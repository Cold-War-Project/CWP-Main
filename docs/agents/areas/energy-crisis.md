# Area notes: the energy crisis (generic Cold War situation)

Audit item 12 (generic situations for every country), slice 2. Built 2026-11-18; reworked the same day to drop its bar (Jack's team: not every JE should be bar management). See also [red-scare.md](red-scare.md) and [../je-design-patterns.md](../je-design-patterns.md).

- JE `je_cwp_energy_crisis`, `common/journal_entries/cwp_energy_crisis.txt`. Prefix `cwp_ec_`.
- **Opens** for a country of minor-power rank or above that **owns its market** (subjects and junior members of another market don't get it), from **1 January 1948** (postwar grace period: the 1946 economy starts with general shortages, Jack's playtest 2026-11-18), when `refined_fuel` costs more than **75%** over base price there (`cwp_ec_is_candidate`). After it ends it cannot reopen for 5 years. The date only gates when the crisis becomes possible; the market decides whether it happens.
- **The twist: no bar.** The crisis is the fuel price in our own market (shown in `status_desc`), and every outcome is a visible condition list:
  - fuel back under 20% above base (passes);
  - fuel under 50% above base for 24 months in a row (the economy adapts; counter `cwp_ec_eased_months`);
  - **mission then button:** fund the Energy Independence Programme (5% of GDP), build a nuclear power plant or 3 levels of hydro, and since the programme began either add 3 levels of our own energy (`cwp_ec_energy_levels`: wells, platforms, renewables, a nuclear level counts as 3) or use 10% less refined fuel (`cwp_ec_less_dependent`), keep conservation or rationing in force, then press Declare Energy Independence (-10% fuel input for 10 years);
  - **fuel riots** (condition-list failure): a year into the crisis (`cwp_ec_months`), fuel at twice its base price, government legitimacy under 50, and no price controls in force.
- **Buttons:** Appeal for Conservation (-10% fuel input; a standing campaign, `cwp_stance_ec_conservation`), Ration Fuel (-15% for 2 years; once per crisis, `cwp_ec_rationing_used` on the JE; petty bourgeoisie and industrialists resent it), Cap Fuel Prices (a standing measure, `cwp_stance_ec_price_controls`, with its own price modifier `cwp_ec_price_controls_cost` renewed monthly from the JE pulse; no riots possible while it holds). Both stances end only with the crisis (`cwp_ec_conclude`), in default (price controls) or by the player, never on the fuel price. Events skip their own timed conservation and price-controls modifiers while the stance holds. The programme and the declaration complete the buttons.
- **Events** `cwp_ec.2`-`.5` from the monthly pulse. A hard-line choice adds "Anger at the Pumps" (legitimacy -3 for a year), which feeds the riots condition through legitimacy rather than through a bar. `.1` opens; `.20`, `.21` and `.22` close.
- Event options guard any `je:` access with `has_journal_entry` (an AI can resolve an event after the JE concluded).

- **Display (playtest 2026-11-18):** every treasury effect sits inside a `custom_tooltip` that states the share of GDP (`cwp_ec_cost_2pct_tt` and friends), and the script values are rounded; Fuel Price Controls carries a visible effect (legitimacy +3); `goods_input_refined_fuel_mult` has loc; JE status and condition text cut to one short line each.

## Power plants: where they can be built (Dec 2026, audit rule P1-7)

Every power building is placeable by rule, never by a per-state list of its own:

- **Combustion and nuclear plants** (`bg_combustion_power`, `bg_nuclear_power`): `always_possible = yes`. Any state can hold one once its owner has the building's technology (`mass_electrification`, `civil_nuclear_power`). Fuel comes through the market, so a country without coal, gas or uranium pays the market price or runs short. Nuclear has no uranium-access gate on purpose: the uranium mines only grow when uranium is dear, so a gate on supply would never open.
- **Hydro, solar and wind** (`bg_renewable_power`): `capped_by_resources = yes`, placed where the state region lists the resource.
- **Nuclear needs a civil program** (Dec 2026): the plant's `possible` also requires the owner's `cwp_civnuc_established_var`, set by `je_cwp_civil_nuclear_programme` ([civil-nuclear.md](civil-nuclear.md)). The mission's nuclear step therefore goes through that JE first.
- **Who builds:** government and private investors both, for every power plant; the economic system law decides. No power plant is government-only.
- A new power building group must set one of the two rules itself, because the shared parent `bg_power` is empty and gives it neither.

This is what makes the mission's nuclear step reachable: before it, no nuclear plant could be placed at all. A nuclear level costs `construction_cost_monument` (2,500) against 800 for a combustion or hydro level, so one reactor level is about the same outlay as the three hydro levels the mission accepts instead. The reactor ladder and its numbers are in [tech.md](tech.md), "Civil nuclear power".

`cwp_ec_conclude` also clears `cwp_ec_diversify_var` (2026-12-21), so a later crisis offers the programme again.
