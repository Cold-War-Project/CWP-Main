# Test launches: what to look for and what to send back

This file turns the open "Launches needed" items of [`PROGRESS.md`](PROGRESS.md) into one test session for the person at the keyboard. Each step says what to do, what a pass looks like, and what to send back. PROGRESS.md keeps the background of each test (the V numbers); the agent writes your results into it.

Open: **Launch 17** (phase 7a, fertilizer and farms), **18** (7b, water and irrigation) and **19** (7c to 7g: land, food policy, farm organization, climate, megaprojects), plus the unfinished parts of two older checks (items 6 and 7). What is left fits in one game, run from January 1946 to early 1948, in the order below.

**Results so far.** Two sessions on 2026-11-26: the first reached Egypt, the second (commit `ddaa246f9`) ran steps 2 to 8 and stopped before the Virgin Lands midpoint. Each step lists under "Done" what is already confirmed; those rows are not repeated. Rows marked *(rerun)* failed, could not be run as written or changed after fixes, and are to be done again; rows marked *(new)* were added after the second session. Steps 9 and 10 have not been run.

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
   - Changing a law at once: `change_law law_peasant_proprietorship <TAG>`, for example `change_law law_peasant_proprietorship MEX` (worked on 2026-11-26).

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

Done 2026-11-26 (second session): the load-time log is clean of the five lines fixed after the first session (relations, lens icons, harvest condition, never-set variables, monuments); the California wheat farm (31 levels) runs Irrigated from the start, buys 60 water with no shortage and shows +40% grain; `cwp_agri_debug.4` ran (V4 read in step 7). Not possible as written: "two Kansas wheat farms" (all levels of one building type in a state share one set of production methods), replaced by the row below.

| Do | Pass looks like | Send |
|---|---|---|
| `event cwp_agri_debug.4` (V4, **BLOCKING**). Raises the drought chance about 300 times in Rajputana, Gujarat and Malwa (India) and Kordofan and Darfur (Sudan). The result is read in step 7 | – | – |
| *(rerun, replaces V21)* Kansas wheat farm: note grain output and its level count on Rain-fed (grain output tooltip). Switch Water to Irrigated (Kansas has no Irrigation Works, so it gets no water), play a month, note the same again | Irrigated shows a water shortage. If grain per level is still higher than on Rain-fed, the AI could choose Irrigated where there is no water: say which is higher | [SHOT] of the grain output tooltip before and after |

### Step 3. Mexico (`tag MEX`)

Done 2026-11-26: a Mexican farm on Tenant Farms with the small-farm mechanization. Second session: `change_law law_peasant_proprietorship MEX` switched the farms to Smallholdings and gave Mexico "Land Redistribution".

Nothing left in this step; `tag MEX` can be skipped.

### Step 4. India (`tag HND`)

Done 2026-11-26: the Agricultural Policy law group, the Food Security item, the Strategic Grain Reserve in the build menu. Second session: a rice farm in Odisha shows Paddy Mechanization and a millet farm in Madhya Pradesh Sorghum and Millet Mechanization; Malwa has no "Land Projects" line. The method lists showed long names running under the input icons (for example "Precision Sorghum and Millet Farming (Small Farms)"); four names were shortened.

| Do | Pass looks like | Send |
|---|---|---|
| *(new)* The Odisha rice farm: open the Paddy Mechanization list; the Madhya Pradesh millet farm: the Sorghum and Millet Mechanization list | Names read Power Tillers, Paddy Combines, Animal Traction, Precision Millet Farming, each also "(Small Farms)"; say which names still run under the icons (the Precision ones may) | [SHOT] of both lists |
| *(new)* A wheat farm's Dryland Mechanization list (any country) | Say whether "High-Powered Self-Propelled Machinery (Small Farms)" or other names run under the icons | [SHOT] |

### Step 5. Egypt (`tag EGY`)

Done 2026-11-26: Middle Egypt's Irrigation Works on Gravity Canal Irrigation and Drainage Channels. Second session: water in Middle Egypt sells at 14.1 (-5%); the works produce 80, sugar plantations buy 62.5 and cotton plantations 12.1, so the 1946 Irrigated plantations now buy water (read from the market panel; the plantation panel screenshot was not among the files received). The No Drainage check could not run (Egypt has No Workers' Rights) and moves to step 6.

Nothing left in this step; `tag EGY` can be skipped.

### Step 6. The USSR (`tag RUS`), still early 1946

Done 2026-11-26 (second session): a Soviet wheat farm on Collective Farms with Early Mechanized Harvesting; Akmolinsk shows "Land and Soil" (soil 72) and three land project buttons; Plow the Steppe's tooltip gives gain, cost, upkeep and duration as numbers (the cost was printed unformatted, 170000: now in K); pressing it took the money from the treasury; Niger has "Worn Soils" (V26); V32 passes: farms on Smallholdings, Dryland Mechanization kept its step as "Early Mechanized Harvesting (Small Farms)", "Farm Decollectivization" given; the Virgin Lands journal entry appears with its stage bar at 0% (V37, first part); `cwp_agri_debug.3` logged a roll of 65 (V36, pass) and the USSR's megaproject line; `cwp_agri_climate.91` four times; V25: Upper Andalusia's +10 went Spain 83 -> 92 and Gibraltar 7 -> 8, in proportion to the states' shares. Seen and fixed: the journal entry's outcomes listed "loses Land Projects / gets Land Projects indefinitely" with the whole weekly upkeep (+26,025.6) twice per outcome. Open: the Land Projects expense read 26,025.6 a week, about 3,850 more than one Plow the Steppe (544) and Virgin Lands stage 1 (21,635) make; the decision tooltip screenshot (V39) was not among the files received; V24 cut too little (Kansas 230 -> 200 from local geography, 37 used by buildings, so no farm stood above the limit).

| Do | Pass looks like | Send |
|---|---|---|
| *(new, moved from step 5)* A Soviet Irrigation Works (Tajikistan, Azerbaijan or Armenia hold the 1946 ones), its Drainage list (the USSR has Worker Protections) | No Drainage greyed out | [TELL] |
| *(rerun)* Hover "Plow the Steppe" in Akmolinsk | Cost now shown short (about 170K), weekly upkeep as before | [TELL] |
| *(rerun)* Press it | Budget > Government Expenses shows "Land Projects" | [TELL] the line's amount |
| *(rerun)* Open Decisions and hover the Virgin Lands decision (V39) | "Launch the Great Plan for the Transformation of Nature" is listed too. Stage years, odds in % and cost as numbers. If it is greyed out, say why (it needs positive net income); `event cwp_agri_debug.5` gives 50M if money is short | [SHOT] of the tooltip |
| *(rerun)* Take it (V37) | Treasury falls; the journal entry's outcome lines read "The project's weekly upkeep ends", not "loses / gets Land Projects" | [SHOT] of the journal entry |
| *(new)* `event cwp_agri_debug.3` right after taking it | A `CWP_AGRI_UPKEEP` line for the USSR: `total` is the Land Projects expense, `mega` the megaprojects' part, `land_projects` how many state land projects run (the AI may have started some before you tagged in) (checked from the log) | [LOG] |
| `event cwp_agri_climate.91` four times (adds 1 °C of warming at the next yearly pass) | – | – |
| *(rerun)* V24: note Kansas's arable land (Information tab, tooltip) and its farm levels, `event cwp_agri_debug.6` (now Kansas -200 arable: 230 -> 30, below the 37 its buildings use), check again after a week | Say what happened to the farms: they stay, shrink, or an error | [TELL] the numbers before and after |

### Step 7. April 1946 (V4 result)

Done 2026-11-26 (second session): a drought around Rajputana (intensity 5.3 at the epicentre; Delhi 3.5, Malwa 3.4, Gujarat 2.3, Pakistan's Punjab 2.2 and three more states), and one in Chad (2.9), which borders Darfur. V4 passes as far as one game can show: the drought formed where the chance was raised.

| Do | Pass looks like | Send |
|---|---|---|
| *(new, optional)* Harvest conditions map mode in April 1946 | Droughts in some of Rajputana, Gujarat, Malwa, Kordofan or Darfur, and rare elsewhere: a second game makes chance less likely as the cause | [TELL] which regions |

### Step 8. 1 January 1947: climate (switch to India first: `tag HND` in December 1946)

Done 2026-11-26 (second session), on 1947.1.2: the "Global Warming" message, a "Changing Climate" toast (Delhi) and the event "A Drying Climate" in Rajasthan with three choices; Rajasthan's Climate item reads +1.00 °C with the next change in 5 years; Rajasthan has "Climate Stress"; `cwp_agri_climate.90` logged W = 1.00. Rajasthan's Food Security item read "Famine" (under the boosted drought of step 7). Seen and fixed: the Climate tooltip's Adaptations line printed raw generator code (`' + ('4' if GREEN_WALL else '3') + '`); "our share of the world's fuel burning" read 0% for India and now shows one decimal. error.log of this session: three new script errors from the yearly and monthly passes, fixed (see the last row).

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* Rajasthan's Climate tooltip | Adaptations line reads "0 of 4"; fuel share with one decimal. If it still reads 0.0%, say so (it may be a calculation fault, not rounding) | [TELL] |
| *(new)* Food Security in an Indian state outside the drought (e.g. Bihar or Madras) | "Normal", "Food Stress" or "Food Crisis"; say which, and whether any state other than the drought's shows "Famine" | [TELL] |
| *(new)* After the turn of the year, copy `error.log` and its numbered copies | None of these lines: `cwp_agri_food_values.txt` (Wrong scope ... interest_group), `Variable not of the 'value' scope type`, `Failed to fetch variable for 'cwp_agri_grain_stock'` | [LOG] |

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

2 USA (Kansas grain on Rain-fed and on Irrigated):
4 India (method lists):
6 USSR (No Drainage, Plow the Steppe cost, Land Projects amount and buttons pressed, decisions and V39, V37 outcome lines, CWP_AGRI_UPKEEP, V24):
7 V4 droughts, optional (regions in April):
8 Climate tooltip, Food Security outside the drought, error.log after the turn of the year:
9 Midpoint, save and reload:
10 End of stage 1, next-stage tooltip:
Optional:
Anything else odd:
```
