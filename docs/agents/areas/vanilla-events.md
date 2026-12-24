# Vanilla events still live in the mod

Audit of every vanilla 1.15.3 event the mod still runs (Jack, 10 Dec 2026), in the vein of the decree events
([decrees.md](decrees.md), "Decree events"). Phase A sorted the live events; phase B applied the result.

## The table

[vanilla-events-table.tsv](vanilla-events-table.tsv): one row per classified event (649), columns
`event_id, bin, scope, reason, angle, broken, judge_note`. Bins: KEEP (setting-neutral as is), REWRITE (`loc` or
`structure`, with the Cold War angle), DISABLE (hidden stub, key kept). The decree events (`decree_events*.txt`) were
done separately and are not in it.

Counts at CWP2 4fffdfdd0: vanilla has 2,407 events; the mod had stubbed 1,715; 21 were unreachable (caller stubbed or
removed), 2 had a trigger reduced to `always = no`, 5 were missing from the mod's copy of their file; 664 were live
(15 of them decree events). Of the 649 classified: KEEP 574, REWRITE 72 (66 text, 6 structure), DISABLE 3.

How it was made: a script built the mod's effective event set (same-name overwrites, `REPLACE:` blocks, on_actions
merged by name across files) and followed callers from engine on_actions, live JEs, decisions and other events; two
independent classifiers, a judge, a fresh reviewer (62 rows checked) and a sweep of all edited live events against
vanilla for key swaps that changed meaning.

## Rules applied

- KEEP unless a 1946-2046 reader would notice Victorian institutions, technology, people, money or images.
- REWRITE keeps vanilla's logic and keys; text goes in `localization/english/replace/cwp_vanilla_events_l_english.yml`.
- DISABLE only when the event has no counterpart in the period; the revolution and civil-war chain (R5) is never
  disabled.
- Text: present-tense narrative history, vanilla length, no real post-1946 people or events (events fire any year), no
  invented quotations. Three real quotations remain (Marx 1844 on `state_atheism.1`, UN Charter Art. 1(3) on
  `diplomatic_friction.20`, Keynes 1930 on `luddite_law_events.1`).

## Phase B (10 Dec 2026, branch feat/vanilla-events-audit)

- Text: 76 events (the 72 REWRITE rows, plus `law_events.5`, `autocracy.3`, `land_ownership_law_events.18` and the
  rebuilt `diplomatic_friction.20`); two independent drafts, a judge, a read-through.
- Stubs: `agitators_election_events.32`, `land_ownership_law_events.9`; `russia_monarchy.12` restored as a stub (R6: it
  is called by `00_victoria_royal_successions.txt`).
- Calls made for Jack (each can be reverted on its own):
  - Serfdom is a 1946 start law in about 14 countries (`00_starting_law_packages.txt`), so `labor_rights.1-3`,
    `autocracy.3` and `land_ownership_law_events.18` stay, written as bonded labour and feudal tenure.
  - `diplomatic_friction.20` condemns a rival's `law_racial_segregation` (was: slavery); generic condition, no tags.
  - `revolution_pulse_events.6` (warship mutiny) fires when any one major surface warship type is 10% of the fleet
    (was: battleships, near-dead with the zero-ship start).
  - `commander_events.7` keeps option d, written as a neutral service-policy case (women in combat, transgender service).
- Script fixes: the rebuild swapped `ideology_state_socialist` for `ideology_vanguardist` (a communist ideology) in
  election and lobby events, so anti-communist texts fired for communists; now `ideology_social_democrat`. Also party
  scope names, dead slavery-law gates on `lobby_events.34/.35`, `law_corporate_state` in `generic_laws.6`,
  `law_politicized_bureaucrats` branches, `commander_events.5` option b, the `lobby_events.12` media ladder,
  `children_rights_events.4` option b's text, two unsaved scopes. Details: the `broken` column of the table.
- Pictures: clearly Victorian event pictures (serfs, aristocrats, steamships, gunboats, the 1848 barricades) on live
  events were swapped for existing vanilla pictures. Vanilla-only event files changed for this or for script became
  same-name overwrites with `# CWP:` marks.

## Insurrection events (24 Dec 2026)

- `has_revolution` is true only once the revolutionary war has started. The events of `on_revolution_checkpoint_reached`
  fire before that, so a guard on `join_revolution` asks for `has_insurrectionary_interest_groups = yes`.
- `movement_is_socialist`, `movement_is_liberal` and `movement_is_conservative` (`00_scripted_triggers.txt`) decide which
  revolution events an uprising gets. A new movement goes in one of them and in the matching
  `*_movements_list_tt` text (`localization/english/replace/cwp_vanilla_events_l_english.yml`), or in none on purpose
  (Christian Democratic, National Development and National Popular are in none).
- `revolution_pulse_events.12` and `.14` to `.20` (an interwar fascist takeover chain) stay switched off.

## Open

- `ai_avoids_radicals` / `ai_wants_radicals` are `always = no` mod-wide (rebuild): 347 `ai_chance` uses in live events
  no longer steer the AI toward or away from radicalizing options. For the AI thread.
- `single_party_state.5` option b applies `modifier_fascist_repressed` to socialist IGs; no socialist counterpart exists.
- `lobby_events.13` (vanilla bug): its leader block needs three ideologies at once and never passes.
- About 15-25 KEEP events have small dated flavor lines (reviewer's estimate); not rewritten.
- Pictures on live events in vanilla-only files were not swapped where that would need a new overwrite file; list in
  the phase B report.
