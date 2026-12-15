# Area notes: communal partition of a dependency (`cwp_partition_`)

Branch `feat/mena-communal-partition` (local), stacked on `feat/mena-palestine-split`. Built 3 December 2026 at Jack's request ("map split + partition tracker"); the decolonization thread was idle, so the MENA thread built it against decolonization's hooks as they stand on CWP2, editing none of their files. Two plans and a judge (plan 1 base); fresh reviews for the no-scripted-history rule, script validity and loc style. Not yet run in game: the staging startup check is the first launch.

Prefix: the neutral `cwp_partition_` (the mechanism is general, not MENA's). Regions add flavor through loc only.

## Rule it follows

Jack, 2 December 2026: outcomes come from game systems; journal entries only guide or track. Nothing here creates, releases, annexes or transfers a country or state, declares war or changes a law. A partition happens only through the engine: the minority's cultural secession movement, a government's vanilla release action, or a war; the tracker reads who ends up owning the minority's homeland.

## Dependencies on other threads (read only)

- **Decolonization:** `cwp_is_tracked_colony` (the `cwp_colony` variable that their registration sets on the dependencies the tide acts on; tag-free to read), `cwp_metropole`, `global_var:cwp_tide_tier`, `cwp_has_imperialist_leaning_government` / `cwp_has_anticolonial_leaning_government` (AI weights), and `je_cwp_india_transfer_of_power` (India is excluded while it runs: India's partition is still decolonization's tag-scripted effect, `cwp_india_partition_effect`; replacing it with this tracker is their decision). Independence comes only from their tide and the engine's independence war goal; the tracker's withdrawal only adds liberty desire.
- **Recognition:** nothing to change. A release counts as consent (recognized); a secession is unrecognized with claims for the former sovereign, which is what the disputed-territory template opens on.
- **Asia templates (`cwp_tmpl_`):** no template script is referenced. After independence the tracker closes when the template's own opened flags appear (`cwp_tmpl_sr_opened` / `cwp_tmpl_dt_opened`, read as variables), so the two never run at once. The secessionist-region template needs a 50% share in a state and minor-power rank, so Palestine (40% Jewish in the coastal state) is likely to be tracked here throughout.
- **UN:** membership read through `cwp_io_member_un`; the referral is this feature's own flag (a UN vote on it would need the intl-orgs thread to add a proposal).

## What it does

| | `je_cwp_partition` (the dependency) | `je_cwp_partition_mandate` (the metropole, one case at a time) |
|---|---|---|
| Opens | yearly measurement (chained to `on_yearly_pulse_country`): a tracked colony where a non-primary culture holds 25% or more and has a homeland in a non-capital state the dependency owns (up to four homeland regions kept as variables `cwp_partition_region_1..4`) | with the dependency's entry |
| Tracks | communal violence (turmoil, radicals, a growing secession) in the homeland states, with map colors and six status lines | a running security cost (`cwp_cost_s`) while the violence lasts |
| Buttons | Emergency regulations (authority; suspends escalation for 12 months), Intercommunal talks (bureaucracy; counts toward a unitary state) | Reinforce the garrison (`cwp_cost_m`, 12 months), Refer to the United Nations (influence; a special committee reports a year later), Announce withdrawal (free; adds liberty desire for 36 months, ends the security cost) |
| Ends | **partition** (a country of the minority culture holds a homeland region, read from the map), **hand-off** to the templates after independence, **unitary state** (independent, 60 calm months after talks, no secession), hidden invalid (minority under 20%, no longer a tracked colony) | rule ended (no longer the overlord); hidden invalid |

Events `cwp_partition.1`-`.6`: opening choices for each side, escalation (one option raises the minority's fervor, the tracker's only push toward a secession movement), the committee's report, a secession outbreak (autonomy or crackdown), and the partition formalized (one option, since it only records what happened).

## 1946 qualifiers

On the split map with the history thread's Angola fix: **Palestine only** (Jews 32% overall, 40% of the coastal state; Arabs the primary culture). Near misses: French Cameroon (Fulani 24.3%), Burma (Karen 18%, Kachin 19%), Angola (Luba 17%). Out by rule: Cyprus (one state, and its capital is a Turkish homeland), India (no non-primary culture at 25%, and excluded while its own entry runs), Equatorial Africa (both large cultures primary), Poland (an occupation, not a tracked colony). No country is excluded by name.

## Known limits

- **Fervor:** the engine forms a cultural-minority movement only at fervor 10, and the mod started every culture at 5. Jack chose (3 Dec 2026) to set 1946 start fervor per culture from history; the history thread owns that. The tracker's escalation events keep their fervor push either way and write nothing about start fervor.
- ISR's releasable has `ai_will_do = { always = no }`, so an AI government never releases Israel.
- The map mode paints the listed homeland regions of every open case, not only the viewer's own (a world map of partition questions). Up to four homeland regions are tracked per case (`cwp_partition_region_1..4`); a fifth is not listed, and a lost region stays listed.
- Unverified until a launch: `radical_fraction` with a culture scope, `map_color` on a country JE, whether `on_yearly_pulse_country` fires for subjects.

## AAR fixes (10 Dec 2026, run b66e35e3d to 1991)

In that run Palestine became independent whole in 1952 (the mandate path worked: talks, UN referral, withdrawal), no Jewish movement ever reached 5% support (`cwp_partition_minority_organised` never set), and the entry stayed open until 1988 with violence flagged and no way to end. Causes: the build predates the history thread's 1946 start fervor (landed on CWP2 on 10 Dec, `8d7570b49`: israelite 15, sephardic 15), so every culture started at 5, under the engine's movement threshold of 10; and after independence the only endings needed a movement (partition, hand-off) or calm years that chronic turmoil never allowed.

- `cwp_partition_violence_fervor`: while communal violence lasts, the minority's fervor target rises (multiplier 3 for a year, renewed at most yearly), before and after independence; escalation option b keeps its larger push.
- New outcome **the question lapses** (white): independent, and 240 consecutive months with no organised minority movement (support under 5%, no secession growing or broken out; counter `cwp_partition_quiet_months`). Sets `cwp_partition_outcome_lapsed`.
- Not changed: ISR's releasable keeps `ai_will_do = { always = no }` (an AI government releasing a minority's state is rare in vanilla too); the 1989 breakaway of the coastal state in that run was tagged LEV, the arab-culture Levant formable, i.e. an Arab movement, not the Jewish one.

## Partition plan (15 Dec 2026, AAR 9, run 20261214-1833 da73, build 77f7142a7)

No long run so far has produced a partition: in AARs 1, 2, 5, 6, 7 and 9 Palestine is released whole and no Jewish state forms. In AAR 9 Britain made Palestine English-primary in 1946-47 (that build had no colonial minority rule), Palestine was released in 1951, and the entry lapsed in 1971 with no organised Jewish movement. Jack (11 Dec): late structural failures such as no Israel are bugs to fix. The engine path (a cultural-minority movement that radicalizes, secedes and wins its war) has never completed, so the tracker now also asks the ruling power to decide, as the fragmentation collapse does.

- **Signals** (`cwp_partition_plan_signals`, dependency): still a subject; communal violence or an organised minority now; and a UN committee report, an announced withdrawal, or 60 months of conflict in all (`cwp_partition_conflict_months`, counted while a subject, never reset); at least one state the plan would cede; no plan pending or refused in the last 60 months. Held for 6 consecutive months (`cwp_partition_plan_months`) while the metropole's mandate entry is about this dependency, they send `cwp_partition.7` to the metropole.
- **`cwp_partition.7` a, divide the territory** (`cwp_partition_carve`): every state of the dependency in a listed homeland region of the minority, not the capital, where the minority is 25% or more (`cwp_partition_cede_state`) goes to a new country of the minority. Identity: `cwp_partition_found_successor` holds one line per minority culture with a country already defined for its homeland (israelite: ISR), so the new state takes that name and flag; any other minority founds a dynamic country (`create_dynamic_country`, the fragmentation pattern). The new country is recognized, a former colony, and gets `cwp_new_nation`; the dependency gets `cwp_partition_plan_adopted` and `cwp_partition_split`, so the partition outcome fires. AI 10, +15 UN recommendation accepted, +15 withdrawal announced, +10 organised minority, +10 five years of conflict, +10 anticolonial-leaning government.
- **`cwp_partition.7` b, keep the territory whole**: 60-month cooldown, the minority's fervor target x3 for two years, and `cwp_partition_plan_rejected` on the dependency (liberty desire +0.10 a week, movement radicalism +0.10, 24 months). AI 10, +15 imperialist-leaning government, +10 no organised minority. The engine path stays open.
- **Movement push** (`REPLACE:movement_cultural_minority` in `common/political_movements/zz_vanilla_cultural_political_movements.txt`, marked `CWP`): while a case records communal violence, the named minority's pops support its movement x1.5 and the movement gets radicalism +0.1 ("Communal conflict").
- In Palestine: the coastal state (Jews about 43%) is ceded, the hills and Jerusalem stay with the dependency; ISR takes the coast, Galilee, Gaza and the Negev, as on the 2 Dec map. Wars that follow come from claims and normal diplomacy.
- Unverified until a launch: `create_country` with `state` set to a saved state scope; whether a country created from a subject is independent; `this = root.culture` inside `pop_support_weight` (root should be the pop); `this = cu:israelite` on a saved culture scope.
