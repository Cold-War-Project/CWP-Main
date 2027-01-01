# 3D models

New Cold War models for the map and the 3D views, made with Blender and the scripts in `tools/3d` (started 2026-12-23, at Jack's request). This replaces the older rule that agents do not make geometry.

## Making a model

| Step | How |
|---|---|
| Build | One script per family in `tools/3d` (`warships.py`, `docks.py`, ...) paints the shared texture and writes the `.mesh`, `.dds` and `.asset` files. The shape of each model is a file of its own, `tools/3d/models/<model>.py`, with `build(sheet, level)`. Run `blender --background --factory-startup --python tools/3d/<family>.py -- [OUT_DIR] [mesh names]`; mesh names limit the run. Tested with Blender 5.3 |
| Share | Railings, boats, radars, cranes, trees and the like are in `fittings.py`, `light_fittings.py`, `carrier_fittings.py` (warships), `cargo_fittings.py` (merchant ships) and `town_fittings.py` (offices). Models also import pieces from each other, so rebuild the whole family after changing one |
| Export | `pdxblender.export_mesh` (static meshes with levels of detail and locators; no skeletons or animation yet) |
| Textures | `dds.save`: DXT1 diffuse, DXT5 normal and properties. The channel layout is at the top of `dds.py`, read from vanilla's `pdxmesh.shader` |
| Look | `tools/3d/look.py -- FOLDER NAME OUT.png [LEVEL] [views]` renders one exported model close up, with a warship's mounts in place; `preview.py` renders a folder from four sides. Both show the backs of faces, which the game does not draw: add `backs` as the last argument to see them in magenta |
| Check for holes | `tools/3d/holes.py -- FOLDER` lists models whose faces are seen from behind (inside out, or an open shell), with the places. Run it after every change; under 1 % spread thinly over rails and wires is normal, many hits in one place are not |
| Check | `python tools/3d/pdxdata.py roundtrip <folder>`; then a game launch: error.log, and a screenshot of the model |

We wrote the exporter ourselves, so no add-on is needed. `pdxdata.py` reads and re-writes 919 vanilla `.mesh` and `.anim` files (1.15.3, `infrastructure`, `military` and `buildings`) byte for byte.

Conventions measured on vanilla meshes: y is up, vehicles face -z, `cross(b - a, c - a)` of a triangle points outwards, the v of a uv counts from the top of the picture, and a tangent's fourth value is the sign of `dot(cross(normal, tangent), dP/dv)`. Every shape name in the `.mesh` must be repeated in the `.asset` file's `meshsettings`.

### Triangle budgets

Every model was rebuilt in more detail on 2026-12-23, within these limits for levels of detail 0, 1 and 2. Level 1 is what a player usually sees on the map.

| Models | Triangles |
|---|---|
| Carriers, battleship, battlecruiser | 9000 / 3000 / 710 |
| Cruisers, arsenal, landing and replenishment ship | 7000 / 2400 / 600 |
| Destroyers, frigates, merchant ships | 5500 / 1900 / 500 to 600 |
| Corvettes; submarines | 3500 / 1200 / 350; 2500 / 900 / 300 |
| Gun and missile mounts | 350, turrets 700 (one level) |
| Ports, airport; factories, offices, city centres | 5000 / 1800 / 600; 4500 / 1600 / 500 |
| Flats, houses, old-town blocks, city homes by region | 1600 / 600 / 200 |
| Village houses; manors | 900 / 320 / 90; 4000 / 1400 / 400 |
| Harbour fronts, large and small; treaty port | 4500 / 1600 / 500, 2200 / 800 / 260 |
| Lighthouses, buoy, coastal battery | limits in `MODELS` of `waterfront.py` |
| Front-line objects; tanks; guns; aircraft | limits in `field.py`; 3800 / 1400 / 400; 3500 / 1300 / 380; 2800 / 1000 / 300 |
| Map table objects | about 3500, one level as in vanilla |
| Farms, mines, wells, logging camp | 2800 / 900 / 250, because they stand by the hundred |
| Barracks, naval base, trade centre, company offices, construction yard, mine town | 4500 / 1600 / 500 |
| Freight wagons; bridges | 2200 / 900 / 300; 1800 / 700 / 250 (largest 2500 / 900 / 300) |
| Locomotives and airliners; coaches, lorries; cars | 3000 / 1200 / 450; 2200 / 900 / 300; 1500 / 500 / 200 |

## Buildings

`tools/3d/kit.py` holds what the building scripts share: `Sheet` paints a trim-sheet texture made of strips that tile sideways, `Part` builds walls, blocks, cylinders and beams mapped to those strips, and `publish` writes the mesh and its `.asset`. `airport.py` is a complete example.

- One grid cell is 1 x 1. Houses fill one cell; factories, offices and centrepieces reach about 0.95 either way.
- `PDX_MESH_SNAP_VERTICES_TO_TERRAIN` puts every vertex at the terrain height below it plus its own height. So walls start at z -0.12 (farm buildings at their lowest level at -0.03), no ground is modelled beyond paving, and `Part.finish` lifts everything by 0.018, above the ground decals, and cuts low flat faces along a 0.25 grid. Without that cut, hills poke through a large flat face and paving sinks into it.
- The diffuse, normal and property textures are shared by all models of one script, and vanilla ground decals are used by file name.
- Night light is the blue channel of the normal map. `EMISSIVE_NIGHT_RANDOM` is on, as in vanilla. `Sheet.save` halves what the painters set (`NIGHT`): before that, windows glowed about twice as strongly as vanilla's, whose lit windows average about 50 of 255 (Forge screenshots, 2026-12-29).
- `gfx/map/city_data/city_types` says which mesh a building or a house class uses; `city_centerpiece` holds the city centres and the port composition. The post-war centre needs `prefabricated_buildings`, the glass tower replaces vanilla's skyscraper centre.
- `gfx/map/building_config/cwp_buildings.txt` gives each mesh its grid size, scaffolding and chimney smoke. `tools/3d/building_config.py` writes it; run it after adding a building. Sizes 3 and 4 are for a reach above 1 and 1.6.
- `rural.py` (farms, ranch, plantation, market village, logging camp), `extraction.py` (mines, oil, gas) and `civic.py` (barracks, naval base, trade centre, company offices, construction yard) stand on vanilla's farm, forest, mining and city ground decals, by file name. Footprints wider than two cells set `kit.GROUND_CELL`, which cuts the decal so that it follows hills.
- Every culture uses the same mines, wells and civic buildings. Grain farms are `cwp_farm_grain_01` in the default and Wild West lists and `cwp_farm_grain_02` (flat roofs, canal, paddies) in the others, both mixed with the collective farm; rice is always `grain_02`. A building only shows in the list whose `city_type` matches its own in `common/buildings`: naval administration is a `city` building, so its line in the port lists does nothing, and before 2026-12-29 ferroalloy and lithium mines, oil platforms, vineyards and most American mines had no line at all. `farms.txt`, `mines.txt` and `wood.txt` in `city_centerpiece` overwrite vanilla's files of the same name.
- Port pieces do not use the terrain define, like vanilla's quays, because the sea bed would pull them down. `ports.txt` is a same-name overwrite: container berths replace cargo docks once the owner has `containerization`.
- `cwp_town_block_01` and `_02` are old-town blocks with shops, used in `city_types` in place of vanilla's bright turquoise town houses.
- `villages.py` builds village houses, manors and city homes by region and wealth (`poor`, `mid`, `rich`); every region's `city_types` list has its own. The five power plants had no `city_type` before 2026-12-31 and never showed; they are `city` now.
- `waterfront.py` builds the harbour fronts, which join the piers of `docks.py` in `ports.txt` (the Asian quay is raised to its locators at 0.07), and the lighthouses, buoy and coastal battery. These last stand alone on the map, so they must not carry `HUB_BUILDING`; `.asset` files of vanilla's name keep the entities and point at our meshes. A lighthouse's beam needs a `loc_light` locator; ours stands still, because vanilla's turned on a skeleton.
- Front and battle soldiers and generals are chosen by `has_culture_graphics` in `gfx/map/front_entities`. The match is exact, so every `graphics` value in `common/cultures` must be named there, or its countries have no infantry on the map. `french`, `balkan`, `brazilian`, `decentralised_americas` and `polynesian` have no figures of their own and stand beside `european`; until 2026-12-31 they were left out.
- Camps, barricades and battle grounds follow the ground vertex by vertex (`PDX_MESH_SNAP_VERTICES_TO_TERRAIN`, as vanilla's camp does), so a lorry in them leans with a steep slope and grows longer along it (4% at a slope of 0.3, 12% at 0.5; half of all land is under 0.03, 1% over 0.5). At the mod's closest zoom, height 14, near things look about twice as large as things at the back of a diorama. The lorry is 3.8 long and the jeep 2.0 to a soldier of 1.07: true to scale.
- The canals of the Great Lakes (`canal_lakes.py`, [great-lakes.md](great-lakes.md)) are 11 to 150 map units long and follow uneven ground. Budgets are in `LIMIT` there; only one of each stands on the map.
- The Kiel model is drawn by `building_kiel_canal` (`common/buildings/10_canals.txt`), which stands from 1946; before 2026-12-31 the mod had no such building, so the model never showed.
- `construction.py` builds the scaffolds, tower crane and site yard. `gfx/models/zzz_clones/construction_entities.asset` is a same-name overwrite of vanilla's: only the attached pieces differ. Our pieces snap to the terrain; the canal sites keep vanilla's timber.
- `cwp_flats_tower_01` is finished but not used yet: it needs a city type for later decades, and nobody has checked whether the game picks a new city type during a campaign.

## Ships and vehicles

`ships.py` and `vehicles.py` model in map units, front at -y, with the waterline or the wheels on z = 0. The files in `spline_network/route_graphics` choose them by tags; an entity needs all of its tags. Containerization switches freighters to container ships and adds articulated lorries. Vanilla's cars are as long as two of our houses, so road vehicles carry a `scale` in their entity: 0.4 for cars, 0.45 for lorries. `road_vehicles.py` builds the tractors, the army lorry and the farm cart. The cart carries vanilla's walking pair of horses as an attached entity, so horses and cart are one piece of a route. `cwp_road_vehicles_large.asset` repeats lorry and cart at the size of the marching soldiers, for deploying armies. Marching soldiers keep vanilla's size, so that a mobilised army stays visible. The joint between two rail vehicles depends on `entity_length` in `cwp_railroad_vehicles.txt`: half of each length on either side. Trains keep the gauge of vanilla's rails. High-speed trains run where `pm_high_speed_rail` or `pm_maglev_trains` is active, as complete sets.

How many show: `levels_per_mesh` in `common/buildings` sets how many levels it takes for one more model at the state's farm, mine or forest site. Ours is 15 for farms, plantations, mines, wells and logging camps (vanilla 50): with our level counts 50 gave one model per building type in nearly every state. At 15 the change is small in 1946 (about a tenth more models, most states have fewer than 15 levels of a type) and grows with the economy; a hub with 26 models is what the busiest would reach if levels triple. On the 1991 save (30 Dec 2026) the densest farms and mines neither crowd nor overlap, with no visible frame rate cost. Trains have a world-wide cap for each route type (`max_count`, vanilla 30) and a share of the track pieces (`routes_to_caravans_ratio`, vanilla 0.2); ours are 80 (goods 60) and 0.6. `min_caravan_distance` is 22 (vanilla 15), longer than our longest train, about 20.

Fields and yards have to be darker than they look right in Blender: the game's own fields measure about (75, 75, 38) on screen. `TONE` in `rural.py` darkens them.

`rolling_stock.py` builds the freight wagons, the steam engine and the army train. One steam engine stands for vanilla's five. The goods train (box, tank and container wagons) is the mod's own route: it runs from states with a port, food, textile, motor or oil industry, tank wagons need oil in the state and container wagons need containerization. The army train appears twice, in `military_route_graphics` and as `military_mobilization_railroad` in `route_graphics`; change both. Vanilla's steam particle holds the lamp glow and the smoke together, so the engine's chimney is built at that distance from its lamp.

`bridges.py` replaces vanilla's nine bridges. The `.asset` files in `gfx/models/infrastructure/bridges` overwrite vanilla's files of the same name and keep its mesh and entity names, but point at `cwp_bridge_*` meshes. The game builds the mesh names from `DIRTROAD_BRIDGES`, `RAILROAD_1_BRIDGES` and `BRIDGE_SIZES` in vanilla's `common/defines/00_graphics.txt`, so a define could add more sets; how the game picks between sets is not known. One road set serves the whole world from 1946, which is why it has no lamps and no modern types. Length and deck height match vanilla's to 0.01, because trains and lorries follow that height. No terrain-snap define: a bridge must not bend.

## Warships

`warships.py` builds 26 hulls and seven mounts (three armoured turrets, gun, twin gun, twin-arm missile launcher, vertical launch cell) into `gfx/models/military/cwp_navy`. `gfx/map/fleet_entities/cwp_*_entities.txt` ties them to 27 ship types. Battleship, battlecruiser and gun cruiser first kept vanilla's modular ships, but on the map those read as ships of the 1890s: wooden decks, casemates and single turrets on the cruisers (first screenshots, 2026-12-23).

- Length and width follow the vanilla ship whose foam, damage and sinking effects the type uses, because those effects have fixed sizes.
- One hull per type: it does not change with the armour or engine modification. Each `attach` still needs one `modification` per level of its slot. Landing, troop and replenishment ships have no weapon slot, so their gun hangs on the armour slot.
- Mounts sit on locators in the hull's mesh. A fourth value on a locator turns it: 180 faces aft, "up" points a launch cell at the sky. The mount's own locator `gun` is where the shot leaves.
- Every hull's `.asset` needs a `loc_figurehead` locator, or a flagship logs "has no attach point" each time it is drawn. Ours is tiny and inside the hull, which hides the ornament.
- The ensign is a shape of its own with vanilla's flag shader (`standard_flag_basic`, `COA_TEXTURE`), so it shows the country's flag. That shader reads a second uv set (0 to 1 across the cloth, starting at the staff); without it the game cannot build the material. `pdxblender.py` writes it for every shape with a flag shader.
- A launch cell's locator sits on the middle of a hatch drawn on the deck, minus 0.026 in y, so the mount covers the drawing.
- Left out on purpose: torn plating on damaged hulls (vanilla's `DYNAMIC_SHIP_SHADER` needs a second uv set and its own hull mesh; smoke and fire still show) and signal flags, which would not fit the new masts. Funnel smoke is only on the three gun ships (`SMOKE` in the script).

## Front lines and map table

- `field.py` builds what stands at a front: barricades, base camp, field hospital, first aid post, ammunition dump. `army.py` builds armour, guns, aircraft and the helicopter, one model per unit type, with idle, advance, defend and defeat states that fire vanilla's gun particles. `field.py` also builds the six battle grounds (`cwp_battle_*`), attached in `military_diorama_battle.txt`; soldiers, tanks and guns there all stand at height 0, because the ground is flat with banks in front of them.
- `gfx/map/front_entities/cwp_*` ties an entity to unit types and a group; `gfx/map/army_dioramas` has the places and says which `combat_unit_group` and which group of entities fill each. Until 2026-12-31 the armour group was attached nowhere and aviation had places but no entities, so neither showed. Armour now uses the old cavalry places, spread out because a tank is 3 units long; aircraft and helicopters have places in the air.
- `desk_*.py` build the objects on the map table. Vanilla draws them with `FLATLIGHT`: no sun, gloss or relief, so light and shadow are baked into the diffuse with Cycles, lamp at the upper left. `look.py` does not show them as the game does.
- A texture is found by its bare file name wherever it lies, as vanilla does with `nonormal.dds`; a mesh needs its path from the `.asset`. Places at a front were checked for overlap with the real meshes on 2026-12-31; check again after moving or enlarging one. No `ignore_terrain` on aircraft: with it the height is probably absolute.

## Rules

- A Paradox mesh or texture may go in the repo when we have changed it, as is usual in modding (Jack, 2026-12-31); list it in the table below as "based on vanilla's" with the file's name. Selected unchanged ones may too when that serves a purpose; otherwise reuse them by entity or file name. Never wholesale copying (`.claude/rules/gui-gfx.md`, "What may go in the repo").
- An outside model or texture needs a licence that allows changes and redistribution (CC0, CC BY, CC BY-SA), confirmed on the model's own page. Record it in the table below in the same commit. No NC, ND, "editorial" or "personal use" licences, and nothing ripped from another game.
- Real airline, company and maker's marks are allowed (Jack, 2026-12-31). Take one down if its owner complains.

## Sources

| Files | Source | Author | Licence |
|---|---|---|---|
| `gfx/models/infrastructure/planes/cwp_airliner_*` | Original, `tools/3d/airliner_prop.py` and `airliner_jet.py` | Cold War Project | the mod's own |
| `gfx/models/infrastructure/ships/cwp_ship_*`, `gfx/models/infrastructure/vehicles/` | Original, `tools/3d/ships.py`, `vehicles.py`, `road_vehicles.py` | Cold War Project | the mod's own |
| `gfx/models/military/cwp_navy/` | Original, `tools/3d/warships.py` | Cold War Project | the mod's own |
| `gfx/models/buildings/cwp_housing/`, `cwp_airport/`, `cwp_industry/`, `cwp_offices/`, `cwp_port/` | Original, `tools/3d/flats.py`, `houses.py`, `airport.py`, `factories.py`, `offices.py`, `docks.py` | Cold War Project | the mod's own |
| `gfx/models/buildings/cwp_rural/`, `cwp_extraction/`, `cwp_civic/` | Original, `tools/3d/rural.py`, `extraction.py`, `civic.py` | Cold War Project | the mod's own |
| `gfx/models/buildings/cwp_village/`, `gfx/models/military/cwp_field/`, `cwp_army/`, `gfx/models/papermap/cwp_desk/`, `gfx/models/buildings/cwp_construction/` | Original, `tools/3d/villages.py`, `waterfront.py` (in `cwp_port/`), `field.py`, `army.py`, `desk_*.py`, `construction.py` | Cold War Project | the mod's own |
| `gfx/models/buildings/canals/` | Based on vanilla's canal files of the same names: bed, water, collision and flag shapes are vanilla's, unmoved, because they fit the terrain; locks, buildings, cranes and ships are ours (`tools/3d/canal_*.py`, which read the installed game) | Paradox; changes by Cold War Project | modding use of the base game's files |
| `gfx/models/buildings/canals/cwp_canal_{st_lawrence,st_lawrence_works,welland,st_marys,detroit_river}.*` | Original, `tools/3d/canal_lakes.py` on the routes of `tools/great_lakes/routes.py`; banks use vanilla's `canal_kiel` and `suezcanal_01` textures by file name | Cold War Project, routes by Matti | the mod's own |
| `gfx/models/military/cwp_infantry/` | Based on vanilla's European infantryman, tier 3 (head, hands, build, skeleton, weights), changed by `tools/3d/soldiers.py`; helmet, kit, clothes and rifles are ours | Paradox; changes by Cold War Project | modding use of the base game's files |
| `gfx/models/infrastructure/rolling_stock/`, `gfx/models/infrastructure/bridges/` | Original, `tools/3d/rolling_stock.py`, `bridges.py` | Cold War Project | the mod's own |

The airliners replace `commercial_plane_white`: a propeller one, joined and mostly replaced by a jet once the country has `jetliners`, in three liveries each. That mesh named `PolyPackPlanes.png` as its texture, which points to a third-party model pack, and the repo recorded no source or licence for it. It also had no levels of detail.

## What to replace next

Houses, factories, city centres, ports, the airport, merchant ships, cars, lorries, diesel and electric engines, coaches and warships were done first (2026-12-23). Their wheels do not turn, because the exporter has no skeletons yet. Farms, mines, wells, logging camps, barracks, naval bases, trade centres, company offices, construction yards, freight wagons, steam and army trains and bridges followed on 2026-12-29. Tractors, army lorry and horse cart, then village and city homes, power plants, harbour fronts, lighthouses, front-line objects and the map table followed on 2026-12-31. The rest is ranked by how often a player sees it. The order is a judgement from the files, not from play. None of these needs a `replace_paths` change.

| # | Seen as | Now | Replace with | Where to swap | Work |
|---|---|---|---|---|---|
| 8 | Front infantry | First World War soldiers | Soldiers with M1, AKM, M16 | `front_entities`, `army_dioramas` | Skeleton, hard |
| 11 | Generals at the front, machine gunners, flamethrowers | First World War | Figures of the 1950s | `front_entities`, `army_dioramas` | Skeleton |

Leads from reading the files, not confirmed in game:

- `combat_unit_group_marines` seems to be attached in no diorama, so marines may never appear.
- Planes only fly between regions that hold a building with `enable_air_connection = yes`. No mod building had it, so the old plane probably never appeared; `building_airport` has it since 2026-12-23. The planes need `military_aviation` in both countries, and airports need `civilian_airlines`.
- The airliners still use a zeppelin's engine sound (`event:/SFX/Vehicles/zeppelin_2`): vanilla has no looping aeroplane sound for a route.

To look at a farm, mine or forest site, aim the camera at its marker in `gfx/map/map_object_data/generated_map_object_locators_*.txt` (`id` is the state's id), not at the middle of the province named in `state_regions`. About one marker in eight lies in another province of its state, and the models stand at the marker. The Ruhr's mines looked missing twice for this reason: the marker is at (4268, 2793), the middle of its province at (4261, 2782), and zoom 12 shows about 19 map units across.
