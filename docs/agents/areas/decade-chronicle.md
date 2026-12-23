# Decade chronicle (`cwp_chron_`)

A page every ten years for each human player, "The World in the 1950s". It only reports: no gameplay effect, nothing for the AI or observers to do.

## Files

- `common/on_actions/cwp_chron_on_actions.txt`: game start (baseline) and the yearly pulse.
- `common/scripted_effects/cwp_chron_effects.txt`: snapshot, page compile, story priority.
- `common/customizable_localization/cwp_chron_custom_loc.txt`, `localization/english/cwp/chron/`: the text.
- `events/cwp_chron_events.txt`: `cwp_chron.1` the page, `cwp_chron.2` debug.

## When

The first yearly pulse on or after 1 January 1950, 1960, ... 2040. This is a date on purpose: the page is a report on the calendar and decides nothing. A missed decade gives one page for the latest one. A save from before this feature gets its first page at the next decade boundary.

## What is on the page

1. Largest economy (independent countries, by GDP) and whether it changed since the last page; the two camp leaders (dropped once the Cold War has ended, when paragraph 2 only says it is over).
2. How many independent countries are in another camp (West, East, neither) than at the start of the decade, naming up to two by GDP. Net change only.
3. Up to three stories that ended since the last page.
4. In the event's flavor text: countries that won or regained independence (count, up to two names), and whether the player's average standard of living rose or fell by 1 or more.

At most 92 words with one-word country names (counted from the loc: longest sentence of each kind). **Not seen on screen.**

## Stories

No edit to the outcome ledger. One shared edit: the Round Table outcome of `je_cwp_indonesian_revolution` (`common/journal_entries/cwp_decolonization.txt`) recorded no ending, so it now calls `cwp_record_ending_global_first` for `independence`. Entries recorded with `cwp_record_ending_global_first` (Indonesia, Indochina, Algeria) keep only the first conclusion of a run, so a later ending of a reopened entry is never reported. An ending is "new" when `cwp_end_<JE>__<END>` exists and `cwp_chron_told_<JE>__<END>` does not. At each page all new endings are marked told, so a story left off a full page does not return. A story that ends, reopens and ends the same way again (unions aside, most entries end once) is told only once.

Priority: endings with a target ceiling (`hi` in `outcome-targets.tsv`) under 20 come first and say "Against most expectations"; then the rest. Within each group: Cold War, China, German question, two Germanies, India, Israel, Indochina, Algeria, Japan, France's constitution, Portuguese Africa, Indonesia, Congo, Kenya, Gold Coast, the four unions, Saar, Newfoundland, royal question, end of the colonial empires.

Sentences: the `cwp_chron_s_<JE>__<END>` keys, one for every visible `runs` ending. They are in the past tense, so they stay true if events move on later. A new such ending needs a `cwp_chron_take` line, a custom-loc branch and a sentence; a new journal entry also needs its `GetCustom` call in `cwp_chron.1.d`.

## To tune

| What | Value | Where |
|---|---|---|
| Stories on a page | 3 | `cwp_chron_take` |
| Names listed | 2 | `cwp_chron_compile` |
| Living-standard change worth a sentence | 1 | custom loc `cwp_chron_home` |

## Game launch check

- Console `event cwp_chron.2` (throwaway game): sample page. Check it fits the window, the paragraph breaks, that every country name shows and that no sentence is run together.
- Observe past 1 January 1950: the page opens once, and names and counts are plausible. `error.log` clean.
- Check that a country that won a revolution has `cwp_chron_camp`, `cwp_chron_sovereign` and `cwp_chron_sol` (copied to the rebels at `on_revolution_start`), so that its change of camp is counted and it is not listed as newly independent.
- A yearly pulse on 1 January 1950 or a year later (the page follows the pulse).

## Not built

A browsable archive; endings of the case-by-case entries (`unit` = `cases`); die Wende. Causes: the page says what changed (largest economy, camps, independence, living standards) but not why.
