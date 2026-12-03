# State traits

Rebuilt for 1946-2046 on Victoria 3 1.15.3 (branch `feat/state-traits-coldwar`, Jack, 2 Dec 2026). Jack's brief: audit every trait against its states, make nearly every state distinctive (good or bad), and use 1.15.3's tech-gated trait modifiers where they make a trait interesting.

## Layout

- `tools/state_traits/spec.json` is the source of truth: every trait (name, icon, file, modifier, `tech_modifiers`, optional `disabling_technologies`) and the full trait list of every land state.
- Technologies are named in one place: the `gates` table at the top of `spec.json` maps each gate a trait uses to the tech that unlocks it. A tech-tree change that renames or merges techs edits only that table (Jack 2 Dec 2026: the tech, mining and trait branches must fit together).
- `python3 tools/state_traits/gen.py tools/state_traits/spec.json` writes `common/state_traits/*.txt`, the `traits = { }` line of each state in `map_data/state_regions/`, and the loc (`localization/english/cwp/map/cwp_state_traits_l_english.yml` for new keys, `replace/map/` for renamed vanilla keys). Edit the spec, not the generated files.
- `python3 tools/state_traits/validate.py` checks that every modifier type is defined (building throughput types are not automatic: `cwp_state_trait_modifier_types.txt` adds the five the traits needed) and names a building, group or good the mod has (vanilla modifier types for missing groups, such as `bg_whaling`, load without error and do nothing), every tech and icon exists, every used trait is defined and has loc.
- Every vanilla trait file is a same-name overwrite, so `zz_vanilla_state_traits.txt` holds no `REPLACE:` entries.

## Rules

- Each trait is a named real feature (range, basin, deposit, river, farm belt, coast, fault, climate). Resource traits go only on states whose map data has that resource.
- One gate tech per kind of trait: `tunnel_boring` gives mountains half their malus back; remote basins open with `long_distance_pipelines`; shelf oil `offshore_extraction`, deep water `semi_submersible_platforms`/`geosteering_precision_recovery`; shale oil and gas `shale_gas_fracturing`; solar deserts `photovoltaic_farms` and wind steppes `composite_glassmaking` (the techs that unlock the solar and wind farms, tech tree 2046); oil sands and extra-heavy oil `full_conversion_refining`; strip-mined coal, lignite and ore `bucket_wheel_excavators`; deep ore `deep_subterranean_mining`; uranium districts `civil_nuclear_power`; great ports `containerization`; tourism `jetliners`, `package_vacation`, `wide_body_jetliners`; Green Revolution belts `intensive_fertilizer`; forests `industrial_kraft_pulping` or `specialized_forestry_machinery`; storm belts `satellite_communication`.
- Offshore traits target `building_oil_rig`: no state has a `building_oil_platform` resource.
- Malaria (+0.1 mortality, halved by `medical_science`, gone with `chemical_synthesis`, i.e. DDT) and severe malaria (+0.15, cut to +0.05 by `chemical_synthesis`, gone with `advanced_chemical_synthesis`) sit on the 1946 endemic zone (`disabling_technologies`, as vanilla). Watch tropical population growth in econ runs.
- One `technology_modifier` block per trait: vanilla never uses two, so it is untested whether the engine honours more than one.
- A named harbor replaces the generic Natural Harbors on the same state. Hazard traits go only on states the matching harvest-condition trigger (`is_vulnerable_to_*`) includes; the tsunami condition is switched off in the game, so no trait uses it.
- The Philippines journal entry awards Port of Iloilo and Port of Davao, so those two start unassigned.
- Magnitudes: throughput 0.1/0.15/0.2 (0.25 cap), construction and infrastructure -0.1 to -0.2, disaster impact +0.25 (+0.5 for the great faults); at most 4 traits per state and 1-3 modifiers per block.
- Keys referenced by script (rivers in `on_river`, harbors, malaria, Amazon and Ishikari stages, `good_soils`) are kept; renames change only the display name.

## Open

- `tools/state_traits/review_fixes_1.py` records the fixes from the first independent review; the review's other notes: hard-rock open pits share the `bucket_wheel_excavators` gate, a few hazard traits (Central American, Pindus, Baikal, Kopet Dag earthquakes; steppe droughts on some Siberian states) carry a modifier their state's trigger excludes, and stacked oil traits reach +0.5 throughput in Texas.

- About 25 state/trait pairs are partly inert (one modifier of several does nothing) because the map lacks the resource (no hydro cap on the Yenisei, Angara, Zambezi and Songhua states; no wind cap on the Mongolian steppe; no uranium in the Free State). Needs a map pass.
- New rivers are not in the `on_river` scripted trigger.
- Åland is the only land state with no trait.
