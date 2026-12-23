# Single-option popup events

Jack's rule (2026-11-18, AGENTS.md): every popup event gives the player a real choice; two bad options are fine. These non-hidden `cwp_` events have exactly one `option`. Generated on branch `loc/prose` from CWP2 @ 34bee2866 by counting top-level `option = {` blocks per event; re-run before relying on it. Not all need fixing: an event that only formalizes something that already happened may keep one option (Jack, 2026-11-18; vanilla: 18% of visible events have one option). Triage each: add a real choice, keep as a formalizing event, or turn it into a notification or JE update.

Total: 111 events in 24 namespaces (the three `cwp_ideo` drift events were retired as hidden stubs on 2026-12-02; see `ig-ideology-shifts.md`).

| Namespace | File | Events | Count |
|---|---|---|---|
| `cwp_africa` | `events/cwp_decolonization/cwp_africa_events.txt` | 1, 2, 4, 10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 30, 31, 32 | 16 |
| `cwp_ccw` | `events/cwp_chinese_civil_war_events.txt` | 1, 3, 4, 6, 8, 9, 10, 11, 12, 13, 14, 17 | 12 |
| `cwp_german_question` | `events/cwp_german_question_events.txt` | 1, 2, 3, 6, 8, 9, 13, 14, 20, 21 | 10 |
| `cwp_die_wende` | `events/cwp_die_wende_events.txt` | 1, 2, 3, 4, 5, 6 | 6 |
| `cwp_korea` | `events/cwp_korea_events.txt` | 1, 2, 3, 4, 21, 41 | 6 |
| `cwp_india` | `events/cwp_decolonization/cwp_india_events.txt` | 1, 3, 10, 11, 12 | 5 |
| `cwp_indochina` | `events/cwp_decolonization/cwp_indochina_events.txt` | 1, 2, 10, 11, 12 | 5 |
| `cwp_ec` | `events/cwp_energy_crisis_events.txt` | 1, 5, 20, 21, 22 | 5 |
| `cwp_intl_org_nato` | `events/cwp_intl_orgs/cwp_intl_org_nato_events.txt` | 1, 2, 3, 4, 5 | 5 |
| `cwp_austria_saar` | `events/cwp_austria_saar_events.txt` | 1, 2, 3, 4, 5, 6 | 6 |
| `cwp_cold_war` | `events/cwp_cold_war/cwp_cold_war_events.txt` | 1, 2, 3, 4 | 4 |
| `cwp_algeria` | `events/cwp_decolonization/cwp_algeria_events.txt` | 1, 10, 12, 13 | 4 |
| `cwp_intl_org_imf` | `events/cwp_intl_orgs/cwp_intl_org_imf_events.txt` | 1, 2, 3, 4 | 4 |
| `cwp_two_germanies` | `events/cwp_two_germanies_events.txt` | 1, 2, 4, 5 | 4 |
| `cwp_indonesia` | `events/cwp_decolonization/cwp_indonesia_events.txt` | 1, 10, 11 | 3 |
| `cwp_rs` | `events/cwp_red_scare_events.txt` | 1, 20, 21 | 3 |
| `cwp_decolonization` | `events/cwp_decolonization/cwp_decolonization_events.txt` | 3, 4 | 2 |
| `cwp_intl_org_un` | `events/cwp_intl_orgs/cwp_intl_org_un_events.txt` | 1, 2 | 2 |
| `cwp_nuc` | `events/cwp_nuclear_events.txt` | 1, 4 | 2 |
| `cwp_rq` | `events/cwp_royal_question_events.txt` | 1, 4 | 2 |
| `cwp_sov` | `events/cwp_sovietization_events.txt` | 1, 2 | 2 |
| `cwp_iq` | `events/cwp_constitutional_events.txt` | 4 | 1 |
| `cwp_fra_constitution` | `events/cwp_france_constitution_events.txt` | 1 | 1 |
| `cwp_nf` | `events/cwp_newfoundland_events.txt` | 1 | 1 |
