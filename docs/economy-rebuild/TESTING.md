# Test launches: what to look for and what to send back

This file turns the open "Launches needed" items of [`PROGRESS.md`](PROGRESS.md) into checklists for the person at the keyboard. Each check says what to do, what a pass looks like, and what to send back. PROGRESS.md keeps the full background of each test; this file is the practical version. When a launch is done, its result goes into PROGRESS.md (the agent does that from your reply).

Open launches: **17** (phase 7a), **18** (7b), **19** (7c to 7g), and four older checks that were never confirmed (**2, 5, 6, 7**). Nothing from phase 7 has been run in the game yet.

## What to send back

Every check is marked with the evidence it needs:

| Mark | Send | Why |
|---|---|---|
| **[LOG]** | The log files named in the check (see "Log files" below) | Exact numbers and error lines that a screenshot can't carry |
| **[SHOT]** | A screenshot of the panel or tooltip named | Layout: text cut off, overlaps, wrong icons, raw `[...]` code instead of numbers |
| **[TELL]** | One line: pass, fail, or what you saw | Things that are quick to see and need no proof (a group exists, a button greys out) |

A fail is as useful as a pass. When something fails, add a screenshot if you can, and the time in game when it happened. You don't need to work out why: the logs usually say.

**Blocking tests** are marked **BLOCKING**. If one fails, part of a system doesn't work at all and needs a fallback before further work builds on it. Do those first if time is short.

## Before every session

1. **Commit to test:** branch `full-economy-rebuild`, commit `b8c0d08c7` or later. It contains phases 7a to 7g, so Launches 17, 18 and 19 can all be done in one session.
2. **Debug mode:** start the game with `-debug_mode` in the launcher's launch options (Steam: Properties > Launch Options). The console (`` ` `` key) and `event ...` commands need it.
3. **New game:** start a new 1946 game each session; old saves predate these phases.
4. **Console commands** used below (type them while playing a country; the events act on the country you play):
   - `event cwp_agri_debug.1` and similar: run a debug event (writes lines to `debug.log`).
   - `tag RUS`: switch to another country (USSR = `RUS`, India = `IND`, Egypt = `EGY`, USA = `USA`, Mexico = `MEX`).
   - `change_law law_peasant_proprietorship`: change a law at once (with `fastenact` if it asks for enactment).

## Log files

Folder: `Documents/Paradox Interactive/Victoria 3/logs/`.

- **`error.log` and `error.1.log` to `error.5.log`: send these after every session.** The game rotates `error.log` at about 512 KB and keeps five old copies, so a noisy start can push the load-time lines into the `.1`-`.5` files. Send all of them; the oldest has the load errors.
- **`debug.log` (and `debug.1.log` to `debug.5.log` if they exist):** send when a check says [LOG] debug. The debug events write lines starting with `CWP_AGRI`.
- Copy the files before you start the game again: a new launch overwrites them.
- The game doesn't need to close cleanly; copy the logs while it runs if you like.

What the agent looks for in `error.log`: new lines over the last clean baseline (phase 7b). In particular any line naming `cwp_agri`, `fertilizer`, `water`, `irrigat`, `_org_`, `small_farm`, `dust_storm`, `game_rules`, `harvest_condition`, or saying a variable is "used but never set" / "set but never used". You don't need to read the log yourself.

## Launch 19: phases 7c to 7g (land, food policy, farm organization, climate, megaprojects)

The newest work and the most unknowns. Do this first if you only have time for one.

### 19.1 Lobby

| Check | Pass looks like | Send |
|---|---|---|
| Game Rules in the lobby (V35) | A rule "Extreme Megaprojects", set to Allowed by default | [SHOT] of the rule, or [TELL] |

### 19.2 Climate and harvest conditions (7f) **BLOCKING (V4)**

V4 asks whether harvest-condition chances can read a value stored on a region. If they can't, irrigation, shelterbelts, soil and polders don't change drought or flood odds at all, and the dust-storm risk ignores soil.

| Check | Pass looks like | Send |
|---|---|---|
| Play any country. In January 1946, console `event cwp_agri_debug.4`, then play on to about April 1946 | A drought starts in at least one of Rajputana, Gujarat, Malwa (India), Kordofan or Darfur within a few weeks. Those regions' drought chance is now about 300 times normal; elsewhere droughts stay rare | [TELL] which of the five regions got a drought and when (or "none by April"); [SHOT] of the harvest-conditions map mode in April |
| Console `event cwp_agri_climate.91` four times, then `event cwp_agri_climate.90`; play to 1 January 1947 | A "Changing Climate" toast; a dry region (Sahel, Middle East, India) shows the Climate Stress state trait; a state's Climate item in the overview reads a countdown of 5 years | [TELL]; [SHOT] of one state's Climate item tooltip; [LOG] debug (a `CWP_AGRI_CLIMATE` line) |

### 19.3 Land and soil (7c), as the USSR (`tag RUS`)

| Check | Pass looks like | Send |
|---|---|---|
| Open a Kazakh steppe state (Akmolinsk), Overview tab | A "Land and Soil" item (soil health, land potential, warnings) and a row of land project buttons | [SHOT] of the item's tooltip and the button row |
| Hover "Plow the Steppe" | Tooltip shows the cost, the duration and the weekly upkeep | [SHOT] of the tooltip |
| Press it | Treasury falls by the cost; Budget > Government Expenses shows a "Land Projects" line | [TELL] |
| A Sahel state (e.g. Niger) | State traits include "Worn Soils" (V26: traits added by script show) | [TELL] |

### 19.4 Farm organization (7e)

| Check | Pass looks like | Send |
|---|---|---|
| On 1946.1.2, console `event cwp_agri_debug.2` (V33) | `CWP_AGRI_ORG` lines in debug.log, one per country | [LOG] debug |
| A Kansas wheat farm (USA); a Mexican farm; a Soviet farm | Farm Organization group shows Agribusiness / Tenant Farms (with a small-farm mechanization PM if mechanized) / Collective Farms | [SHOT] of one farm's production methods; [TELL] for the other two |
| As the USSR: console `change_law law_peasant_proprietorship`, unpause one day (V32) | Farms switch to Smallholdings; mechanized farms keep their machinery step, in its small-farm version (not back to Manual Harvesting); the country gets a "Land Redistribution" modifier | [SHOT] of one mechanized Soviet farm before and after; [TELL] what the mechanization group shows |

### 19.5 Food policy (7d), as India (`tag IND`)

| Check | Pass looks like | Send |
|---|---|---|
| Laws panel | An "Agricultural Policy" law group | [TELL] |
| An Indian state's Overview | A Food Security item (the state's food stage) | [SHOT] of its tooltip |
| Build menu | Strategic Grain Reserve building | [TELL] |
| After a drought in India (19.2 gives you one) | A state shows Food Stress or Food Crisis | [TELL] which state and stage |

### 19.6 Megaprojects (7g), as the USSR

| Check | Pass looks like | Send |
|---|---|---|
| Open Decisions before and after console `event cwp_agri_debug.5` (it gives the megaproject technologies and 50M money) | "Launch the Virgin Lands Campaign" and "Launch the Great Plan for the Transformation of Nature" are listed from the start; after the event Virgin Lands can be taken (it needs Agricultural Mechanization) | [TELL] |
| Hover the Virgin Lands decision (V39) | The tooltip shows numbers (stage years, odds in %, cost), not raw text in square brackets | [SHOT] of the tooltip |
| Take the decision (V37) | Treasury falls; the Land Projects expense rises; a journal entry with a "Stage Progress" bar | [SHOT] of the journal entry |
| Hover "Commit the Next Stage" (after stage 1 ends) | Cost, weekly upkeep and odds as numbers | [SHOT] of the tooltip |
| Console `event cwp_agri_debug.3` (V36) | A `CWP_AGRI_MEGA_ROLL` line with a number from 0 to 100, and a `CWP_AGRI_MEGA` line for the USSR | [LOG] debug |
| Play on to the stage's midpoint (about a year) | A toast "Megaproject on schedule", or an event (cost overrun, delay or a setback) with two or three choices | [TELL] which; [SHOT] of the event if one fires |
| Save, reload, unpause (V37) | The journal entry and its bar come back unchanged | [TELL] |
| Optional, as Egypt (`tag EGY`, then `event cwp_agri_debug.5`): the Qattara project, after its second stage (V38) | Matruh shows a hydroelectric cap in the build menu | [TELL] |

## Launch 18: phase 7b (water and irrigation)

| Check | Pass looks like | Send |
|---|---|---|
| As Egypt, Middle Egypt: a cotton plantation | A Water group on "Irrigated", buying water with no shortage icon | [SHOT] of the plantation panel |
| Middle Egypt's buildings | Irrigation Works (Gravity Canal Irrigation, Drainage Channels) | [SHOT] of the works panel |
| Middle Egypt's market, water line | Price near 15, an icon shown | [SHOT] |
| As the USA, a California wheat farm | Groups Cultivation / Water / Dryland Mechanization / Secondary / Farm Organization / Transportation; on Irrigated | [TELL] |
| A Kansas wheat farm on Rain-fed (V21) | High-Yielding Varieties greyed out; Irrigated greyed out where the state has no water | [TELL] whether Irrigated is greyed out |
| The Secondary group on a wheat farm | Double Cropping greyed out (needs Irrigated and Intensive Fertilizer); Sugar Beet and Dairy Farming greyed out on Traditional Varieties | [TELL] |
| A hydroelectric dam | A Reservoir Use group (Power Only, Multipurpose Reservoir) | [TELL] |
| V22: a California farm on High-Yielding Varieties, switch Water to Rain-fed | What happens to High-Yielding Varieties (stays, switches back, or something else) | [TELL] |
| V23: a farm on Irrigated plus Double Cropping, hover the grain output | Whether the tooltip shows +40% and +30% added, or multiplied | [SHOT] of the output tooltip |
| After a month, `event cwp_agri_debug.1` | `CWP_AGRI` lines with water supply and demand | [LOG] debug |

## Launch 17: phase 7a (fertilizer and farms)

| Check | Pass looks like | Send |
|---|---|---|
| As the USA, a Kansas wheat farm | Improved Varieties buys Fertilizer 3 | [SHOT] of the farm panel |
| As India, a Bengal rice farm and a millet farm | Paddy Mechanization; Sorghum and Millet Mechanization | [TELL] |
| A US or Swedish state with chemical plants | A Fertilizer Plant on Coke-Oven By-Product Ammonia; in the build menu, Haber-Bosch greyed out without Intensive Fertilizer | [TELL] |
| Market after a month | Fertilizer and chemicals within about 30% of their base prices (35 and 30); no fertilizer shortage icon on US, UK or Indian farms | [TELL] the two prices |
| `event cwp_agri_debug.1` | `CWP_AGRI` lines per country | [LOG] debug |

## Older checks never confirmed

These come from phase 1. They may already work (later launches loaded cleanly); a quick look is enough.

| Item | Check | Pass looks like | Send |
|---|---|---|---|
| 2 (V8b) | South Africa, Witwatersrand precious metals mine: switch between Bullion for Reserves and Refined Metals for Market | Bullion outputs gold only; Market outputs precious metals only | [TELL] |
| 5 | A precious metals mine (six groups) and a ferro-alloy mine (five) | The groups show as a row of four and a second row, none hidden behind the bars | [SHOT] of the mine panel |
| 6 | As Chile or South Africa, the Geological Surveys journal entry | States listed with an icon button per mine type; the tooltip shows the cost; pressing charges the treasury and the state leaves the list | [SHOT] of the widget |
| 7 | Deposit growth: a mine at its cap over some years | A toast "New ... deposits" in some years | [TELL] |

## Reply template

Paste and fill in; leave out what you didn't get to.

```
Commit tested: b8c0d08c7 (or the hash shown in git)
Logs attached: error.log, error.1-5.log, debug.log (...)

19.1 Lobby: pass / fail: ...
19.2 V4 droughts: region(s) and date, or none by April: ...
19.2 climate steps: ...
19.3 land: ...
19.4 farm organization (V32, V33): ...
19.5 food policy: ...
19.6 megaprojects (V36, V37, V39, V38): ...
18: ...
17: ...
Older (2, 5, 6, 7): ...
Anything else odd: ...
```
