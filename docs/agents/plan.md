# Cold War Project: current status

Updated 2027-01-01. Keep this page short and current; move finished phases to [archive/](archive/).

## Where the project is

- **Base: `dev`**, version 0.3.4, merged on 2027-01-01 (Jack made `dev` the base with 0.3.3, 2026-12-26). `master` and the Steam Workshop item follow when Jack merges and uploads it. `CWP2`, the working branch until December, is behind it. Porting from `dev` (phase 1) and feature parity with `master` (phase 2) are done. The project is in integration and release readiness: checking, testing and long observer runs from 1946 to 1990 and beyond.
- **How work flows.** Cloud threads branch from `origin/dev`, push a feature branch and tell the coordinator. Fixes are collected on the next update's branch and tested together by the one staging session on Forge when Jack says a release is coming ([maintainers.md](maintainers.md), [landing-work.md](landing-work.md)). Test runs go through `cwp-runs` ([run-requests.md](run-requests.md)).
- **Release target.** The Steam Workshop item is overwritten when Jack decides to release; `master` becomes the release line again then.

## Decisions from the porting phase that still hold

- **Vanilla 1.15 is the base wherever the rebuild re-enabled a vanilla system.** Port only real Cold War changes on top, not dev's general rewrites of a mechanic (Jack, 2026-11-16).
- **The map is vanilla** (1.15.1 at first, now 1.15.2's files). Dev's custom map is not ported. This is the default, not a ban: a map project Jack approves overrides it (Jack, 2026-12-31). Exceptions are recorded in `.claude/rules/map.md`, such as the Palestine split.
- **The rebuild's override model is the crash fix.** Read [rebuild-crash-fix.md](rebuild-crash-fix.md) before changing `replace_paths`, `zz_vanilla_*.txt` or same-name overwrites.
- **Following game patches.** On a new game patch, one thread re-runs the baseline, re-diffs same-name overwrites and refreshes the guide references before other work lands ([areas/vanilla-updates.md](areas/vanilla-updates.md)).

The original November plan, with the phase list and the area split, is in [archive/plan-2026-11.md](archive/plan-2026-11.md).
