# Chapter tools: long stories as chapters inside one journal entry

Cut out of the Korea, China and Vietnam branch on 24 December 2026, so that other stories can use the tools without waiting for it. **Untested in game** as a branch of its own; the wars and armistice were tried in the probes of December 2026.

A story has chapters. Each chapter is a steady state the game can rest in for years; exits lead to other chapters or to an ending. The entry's `outcome` blocks (or `complete`/`fail`) are only the endings.

## Files

| File | From |
|---|---|
| `common/scripted_effects/cwp_situation_effects.txt`, `common/scripted_triggers/cwp_situation_triggers.txt`, `common/diplomatic_plays/cwp_situation_plays.txt` | Byte for byte those of the Korea/China/Vietnam branch. **Do not edit them**, or that branch no longer merges cleanly |
| `common/scripted_effects/cwp_chapter_tools_effects.txt`, `common/scripted_triggers/cwp_chapter_tools_triggers.txt` | New: the pointer and month count for a one-country entry |
| `localization/english/cwp/journal/cwp_chapter_tools_l_english.yml` | The three texts of the play. **Seam:** the Korea branch has the same three keys in `cwp_sit_kr_l_english.yml` (lines 3 to 5). Whoever merges both deletes them there |

## Two kinds of entry

**One story for the whole world or a region** (contextless entry, `add_contextless_journal_entry`): variables are global, `SIT` is the short name.

**One story per country** (Israel, civil rights, a falling monarchy): variables sit on the country, the tools have `_c_`.

| Use | World | One country |
|---|---|---|
| Move to a chapter: counts the visit, clears months and exit counters | `cwp_sit_chapter_set = { SIT CH PHASE }` | `cwp_sit_c_chapter_set = { SIT CH PHASE }` |
| Change phase inside a chapter | `cwp_sit_phase_set = { SIT PHASE }` | `cwp_sit_c_phase_set` |
| One more month in the chapter (monthly pulse) | `cwp_sit_month_tick = { SIT }` | `cwp_sit_c_month_tick` |
| Is it in this chapter, this phase? | `cwp_sit_in = { SIT CH }`, `cwp_sit_in_phase = { SIT PHASE }` | `cwp_sit_c_in`, `cwp_sit_c_in_phase` |
| Months in the chapter | `cwp_sit_months = { SIT MONTHS }` | `cwp_sit_c_months` |
| "Held for N months": count while the scripted trigger named in `COND` holds. A miss starts again, or with `_decay` takes a month off | `cwp_sit_hold_tick`, `cwp_sit_hold_tick_decay = { KEY COND }`; read `cwp_sit_held = { KEY MONTHS }` | `cwp_sit_c_hold_tick`, `cwp_sit_c_hold_tick_decay`; read `cwp_sit_c_held` |
| Something happened, and counts for some months | `cwp_sit_happen = { KEY MONTHS }`; read `cwp_sit_happened = { KEY }` | `cwp_sit_c_happen`; read `cwp_sit_c_happened` |
| Remove the pointer when the entry has ended | by hand | `cwp_sit_c_clear = { SIT }` |

`PHASE = none` when a chapter has no phases. Use the counter keys `<sit>_hold_a` and `<sit>_hold_b` for a chapter's two exits: changing chapter or phase clears them. A counter with any other key must be cleared by its owner.

## Wars and stances

| Tool (global scope unless said) | Use |
|---|---|
| `cwp_sit_open_war = { A B CULTURE NAME }` | A opens a war with one goal per homeland state of `CULTURE`; a negotiated peace is allowed. `NAME` is a loc key |
| `cwp_sit_add_state_goals = { A B CULTURE }` | Monthly: the same goals for a war opened through an ordinary play |
| `cwp_sit_join_side = { JOINER SIDE ENEMY }` | A power joins a running war from an event |
| `cwp_sit_armistice = { A B MONTHS }` | States to whoever holds them, the war ends, claims both ways, a truce |
| `cwp_sit_pair_at_war`, `cwp_sit_pair_play_exists = { A B }` | Are these two fighting; do they lead the two sides |
| `cwp_sit_stance_start`, `_stop`, `_pulse = { X MOD COST TIER }` (country) | A button's standing stance: benefit and monthly price until it is ended |
| `cwp_sit_is_us_ally` (country) | Defensive pact or alliance with the United States |

## Rules paid for

- **A contextless entry never opens a second time after it has concluded** (probe P1). So one entry holds all chapters. A story that is meant to return goes quiet (`can_deactivate` and a `possible` flag) and never concludes.
- An entry opened by script must not declare `is_shown_when_inactive` or `possible`, unless it is of that quiet kind and opens through `possible`.
- Check exits on the entry's monthly pulse, war first. Fire one event at a chapter change to everyone involved, with options by role.
- The status line names the chapter; its tooltip lists the exits with live counters: `[GetGlobalVariable('cwp_sit_kr_hold_a').GetValue|0]`, or for a country `[GetPlayer.MakeScope.Var('cwp_sit_x_hold_a').GetValue|0]`.
- In an effect called from a contextless entry's pulse there is no root country: use `save_scope_value_as` before a script value becomes a modifier's multiplier.
- `is_homeland` works on a state region only: `state_region = { is_homeland = cu:korean }`.
- On the day of a peace, states and tags do not all change at once: an ending that means "nobody is left" must hold for two monthly counts.
- Record every ending: `cwp_record_ending = { JE END }`, in a contextless entry `cwp_record_ending_global`; give it a target share in [outcome-targets.tsv](outcome-targets.tsv).
- No button does what a game action already does, and none is pressed again and again to fill a number.
