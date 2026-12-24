# Area notes: South Asia after independence (`cwp_sa_`)

New states of South Asia (and any other country in the same position) meet these entries. Every entry opens by
condition, never by tag or date; tags and state regions only choose names and text. Each entry has its own files
(`cwp_sa_<piece>*`), its own events (`events/cwp_sa/`), its own on_actions, and works alone: revert its commit to take it out.
Text on the shared Cold War templates (Kashmir, East Bengal, emergency rule) stays in [asia-cold-war.md](asia-cold-war.md).

Common pattern: a yearly or monthly opener sets `cwp_sa_<x>_opened` and calls `add_journal_entry`; the entry has no
`possible` (it would block the script opener); every ending records itself with `cwp_record_ending` and calls
`cwp_sa_<x>_cleanup`; a yearly check clears the flag if the entry vanished. Target shares are in outcome-targets.tsv.
Nothing here has run in the game yet.

## The princely states (`je_cwp_sa_princely`)

- Opens within a month of independence for a former colony that owns land once under indirect rule
  (`cwp_sa_princely_region`: the large Indian states, Kalat, the Shan states, Buganda, the northern Nigerian emirates),
  at most 6 AI countries at once.
- Every 4 months of peace one ruler decides: pension and titles (event 1), a variant when another country claims the
  land (event 2, Kashmir), or the army. Follow-ups: inquiry after force (3), purses questioned once landowners are out
  of an elected government (4), a promised plebiscite three years on (5).
- Levers: `ai_chance` of event 1 (70 purse, 13 army, 17 wait) and event 2 (55/35/10); the 10-year limit `cwp_sa_pr_long`.
- Seams: Buganda and the emirates also belong to the Africa work; the entry only touches state modifiers and its own variables.
