# Test launches: what to look for and what to send back

This file turns the open "Launches needed" items of [`PROGRESS.md`](PROGRESS.md) into one test session for the person at the keyboard. Each step says what to do, what a pass looks like, and what to send back. PROGRESS.md keeps the background of each test (the V numbers); the agent writes your results into it.

Open: **Launch 17** (phase 7a, fertilizer and farms), **18** (7b, water and irrigation) and **19** (7c to 7g: land, food policy, farm organization, climate, megaprojects), plus the unfinished parts of two older checks (items 6 and 7). Nothing from phase 7 has been run in the game yet. All of it fits in one game, run from January 1946 to early 1948, in the order below.

**Results so far.** The first session (2026-11-26) reached Egypt. Each step below lists under "Done" what that session already confirmed; those rows are not repeated. Rows marked *(rerun)* failed or changed after fixes and are to be done again; rows marked *(new)* were added after it.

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

## The session, in order

### Step 1. Lobby

Done 2026-11-26: Game Rules shows "Extreme Megaprojects", set to Allowed (V35).

Start a 1946 game as the **USA**.

### Step 2. 1 to 2 January 1946, as the USA

Done 2026-11-26: `cwp_agri_debug.2` (V33, pass); the Kansas farm's groups; Fertilizer Plant in the build menu; the Secondary Building group; the dam's Reservoir Use group; the works cap; the chemicals icon; V22 (High-Yielding Varieties falls back to Traditional Varieties); V23 (+40% and +30% add up to +70%).

| Do | Pass looks like | Send |
|---|---|---|
| *(new)* As soon as the game has loaded, before unpausing, copy `error.log` | None of these lines: `relations:scope`, `lens_toolbar_icons/cwp_agri_mega`, `start_harvest_condition_with_params`, `Variable 'cwp_agri_...' is used but is never set`, `08_monuments.txt` | [LOG] |
| `event cwp_agri_debug.4` (V4, **BLOCKING**). Raises the drought chance about 300 times in Rajputana, Gujarat and Malwa (India) and Kordofan and Darfur (Sudan). The result is read in step 7 | – | – |
| *(rerun)* A California wheat farm (7b) | Water group on Irrigated from the start, buying water | [SHOT] of the farm's production methods |
| *(new, replaces V21)* Two Kansas wheat farms: switch one to Irrigated (Kansas has no works, so its water runs short), leave the other on Rain-fed; play a month | The Irrigated farm shows a water shortage. Compare grain output per level of the two: if the short-of-water Irrigated farm still makes more, the AI could choose Irrigated where there is no water | [SHOT] of both farms' grain output tooltips |

### Step 3. Mexico (`tag MEX`)

Done 2026-11-26: a Mexican farm on Tenant Farms with the small-farm mechanization.

| Do | Pass looks like | Send |
|---|---|---|
| Change the law to Peasant Proprietorship (see "Before the session"), unpause a day | Farms switch to Smallholdings; the country gets the "Land Redistribution" modifier | [TELL] which command you used |

### Step 4. India (`tag HND`)

Done 2026-11-26: the Agricultural Policy law group, the Food Security item, the Strategic Grain Reserve in the build menu.

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* A rice farm in Orissa and a millet farm in Central Provinces (7a; Bengal has neither) | Paddy Mechanization; Sorghum and Millet Mechanization | [TELL] |
| *(new)* Malwa's Overview tab (7c) | No "Land Projects" line (no project applies there); a state with a project button still shows the line | [TELL] |

### Step 5. Egypt (`tag EGY`)

Done 2026-11-26: Middle Egypt's Irrigation Works on Gravity Canal Irrigation and Drainage Channels.

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* Middle Egypt, a cotton plantation (7b) | A Water group on Irrigated, buying water with no shortage icon (the first session found it on Rain-fed, buying nothing) | [SHOT] of the plantation panel |
| *(rerun)* Middle Egypt's market, water line (7b) | Price near 15, not -75% (the first session: 3.7, nothing bought it) | [SHOT] |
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

2 USA (error.log at load, California, two Kansas farms):
3 Mexico (law change):
4 India (rice and millet farms, Malwa):
5 Egypt (cotton plantation, water price, No Drainage):
6 USSR (farm, Land and Soil, Plow the Steppe, Worn Soils, V32, decisions, V39, V37, V24, V25):
7 V4 droughts (regions and dates, or none by April):
8 Climate, Food Security:
9 Midpoint, save and reload:
10 End of stage 1, next-stage tooltip:
Optional:
Anything else odd:
```
