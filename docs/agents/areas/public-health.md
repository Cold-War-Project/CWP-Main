# Public health: health laws and hospitals (`cwp_hl_`)

Sprint 2 task 15, pieces a1 (laws) and a2 (hospitals). Untested in game.

**Rule of the area.** The population curve ([population.md](population.md), Curve F) was fitted with the cuts in deaths the mod already had. Health content moves or withholds those cuts; it never adds a permanent new one for a country that does everything.

## The health laws (`common/laws/00_health_system.txt`)

| Law | Shown as | What it is |
|---|---|---|
| `law_no_health_system` | No Health System | The state neither pays for nor organizes care |
| `law_charitable_health_system` | Charity Hospitals | Churches, missions, charities, municipal poor relief |
| `law_private_health_insurance` | Private Health Insurance | Voluntary insurance and fees |
| `law_public_health_insurance` | Statutory Health Insurance (key unchanged) | Compulsory sickness funds, paid by contributions from wages |
| `law_national_health_service` | National Health Service (new) | Paid from taxes, hospitals run by the state, open to everybody |

All five use `institution_health_system`. What a level of it gives, everything built:

| | Charity | Private | Statutory insurance | National Health Service |
|---|---|---|---|---|
| Deaths | -3% | -0.2% per wealth level | -5%, peasants -4% | -5% |
| Standard of living | - | +0.5, upper strata only | +0.5 | +0.5, lower strata +0.6 |
| Bureaucracy cost of the institution | -20% | -40% | 0 | +25% |

- The service cuts deaths as the old public insurance did, never more. Insurance now gives peasants 1 point less a level (5 points at level 5): they pay no contributions from wages.
- An urban country without peasants also gains from the service: +0.1 standard of living a level for the lower strata (+0.5 at level 5), because care is free for people who earn little. On Curve F between living standard 12 and 50, +0.5 lowers deaths by 0.5 x 0.000037 x 12 = 0.2 per 1,000 a year and births by 0.5 x 0.0000875 x 12 = 0.5, so it adds no people.
- The +25% is the price of both: USSR, level 5, 217M people: about 12.5 bureaucracy a level per million (institutions.md) x 5 x 217 = 13,600, so +3,400, about 2% of what the USSR uses.
- `law_national_health_service` is a law of its own, not a variant (`parent`): 1.15 gives a variant its parent's stances and rejects its own, and the two must differ.
- **"Public health care" in script is `cwp_hl_state_health_law = yes`** (country scope, `cwp_hl_triggers.txt`): either of the two. Do not test one law where both are meant.
- The AI does not start on the service while it is short of bureaucracy or in default (`ai_will_do`).

### Stances on the National Health Service

| Stance | Ideologies |
|---|---|
| Strongly approve | proletarian (group and movement), free trade unionism, social democratic, democratic socialist (leader and movement) |
| Approve | state paternalism, cooperative agrarianism, paternal conservative |
| Neutral | religious social solidarity, traditionalist minoritarian movement |
| Disapprove | organized employers, corporatist, pious, traditionalist movement |
| Strongly disapprove | individualist |

The democratic socialist movement now only approves of insurance, so it presses on for the service once insurance stands. That, organized labor and social democrats are how Britain reaches a health service: nothing forces it.

## 1946 start laws

Added with their sources in the commit "1946 health laws as practised"; see below.

## What a launch must check

- The law panel: five health laws, the new icon, the names; the tooltip of the service shows its +25% cost.
- No `Failed to read key reference` for `law_national_health_service`, no variant or stance warnings from `common/ideologies`.
- Console: `enact_law law_national_health_service`.

## Where the law hooks live

Vanilla entries that the mod overrides exist twice: the vanilla-named file and a `REPLACE:` in a `zz_vanilla_` file, and only the `REPLACE:` counts. The live copies that know the new law:

| Hook | Live copy | Copy without effect |
|---|---|---|
| `je_social_revolution` outcome | `common/journal_entries/zz_vanilla_journal_entries.txt` | `00_communism.txt` |
| `movement_labor` support | `common/political_movements/zz_vanilla_ideological_political_movements.txt` | `00_ideological_movements.txt` |
| `ai_has_enact_weight_modifier_journal_entries` | `common/scripted_triggers/zz_vanilla_scripted_triggers.txt` | `00_ai_triggers.txt` |
| `reform_or_revolution_map_country_contribution_value` | `common/script_values/zz_vanilla_script_values.txt`, a stub that returns 0 | `ip5_je_values.txt` |

Both copies carry the new law, so they stay alike. The law events `healthcare_laws.4` to `.6` also fire while a country with statutory insurance enacts the service; event 5 picks a group that dislikes the law being enacted.
