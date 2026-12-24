# End of empire: the readable line (`cwp_emp_line_`)

Package P5 of the end-of-empire story. **Untested in game.** It shows what [empire-col.md](empire-col.md), [empire-set.md](empire-set.md), [empire-new.md](empire-new.md) and [empire-isl.md](empire-isl.md) do; no mechanic reads it and it stores nothing.

## The status line of `je_cwp_winds_of_change`

One key, `je_cwp_winds_of_change_status`, reads `[GetPlayer.GetCustom('cwp_emp_chapter')]` (`common/customizable_localization/cwp_emp_chapters.txt`). First match wins.

| Viewer | Condition | Line |
|---|---|---|
| Settler state that rules no colony | Minority Rule open / not open | "Settler rule: see Minority Rule" / "Under settler rule" |
| Colony | at war with its overlord | "War of independence" |
| | `cwp_emp_promise_months` | "Months to independence: N" |
| | `cwp_emp_refused` | "[Overlord] refused; liberty desire N of 90" (90 is the engine's minimum for the war goal) |
| | may demand, liberty desire 75+ | "Demand for a date: month N of 12" |
| | may demand, liberty desire 40+ | "Liberty desire N of 75 to demand a date" |
| | else | "Ruled by [Overlord]" |
| Colonial power | `cwp_emp_fronts` 1+ and at war with a direct subject, or in a war with its own entry (`cwp_emp_col_in_colonial_war`) | "Colonial war, month M; fronts: N" |
| | `cwp_emp_fronts` 1+ | "Colonies close to revolt: N" |
| | a subject with a date or a `cwp_withdrawal_candidate` | "Colonies expecting independence: N" |
| | development funds, or self-government promised | "Reform: [colony] is the most restless" |
| | tracked colonies | "Our colonies: N, none ready to leave" |
| | only former colonies, and terms chosen | "Former colonies: N; in treaty with us: M" |
| Everyone else | | "Colonies left: N; at war: M" |

- A colony whose own entry speaks for it, a long holdout or one that may not ask again never reads "of 75": the test is `cwp_emp_col_may_demand`.
- Month M counts every month with a front, at war or not; the tooltip says so.
- The last line does not repeat the bar "New nations".

**Tooltip** of a colonial power: the three most restless colonies with liberty desire and bases abroad, what a front is and costs (only with one), the terms of the handover and the ballot in the dependencies (only once chosen). `cwp_emp_ballot` is set by P4; without that package the line never shows. Colony names come from two scripted GUIs (`cwp_emp_line_sguis.txt`), the form of vanilla's party names (`party_sguis.txt`).

The count of colonies under minority rule moved to the tooltip of the tide bar.

## Tide news

`cwp_emp_line_tide_news`, called by `cwp_decolonization_monthly_update`: 25 and 75 are popups (`cwp_decolonization.3`), 50 and 100 toasts to human players. Each comes once: a tide that falls back and returns is no news (`cwp_tide_tier_news`; the test events reset it).

## Links

- Gold Coast and Belgian Congo: independence by war, release or an agreement of its own is the visible ending `other_road`. `void` is only a dead tag or a subject of another power.
- Algeria: the self-determination ending sets `cwp_emp_consent` and `cwp_metropole` on `ALD`, so the terms of the handover reach it the next month. The FLN victory does not.
- The parts of a federation (`cwp_emp_part_of`) are not counted in `cwp_free_former_colonies`.

## A launch must check

1. Screens of the panel and the outliner: GBR (reform, expecting), FRA or POR at war (`event cwp_emp_col.92`), GLC, MTB, USA, a free colony. The longest lines ("... refused; liberty desire N of 90", "Reform: ...") fit on one line; the name after "Reform:" has no bullet, line break or blank.
2. The tooltip lists three colonies, one a line, without an engine heading ("Ordered ..."), and they are three different ones: the three calls reuse the scope `cwp_emp_line_colony`, so all lines could show the last colony. If they do, give each call its own scope and text.
3. The line updates in the outliner, and a pinned entry of Britain costs no speed (`cwp_withdrawal_candidate` runs for every colony when the line is drawn). If it does: store the count in the monthly pulse.
4. No log line about `cwp_emp_ballot` "used but never set" once P4 is in.
5. `event cwp_emp_line.90` and `.91`: one toast the next month, no popup.
6. `event cwp_emp_line.92`: both entries end with their own text. `event cwp_emp_line.93` during the Algerian war: `cwp_emp_new.1` reaches France the month after, or the standing terms apply.
