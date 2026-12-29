# Great dams and who pays for them (`cwp_dam_`)

A developing independent country (outside the 30 richest per head, not a great power) that owns a dam site, has `bucket_wheel_excavators` and is at peace gets `je_cwp_great_dam`. It asks a camp leader for money or pays itself, the dam is ordered as a government project, and the entry ends when it stands. Once per country.

## Files
`common/scripted_triggers/cwp_dam_triggers.txt` (site and downstream lists), `scripted_effects/cwp_dam_effects.txt`, `journal_entries/cwp_great_dam.txt`, `scripted_buttons/cwp_dam_buttons.txt`, `on_actions/cwp_dam_on_actions.txt`, `events/cwp_dam_events.txt`, `buildings/`, `production_methods/`, `production_method_groups/`, `modifier_type_definitions/`, `static_modifiers/` (all `cwp_dam_*`), `localization/english/cwp/dam/`.

## Sites (state region: downstream)
Upper Egypt: Middle and Lower Egypt. Parana: Bajo Paraguay, Corrientes, Santa Fe, Buenos Aires. Gold Coast: none. Diyarbakir: Aleppo, Deir ez-Zor, Baghdad, Basra. Deir ez-Zor: Deir ez-Zor, Baghdad, Basra. Zambezi (Kariba): Zambezia. Zambezia (Cahora Bassa): none. Western Hubei: Eastern Hubei, Nanjing, Jiangsu. Pashtunistan (Tarbela): Punjab, Sindh. Tajikistan (Nurek): Uzbekia, Khiva, Turkmenia. A downstream holder needs at least 20 arable land, so a sliver (Kuwait's part of Basra) does not protest. A new site is one line in `cwp_dam_site_state` and one in `cwp_dam_is_downstream`.

## Flow
- `cwp_dam.1` finance choice; `.2` patron finances or declines (a refusal returns `.1` without that patron). One request is open at a time (`cwp_dam_asking`, 150 days).
- Financed: the patron pays 5% of the builder's weekly revenue (`cwp_cost_m`, read in the builder) for 60 months, the builder receives it, the dam's state gets +25% construction. Patron: prestige, influence, relations +20, bloc leverage. On completion the builder owes an obligation.
- A patron of several dams carries one `cwp_dam_patron_cost`, the sum of the running grants (`cwp_dam_recompute_cost`, at each start and end and monthly).
- Monthly: a lost site is re-picked. An order with no dam (queued, building or finished) is cleared 180 days after it was given at the earliest (`cwp_dam_grace`): aid and levy end, that backer cannot be asked again and `.1` asks again. A second failed order closes the entry quietly (ledger `abandoned`). A region where another owner has a finished dam is not picked, and `.1` and `.2` do not open for it. If that dam is finished while a question is open, the order is cleared at the next monthly pulse. With no open site left and no dam of its own, the entry closes quietly (ledger `lost`). This relies on a queued building already existing with no levels (note in `08_monuments.txt`), not tested for this building.
- Monthly: relations with the patron below `poor`, or joining the other camp, sends `.3` to the patron (at most every 2 years); war withdraws at once (only while the 60-month grant runs). Withdrawal sends `.4`: other patron, alone, levy, abandon.
- `.5` to each independent owner of a downstream state; a protest sends `.6` (treaty: relations up, -15% construction for 5 years, -5% farm throughput for good).
- Button "Rush the Work": +50% construction for 5 years; after 25 years a yearly roll can destroy the dam (`.7`). Vanilla `is_vulnerable_to_floods` excludes six sites (Gold Coast, Zambezi, Diyarbakir, Deir ez-Zor, Pashtunistan, Tajikistan): they roll a flat 2%. The other four roll 1%, 15% during a flood. A review estimated a vulnerable state is in flood about 10% of the time, which averages about 2.4% a year, close to the flat 2% (unmeasured).
- `.8` completion. Ledger `great_dam`: `own`, `west`, `east`, `abandoned`, `lost` (targets in `outcome-targets.tsv`, unmeasured).

## Building
`building_cwp_great_dam`: `bg_monuments`, in the Development build tab (`lens = development`; no tab shows the monuments' own lens), one level per state region, not expandable, `construction_cost_monument` (2500). 200 electricity from 890 of inputs, 2,500 jobs, +15% farm throughput in the state, +5 prestige. At base prices it nets 5,110 a week; hydroelectric plants (800 construction, 140 electricity, net 2,660) bought for the same construction net about 8,300. So the dam is worse as a power investment and is paid for by the farm bonus and prestige. Output is kept low because electricity is `local = yes`: it cannot leave the state market, and 200 units may still push the price down in a poor farming state.

Unproven: `bg_government` is `is_government_funded`, so the treasury pays wages and inputs, but it is not shown that electricity sales from such a building reach the treasury. A launch must read the finished dam's building window (balance, who is paid) and the state's electricity price.

## Defaults chosen
No nationalisation option after withdrawal (there is no script effect for it; the Latin American expropriation decision stays separate), so a levy instead. The Euphrates and Zambezi each have two sites. Taking over a finished dam by conquest during the entry completes it. The entry times out after 20 years.

## Test in game
1. Error log at load (building, PM, modifier type).
2. As Egypt or Brazil, research Bucket Wheel Excavators: entry and `event cwp_dam.1`; take each option; check the queued construction (leave it queued for two months: the order must stand), then cancel it (aid ends, `.1` returns); read the finished building window (icon, balance, who pays wages, sales to the treasury) and the state electricity price.
3. Money tooltips in `cwp_dam.1`/`.2`, modifiers on both sides; set relations low and wait a month for `.3`, then `.4`.
4. `cwp_dam.5`/`.6` with a neighbour downstream; rush button; `.7` can only be forced on a rushed, finished dam.
5. Screenshot the entry panel and events for overflow.

## Not built
Map models for the dam, its own art, any effect on the downstream state's farms without a treaty, more than one dam per country.
