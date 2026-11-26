# Phase 7e: independent review (build 425a6356b) and what was done

Reviewer: a read-only sub-agent briefed with the goal, the design, the diff and the rules. Its checks that passed: check_mod 0 findings on 38 files; `gen_agri.py --dry` and `chain.py --dry` clean; the history diff only adds organization PMs and twins (1,313 entries, one org PM each); `laws_by_tag` matches the country files; every land law x Cooperative Ownership leaves a valid organization PM; every engine name is in the reference with the scope used.

| # | Finding | Done |
|---|---|---|
| 1 | High risk (V24): the mechanization remap needs the old PM still active; if the engine has already dropped the farm to Manual it does nothing. No handling when a state changes owner | Fallback A built ahead of the test: each farm's mechanization step is recorded per state (`cwp_agri_mech_tier_<crop>`) at game start and every half year; after a land-law change a farm on Manual Harvesting gets its recorded step back in the family its new organization allows. `on_state_owner_change` (root = state) runs `cwp_agri_org_apply_state` under the new owner's laws. The country effect now loops over states |
| 2 | Virgin-land wear ignored the small-farm twins | `gen_agri_land.MECH_SUFFIXES`, which gen_agri extends with `_small_farm` when ORG_ENABLED |
| 3 | Every law change forced the organization PM; under PP or Homesteading with Cooperative Ownership that overrode the player's choice of Smallholdings | The on_action fires only for the nine land laws and Cooperative Ownership (`type = law_type:x`; it has no variants). Cooperatives is activated only on a building where neither Smallholdings nor Cooperatives is active |
| 4 | A new country's first law activations could bring a shock | `cwp_agri_land_regime_fresh` (`cwp_agri_param_org_fresh_days`, 30 [default]) is set when a country first gets its land system after the setup; there are no shocks while it lasts |
| 5 | The coverage assertion was missing | `check_coverage()` in gen_agri_org runs on every build |
| 6 | The 7d debug lines were under the wrong flag | Already fixed in the 7f commit (under POLICY_ENABLED) |
| 7 | The tooltip numbers were typed by hand; decaying shocks were described as flat; "farm output" left out plantations and ranches; the gaps were not stated | The texts are built from PARAMS, say "fading over N years", name all three classes, and state the changes with no shock |
| 8 | `cwp_agri_debug.2` missing; second stage yearly; no grain printout; docs | `cwp_agri_debug.2` writes `CWP_AGRI_ORG;country;law=;estates=;...;small_farm_mech=;std_mech=` (buildings counted with `has_active_production_method`). The second stage and the tier record are half-yearly. The farm grain before/after check is left to phase 12 (the twins' grain cut is a balance number). PROGRESS and economy.md are updated with phase 7 |
| 9 | The employment check counts unparsed PMs as zero | Left: the reviewer confirmed every PM of the 13 buildings is parsed |
| 10 | The modifier-type file header names 7c only | Left (cosmetic) |

Untested in game: whether the engine resets PMs before `on_law_activated` (the record makes the outcome the same either way, apart from steps gained in the half year before the change), `set_variable` with `days` from a script value, and everything else the review lists under "could not confirm".
