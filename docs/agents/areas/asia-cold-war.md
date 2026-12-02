# Area notes: Asia in the Cold War, 1946-1991 (`cwp_asia_`)

Nominal content for Asia outside China and Korea, built 2 December 2026 on local branch `feat/asia-cold-war` (off CWP2 62759f30a). Jack asked for "some nominal content through the Cold War"; testing is waived to a load check through staging. Two independent plans were drafted and a judge merged them; three independent reviews were run and their findings fixed before queuing.

Every key is prefixed `cwp_asia_`. Nothing is scheduled: dates only gate when something becomes possible; outcomes come from laws, interest groups, relations, wars, claims and the governments' own choices.

## Files

| What | Where |
|---|---|
| Opening and trackers | `common/on_actions/cwp_asia_on_actions.txt` chains `on_monthly_pulse`/`on_yearly_pulse` into `cwp_asia_<region>_monthly_effect` / `_yearly_effect` (regions `east`, `south`, `sea`) |
| Shared triggers | `common/scripted_triggers/cwp_asia_triggers.txt`: `cwp_asia_bound_to = { A = B = }` (alliance or defensive pact), `cwp_asia_leader_gone` (JE `scope:target` no longer rules), `cwp_asia_free_state` |
| Per region | `common/journal_entries/cwp_asia_<region>.txt`, `scripted_buttons/`, `decisions/`, `static_modifiers/`, `scripted_effects/`, `scripted_triggers/` (same stem), events `events/cwp_asia/cwp_asia_<region>_events.txt` (namespaces `cwp_asia_east`, `cwp_asia_south`, `cwp_asia_sea`), loc `localization/english/cwp/asia/cwp_asia_<region>_l_english.yml` |
| War support | `common/script_values/cwp_asia_values.txt` (`cwp_asia_war_support`: US credibility gap after 24/48/72 months at war with North Vietnam; people's war for the DRV), wired with one line in `REPLACE:war_support_from_journal_entries` (`zz_vanilla_script_values.txt`, shared file) |

## Journal entries

| JE | Owner | Pattern (je-design-patterns.md) | Opens | Endings |
|---|---|---|---|---|
| `je_cwp_asia_1955_system` | JAP | 2 competing checklists (vanilla Danubian federation) | after `je_cwp_ending_the_occupation` (`cwp_occ_settled_var`), Japan independent | LDP dominance (historical) / unarmed neutrality |
| `je_cwp_asia_income_doubling` | JAP | 11 native bar on GDP growth since adoption (Belle Époque) | decision `cwp_asia_income_doubling_decision` | income doubled / plan abandoned (default, collapse, command economy); no timeout |
| `je_cwp_asia_taiwan_miracle` | ROC | 1 checklist (zaibatsu) | China civil war concluded with the ROC on Formosa only | land reform, Formosa export industry, literacy, no foreign aid |
| `je_cwp_asia_sino_soviet_split` | contextless (RUS, PRC, MGL, DAI, HND, USA) | two phases on real RUS-PRC relations | China civil war concluded, both communist | normalization after Deng's three obstacles (historical) / the alliance holds 20 years |
| `je_cwp_asia_kashmir` | contextless (HND, PAK, RUS) | 8 territory | after the India JE, Pakistan holds its partition claim on Kashmir | Line of Control (Simla) / plebiscite (needs Pakistan's withdrawal and India's own vote) / Pakistan holds Kashmir |
| `je_cwp_asia_east_pakistan` | PAK | 9 pressure with a cost (Tenpō crisis) | Pakistan holds both wings | federal settlement / Bangladesh / East Bengal lost |
| `je_cwp_asia_non_alignment` | HND | 7 character-bound (`target` = the prime minister) | after the India JE | Nehruvian legacy / alignment, graded when that leader leaves office |
| `je_cwp_asia_emergency` | HND | 9 + mission and button | event: the High Court voids the election; India proclaims an emergency | elections restored / authoritarian rule |
| `je_cwp_asia_guided_democracy` | IDS | 2, three checklists | after the Indonesian revolution | New Order (historical) / PKI in power / parliamentary democracy |
| `je_cwp_asia_vietnam_war` | contextless | 8 territory + home front | after the Indochina JE with two independent Vietnams | reunification under Hanoi (historical) / under Saigon / two Vietnams by both governments' consent |
| `je_cwp_asia_kampuchea` | contextless | 9 pressure on a third country + patron contest | Cambodia turns communist through the simulation | Vietnamese intervention (historical) / the regime falls |
| `je_cwp_asia_marcos` | PHI | 7 character-bound | decision `cwp_asia_proclamation_1081_decision` | People Power (historical) / authoritarian succession |
| `je_cwp_asia_asean` | contextless | 1 checklist with per-founder consent | 1960+ with three of IDS, MYY, PHI, SGP, THA free | Bangkok Declaration / stillborn |

Decisions: `cwp_asia_income_doubling_decision` (JAP), `cwp_asia_recognize_bangladesh_decision` (HND, peacetime, on an East Bengal state India owns: the only `create_country`), `cwp_asia_proclamation_1081_decision` (PHI), `cwp_asia_manila_pact_decision` (USA: SEATO as invitation events each government answers, not an organization JE).

## Hooks into other areas (read only, never written)

`cwp_occ_settled_var` (occupation), `cwp_ccw_concluded` + `cwp_ccw_roc_holds_formosa`/`_mainland` (China; the historical outcome is `standoff`, not `divided`), `cwp_india_active` and Pakistan's partition claim on `STATE_KASHMIR` (decolonization), `cwp_indonesia_active` + `cwp_former_colony`, `cwp_indochina_active` + FRA `cwp_france_lost_indochina`, `cwp_cw_*` camp triggers and the `cwp_cw_aid_recipient` aid marker (Cold War group), `cwp_tide_tier`.

Cross-region variables: global `cwp_asia_sss_split` (east sets; south reads in the Forward Policy event), DAI `cwp_asia_kh_raids` (sea sets; east reads in an AI weight).

## Kept risky effects (all the act of the government concerned, all guarded)

- One scripted war: India's intervention in East Pakistan (`cwp_asia_south.42` option a), copied from the tested Indochina `dp_return_state` block.
- One `join_war`: the US Gulf of Tonkin button, vanilla `every_scope_war` shape.
- `set_state_owner`: the Kashmir plebiscite (Pakistan withdraws, India holds it, the state's real Sunni share decides) and Okinawa reversion (the US chooses).
- `annex`: the all-Vietnam elections, only when both governments have agreed and are at peace.
- `exile_character_with_role_cleanup` on the Philippine president after a lost snap election or EDSA, the player's option.

## Open questions for Jack

1. Consent-based transfers (Kashmir plebiscite, Vietnam elections annex): acceptable under the no-forced-outcomes rule?
2. India 1971: keep the one scripted war (India's event choice), or claims only?
3. Cambodia: Vietnam gets a claim, so an engine war annexes rather than installing a client; accept, or allow a protectorate play?
4. SEATO as a US decision: should the intl-orgs owner later build it on the NATO template?
5. Income Doubling goal +100% (Ikeda's plan) or +80% if the mod's growth makes doubling unrealistic.
6. Crony monopolies (Marcos) priced in Petty Bourgeoisie approval instead of a standard cost.

## Not verified (load check pending)

`add_journal_entry` with a character `target` in a country JE, `set_country_type = recognized` on the new Bangladesh, `join_war` from a button, building-group throughput modifiers for `bg_light_industry`/`bg_service`, relations comparisons inside `c:` scopes. Nothing has been launched; no observer run (Jack waived testing to a startup check).
