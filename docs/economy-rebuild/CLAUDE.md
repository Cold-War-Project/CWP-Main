# Economy rebuild: instructions for the implementing agent

Claude Code loads this file by itself when it reads anything in `docs/economy-rebuild/`. It tells the agent that builds the CWP Economy Rebuild how to turn the plan in this folder into the mod on branch `full-economy-rebuild`. The root [`CLAUDE.md`](../../CLAUDE.md) and [`AGENTS.md`](../../AGENTS.md) still bind everything; this file adds what is specific to the rebuild and says where the plan's own working method is replaced by the repo's.

The work is far larger than one session. Its state lives in [`PROGRESS.md`](PROGRESS.md) and in git, never in the conversation. Reread this file and `PROGRESS.md` at the start of every session and whenever the conversation has been summarized.

References in this file: "§n" alone means a section of this file, "spec §n" the build spec, "FP §n" the Full Proposal.

## 1. The job, and when it is done

Build the whole design:

- the core: goods and pop needs, urbanization, public services, rural mechanics, the services split, manufacturing, research, companies;
- mining (the plan's "Module M");
- agriculture (the plan's "Module A"), all seven sub-phases including climate and megaprojects;
- politics, budget, AI and interface across all of it;
- two optional modules: Housing and Informal Economy;
- the 1946 history and calibration.

It is done when every row of §6 is accepted, and:

- a launch shows no new `error.log` lines over the baseline taken in phase 0;
- observer runs meet the success criteria in FP §2.3 and §45, and the ranges in `docs/agents/areas/economy-benchmarks.md`;
- a 1946 to 1960 observer run is no more than 10% slower than the baseline, and memory levels off (§5.7);
- every new key has text, every reference resolves, and the removed-key report (§5.8) is empty for the mod and for vanilla;
- each phase was reviewed by an independent sub-agent and its findings are fixed or answered;
- `PROGRESS.md` lists what is untested in game, every `[default]` you chose and every fact in player-facing text that was not checked against a source.

Call a phase done only with the evidence in hand: the command, its output, the run id.

## 2. What to read, and which text wins

| File | Use |
|---|---|
| `PROGRESS.md` | Every session, first: where the work stands, what is blocked, what the last session left |
| `CWP Economy Rebuild - Build Spec (Claude Code).md` | The build specification: keys, files, algorithms, phases, acceptance checks. **Spec §0 to §3 every session** (the locked decisions and the corrections C1 to C16 are there and are easy to break), then the sections for the phase in hand |
| `CWP Economy Rebuild - Full Proposal.md` (FP) | The design with every table and worked example. About 200 KB: read "How to read this document" and Part I once, then only the chapters the spec cites for the phase. Appendix A (law modifier tables) and Appendix B (urbanization values) are data to copy from the file, not to retype from memory |
| `CWP Economy Rebuild - GDP and Goods Prices.md`, `gdp-calibration/` | The GDP calculation and its pipeline, for phase 12 (§5.5) |
| `decision-record/` | Why a choice was made. History only: where it differs from the FP, the FP is current |
| `.claude/rules/<area>.md`, the two `Claude-Vic3-*` guides | How to write the script, as root `CLAUDE.md` says. The rebuild writes in the areas of economy, politics, map, history, technology, modifiers, script-language, events, journal-and-content, ai, localization, gui-gfx, diplomacy (the licensing treaty), military (the barracks PMG) and defines-and-misc |
| `docs/agents/areas/*.md` | What other threads decided and built after the plan was written, so you know what you are changing: `arable-land.md` (state-region arable land was recalibrated from cropland data, which Module A changes), `institutions.md` (§5.8), `tech.md`, `ai.md`, `economy-benchmarks.md`. Read each before the phase that touches its area |
| `docs/agents/rebuild-crash-fix.md` | Before you remove a key, add a same-name overwrite or touch a `zz_vanilla_*.txt` file |

Order of authority: §3 (round 10), then spec §2.2 (round 9), spec §2.1 (round 8), spec §2 and §1, then the rest of the spec and the FP, which were rewritten to agree with each other. Where §4 says so, the repo's rules and this file replace the spec's working method.

When the spec and the FP disagree, or the plan is silent: if the choice can be undone (a number, a key name, a tooltip, the split of a file), take the later-dated text or the simpler option, mark it `[default]` in `PROGRESS.md` and go on. If it changes the architecture or contradicts a locked decision, stop and ask (§8). The spec's own header and spec §0 say to stop and ask on every disagreement and every new question; for this build that is narrowed to the cases in §8, because `AGENTS.md` working rule 4 lets agents decide and report whatever can be undone. Decided questions are not reopened.

## 3. Round 10 (2026-11-24): scope of this build

Decided by the user. Also recorded in spec §2.3 and FP Appendix C.5.

| # | Decision | Effect |
|---|---|---|
| R10-1 | **Build everything on this branch, Module A included.** | Phase 7 does not wait for a separate approval. The no-reference rule (spec §3.1) still holds until phase 7 starts, so the core and mining are observable without agriculture first |
| R10-2 | **Optional modules as decision O3 has them: Housing (FP §41.1) and Informal Economy (FP §41.4).** Medical Tourism and International Students (FP §41.3) and Additional Stability Sources (FP §41.2) are not built. Housing is built last, after the phase 12 baseline is stable (correction C12: it adds a need every pop buys) | Informal Economy in phase 11, Housing in phase 13. Prefixes `cwp_housing_`, `cwp_informal_`. The small `public_security` PMG on barracks and government administration (FP §12.2) is core, not part of FP §41.2: build it in phase 3 with the Police Station |
| R10-3 | **The user's word is given for every removal that is part of the rebuild**, the three institutions included. The plan goes ahead over the later note in `docs/agents/areas/institutions.md` | No confirmation step (§5.8) |
| R10-4 | **The calibration made in the offline copy of the mod is ignored.** | Nothing from it is redone ahead of its phase; calibration is phase 12, on the rebuilt economy (§4, §5.5) |

**The two optional modules are specified as a table each, not as numbers.** Designing inside that table is part of the job; redesigning the rest of the plan is not. Before building a module, write its design note in `docs/economy-rebuild/designs/<module>.md`: keys, files, production-method values, thresholds, the engine names it relies on with their `[GAME]` or `[VERIFY]` status, fallbacks, and the hook lines it adds to core files. Housing is a new system, so `AGENTS.md` working rule 6 applies to it: two or three `Plan` agents draft independently from the same brief, and a judge that wrote none of them picks. Informal Economy is one building and needs only the note. What a note adds beyond the FP's table is `[default]`. Each module carries its own laws, AI weights, alerts and text in its own phase.

Points the notes must settle:

- **Housing.** `housing` is a local good (correction C16). The bubble and the crash come from price behaviour over months, never from a date. The commercial-property variant uses the same mechanism on offices.
- **Informal Economy.** `hires_unemployed_only = yes`, auto-placed in urban states, low urbanization value. Check in a run that it shrinks as formal jobs appear and does not hold workers back from them.
- **Removability.** Nothing outside a module references its keys, with one exception: the hook lines a module needs in a core file (a PMG in a building's list, a row of the urbanization table, a need in a buy package). Tag each with a comment `# cwp_<module> hook` and list them in the design note, so a module is removed by deleting its files and those lines.

## 4. Where this repo differs from what the plan assumes

The plan was written against an offline working copy of the mod on Windows, outside git. Read its instructions through this table.

| The plan says | Here |
|---|---|
| Mod at `D:/mod`; the spec's working copy elsewhere | The mod root is the repo root. The spec and proposal in this folder are the working copies: edit them here when a decision changes |
| Back up to `_cold_war_backups/` before each phase | Commit. Every scripted rewrite starts from a clean tree, so `git diff` shows exactly what it did |
| Record progress in spec §12 | Spec §12 is frozen as the record up to the import. Progress goes in `PROGRESS.md` |
| Stop and ask on any disagreement or new question (spec header, spec §0, spec §2) | Only in the cases of §8; see §2 |
| Removing keys needs the user's confirmation with the reference list (spec §9) | Given for the rebuild's removals (R10-3). See §5.8 |
| Module A "once approved"; optional modules "approved by the team" | Decided in round 10 (§3). A passage that still reads otherwise (the round 8 record, for example) is history |
| A first calibration pass is "done in the mod": prices `grain` 22 and `professional_services` 82 (G1), subsistence output ×2 (L1), 1946 building levels scaled (L3), `cwp_low_yield_subsistence`, 164 removals (spec §2.2 R9-2 and §12; FP §45.3 and Appendix C.4; GDP doc §9 and §12 to §12.2) | **None of it is in this branch**, which started at `CWP2` (checked 2026-11-24: `grain` costs 20, `professional_services` 90, the modifier does not exist). It was made in the offline copy and is ignored (R10-4): don't recreate it in phase 0, and don't treat its numbers as the state of the mod. The decisions G1 to G3 stand as decisions and are carried out in phase 12 |
| Conversion scripts live in the scratchpad | The scratchpad is lost between sessions and these scripts are rerun for weeks. Keep them in `docs/economy-rebuild/tools/` (not read by the game, left out of Workshop packages). This is the rebuild's exception to root `CLAUDE.md` rule 8, for that reason only |
| "Ask the user for a debug launch" | On Forge, launch it yourself with `cwp-vic` under the shared lock and request observer runs with `cwp-runs`. Elsewhere, see §5.6 |
| Counts of references (275 `building_skyscraper` history entries in 15 files, and so on) | That one matches this branch. Recount the rest in the phase 0 inventory: this branch may differ from the copy the plan was written on |
| "The user", "the lead developer", "the team" approve | The user of the session. `AGENTS.md` working rule 4 still reserves `replace_paths` changes for Jack: those go to the user to relay (§8). Landing on `CWP2` follows `docs/agents/landing-work.md`; nothing is queued for staging until the user says so |
| `gdp-calibration` scripts default to `D:/...` paths; their generated files sit in the folder | Give the scripts arguments for the mod root and the pristine history; never write a home path into a file (`docs/agents/privacy.md`). `model*.json` and `stage/` are generated: keep them out of git |

## 5. How to work

### 5.1 One phase at a time

For each phase of §6:

1. Read the spec's sections for the phase, the FP chapters it cites, the `.claude/rules/` guide of every folder the phase writes to, and the `docs/agents/areas/` notes for those folders.
2. Grep the mod for what the phase changes or removes. For a wide inventory use an `Explore` sub-agent, then spot-check its claims.
3. Look up every engine name as you write it (root `CLAUDE.md` rule 2). The names in spec §4.1 were confirmed against 1.15.1; phase 0 rechecks them for 1.15.2.
4. Build. Every tunable number goes into a script value (`cwp_<module>_param_<name>`, spec §6.1), never inline.
5. Run `python ".claude/tools/check_mod.py" <paths>`, then check by hand that every new key has text and every referenced key exists in the mod.
6. Launch, read the log oldest first, fix what the phase introduced (§5.6).
7. Run the phase's acceptance checks from spec §8 and paste their output into `PROGRESS.md`.
8. Have an independent sub-agent review the phase (§5.3). Fix or answer every finding.
9. Update `PROGRESS.md`, the facts the phase changed in `.claude/rules/`, root `CLAUDE.md` and `docs/agents/` (`AGENTS.md` working rule 7; run `python .claude/tools/check_doc_facts.py`), and commit.

The mod must load and be playable at the end of every phase, so a broken economy can be traced to the phase that broke it. That includes history: when a phase creates a law group, every country gets its `[default]` 1946 law in that phase (spec §5.5), and phase 12 only tunes it.

**Waiting for a run does not stop the work.** A phase whose build, launch and review are complete but whose observer checkpoint has not returned gets the status `checkpoint pending`, and the next phase may start. Don't run more than two phases ahead of an unreturned checkpoint: its whole purpose is to find a broken economy while only one system has changed.

### 5.2 Git

- **Branch.** The rebuild is on `full-economy-rebuild` (on Forge, in a worktree for it).
- **Commits.** The plan folder is still untracked when the build starts: commit it first. Then commit after every coherent step with a message that names the phase, for example `econ rebuild P1: mining goods and building groups`. Commit V0's regenerated guide reference by itself: it is a change to a shared guide and should be able to land alone (`AGENTS.md` working rule 8).
- **Don't push**, open pull requests or queue the branch. Run `python -I .claude/tools/privacy_check.py` before the user is asked to push anything.
- **Following `CWP2`.** At each phase boundary merge the latest `origin/CWP2`. Merge, don't rebase: `PROGRESS.md` and the run requests record commit hashes. When a merge changes `common/history/buildings` or `map_data/state_regions`, the pristine commit of the history chain moves to the merged state and the chain is rerun (§5.5); don't resolve generated files by hand.
- **Other threads' folders.** The rebuild writes to laws and institutions, technology, history, state regions and defines. List the shared files each phase touched in `PROGRESS.md`. Files with one writer at a time (`common/on_actions`, `zz_vanilla_*.txt`, shared localization, `.metadata/metadata.json`) are edited by the main session only, and the rebuild's own hooks and text go in its own `cwp_econ_`, `cwp_mine_`, `cwp_agri_` files wherever the folder allows it.

### 5.3 Sub-agents

You are asked to use them, as the "Sub-agents" section of root `CLAUDE.md` describes: inventories and bulk name checks (`Explore`), batches of near-identical objects such as the mine or provider production methods (`general-purpose`, one writer per file, committed tree first), the design drafts of §3, and the review of each phase, which is required and which you do not do yourself. Brief each one completely: it knows nothing of this conversation. A report is a lead; check it before building on it.

Give the reviewer the phase's goal, the spec sections, the diff (`git diff <phase start>..HEAD`) and the rules, not your verdict, and tell it not to edit. Ask it specifically for: scopes, references that don't resolve, missing text, numbers written inline, Module A keys outside `cwp_agri_` files before phase 7, optional-module keys outside their module, a date deciding an outcome, and invented terms in player-facing text.

For a call that stays ambiguous after you have read the sources, `AGENTS.md` working rule 5 applies: ask the advisor thread first where one is reachable (`docs/agents/advisor.md`), and carry on with your preferred option if the step can be undone.

### 5.4 Design rules that bind the content

These come from `AGENTS.md` and apply to every decision, event, journal entry, button and tooltip the rebuild adds.

- **The simulation decides, not the calendar.** Famines, housing crashes, deposit finds, land loss, climate effects, megaproject setbacks and the middle-income trap arise from prices, coverage, soil, emissions and the player's choices. A date may gate what is possible, never what happens.
- **Deviations must be legible.** When the rebuild makes a state poor, hungry or declining, the player can see why: coverage and reach in the tooltip, the cause of land loss named five years ahead, the stage label's inputs shown.
- **Journal entries need variety, and play stays diegetic.** The megaproject stages (a decision, then a three-stage bar) and the state buttons for surveys, campaigns and frontier projects are agreed design and stand. The optional journal entries of FP §40 and anything else you add use the shape that fits (condition lists, a mission confirmed by a button, a bar only where gradual pressure is the story), per `docs/agents/je-design-patterns.md`. The player acts through laws, buildings and funding, not through buttons alone.
- **Established terms** in every name and line the player reads: Green Revolution, Virgin Lands, import substitution, resource nationalism, middle-income trap, remittances. Where no term exists, describe the thing plainly.
- **Real choices** in popup events; one option only where the event records something that has already happened.
- **Facts are checked or marked.** Megaproject descriptions, history additions and anything about real firms, people or places: list what was not checked against a source.
- **Look at the screen.** Funding production methods, coverage tooltips, alerts, survey and campaign buttons, budget lines and megaproject bars are checked with in-game screenshots on Forge (`cwp-gui-batch`), within the lengths in `docs/agents/loc-style.md`.

### 5.5 The 1946 history and state regions are generated

`common/history/buildings` is rewritten by scripts several times: `conv_mines.py`, `conv_offices.py`, `conv_urban_center.py`, `gen_providers.py`, later the generators for irrigation, the informal sector and housing, and in phase 12 the GDP calibration. `conv_mines.py` also rewrites the resource caps in `map_data/state_regions`. A hand edit to a generated file is lost at the next run. So the files are always produced by one chain, from a pristine copy:

- **The driver.** Write one script in `docs/economy-rebuild/tools/` that exports the pristine copy from a named commit (`git archive`) and applies every step in order; add each new step to it. Record the pristine commit in `PROGRESS.md`. `gdp-calibration/build_history.py` already works this way for the calibration steps and is the model to follow.
- **Each step's other inputs are frozen.** The chain is rerun after the mod's databases have changed, so a step must not read the working tree for a value it needs from before the rebuild. A conversion that needs an old value (a removed good's cost, a building group's urbanization before the ×100) reads it from the pristine commit with `git show <commit>:<path>`.
- **Hand changes** go in as a step, or into the pristine source on a commit of their own. If another thread's history edit arrives with a `CWP2` merge, it is in the pristine copy and the chain carries it.
- **Every step prints totals** before and after (levels, jobs, ownership entries, world supply and demand of the goods it moves). Those printouts are the acceptance evidence.

**Calibration is phase 12** (R10-4). The GDP decisions of spec §2.2 are carried out there, on the rebuilt economy: the two prices, then 1946 building levels (L3), subsistence output (L1) and output per worker by production-method tier (L2). The tools are in `gdp-calibration/`: `model.py` reads the mod's goods, production methods and history, so extend it for the rebuild's new goods and buildings before trusting it; the planner (`plan_levels.py`) and the appliers become the last steps of the chain. Plan the factors on this branch; the numbers, proposals and removal lists in the GDP document and in `gdp-calibration/proposals/` were computed for the offline copy before the rebuild and are leads, not inputs. The path constants in those scripts point at the offline copy: turn them into arguments.

### 5.6 Testing

On Forge: `cwp-vic` for a launch and `cwp-vic errors` for the log, with `CWP_AGENT=econ-rebuild`; `cwp-runs` for observer runs, with `--thread econ-rebuild` (the benchmark thread already uses `econ`); `python -m tools.econ_bench` to compare a run with the benchmarks. Read `docs/agents/forge-testing.md` and `run-requests.md` before the first run.

**Checkpoints** are `measure` requests: this branch against its merge-base with `CWP2`, which is the default baseline, three runs per arm. Run `cwp-runs baselines` first, since runs that exist are reused. Arms are only compared on the same base, so after a `CWP2` merge the baseline is the new merge-base. One run is noise: never report a single run as a result. Requests test commits, never a dirty tree.

**Measuring the success criteria** needs tooling that doesn't exist yet. `tools/econ_bench` has no sector for the new building groups and extracts neither employment shares, Urban Center levels nor coverage, and FP §2.3 and §45.1 are stated in those terms. It also sums institution levels, three of which the rebuild removes (§5.8). Extend it in phase 0 for the baseline and again in phases 2 and 4. FP §45.1 asks for runs to 1990 and one to 2046; if runs on Forge can't reach those years, report how far they get, judge the criteria on the years reached, and put the gap to the user.

**The verification tests** V0 to V19 (spec §4.2) decide the architecture. Commit each as a throwaway test on a scratch branch, never on the rebuild branch, and write a result line in `PROGRESS.md` with the fallback taken if it failed. Several need more than a read of the log:

| Test | Needs | Phases that wait for it |
|---|---|---|
| V1 threshold modifier of either sign | A launch and a console check | 2 (group values), 4 (the urbanization pass) |
| V2 goods reads as values | A launch | 4 |
| V3 government-funded building with no output | A launch and a month of play | 2 |
| V7 `add_arable_land` in saves | A save and reload | 7c |
| V8 gold minting | A 1946 save | 1 (the bullion or market PMG) |
| V17 local public-service goods | Throwaway providers and some years of AI play | 3 |
| V18 scripted PM stays set for the AI | A year of AI play | 1 (exploration, bullion), 2 (funding steps), 7b (drainage) |
| V19 `levels_per_mesh` | A map screenshot (`cwp-gui-batch`) | 2 |

These eight come before anything is built on them (spec §8 phase 0). The rest are run in the phase that needs them.

**Where the tools of Forge are missing** (a Windows session): don't launch the game yourself and don't build on an unverified architecture test. Do the work that doesn't depend on one (the inventory, the conversion scripts with their dry-run printouts, database objects, text), mark it `untested in game` in `PROGRESS.md`, and tell the user which launches you need and what to look for in each; the user may run a debug launch and hand you the log.

### 5.7 Scale and speed

The mod's 1946 start already holds several times vanilla's building levels and ownership entries, and a crash on Windows was traced to memory exhaustion at that scale. The rebuild adds providers to every state, then irrigation, housing and the informal sector. So:

- Generated history uses as few entries as the design allows: one ownership entry per building per state unless the law requires a split.
- Count ownership entries and distinct buildings before and after every generator and log the numbers.
- Watch `rss_mb` in observer runs. Memory that keeps rising is a regression even when speed holds.
- The scripted passes follow FP §43: nothing loops over pops or goods monthly except the few coverage reads, and the quarterly urbanization pass takes a third of the states each month and skips a state whose workforce and production moved less than 1%.

### 5.8 Removals

The design removes keys: the institutions `institution_health_system`, `institution_schools` and `institution_police`; the goods `iron`, `copper`, `lead`, `bauxite`, `sulfur` and `media`; six mine building groups with their buildings, production methods and groups; `popneed_media`; three Urban Center production method groups with their methods.

**The user's word is given for all of them, and for any other removal the plan calls for** (R10-3). Root `CLAUDE.md` rule 10 is satisfied for the rebuild: remove them in their phase without asking. A removal the plan does not call for still needs the user.

What stays is the care that makes a removal safe:

1. Convert every reference first, then run `conv_refs_report.py`. It must cover the vanilla game folder as well as the mod (crash-fix rule R6): vanilla files in folders the mod does not replace still name institutions, old mine buildings and old goods.
2. A vanilla reference is neutralised, never left dangling. A `REPLACE:` stub in the matching `zz_vanilla_*.txt` needs no permission (main session only, above the generated-block markers). A reference that can only be cured by a new same-name overwrite of a vanilla file is a change to the override structure, not a removal: collect those and ask (§8).
3. Record each removal in `PROGRESS.md` with its reference count before conversion and the empty report after.

**The institutions.** `docs/agents/areas/institutions.md` describes a later design in which institutions are state capacity and every level grants authority. The user has decided that the rebuild's removal of the health, schools and police institutions goes ahead regardless; don't reopen it. Do read that file before phase 2, so you know what the three institutions currently give (authority among other things) and can list in `PROGRESS.md` what the removal takes away that the new public services don't replace. The other thirteen institutions are not touched. In the same phase, update `docs/agents/areas/institutions.md` and the institution sum in `tools/econ_bench` (`AGENTS.md` working rule 7).

## 6. Phases on this branch

Spec §8 and FP §44 hold the content and acceptance checks of each phase. This table fixes the order and what round 10 and this repo change.

| Phase | Work | Changed from the spec |
|---|---|---|
| 0 | Commit the plan folder; regenerate the reference for 1.15.2 (V0); inventory, including the vanilla references of §5.8; the history chain's driver; `tools/econ_bench` extended and the baseline requested; the eight architecture tests | The driver, the tooling and the vanilla inventory are new |
| 1 | Mining | – |
| 2 | Core foundations | – |
| 3 | Providers and the university | Plus the barracks and administration security PMG (§3) |
| 4 | Scripted passes | – |
| 5 | Services split | – |
| 6 | Rural mechanics | – |
| 7a to 7g | Module A | Built without waiting (R10-1). Read `docs/agents/areas/arable-land.md` first |
| 8 | Manufacturing | – |
| 9 | Research and companies | – |
| 10 | Politics, AI, interface | For the core, mining and Module A. Each optional module brings its own |
| 11 | Informal Economy | Was "Housing and Informal Economy" |
| 12 | 1946 history and calibration | All of the calibration is here (R10-4, §5.5) |
| 13 | Housing, then recalibration of what it moved | New (R10-2) |

Observer checkpoints after phases 1, 4, 5, 6, 7, 8, 9, 12 and 13. Phases 8 and 9 are added to the spec's list because business-service inputs for all industry and the new era costs are each a large shock.

## 7. `PROGRESS.md`

The conversation is summarized when it grows long and ends when the session does; the next session knows only what is in this file and in git. Update it after every step, not at the end of a session, so that losing the context at any moment costs nothing.

It holds: the phase table with status and the commit that completed each phase; the verification results; the pristine commit and the chain's step list; the baselines and run ids; `[default]` choices; open questions; removals made; shared files touched; what is untested in game; unchecked facts; and a short session log (date, what was done, what comes next). Write each entry so that someone who has read nothing else can act on it: paths, keys, commands and numbers, not "continued the mining work".

## 8. When to stop and ask

Ask the user, and work on something independent meanwhile, when:

- an architecture test fails and so does its fallback in spec §4.2;
- a locked decision turns out not to be buildable, or the spec and FP disagree on something that can't be undone;
- the work needs a `replace_paths` change, a new same-name overwrite of a vanilla file, or anything against the "Do-not-overwrite rules" of `docs/agents/rebuild-crash-fix.md`;
- something would have to be removed that the plan does not remove;
- a calibration target can't be reached without redesigning a system;
- the performance or memory budget can't be met.

Everything else that can be undone, decide, record as `[default]` and report. Collect questions in `PROGRESS.md` and put them to the user together. A session ends when every remaining step waits on the user or on a run that has not returned, not when a phase ends.
