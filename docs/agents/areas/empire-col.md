# End of empire: the colonies (`cwp_emp_col_`)

Script: `common/*/cwp_emp_col_*.txt`, `events/cwp_emp/cwp_emp_col_events.txt`. It sits on top of the Winds of Change ([decolonization.md](decolonization.md)) and minority rule ([minority-rule.md](minority-rule.md)). Untested in game.

## How it works

Everything runs on `on_monthly_pulse_country`, for tracked colonies, dominions and colonial powers.

1. **Slope.** Colonies differ in how fast liberty desire (LD) rises. Free neighbors that shelter nationalists (`cwp_emp_bases`: independent, adjacent, a former colony or on bad terms with the overlord, not `cwp_emp_restrains`) and, under Subjecthood, literacy and the strongest local movement raise it. The overlord's alliances and defensive pacts no longer lower it (`# CWP EMP-1` in `zz_vanilla_script_values.txt`). Development funds and an emergency exclude each other; an emergency presses only colonies at LD 25+, until they fall below 20.
2. **Demand.** After 12 months at LD 75+ (a month below takes one off) the colony asks for a date: `cwp_emp_col.1` to its overlord. Not for colonies with an active story of their own, the long holdouts, settler self-governments, associated states or a colony at war.
   - *A date*: independence in 24 months (12 from tide tier 3), LD -10. Closed to the Estado Novo.
   - *Self-government*, once per colony: LD -30, one step of autonomy if there is one, no new demand for 60 months, `cwp_cost_s` for a year.
   - *Refusal*: LD +10, no new demand for 60 months. The ordinary independence play opens (the autonomy-denied catalyst is renewed monthly), and an AI colony may start the war itself.
   - A dominion asks for full sovereignty and gets it at once.
   - An AI overlord answers one demand a month. A human gets one popup in 18 months, the most populous colony first; colonies under 3 million people get the last answer again, with a toast.
3. **Fatigue.** A subject at war with its overlord, or a colony at LD 50+ with a base abroad, is a front. The colonial power counts fronts (`cwp_emp_fronts`) and months with one (`cwp_emp_war_months`, falling without). Both weigh on the answers and on Transfer Power. A successful coup with 2 fronts and 36 months sets `cwp_emp_army_wants_out`: every colony then qualifies for Transfer Power.
4. **Portugal** reads the same gauge. Its journal entry opens at tide tier 3 or after 6 months with a front, and its Carnation ending also follows such a coup.

## Numbers

| What | Value |
|---|---|
| `cwp_emp_bases_abroad` | +0.08 LD a week per base, at most 3 |
| `cwp_emp_organized` | +0.005 LD a week x (literacy x 10 + support x 50), at most 15 |
| Neighbors' example (`cwp_colony_follows_example`) | LD 20 in the region, LD 30 across the border |
| War after a refusal (AI, LD 75+) | 2% a month, +4% per base (at most 3), +4% while the overlord is at war; a quarter without a base against an army ten times larger. Not while the overlord fights two colonies |
| Officers | Armed Forces approval -2 per front, at most 3 |
| War weariness | Legitimacy -5 from 60 months, until the last front closes |
| Transfer Power, AI | +1 per 6 months of war (at most 30), +50 with `cwp_emp_army_wants_out`, 0 for a dictatorship without it |
| Minority rule signals | LD 35; 72 months plus 0 to 48 drawn per colony; 2 signals needed, 1 from tide tier 3 |

The constants come from a throwaway simulation of 50 colonies, started from an observer save of 1950 and checked against its 1958 values. It gave a median African independence of 1959.5 (80% of runs between 1957 and 1964), 86% of colonies still dependent in 1955 and 8% in 1975. What moves it most: LD slope (+0.1 a week brings the median forward by 2.4 years, -0.1 delays it by 2.4) and the tide's own +2 per independence.

**If a run is too fast:** lower the bases first, then drop the `CWP EMP-1` lines. Too slow: raise the AI weight of *a date*.

## A launch must check

1. The independence play opens from a refused `puppet`, by hand and through `event cwp_emp_col.91` (run as the colony).
2. LD of the colonies in 1950, 1955 and 1960: in 1958 the quartiles should be 25 or more apart.
3. Median African independence 1960, give or take 3 years.
4. At most 3 independence wars per decade and overlord.
5. No British or French coup before 1970 caused by the officers' -2 per front.
6. Portugal gets one coup, not two.
7. Kenya and Gold Coast endings stay inside their targets.
8. Screens: `cwp_emp_col.1` (`event cwp_emp_col.90` as an overlord), its closed first option as Portugal, the names in the tooltip of Transfer Power, the toasts.

Debug events: `.90` a demand now (overlord), `.91` war of independence (colony), `.92` six years of war and officers who want out (colonial power).
