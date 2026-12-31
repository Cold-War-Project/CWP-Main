# Landing work

**Read this first (2026-12-31).** Nothing lands until Jack has seen it and says so, and in-game tests wait until Jack says a release is coming ([maintainers.md](maintainers.md), "Decisions"). The base is `dev` (0.3.3), and work is collected on the next update's branch. Where the steps below name `CWP2` or `next-patch` as the target, read the update's branch.

**One Forge session, cloud threads** (Jack, 2026-12-14; replaces the 2026-11-17 local-only rule). Only the staging session runs on Forge: it owns the game, the queue and landing. Every other thread works in the cloud and pushes its feature branch to the GitHub remote (`git push -u origin <area>/<topic>`). Pushing a branch emails nobody; **opening a pull request does, so PRs, PR comments and PR edits are only for changes to `dev` or `main`/`master`**. Tested commits reach `CWP2` only through the staging session. Branches that already live in local Forge worktrees stay there until they land.

Older PRs that are still open stay untouched; when their tested commits land on `CWP2`, GitHub marks them merged by itself.

## 1. Work on a feature branch

In the cloud: branch from `origin/dev` (or the update branch the work belongs to, see [maintainers.md](maintainers.md)), commit as you go, and push the branch to `origin` (never to `CWP2`, `dev` or `main`). Push again after every fix: the staging session tests whatever the remote branch head is when its batch is built.

```bash
git fetch origin dev
git switch -c <area>/<topic> origin/dev
# ... commits ...
git push -u origin <area>/<topic>
```

## 2. Before you queue it

1. Up to date with the branch it started from.
2. `python3 .claude/tools/check_mod.py <every path you touched>` is clean.
3. `python3 .claude/tools/check_bar_tooltips.py` passes (a choice that moves a journal entry's bar says by how much), `python3 .claude/tools/check_tooltip_voice.py` passes (tooltips in the active voice), and `python3 .claude/tools/check_loc.py` passes (every key has English text; the same check runs on every pull request), and every key you reference exists in the mod (grep).
4. On Forge only (the staging session): a quick launch with `cwp-vic` if needed: main menu reached, no new lines in `cwp-vic errors`, canary clean ([forge-testing.md](forge-testing.md)).
5. The crash-fix "do not undo" list in [rebuild-crash-fix.md](rebuild-crash-fix.md) checked.
6. An independent subagent reviewed the branch and its findings are fixed or answered ([AGENTS.md](../../AGENTS.md), working rule 6). Say so in the queue note.
7. The privacy hooks are installed in your clone (`.claude/tools/privacy_setup.sh`, [privacy.md](privacy.md); in a cloud session run it once before your first commit, since a pushed branch is public at once) and the push passed them.
8. `python3 .claude/tools/check_doc_facts.py` passes; your area doc (`docs/agents/areas/<area>.md`) says what this branch adds, what is still missing and what was dropped.

## 3. Queue it for staging

Ask the coordinator to queue it; the staging session adds one line to `~/forge/staging-queue.txt`: `origin/<branch>  # area, note` for a pushed branch (`cwp-integrate` and `cwp-runs` fetch `origin/<branch>` items themselves), or `<branch>` for a branch that only exists on Forge (order matters for branches that build on each other). Each queued line is an implicit `smoke` request for `cwp-runs` ([run-requests.md](run-requests.md)); submit an `observe` or `measure` request as well if you need a specific end year or an A/B number. Don't commit to that branch while it is in a staging run, or the run tests an older commit.

## 4. Staging run (integration owner)

```bash
cwp-integrate build            # CWP2 + every queued branch (+ old open PRs), report per item
cwp-integrate report
# load test, game start and observer stretch: see forge-testing.md ("Testing several PRs together", "Shared long observer runs")
cwp-integrate attribute        # errors per item -> ~/forge/integration-errors-by-pr.txt
```

A branch **passes** when the build reached the main menu, started a game and ran an observer stretch with a clean canary, no crash, and no error lines attributed to it.

## 5. Land what passed

```bash
cwp-integrate land <branch|PR#> ...   # merges each item's TESTED commit into CWP2 and pushes CWP2 (CWP_BASE=next-patch: into next-patch)
cwp-integrate dequeue <branch> ...
```

Only what Jack has said goes in. Commits made after the build wait for the next round. The integration owner lands; threads do not push to `CWP2` themselves. After a landing that touched shared files, the coordinator tells the other threads to rebase.

**Then clean up your worktree.** Once your branch is on `CWP2` and no queued run or `cwp-runs` request still uses it, remove it: `git -C ~/forge/CWP-Main worktree remove ~/forge/worktrees/<area>` (it refuses a tree with uncommitted changes, so commit or discard first). Never remove `integration`, `land` or `runs-<sha>` trees (staging and the `cwp-runs` dispatcher own them). The branch stays. Each worktree is about 2 GB on a shared disk that the test runs need.

## Changelog

`gh pr list --state merged --base CWP2` covers the old PRs; for everything landed since, `git log --merges --first-parent --format='%s' origin/CWP2 | grep '^Land '` lists each landed branch with its title.
