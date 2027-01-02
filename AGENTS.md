# Cold War Project: agent entry point

Victoria 3 total conversion set 1946 to 2046, targeting game **1.15.3** (see [docs/agents/areas/vanilla-updates.md](docs/agents/areas/vanilla-updates.md)). Most development is done by agents; humans review and decide. [`docs/agents/plan.md`](docs/agents/plan.md) has the current status in one page.

**Project maintainers' own sessions** (Claude Code threads of the project, and the staging session on the test machine) also read [docs/agents/maintainers.md](docs/agents/maintainers.md) for the internal workflow. Everyone else can skip it.

## Ground truth

- **Base branch: `dev`**, the latest release (0.3.3). `CWP2` is an older line: do not start from it. Branch from `dev`, one coherent slice per branch, and keep up with it. Never push to `dev`, `next-patch`, `CWP2` or `master`; maintainers land the work.
- **Handing work over.** Push your branch (to a fork if you can't push here) and open a draft pull request against `dev`. In its description say what it changes, which shared files it touches (working rule 2), which screens need an in-game check, what is untested in game, and which independent review it had (working rule 6).
- **House rules for script are in [`CLAUDE.md`](CLAUDE.md)** and `.claude/rules/<area>.md`: never edit vanilla, verify every name against 1.15, BOM and line endings, `cwp_` prefix, every key needs its loc and references.
- **The rebuild fixed a crash to desktop.** Before changing override structure (`replace_paths`, `zz_vanilla_*.txt`, same-name overwrites), read [docs/agents/rebuild-crash-fix.md](docs/agents/rebuild-crash-fix.md).
- **Game testing.** Small changes are collected and tested in the game together when a release is being prepared, not one by one. A change is ready to hand over once you run the static checks (`check_mod.py`, `check_loc.py`, the content checker, `check_doc_facts.py`), say plainly that it is untested in game, and name what a launch must check. If you have the game, launching it yourself is welcome. The release test passes when a launch shows no new error.log lines over the baseline.
- **Look at the real GUI element.** Any change to something on screen (journal entry bars, status lines, tooltips, buttons, event windows, panels) needs an in-game screenshot before it is released, so nothing overflows, wraps badly or overlaps. Without a game install, name the screens to check when you hand the branch over and maintainers take the screenshots. Length limits for journal entry text: [docs/agents/loc-style.md](docs/agents/loc-style.md).
- **Nothing personal reaches GitHub.** The repo is public: no home paths, session links or trailers, tokens, emails or machine details in files or commit messages. Run `.claude/tools/privacy_setup.sh` once per clone, before the first commit: hooks then check every commit and push (CI backstops). See [docs/agents/privacy.md](docs/agents/privacy.md).
- **Vanilla files without a game install.** Use the generated references: `Claude-Vic3-Modding-Guide/reference/` (engine names, and `reference/vanilla/` for vanilla scripted effects, triggers and values), `Claude-Vic3-Content-Design-Guide/reference/generated/` (vanilla journal entries, decisions, modifier sizes) and `.claude/reference/` (fields, tokens, on_actions). If a question needs a vanilla file none of these covers, say so in your hand-over.
- **Python:** use `python3` if `python` is missing in your shell.

## Core design rule: the simulation decides, not the calendar

**Deviations must be legible.** The median run should track real history, because players like recognising and touching real situations. Deviations are not only allowed but necessary, provided they arise from the simulation and a player looking at the journal entries, map modes and world state thinks "yes, that makes sense". Thirty communist states is fine if the player can see why (the US is losing the struggle against revolutions, economically or militarily). When content can diverge, surface the cause.

**No "it is date X, so Y happens."** Every outcome comes from the simulation: progress bars, politics, economy, interest groups, characters, agitators, movements, wars, diplomacy. Journal entries may steer toward a historical outcome (make it more likely, reward pursuing it), but they **never force it**. Dates may gate when something becomes *possible* (an ideology from 1960, a technology era), never decide *what happens*. When porting content that forces an outcome by date, rework it into a mechanic and say so. The few recorded exceptions are listed in [docs/agents/instruction-changes.md](docs/agents/instruction-changes.md).

**Outcome odds follow real-life certainty.** A journal entry that decides a major outcome (who wins a civil war, whether a country divides, decolonizes, democratizes or goes communist, how a crisis ends) must not produce the historical ending every run. Its endings vary across runs, weighted by how certain each was in real life: near-certain outcomes (Germany divided by 1949) happen in almost every run; likely but contingent ones (the Communists winning China) happen in most runs but not all, so a Nationalist China appears now and then; long shots happen rarely but visibly. Every mainline journal entry states a target share for each ending in [docs/agents/areas/outcome-variance.md](docs/agents/areas/outcome-variance.md), records the ending it reached with `cwp_record_ending` so after-action reports can count it, and is tuned (levers, AI weights, thresholds, never forced outcomes) until observer runs land inside the targets. An ending outside its range is a tuning bug in either direction: 7 historical endings in 7 runs is as wrong as 0.

**Journal entries need variety.** Not every journal entry is a progress bar. Use the shape that fits the history: a list of conditions for success and another for failure or a different outcome, a mission the player carries out and then confirms with a button, or a bar where gradual pressure really is the story. Give each its own twist ([docs/agents/je-design-patterns.md](docs/agents/je-design-patterns.md)) and keep it diegetic: the player acts through laws, wars, diplomacy, buildings and characters, not by clicking buttons alone.

**Player-visible prose uses established terms** from the academic, historical and strategic literature ("containment", "salami tactics", "positive neutralism"), or a real period slogan or quotation. Avoid invented, AI-sounding phrases such as "Containment holds", "The Tide Rises" or "China at the Crossroads". When no established term exists, describe the situation plainly.

**Popup events should usually offer a real choice** (a guideline, loosened 2026-12-19: an event may be a choice between lesser evils or just a benefit). Aim for vanilla's spread (of 2,313 visible vanilla 1.15.1 events, 53% have two options, 23% three, 18% one). Options need different consequences but need not be good; a plain benefit is fine too. One option is acceptable only when the event formalizes something that already happened. Details: [docs/agents/loc-style.md](docs/agents/loc-style.md) and `.claude/rules/events.md`.

## What belongs in the mod

The setting is **1946 to 2046**. Countries, formables and other content that did not exist in that period, and had no nationalist or revival movement in it (even a minor one), are dropped, unless playing as it would be fun (rule of cool).

## Working rules

1. One coherent slice per branch, named `<area>/<topic>`, `feat/<topic>`, `fix/<topic>` or `docs/<topic>`.
2. Shared files (`.metadata/metadata.json`, `zz_vanilla_*.txt`, `common/on_actions`, shared loc) have one writer at a time; say so in your pull request.
3. **Port Cold War changes, not rewrites.** Where the rebuild re-enabled a vanilla system that `dev` had rewritten, vanilla 1.15 is the base; port only the real Cold War changes on top (see [plan.md](docs/agents/plan.md)).
4. Maintainers decide goals, `replace_paths` changes, dropping whole features, and what lands. Everything that can be undone, agents decide and report.
5. Ambiguous? Continue on the reading you think most likely if the step can be undone, and say which reading you chose. Ask about anything else on the issue or pull request.
6. **No agent grades its own work.** Before you report finished work (a change, a branch, a design) or hand it over, have an independent subagent check it: give it the goal, the diff and the rules, not your verdict, and tell it not to edit. Fix what it finds or say why not, and mention the review in your report. One review round is the norm (re-review only when the fixes changed the design or a lot of code, never more than twice); the reviewer reports at most five style nits. The review at hand-over covers landing, and review and plan subagents do not spawn reviewers themselves.
   Major content (size L and up in content design guide chapter 01: a situation, a journal entry chain, a new system) starts with two plans drafted independently; a judge agent that wrote neither picks the better one and may fold in a strong point from the other. Briefing: "Sub-agents" in [`CLAUDE.md`](CLAUDE.md).
7. **Docs follow the repo in the same branch.** A branch that changes content updates every fact it changes in `.claude/rules/`, `CLAUDE.md` and `docs/agents/`. Run `python3 .claude/tools/check_doc_facts.py` before handing over (`--fix` rewrites stale numbers). Prefer stating a fact as a command that produces it over a hard-coded number; when you add a hard number the docs depend on, register it in that script.
8. **Area notes go in `docs/agents/areas/<area>.md`, not in the shared guides.** `.claude/rules/*.md`, `CLAUDE.md` and this file are shared by everyone, so edits there collide. Change them only for a wrong fact or a rule for everyone, in a small branch of its own.
9. Write down what you learn: area decisions in `docs/agents/areas/<area>.md`, engine facts in the guides, mod conventions in `.claude/rules/`.

## Map of the docs

[docs/agents/README.md](docs/agents/README.md) lists every agent doc and when to read it.
