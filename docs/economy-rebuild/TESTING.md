# Test launches: what to look for and what to send back

This file turns the open "Launches needed" items of [`PROGRESS.md`](PROGRESS.md) into one test session for the person at the keyboard. Each step says what to do, what a pass looks like, and what to send back. PROGRESS.md keeps the background of each test (the V numbers); the agent writes your results into it.

Open: **Launch 17** (phase 7a, fertilizer and farms), **18** (7b, water and irrigation) and **19** (7c to 7g: land, food policy, farm organization, climate, megaprojects), plus the unfinished parts of two older checks (items 6 and 7). Nothing from phase 7 has been run in the game yet. All of it fits in one game, run from January 1946 to early 1948, in the order below.

## What to send back

Every step is marked with the evidence it needs:

| Mark | Send | Why |
|---|---|---|
| **[LOG]** | The log files (see "Log files") | Exact numbers and error lines that a screenshot can't carry |
| **[SHOT]** | A screenshot of the panel, tooltip or event named | Layout: text cut off, overlaps, wrong icons, or raw code such as `[State.Make...]` or `{p[10]}` instead of numbers and words |
| **[TELL]** | One line: pass, fail, or what you saw | Quick visual checks that need no proof |

A fail is as useful as a pass. When something fails, add a screenshot if you can and the in-game date; you don't need to work out why.

**BLOCKING** marks a test whose failure means part of a system does nothing and needs a fallback before more is built on it. If time is short, do those first.

## Before the session

1. **Commit:** the latest commit on branch `full-economy-rebuild` (the steps below need the debug events added with this version of the file).
2. **Debug mode:** start the game with `-debug_mode` in the launch options (Steam: Properties > Launch Options). The console (`` ` `` key) needs it.
3. **A new 1946 game**, not an old save.
4. **Console commands used:**
   - `event cwp_agri_debug.N`: a test event. Events .1, .2 and .3 write lines about every country to `debug.log`; .4, .6 and .7 change fixed regions; .5 acts on the country you play.
   - `tag XXX`: play another country. USSR `RUS`, India `HND` (not `IND`, which is Indore), Egypt `EGY`, USA `USA`, Mexico `MEX`.
   - Changing a law at once: first type `help change_law`. If it exists, use `fastenact` and then `change_law law_peasant_proprietorship`. If it doesn't, try `effect = { activate_law = law_type:law_peasant_proprietorship }`. Tell which command worked; neither has been tried in this game version.

## Log files

Folder: `Documents/Paradox Interactive/Victoria 3/logs/`.

- **`error.log` and `error.1.log` to `error.5.log`: send all of them at the end.** The game moves `error.log` into `error.1.log` at about 512 KB and keeps five old copies. If `error.5.log` exists, the start was so noisy that the earliest lines may be lost: say so.
- **`debug.log`** (and `debug.1.log` to `debug.5.log` if they exist): send them too; the test events write lines starting with `CWP_AGRI`.
- Copy the files before starting the game again: a new launch overwrites them. Copying while the game runs is fine.

The agent compares `error.log` with the last clean launches (phase 6, Launches 15 and 16). You don't need to read it yourself.

## Rerun after the 2026-11-26 fixes

The first session reached Egypt. Fixes since: the 1946 Irrigated methods now load (V21 fallback), the error.log lines from that launch are cured, and the Land Projects row hides when it has no buttons. On a new game, from the latest commit:

1. Read `error.log` after the game has loaded: none of these lines may remain: `relations:scope`, `lens_toolbar_icons/cwp_agri_mega`, `start_harvest_condition_with_params`, any `Variable 'cwp_agri_... is used but is never set`, `08_monuments.txt` [LOG]
2. Step 2 again from "A California wheat farm" to "Market panel", and step 5 (Egypt) [SHOT] of the California farm's methods, the Middle Egypt cotton plantation, and the water price
3. An Indian state with no land project available (Malwa): no "Land Projects" line on its Overview tab [TELL]
4. Kansas: put one wheat farm on Irrigated (no works there, so water runs short) and leave another on Rain-fed; after a month compare the grain output per level of the two. If the short-of-water Irrigated farm still makes more, the missing gate matters [SHOT] of both farms' grain tooltips
5. Then steps 3 (Mexico's law change, not yet done), 4 (the rice and millet farms only) and 6 to 10

## The session, in order

### Step 1. Lobby

| Do | Pass looks like | Send |
|---|---|---|
| Open Game Rules (V35) | A rule "Extreme Megaprojects", set to Allowed | [SHOT] |

Start a 1946 game as the **USA**.

### Step 2. 1 to 2 January 1946, as the USA

| Do | Pass looks like | Send |
|---|---|---|
| Unpause to 2 January, then `event cwp_agri_debug.2` (V33) | `CWP_AGRI_ORG` lines in debug.log (checked from the log) | [LOG] |
| `event cwp_agri_debug.4` (V4, **BLOCKING**). Raises the drought chance about 300 times in Rajputana, Gujarat and Malwa (India) and Kordofan and Darfur (Sudan). The result is read in step 7 | – | – |
| A Kansas wheat farm (7a) | Improved Varieties buys Fertilizer 3; the groups are Cultivation / Water / Dryland Mechanization / Farm Organization / Secondary Building / Transportation; Farm Organization on Agribusiness (7e) | [SHOT] of the farm's production methods |
| Build menu in a state with chemical plants (7a) | Fertilizer Plant listed; its Haber-Bosch method greyed out (needs Intensive Fertilizer). An existing Fertilizer Plant, if any, on Coke-Oven By-Product Ammonia | [TELL] |
| A California wheat farm (7b) | On Irrigated | [TELL] |
| A Kansas wheat farm's Water group (V21, changed 2026-11-26) | Irrigated is no longer greyed out. Switch one farm to it, unpause a week: water shows a shortage icon (Kansas has no works). Switch it back | [TELL] |
| A wheat farm's Secondary Building group (7b) | Double Cropping greyed out (needs Irrigated and Intensive Fertilizer); Sugar Beet and Dairy Farming greyed out on Traditional Varieties; the orchards' tooltip shows -30% grain | [TELL] |
| A hydroelectric dam (7b) | A Reservoir Use group: Power Only, Multipurpose Reservoir | [TELL] |
| Build menu, Irrigation Works (7b) | Shows a cap in states that have one | [TELL] |
| Market panel (7a) | Chemicals use the dye icon | [TELL] |
| Now `event cwp_agri_debug.5`: the USA gets Intensive Fertilizer and the megaproject technologies | – | – |
| ~~V22~~ | Done 2026-11-26: High-Yielding Varieties falls back to Traditional Varieties | – |
| ~~V23~~ | Done 2026-11-26: added (+70%) | – |

### Step 3. Mexico (`tag MEX`)

| Do | Pass looks like | Send |
|---|---|---|
| A Mexican farm (7e) | Farm Organization on Tenant Farms; if it is mechanized, its mechanization PM is a small-farm version, named "... (Small Farms)" | [TELL] |
| Change the law to Peasant Proprietorship (see "Before the session"), unpause a day | Farms switch to Smallholdings; the country gets the "Land Redistribution" modifier | [TELL] which command you used |

### Step 4. India (`tag HND`)

| Do | Pass looks like | Send |
|---|---|---|
| A rice farm in Orissa and a millet farm in Central Provinces (7a; Bengal has neither) | Paddy Mechanization; Sorghum and Millet Mechanization | [TELL] |
| Laws panel (7d) | An "Agricultural Policy" law group | [TELL] |
| An Indian state's Overview tab (7d) | A "Food Security" item | [SHOT] of its tooltip |
| Build menu (7d) | Strategic Grain Reserve | [TELL] |

### Step 5. Egypt (`tag EGY`)

| Do | Pass looks like | Send |
|---|---|---|
| Middle Egypt, a cotton plantation (7b) | A Water group on Irrigated, buying water with no shortage icon | [SHOT] of the plantation panel |
| Middle Egypt's Irrigation Works (7b) | Gravity Canal Irrigation and Drainage Channels | [SHOT] of the works panel |
| Middle Egypt's market, water line (7b) | Price near 15, with an icon | [SHOT] |
| Laws: under Worker Protections or Regulatory Bodies (if Egypt has neither, skip) | The works' No Drainage method greyed out | [TELL] |

### Step 6. The USSR (`tag RUS`), still early 1946

| Do | Pass looks like | Send |
|---|---|---|
| A Soviet wheat farm (7e) | Farm Organization on Collective Farms; note its mechanization method | [TELL] |
| Akmolinsk, Overview tab (7c) | A "Land and Soil" item and a row of land project buttons | [SHOT] of the item's tooltip and the buttons |
| Hover "Plow the Steppe" (7c) | Cost now, weekly upkeep and duration, all as numbers and words (no `{p[10]}` or other raw code) | [SHOT] of the tooltip |
| Press it | Treasury falls; Budget > Government Expenses shows "Land Projects" | [TELL] |
| A Sahel state, e.g. Niger (7c, V26) | State traits include "Worn Soils" | [TELL] |
| Change the law to Peasant Proprietorship, unpause a day (V32) | Farms switch to Smallholdings; mechanized farms keep their machinery step in its "(Small Farms)" version, not Manual Harvesting; the country gets "Farm Decollectivization" | [SHOT] of one mechanized farm before and after |
| Open Decisions (7g) | "Launch the Virgin Lands Campaign" and "Launch the Great Plan for the Transformation of Nature" listed | [TELL] |
| Hover the Virgin Lands decision (V39) | Stage years, odds in % and cost as numbers. If it is greyed out, say why (it needs positive net income); `event cwp_agri_debug.5` gives 50M if money is short | [SHOT] of the tooltip |
| Take it (V37) | Treasury falls; Land Projects expense rises; a journal entry with a "Stage Progress" bar | [SHOT] of the journal entry |
| `event cwp_agri_debug.3` (V36) | A `CWP_AGRI_MEGA_ROLL` line with a number 0 to 100, and a `CWP_AGRI_MEGA` line for the USSR (checked from the log) | [LOG] |
| `event cwp_agri_climate.91` four times (adds 1 °C of warming at the next yearly pass) | – | – |
| V24: note Kansas's arable land and farm levels (state panel), `event cwp_agri_debug.6` (Kansas -30 arable), check again after a week | Say what happened to farms above the new limit: they stay, shrink, or an error | [TELL] the numbers before and after |
| V25: note the arable land of both states in Upper Andalusia (Spain, and British Gibraltar), `event cwp_agri_debug.7` (+10 to the region), check again | Say how the +10 is shared between the two states | [TELL] the numbers before and after |

### Step 7. April 1946 (V4 result)

| Do | Pass looks like | Send |
|---|---|---|
| Harvest conditions map mode (V4, **BLOCKING**) | A drought in at least one of Rajputana, Gujarat, Malwa, Kordofan or Darfur. Elsewhere droughts stay rare | [TELL] which regions and when, or "none by April"; [SHOT] of the map mode |

### Step 8. 1 January 1947: climate (switch to India first: `tag HND` in December 1946)

| Do | Pass looks like | Send |
|---|---|---|
| Watch the turn of the year (7f) | A "Global Warming" message; a "Changing Climate" toast; a popup event "A Drying Climate" with three or four choices | [SHOT] of the popup |
| An Indian state's Climate item (7f) | The item shows the warming in °C; its tooltip says the next change comes in 5 years | [SHOT] of the tooltip |
| A dry Indian region, e.g. Rajputana (7f) | State trait "Climate Stress" | [TELL] |
| `event cwp_agri_climate.90` | A `CWP_AGRI_CLIMATE` line with W about 1.0 (checked from the log) | [LOG] |
| Any Indian state's Food Security item (7d) | If grain or grocery prices stayed at least 20% above base for three months, "Food Stress" (a drought then makes it "Food Crisis"). "Normal" is also a valid result | [TELL] what it shows |

Then `tag RUS` again before February 1947.

### Step 9. 1947: the Virgin Lands midpoint (as the USSR)

| Do | Pass looks like | Send |
|---|---|---|
| Play to about a year after the decision (stage 1 lasts 2 years) | A toast "Megaproject on schedule", or an event: cost overrun or delay with three or two choices, or a setback "Early Dust Storms" | [TELL] which; [SHOT] of the event if one fires |
| Save, load the save, unpause (V37) | The journal entry and its bar come back as they were | [TELL] |

### Step 10. Early 1948: the end of stage 1

| Do | Pass looks like | Send |
|---|---|---|
| Play to the end of stage 1 (about 2 years after the decision) | Toasts "Megaproject stage finished" and Frontier Settlement modifiers on the campaign's steppe states | [TELL] |
| Hover "Commit the Next Stage" in the journal entry | Stage, cost now, weekly cost and odds as numbers | [SHOT] of the tooltip |
| Optional: commit it | Treasury falls, the bar restarts | [TELL] |

Then quit and send the logs: **[LOG] error.log, error.1.log to error.5.log, debug.log (and its numbered copies).**

## Optional, long runs

| Item | Do | Pass looks like | Send |
|---|---|---|---|
| 7g, V38 (Qattara) | As Egypt: the Qattara decision (needs Bucket-Wheel Excavators: `event cwp_agri_debug.5`), then play through two stages (14 years, or 6 with the nuclear option, which needs our own bomb) | Matruh shows a hydroelectric cap in the build menu | [TELL] |
| 7g, the second Virgin Lands stage | Commit stage 2 and play its 3 years | New farmland in steppe regions (toasts "New farmland") | [TELL] |
| Item 7 (deposit growth) | With `fastbuild`, build a mine up to its state's cap; play or observe some years | A toast "New ... deposits" in some years | [TELL] |
| Item 6, the rest (Geological Surveys) | As Chile or South Africa with little money: a survey button | Greyed out when reserves are short; a year after a survey, possibly a "New ... deposits" toast | [TELL] |

## Reply template

```
Commit tested:
Logs attached: error.log, error.1-5.log, debug.log (...)
Law command that worked:

1 Lobby:
2 USA (Kansas farm, fertilizer plant, California, V21, Secondary, dam, works cap, chemicals icon, V22, V23):
3 Mexico:
4 India:
5 Egypt:
6 USSR (farm, Land and Soil, Plow the Steppe, Worn Soils, V32, decisions, V39, V37, V24, V25):
7 V4 droughts (regions and dates, or none by April):
8 Climate, Food Security:
9 Midpoint, save and reload:
10 End of stage 1, next-stage tooltip:
Optional:
Anything else odd:
```
