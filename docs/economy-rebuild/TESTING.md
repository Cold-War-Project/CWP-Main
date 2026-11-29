# Test launches: what to look for and what to send back

This file turns the open "Launches needed" items of [`PROGRESS.md`](PROGRESS.md) into one test session for the person at the keyboard. Each step says what to do, what a pass looks like, and what to send back. PROGRESS.md keeps the background of each test (the V numbers); the agent writes your results into it.

Open: **Launch 17** (phase 7a, fertilizer and farms), **18** (7b, water and irrigation), **19** (7c to 7g: land, food policy, farm organization, climate, megaprojects) and **20** (phase 8, manufacturing: step 11), plus the unfinished parts of two older checks (items 6 and 7). What is left fits in one game, run from January 1946 to early 1948, in the order below.

**Results so far.** Three sessions on 2026-11-26: the first reached Egypt, the second (commit `ddaa246f9`) ran steps 2 to 8, the third (commit `6f7bfaa30`) ran the rest to the end of Virgin Lands stage 1. Each step lists under "Done" what is already confirmed; those rows are not repeated. Rows marked *(rerun)* failed, could not be run as written or changed after fixes, and are to be done again; rows marked *(new)* were added after the third session. The optional long runs have not been run.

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
   - `event cwp_agri_debug.N`: a test event. Events .1, .2, .3 and .8 write lines to `debug.log`; .4, .6 and .7 change fixed regions; .5 acts on the country you play.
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

Done 2026-11-26 (second session): the load-time log is clean of the five lines fixed after the first session (relations, lens icons, harvest condition, never-set variables, monuments); the California wheat farm (31 levels) runs Irrigated from the start, buys 60 water with no shortage and shows +40% grain.

Third session (2026-11-26), not decided: Kansas's 2-level wheat farm made 19 grain with 841 workers on Rain-fed, and 5 grain with 218 workers on Irrigated without water (1 water bought). That is the same grain per worker: the drop came from staff leaving after the switch, and the tooltip still applied +40% from Irrigated. The row below repeats it at full staff.

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun, V21)* Kansas wheat farm: switch Water to Irrigated (no water in Kansas) and play until its workforce is back to what it was on Rain-fed (about 841 for 2 levels; a few months), then compare grain output and workers with the Rain-fed figures (19 grain, 841 workers) | Say which makes more grain per level at full staff. If Irrigated without water still makes more, the AI could choose it where there is no water | [SHOT] of the grain output tooltip and the workforce |
| `event cwp_agri_debug.4` (V4, **BLOCKING**). Raises the drought chance in Rajputana, Gujarat and Malwa (India) and Kordofan and Darfur (Sudan) until 1 January. The result is counted in step 8 | – | – |

### Step 3. Mexico (`tag MEX`)

Done 2026-11-26: a Mexican farm on Tenant Farms with the small-farm mechanization. Second session: `change_law law_peasant_proprietorship MEX` switched the farms to Smallholdings and gave Mexico "Land Redistribution".

Nothing left in this step; `tag MEX` can be skipped.

### Step 4. India (`tag HND`)

Done 2026-11-26: the Agricultural Policy law group, the Food Security item, the Strategic Grain Reserve in the build menu. Second session: a rice farm in Odisha shows Paddy Mechanization and a millet farm in Madhya Pradesh Sorghum and Millet Mechanization; Malwa has no "Land Projects" line.

Done 2026-11-26 (third session): the shortened names show (Power Tillers, Paddy Combines, Animal Traction, Precision Millet Farming). Power Tillers, Animal Traction and Small Tractors fit with "(Small Farms)"; Paddy Combines (Small Farms) touches the first input icon, and both Precision ... (Small Farms) names still run under the icons. The small-farm versions now have their own short names ("Smallholder Combines" and so on; user's choice).

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* The rice, millet and a wheat farm's mechanization lists | The small-farm methods read "Smallholder ..." (Power Tillers, Paddy Combines, Precision, Animal Traction, Tractors, Threshers, Combines, Farm Electronics); say whether any name still runs under the icons | [SHOT] |

### Step 5. Egypt (`tag EGY`)

Done 2026-11-26: Middle Egypt's Irrigation Works on Gravity Canal Irrigation and Drainage Channels. Second session: water in Middle Egypt sells at 14.1 (-5%); the works produce 80, sugar plantations buy 62.5 and cotton plantations 12.1, so the 1946 Irrigated plantations now buy water (read from the market panel; the plantation panel screenshot was not among the files received). The No Drainage check moved to step 6 (Egypt has No Workers' Rights).

Nothing left in this step; `tag EGY` can be skipped.

### Step 6. The USSR (`tag RUS`), still early 1946

Do the decision rows first, straight after the game loads and before unpausing: in the third session the AI had already taken the Virgin Lands decision when the USSR was reached in February.

Done 2026-11-26 (second session): a Soviet wheat farm on Collective Farms with Early Mechanized Harvesting; Akmolinsk shows "Land and Soil" (soil 72) and three land project buttons; pressing Plow the Steppe took the money from the treasury; Niger has "Worn Soils" (V26); V32 passes: farms on Smallholdings, Dryland Mechanization kept its step as "Early Mechanized Harvesting (Small Farms)", "Farm Decollectivization" given; the Virgin Lands journal entry appears with its stage bar (V37, first part); `cwp_agri_debug.3` logged a roll of 65 (V36, pass); V25: Upper Andalusia's +10 went Spain 83 -> 92 and Gibraltar 7 -> 8, in proportion to the states' shares.

Done 2026-11-26 (third session): No Drainage greyed out on Azerbaijan's Irrigation Works, its tooltip naming Workers' Protections and Regulatory Bodies; Plow the Steppe reads "$ 170K now, and $ 0.54K a week"; the budget shows Land Projects under Additional Expenses (Timed Modifiers: Nuclear Weapons Program 115,200, Land Projects 25,480.7); the journal entry's outcomes read "The project's weekly upkeep ends"; `CWP_AGRI_UPKEEP`: total 26,025.6, megaprojects 25,480.7, 1 state land project: the AI had taken both Virgin Lands (21,634.6 a week) and the Great Plan (3,846.2), which add up to the 25,480.7; the formulas are right. V24 with -200: Kansas 230 -> 30 from local geography, 37 used by buildings, 1 available (0 undeveloped); wheat farms, ranches and logging camps stay, peasants 0 (subsistence farming gone), no error line.

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* Open Decisions and hover the Virgin Lands decision (V39) | "Launch the Great Plan for the Transformation of Nature" is listed too. Stage years, odds in % and cost as numbers; the effects read "We pay ... now; ... a week is added to Megaprojects" (Land Projects before phase 10), not "loses $ -750000.00" | [SHOT] of the tooltip |
| `event cwp_agri_climate.91` four times (adds 1 °C of warming at the next yearly pass) | – | – |

### Step 7. April 1946 (V4)

Done 2026-11-26 (second session): a drought around Rajputana (intensity 5.3 at the epicentre; Delhi, Malwa, Gujarat, Pakistan's Punjab and three more states), and one in Chad (2.9), which borders Darfur.

Done 2026-11-26 (third session): a drought around Orissa (4.7; Odisha, Bundelkhand, Andhra, Bihar, Madhya Pradesh), in none of the five raised regions. Why one map cannot decide V4: the engine checks each state only every 3 months and skips the chance when its roll is above 0.2 (vanilla defines, `NHarvestConditions`), so even a much raised chance may give a drought in only about one check in five. V4 is now counted at the end of the year instead (step 8).

Nothing left in this step.

### Step 8. 1 January 1947: climate (switch to India first: `tag HND` in December 1946)

Done 2026-11-26 (second session), on 1947.1.2: the "Global Warming" message, a "Changing Climate" toast (Delhi) and the event "A Drying Climate" in Rajasthan with three choices; Rajasthan's Climate item reads +1.00 °C with the next change in 5 years; Rajasthan has "Climate Stress"; `cwp_agri_climate.90` logged W = 1.00.

Done 2026-11-26 (third session): the Climate tooltip reads "Adaptations: 0 of 4" and India's fuel share 0.3%; the three script errors of the second session (food stage, salinity years, grain stock) are gone from error.log. Rajasthan, outside this game's drought, reads Famine (under the rule of that time; since Q13, 2026-11-29, both goods must be dear): grain or groceries 70% above base price, peasants and laborers 95% of the people. So prices alone bring Famine to an Indian state within a year (PROGRESS, open notes).

| Do | Pass looks like | Send |
|---|---|---|
| *(new, V4)* In mid-December 1946, before the turn of the year: `event cwp_agri_debug.8` | A `CWP_AGRI_V4_COUNT` line: `boosted_with_drought` (of 5) against `other_with_drought` (of every other region with farmland). It counts droughts present, not droughts started, and one drought covers its neighbours, so a single Rajputana drought can count 3 of the 5. A working factor shows a share among the five well above the share elsewhere (a few percent); 0 of 5 again would point to a failing factor | [LOG] |
| *(new)* In December 1946, India's market: grain and groceries prices; and how many Indian states show Famine, Food Crisis or Food Stress | Say the numbers | [TELL], or [SHOT] of the market's grain line |

Then `tag RUS` again before February 1947.

### Step 9. 1947: the Virgin Lands midpoint (as the USSR)

Done 2026-11-26 (third session): after a save and reload the journal entry and its bar come back as they were (V37). Seen: each load of the save logged about 43 lines `Failed to read key reference: : , near line: 5528877 in file: ""` (the save itself), each after the engine re-adds a trigger and two effects; the cause is not known.

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* Play to about a year after the decision (stage 1 lasts 2 years) | A toast "Megaproject on schedule", or an event: cost overrun or delay with three or two choices, or a setback "Early Dust Storms" | [TELL] which; [SHOT] of the event if one fires |
| *(new)* Save (as a plain-text save if the game offers it), load it, and send the save file with the logs | The `Failed to read key reference` lines give line numbers in the save; the file shows which object they belong to | the save file |

### Step 10. Early 1948: the end of stage 1

Done 2026-11-26 (third session): the toast "Megaproject stage finished"; "Commit the Next Stage" reads stage 2 of 3, 1.12M now and 21.6K a week for 3 years, odds 55 / 20 / 15 / 10%. Seen and fixed: its effects listed "loses $ -1125000.00" and "loses / gets Land Projects +4391.0" (one line now).

| Do | Pass looks like | Send |
|---|---|---|
| *(rerun)* At the end of stage 1 | Frontier Settlement modifiers on the campaign's steppe states | [TELL] |
| *(rerun)* Hover "Commit the Next Stage" | Effects read "We pay 1.12M now; 21.6K a week is added to Megaprojects" (Land Projects before phase 10) | [SHOT] of the tooltip |
| *(new)* Commit it, then `event cwp_agri_debug.3` | A `CWP_AGRI_UPKEEP_PROJECT` line for Virgin Lands near 21,635 (stage 2), and one for each other running megaproject | [LOG] |
| *(new)* The USSR's population in the top bar now, and whether the USSR lost states since 1946 | The third session showed 217M in 1946 and 181M in early 1948: say whether states were lost or a country broke away | [TELL] |

### Step 11. Phase 8: manufacturing (any time; a new 1946 game is fine)

| Do | Pass looks like | Send |
|---|---|---|
| As the USA: a coastal state's Overview tab (e.g. California) | An "Economic Zone" row with a Designate button; no row on an inland state (e.g. Kansas) | [SHOT] of the row and the button's tooltip |
| Press Designate | The state gets "Special Economic Zone" (+10% manufacturing throughput, -25% tax collection); the country gets "Special Economic Zones" (150 bureaucracy, shown as a usage line); Trade Unions (and any group favoring Protectionism) get "Special Economic Zones" at -1 approval; the button turns into End | [SHOT] of the state's modifier and the bureaucracy tooltip |
| Designate zones until the slots run out (the USA should have 1 + 1 per 15 incorporated states, at most 5) | The Designate tooltip on the next coastal state shows "No zone left to designate" in red and the button is greyed out | [TELL] how many zones were allowed |
| End one zone, then hover Designate on the same state | Greyed out: "A zone ended here less than 5 years ago" | [TELL] |
| `event cwp_agri_debug.5` (gives Computerized Heavy Industrial Processes, a 1960s technology, among others), then open a steelworks' Automation list | Computerized Furnace Management lists Professional Services among its inputs (1.1); the 1940s and 1950s methods do not | [SHOT] of the method's inputs |
| After a year or two (observer, or `tag` another country) | A few AI countries hold a zone: Hong Kong, Singapore and the other Free Trade entrepots most likely (20% a year), others now and then (5%) | [TELL] which countries |
| *(optional)* If a zone state changes owner in your game (war or treaty), check it after the next 1 January | The zone lapses if the state is not incorporated under its new owner or the new owner is under Isolationism | [TELL] |

Then quit and send the logs: **[LOG] error.log, error.1.log to error.5.log, debug.log (and its numbered copies).**

### Step 12. Phase 9: research and licensing (any time; a new 1946 game is fine)

| Do | Pass looks like | Send |
|---|---|---|
| As any country: the research panel, tooltip of an era 3, era 4 and era 5 technology | Base costs 11,250, 16,875 and 27,000 (before any modifiers), and no extra "ahead of era" cost on a later-era technology (V11) | [SHOT] of one cost tooltip |
| The country's modifiers (Budget or the country panel's modifier list) | "National Research Base" and "Diffusion of Technology"; the weekly innovation cap reads about 500 + 150 x literacy | [SHOT] of the innovation cap tooltip |
| Research tooltip of a technology most countries already have, against one few have (V9) | "Technology Research Speed as a group" differs between the two: larger on the widespread one | [SHOT] of both tooltips |
| As India (`tag HND`): `event cwp_econ_research_debug.1`, then the diplomacy panel | A treaty with the United States holding "Technology Licensing"; hover the article: its effects text | [SHOT] of the article |
| Play three months as India | Each month debug.log gets a `CWP_LICENCE;India;from=United States of America;tech=...` line; the technology named gains progress (if India is researching one the USA has, that one) and India's treasury drops by the fee (V43) | [SHOT] of the research panel before and after; [LOG] |
| *(optional)* Play until a licensed technology completes | It is researched and the next month names another (V43) | [TELL] |

Then quit and send the logs: **[LOG] error.log, error.1.log to error.5.log, debug.log (and its numbered copies).**

### Step 13. Phase 10: politics, AI, interface (any time; a new 1946 game is fine)

| Do | Pass looks like | Send |
|---|---|---|
| As the UK: hover the Health System, Education System and Policing laws in the Politics panel | The groups show stances on every law, the Mixed laws included (for example Industrialists approve Mixed and Private health, Trade Unions approve Public Schools) | [SHOT] of the three law tooltips |
| As the USSR (`tag RUS`): the Health System law list | Private Health Insurance is greyed out, naming Command Economy | [SHOT] |
| A state's Overview tab | Eight items in four rows (the eighth is Economic Stage, its tooltip with four sector shares); a row "Apply to all states" with three buttons; the Healthcare tooltip has a line "Allowed funding under this law: x% to y%" | [SHOT] of the box and two tooltips |
| Press the Healthcare "Apply to all states" button in a state at a different step from another state | The other state's Urban Center now shows the same healthcare step | [SHOT] of both Urban Centers |
| Enact a different health law by console (`effect activate_law = law_type:law_private_health_insurance` as the UK), then unpause a day (V49) | A toast "Healthcare Funding Changed by Law"; an alert "Funding changed by law" for 90 days; every Urban Center that was above 75% is now at exactly 75% (the nearest allowed step), the others unchanged | [SHOT] of the toast, the alert and one Urban Center |
| The top bar's alerts (V46) | "Public services short" grouped by state where coverage is under 75%; "Food Stress" and "Farmland at risk" where those apply | [SHOT] |
| A farm with Irrigated water: hover High-Yielding Varieties (V48) | The method's tooltip warns that Rain-fed resets Cultivation to Traditional Varieties | [SHOT] or [TELL] not shown |
| `event cwp_econ_politics_debug.1` | One `CWP_P10_FUND` line per country in debug.log; groups that back an underfunded law carry "Underfunded Healthcare" (or Education, Public Security) | [LOG]; [SHOT] of one group's modifier |
| Decisions panel (a country with Public Health Insurance and three states under 60% coverage) | "Emergency Hospital Programme" available; taking it starts three hospital constructions | [SHOT] of the queue |
| Journal (a country with Public Health Insurance or Mixed) | "Universal Health Coverage" with its button and three conditions | [SHOT] |
| A country with a megaproject under way | Budget: "Megaprojects" as an expense line apart from "Land Projects" | [SHOT] of the budget |
| *(observer, 1946 to 1950)* | `CWP_P10_FUND` lines each January: AI mean steps cluster near 1.0 under Basic, Mixed and Universal, 0.75 under Private (V45); AI countries start hospitals, schools and police stations (V47) | [LOG] |

Then quit and send the logs: **[LOG] error.log, error.1.log to error.5.log, debug.log (and its numbered copies).**

### Step 14. Phase 11: Informal Economy (a new 1946 game; play past 1 January 1947)

| Do | Pass looks like | Send |
|---|---|---|
| As India (`tag HND`) or Egypt, after 1 January 1947: a large city state (e.g. Bombay, Bengal, Cairo), Buildings tab | An "Informal Sector" building with laborers and shopkeepers, making services; the state's unemployment lower than in December; the subsistence farms keep their workers (V50) | [SHOT] of the building and the state's population tooltip |
| Its building panel | No tax line among its costs; its workers came from the unemployed (employment fills within weeks) | [SHOT] |
| debug.log | One `CWP_INFORMAL;<state>;pool=...;before=...;after=...` line per qualifying state each January | [LOG] |
| As the USA: New York or Illinois | A small Informal Sector or none (little unemployment) | [TELL] |
| *(observer, 1946 to 1955)* | In a state where industry grows, `after` falls over the years (V51); the day after a smaller rebuild the building exists at the new level (not gone, not the old level) and is staffed again within the week | [LOG]; [TELL] |

Then quit and send the logs: **[LOG] error.log, error.1.log to error.5.log, debug.log (and its numbered copies).**

### Step 15. Phase 12a: GDP after calibration (a new 1946 game)

| Do | Pass looks like | Send |
|---|---|---|
| Start as any country, unpause for one week, pause. Open the GDP of the USA, Britain, India (`HND`), Mexico and Brazil (diplomacy or the country panel; the yearly figure) (V52) | About USA 910M, Britain 324M, India 222M, Mexico 70M, Brazil 77M (and USSR 414M, Japan 175M: the model's figures at base prices); within about 20% each is a pass | [TELL] the five figures; [SHOT] of one GDP tooltip |
| The Soviet Union (`tag RUS`): Buildings tab of Moscow and the Urals | Factories at about 40% of their former levels (calibration); farms and mines unchanged | [SHOT] |
| Moscow and Mexico City: the Urban Center's level and the Healthcare item (coverage) | Urban Centers smaller than before phase 12; hospitals now over-supplied for them (coverage near or above 100%): expected, re-sized in 12c | [SHOT] of both items |
| A grain market's price after a month | Grain not in a deep glut from the doubled subsistence output | [TELL] the price against base 22 |
| *(observer, 1946 to 1955)* | No scaled economy collapses (debt, mass unemployment); GDP ranking plausible (USA, USSR, Britain at the top) | [TELL]; [LOG] |

Then quit and send the logs: **[LOG] error.log, error.1.log to error.5.log, debug.log (and its numbered copies).**

### Step 16. Phase 12c: the calibration instrument (an observer game, 1946 to 1955 or longer)

**First run returned 2026-11-28** (1946 to 1956; copies April 1946, February 1949, 1952, 1955, 1956). Result: the game ran; no `CWP_CAL` line survived, because an instrument bug (V53) made each snapshot write its agri lines about 140 times, which filled all six debug.log rotations within a second; the 1946 and 1956 measurements (CWP_URB, CWP_SVC) and the agri lines did survive and were used (group urbanization refit, providers resized). The error.log lines from the rebuild (licence progress, the Universal Health Coverage outcome, five census variables, four orphan flags, 11 India and Spain history blocks, 18 'not permitted to retain law Public Schools') are fixed. **Second run returned 2026-11-28** (commit `4e82c7de5`, 1946 to 1956, copies February 1946 and January 1947, 1949, 1952, 1955, 1956): every snapshot present; error.log clean of the rebuild's lines; results in PROGRESS (V52, V50/V51, famine). **Rerun this step on commit `e859786d8` or later** (copy dates as before, plus January 1947). The rerun's history includes round 3 (construction cut, removals, nine new countries' additions, farms in Czechoslovakia, Hungary and Romania, cuts in Libya, Eritrea and Somaliland). **Third run wanted** on commit `2891791c0` or later, same copy dates (February 1946, then early January 1947, 1949, 1952, 1955, 1956), at game speed 5 (user 2026-11-28: acceptable). Its history is replanned at the second run's prices (Q11). What the rerun must show beyond the rows below: `CWP_CAL;COUNTRY` lines for every country in each copy; `CWP_CAL;STATE` lines carry `price_grain`, `price_groceries`, `informal_qualifies` and `subsistence_not_full`; error.log has none of the lines listed above.

| Do | Pass looks like | Send |
|---|---|---|
Launch with debug mode, as in step 2. debug.log rotates at 512 KB and only five copies are kept (about six game years of this instrument), so **the logs folder is copied during the run**: pause, copy the whole `logs` folder to a new folder (`cal_1946`, `cal_1949`, ...), unpause.

| Do | Pass looks like | Send |
|---|---|---|
| Start a 1946 game in observer mode (no country played: the `observe` console command at the start). Unpause | The game runs | – |
| In March 1946, pause and copy the logs folder (`cal_1946`) | debug.log has a line `CWP_CAL;MARK;1;...;snapshot` followed by `CWP_CAL;COUNTRY;1;...` lines, one per country | [TELL] whether the lines are there |
| *(rerun, new)* Pause and copy the logs folder in early January 1947 (`cal_1947`): the first year-end snapshot, which the L2 design needs (V52 at year 1) | debug.log has a second `CWP_CAL;MARK` snapshot | [TELL] whether it is there |
| Run at full speed; pause and copy the logs folder in January 1949, 1952 and 1955 (`cal_1949`, ...) | The run keeps going. The 1 January pulses stall for a moment at most; say if one takes several seconds | [TELL] roughly how long a year took |
| *(third run, new: V55)* Nothing to do in game: the COUNTRY lines carry `mech_buildings` | – (read by the agent: where the AI adopts Labor-Saving Mechanization) | – |
| *(third run, new)* In the 1949 and later copies | debug.log has `CWP_CAL;FAMINE` lines (one per state at Famine), and the 1952 copy shows Informal Sector levels (`informal_levels` above 0) in more cities than Kanto (Bombay or West Bengal, now that the rule is 80% and an urbanization rate of 0.25) | [TELL] whether the FAMINE lines are there |
| Run to at least 1 January 1956 (1966 if time allows), quit, copy the logs folder once more | – | [LOG] every copied folder, zipped; [TELL] the end date |
| *(optional, a played game)* Console `event cwp_cal.1`, then `event cwp_cal.2` (if the console asks for a country, add one: `event cwp_cal.2 USA`) | debug.log gains a `CWP_CAL;MARK;0;...;switched on` line, then a block of `CWP_CAL;COUNTRY;...`, `GOODS`, `STATE` and `WORLD` lines | [TELL] whether the lines appeared |

The error logs of the last copy are the ones to check for new lines from the instrument (the `cwp_cal_*` files).

**Third run returned 2026-11-29** (commit `c40a17d69`; all 11 snapshots, 271 FAMINE lines; results in PROGRESS: V55 pass for direction, Q13 decided, the fiscal brake). **Fourth run wanted** on the latest commit (it carries Q14, the Spending Ceilings), same copy dates and speed. What it must show beyond the rows above: no `not permitted to retain law` lines in error.log (the 1946 service laws, `designs/phase12_service_laws.md`); no `cwp_agri_dust_storm` animation line; fewer FAMINE lines in grain-glut states (Beijing, Henan, Gonder, Baluchistan); the start values in the Feb 1946 CWP_SVC lines (states at 0 for healthcare, education, public security: 126 / 79 / 98 in the third run, about 1 / 18 / 3 expected); V56: debt far below the third run (median 0.34, 30 of 108 over half the ceiling by 1956), the `CWP_P10_FUND` lines carry `budget=`. In a played game, a screenshot of an Urban Center's production methods panel (seven groups now, with the three Spending Ceilings).

### Step 18. Day-one public services (a played game, 1 January 1946, paused)

| Do | Pass looks like | Send |
|---|---|---|
| Start a 1946 game as India (`tag HND` if needed), stay paused on 1 January. Open a state's panel (Bombay), the public services lines (healthcare, education, public security) | Coverage and funding are not 0: about 0.9 coverage, funding 25% healthcare (Charitable Health System), 50% education (Mixed Schools), 50% public security (Dedicated Police); the outcome modifiers (Healthcare, Education, Public Security) are listed on the state | [SHOT] the panel and the state's modifiers |
| The same in a rich state (New York, `tag USA`) | Coverage near 0.9-1.0 and the laws' steps | [SHOT] |
| Unpause to 2 February 1946 | The values move to the market's reading without a jump to 0 | [TELL] |
| Quit | – | [LOG] error.log |

### Step 17. V54: does fewer workers per level keep a building's output? (blocks L2; a played game, about a month)

**Branch `econ/v54-test`** (commit `e4e98423c`, a scratch branch, never merged): check it out for this test only, then
switch back to `full-economy-rebuild` for anything else. Debug mode, a new 1946 game as the USA. The building names are
as the game shows them: **Steelworks** (heavy industry), **Textile Manufactories** (light industry), **Wheat Farm**.

For each building, read four numbers from its panel: **levels**, **workers now**, **maximum workers**, and its main
**output** (steel, fabric, grain). The comparison that matters is output per level *at the same fill*: output / levels /
(workers now / maximum workers). Many US buildings start short of workers, so when maximum workers halve they fill up
and plain output per level can rise; a rise up to the old fill gap is a pass.

| Do | Pass looks like | Send |
|---|---|---|
| Unpause for a few days. Pick one large Steelworks (Pennsylvania has them), one Textile Manufactories and one Wheat Farm; note the four numbers for each | – | [SHOT] the three building panels |
| Console `event cwp_v54.1` (manufacturing employees -50%) and `event cwp_v54.4` (agriculture employees -50%) | The country's modifiers list shows "V54 Test: Mechanization" and "V54 Test: Farm Mechanization", each at -50% | [SHOT] the modifier tooltip |
| Run about one month at normal speed, then read the same three buildings again | Maximum workers about half of before in all three; output per level at the same fill unchanged | [SHOT] the three panels |
| Console `event cwp_v54.2` (the manufacturing -50% again, now as five steps of -10% through a variable), one more week | "V54 Test: Mechanization Steps" replaces "V54 Test: Mechanization" and its tooltip reads **-50%** (if it reads -10% or 0%, the variable multiplier failed) | [SHOT] the tooltip |
| Console `event cwp_v54.3`, quit | – | [LOG] error.log and debug.log (the `CWP_V54` lines) |

Fail looks like: maximum workers do not change in the Steelworks or the Wheat Farm (a parent group's modifier does not
reach its child groups), or output per level at the same fill falls with the workers (then L2 takes its fallback:
throughput instead of fewer workers).

### Step 19. Where the money goes (a played game, about 1950; Q15)

Debt climbs in most countries with public-service funding held at the laws' minimums (fourth run). One cause is likely: tax capacity in the largest states (India collects an estimated 30% of its taxes; Q16). The budget panel shows whether it is the only one. Also note each state's Tax Capacity line (India: Bombay, Malwa) and whether "Insufficient Tax Capacity" shows.

| Do | Pass looks like | Send |
|---|---|---|
| Start a 1946 game, run to about January 1950 (observer, or play and leave the AI alone). Switch to the USA (`tag USA`), open the Budget panel | – | [SHOT] the income and expenses lists (all lines visible) |
| The same for India (`tag HND`) and Austria (`tag AUS`) | – | [SHOT] each |
| Hover the largest expense line of each | – | [SHOT] the tooltip |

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

2 USA (V21 at full staff, debug.4 run):
4 India (mechanization lists):
6 USSR (decision tooltip V39):
8 V4 count (debug.8 in December), India's food prices and Famine states:
9 Midpoint, save file:
10 Frontier Settlement, next-stage tooltip, CWP_AGRI_UPKEEP_PROJECT after committing, USSR population and states:
11 Phase 8 (zone row, designate, slots, end and wait, service inputs, AI zones):
12 Phase 9 (era costs and V11, research modifiers and the cap, V9, the licence article, monthly CWP_LICENCE lines and V43):
15 Phase 12a (five GDP figures V52, Soviet factories, grain price, observer):
14 Phase 11 (Informal Sector in Indian or Egyptian cities, no tax line, CWP_INFORMAL lines, USA small, observer V51):
13 Phase 10 (stances, USSR private health, overview items and Apply, law change and V49, alerts and V46, HYV text V48, debug.1 and underfunding, emergency decision, UHC entry, Megaprojects line, observer V45 and V47):
Optional:
Anything else odd:
```
