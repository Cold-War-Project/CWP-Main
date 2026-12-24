# Area notes: Asia in the Cold War (`cwp_asia_`)

## What changed on 2 December 2026

The first Asia slice (`feat/asia-cold-war`, landed on CWP2 at 903bec438) had 13 country-specific journal entries. Jack's verdict the same day: "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." A fresh reviewer classified that content: of 13 JEs, 4 scripted history (Kashmir, East Pakistan, Vietnam War, martial law in the Philippines), 7 were generic mechanics behind a tag gate, 2 were generic. The worst items were effects that set results: the Vietnam election `annex`, the Gulf of Tonkin `join_war`, India's scripted 1971 war start, Bangladesh by `create_country`, the Kashmir plebiscite and Okinawa `set_state_owner`, the Marcos exile, and claims added for historical targets.

On `feat/asia-generalize` all of it was **deleted** and replaced by nine world-wide **Cold War templates** (`cwp_tmpl_`, owned by this thread; contract and cross-thread boundaries in [cold-war-templates.md](cold-war-templates.md)). Asia keeps only **flavor text** for its real-history cases. The Vietnam war-support value (`cwp_asia_war_support`) and its line in `zz_vanilla_script_values.txt` were removed with it.

| Old Asia JE | Now |
|---|---|
| The Emergency (India), Martial law (Philippines) | `er` emergency rule, Indian, Philippine and Ceylonese flavor. Since 24 December 2026 also Nationalist China (mainland and Formosa), South Korea and Japan (postwar and Meiji constitution), in `cwp_asia_er_east_l_english.yml` |
| Income Doubling (Japan), Taiwan Miracle (ROC) | `ds` developmental state, flavor for India, Japan (Income Doubling Plan name from 27 December 1960 only), ROC, South Korea |
| The 1955 System (Japan) | `dp` dominant-party system, Japanese and Indian flavor |
| Guided Democracy (Indonesia) | `ac` army versus the communists, Indonesian flavor |
| Non-alignment (India) | `na` non-aligned leadership, Indian, Indonesian and Burmese flavor |
| Kashmir | `dt` disputed territory, Kashmir text for either holder when the target state is Kashmir |
| East Pakistan | `sr` secessionist region, East Bengal text when the target state is East Bengal |
| Vietnam War | `dn` divided nation, flavor for the two Vietnams and the two Chinas |
| Sino-Soviet split | `cs` communist schism, PRC flavor when the partner is the Soviet Union |
| Democratic Kampuchea, ASEAN, SEATO decision, Okinawa, Konfrontasi, West Irian | Deleted. ASEAN and SEATO are offered to the intl-orgs owner as regional-association and alliance ideas |

## Files

- `common/scripted_effects/cwp_asia_tmpl_effects.txt`: `cwp_asia_tmpl_flavor_effect` sets or removes `cwp_tmpl_<code>_flavor_asia` by tag. Text only: no mechanic reads these variables.
- `common/on_actions/cwp_asia_on_actions.txt`: runs that effect at game start and monthly (monthly, so a new country such as Pakistan has its switch before the yearly template openers run).
- `common/customizable_localization/cwp_asia_tmpl.txt`: per-country selectors `cwp_asia_<code>_<field>`, each ending in the generic fallback. Names of institutions and policies are gated so they only show when true (Article 352 from 26 January 1950; the Income Doubling Plan from 27 December 1960; Guided Democracy only when Indonesia is not a parliamentary republic; Two Chinas only while the ROC holds Formosa and no mainland ground; Kashmir and East Bengal only when the JE's target is that state; the Sino-Soviet text only against the Soviet Union).
- `localization/english/cwp/asia/cwp_asia_tmpl_l_english.yml`, and `cwp_asia_tmpl_voices_l_english.yml` for Indonesia, Malaya, Singapore, the Philippines and Thailand ([cwp_own_voices.md](cwp_own_voices.md)).

Entries of their own for Southeast Asia, open to any country that fits: [cwp_bargain.md](cwp_bargain.md) (two communities, Malaya), [cwp_city.md](cwp_city.md) (Singapore), [cwp_reg.md](cwp_reg.md) (Indonesia's outer regions), [cwp_vote.md](cwp_vote.md) (disputed elections, the Philippines).

## Reviews

Two template plans and a judge; four parallel builders; a second fresh reviewer re-ran the classification on the result (0 scripts-history items; one "partly", the communist-schism drift, reworked so relations fall only while the government's own polemic campaign runs) and checked script validity (findings fixed); a separate loc-style review (Jack's rule: Wikipedia-style sentences, no personified objects) flagged 72 lines, all rewritten and re-checked.

## State on 10 December 2026

All Asia branches are on CWP2: the templates (565fe4124), the opener fixes (c54f21f32, 15326fdb8), the civil-war guard (4ef80e186), the loc fix (3f1f5552e) and the Asian coup flavor (734c87799: switch `cwp_coup_flavor_asia` by capital region, text in `localization/english/cwp/asia/cwp_asia_coup_l_english.yml`). Open rates and the tuning branch are in [cold-war-templates.md](cold-war-templates.md), "Status".

## Vietnam escalation (10 December 2026)

Jack: the Vietnamese confrontation should come to a head whoever wins. Asia switches on the divided-nation escalation path for any country with a Vietnamese primary culture (`cwp_tmpl_dn_escalate`, set in `cwp_asia_tmpl_effects.txt`); the shared escalation layer (tension, claims, agitation, patron aid, crisis events, the reunification play) is documented in [cold-war-templates.md](cold-war-templates.md), "Divided nation escalation and peaceful union". No result is scripted.

## Open questions for Jack

1. The median run now reaches the historical cases only through the simulation (India's legitimacy and turmoil, Indonesia's army and communist movement, Pakistan's Bengali movement, the Kashmir claim, the Soviet-Chinese rift). Some may not happen in a given run, and nothing forces them. Thresholds are untuned until an observer run counts openings (each opener writes a `debug_log` line).
2. ASEAN and SEATO: should the intl-orgs owner build them as a generic regional association and alliance?

## Not verified until it loads

The custom-loc `parent`/`suffix` chain, nested `GetCustom` across scopes, `on_election_campaign_end` timing relative to government formation, variables holding state regions, and the three sibling JE ids (this branch must land with or after `feat/content-usa-afr` and `feat/ebloc-content`).
