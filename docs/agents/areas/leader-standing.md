# Area notes: Standing of the head of government (`cwp_pm_`)

Sprint 2, piece 10d. Design: project files `sprint-2/democracies/judged.md`. **Untested in game.**

How strong a president or prime minister is, read from two values the game already has: the ruler's popularity (the public) and legitimacy plus whether the ruler's own group governs (the legislature). No journal entry and no new number. Other entries read it and move it.

## Mechanic

- **Who is tracked** (`cwp_pm_is_tracked`): a country that counts (`cwp_pm_country_counts`) whose leader answers to the voters (`cwp_pm_answers_to_voters`).
  - Counts: the player; major powers or higher (at the start among others the USA, Britain, France, Canada and the Netherlands); and any country with 5 million people or more and a GDP per head among the 30 highest (meant for Australia and Belgium). A tracked country stays in down to rank 40.
  - Answers to the voters: a free vote, no single-party state, no `cwp_tmpl_er_active`, no hereditary ruler.
  - Not tracked: no modifiers, no burdens of war, no honeymoon, no Dismissal. A player there sees "Not rated". Smaller AI democracies are read live when an entry asks (`cwp_pm_rung_at_least`).
- **Rungs** (`cwp_pm_rung`), one country modifier at a time. A rung changes after 3 months in a row above or below it, at once with a new leader.

| Rung | Needs | Effect |
|---|---|---|
| 4 Mandate | popularity 20, legitimacy 60, own group governs | bills +5%, authority +5% |
| 3 Working majority | anything between | none |
| 2 Lame duck | legitimacy under 40, or own group out, or popularity -30, or popularity -15 with legitimacy under 60 | bills -5% |
| 1 Under siege | legitimacy under 25, or popularity -30 with legitimacy under 40 or own group out | bills -10%, authority -5% |

- **Decision "Stake the mandate on the bill"** (rung 4, a law being enacted, once between elections): +15% on that bill, popularity -10 for 24 months.
- **What moves popularity** (character modifiers on the ruler; no legitimacy for the same act):

| Cause | Popularity | How long |
|---|---|---|
| Honeymoon: the own group governs and is the strongest group or legitimacy is 50 or more, tested monthly from 2 to 7 months after an election; and for the successor after a scandal | +10 | 12 months |
| War won / lost (the war that ended, `scope:war`, lasted 6 months or longer) | +10 / -15 | 24 months |
| Unpopular war: 12 months old, war support under 40, until it is back at 50 | -15 | while it lasts |
| Welfare state built / cut | +10 / -10 | 24 months |
| Scandal | -15 | while it is open |
| Stagflation | -10 | while it is open |
| Demagogue with popularity 25 or more and more than the ruler | -5 | while it lasts |
| Red Scare: accusers faced down / a demand refused / the government accused | +10 / -5 / -15 | 24 / 6 / 36 months |
| Equal citizenship (`cwp_pm_civil_rights_won`, set by that ending of `je_cwp_usa_civil_rights`) | +10 | 24 months |

A burden sits on the ruler only: `cwp_pm_burden_leaves_former` takes it off anyone who no longer rules. A new leader has 12 months before the war and stagflation count (`cwp_pm_new_leader`), and does not inherit the months under siege. Under stagflation the first year is free in untracked countries too, and the count toward the crisis of confidence starts at 0 (`cwp_usa_sf_note_leader`). That count reads the rung only where the leader answers to the voters, and legitimacy under 30 elsewhere (`cwp_usa_sf_government_weak`).

- **`cwp_pm.1`, the Dismissal:** a parliamentary crown with somebody in the office (not a symbolic one, `cwp_amendment_symbol_emperor`), 6 months under siege, a bill with a setback or default, the strongest group other than the prime minister's own outside the government, once in 20 years (the event sets the cooldown when it opens). Election in 3 months; refuse (60% dismissed, 40% the crown backs down); or hand over. Endings `government_dismissed`: `went_to_country`, `dismissed`, `crown_yielded`, `handed_over`.

## For other entries

- `; $cwp_pm_reading$` at the end of a status line shows the rung in the words of `cwp_pm_rung_line` ("working majority") with a tooltip (needs about 20 characters).
- Read `cwp_pm_rung_is = { N = }`, `cwp_pm_rung_at_least = { N = }`, `cwp_pm_legislature_hostile`, `cwp_pm_war_unpopular` (root = the country).
- Move `cwp_pm_ruler_modifier = { M = MONTHS = }`, or `cwp_pm_burden_on` / `_off = { M = }` for a burden that ends with its cause.
- Optional popups: `cwp_pm_popup_ok` in the trigger, `cwp_pm_popup_seen` in `immediate`.

## Why these numbers

Popularity does not drift: it is the sum of traits and modifiers. Of about 880 leader templates, 622 have 0, 164 have 10 or 25, 47 have 50, about 50 are negative (1946: Truman 15, Attlee -25). The design's 25 for a mandate left it to leaders born popular, and its "below 0" made Attlee a lame duck for life in 1946. With 20 and the honeymoon, a leader at 0 needs an election and one success; Attlee governs while legitimacy is 60 or more.

**Levers:** thresholds in `cwp_pm_triggers.txt` (repeated in `cwp_pm_reading_tt`), modifier sizes, the three months in `cwp_pm_move_rung`, the AI weights in `cwp_pm.1`.

## A launch must check

- The reading and its tooltip in the status lines of the four entries (`GetCustom` and `ScriptValue` inside a tooltip): no wrap, no raw text.
- War support and war length are read for our own side (`any_scope_war` with `has_war_support = { target = root }`).
- `war_duration_months` still reads the war that has just ended in `on_won_war` / `on_lost_war` (the scope is documented, the combination is not proven): a war of 6 months or more leaves "Victor in War" or "Defeated in War" on the ruler.
- Australia is tracked at the start (`cwp_pm_rung` set); if not, its GDP per head ranks below 30 and the limit needs widening.
- The burden modifiers go when their cause ends, and stay off a new leader.
- `cwp_pm.1`: the opposition leader becomes prime minister (`set_character_as_ruler`) and stays until the election; the crown's portrait shows.
- Console: `cwp_pm.90` strong start, `cwp_pm.91` leader in trouble, `cwp_pm.92` opens the scandal.
