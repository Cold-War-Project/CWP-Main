# Great Lakes and the St. Lawrence Seaway (`cwp_seaway_`, `tools/great_lakes`)

The five Great Lakes are sea. The canals between them stand in 1946; the way to the Atlantic opens when the Seaway is built. The idea, the working prototype, the province ids and the engine facts below are Matti's (tested in game on 1.15.3, 5 December 2026). Built 31 December 2026. Launched the same day: steps 1, 3 and 5 to 7 below pass on `2c09aff8d` (fleets stay on the coasts while the lakes are closed, sail from New York to Chicago once the Seaway stands, and the route survives a reload). Step 4 passes on `fecf11b41`: a port in Illinois is refused before the Seaway, and with its port afterwards Illinois keeps 100% world market access. In step 2 trees stood in the Soo and Detroit canals; they are taken out since, not yet launched. Step 8 ran on `fecf11b41` (no crash, no fleet stuck, as fast as without the lakes: 61 and 60 minutes to 1965), but ended just before the Seaway opened, so how AI navies use the open lakes is not known.

## In play

- **1946:** ships sail between the lakes, and the seven lake states without a coast (Minnesota, Wisconsin, Illinois, Indiana, Michigan, Ohio, Pennsylvania) can have naval fortifications and shipyards at once, and ports once the Seaway is built (below). `building_welland_strait`, `building_st_marys_strait` (Soo Locks) and `building_detroit_river` stand. Nothing larger than a canal boat passes the St. Lawrence rapids, so the lakes are closed to the ocean.
- **The rapids at Massena:** either `building_wiley_dondero_strait` (New York) or `building_iroquois_strait` (Ontario), both from the technology `tunnel_boring` (era 3, the 1950s). Once one of the two stands, the other cannot be started.
- **Montreal:** `building_south_shore_strait`, shown as "St. Lawrence Seaway", in Quebec. It needs one of the two above. It holds `strait = canal_st_lawrence`: when it is finished, the engine opens the way to the Atlantic.
- **Only the USA builds:** New York has its canal and 10 infrastructure, and ships still stop at Montreal until Canada builds.
- **Only Canada builds:** it can do both parts alone, for twice the construction (7,000 instead of 3,500). Canada threatened this in 1951.
- **Ports wait for the Seaway** (`possible` of `building_port`, `cwp_seaway_open`; agent's default). Illinois's world market access fell from 100% to 83% in the launch of 31 December when it got a port with the lakes closed. The likely reason, from the game's texts and defines: a port on a sea of its own can become a second world market hub of the market, states trade through the nearest hub, and if that one is closed they fall back on a farther one and lose access with the distance, down to a quarter (`WORLD_MARKET_HUB_FALLBACK_DISTANCE`, `WORLD_MARKET_HUB_FALLBACK_MIN_ACCESS_FACTOR`). That would also hit neighbors without a port, and lower access cuts trade capacity and trade advantage by the same share. A market area has at most four hubs, so a closed lake port might also take the place of a working one. Ports built after the Seaway stay, so closing the strait again (a war between the USA and Canada) should bring the loss back. Not confirmed: the tooltip of world market access names the cause.
- **AI:** each owner is meant to build its part as soon as it may (`ai_value` 50000, as for Suez). The AI built New York's canal and then Quebec's in the observer run below. An AI Ontario leaves the rapids to New York until it has `containerization`, or is at war or on poor terms with New York's owner (`cwp_seaway_goes_alone`). No date appears anywhere.
- **Pace of the AI** (observer run 1946 to 1965 on `fecf11b41`, ended 1 January 1965): the USA had `tunnel_boring` in 1957 (in 1961 in the run without the lakes), queued its canal one to two years later, and each canal took nearly three years at about 35 construction a week, one after the other, so the lakes would have opened in early 1965; the real ones opened in 1959. Two changes since, untested: the owner of the New York bank is somewhat keener on `tunnel_boring` while the rapids are unpassed (`cwp_ai_tech_seaway`, 1.2, no more because the engine rolls each weight with a factor of up to 2), and each of the three Seaway canals costs 3,500 instead of 5,000 (`cwp_construction_cost_seaway`). Estimate at the run's pace: the lakes open about six years after the USA has the technology (queue, 1.9 years for each canal, a pause between them), so in 1963 with the technology of that run and in the late 1950s only if it comes by about 1953. How much earlier the preference brings it has not been measured; if the next runs still open late, look at the wait before queuing.
- Both rapids canals can be under construction at once; only a finished one refuses the other.
- Ontario's port stays on Hudson Bay and New York's on the Atlantic: a state has one port.
- **Side effects of the new coast** (scripts that ask for a coast): Pennsylvania's fishing wharves become usable; the seven states allow the special economic zone decree, commercial spaceports and treaty ports, count for coastal storms, and are no longer preferred for missile fields. The AI wants a naval fortification level for a port, one for a shipyard and two for a strait.
- Six small canals: 1,000 jobs and 10 infrastructure each, `pm_canal_minor`.

`building_beauharnois_strait` is gone: its locks are part of the Quebec building.

## Files

| File | What |
|---|---|
| `map_data/default.map`, `province_terrains.txt`, `adjacencies.csv`, `state_regions/99_seas.txt`, `05_north_america.txt` | Lakes are `sea_starts` and `ocean`; five crossings; five sea states (3160 to 3164); port and `naval_exit_id` for the seven states |
| `common/travel_network/naval_network.txt`, `gfx/map/spline_network/spline_network.splnet`, `gfx/map/map_object_data/generated_map_object_locators_port.txt` | Same-name overwrites of vanilla 1.15.3: vanilla unchanged, ours added at the end |
| `common/strait_definitions/cwp_great_lakes_straits.txt`, `common/strategic_regions/cwp_great_lakes_strategic_regions.txt` | Straits, one water region for each lake |
| `common/buildings/10_canals.txt`, `common/scripted_triggers/cwp_seaway_triggers.txt`, `common/history/buildings/05_north_america.txt` | Buildings, conditions, the three canals of 1946 |
| `gfx/models/buildings/canals/cwp_canal_{st_lawrence,welland,st_marys,detroit_river}.*`, `gfx/map/map_object_data/cwp_canal_locators.txt` | Models that follow the ground |
| `gfx/map/map_object_data/oak_generator_*.bin`, `pine_dense_generator_*.bin` | Same-name overwrites of vanilla 1.15.3, without the trees in the canals |

The route points, sailing lanes and port places are Matti's own, from the sandbox files that were seen working in game (`tools/great_lakes/network.json`). Without the two canal lanes below, the script's `spline_network.splnet` is byte-identical to the sandbox's, and `naval_network.txt` differs only in its header. The sea states, terrain, `default.map`, crossings, ports and exits are the same as well. What differs, on purpose:

- **The Soo Locks model stands on the American side**, since Michigan owns the building; Matti's stood in Ontario. The eastern end crosses two pixels of Ontario, which cannot be avoided.
- **Two lanes follow their canal**, Superior to Huron and Huron to Erie, so that ships sail through the model and not beside it (`THROUGH` in `build_map.py`). In the sandbox one point stood where the canal's points now stand.
- **The models are ours**, on Matti's routes: the same measures and shaders, but a smoother line along the St. Lawrence and stone from our port sheet instead of Kiel's. Matti's were seen in game, ours were not; if ours look wrong, theirs are in the project's files. The Detroit River channel has no locks, as in life.

All map files come from `tools/great_lakes/build_map.py`, the models from `build_models.py` (numpy and Pillow, no Blender). **After a game update** run `build_trees.py --vanilla DIR` with its tree files, and `build_map.py --vanilla DIR` with the new version's three files; it stops if the route file has changed its layout, or if a lake point no longer lies on water in the mod's `provinces.png` (bring that file up to date first).

## Engine facts (Matti, in game)

- A sea state has exactly one province.
- The game makes no route points for a lake turned into sea. Fleets need both `naval_network.txt` and strips in `spline_network.splnet`; without either, "No naval route exists".
- A point in `naval_network.txt` lies on pixel row `3616 - 1 - y`; every other map file uses `3616 - y`.
- `adjacencies.csv` must not end with a newline: the game reads the empty line and logs `map.cpp:260 Failed to read province string!` (launch of 31 December 2026).
- `adjacencies.csv` names every strait `canal_x`; a natural one is `strait_x` in `strait_definitions`.
- Seven lines `travel_network_definition.cpp:1171 ... port province that is not coastal land - discarding it` (one for each new port) are expected, and the ports work all the same. A possible cause: vanilla gives none of its 371 port provinces a `harbor` point in `naval_network.txt`, and Matti's version, which we follow because it was seen working, gives the seven new ones both that and a spline anchor. `build_map.py --no-port-points` leaves them out: try it once the first launch works.
- The new ports have no road anchor (`state_id * 100 + 3`) in the spline file, so no road may be drawn to them.
- `nodes.dat` and the height map need no change.
- Trees: every vanilla tree has a fixed place in `gfx/map/map_object_data/*_generator_*.bin` (ten float32 a tree: x, y, z, turn, size). Vanilla's oak, pine, bush and cypress files hold no tree in the channel of the Panama, Suez and Kiel canals, though 103 stand around Kiel. `clear_collision_mesh_area = yes` with a `Collision` shape in the model does **not** clear trees (launch of 1 January 2027, build `fecf11b41`: the Soo Locks and the Detroit River kept theirs). We keep both because Suez and Panama have them. `build_trees.py` therefore takes the 53 trees in or right beside our canals out of same-name copies of 21 files (23 MB). These `.bin` files are generated by that script; the rule against touching binary map files (`CLAUDE.md`, rule 9) still holds for hand edits and for `map_data`.

## Not tested by Matti

Matti's checks were made at the start of 1946: a Canadian fleet sent to Lake Huron, a US fleet through Mackinac to Chicago, ports and naval fortifications in Michigan and Wisconsin. AI fleets, long runs, speed and saves were not tested. Matti's lakes were open to the ocean from the start, and Matti too expects an unbuilt canal to close the way, as at Suez, but has not tried it. Ours shows that a closed lake traps no fleet. If the closed lakes cause trouble all the same, the way back is one entry: put `building_south_shore_strait` in `common/history/buildings/05_north_america.txt` (Quebec) and the lakes are open in 1946, as Matti tested them.

New sea states change the map, so a campaign must be started anew.

## Launch steps

1. **error.log at load.** Expected: at most the seven lines above. New lines naming a lake state, `canal_*`, `cwp_canal_*`, `naval_network` or `spline` are faults.
2. **Map, 1946.1.1, as the USA.** Hover each lake (name shown), zoom to the St. Lawrence, Niagara and Sault Ste. Marie. The St. Lawrence model must be absent; Welland, the Soo Locks (on the American side) and the Detroit River channel must lie on the ground, without trees in the channel or on the walls, and the dashed lanes must run through the last two (at Welland up to 2 and along the St. Lawrence up to 6 map units beside the model, as in Matti's sandbox). Screenshot each.
3. **Fleets before the Seaway.** Every US and Canadian fleet stands in the ocean and can be sent to the North Sea. Order one to Lake Michigan: no route. Canadian and US headquarters have not moved to a lake.
4. **Ports.** Before the Seaway a port in Illinois is refused, and the reason names the Seaway in Quebec; a naval fortification in Michigan and a shipyard in Wisconsin can be ordered. After step 5 the port can be built: hover Illinois's world market access before and after, and note the hub it names and the reason for any loss.
5. **Seaway.** The three buildings are in the Development tab, with readable requirements. With `tunnel_boring`, order both rapids canals and note what happens to the second when the first is finished; then, in a fresh try, order the Wiley-Dondero Canal; when it is finished the Iroquois Canal is refused and Quebec's Seaway is allowed (switch to Canada). When that is finished the model shows, without trees along its northward stretch just past Lake Ontario, where most of vanilla's 30 stood, and a fleet sails from New York to Chicago.
6. **Canada alone.** New game or reload: finish the Iroquois Canal first; New York's is refused, Quebec's allowed.
7. **Save and reload** after step 5: the route is still open.
8. **Observer, 1946 to 1970.** Year in which the USA has `tunnel_boring`; year of each building and its builder; US and Canadian navy size and where fleets are based, also after the lakes open, against the same build without this branch; naval fortifications in Michigan, Ontario and Quebec and ports and shipyards on the lakes before the Seaway; seconds per year against the same build.
