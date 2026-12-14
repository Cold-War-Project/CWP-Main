# Keeping personal data out of the public repo

`Cold-War-Project/CWP-Main` is public and watched. Every push is published for good: a later commit that deletes a line does not remove it from history, and removing it from history means a force-push that disrupts everyone who pulled (Jack decides that, never an agent). So nothing personal or secret goes into a commit in the first place (Jack, 2026-11-20).

## Never commit

| What | Write instead |
|---|---|
| Absolute home paths (`/home/<user>/...`, `C:\Users\<name>\...`, `/Users/<name>/...`) | `~/forge/...`, `$HOME/...`, `Path.home()`, a path relative to the repo, or a command-line argument |
| Claude session links or ids, and the session trailer some harnesses append to commit messages (a line starting `Claude-Session`) | Nothing. Strip the trailer before committing. `Co-Authored-By: Claude ... <noreply@anthropic.com>` is fine |
| Tokens, API keys, passwords, private keys, `.env` files or `export -p` dumps | Nothing, ever. If one was committed, tell Jack at once: rotating it matters more than the history |
| Email addresses, except GitHub noreply (`<id>+<login>@users.noreply.github.com`, `noreply@github.com`), `noreply@anthropic.com`, `@example.com` and addresses already in the repo's history as a contributor's git identity (those pass in commit metadata and messages, not in files) | The GitHub login. Commit with the noreply address |
| IP addresses, hostnames other than "Forge", SSH or network details | Nothing (the check catches private IPv4 ranges only; the rest is on you and the reviewer) |
| Personal details of the owner's machine beyond what testing needs (hardware model, OS version, other software, file names from his drives) | "the Forge test machine". Name a hardware fact only when a test depends on it |
| Jack's real name or anyone's personal details in files | The GitHub login, or "Jack" as already used for decisions |

Names of historical people in game content are content, not personal data.

## The check (automatic)

Run `.claude/tools/privacy_setup.sh` once per clone (cloud threads: first thing after cloning; worktrees share it). It copies the hooks and checker into the clone's git dir, points `core.hooksPath` there (so every branch and worktree is covered and a branch cannot weaken its own check; re-run it after pulling changes to the checker or allowlist) and sets a noreply commit identity (`Claude <noreply@anthropic.com>`). After that nothing is checked by hand:

- **pre-commit** scans the staged additions, so a leak is caught before it is in a commit at all;
- **commit-msg** strips harness `Claude-Session:` trailers;
- **pre-push** runs `.claude/tools/privacy_check.py` over everything the push would publish (added lines, commit messages, author and committer emails; an address already in origin's history is not new exposure) and refuses the push on a finding;
- **CI** (`.github/workflows/privacy.yml`) runs the same scan on every push and PR as a backstop. It cannot unpublish anything: a red run means tell Jack at once;
- `cwp-integrate land` also runs the check before pushing `CWP2`.
- **Cloud sessions** (Jack, 2026-12-14: every thread except staging works in the cloud and pushes feature branches): run `.claude/tools/privacy_setup.sh` once in the clone before the first commit, so the same hooks guard every cloud push;

On a finding, fix the local commits (amend or `git rebase`; they are not public yet) and push again. Never bypass with `--no-verify`. Manual runs, if you want one: `python3 -I .claude/tools/privacy_check.py` (unpushed commits), `--range A..B`, `--staged`, `--identity`, or `--tree [REF] [paths]` to audit files at a ref.

**False positives:** add a narrow (two-token: glob plus matched text) `<path-glob> <matched text>` line to `.claude/tools/privacy_allow.txt`, or put `privacy-ok` on the offending line. Never put a real secret or personal value in either: the repo is public.

**Personal patterns stay out of the repo.** The public patterns cover paths, tokens, emails, session ids, Discord webhooks and private IPs. Anything specific to Jack (his name, Forge's hostname, usernames) goes one regex per line in `~/.config/cwp-privacy/extra.txt` on each machine (or the file named by `$CWP_PRIVACY_EXTRA`), never in the repo. **Published identity:** Jack chose to commit under his own name and GitHub identity (14 Dec). A clone whose `git config` identity matches a `Name <email>` line in `~/.config/cwp-privacy/identity.txt` (outside the repo) passes every check and `privacy_setup.sh` keeps it instead of switching to Claude. Without that file only the noreply identity passes, which is what cloud threads use. Forge and Jack's own clones should have both files; cloud clones work without it.

**Forge install (staging thread):** in the shared clone run `.claude/tools/privacy_setup.sh` (it supersedes the old per-clone `.git/hooks/pre-push` from `forge/pre-push --install`; that script is no longer needed; re-run after landing changes to `privacy_check.py` or `privacy_allow.txt`), then create `~/.config/cwp-privacy/extra.txt`.

## Already public

What was already published before this rule is Jack's call; agents do not rewrite or force-push history.
