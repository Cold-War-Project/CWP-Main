# Own voices: country text for the shared Cold War templates

Task 9, piece 8. Text only: no mechanic, no outcome, no template file is touched. Contract: [cold-war-templates.md](cold-war-templates.md), "Adding flavor for a region". Untested in game.

A template key hands over to a regional selector, which picks a country's text by tag and gate and otherwise falls back.

| | Latin America (8A) | Asia (8B) |
|---|---|---|
| Selectors | `common/customizable_localization/cwp_latam_tmpl.txt` | `common/customizable_localization/cwp_asia_tmpl.txt` (shared file: entries added above the fallbacks) |
| Text | `localization/english/cwp/latam/cwp_latam_tmpl_voices_l_english.yml` | `localization/english/cwp/asia/cwp_asia_tmpl_voices_l_english.yml` |
| Fallback | `cwp_latam_<code>_general_<field>` (`cwp_latam_tmpl_l_english.yml`) | `cwp_tmpl_<code>_generic_<field>` |
| Switch | unchanged (`cwp_latam_on_actions.txt`) | tag lists in `cwp_asia_tmpl_effects.txt` |

Fields: `title`, `reason`, `open_t`, `open_d`. Voice keys: `cwp_latam_<code>_<voice>_<field>`, `cwp_asia_<code>_<voice>_<field>`.

| Tags | Code | Voice | Title | Gate |
|---|---|---|---|---|
| BRZ | er | `brz` | Government by Institutional Act | Armed Forces in government |
| CLM | er | `clm` | Government by Decree | |
| CUB | er | `cub` | Suspended Guarantees | |
| ELS NIC | er, ac | `guard` | The Siege and the National Guard; Coffee and the National Guard | |
| GUA HON | er, ac | `fruit` | The Siege and the Banana Zones; Coffee, Bananas and the Army | |
| BRZ ARG MEX CHL | ds | tag | National Developmentalism; Industry for the Internal Market; Stabilizing Development; The Development Corporation | |
| MEX | dp | `mex` | The Institutional Revolution | the dominant group is not the Devout or the Landowners |
| ARG | ac | `arg` | The Internal Enemy | |
| BOL PEU | ac | `andes` | Miners, Peasants and Officers | |
| IDS | ds, dp | `ids` | Development First; The Functional Groups | Armed Forces in government |
| MYY | er | `myy` | The Emergency | communist movement at 5% |
| MYY | ds, dp | `myy` | Rubber, Tin and the Rural Plan; The Alliance | `dp`: the dominant group is not the Trade Unions or the Devout |
| SGP | ds, dp | `sgp` | From Entrepôt to Industry; One Party in the Assembly | |
| PHI | ds | `phi` | Filipino First | from 28 August 1958; the economic council's resolution is dated 21 or 28 August in different accounts, so the gate uses the later one |
| PHI | ac | `phi` | The Peasant Army of Central Luzon | |
| THA | er, ds | `tha` | Rule by Decree; The National Economic Plan | |

The Asian entries also need a non-communist government, because the Asian switches do not follow the regime (the Latin American `er` and `ds` switches do).

Rules for adding a voice: the entry can open in any year, so state as fact only what happened before 1946 and give later institutions as the government's own name for its policy, or by role. A gated text follows the gate while the entry is open: if the Armed Forces leave Brazil's government, the title turns into "State of Siege". The emergency-rule opening event is the decision itself, so its text must leave the emergency unproclaimed.
