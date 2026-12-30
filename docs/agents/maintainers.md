# Maintainers' workflow (project-internal)

This file is for the project maintainers' own agent sessions: the Claude Code threads of the Cold War Project, their coordinator session, and the one staging session on the test machine "Forge". Outside contributors don't need it. It adds to `AGENTS.md` and `CLAUDE.md`; where they differ from this file, this file wins. "Jack" is the project lead.

## Sessions and branches

- **One Forge session** (Jack, 2026-12-14). Only the staging (integration) session runs on Forge: it owns the game, the test queue and landing. Every other thread works in the cloud on its own clone of the repo and never starts a Remote Control session on Forge.
- **Cloud threads** branch from `origin/next-patch`, run `.claude/tools/privacy_setup.sh` before the first commit, push their feature branch to `origin` (`git push -u origin <area>/<topic>`, named as below) and ask the coordinator to queue `origin/<branch>` with staging ([landing-work.md](landing-work.md)).
- **Branch names say what the work is** (Jack, 2026-12-30): short and readable, such as `fix/romania-neutrality-exit`, `feat/player-power-grid` or `update/0.3.4`, not `claude/project-thread-xxxxxx`. If GitHub refuses a readable name from your session, push to the assigned branch and say so in your hand-over. Older branches keep the name they have, because notes and queues refer to it.
- **Merged branches are deleted** (Jack, 2026-12-30), once every commit is in a branch that stays on GitHub, such as the next update's branch: `git merge-base --is-ancestor origin/<branch> origin/<update>` must succeed. A bundle in project files doesn't count, and neither does work taken as a diff, cherry-pick or squash: list those for Jack. Features that are only in the test build wait for his decision. Whoever merges the branch deletes it once no thread or queued run uses it, and notes its full commit hash first. Never delete other developers' branches, `master`, `dev`, `next-patch`, `CWP2`, `hotfix`, `major-update-preview` or the current test build.
- **No pull requests, PR comments or PR edits except for changes to `dev` or `main`/`master`** (other devs get emailed). Older open PRs stay untouched.
- **`next-patch`** (Jack, 2026-12-23) is where tested work for the next Workshop patch lands. Staging lands on it with `CWP_BASE=next-patch cwp-integrate land`, and it goes to `dev` by pull request when the patch is ready. Release 0.3.0 (on Steam since 2026-12-23) is `a4b93115e`; `dev` and `master` match it. Work waiting for a decision from Jack stays on its own branch until he decides.
- `CWP2` is `cwp_rebuild` plus the ported work that passed the combined test (Jack, 2026-11-16). Staging keeps it equal to `next-patch` (fast-forwarded after each landing), because the Forge test tools (`cwp-integrate build`, `cwp-runs` batches, the `cwp2-head` worktree) build on `CWP2` ([worktrees.md](worktrees.md)).
- **Who runs the game.** A cloud thread cannot launch the game and does not look for `cwp-vic`, the game lock or the Steam folder. Staging launches with `cwp-vic` under the shared lock, reads error.log and reports back ([forge-testing.md](forge-testing.md)); test runs are requested with `cwp-runs` ([run-requests.md](run-requests.md)).
- **GUI checks** (Jack, 2026-11-18): the queue note names the screens to check; staging books them with `cwp-gui-batch`, reads the PNGs and reports back ([forge-testing.md](forge-testing.md), "GUI screenshot checks").
- Vanilla and Workshop files a cloud thread needs beyond the repo's references come from the project's reference snapshots (project files), never from GitHub or Jack's computer.

## Decisions

- **Jack decides** goals, `replace_paths` changes, dropping whole features and merges into `master`. Calls only Jack can make go to him through the coordinator. Landing on `next-patch` (and with it `CWP2`) needs no approval once a branch passed a real staging run on Forge.
- Where `AGENTS.md` and `CLAUDE.md` say "maintainers", read Jack (decisions) or staging (testing and landing). Where they say "hand the branch over" or "open a draft pull request against `CWP2`" (or `next-patch`), push the branch and ask the coordinator to queue it instead (no PR). Where they say "ask on the issue or pull request", ask the coordinator. What a PR description would hold goes in the queue note instead.
- Provenance of the shared design rules, all Jack's: rule of cool and no date-forced outcomes (2026-11-16); legible deviations, journal entry variety (with the dev team), established terms, real event choices and the GUI check (2026-11-18); independent review (2026-11-19); nothing personal on GitHub (2026-11-20).

## Sub-agents (Jack)

Jack has authorised sub-agents in this project: start them without asking when the work fits the table in `CLAUDE.md`. Major content gets two independent plans (three only if Jack asks). Set the model on every sub-agent call, because a sub-agent otherwise inherits the parent's model. Haiku for rote lookups, inventories, log and save scraping; Sonnet for routine research, edits, plan drafts and small-fix reviews; Opus only for judging design, risky restructuring plans and the final review of major content and shared files (model tiers: Jack, 2026-12-18). Give a Haiku agent a slice of a long log or save, not the whole file: Haiku costs much more per token once the prompt passes 100K tokens.

## Forge paths and tools

- Mod: a worktree under `~/forge/worktrees/<area>` (main checkout `~/forge/CWP-Main`, kept clean on `CWP2`). Vanilla: `~/.steam/steam/steamapps/common/Victoria 3/game`. Logs: `~/.local/share/Paradox Interactive/Victoria 3/logs/`; `cwp-vic errors` reads a whole rotated session oldest first.
- The doc-facts CI job (`.claude/tools/ci/doc-facts.yml`) is not installed yet: copying it to `.github/workflows/` needs a token with the `workflow` scope.
- Workshop packages: `.claude/tools/forge/cwp-package` (a `git archive` of a commit, which leaves the agent folders out).
- Maintainer-only docs: [forge-testing.md](forge-testing.md), [run-requests.md](run-requests.md), [worktrees.md](worktrees.md) (Forge section), [landing-work.md](landing-work.md) (staging queue and landing).
