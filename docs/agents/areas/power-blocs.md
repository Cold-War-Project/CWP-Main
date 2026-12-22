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
| A follower of a camp leader (in its camp, cordial or better with it) does not found its own bloc. Who may found a Non-Aligned bloc: see the 22 Dec tuning below. | `cwp_bloc_camp_follower`, every `will_form_power_bloc` |
| `force_become_subject` cannot target a recognised state. | `zz_vanilla_diplomatic_actions.txt` |
| Imperial Decline: a colonial-empire bloc loses 10/20/35/50 cohesion at tide tiers 1-4, less 15 for an active colonial emergency, 15 for colonial development funds and 20 for an Imperial Commitment (5% of weekly revenue for 5 years). | `cwp_bloc_imperial_update`, `cwp_bloc_imperial_decline_value`, `cwp_woc_imperial_commitment_button` |
| At tier 3 or above, an empire bloc that spends 24 months running under 25% cohesion or with a net decline of 35 or more is dissolved (`destroy_power_bloc`). After the Winds of Change concludes nothing is left to pay for, so empire blocs dissolve within two years. The former leader gets +100 for 10 years toward the bloc of its camp's superpower and cannot refound an empire bloc in that time. The Winds of Change journal entry is shown to every empire bloc leader so the Imperial Commitment button stays reachable. | `cwp_bloc_empire_dissolved`, `cwp_bloc.1`, `cwp_bloc.2` |
| Join and stay terms: -150 for a former colony toward its old ruler's bloc; -50 toward any empire bloc from tier 3; -150 for a non-communist in an ideological union or a communist in a military treaty organization. | `cwp_ai_invite_to_power_bloc.txt` |
| Non-Aligned Movement identity (`identity_cwp_non_aligned`, no DLC gate): free exit, 40% base cohesion, +5 per member up to +40, -20 per member allied to a camp leader. Who may found and join: see the 22 Dec tuning; generic bloc names are not used for it; former colonies get +75 to join. | `common/power_bloc_identities/cwp_power_bloc_identities.txt` |
| Ideological union: a communist member may leave only at leverage advantage 10 or less (30 if no longer communist); the AI picks it only as a communist founder. Cultural blocs lost their language-family weight. | `zz_vanilla_power_bloc_identities.txt` |

## Observer-run targets

Per decade: sovereign and subject members of each bloc; at least 12 sovereign Western members by 1960 and at least 3 sovereign Eastern members; empire blocs dissolving in a median year of 1960-70 when nobody pays; under 15% of new states joining their former ruler's bloc within five years; a Non-Aligned bloc of 3-25 members by 1965 in most runs; no member held more than two years by the opposite camp.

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
- Jack 12 Dec, national militia: the military treaty identity's militia cost is -2 (was -5) and only after 5 years in the bloc (since 22 Dec sovereign members only, and a former colony freed inside the bloc gets five years from independence); leaders of a military treaty bloc may impose their army law (`cwp_bloc_military_treaty_leader`, AI `ai_impose_chance` on professional army and mass conscription), and members cannot newly enact national militia. Protectorate treaties with recognised states are refused.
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
- Atlantic choice (Jack 19 Dec 2026, chosen over "decline only" and "no empire blocs at start"): a colonial-empire bloc leader on the Western side, at neutral or better terms and peace with the Western camp leader (which leads a superpower-led bloc), with no national militia, and under Eastern threat (a Berlin blockade under way or over, 13+ countries in the Eastern camp, or hostile relations with the Eastern leader) gets `cwp_bloc.3` at most every three years from `cwp_bloc_imperial_update`. Option a (`cwp_bloc_atlantic_join`) dissolves its empire bloc, sets `cwp_bloc_postimperial_var` and joins the Western leader's bloc a day later (`cwp_bloc.4`), subjects and dominions with it. Option b keeps the empire bloc under Imperial Decline. AI odds per ask are about 30-36% early (option a 15, +5 each for hostile relations with the Eastern leader, tide tier 2, cohesion under 50% and friendly relations with the Western leader, +10 at tier 3; option b 30, +15 below cordial with the Western leader, +5 at great-power rank), so about 65-75% join within three asks. Target shares: Britain in the US-led bloc by 1955 in 60-80% of runs, France 50-70%.

## Tuning after run ca3053812 (22 Dec 2026)

One run, six sampled saves: the US-led bloc had 23 sovereign members in 1955 and 44 in 1960 (Finland, Ireland, and most new African states), no Non-Aligned bloc had a second member, Turkey joined no bloc. Causes and changes:

- **New states were born inside their ruler's bloc.** A colony freed other than by `make_independent` can stay in the bloc, so Belgian, and after the Atlantic choice British, colonies became sovereign members of the US-led bloc (inferred from the member lists and from the explicit `leave_power_bloc` in the Austrian and German content). `cwp_bloc_new_state_review` (monthly, once per former colony) makes an AI-led new state leave unless it is tied to the leader, under communist threat, or was a superpower's own colony on cordial terms. It always leaves a colonial empire's bloc. Colonies the Winds of Change never tracked are not covered.
- **Joining was close to automatic.** An invitation needs 200 leverage, worth +100; with the superpower bonus and a cohesive bloc a neutral started near +200. `cwp_bloc_stands_apart_from` (non-communist, no tie, no communist threat) now takes -250 toward a superpower-led bloc (`DIPLOMATIC_ACCEPTANCE_OUTSIDE_CAMPS`; former colonies -300, states of the leader's own hemisphere in the Americas -75; since 22 Dec, neutrals by pledge or tradition -500) and its leverage counts for at most +100. Joining only; stay terms are unchanged.
- **Communist threat** (`cwp_bloc_under_communist_threat`): a communist revolution, cold relations with a communist neighbour, or poor relations with the Eastern leader on its bloc's border.
- **Treaties.** The join-power-bloc treaty article was a second way in with its own score; `zz_vanilla_treaty_article_join_power_bloc.txt` (vanilla copy, re-diff after updates) applies the same reluctance.
- **Turkey and Greece** started at neutral relations with the USSR, so the front-line term never applied. They now start at -50 and -40.
- **Non-Aligned Movement.** Any state cordial with the USA counted as its follower, which barred most candidates; `cwp_bloc_can_be_nonaligned` now asks for ties, a communist revolution and bloc membership instead, and shuts out countries that ruled a tracked colony. Its leader may invite a candidate on neutral or better terms without leverage (`cwp_bloc_nonaligned_candidate_for`), and AI candidates also join by themselves at 0.4-3% a month, slower from 15 members (`cwp_bloc_nonaligned_accession`), because the AI's invitations rest on leverage. A player may found it earlier; the AI founds it only after the Afro-Asian conference (`cwp_woc_afro_asian_conference`, eight free former colonies), by a state of the right outlook (`cwp_bloc_nonaligned_by_outlook`, see the 1956 read of 528c902ee) at major-power rank or as a former colony of minor-power rank (`MIN_RANK_TO_FORM_POWER_BLOC = 4`, `country_can_form_power_bloc`), if no other country leads a Non-Aligned bloc. That rank rule lets a player's former colony of minor rank found any bloc type; the AI founds only the Non-Aligned one there. The test sits in the default AI strategy, so every strategy can found it.
- Target for the Non-Aligned bloc by 1965: 3-25 members (was 3-10; the 1961 Belgrade conference had 25 full members).
- Shortest useful test: an observer run to 1962. Read sovereign members per bloc in 1955 and 1960-62: US-led 15-28, Finland and Ireland usually outside, under a third of former colonies inside, one Non-Aligned bloc with at least 3 members if the conference has met.
- Unverified in game: inviting without leverage, `max` inside a conditional in the leverage term, founding by a minor power, `power_bloc.power_bloc_leader` read for a country in no bloc.

## Fixes after the 1962 run of a10b38395 (22 Dec 2026)

Read from the 1955 and 1961 saves. The satellites were in the Soviet bloc as subjects. China stood outside it at -56 relations with the USSR.

- **Britain and France were never asked the Atlantic question.** Relations with the USSR froze at -10 and -40 (cold is -50) and the Eastern camp at 14 countries against a gate of 15. The gate went to 10 (too early, see the 1962 read of 44d74fa96); option a's base weight is 15 (was 10), because the real odds in that state were about 22% an ask.
- **Turkey, Greece, West Germany and Japan could not be invited.** They were willing, but an invitation needs a leverage lead of 200 and the US-led bloc led by 55 in Turkey, 24 in Japan, and trailed in Greece and West Germany. `cwp_bloc_protection_accession`: an AI state bound to the Western leader applies by itself at 3% a month, one under communist threat at 1.5% (a former colony only 0.4%), given cordial relations and no pledge or tradition of neutrality (`cwp_ai_motive_neutral`, the Austrian and German neutrality modifiers). South Korea had the leverage (464) and still stayed out, for a reason not found; it can now apply too. A former empire leader counts as bound for 10 years, a second way in for Britain and France.
- **Former colonies** now take -300 toward any colonial empire's bloc, by invitation or treaty, not -150 toward their own ruler's (Ghana and Papua had joined Britain's).
- **Italy** joined the Soviet bloc as a council republic, proclaimed after the 1946 referendum: the AI preferred a people's republic whenever communists sat in the coalition. `cwp_iq.2` now offers it only under Soviet pressure or a communist-led government (the largest group in government has a communist leader).
- Not touched: only 7 former colonies were free in 1955 and 20 in 1961, so the British bloc still counted 29 subjects.
- Targets for the next run to 1962: Britain in the US-led bloc in 60-80% of runs by 1955 and France in 50-70% (one run proves only that they are asked); at least three of Turkey, Greece, West Germany, Japan and South Korea in it by 1962; US-led bloc 20-30 sovereign members.

## Read of the 1956 run of 907683274 (22 Dec 2026)

- **Result:** 28 sovereign members in the US-led bloc in January 1956: 13 European (with Turkey), 9 in the Americas (with the USA) and 6 in Asia. Joins slowed from 6 in 1950 (France among them) to 2 in 1951, 1 in 1952, 2 in 1953, 1 in 1954 and none in 1955. Britain and France asked and joined. All seven freed former colonies outside the bloc.
- **Switzerland** accepted an invitation in October 1953. Austria is a Soviet subject and so part of the Soviet bloc; Switzerland borders it and stood at -100 with the USSR, so it counted as under communist threat and lost the reluctance to join. `cwp_bloc_keeps_neutrality` (a neutrality pledge or settlement, or the tradition of Switzerland, Sweden, Finland and Ireland) now outranks threat in `cwp_bloc_stands_apart_from`, and such a state takes -500 by invitation or treaty and is no longer invited against its will. A neutral Germany released from American occupation no longer counts as tied to the USA.
- **Persia** (1954) and **Xinjiang** (1950) applied under communist threat (-100 with the USSR and a border with its bloc, 20 and 50 with the USA). Neither has a neutrality; this is the rule working as meant, and Persia's is close to the Baghdad Pact of 1955.
- **West Germany** was still occupied because France never joined the Trizone, so no Federal Republic was proclaimed. That entry is not changed by this branch; see germany.md.
- **Expected plateau:** 27-35 sovereign members through the 1960s. Candidates left with a leverage lead over 200 and a hemisphere discount: Argentina, Chile, Colombia, Costa Rica, El Salvador, Panama and the Dominican Republic, four of them on poor terms with the USA. Not tested: what happens when Britain's and France's roughly 50 subjects, now inside the US-led bloc, are freed.

## Read of the 1956 save of the long run (44d74fa96, 22 Dec 2026)

- **US-led bloc cohesion 31.** The military treaty identity took 2 cohesion for every member on national militia after five years in the bloc, subjects included. Britain joined in December 1946 and France in January 1950, so 39 militia subjects and 3 sovereign states were past the grace period: -84. The previous run's January 1956 save fits the same sum (13 past it, -26, cohesion 70.7); allowing for each bloc's worst relations with its leader, both come to about 125 without the militia cost. Only sovereign members count now, which would leave this bloc near its cap of 100.
- **West Germany** became sovereign by early 1954 at the latest, stayed in the bloc and was **expelled by the USA** on 11 May 1955 (diplomatic catalyst `catalyst_kicked_out_of_bloc` in the save). See the 1962 read below.
- **Czechoslovakia** is a legible outcome: its people's democracy entry ended in `democracy_survives` (target 70-85% sovietized), it is a parliamentary republic at -100 with the USSR and 20 with the USA, and it joined in November 1954.
- **Britain** took the Atlantic choice in December 1946: the Eastern camp starts at 8 countries and passed the gate of 10 when Bulgaria and Poland became council republics that November.

## Read of the 1962 save of the long run (44d74fa96, 22 Dec 2026)

US-led bloc: 26 sovereign members, cohesion 40.4 (40 cohesion in the Non-Aligned bloc of 9). France, Italy, West Germany and Czechoslovakia were out.

- **The USA expelled them.** The saves record the expulsion of West Germany (May 1955) and France (30 June 1960). Italy (September 1958) and Czechoslovakia (July 1958) are inferred: the record had lapsed, but the scores for staying were positive for Italy and France. The AI leader expels a member when its score passes 100 (`POWER_BLOC_KICK_MEMBER_*` in the vanilla AI defines): 5 per point of cohesion under 40, so 45 at 31, plus poor relations and a hostile attitude.
- **Fix 1:** only sovereign members' militias cost cohesion (above), which keeps the bloc well over 40.
- **Fix 2:** `POWER_BLOC_KICK_MEMBER_LOW_COHESION_THRESHOLD` is 20 (vanilla 40) for all AI blocs, so low cohesion alone cannot reach the expulsion score, even in a young Non-Aligned bloc near 0.
- **The Atlantic question** now waits for Soviet pressure: a Berlin blockade (under way or over), 13 countries in the Eastern camp, or hostile relations with the Eastern leader. Cold relations alone no longer do. Expected first ask: 1948-49, so about three asks by 1955; that rests on the AI Soviet Union blockading Berlin (seen in all three runs with saves), so read the first-ask date in each run.

## Read of the 1956 save of 528c902ee (22 Dec 2026)

- **Worked:** US-led bloc at 100 cohesion with 20 sovereign members and no expulsions; France joined in January 1955. Britain kept its own bloc, which is a permitted outcome.
- **East Germany** is missing because Germany reunited as a neutral state (`cwp_gq_neutral_unification`) and annexed it. That Germany, a great industrial state outside every bloc, passed the founding test (major-power rank, no tie to a camp leader) and founded the Non-Aligned Movement on 13 October 1950, once eight former colonies were free.
- **31 members** joined because every state tied to neither camp leader counted as a natural member: +100 to accept and a monthly chance to join. That took in Sweden, Finland, Austria, Spain, Czechoslovakia and eleven Latin American republics.
- **Fix:** `cwp_bloc_nonaligned_by_outlook` describes who gathered at Bandung (1955) and Belgrade (1961): former colonies, African and Asian states no camp leader has occupied in the last 20 years, and communist states outside the Eastern bloc; never a state neutral by pledge or tradition. AI founding and joining need it; others take -200 to an invitation or treaty instead of the +100. A player outside this group may still found the bloc, and a player's bloc may still invite them.
- Of that run's 31 members about half would qualify in 1956. The number should then follow decolonization, slowed from 15 members on.
- **Who can found it:** the AI needs major-power rank, or minor-power rank as a tracked former colony, so India and Indonesia are the likely founders. Egypt and Yugoslavia are not tracked former colonies and need major-power rank. China qualifies if it is a major power on poor terms with the USSR (it sat at Bandung but never joined); that is accepted, not intended.
- A state neutral by pledge or tradition no longer founds a bloc of any kind under the AI (`will_form_power_bloc` in the diplomatic strategies), so a neutral Germany at great-power rank cannot found a rival one either.

## Read of the 1956 and 1962 saves of 2696b70f5 (22 Dec 2026)

- **Both Germanys are in the blocs**, as subjects: West Germany under the Occupation Statute, East Germany under the Soviet Control Commission. The run table reported them as "no bloc" because its subject list lacks `occupation_statute`, `soviet_control_commission` and `military_occupation` (Austria).
- They were still occupied in 1962 because the West gave up Berlin in 1948 (about 5% of blockades, `cwp_german_question.5` and `.19`): -1 a month for ten years against inputs of at most about +1.25. The western bar stood at 56.5 in 1956 and 73 in 1962, so sovereignty is due around 1965, and the GDR's and Austria's wait for it. Fair variation of the German question, not a bloc fault.
- **The Eastern bloc had no sovereign members** although Yugoslavia, Vietnam and North Korea were communist. In four of six runs read, North Korea left the bloc when its occupation ended in 1950 and stayed out, at relations up to 100. The yearly pull into the patron's bloc (`cwp_tmpl_cs_bloc_pull`, cold-war-templates.md) asked for minor-power rank, and North Korea, Vietnam, Yugoslavia and mostly China rank below it. The floor now holds only for regimes with a strong base of their own (score 5 and up), which leaves Yugoslavia, and usually Vietnam and China, to invitations. North Korea scores 3 while its army sits in government and South Korea is in the Western camp, so expect 12% a year, about half of runs within six years. An occupation that ends while a bloc crisis or labour unrest entry is open sets `cwp_ebloc_independence`, which bars the pull for ten years.
