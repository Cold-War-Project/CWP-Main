# 3D models

New Cold War models for the map and the 3D views, made with Blender and the scripts in `tools/3d` (started 2026-12-23, at Jack's request). This replaces the older rule that agents do not make geometry.

## Making a model

| Step | How |
|---|---|
| Build | One Python script per model in `tools/3d`, run with `blender --background --factory-startup --python tools/3d/<model>.py`. It writes the `.mesh`, `.dds` and `.asset` files, so any change to a model is a change to its script. Tested with Blender 5.3 |
| Export | `pdxblender.export_mesh` (static meshes with levels of detail; no skeletons, locators or animation yet) |
| Textures | `dds.save`: DXT1 diffuse, DXT5 normal and properties. The channel layout is at the top of `dds.py`, read from vanilla's `pdxmesh.shader` |
| Look | `tools/3d/preview.py` renders the exported files from four sides. A see-through part means a wrong winding |
| Check | `python tools/3d/pdxdata.py roundtrip <folder>`; then a game launch: error.log, and a screenshot of the model |

We wrote the exporter ourselves, so no add-on is needed. `pdxdata.py` reads and re-writes 919 vanilla `.mesh` and `.anim` files (1.15.3, `infrastructure`, `military` and `buildings`) byte for byte.

Conventions measured on vanilla meshes: y is up, vehicles face -z, `cross(b - a, c - a)` of a triangle points outwards, the v of a uv counts from the top of the picture, and a tangent's fourth value is the sign of `dot(cross(normal, tangent), dP/dv)`. Every shape name in the `.mesh` must be repeated in the `.asset` file's `meshsettings`.

## Rules

- Paradox's meshes and textures, changed or not, never go in the repo. Reuse them by entity name.
- An outside model or texture needs a licence that allows changes and redistribution (CC0, CC BY, CC BY-SA), confirmed on the model's own page. Record it in the table below in the same commit. No NC, ND, "editorial" or "personal use" licences, and nothing ripped from another game.
- No real airline, company or maker's marks.

## Sources

| Files | Source | Author | Licence |
|---|---|---|---|
| `gfx/models/infrastructure/planes/cwp_airliner_*` | Original, `tools/3d/airliner_prop.py` and `airliner_jet.py` | Cold War Project | the mod's own |

The airliners replace `commercial_plane_white`: a propeller one until the country has `jetliners`, a jet after that, in three liveries each. That mesh named `PolyPackPlanes.png` as its texture, which points to a third-party model pack, and the repo recorded no source or licence for it. It also had no levels of detail.

## What to replace next

Ranked by how often a player sees it. The order is a judgement from the files, not from play. None of these needs a `replace_paths` change.

| # | Seen as | Now | Replace with | Where to swap | Work |
|---|---|---|---|---|---|
| 1 | Houses in every hub | 19th-century houses | Prefab panel block, suburban house | `gfx/map/city_data/city_types` `*_building_meshes` | Static, many regions |
| 2 | Factories of about a dozen industries | `generic_manufactory_01_mesh` | 1950s steel-frame plant with a sawtooth roof | building lines in `city_types` | Static |
| 3 | City centres, government, finance | Victorian centrepieces | Curtain-wall offices | `city_centerpiece`, `city_types` | Static |
| 4 | Port docks and shipyards | Sail-era docks | Gantry cranes, container berth | overwrite of vanilla `ports.txt` | Static |
| 5 | Road traffic | `european_car_01`, `flatbed_truck_01`, horses | 1950s car, truck, articulated lorry | `route_graphics/cwp_road_vehicles.txt` | Turning wheels need a skeleton |
| 6 | Trains | Steam locomotives and early diesel and electric | EMD F7, TEM2, Shinkansen series 0 types, modern wagons | `route_graphics/cwp_railroad_vehicles.txt` | Skeleton |
| 7 | Trade ships | `steam_transport_ship_01_entity` | Liberty ship, then tanker and container ship | `route_graphics/cwp_naval_vehicles.txt` | Static hull is possible |
| 8 | Front infantry | First World War soldiers | Soldiers with M1, AKM, M16 | `front_entities`, `army_dioramas` | Skeleton, hard |
| 9 | Warships, on the map and in the ship designer | Dreadnoughts, early destroyers and submarines | Postwar classes, missiles | `fleet_entities/cwp_*_entities.txt` | Modular, hard; submarine is easiest |
| 10 | Aircraft on carrier decks | Blériot XI | Carrier jets | aviation file in `fleet_entities` | Static, quick |
| 11 | Artillery, camps, generals | First World War | Towed howitzer, tents | `front_entities`, `army_dioramas` | Skeleton |

Leads from reading the files, not confirmed in game:

- `combat_unit_group_armor` and `_marines` seem to be attached in no diorama, so tanks may never appear, and aviation seems to show nothing.
- `building_airport` has `city_type = city` but no mesh in any city type. Nuclear, combustion, solar, wind and hydro power plants have no `city_type`, so their mesh lines may do nothing.
- Planes only fly between regions that hold a building with `enable_air_connection = yes`. No mod building had it, so the old plane probably never appeared; `building_airport` has it since 2026-12-23. The planes need `military_aviation` in both countries, and airports need `civilian_airlines`.
- The airliners still use a zeppelin's engine sound (`event:/SFX/Vehicles/zeppelin_2`): vanilla has no looping aeroplane sound for a route.
