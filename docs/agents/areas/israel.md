# Area notes: Israel (`cwp_isr_`)

Built 18 Dec 2026 from the judged build spec (plan B base with plan A's `on_become_independent` hook, Uganda site, Birobidzhan as a co-equal Soviet choice and Arab war-leader list). Background: eight long runs (AARs 10-15 and earlier) in which Israel never formed; Britain released Palestine whole or made it English-primary, and in AAR 14 Jewish characters ruled an Arab Palestine through the figure pool's PAL fallback.

## The rule this area breaks, on purpose

**Israel is a recorded exception to the no-scripted-history rule** (Jack, 18 Dec 2026: "let's record this as an exception to the scripted history rule, because otherwise it's just not going to work"). The Palestine Question entry may railroad: it creates the Jewish state by script, at the latest when a backstop date runs out. Also recorded in [instruction-changes.md](../instruction-changes.md). Every other project rule applies: JE costs (influence for diplomacy, authority/bureaucracy for administration, money as a timed share of weekly revenue through `cwp_cost_s/m/l`), loc style, war support only through `war_support_from_journal_entries`, no DLC.

Defaults taken for Jack's three open questions: no population transfer or refugee flight is scripted (the engine's war devastation and migration decide); Israel gets a claim on `STATE_PALESTINE` when it is founded (Jerusalem's ~110,000 Jews stay in the Arab rump by the map rule); the Suriname state is named "Freeland".

## Cultures

`israelite` is gone. Palestine's Jews are vanilla `ashkenazi` and `sephardic`: coast 430,000 / 107,792, Jerusalem hills 72,000 / 38,258 (estimate: about 78/22 on the coast from the 1948 census share of Sephardi and Mizrahi Jews, 65/35 in Jerusalem for the Old Yishuv; totals unchanged). `STATE_COASTAL_PLAIN` is an ashkenazi and sephardic homeland (and Arab); `STATE_PALESTINE` is Arab only. Ashkenazi and sephardic fervor 15 (Yishuv). ISR's cultures are `{ ashkenazi sephardic }`. The figure pool's ISR rows no longer fall back to PAL, so no Israeli figure spawns in Arab Palestine. `STATE_PALESTINE_jewish` ("Judea and Samaria") reads the owner's primary culture. Ashkenazi pops exist across Europe, the USSR and the USA; without a homeland there and under 10% everywhere, no movement should form outside Palestine (check in the first AAR).

## `je_cwp_isr_mandate` "The Palestine Question"

Files: `common/journal_entries/cwp_isr.txt`, `scripted_buttons/cwp_isr_buttons.txt`, `scripted_effects/cwp_isr_effects.txt` (variable contract in its header), `scripted_triggers/cwp_isr_triggers.txt`, `static_modifiers/cwp_isr_modifiers.txt`, `script_values/cwp_isr_values.txt`, `on_actions/cwp_isr_on_actions.txt`, `events/cwp_mena/cwp_isr_events.txt` (namespace `cwp_isr`), `localization/english/cwp/mena/cwp_isr_l_english.yml`. Group `je_group_cwp_decolonization`. Pattern: pressure with a cost (9) plus buttons (3) and map colouring (8); no bar.

- **Seed and holder.** The seed is the `STATE_COASTAL_PLAIN` state not owned by a Jewish state (ashkenazi or sephardic primary), largest population; the holder is its owner's top overlord, or the owner. Kept in globals (`cwp_isr_seed`, `cwp_isr_seed_owner`, `cwp_isr_holder`) by the global monthly pulse. Nothing reads PAL's tag or primary culture.
- **Opens** at game start and on any later month: no Jewish state on the coast, not founded or closed, Jews 15% or more of the seed, the holder lacks the entry. Sets `cwp_isr_case` on the seed owner (permanent; read by the partition tracker and decolonization), the backstop if unset, and fires `cwp_isr.1` a week later.
- **Months, not dates.** `global_var:cwp_isr_month` counts months from 1946.1. The backstop is month 36 (1949.1.1); the garrison button, `cwp_isr.3` c and `cwp_isr.8` b each push it 12 months, all capped at month 53 (1950.6.1). The tooltip shows months left (`cwp_isr_backstop_months_left`), not a date (deviation from the spec's "By [date]": a date cannot be stored in a variable).
- **Pressure.** While the holder rules the seed and has not announced the end of the Mandate: `cwp_isr_security_cost` at `cwp_cost_s`, `cwp_cost_m` once the entry has been open 24 months.
- **Buttons** (holder): Refer the Mandate to the UN (UN member, the seed is a dependency, once; influence -10% 12 m; +10 relations USA and RUS; `cwp_isr.3` in 150, 180 or 210 days); Enforce the White Paper (a standing stance, toggle button, `cwp_stance_isr_white_paper`: `cwp_cost_s` renewed monthly while in force; the seed owner carries `cwp_isr_white_paper` (migration pull and mass-migration attraction -50%) with no duration; the first adoption gives +15 relations with every independent Arab state and Jewish fervor target x2 for a year; it ends with the Mandate, the end-of-Mandate announcement, default or the player); Admit the Displaced Persons (once; authority -5% 12 m; +20 relations USA; 100,000 ashkenazi pops on the seed, one lump); Reinforce the Garrison (twice, `cwp-grind-ok`: a capped one-shot; `cwp_cost_m` 12 m; unit defense +10% 12 m; backstop +12 m, capped); Announce the End of the Mandate (free; countdown 6, recognized, ends the security cost; AI 0, 50 after the report, +100 from 1948.3.1).
- **Events:** `.1` the question (a negotiate: influence -5% 6 m; b White Paper free for a year); `.3` the committee reports (a lay down: countdown 6; b partition plan: countdown 6 and +30 relations with Israel at the proclamation; c remain: backstop +12); `.8` untenable (backstop reached, no countdown: a countdown 3; b stay: backstop +12 once, then the proclamation comes at the new backstop whatever happens); `.9` hidden wrapper of `cwp_isr_proclaim` (debug).
- **Railroad.** A countdown proclaims at 0 (recognized). Otherwise month 53 proclaims whatever the holder does, and so does the backstop after `.8` b (unrecognized, sovereign = the seed's former owner, through `cwp_recognition_mark_unrecognized`, which gives it claims). A seed owner at war waits up to 24 months past the backstop. A failed creation waits a month (`cwp_isr_retry`).
- **Holder hand-over (review fixes).** When the entry moves to a new holder (tick hand-over, invalid outcome, re-open) `cwp_isr_reset_holder_state` clears `cwp_isr_withdrawn`, `_countdown`, `_consent`, `_referred`, `_reported` and `_untenable_sent`. A new independent owner proclaims only if `cwp_isr_may_proclaim` and no `cwp_isr_retry` (case H: otherwise it waits, up to 24 months past the backstop). Consent (recognition) is set by `cwp_isr_start_countdown` only when the seed owner is the holder's subject; the withdraw button and `cwp_isr.8` a require `cwp_isr_seed_is_dependency`. The war leader is the independent rump only if the seed owner was independent when `cwp_isr_proclaim` began (global `cwp_isr_from_was_independent`, cleared after the pick), so a normal-path PAL, made independent by the proclamation, does not lead. `cwp_isr_founded` is set as soon as Israel holds the seed. `cwp_isr_east_africa_host` needs an imperialist-leaning host or no war between it and the Rift Valley's owner (no colonial-war trigger exists in the repo).
- **Hook D (plan A).** `on_become_independent`: a newly independent owner of the seed, not Jewish, from 1947.6.1: proclaim now, unrecognized against it (it leads the war). Before 1947.6.1, or when the coast passes to anyone else (G), the holder's entry ends (hidden invalid) and the monthly pulse reopens it for the new holder (no UN button for a non-dependency, so the backstop rules). The monthly pulse treats an independent non-Jewish conqueror of the seed the same way.
- **E** (Palestine made English-primary) has no effect: nothing reads PAL's culture. **F** (a Jewish state already holds the coast): success, no creation, the owner gets the Ingathering entry. **I** (Jews under 10% of the seed, no Israel): `cwp_isr_closed`.

### The proclamation (`cwp_isr_proclaim`)

Creates ISR on the seed (`create_country` with origin = the seed owner) or gives the seed to an existing ISR, and reads the seed's owner back. Then: independent, ashkenazi + sephardic primary, `cwp_new_state_constitution` with the holder as metropole, recognized or unrecognized as above, `cwp_former_colony`, `cwp_new_nation` (10 y decaying), `cwp_isr_haganah` (unit defense +20%, 36 m), a claim on `STATE_PALESTINE`. Every ashkenazi or sephardic character of the former owner except its ruler moves to Israel (`transfer_character`); Ben-Gurion (`PAL_david_ben_gurion`) becomes ruler, else the most popular Trade Unions politician (deviation: the spec said the oldest; `order_by = popularity` is the form used in the repo). After a withdrawal the rest of the Mandate, if still the holder's subject, gets `cwp_decolonization_negotiated_independence`. Globals `cwp_isr_founded`, `cwp_isr_site_palestine`; the holder's entry ends gold; `cwp_isr.4` to Israel, the holder and the Arab neighbours; `cwp_isr.5` to the war leader in 3 days and the other Arab neighbours in 7; Israel gets `je_cwp_isr_ingathering`. Every step writes to debug.log (`cwp_isr:`).

### The first Arab-Israeli war

`cwp_isr.5` goes to every independent Arab-primary neighbour of Israel or the rump (and the rump itself). Leader: the rump if it is an independent Arab state (D), else the first existing of EGY, EOT, SYR, IRQ, else the largest army (`army_power_projection`). a "Send the army": a claim on the coastal plain and `cwp_isr_intervener`; the first to accept opens `dp_conquer_state` against Israel's coastal-plain state (`war = yes`), later accepters join that war on the monthly pulse (`join_war`, the NATO pattern). AI 80, -40 imperialist-leaning or allied with the holder (a treaty with an alliance article), -30 at war. b "Stay out": -10 relations with the leader. War support (`cwp_isr_war_support`, one `add` in `war_support_from_journal_entries`): Israel +3 while it holds its capital; an intervener six months on that does not hold Israel's capital -2. `cwp_isr.7` (Israel, after three months at war with no intervener): a sign (+10 relations with each intervener) or b refuse (`cwp_isr_mobilized` unit offense +5%, `cwp_cost_s` 24 m). Peace is the engine's.

## `je_cwp_isr_ingathering` "Ingathering of the Exiles" (Israel)

Native bar on `total_population`, goal twice the population at activation, timeout 3650 days. Stage "Law of Return" (autocomplete; open migration law; legitimacy +5 for 24 m). "Airlift a Jewish Community" (once per source country, `cwp_isr_airlifted`; `cwp_cost_m` 12 m, one operation at a time, +10 relations USA): the target is refreshed monthly, the most populous country not yet airlifted with 20,000+ ashkenazi or sephardic pops that intervened against Israel, has an exclusionary citizenship law, or is communist; a `create_mass_migration` of its larger community to Israel's capital, or 50,000 pops if the capital cannot receive one. AI 40 x `cwp_ai_money_factor`. Gold when doubled (legitimacy +5 for 60 m); hidden invalid if Israel stops being a Jewish state.

## Alternative sites (section 3)

The path closes (`cwp_isr_closed`) when Israel was founded and no longer exists before 1965, or in case I. Then the yearly pulse (`cwp_isr_offer_sites`) offers each eligible host its event, at most every 36 months per host, until one accepts (`cwp_isr_alt_done`) or any Jewish state exists. The new state is ISR (cultures ashkenazi/sephardic, ISR flag), recognized, a subject of the host, with an ashkenazi and sephardic homeland on its state and the Ingathering entry. Names: `dynamic_country_name` blocks under ISR in `cwp_country_names.txt` keyed on the capital's state region.

| Event | Host | Conditions | Options (AI) | Result |
|---|---|---|---|---|
| `.20` A Jewish Republic | owner of `STATE_CRIMEA` and/or `STATE_AMUR` | communist (`cwp_cw_is_communist_state`), 500k+ ashkenazi pops, at peace, no ethnostate/national supremacy, before 1965 | a In Crimea (20) / b In Birobidzhan (30) / c Refuse (50) | puppet; mass migration of ashkenazi Jews from the host; "Jewish Soviet Socialist Republic" / "Jewish Autonomous Republic" |
| `.21` The Freeland League Plan | owner of `STATE_GUAYANA` `region_state:NET` | established democracy, at peace, before 1960 | a Grant a charter (25, +10 UN member) / b Refuse (75) | protectorate; 30,000 ashkenazi pops; "Freeland" |
| `.22` The East Africa Offer | top overlord of a subject owning `STATE_RIFT_VALLEY` | at peace, before 1960 | a Offer the highlands (10) / b Refuse (90) | protectorate; 30,000 ashkenazi pops; "Jewish Colony of East Africa"; local unrest left to the engine |

The spec's "imperialist-leaning or no colonial war" condition for `.22` reduces to "at peace" here (the host must be at peace anyway).

## Hand-offs

- **Communal partition tracker** ([communal-partition.md](communal-partition.md)): skips and invalidates on `cwp_isr_case`; its israelite/ISR successor branch is gone.
- **Decolonization:** `cwp_has_own_decolonization_path` holds for a `cwp_isr_case` country while `cwp_isr_case_active` is set, so Transfer Power cannot release Palestine whole while the question runs. ISR's releasable keeps `ai_will_do = no`.

## Debug and hand checks

Console: `event cwp_isr.99 GBR` first (logs every `cwp_isr_` global, sets `cwp_isr_debug`, and, called as the overlord of the Rift Valley's owner, offers East Africa). Then: `.90` open now; `.91` referral done, report in 30 days; `.92` end of Mandate with a one-month countdown; `.93` proclaim now; `.94` the holder releases the seed owner (case D); `.95` the seed owner takes the holder's primary culture (case E); `.96` Israel annexed by its former owner (the path closes next month); `.97` offer Crimea/Birobidzhan; `.98` offer Suriname.

Staging hand checks: (1) 1946 start: no `je_cwp_partition` on PAL; `je_cwp_isr_mandate` on GBR; ashkenazi about 34% of the coast. (2) `.92` then wait: ISR from PAL on the coast, independent, recognized, Ben-Gurion transferred and ruling, ashkenazi + sephardic primary, PAL independent. (3) `.5` and the war start; war-support tooltip lines show. (4) Fresh game, `.94`: unrecognized ISR, PAL leads the war. (5) `.96` then `.97`/`.98`: alternative ISR appears with the right name. (6) No Israeli figure spawns in PAL. (7) `grep -rn israelite common events localization tools` shows only comments. Then one observer run to 1960 (Israel expected 1948-50).

## Unverified until launch

- `add_journal_entry` and `trigger_event` (7 days) from `on_game_started` (no root; inside `global_var:` scopes).
- `create_country` with origin = a subject: whether ISR comes out as a subject (handled with `make_independent`) and which laws it inherits; `create_country` with a saved state scope.
- `transfer_character` of IG leaders, and `set_character_as_ruler` right after; `has_template` on a transferred character; `is_ruler_of_own_country` as the ruler filter.
- `create_diplomatic_play` with `type = dp_conquer_state`, `war = yes`, `target_state = s:STATE_COASTAL_PLAIN.region_state:ISR` from an event option (the play's `possible` may block it: `aggressive_diplomatic_plays_permitted`, relations blockers); whether the play starts as a war at once; `join_war` of late accepters.
- The string-function values `"culture_percent_state(cu:ashkenazi)"` / `"culture_percent_country(cu:ashkenazi)"` with a literal culture (vanilla uses the state form; the country form only with `scope:`).
- `global_var:x >= global_var:y` and `global_var:x >= { value = global_var:y add = 24 }` comparisons; `set_global_variable` with `days`.
- `goal_add_value = { value = total_population }` (should be evaluated once at activation, so the goal is twice the founding population).
- `create_mass_migration` from an event option and from a button (eligibility checked first); `create_pop` without `pop_type`/`religion` in an effect.
- `create_diplomatic_pact` `type = puppet` / `protectorate` right after `create_country` and `make_independent`.
- `[GetPlayer.MakeScope.Var('cwp_isr_airlift_from').GetCountry.GetName]` and `[GetPlayer.MakeScope.ScriptValue('cwp_isr_backstop_months_left')|0]` in button and outcome tooltips.
- `any_war_participant` on `scope:war` in the war-support value; `any_scope_treaty = { binds = ... any_scope_article = { has_type = alliance } }` in an AI weight.
- The `.f` quotation from the White Paper of 1939 and the opening line of the Declaration of Establishment: checked from memory, not against a source text.
- No Ashkenazi movement forms outside Palestine (no homeland elsewhere, under 10% of every country).

## Not built or changed from the spec

- No independent review subagent was run on this build (the session that built it had no subagent tool); the staging review should cover it.
- `cwp_isr.4.a` reads "A new state in the Middle East." instead of "So it begins." (loc-style lists "So it begins" as a stock phrase to cut).
- `cwp_isr.21.d` does not state the July 1947 approval as fact (post-1946 events are not facts in text that can fire before or without them); it has the League ask for that approval.
- The holder's `_reason` speaks as the Mandate power ("Since 1922 we have governed Palestine"); after the entry moves to a non-British holder that sentence is inaccurate.
- The ruler of the seed's owner is not transferred even if Jewish (a country is never left without a ruler).
- The spec's `cwp_isr_site = palestine` is a set of flags (`cwp_isr_site_palestine`, `_crimea`, `_amur`, `_suriname`, `_east_africa`): variables cannot hold strings.
- Fresh loc review (Haiku/Sonnet per tiers) still to do before landing.
