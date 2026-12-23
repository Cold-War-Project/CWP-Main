# 3D models

New Cold War models for the map and the 3D views, made with Blender and the scripts in `tools/3d` (started 2026-12-23, at Jack's request). This replaces the older rule that agents do not make geometry.

## Making a model

| Step | How |
|---|---|
| Build | One Python script per model in `tools/3d`, run with `blender --background --factory-startup --python tools/3d/<model>.py`. It writes the `.mesh`, `.dds` and `.asset` files, so any change to a model is a change to its script. Tested with Blender 5.3 |
| Export | `pdxblender.export_mesh` (static meshes with levels of detail and locators; no skeletons or animation yet) |
| Textures | `dds.save`: DXT1 diffuse, DXT5 normal and properties. The channel layout is at the top of `dds.py`, read from vanilla's `pdxmesh.shader` |
| Look | `tools/3d/preview.py` renders the exported files from four sides. A see-through part means a wrong winding |
| Check | `python tools/3d/pdxdata.py roundtrip <folder>`; then a game launch: error.log, and a screenshot of the model |

We wrote the exporter ourselves, so no add-on is needed. `pdxdata.py` reads and re-writes 919 vanilla `.mesh` and `.anim` files (1.15.3, `infrastructure`, `military` and `buildings`) byte for byte.

Conventions measured on vanilla meshes: y is up, vehicles face -z, `cross(b - a, c - a)` of a triangle points outwards, the v of a uv counts from the top of the picture, and a tangent's fourth value is the sign of `dot(cross(normal, tangent), dP/dv)`. Every shape name in the `.mesh` must be repeated in the `.asset` file's `meshsettings`.

## Buildings

`tools/3d/kit.py` holds what the building scripts share: `Sheet` paints a trim-sheet texture made of strips that tile sideways, `Part` builds walls, blocks, cylinders and beams mapped to those strips, and `publish` writes the mesh and its `.asset`. `airport.py` is a complete example.

- One grid cell is 1 x 1. Houses fill one cell; factories, offices and centrepieces reach about 0.95 either way.
- `PDX_MESH_SNAP_VERTICES_TO_TERRAIN` puts every vertex at the terrain height below it plus its own height. So walls start at z -0.12, no ground is modelled beyond paving, and `Part.finish` lifts everything by 0.018, above the ground decals, and cuts low flat faces along a 0.25 grid. Without that cut, hills poke through a large flat face and paving sinks into it.
- The diffuse, normal and property textures are shared by all models of one script, and vanilla ground decals are used by file name.
- Night light is the blue channel of the normal map. `EMISSIVE_NIGHT_RANDOM` is on, as in vanilla.
- `gfx/map/city_data/city_types` says which mesh a building or a house class uses; `city_centerpiece` holds the city centres and the port composition. The post-war centre needs `prefabricated_buildings`, the glass tower replaces vanilla's skyscraper centre.
- `gfx/map/building_config/cwp_buildings.txt` gives each mesh its grid size, scaffolding and chimney smoke. `tools/3d/building_config.py` writes it; run it after adding a building.
- Port pieces do not use the terrain define, like vanilla's quays, because the sea bed would pull them down. `ports.txt` is a same-name overwrite: container berths replace cargo docks once the owner has `containerization`.
- `cwp_flats_tower_01` is finished but not used yet: it needs a city type for later decades, and nobody has checked whether the game picks a new city type during a campaign.

## Ships and vehicles

`ships.py` and `vehicles.py` model in map units, front at -y, with the waterline or the wheels on z = 0. The files in `spline_network/route_graphics` choose them by tags; an entity needs all of its tags. Containerization switches freighters to container ships and adds articulated lorries. High-speed trains run where `pm_high_speed_rail` or `pm_maglev_trains` is active, as complete sets.

## Rules

- Paradox's meshes and textures, changed or not, never go in the repo. Reuse them by entity name.
- An outside model or texture needs a licence that allows changes and redistribution (CC0, CC BY, CC BY-SA), confirmed on the model's own page. Record it in the table below in the same commit. No NC, ND, "editorial" or "personal use" licences, and nothing ripped from another game.
- No real airline, company or maker's marks.

## Sources

| Files | Source | Author | Licence |
|---|---|---|---|
| `gfx/models/infrastructure/planes/cwp_airliner_*` | Original, `tools/3d/airliner_prop.py` and `airliner_jet.py` | Cold War Project | the mod's own |
| `gfx/models/infrastructure/ships/cwp_ship_*`, `gfx/models/infrastructure/vehicles/` | Original, `tools/3d/ships.py`, `vehicles.py` | Cold War Project | the mod's own |
| `gfx/models/buildings/cwp_housing/`, `cwp_airport/`, `cwp_industry/`, `cwp_offices/`, `cwp_port/` | Original, `tools/3d/flats.py`, `houses.py`, `airport.py`, `factories.py`, `offices.py`, `docks.py` | Cold War Project | the mod's own |

The airliners replace `commercial_plane_white`: a propeller one, joined and mostly replaced by a jet once the country has `jetliners`, in three liveries each. That mesh named `PolyPackPlanes.png` as its texture, which points to a third-party model pack, and the repo recorded no source or licence for it. It also had no levels of detail.

## What to replace next

Houses, factories, city centres, ports, the airport, merchant ships, cars, lorries, diesel and electric engines and coaches were done first (2026-12-23). Their wheels do not turn, because the exporter has no skeletons yet. Freight wagons, steam engines with one old coach, tractors and horse carts are still vanilla's. The rest is ranked by how often a player sees it. The order is a judgement from the files, not from play. None of these needs a `replace_paths` change.

| # | Seen as | Now | Replace with | Where to swap | Work |
|---|---|---|---|---|---|
| 8 | Front infantry | First World War soldiers | Soldiers with M1, AKM, M16 | `front_entities`, `army_dioramas` | Skeleton, hard |
| 9 | Warships, on the map and in the ship designer | Dreadnoughts, early destroyers and submarines | Postwar classes, missiles | `fleet_entities/cwp_*_entities.txt` | Modular, hard; submarine is easiest |
| 10 | Aircraft on carrier decks | Blériot XI | Carrier jets | aviation file in `fleet_entities` | Static, quick |
| 11 | Artillery, camps, generals | First World War | Towed howitzer, tents | `front_entities`, `army_dioramas` | Skeleton |

Leads from reading the files, not confirmed in game:

- `combat_unit_group_armor` and `_marines` seem to be attached in no diorama, so tanks may never appear, and aviation seems to show nothing.
- Nuclear, combustion, solar, wind and hydro power plants have no `city_type`, so their mesh lines may do nothing.
- Planes only fly between regions that hold a building with `enable_air_connection = yes`. No mod building had it, so the old plane probably never appeared; `building_airport` has it since 2026-12-23. The planes need `military_aviation` in both countries, and airports need `civilian_airlines`.
- The airliners still use a zeppelin's engine sound (`event:/SFX/Vehicles/zeppelin_2`): vanilla has no looping aeroplane sound for a route.
