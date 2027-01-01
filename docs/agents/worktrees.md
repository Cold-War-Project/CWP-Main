# Branches and worktrees

## Branches

| Branch | Use |
|---|---|
| `CWP2` | Working branch until December 2026, now far behind `dev`. Don't start from it. Created 2026-11-16 from `cwp_rebuild` plus the ports that passed the combined test. Upper case. |
| `cwp_rebuild` | Maddie96's rebuild (people call it "CWP_Rebuild"). The base `CWP2` grew from; no new PRs. |
| `dev` | **Base for new work**: the latest release, 0.3.3. Changed only by pull request. (Until December 2026 it held the old MVP for game 1.13, which older notes mean by "dev".) |
| `master` | Default branch on GitHub; follows `dev` at each release. |
| `rebuild` | Earlier rebuild attempt off master. Ignore. |
| `<area>/<topic>`, `feat/<topic>`, `fix/<topic>`, `docs/<topic>` | Work branches. Cloud threads push them to `origin` (Jack, 2026-12-14); Forge-only branches live in `~/forge/CWP-Main`. Tested via the staging queue (`origin/<branch>` or the local name), then landed on the next update's branch when Jack says so ([landing-work.md](landing-work.md)). |

Fetch by name (`git fetch origin dev`). Push only your own work branch (`git push -u origin <branch>`, after `python3 -I .claude/tools/privacy_check.py`); never push `CWP2`, `dev`, `main` or `master`. Only `cwp-integrate land` (the staging session) pushes tested commits to a shared branch. Outside contributors open a draft pull request against `dev` (`AGENTS.md`, "Handing work over"); the maintainers' own threads open none except for changes to `dev` or `main`/`master` ([maintainers.md](maintainers.md)).

## Worktrees on Forge (staging session only)

Cloud threads skip this section: they work in their own clone and push a branch. The main checkout `~/forge/CWP-Main` stays on `CWP2` with a clean tree; nobody edits there. Each area has its own worktree off `dev` (or the update's branch):

```bash
cd ~/forge/CWP-Main
git fetch origin dev
git worktree add -b <area>/<topic> ~/forge/worktrees/<area> origin/dev
```

Rules:

- **One thread per worktree.** Do not edit files in another area's worktree; send the owner the change instead.
- A worktree is a complete mod root: `cwp-vic link ~/forge/worktrees/<area>` makes the game load it ([forge-testing.md](forge-testing.md)).
- Stay current: fetch and rebase on the branch you started from before queuing your branch and after any landing that touched shared files.
- For a second slice while the first is queued or in testing, branch the next one off your first branch or off `origin/dev` in the same worktree; don't make a second worktree for the same area unless the coordinator agrees.
- The git stash is shared by all worktrees. Use WIP commits, not `git stash`.
- Remove your worktree once its branch has been merged and no `cwp-runs` request uses it: `git -C ~/forge/CWP-Main worktree remove ~/forge/worktrees/<area>` ([landing-work.md](landing-work.md), section 5). Never remove `integration`, `land` or `runs-<sha>` trees; the staging thread and the `cwp-runs` dispatcher own those.

## Reading dev and master without checking them out

```bash
git show origin/dev:common/laws/cwp_laws.txt              # one file
git diff 803c1eb48 origin/cwp_rebuild --stat -- common/laws  # what the rebuild changed in a folder
git diff 803c1eb48 origin/dev -- common/ideologies           # what dev added after the fork
git log --oneline origin/dev -- common/laws                  # history of a folder on dev
git -c diff.renameLimit=20000 diff --name-status origin/master origin/cwp_rebuild -- events  # master features gone
```

`803c1eb48` is the commit where `cwp_rebuild` forked from `dev`.

## Line endings and encoding

Git must not rewrite line endings: keep `core.autocrlf` unset (or `false`) on Forge. Most files are LF and a few, such as three in `common/history`, are CRLF: keep what each file has. Script files are UTF-8 with BOM (rule 4 in `CLAUDE.md`). When copying a file out of `dev` with `git show`, the bytes come through unchanged; check the BOM with `head -c3 file | xxd` anyway.
