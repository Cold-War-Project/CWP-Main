# Cold War Project - Rebuild (Victoria 3 mod)

Total-overhaul mod for **Victoria 3 1.15.3** (built on 1.15.1; the guides' [GAME] and [STATS] marks still refer to 1.15.1). Campaign runs **1946.1.1 to 2046.1.1** (`common/defines/cwp_defines.txt`). Almost every vanilla database is replaced with Cold War content: own goods, buildings, production methods, laws, technologies (eras `era_1`..`era_12`), countries, cultures, combat units, ships, history.

`AGENTS.md` (imported below) covers how agents work here: branches, testing, design rules. [`docs/agents/README.md`](docs/agents/README.md) says which further doc to read for which task; read only those. Paths, lookup tables and the area-guide index are in [`docs/agents/reference-map.md`](docs/agents/reference-map.md). This file holds the rules for writing mod script.

@AGENTS.md

## Paths

Paths are relative to the mod root. The vanilla game folder (read only) and the logs folder for Windows and Linux are in the reference map. Area guides in `.claude/rules/*.md` load automatically for the folders they cover.

`error.log` rotates by size (about 512 KB) into `error.1.log` .. `error.5.log` within one session, and only five rotations are kept, so a noisy launch loses its earliest (load-time) lines. Read a session oldest first.

## Rules that apply to every task

1. **Never edit vanilla.** Anything under the Steam folder is reference only. All changes go in this mod.
2. **Verify, do not recall.** Before using any key, trigger, effect, modifier, scope link or data function, confirm it exists in 1.15. Where to look depends on what the name is:
   - **Engine names** (effects, triggers, iterators, scope links, modifier types, on_actions, custom localization): `Claude-Vic3-Modding-Guide/reference/`, built from the game's own `script_docs` output. It also gives the scopes each name works in, which is the most common source of errors. Which file answers which question: [docs/agents/reference-map.md](docs/agents/reference-map.md), "Guide lookups".
   - **Database keys** (goods, buildings, laws, technologies, interest groups, tags, state regions...): grep **this mod**. Most vanilla databases are replaced, so a key that exists in vanilla usually does not exist here.
   - **Structure and fields of an object type**: a working entry in the mod, or `.claude/reference/vanilla-fields.md` (or the vanilla folder, if you have a game install).

   Paradox renames things between patches and memory of older versions is wrong often enough to matter. When vanilla's `.md` documentation and vanilla's `.txt` files disagree, the `.txt` files win (e.g. `buildings.md` still says `production_methods`, the files use `production_method_groups`).
3. **Read the guides first.** Each folder has a mod-specific guide in `.claude/rules/` (index in the reference map). It loads automatically when a matching file is read; when creating a file in a folder you have not read from yet, open the guide yourself. When that guide does not answer the question, open the matching chapter of the modding guide (same index). For content about a historical topic, follow the content design guide before writing any script.
4. **Encoding.** `.txt`, `.yml`, `.gui` files are UTF-8 **with BOM** (`EF BB BF`). Keep each file's existing line endings (most files are LF; a few, such as three `common/history` files, are CRLF: check with `file`). Tabs for indentation. PowerShell's `WriteAllText` with a no-BOM encoding strips the BOM: re-add it. Four files have no BOM on purpose and stay that way: the two in `common/coat_of_arms/template_lists/`, the generated `map_data/province_terrains.txt`, and the generated `gui/budget_panel.gui` (vanilla's has none). `.metadata/metadata.json` is plain JSON without BOM. The modding guide's `add_bom.py` does not know about those four files: give it the files you created, never the mod root.
5. **Every key needs its other halves.** A new object usually needs: localization (`localization/english/cwp/...`), an icon path that exists, and every reference it makes (technology, building, goods, law...) must resolve to something defined in the mod, not in vanilla.
6. **No Victorian leftovers.** References to vanilla-only content (1836 countries, journal entries, techs, buildings, laws, DLC flavour) are removed or remapped to mod content, not kept alive.
7. **Clean error.log is the acceptance test for a release.** Changes are collected and launched together (`AGENTS.md`, "Game testing"), so hand yours over with the static checks passed and marked untested in game. See `.claude/reference/debugging.md` for the triage workflow and the list of engine-side lines to ignore.
8. **Back up before bulk edits** (more than a handful of files, or any scripted rewrite): in git, commit first; in a mod folder outside git, copy into `_cold_war_backups/`. Make bulk-edit scripts rerunnable and keep them in the scratchpad, not in the mod.
9. **Binary map files are off limits** (`provinces.png`, `heightmap.*`, `rivers.png`, `nodes.dat`, `*.bin`). They are edited in the in-game map editor, which a map project approved by the maintainers may do. Text map data is fine.
10. **Delete an entry or file together with everything that references it** (list entries, loc, history, on_actions): grep the key first, and name the deletion in your report. If vanilla or the engine may still reference the key, stub it instead (`docs/agents/rebuild-crash-fix.md`, R6). Content already committed to git can be restored, so deleting it needs no approval. Dropping a whole feature is the maintainers' decision (`AGENTS.md`, working rule 4), and in a mod folder outside git, ask first.

## How this mod overrides vanilla

Three mechanisms, in order of preference:

**A. `replace_paths` (in `.metadata/metadata.json`).** Vanilla files in a listed folder are not loaded at all, so the mod must define everything that folder needs, and database keywords must not be used there (nothing exists to replace). Nearly every database under `common/` is replaced, as are most of `common/history/`, some map and portrait `gfx/`, and `map_data`. Read the live list in `metadata.json` (a copy is in the reference map). Do not add a path without a maintainer's agreement, because it deletes all vanilla content of that folder at once.

**B. Database keywords** in folders that are not replaced. Written as a prefix on the entry key, at top level of a file:

| Keyword | Meaning |
|---|---|
| `REPLACE:key = { }` | Replace a vanilla entry entirely. Errors if `key` does not exist. |
| `TRY_REPLACE:key = { }` | Replace if it exists, otherwise do nothing. |
| `REPLACE_OR_CREATE:key = { }` | Replace if it exists, otherwise create. |
| `INJECT:key = { }` / `TRY_INJECT:` / `INJECT_OR_CREATE:` | Merge the given fields into the existing entry. Not used in this mod so far; test in game before relying on one. |

Mod convention: vanilla fixes live in `zz_vanilla_<topic>.txt` (the `zz_` prefix makes them load after vanilla's `00_` files). Hand-written overrides sit at the top; machine-generated blocks follow marker comments such as `# ---- generated error-cleanup overrides`. Add new hand-written overrides **above** the markers.

Keyword gotchas already paid for:
- A script value must be replaced as a block: `REPLACE:name = { value = 0 }`. `REPLACE:name = 0` logs a "Feeding data into an event target link" error.
- `REPLACE` stops the replaced entry's references from being validated, but the "variable used but never set / set but never used" checker still reads the original vanilla text. Only a same-name file overwrite (or `replace_paths`) removes those lines.
- Load-time "Failed to read key reference" noise comes from vanilla text being parsed before the replace applies; same cure.
- Not every folder supports keywords. `common/ai_ship_categories` does not, and there the **first** loaded duplicate wins, not the last. `Claude-Vic3-Modding-Guide/reference/wiki/override_keywords.md` lists the folders reported to support them (wiki, verified for 1.13, so test one entry before relying on it).
- Events and on_actions have no keywords at all.

**C. Same-name file overwrite.** A mod file with the same relative path as a vanilla file replaces that whole file. Use it only when A and B cannot do the job: events, on_actions, folders without keyword support, and the checker noise above. Start such files with a `# Cold War Project: same-name overwrite ...` header line, and keep every vanilla key the engine or other vanilla files still reference (stub it instead of deleting it). An overwrite silently hides whatever Paradox adds to that file in later patches, so re-diff overwrites against vanilla after each game update.

Naming: new mod-only files are prefixed `cwp_`; files in `replace_paths` folders mostly keep vanilla-style numbered names (`01_industry.txt`). Follow what the folder already does.

## Workflow

1. Sort the task. **Technical**: fix something, add or change a database object, clear log lines. **Content**: journal entries, events, decisions, scripted buttons, progress bars and their text about a historical topic. A content task starts with the content design guide's workflow (research brief, shape, outcomes, sizes, gating) and only then reaches step 2.
2. Find the mod file(s) and the equivalent vanilla model (in the cloud, from the generated references) for the area; read the area guide, and the modding guide chapter behind it when more depth is needed.
3. Copy structure from a working example in the mod (or vanilla), then change content. Do not invent structure.
4. Look up every engine name you write (rule 2) as you write it, not afterwards.
5. After editing, run `python ".claude/tools/check_mod.py" <paths you touched>` (BOM, brace balance, loc syntax, duplicate keys), then check by hand that every new key has loc and every referenced key exists in the mod (`Grep` it). For content, also run the content checker (below).
6. Hand the branch over for the next combined game test (`AGENTS.md`, "Game testing"). If you have the game, launch it, read `logs/error.log` and fix what the change introduced. Until a launch has run, say plainly that the change is untested in game, and name anything that rests on a guide statement marked [WIKI] or [VERIFY].
7. Before reporting or queuing the work, have an independent subagent review it (`AGENTS.md` working rule 6).

Research, bulk lookups, log triage and batch edits can be handed to sub-agents at any of these steps; the review cannot be skipped. See "Sub-agents".

## Guide folders

Two general Victoria 3 guides sit in the mod root. They complement the mod-specific guides in `.claude/rules/`: the rules say how *this mod* does things, the guide folders say how *the game* works and how good content is designed. Neither is loaded automatically. Open the README of a guide the first time a session needs it, then only the chapter or reference file for the task.

- `Claude-Vic3-Modding-Guide/` answers "how do I write it": syntax, scopes, every trigger and effect, modifiers, events, on_actions, localization, debugging, pitfalls, recipes.
- `Claude-Vic3-Content-Design-Guide/` answers "what should I build and why": which journal entry shape, how many events, how large a modifier, how the text should read, how to gate it and keep the AI safe. Use it whenever the user asks for content *about* something. Its README has the workflow and ten rules; `templates/design-brief.md` is the brief.

The generated reference files are large (`triggers.md` is 200 KB, the modifier lists 560 KB together). Grep them and read the matching entry; do not read them whole. Which file answers which question is in the reference map.

Checks to run from the mod root (standard-library Python; the full tool list is in the reference map):

- `python3 .claude/tools/check_mod.py <paths>`: BOM, brace balance, loc syntax, duplicate keys. Knows the no-BOM files.
- `python3 .claude/tools/check_loc.py`: every key the mod uses has English text. Whole mod, a few seconds. Must pass on every pull request.
- `python3 .claude/tools/check_bar_tooltips.py`: every button, event option and decision that moves a journal entry's bar has a tooltip that names the bar and the amount. Must pass on every pull request.
- `python3 .claude/tools/check_tooltip_voice.py`: no tooltip uses the passive voice, "while in force" or a vague verb without a number (rule: `docs/agents/loc-style.md`). Must pass on every pull request.
- `python3 Claude-Vic3-Content-Design-Guide/tools/check_content.py . | grep <your prefix>`: cross-references content. Unfiltered it prints about 10,000 lines from stubbed vanilla content.
- `python3 Claude-Vic3-Modding-Guide/tools/add_bom.py <files>`: adds a BOM to new files, which the Write tool cannot do. Named files only (rule 4).
- `python3 .claude/tools/check_doc_facts.py [--fix]`: flags stale facts in the agent docs. Run it before queuing.

### Trust marks

Both guides mark their statements. In order of trust: **[GAME]** (checked in the 1.15.1 files), **[DOCS]** (from `script_docs`), **[WIKI x.y]** (wiki, last verified for that version), **[VERIFY]** (unconfirmed). The content guide adds **[STATS]** (counted from vanilla: what vanilla does, not an engine rule) and **[ADVICE]** (design judgement, which a stated preference of the user overrides). Nothing in either guide was run in the game.

When the game, the error.log or a vanilla file proves a guide wrong, correct the chapter so the mistake is not repeated. Facts about the engine go in the guide; facts about how this mod does things go in `.claude/rules/`.

### Where this mod differs from the guides

The guides were written for a small add-on mod on top of vanilla, without sight of this mod. This file and `.claude/rules/` win wherever they disagree:

| The guides say | In this mod |
|---|---|
| Change as little vanilla as possible; override single objects with `INJECT:` / `REPLACE:` | Total overhaul. Use mechanisms A, B, C in "How this mod overrides vanilla". |
| `replace_paths` is [VERIFY] | In daily use here and working. |
| Check database keys in `reference/vanilla/database_keys.md` | For every folder under `replace_paths` those keys do not exist. Grep the mod. The file is still right for folders the mod does not replace, and it is a quick way to recognise a Victorian leftover (rule 6). |
| Concrete names in `modifier_types_dynamic.md` and `modifier_types_potential.txt` | Generated from vanilla's goods, buildings, pop types and laws. The naming patterns hold (modding guide chapter 07), the concrete names follow the mod's keys: `goods_input_computers_add` is valid here and absent from both files. Confirm such a name by grepping the mod for an existing use or for the key it is built from. |
| Vanilla scripted effects, triggers and script values can be called | Many are overwritten or stubbed here. Check the mod's `common/scripted_effects`, `scripted_triggers` and `script_values` for the mod's version before calling one. |
| Use a vanilla journal entry or event as the model | As a model of structure only. Its laws, techs, tags, buildings and flavour are Victorian and must not be carried over (rule 6). |
| Campaign 1836 to 1936, Victorian period voice | 1946 to 2046, eras `era_1`..`era_12` from the mod's `common/technology`. Date floors and ceilings, era-marker technologies and the voice of the text follow the Cold War decade concerned. |
| Example prefix `gs_`, text in `localization/english/gs_l_english.yml` | Prefix `cwp_` on every new key and file; text under `localization/english/cwp/<area>/`. |
| Vanilla value ranges set the size of rewards and costs | Start from them, then compare with a similar modifier already in the mod where one exists. |
| Historical events can be scripted to fire on their date | Never here. Outcomes come from simulation mechanics; journal entries steer but do not force; dates only gate what becomes possible. See "Core design rule" in `AGENTS.md`. |
| A progress bar is a good default for a journal entry | Use bars sparingly. Mix condition-list outcomes, missions with a confirming button and bars, and give each journal entry its own twist (`AGENTS.md`). |
| Never invent an attributed quotation or a historical fact | Applies with more force here: the mod's period has living people and well-documented events. Mark certainty, and tell the user which facts were not checked against a source. |

## Sub-agents

Sub-agents (the Agent tool) suit this mod's work: it means searching megabytes of reference and long logs, and a sub-agent returns the answer while the search stays out of the main conversation. Use a cheap model for rote lookups and scraping, a mid-tier model for routine research, edits and plan drafts, and the strongest model only for judging design and the final review of major content.

| Work | Agent type | What it returns |
|---|---|---|
| Bulk name checks: a list of effects, triggers, links or modifier types to confirm in the guide reference; file inventories; log or save scraping | `Explore` | Per name: exists or not, scopes, usage line, where found |
| Vanilla research: how vanilla builds a feature, a model of the same shape, every use of a key across vanilla or the mod | `Explore` | Paths with line numbers and the structure worth copying |
| Historical research for a content task (design guide step 2) | `general-purpose` | A research brief: facts with certainty marks, quotations with sources |
| error.log triage on a long log | `general-purpose` | Lines grouped by cause with counts, the mod file and line behind each, a proposed fix; lines on the ignore list in `.claude/reference/debugging.md` left out |
| Batch edits or building several independent objects, where each agent owns a separate set of files | `general-purpose` | The files written and what could not be verified |
| Design of genuinely major content (size L and up): two `Plan` agents drafting independently, then a judge. Required. | `Plan` (drafts), `general-purpose` told not to edit (judge) | Each draft: object list, file list, order of work, risks. The judge: which plan wins and why, scored against `AGENTS.md`'s design rules |
| A risky restructuring | `Plan` | Object list, file list, order of work, risks |
| Independent review of finished work before reporting or handing it over (required): scopes, key references, loc, the design rules, the checklists in content guide ch. 11 and modding guide ch. 14 | `general-purpose`, told not to edit | Findings with path and line, at most five nits |

The two required rows are the project's rule that no agent grades its own work (`AGENTS.md`, working rule 6). Brief the reviewer with the goal, the diff and the rules, not your conclusion, so it reads the work fresh. Planners for major content each get the same brief and do not see each other's drafts; the judge gets the brief and both drafts, unlabelled by author. One review round is enough unless the fixes were large (working rule 6).

Run independent agents in parallel, in one message, and normally no more than three at once, to hold down cost (more when a maintainer asks for a big push). Do the work directly when it is one or two searches, when the next step depends on having read the material yourself, or when it turns on a decision the user has to make.

**Brief every agent completely.** It starts with none of this conversation and may not have this file in view. Each prompt gives:

- the goal and what the result will be used for;
- absolute paths: the mod root (and the vanilla folder, if there is one);
- which files to read first: the `.claude/rules/` guide for the area, and the guide chapter or reference file by name;
- the rules that bind it: vanilla is read-only; engine names are looked up in the modding guide reference, database keys in the mod; `cwp_` prefix; BOM and line endings as rule 4;
- whether it may write, and if so exactly which files. Otherwise say "read-only: report, do not edit";
- the shape of the report, including a separate list of what it assumed or could not confirm.

**Writing is the risky part.** Commit before sub-agents edit and `git diff` what they changed.

- Back up first (rule 8) whenever sub-agents will edit.
- One writer per file. Files that many objects share are edited by the main session only: shared localization files, `zz_vanilla_*.txt`, `common/on_actions`, `.metadata/metadata.json`. Have the agents return the lines to add.
- Sub-agents do not delete files or entries (the main session does it, with the references: rule 10) and do not run `add_bom.py` on a folder.

**A report is a lead, not a result.** Before building on one, spot-check the names and keys it claims with a grep of your own. After agents have written files, run `check_mod.py` on everything they touched and read what they changed. Rules 5 and 7 remain the main session's responsibility, as does telling the user what is untested.

The `.claude/` folder, the two `Claude-Vic3-*` guide folders, `docs/`, `AGENTS.md` and this file are not read by the game. They are marked `export-ignore` in `.gitattributes`, so a `git archive` package leaves them out.
