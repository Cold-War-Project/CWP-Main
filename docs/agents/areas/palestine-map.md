# Area notes: the Palestine state split

Branch `feat/mena-palestine-split` (local), stacked on `local/history-palestine-religions` (685ec3fe2, the history thread's 1946 religion fix). Built 3 December 2026 for the Palestine partition question; Jack chose two states, Israel plus the West Bank (option b), and owner-dependent state names. Not yet run in game; the staging startup check is the first launch.

## Why

Vanilla Palestine was one state region of 8 provinces, so any release or secession took the whole of it: a "Jewish state" with an Arab majority, or an Arab state holding 650,000 Jews. Release and secession work on whole state regions (a split state owned province by province cannot be released in part), and homelands are per state region, so the partition needs its own state region. Nothing in this branch scripts a partition: it only gives the game's own systems (secession, release, war, the partition tracker that reads them) a map that can express one.

## The split

Province placement from `map_data/provinces.png` geometry and vanilla's hub names (city Jerusalem xC9CBC0, port Jaffa x605060, mine Hebron xE05060, farm Gaza x60D060, wood Acre x365E8F); the Dead Sea is the lake east of xC9CBC0/xE05060, and xE0D060 is the only province on the Red Sea. A render of the area is in the thread's scratchpad; no in-game look yet.

| State | Key, id | Provinces | Homelands | 1946 pops |
|---|---|---|---|---|
| Galilee, the coast, Gaza, the Negev | `STATE_COASTAL_PLAIN`, **406** | x365E8F x605060 x60D060 x0EC997 x136A0C xE0D060 | arab, ashkenazi, sephardic | 1.25M, Jews about 43% |
| Jerusalem, Samaria, the Hebron hills | `STATE_PALESTINE`, **2011** | xC9CBC0 xE05060 | arab | 0.59M, Jews about 19% (Jerusalem) |

- **The ids are swapped on purpose.** Vanilla's binary `gfx/map/spline_network/spline_network.splnet` keys hub nodes by state id x 100 (nodes 40600-40604, the port anchor at 40603). Vanilla 406's port anchor (x605060), farm (x60D060) and wood (x365E8F) nodes lie in the coastal state, so it keeps id 406; the landlocked hills get the new id 2011, which has no spline nodes (its city and mine nodes, 40600 and 40602, now sit in id 406's numbering but in the hills' provinces). The splnet cannot be edited by script. Watch error.log for `travel_network_definition`, spline and `hq.cpp` lines on the first launch.
- Hub locators: same-name overwrites of `gfx/map/map_object_data/generated_map_object_locators_{city,farm,mine,wood}.txt` move or add the entries for ids 406 and 2011 (the port file is unchanged: 406 keeps vanilla's port point at Jaffa).
- Strategic region: same-name overwrite of `common/strategic_regions/west_south_asia_strategic_regions.txt` adds `STATE_COASTAL_PLAIN` to `region_near_east`. Geographic region: same-name overwrite of `common/geographic_regions/06_old_strategic_regions.txt` adds it to `geographic_region_arabic_old` (vanilla's arid-farmland and weather triggers). Re-diff all of these after a game update.
- Economy: arable land, caps and resources divided (totals unchanged; hydro mostly on the coast state, where the Jordan-Yarmouk site at Naharayim is); traits: Dead Sea, Holy Land and Negev on the coast state, Dead Sea and Holy Land on the hills. Building levels unchanged, re-homed by 1946 location (Haifa's refinery, port and industry on the coast; the government and hotels in Jerusalem). Pop totals by culture and religion unchanged (Dec 1946 Survey of Palestine).
- References: ISR releasable and capital = `STATE_COASTAL_PLAIN`; PAL keeps `STATE_PALESTINE`; LEV/ARA formables and the Arab-federation dynamic names list both; vanilla's Jewish-release homeland effect (mod copy of `00_victoria_on_actions_effects.txt`) points at the coast.
- Rule exception: `docs/agents/rebuild-crash-fix.md` R7/R8 (no new state keys, no id/province/hub changes, no strategic-region files) were written for porting dev's map; this split is Jack's decision and is recorded in `.claude/rules/map.md`.

## Owner-dependent names

`common/scripted_effects/cwp_palestine_state_names.txt`, chained from `on_state_owner_change`, `on_state_created`, `on_become_subject` and `on_become_independent` (same mechanism as vanilla's `00_dynamic_state_names_*.txt`; keyed on the owner's primary culture, no tags; respects the `no_dynamic_naming` rule):

| State | Owner | Name |
|---|---|---|
| `STATE_COASTAL_PLAIN` | independent, Arab primary culture | Coastal Palestine |
| | any other (the Mandate, Israel, others) | Galilee, Coast and Negev |
| `STATE_PALESTINE` | ashkenazi or sephardic primary culture (key `STATE_PALESTINE_jewish`) | Judea and Samaria |
| | independent Arab owner governing from elsewhere | West Bank |
| | any other (the Mandate, a Palestinian state) | Palestine |

## Follow-ups (other owners)

- Tool inputs still describe the single state and would undo the split if regenerated: `tools/mining/cwp2_resources.csv`, `tools/arable/regions.json`, `tools/start_history/s2.tsv` and `specs/PAL.tsv` (`tools/state_traits/spec.json` is updated).
- ISR's releasable has `ai_will_do = { always = no }`: an AI government never releases Israel; partition then comes only from secession or war.
- About 110,000 Jews in Jerusalem sit outside the Jewish (ashkenazi and sephardic) homeland (the hills state is Arab homeland only), a design choice.
