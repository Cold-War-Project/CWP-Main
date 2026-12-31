# Reference map for agents

Lookup tables moved out of `CLAUDE.md` on 2026-12-18, so they are read only when needed. `CLAUDE.md` keeps the rules; this page says where things are.

## Paths

Linux (Steam defaults; the maintainers' test machine "Forge" uses these) and Windows. A session without a game install (a cloud clone) has neither: its clone is the mod root (see `AGENTS.md`, "Vanilla files without a game install").

| What | Linux | Windows |
|---|---|---|
| This mod (working dir) | your clone, linked into the game's `mod` folder (maintainers on Forge: `~/forge/worktrees/<area>`) | `Documents/Paradox Interactive/Victoria 3/mod/Cold War Project - Rebuild` |
| Vanilla game files (READ ONLY) | `~/.steam/steam/steamapps/common/Victoria 3/game` | `<Steam library>/steamapps/common/Victoria 3/game` |
| Game logs | `~/.local/share/Paradox Interactive/Victoria 3/logs/` | `Documents/Paradox Interactive/Victoria 3/logs/` |
| Backups | git: commit before bulk edits | git: commit first; a mod folder outside git: `Documents/Paradox Interactive/Victoria 3/_cold_war_backups/<yyyy-mm-dd>_<label>/` |

Other paths are relative to the mod root:

| What | Where |
|---|---|
| Area guides (auto-loaded by path) | `.claude/rules/*.md` |
| Generated vanilla references | `.claude/reference/*.md` (regenerate with `python .claude/tools/vanilla_census.py`) |
| Modding guide: **how to write** script (16 chapters, engine reference, tools) | `Claude-Vic3-Modding-Guide/` in the mod root, entry point `README.md` |
| Content design guide: **what to build** for a historical topic (11 chapters, vanilla models, templates, example mod) | `Claude-Vic3-Content-Design-Guide/` in the mod root, entry point `README.md` |
| `script_docs` output that the modding guide's reference is built from | `<user folder>/docs/*.log` (Windows: `Documents/Paradox Interactive/Victoria 3/docs/`) |

## Folders under `replace_paths`

The live list is `replace_paths` in `.metadata/metadata.json`; `check_doc_facts.py` keeps this copy in step with it.

Currently replaced:

- `common/`: achievements, ai_strategies, building_groups, buildings, buy_packages, character_templates, combat_unit_groups, combat_unit_types, company_types, country_creation, country_definitions, cultures, dynamic_country_names, goods, government_types, ideologies, institutions, interest_groups, law_groups, laws, objective_subgoals, objectives, parties, pop_needs, pop_types, power_bloc_names, prestige_goods, production_method_groups, production_methods, ship_groups, ship_modification_slots, ship_modifications, ship_name_definitions, ship_types, technology
- `common/history/`: ai, buildings, characters, conscription, countries, cultures, diplomacy, diplomatic_plays, global, governments, lobbies, military_deployments, military_formations, political_movements, pops, population, power_blocs, production_methods, states, trade, treaties
- `gfx/`: map/army_dioramas, map/fleet_dioramas, map/fleet_entities, map/front_entities, map/spline_network/military_route_graphics, map/spline_network/route_graphics, portraits/portrait_animations, portraits/portrait_modifiers
- `map_data`, `map_data/state_regions`

Check the live list in `metadata.json` before relying on this copy.

## Guide lookups

The content design guide's worked example mod is `Claude-Vic3-Content-Design-Guide/examples/great_stink/`.

Paths in the first block are relative to `Claude-Vic3-Modding-Guide/`, in the second to `Claude-Vic3-Content-Design-Guide/`.

| Need | Open |
|---|---|
| Does this effect or trigger exist, in which scopes, with which parameters | Grep `^## <name>$` in `reference/effects.md` or `reference/triggers.md` |
| A list iterator (`any_` / `every_` / `random_` / `ordered_`) | `reference/iterators.md`, scripted ones in `reference/vanilla/scripted_lists.md` |
| A scope link, a `prefix:key` lookup, a scope the code saves | `reference/event_targets.md` |
| Everything that can be done or checked in one scope | `reference/index_by_scope.md` (`^## state$`) |
| A modifier type | `reference/modifier_types_static.md`, then `modifier_types_dynamic.md` and `modifier_types_potential.txt` |
| An on_action: when it fires, root, saved scopes | `reference/on_actions.md`, `reference/vanilla/on_action_scopes.md` |
| A vanilla scripted effect, scripted trigger or script value and its `$PARAMETERS$` | `reference/vanilla/scripted_effects.md`, `scripted_triggers.md`, `script_values.md` |
| A custom localization key | `reference/custom_localization.md` |
| The format doc Paradox ships for an object type | `reference/vanilla/shipped_docs.md` (index), then that `.md` in the vanilla folder |
| An icon, event video, sound, text icon or text style name | `reference/vanilla/assets.md` |
| Load order and which folders accept `INJECT:` / `REPLACE:` | `reference/wiki/override_keywords.md` |
| Console commands to test a change | `reference/wiki/console_commands.md`, chapter `14-debugging-and-validation.md` |
| A known mistake, or a line in Paradox's own docs that is wrong | `15-pitfalls-and-doc-errata.md` |
| A worked pattern to copy | `16-recipes.md` |

| Need | Open |
|---|---|
| Journal entry, event, button, bar or decision: which one, and in what shape | `02-choosing-the-tools.md` |
| Which triggers read a historical phenomenon and which effects change it | `03-history-to-mechanics.md` |
| A vanilla journal entry, decision, button or bar of the same shape to model on | `reference/generated/vanilla_journal_entries.md`, `vanilla_decisions_buttons_bars.md` |
| How large a modifier or payment, and how long it lasts | `07-modifiers-and-rewards.md`, `reference/generated/modifier_magnitudes.md` |
| Event picture and icon | `05-events.md`, `reference/generated/event_media.md` |
| Text length and voice | `08-writing-localization.md` |
| Who gets the content, when, what the AI does, what breaks it | `09-gating-ai-and-robustness.md` |
| Gates before hand-over | `11-checklists.md` |
| Copy-ready blocks | `templates/snippets.md` |

The generated reference files are large (`triggers.md` is 200 KB, the modifier lists 560 KB together, `database_keys.md` 150 KB). Search them with Grep and read the matching entry; do not read them whole.

`.claude/reference/` stays in use beside them: `vanilla-fields.md` is the only per-folder field census, and `debugging.md` holds this mod's log triage and the list of log lines to ignore.

## Guide tools

Run from the mod root. All are standard-library Python.

| Command | Use here |
|---|---|
| `python ".claude/tools/check_mod.py" <paths>` | The standard static check, written for this mod (knows the no-BOM files and the `replace` localization folder). |
| `python3 .claude/tools/check_bar_tooltips.py` | A button, event option, decision or diplomatic action that moves a journal entry's bar, now or each month, needs a tooltip with the bar's name and the amount. Reviewed exceptions: `.claude/tools/bar_tooltips_allow.txt` |
| `python3 .claude/tools/check_tooltip_voice.py` | Tooltips in the active voice: flags likely passives, "while in force" and vague verbs without a number. Reviewed exceptions: `.claude/tools/tooltip_voice_allow.txt` |
| `python3 .claude/tools/check_loc.py` | Every localization key the mod uses must have English text, from the mod or from vanilla: names the engine builds from object keys, script fields, custom localization, modifier types, hub names, keys inside texts and gui files. Also finds data functions vanilla never uses (a misspelled `[SCOPE.x]` call). Runs on every pull request (`.github/workflows/localization.yml`). Needs no game install: what it needs to know of vanilla's keys is in `vanilla_loc.bin`, mostly as hashes. A key no player can ever see goes in `loc_allow.txt` with its reason. |
| `python3 .claude/tools/check_variables.py [--fix]` | The game's "set but never used" and "used but never set" lines for variables and flags, found without a launch. Names that nothing reads or sets are faults or leftovers; it also reports windows and texts that read a variable nothing sets. What a window or a text reads goes into a register that never runs: run `--fix` after adding such a variable and after merging. Other intended cases, with the reason: `.claude/tools/variables_kept.tsv` |
| `python3 .claude/tools/check_icons.py [--unused]` | Every building, company type, law and institution must have its own picture, made for the mod and with its source recorded. Lists what is missing, still from vanilla or shared. Run after adding one; how to make the picture: `tools/icon_art/README.md`. |
| `python3 .claude/tools/check_modifiers.py [--money]` | Effects that add two or more modifiers to the same object for the same time; they should be one (`je-design-patterns.md`, "One modifier"). Warnings only; `check_mod.py` runs it too. `--money` lists the pairs left alone because one is scaled by a multiplier. |
| `python3 .claude/tools/check_doc_facts.py [--fix]` | Recomputes the facts the guides state (counts, empty replaced folders, the `replace_paths` list above) and flags the stale ones. Run before queuing. Not in CI yet (`.claude/tools/ci/doc-facts.yml` waits to be copied to `.github/workflows/`). |
| `python3 .claude/tools/event_pictures.py` | Event pictures against the region and era catalogue: names, missing files, faulty `event_image` blocks. `--fix` renames pictures in branches made before 28 December 2026. |
| `python "Claude-Vic3-Content-Design-Guide/tools/check_content.py" .` | Cross-references content: modifiers, events, buttons, bars, variables, text keys. On the whole mod it prints about 10,000 lines, nearly all from the stubbed vanilla events and journal entries the mod carries. Filter the output to the prefix or event namespace being built, e.g. pipe it through `grep cwp_berlin`. |
| `python "Claude-Vic3-Modding-Guide/tools/check_mod.py" .` | Adds `metadata.json` and folder-layout checks. Expect false positives: duplicate keys in `localization/english/replace/` (intended), the three no-BOM files, empty metadata fields. |
| `python "Claude-Vic3-Modding-Guide/tools/add_bom.py" <files>` | Adds a BOM to new `.txt` / `.yml` files, which the Write tool cannot do. **Named files only**, see rule 4. `--check` only reports. |
| `build_reference.py`, `build_vanilla_reference.py` (modding guide), `build_design_reference.py` (content guide), `.claude/tools/vanilla_census.py` | Regenerate the references after a game patch. `build_reference.py` needs fresh `script_docs` output first (console command, in debug mode). |

## Area guides index

The third column names the chapters that go deeper than the area guide: **M** = `Claude-Vic3-Modding-Guide/`, **C** = `Claude-Vic3-Content-Design-Guide/`, by chapter number. The area guide still comes first, because it holds what is specific to this mod.

| Guide (`.claude/rules/`) | Covers | Deeper chapter |
|---|---|---|
| `script-language.md` | Syntax, scopes, prefixes, triggers, effects, variables, script values, scripted triggers/effects/lists | M 02 to 06 |
| `modifiers.md` | `static_modifiers`, `modifier_type_definitions`, how modifier names are built, `scripted_modifiers` | M 07; C 07 |
| `events.md` | `events/`, `common/on_actions` | M 08, 09; C 05 |
| `localization.md` | `localization/`, concepts, data functions, `customizable_localization`, `game_concepts`, effect/trigger loc | M 12; C 08 |
| `economy.md` | goods, buildings, building_groups, production methods and groups, pop_needs, buy_packages, pop_types, companies, prestige goods | M 11 (economy objects) |
| `technology.md` | `common/technology` eras and technologies | M 11 (technologies) |
| `politics.md` | laws, law_groups, amendments, institutions, interest groups and traits, ideologies, parties, movements, lobbies, government types, legitimacy, social classes, acceptance, decrees | M 11 (politics objects) |
| `countries-cultures.md` | country definitions/types/ranks, cultures, religions, discrimination traits, formation/release, dynamic names, flags, coats of arms | M 11 (countries; culture, religion) |
| `history.md` | `common/history/*` start-date setup | M 11 (history setup) |
| `map.md` | `map_data`, state regions, strategic/geographic regions, terrain, state traits, straits, harvest conditions | M 11 (state regions), 13 |
| `military.md` | combat units, mobilization, commanders, battle conditions, ships, naval missions, formations | M 11 (folder map only) |
| `diplomacy.md` | diplomatic actions/plays/catalysts, treaty articles, war goals, subject types, power blocs, interest tiers | M 11 (folder map only) |
| `characters.md` | character templates, traits, roles, interactions, DNA, ethnicities, portraits | M 11 (characters) |
| `journal-and-content.md` | journal entries, scripted buttons/progress bars/GUIs, decisions, objectives, achievements, tutorials, game rules | M 10; C 02, 04, 06, 09 |
| `ai.md` | AI strategies, regional objectives, `ai_*` weights across databases | C 05, 09 (AI in events, buttons and journal entries only) |
| `gui-gfx.md` | `gui/`, `gfx/`, icons, map graphics, themes, music and sound | M 13 |
| `defines-and-misc.md` | defines, messages, alerts, named colors, labels, map mode defaults, scripted tests | M 06 (defines), 14 |

On-demand references in `.claude/reference/`: `debugging.md` (log triage, console, validation), `vanilla-fields.md` (every field vanilla uses per folder), `vanilla-script-tokens.md` (prefixes, iterators, trigger/effect names seen in vanilla), `vanilla-on-actions.md` (every code-fired on_action with its scopes), `vanilla-gene-templates.txt` (portrait gene templates and their men's pieces, read by `check_portraits.py`).

