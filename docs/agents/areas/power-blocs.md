# Power blocs

Jack, 10 Dec 2026: the real-world blocs are the West, the East and the non-aligned. A superpower leading a bloc is a large bonus to cohesion and to join attraction. Colonial-empire blocs break up during or after decolonization unless the imperial power pays heavily to hold them. Jack chose the medium option of each module. The heavy options (aid buttons, new Western and Eastern identities with principles, Commonwealth exits, a camp-flip event) are designed but shelved; the options doc and the judged plan are in the project files under `reports/power-blocs/`.

Subjects count as bloc members through their overlord, so sovietized satellites stay puppets inside the Eastern bloc (a change to make them sovereign members was dropped: the Eastern-bloc content reads satellites as subjects) (checked in 1947, 1960 and 1975 saves: `power_bloc_join_date` without `power_bloc_as_core`).

## Rules as built

| Rule | Where |
|---|---|
| A bloc is superpower-led while its leader is a Cold War camp leader (`cwp_cw_is_west_leader` / `cwp_cw_is_east_leader`) of great-power rank or above and not a colonial empire. No rivalry pact is needed. | `cwp_bloc_is_superpower_led`, `common/scripted_triggers/cwp_power_bloc_triggers.txt` |
| A superpower-led bloc gets +25 cohesion and +75 invite acceptance, and +10 / +25 more if the leader is nuclear. The leader gets +30% leverage generation, +20% more if nuclear. Members carry a "Superpower Protection" marker. | `cwp_ai_superpower_bloc_update` (`cwp_ai_effects.txt`), modifiers in `cwp_ai_modifiers.txt` |
| The West leader is never a colonial-empire bloc leader; the East leader is a communist bloc leader where one of major-power rank exists. | `cwp_cw_update_leaders` (`cwp_cold_war_effects.txt`) |
| The camp AI strategies (global liberalism, international socialism) are also possible for a superpower-led bloc leader below engine superpower rank, and pick their side by `cwp_cw_is_communist_state`. | `02_diplomatic_strategies.txt` |
| A member stays with +200 only while its regime is on the leader's side of the divide (`cwp_bloc_same_camp_as`); otherwise it takes -200. | `cwp_ai_invite_to_power_bloc.txt` |
| A follower of a camp leader (in its camp, cordial or better with it) does not found its own bloc. A major power outside both camps (`cwp_bloc_can_be_nonaligned`) may found one, and the AI then strongly prefers the Non-Aligned identity. | `cwp_bloc_camp_follower`, every `will_form_power_bloc` |
| `force_become_subject` cannot target a recognised state. | `zz_vanilla_diplomatic_actions.txt` |
| Imperial Decline: a colonial-empire bloc loses 10/20/35/50 cohesion at tide tiers 1-4, less 15 for an active colonial emergency, 15 for colonial development funds and 20 for an Imperial Commitment (5% of weekly revenue for 5 years). | `cwp_bloc_imperial_update`, `cwp_bloc_imperial_decline_value`, `cwp_woc_imperial_commitment_button` |
| At tier 3 or above, an empire bloc that spends 24 months running under 25% cohesion or with a net decline of 35 or more is dissolved (`destroy_power_bloc`). After the Winds of Change concludes nothing is left to pay for, so empire blocs dissolve within two years. The former leader gets +100 for 10 years toward the bloc of its camp's superpower and cannot refound an empire bloc in that time. The Winds of Change journal entry is shown to every empire bloc leader so the Imperial Commitment button stays reachable. | `cwp_bloc_empire_dissolved`, `cwp_bloc.1`, `cwp_bloc.2` |
| Join and stay terms: -150 for a former colony toward its old ruler's bloc; -50 toward any empire bloc from tier 3; -150 for a non-communist in an ideological union or a communist in a military treaty organization. | `cwp_ai_invite_to_power_bloc.txt` |
| Non-Aligned Movement identity (`identity_cwp_non_aligned`, no DLC gate): free exit, 40% base cohesion, +5 per member up to +40, -20 per member allied to a camp leader. Founded by a recognised state at peace and outside both camps; generic bloc names are not used for it; former colonies get +75 to join. | `common/power_bloc_identities/cwp_power_bloc_identities.txt` |
| Ideological union: a communist member may leave only at leverage advantage 10 or less (30 if no longer communist); the AI picks it only as a communist founder. Cultural blocs lost their language-family weight. | `zz_vanilla_power_bloc_identities.txt` |

## Observer-run targets

Per decade: sovereign and subject members of each bloc; at least 12 sovereign Western members by 1960 and at least 3 sovereign Eastern members; empire blocs dissolving in a median year of 1960-70 when nobody pays; under 15% of new states joining their former ruler's bloc within five years; a Non-Aligned bloc of 3-10 members by 1965 in most runs; no member held more than two years by the opposite camp.

## Unverified engine behaviour (check in game)

- Whether `add_modifier` with a `multiplier` works in power-bloc scope (Imperial Decline).
- Whether an identity with no `visible` field can be founded without the DLC.
- Whether a static modifier with no effects loads cleanly (`cwp_superpower_protection`).
- ~~Whether an identity with no `on_created` and no primary principle group can be founded by the AI.~~ It can (short Forge run, 10 Dec): the Non-Aligned type now gets foreign investment and construction as primary groups via `INJECT:` in `common/power_bloc_principle_groups/zz_vanilla_power_bloc_principle_groups.txt`, and needs a default statue hero and pedestal (same-name overwrites, see vanilla-updates.md).
- Founding needs peace (`cwp_bloc_can_found_nonaligned`), and the camps are computed at game start: in the first test the Republic of China, at war and not yet tagged as a Western follower, founded a Non-Aligned bloc on 1946.1.9.
- How high an empire bloc's cohesion runs under Imperial Decline (the prestige-share term can keep it high, which is why the dissolution rule also counts unpaid decline).

## Tuning after run 3830bee51 (12 Dec 2026)

- Empire decline worked: French empire bloc dissolved 1954, British 1958.
- Western cohesion fell to 12-42 with 24-26 members: `cwp_superpower_bloc` now also has `power_bloc_cohesion_per_member_add = 2`, cancelling the per-member cost (national militia costs still apply).
- No Non-Aligned bloc had a second member before 1968: +100 invite acceptance for a target outside both camps (`DIPLOMATIC_ACCEPTANCE_NONALIGNED_NEUTRAL`).
- The USSR made Yugoslavia a protectorate in 1977 without a war: a peacetime protectorate treaty article. CWP2 now carries the fix (2e19f6de6, `zz_vanilla_treaty_article_establish_protectorate.txt`): only unrecognized states can sign one.
- Jack 12 Dec, national militia: the military treaty identity's militia cost is -2 (was -5) and only after 5 years in the bloc; leaders of a military treaty bloc may impose their army law (`cwp_bloc_military_treaty_leader`, AI `ai_impose_chance` on professional army and mass conscription), and members cannot newly enact national militia. Protectorate treaties with recognised states are refused.
- Jack 12 Dec, two superpowers: the Eastern camp leader gets +6% prestige per other communist state, up to +90%, while the Cold War journal entry runs (`cwp_cw_communist_world_leader`). Superpower rank needs about 20x average prestige; the USSR ran at 8.5-14x, so it needs about 8-14 communist states to stay a superpower.

## Tuning after the history review (19 Dec 2026)

The 1991 runs without this branch had empire blocs alive at the end in 7/7, no Britain, France, Canada or Turkey in the US-led bloc, and a Japan-led bloc gathering Arab states in 5/7. The plan, its target shares and the open choice for Britain and France are in the power-blocs thread's plan doc.

- `cwp_bloc_tied_to_camp_leader`: an alliance or defensive pact with a camp leader, release from its military occupation within 20 years (`cwp_bloc_occupier`, set monthly on occupied subjects by `cwp_cw_update_camps`; needs neutral relations and no `cwp_occ_neutrality_var`), or a broken-up empire bloc within 10 years. Such a country counts as a camp follower (so founds no bloc of any kind) and is cached as Western by pass 1.
- The post-imperial +100 toward the camp leader's bloc needs neutral relations, not cordial.
- Front line: a non-communist state bordering the Eastern leader's bloc gets +25 toward a superpower-led Western bloc at poor relations with the Eastern leader, +50 at cold.
- Far from home: a bloc led by neither camp leader, other than the Non-Aligned bloc, gets -75 from a joining target that is not the leader's neighbour and lies in no strategic region where the leader has an interest marker.
- Canada, Australia and New Zealand are British dominions with no exit in the mod, so they reach the US-led bloc only through Britain.
- An empire leader is warned at month 12 of the 24-month dissolution clock (`cwp_bloc.5`). Membership of a Non-Aligned bloc counts as unaligned for the Non-Aligned Leader entry (`cwp_bloc_unaligned_membership`).
- Unverified in game: `neighbors_power_bloc` on a global-variable chain, `has_interest_marker_in_region` on `capital.region`, `relations:prev` inside a global-variable scope in a script value.
- Atlantic choice (Jack 19 Dec 2026, chosen over "decline only" and "no empire blocs at start"): a colonial-empire bloc leader on the Western side, at neutral or better terms and peace with the Western camp leader (which leads a superpower-led bloc), with no national militia, and under Eastern threat (cold or worse relations with the Eastern leader, or 15+ countries in the Eastern camp) gets `cwp_bloc.3` at most every three years from `cwp_bloc_imperial_update`. Option a (`cwp_bloc_atlantic_join`) dissolves its empire bloc, sets `cwp_bloc_postimperial_var` and joins the Western leader's bloc a day later (`cwp_bloc.4`), subjects and dominions with it. Option b keeps the empire bloc under Imperial Decline. AI odds per ask are about 35-40% early (option a 10, +5 each for hostile relations with the Eastern leader, tide tier 2, cohesion under 50% and friendly relations with the Western leader, +10 at tier 3; option b 30, +15 below cordial with the Western leader, +5 at great-power rank), so about 70-80% join within three asks. Target shares: Britain in the US-led bloc by 1955 in 60-80% of runs, France 50-70%.
