# Kickoff prompt for the economy rebuild

For the person starting the build. Open Claude Code in the mod root on branch `full-economy-rebuild` (on Forge: in a worktree for that branch), choose Opus 5.5, and paste the prompt. The same prompt starts every later session: the agent picks up from `PROGRESS.md`.

The build takes many sessions. On Forge the agent launches the game and requests observer runs itself. Anywhere else it does only the work that needs no launch, and tells you which debug launches it needs from you.

## The prompt

```text
Implement the CWP Economy Rebuild on this branch (full-economy-rebuild): the whole plan in docs/economy-rebuild/, including Module A (agriculture) and the two optional modules that ship, Housing and Informal Economy. Medical Tourism and International Students and Additional Stability Sources are not part of this build.

The design is finished and agreed; your job is to build it, test it and calibrate it, not to redesign it. The one place you design is the two optional modules, which the plan gives only as a table each: design inside that table. The rebuild replaces most of the mod's economy (goods, buildings, production methods, laws, 1946 history, plus new monthly and yearly script), so it will take many sessions. Nothing about the work may live only in this conversation: the next session, which may be you after your context is summarized, knows only what is in docs/economy-rebuild/PROGRESS.md and in git.

Start like this, every session, and again whenever your context has been summarized:

1. Read docs/economy-rebuild/CLAUDE.md in full. It is your instructions for this job: what to read, which text wins when documents differ, where this repo differs from what the plan assumes, the phase order, and when to stop and ask. Root CLAUDE.md and AGENTS.md apply as always.
2. Read docs/economy-rebuild/PROGRESS.md and run git status and git log to see where the work stands. Trust the files and the log over any summary of an earlier conversation.
3. Read sections 0 to 3 of the build spec. The locked decisions and corrections are there, and they are easy to break by accident.
4. If phase 0 has not started, also read the Full Proposal's "How to read this document" and Part I, then begin phase 0. Otherwise continue the first phase that is not accepted.

Three things I have already decided, so you don't need to ask:

- Removals. For this rebuild my word is given: remove what the plan removes (the health, schools and police institutions, the old mineral goods and mine groups, the media good, the old Urban Center production method groups, and anything else the plan calls for) without asking me. Convert every reference first, in the mod and in vanilla, and record each removal in PROGRESS.md.
- Institutions. The removal of the three institutions goes ahead as the plan has it, whatever docs/agents/areas/institutions.md says about institutions as state capacity. Don't reopen it.
- Calibration. The plan's documents describe a first GDP calibration pass as already made in the mod. It was made in another copy and is not in this branch. Ignore it: don't recreate it early, and do the calibration in phase 12, on the rebuilt economy.

How I want you to work:

- Go phase by phase in the order of CLAUDE.md section 6. Finish a phase's build, launch, acceptance checks and independent review before starting the next; a phase that only waits for an observer run to return does not hold you up (CLAUDE.md section 5.1). The mod has to load and be playable at the end of every phase, so that a broken economy can be traced to the phase that broke it.
- Keep going without checking in. Anything that can be undone, decide yourself, mark it [default] in PROGRESS.md and move on. Stop for me only in the cases CLAUDE.md section 8 lists; when one comes up, record the question, carry on with work that doesn't depend on it, and put all open questions to me together. A session ends when everything left is waiting on me or on a run, not when a phase ends.
- Use sub-agents as root CLAUDE.md's "Sub-agents" section describes. I am asking for them: inventories, batches of near-identical objects, independent design drafts for Housing, and the review of every phase, which you never do yourself.
- Verify, don't recall. Look up every engine name in the modding guide's reference as you write it and grep the mod for every database key. The plan was written against a different copy of the mod, so its counts, file contents and "already done" statements need checking on this branch before you rely on them.
- Run the architecture tests of phase 0 before building anything that depends on them. If this machine doesn't have the Forge tools (cwp-vic, cwp-runs), don't launch the game yourself: do the work that needs no launch, mark it untested, and tell me which launches you need from me and what to look for in each.
- Commit after every coherent step and update PROGRESS.md after every step, not at the end. Don't push, open pull requests or queue the branch for staging.
- Report honestly. A phase is done when you have the evidence: the check's output, the launch's log, the run id. If something failed, was skipped or is untested in game, say so plainly.

When you stop, give me a short report: which phase you are in and what was accepted, what you verified and how, what you removed, what is untested in game, your open questions, and what the next session starts with.
```

## Optional additions

Add either of these to the end of the prompt.

To limit a session to part of the work:

```text
In this session stop after phase <n> is accepted and report.
```

To hand over the result of a launch you ran yourself:

```text
I ran the debug launch you asked for. The log is at <path>. <What you saw in game.>
```
