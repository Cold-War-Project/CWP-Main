# Q14: the AI funds public services within its budget (phase 12, 2026-11-29)

The user decided (2026-11-29): the AI raises a funding step only while the budget is in surplus, and cuts one as debt
climbs. Cause (third observer run, PROGRESS open notes "The fiscal brake"): the AI took the three Urban Center funding
steps from a mean total of 1.32 (1947) to about 2.1 by 1949 whatever its budget, and by 1956 30 of 108 countries were
over half their debt ceiling and had stopped building.

## Why ceilings, not a script that sets the steps

The engine's AI picks the funding method itself, from fixed `ai_value` weights that favour the allowed step nearest
100% (phase 10). A method's `ai_value` is a number in every vanilla and mod file; a script value there is not
confirmed. A scripted step alone does not hold: V18 showed the AI switching scripted methods back within two months.
What the engine does enforce is availability: `unlocking_production_methods` (vanilla `production_methods.md`; a
list, any one of which unlocks, on the same building, as vanilla's `pm_sewing_machines` / `pm_electric_sewing_machines`).

## Objects (one set per service: healthcare, education, public security)

| Key | What |
|---|---|
| `pmg_<svc>_ceiling` | New group on `building_urban_center` ("Healthcare Spending Ceiling" ...; hook lines in `common/buildings/06_urban.txt`) |
| `pm_<svc>_ceiling_000` ... `_200` | "No Funding Allowed", "Funding up to N%": no effect; `ai_value = 1` on all, so the AI has no reason to switch; 200% listed first, so it is the default (a new Urban Center starts unconstrained) |
| `pm_<svc>_funding_<s>` (s > 0) | Gains `unlocking_production_methods` = every ceiling of its service at or above s |
| `cwp_econ_<svc>_ceiling`, `cwp_econ_<svc>_ceiling_floor`, `cwp_econ_max_step` | State values: the active ceiling; the owner's law minimum step; the highest of the three steps |
| `cwp_econ_set_<svc>_ceiling` | State effect: lowers the step to `local_var:cwp_econ_ceil_t` if above it, then sets the ceiling (in that order: the engine moves a step that loses its unlock to the group's first allowed one, V22) |
| `cwp_econ_ceilings_hold` / `_raise` / `_cut` | State effects: every ceiling at its step / one step above it / one service one step down |
| `cwp_econ_repair_ceilings` | State effect: each ceiling at least its law minimum; on a law change (`cwp_econ_pol_law_changed`, before the clamp) and on a change of owner (`on_state_owner_change`) |
| `cwp_econ_set_opening_ceilings` | Country effect at game start (after the opening funding): each ceiling at the opening step, so no AI climbs before its first check |
| `cwp_econ_ai_funding_budget` | Country effect, monthly pulse; a check in the first month, then every `cwp_econ_param_ai_fund_months` (3) |

Generators: `tools/gen_urban_center.py` (groups, methods, values, effects), `tools/gen_econ_politics.py` (the pass, the
on_actions, the law-change hook, the census field).

## The rule, per AI country at each check, in each state with an Urban Center

1. **Debt climbing** (in default, or `scaled_debt` at least `ai_fund_debt_floor` 0.02 and up by at least
   `ai_fund_debt_rise` 0.005 since the last check): the most-funded service that is above its law minimum loses one
   step (ties: healthcare, education, public security); the others are held at their step. One cut per state per check.
2. **Otherwise, a surplus** (`net_total_income > 0`): every ceiling one step above its service's step (at most 200%);
   the engine's AI may then raise each service one step, no more, before the next check.
3. **Otherwise** (deficit, debt not climbing): every ceiling at its step.

Never below the law minimum: a country whose steps all sit at their laws' minimum is not cut further, even in default
(the law, not the budget, sets that spending; the player or the AI can change the law). The first check only holds or
raises (no earlier debt to compare). **Players:** every ceiling is kept at 200% at each check; the rule is the AI's.
The yearly `CWP_P10_FUND` line gains `budget=` (-1 cut, 0 hold, 1 raise, 2 player); a country younger than its first
check has no line that year.

Values `[default]`: three months (debt rose about 0.01 a quarter in the run); the 0.02 floor (no cut for a country
that barely borrows); the 0.005 rise (half a quarter's typical rise).

## Review (2026-11-29) and what changed

The first build had one ceiling for the three services, set from the highest step: services under it could still
climb (most of the run's climb was services opening at 25-50% moving to 100%), and a raise started from the old
ceiling, so the ceiling could run ahead of the steps. Rebuilt per service, raises from the step; opening ceilings at
game start; players' ceilings at 200%; the owner-change repair; one cut per state.

## Unverified (V56, the fourth observer run)

- The AI keeps the ceilings the pass sets (methods with no effect and equal `ai_value`), and the funding steps stay at
  or under them.
- `activate_production_method` applies in order within one effect (step lowered before the ceiling).
- A law change: whether the engine re-checks the funding group before `on_law_activated` repairs the ceiling (watch
  error.log at a service-law change).
- Debt: the median `scaled_debt` and the count over 0.5 well below the third run's (0.34; 30 of 108 by 1956), and
  construction continuing in Austria, Yugoslavia and Egypt.
- The Urban Center panel with seven groups (screenshot).

Fallback if the AI switches ceilings itself: a monthly scripted step for AI countries with flat `ai_value` on the
funding methods.
