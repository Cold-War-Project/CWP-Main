# Great dams and who pays for them (`cwp_dam_`)

A developing independent country (outside the 30 richest per head, not a great power) that owns a dam site, has `bucket_wheel_excavators` and is at peace gets `je_cwp_great_dam`. It asks a camp leader for money or pays itself, the dam is ordered as a government project, and the entry ends when it stands. Once per country.

## Files
`common/scripted_triggers/cwp_dam_triggers.txt` (site and downstream lists), `scripted_effects/cwp_dam_effects.txt`, `journal_entries/cwp_great_dam.txt`, `scripted_buttons/cwp_dam_buttons.txt`, `on_actions/cwp_dam_on_actions.txt`, `events/cwp_dam_events.txt`, `buildings/`, `production_methods/`, `production_method_groups/`, `modifier_type_definitions/`, `static_modifiers/` (all `cwp_dam_*`), `localization/english/cwp/dam/`.

## Sites (state region: downstream)
Upper Egypt: Middle and Lower Egypt. Parana: Bajo Paraguay, Corrientes, Santa Fe, Buenos Aires. Gold Coast: none. Diyarbakir: Aleppo, Deir ez-Zor, Baghdad, Basra. Deir ez-Zor: Deir ez-Zor, Baghdad, Basra. Zambezi (Kariba): Zambezia. Zambezia (Cahora Bassa): none. Western Hubei: Eastern Hubei, Nanjing, Jiangsu. Pashtunistan (Tarbela): Punjab, Sindh. Tajikistan (Nurek): Uzbekia, Turkmenia. A new site is one line in `cwp_dam_site_state` and one in `cwp_dam_is_downstream`.

## Flow
- `cwp_dam.1` finance choice; `.2` patron finances or declines (a refusal returns `.1` without that patron).
- Financed: the patron pays 5% of the builder's weekly revenue (`cwp_cost_m`, read in the builder) for 60 months, the builder receives it, the dam's state gets +25% construction. Patron: prestige, influence, relations +20, bloc leverage. On completion the builder owes an obligation.
- Monthly: relations with the patron below `poor`, or joining the other camp, sends `.3` to the patron (at most every 2 years); war withdraws at once. Withdrawal sends `.4`: other patron, alone, levy, abandon.
- `.5` to each independent owner of a downstream state; a protest sends `.6` (treaty: relations up, -15% construction for 5 years, -5% farm throughput for good).
- Button "Rush the Work": +50% construction for 5 years; after 25 years a yearly roll (1%, 15% during a flood harvest condition) can destroy the dam (`.7`).
- `.8` completion. Ledger `great_dam`: `own`, `west`, `east`, `abandoned`, `lost` (targets in `outcome-targets.tsv`, unmeasured).

## Building
`building_cwp_great_dam`: `bg_monuments`, one level per state region, not expandable, `construction_cost_monument` (2500). 400 electricity from 1,800 of inputs, 5,000 jobs, +10% farm throughput in the state, +5 prestige. Against hydroelectric plants (800 construction, 140 electricity, net 2,660 a week at base prices): the dam nets 10,200 where the same construction buys about 8,300, so about 1.2 times, before the extras.

## Defaults chosen
No nationalisation option after withdrawal (there is no script effect for it; the Latin American expropriation decision stays separate), so a levy instead. The Euphrates and Zambezi each have two sites. Taking over a finished dam by conquest during the entry completes it. The entry times out after 20 years.

## Test in game
1. Error log at load (building, PM, modifier type).
2. As Egypt or Brazil, research Bucket Wheel Excavators: entry and `event cwp_dam.1`; take each option; check the queued construction and the building window (icon, numbers, output sold, who pays wages in a government building).
3. Money tooltips in `cwp_dam.1`/`.2`, modifiers on both sides; set relations low and wait a month for `.3`, then `.4`.
4. `cwp_dam.5`/`.6` with a neighbour downstream; rush button; `.7` can only be forced on a rushed, finished dam.
5. Screenshot the entry panel and events for overflow.

## Not built
Map models for the dam, its own art, any effect on the downstream state's farms without a treaty, more than one dam per country.
