# Handover: foreign governors leave when direct rule ends

Jack (2026-12-10): a British or American governor or military governor must not stay on as the ruler of a state that is no longer ruled from outside. A truly post-colonial or post-occupation state gets a ruler of a local culture, a historical figure where one is there. The 1991 AAR of CWP2 b66e35e3d found Wavell ruling India to 1956 and Hodge ruling Korea to the early 1970s.

## The rule

One general condition, no tags or dates (no-scripted-history rule).

- **Direct rule from outside** (`cwp_handover_administered_from_outside`, `common/scripted_triggers/cwp_handover_triggers.txt`): the country is a subject and has the colonial administration law, an occupation subject type (`military_occupation`, `occupation_statute`, `soviet_control_commission`) or a governor government type (`gov_colonial_administration_fallback`, `gov_military_occupation`, `gov_cwp_crown_colony_governor`, `gov_cwp_dominion_governor_general`). An independent country that still carries one of those laws or types does not count: nobody administers it. A realm of the shared crown under its governor-general (a dominion such as Canada that lost its parliament) is left to the crown system and does not count.
- **Marking:** while that holds, a ruler who is not of a primary culture of the country but is of a primary culture of its overlord (an official of the colonial power or occupier) gets the character variable `cwp_handover_governor_var`. The overlord test keeps native rulers of a minority culture safe (the Sultan of Zanzibar is Arab in a country whose primary culture is listed as Shona, which looks like a data error of its own). This runs at game start (the 1946 governors) and monthly, so governors appointed later are marked too.
- **Handover:** in a month when the country is no longer under direct rule and its ruler is marked and still not of a primary culture, `cwp_handover_install_local_ruler` seats a successor. It does not matter how direct rule ended: decolonization, a release, an independence war, an occupation that closes, or a colony turned puppet once it drops the colonial law and governor government type (a puppet that keeps `law_colonial_administration` still counts as administered).
- **Sovereign realms under a governor (AAR 5, Dec 2026):** while a country is administered, its overlord is remembered (`cwp_handover_former_overlord_var`). A country that is not a subject but still has a governor government (`cwp_handover_governor_government`, the four types above), whose ruler is not local but of a primary culture of that former overlord or of the crown it shares (`cwp_shared_crown_var`), gets the same handover even if the ruler was never marked: for example an English ruler the engine seats in a sovereign India still under `gov_cwp_dominion_governor_general` (AAR 5 had Wavell ruling a sovereign India to 1966). A governor-general seated by the crown system itself (`cwp_gg_var`, e.g. a 1946 British Governor-General of Canada after Canada loses its parliament) is left to that system. `gov_cwp_dominion` and the minority-rule dominion are left out: there the Prime Minister rules, and a settler Prime Minister is legitimate.
- **Local culture at independence (Jack, 11 Dec 2026):** in the month colonial rule ends (`cwp_handover_administered_var` is set while `cwp_handover_colonial_rule` holds: the colonial law or a colonial governor type; military occupations and occupation statutes do not count), `cwp_handover_take_local_culture` runs before the successor is chosen. Every culture with a homeland in the capital state and at least 20% of its population becomes primary; a primary culture of the former overlord with no homeland in the capital and under half the population stops being primary (at least one primary culture always stays). Then pop IG support is recalculated. This is vanilla's `colonial_administration_events.2` option b, made general. A colonial administration may keep the metropole's culture as primary while it lasts (as vanilla's East India Company does), so a governor is also marked when their culture is primary in the colony only because it is the metropole's (no homeland in the capital state).
- **Successor** (politics paradigm, `/politics-paradigm.md` in project memory: the ruler comes from the IG that holds power, not from a background):
  1. under a hereditary government, a local heir;
  2. else the leader of the strongest IG in government (with no IG in government, the strongest IG overall), if local and historical;
  3. else that IG's most popular local historical politician or general (the 1946 roster and the figure pool);
  4. else its leader, if local;
  5. else its most popular local politician or general;
  6. else a new character of a main primary culture (a random one among those with at least 20% of the population, else any primary culture), created in that IG.

  The successor's place in the IG then follows the engine rule for the transfer of power ([characters.md](characters.md)): under a presidential or parliamentary government they are made its leader, under a dictatorial or hereditary one they stop leading it, as `cwp_crown_post_change_to_governor` does.
- **Guards:** the governor gets `cwp_handover_replaced_var`, so the install runs once per governor. The governor is retired at the next monthly check even if the handover did not take, and the engine then picks a ruler by the transfer of power. The successor gets `cwp_handover_successor_var`, and `cwp_crown_change_to_parliamentary` (its branch for a ruling governor-general) skips such a ruler, so a national leader seated under the governor-general type is not later moved into the background governor-general role.
- **The governor** stops leading any IG at once and is retired, hidden, at the next monthly check, so the event can still name them.
- **The administration leaves too:** where the governor's culture is under 5% of the population, every other non-immortal character of that culture who is not of a primary culture (IG leaders, politicians, and commanders unless the country is at war) retires, hidden, at the handover. A settled minority of that culture keeps its people. The engine should fill the empty IG leaderships [VERIFY in game].
- **Event** `cwp_handover.1` (players only; one option, since it formalises a transfer that has happened; a second description for a succeeding heir). The change runs for AI countries too.

Files: `common/scripted_effects/cwp_handover_effects.txt`, `common/on_actions/cwp_handover_on_actions.txt` (chained into `on_game_started` and `on_monthly_pulse_country`), `events/cwp_handover_events.txt`, `localization/english/cwp/government/cwp_handover_l_english.yml`.

## Compared with vanilla (1.15.3, read 10 Dec 2026)

- Vanilla never picks or creates a ruler at independence. Where the primary culture changes (Ceylon, Bengal via `bic_become_bengal_effect`, Java and Indonesia, `colonial_administration_events.2` option b) it retires every character of the outgoing culture (European heritage, or each removed primary) and lets the engine generate rulers and IG leaders. Plain independence (`on_become_independent`, `independence.2`) leaves the ruler in place, which is the gap this rule closes.
- The only vanilla path that names a successor (`alk_breakup.1` option e) exiles the ruler and seats the politician whose IG has the most clout, as this rule does.
- This rule follows vanilla in retiring the colonial power's characters, but keys it on the governor's culture rather than a European heritage group, so a Soviet or American occupation counts too, and it is general rather than per tag.
- The culture swap is taken over (above). Not taken over: vanilla's IG ideology resets (colonialist to laissez-faire) and the government-type popup `independence.2`. Government types after independence belong to the AAR-fixes thread.


## What it does not cover

- **Government types** that do not update after independence (India still a "Dominion", Pakistan a "Colonial Administration" in 1991): the AAR-fixes thread owns that. A local ruler seated under `gov_cwp_dominion_governor_general` still carries the Governor-General title until the government type changes.
- **A local ruler under occupation** (Tokuda in occupied Japan) is by design.
- **Rulers who never die** (Bierut in Poland to about 1975) and "Blank Name" generated names are separate problems.
- **A settler colony** whose settler culture is primary: its rulers are local by this rule and are never marked. A state on the 1946 settler law package (`cwp_settler_state_var`: SAF, MTB, NAM) also skips the local-culture swap at independence, so its settler primaries stay and minority rule can open (18 Dec 2026, usa-africa.md). A governor whose culture was primary under colonial rule but stops being primary after independence is not replaced either; this is rare and left as it is.
- A governor whose culture is not primary in the overlord either (for example an Irish governor of a British colony, as the UK's primary cultures are English, Scottish and Welsh) is not marked. Rare; widen the test if a run shows one.
- Under a hereditary government with no local heir, an IG member takes over but a foreign heir stays heir.
- A ruler of another culture who reaches power later through normal politics is left alone: only marked governors are replaced.

## Not yet verified in game

- Launch check and an observer run through a handover (Korea's occupation exit, India's transfer of power, a Winds of Change colony).
- That `create_character` with `ruler = yes` and an IG scope seats the new ruler under every transfer of power.
