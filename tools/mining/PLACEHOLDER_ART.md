# Mining rework: placeholder art

Art the mining rework needs but does not have yet. Each entry works in game today with the placeholder named here; replace the file in place (same path, same name) and nothing else has to change.

## Goods icons (`gfx/interface/icons/goods_icons/`)

| File | Placeholder copied from | Wanted |
|---|---|---|
| `ferroalloys.dds` | `lead.dds` | Ferroalloys: ingots or lumps of ferronickel, ferrochrome, ferromanganese |
| `lithium.dds` | `rare_earth_elements.dds` | Lithium: spodumene concentrate or lithium carbonate powder |

The text icons `@ferroalloys!` and `@lithium!` (`gui/cwp_goods_texticons.gui`) read the same files.

## Building icons (`gfx/interface/icons/building_icons/`)

| File | Placeholder copied from | Wanted |
|---|---|---|
| `ferroalloy_mine.dds` | `copper_mine.dds` | Ferroalloy mine (nickel/chromite open pit or shaft) |
| `lithium_mine.dds` | `rare_earth_elements_mine.dds` | Lithium mine: brine evaporation ponds or a spodumene pit |

## Technology icons (`common/technology/technologies/cwp_mining_technologies.txt`)

All 11 techs use `invention_placeholder.dds`, like most of the tree. Unused icons already in `gfx/interface/icons/invention_icons/` that could fit, if the tech-tree owner has not claimed them:

| Tech | Possible existing icon |
|---|---|
| `ore_beneficiation` | `pre_war_resource_extraction.dds` |
| `airborne_geophysics` | none suitable |
| `solvent_extraction_electrowinning` | `liquid_liquid_extraction.dds` |
| `longwall_mining` | `heavy_equipment.dds` |
| `three_dimensional_seismic` | `natural_gas_extraction.dds` |
| `ultra_class_haul_trucks` | `multi_purpose_vehicles.dds` |
| `autonomous_haulage_systems` | `fully_autonomous_cars.dds` |
| `pad_drilling` | `shale_gas_extraction.dds` |
| `high_pressure_acid_leaching` | none suitable |
| `battery_electric_mining_equipment` | `electric_cars.dds` |
| `direct_lithium_extraction` | `lithium_iron_batteries.dds` |

## Production method icons

New PMs reuse existing PM icons (no new files): the ferroalloy mine uses the copper mine's; the lithium rungs use `picks_and_shovels`, `pumps`, `heavy_equipment_extraction` and `condensing_engine_pump` from `production_method_icons/resources/`. Dedicated icons for brine ponds and direct lithium extraction would help.
