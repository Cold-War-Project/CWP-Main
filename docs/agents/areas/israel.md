# Area notes: Israel (`cwp_isr_`)

Built 18 Dec 2026 from the judged build spec (plan B base with plan A's `on_become_independent` hook, Uganda site, Birobidzhan as a co-equal Soviet choice and Arab war-leader list). Background: eight long runs (AARs 10-15 and earlier) in which Israel never formed; Britain released Palestine whole or made it English-primary, and in AAR 14 Jewish characters ruled an Arab Palestine through the figure pool's PAL fallback.

## The rule this area breaks, on purpose

**Israel is a recorded exception to the no-scripted-history rule** (Jack, 18 Dec 2026: "let's record this as an exception to the scripted history rule, because otherwise it's just not going to work"). The Palestine Question entry may railroad: it creates the Jewish state by script, at the latest when a backstop date runs out. Also recorded in [instruction-changes.md](../instruction-changes.md). Every other project rule applies: JE costs (influence for diplomacy, authority/bureaucracy for administration, money as a timed share of weekly revenue through `cwp_cost_s/m/l`), loc style, war support only through `war_support_from_journal_entries`, no DLC.

Defaults taken for Jack's three open questions: no Arab population transfer or refugee flight is scripted (the engine's war devastation and migration decide; Jewish immigration waves are scripted since the nation-building build, below); Israel gets a claim on `STATE_PALESTINE` when it is founded (Jerusalem's ~110,000 Jews stay in the Arab rump by the map rule); the Suriname state is named "Freeland".

## Cultures

`israelite` is gone. Palestine's Jews are vanilla `ashkenazi` and `sephardic`: coast 430,000 / 107,792, Jerusalem hills 72,000 / 38,258 (estimate: about 78/22 on the coast from the 1948 census share of Sephardi and Mizrahi Jews, 65/35 in Jerusalem for the Old Yishuv; totals unchanged). `STATE_COASTAL_PLAIN` is an ashkenazi and sephardic homeland (and Arab); `STATE_PALESTINE` is Arab only. Ashkenazi and sephardic fervor 15 (Yishuv). ISR's cultures are `{ ashkenazi sephardic }`. The figure pool's ISR rows no longer fall back to PAL, so no Israeli figure spawns in Arab Palestine. `STATE_PALESTINE_jewish` ("Judea and Samaria") reads the owner's primary culture. Ashkenazi pops exist across Europe, the USSR and the USA; without a homeland there and under 10% everywhere, no movement should form outside Palestine (check in the first AAR).

## `je_cwp_isr_mandate` "The Palestine Question"

Files: `common/journal_entries/cwp_isr.txt`, `scripted_buttons/cwp_isr_buttons.txt`, `scripted_effects/cwp_isr_effects.txt` (variable contract in its header), `scripted_triggers/cwp_isr_triggers.txt`, `static_modifiers/cwp_isr_modifiers.txt`, `script_values/cwp_isr_values.txt`, `on_actions/cwp_isr_on_actions.txt`, `events/cwp_mena/cwp_isr_events.txt` (namespace `cwp_isr`), `localization/english/cwp/mena/cwp_isr_l_english.yml`. Group `je_group_cwp_decolonization`. Pattern: pressure with a cost (9) plus buttons (3) and map colouring (8); no bar.

- **Seed and holder.** The seed is the `STATE_COASTAL_PLAIN` state not owned by a Jewish state (ashkenazi or sephardic primary), largest population; the holder is its owner's top overlord, or the owner. Kept in globals (`cwp_isr_seed`, `cwp_isr_seed_owner`, `cwp_isr_holder`) by the global monthly pulse. Nothing reads PAL's tag or primary culture.
- **Opens** at game start and on any later month: no Jewish state on the coast, not founded or closed, Jews 15% or more of the seed, the holder lacks the entry. Sets `cwp_isr_case` on the seed owner (permanent; read by the partition tracker and decolonization), the backstop if unset, and fires `cwp_isr.1` a week later.
- **Months, not dates.** `global_var:cwp_isr_month` counts months from 1946.1. The backstop is month 36 (1949.1.1); the garrison button, `cwp_isr.3` c and `cwp_isr.8` b each push it 12 months, all capped at month 53 (1950.6.1). The tooltip shows months left (`cwp_isr_backstop_months_left`), not a date (deviation from the spec's "By [date]": a date cannot be stored in a variable).
- **Pressure.** While the holder rules the seed and has not announced the end of the Mandate: `cwp_isr_security_cost` at `cwp_cost_s`, `cwp_cost_m` once the entry has been open 24 months.
- **Buttons** (holder): Refer the Mandate to the UN (UN member, the seed is a dependency, once; influence -10% 12 m; +10 relations USA and RUS; `cwp_isr.3` in 150, 180 or 210 days); Enforce the White Paper (cd 24 m; `cwp_cost_s` 12 m; +15 relations with every independent Arab state; the seed owner gets `cwp_isr_white_paper` (migration pull and mass-migration attraction -50%) and Jewish fervor target x2 for a year); Admit the Displaced Persons (once; authority -5% 12 m; +20 relations USA; 100,000 ashkenazi pops on the seed, one lump); Reinforce the Garrison (twice; `cwp_cost_m` 12 m; unit defense +10% 12 m; backstop +12 m, capped); Announce the End of the Mandate (free; countdown 6, recognized, ends the security cost; AI 0, 50 after the report, +100 from 1948.3.1).
- **Events:** `.1` the question (a negotiate: influence -5% 6 m; b White Paper free for a year); `.3` the committee reports (a lay down: countdown 6; b partition plan: countdown 6 and +30 relations with Israel at the proclamation; c remain: backstop +12); `.8` untenable (backstop reached, no countdown: a countdown 3; b stay: backstop +12 once, then the proclamation comes at the new backstop whatever happens); `.9` hidden wrapper of `cwp_isr_proclaim` (debug).
- **Railroad.** A countdown proclaims at 0 (recognized). Otherwise month 53 proclaims whatever the holder does, and so does the backstop after `.8` b (unrecognized, sovereign = the seed's former owner, through `cwp_recognition_mark_unrecognized`, which gives it claims). A seed owner at war waits up to 24 months past the backstop. A failed creation waits a month (`cwp_isr_retry`).
- **Holder hand-over (review fixes).** When the entry moves to a new holder (tick hand-over, invalid outcome, re-open) `cwp_isr_reset_holder_state` clears `cwp_isr_withdrawn`, `_countdown`, `_consent`, `_referred`, `_reported` and `_untenable_sent`. A new independent owner proclaims only if `cwp_isr_may_proclaim` and no `cwp_isr_retry` (case H: otherwise it waits, up to 24 months past the backstop). Consent (recognition) is set by `cwp_isr_start_countdown` only when the seed owner is the holder's subject; the withdraw button and `cwp_isr.8` a require `cwp_isr_seed_is_dependency`. The war leader is the independent rump only if the seed owner was independent when `cwp_isr_proclaim` began (global `cwp_isr_from_was_independent`, cleared after the pick), so a normal-path PAL, made independent by the proclamation, does not lead. `cwp_isr_founded` is set as soon as Israel holds the seed. `cwp_isr_east_africa_host` needs an imperialist-leaning host or no war between it and the Rift Valley's owner (no colonial-war trigger exists in the repo).
- **Hook D (plan A).** `on_become_independent`: a newly independent owner of the seed, not Jewish, from 1947.6.1: proclaim now, unrecognized against it (it leads the war). Before 1947.6.1, or when the coast passes to anyone else (G), the holder's entry ends (hidden invalid) and the monthly pulse reopens it for the new holder (no UN button for a non-dependency, so the backstop rules). The monthly pulse treats an independent non-Jewish conqueror of the seed the same way.
- **E** (Palestine made English-primary) has no effect: nothing reads PAL's culture. **F** (a Jewish state already holds the coast): success, no creation, the owner gets the Ingathering entry. **I** (Jews under 10% of the seed, no Israel): `cwp_isr_closed`.

### The proclamation (`cwp_isr_proclaim`)

Creates ISR on the seed (`create_country` with origin = the seed owner) or gives the seed to an existing ISR, and reads the seed's owner back. Then: independent, ashkenazi + sephardic primary, `cwp_new_state_constitution` with the holder as metropole, recognized or unrecognized as above, `cwp_former_colony`, `cwp_new_nation` (10 y decaying), `cwp_isr_haganah` (unit defense +20%, 36 m), a claim on `STATE_PALESTINE`. Every ashkenazi or sephardic character of the former owner except its ruler moves to Israel (`transfer_character`); Ben-Gurion (`PAL_david_ben_gurion`) becomes ruler, else the most popular Trade Unions politician (deviation: the spec said the oldest; `order_by = popularity` is the form used in the repo). After a withdrawal the rest of the Mandate, if still the holder's subject, gets `cwp_decolonization_negotiated_independence`. Globals `cwp_isr_founded`, `cwp_isr_site_palestine`; the holder's entry ends gold; `cwp_isr.4` to Israel, the holder and the Arab neighbours; `cwp_isr.5` to the war leader in 3 days and the other Arab neighbours in 7; Israel gets `je_cwp_isr_ingathering`. Every step writes to debug.log (`cwp_isr:`).

### The first Arab-Israeli war

`cwp_isr.5` goes to every independent Arab-primary neighbour of Israel or the rump (and the rump itself). Leader: the rump if it is an independent Arab state (D), else the first existing of EGY, EOT, SYR, IRQ, else the largest army (`army_power_projection`). a "Send the army": a claim on the coastal plain and `cwp_isr_intervener`; the first to accept opens `dp_conquer_state` against Israel's coastal-plain state (`war = yes`), later accepters join that war on the monthly pulse (`join_war`, the NATO pattern). AI 80, -40 imperialist-leaning or allied with the holder (a treaty with an alliance article), -30 at war. b "Stay out": -10 relations with the leader. War support (`cwp_isr_war_support`, one `add` in `war_support_from_journal_entries`): Israel +3 while it holds its capital; an intervener six months on that does not hold Israel's capital -2. `cwp_isr.7` (Israel, three months after any war with Arab states ends; repeatable, see Border Security): a sign (+10 relations with each state that fought that war) or b refuse (`cwp_isr_mobilized` unit offense +5%, `cwp_cost_s` 24 m). Peace is the engine's. War support: Israel's +3 line counts in any war with a `cwp_isr_is_arab_state` (since the nation-building build), still one `add`.

## Nation-building (build spec of 18 Dec 2026: `nation-building-judged.md` in the project files)

Three entries on Israel: Ingathering (aliyah), Immigrant Absorption, Border Security. Founding (`cwp_isr_proclaim`, `cwp_isr_found_existing`, `cwp_isr_found_alt`) calls `cwp_isr_start_nation_building` (Jewish count, Ingathering, Border Security, `cwp_isr_founded_month`). Only the Palestine founding schedules the one-off arrivals `.30` (a month later) and `.31` (six months later): displaced persons and Yemenite Jews make no sense for Crimea or Surinam.

### Aliyah

- **Who counts as a Jew:** pops of Jewish religion, any culture (`cwp_isr_jewish_pop`, the `has_pop_religion = jewish` form of `cwp_mena_confessional_effects.txt`), so yemenite, hungarian and amhara Jewish pops are caught. No pops are created for Ethiopia.
- **Move effect** `cwp_isr_move_jews = { SHARE = x }` (source scope, `scope:cwp_isr_dest` saved): `move_partial_pop` with `population_ratio = SHARE` on every Jewish pop; SHARE is always a literal (tier if-chains `cwp_isr_move_tier_full` / `_half`). Moved pops keep their culture and arrive unemployed. Logs before/after counts of source and Israel (`cwp_isr move before/after`). Fallback (a) (`random_scope_pop` + `move_pop` in a `while` until the share is reached) sits commented in the effect, ready to swap; fallback (b) is described there. Destination: `cwp_isr_save_dest` (Israel's `cwp_isr_absorb_state` if still owned, else the capital), which gets `cwp_isr_arrivals` (24 months).
- **Scheduler** `cwp_isr_aliyah_monthly` (on `c:ISR` from `cwp_isr_after_founding` while it is a Jewish state; runs after the Ingathering entry ends): Israel's count monthly; sources (`cwp_isr_wave_category`) recounted yearly (`cwp_isr_count_fresh`; pop iteration is the cost). Then one source a month: a country with `cwp_isr_gates_due` first, else the largest `cwp_isr_wave_source` without `cwp_isr_wave_cd`; it gets the cooldown (60 months) and `.40`. Nothing is asked while Israel holds `cwp_isr_wave_from` (a `.45` decision pending, 60 days at most).
- **Sources:** not Israel or a Jewish state, a capital, 20,000+ Jewish pops, and communist, capital in `geographic_region_middle_east` or `_africa`, an intervener, an exclusionary citizenship law, or gates opened by `.36`. France, the Benelux, the USA and Britain are none of these.
- **Tiers** (`cwp_isr_set_tier` at `.40` a; `cwp_isr_pending_tier` on the source): 4 high 0.9 (under 60k, or intervener / at war with Israel / exclusionary), 3 pent-up 0.6 (2+ refusals or gates opened), 1 low 0.15 (communist with 500k+), else 2 mid 0.3. Israel above 1.15 x `cwp_isr_jewish_target` drops one tier; below 0.85 x, a source under `cwp_isr_visa_boost` rises one. Target: piecewise linear on `cwp_isr_month` (650k to 28, 1.40M at 72, 1.91M at 168, 2.58M at 288, 3.28M at 408, 3.95M at 528, then +6,000 a month; CBS series, rounded, to be checked).
- **Events:** `.40` Emigration to Israel (source; a permits: tier, `cwp_isr_wave_open` 24 m, +15 ISR, +10 USA, `.45`; b close: `cwp_isr_refusals` +1, `.46`; AI a 50, +40 push, +30 non-communist, -40 communist 500k+, +40 that and cordial with the USA while Israel runs the Soviet Jewry campaign, -30 closed borders, -30 at war with Israel, +50 exit visas paid, +200 late fallback: a communist 500k+ state from month 516 if none has let a wave go). `.45` Aliyah from [source] (a all now, `cwp_cost_s` 12 m; b in stages: half the share now, `.47` moves the same ratio of those left a year later, about 70% instead of 90% for the high tier; both add Immigrant Absorption). `.46` [source] Closes Its Borders (a UN: influence -5% 6 m, source -10, USA +5; b wait). `.47` hidden second stage (also the displaced persons' second half). `.30` The Displaced Persons Camps (150,000 Ashkenazi `create_pop`, 60,000 after the Mandate's Admit the Displaced Persons; a now `cwp_cost_s` 12 m; b half now, half in a year, free). `.31` The Jews of Yemen (move 0.9 / 0.45 from Yemen, or from a STATE_YEMEN owner, with 20,000+ Jewish pops; else create 45,000 / 20,000 sephardic; a `cwp_cost_s` 12 m). `.36` The Gates Open (a watched country, communist or closed borders with 200,000+ Jews, is neither any more: `cwp_isr_gates_opened`, cooldown cleared, asked next month at pent-up; a absorption basket `cwp_cost_l` 24 m and SoL +1 on the arrivals state; b loan guarantees: influence -10% 24 m, savings `cwp_cost_s` 24 m).

### `je_cwp_isr_ingathering` "Ingathering of the Exiles" (Israel)

Native bar (pattern 11) on `var:cwp_isr_jewish_now` (`root.var:` form), goal twice the Jewish population at activation (`goal_add_value = cwp_isr_jewish_pop`; `cwp_isr_jewish_goal` stored in `immediate` for the debug log); no timeout. Gold when doubled (legitimacy +5 for 60 m); hidden invalid if Israel stops being a Jewish state. Buttons: Law of Return (stage, unchanged); Airlift a Jewish Community (unchanged price; target now the largest source with `cwp_isr_wave_open`, refreshed monthly; `cwp_isr_airlift_source` and its USSR pick are gone); Pay for Exit Visas (target `cwp_isr_visa_from`, the largest source with a refusal; `cwp_cost_m` 12 m; +10 relations with it; `.40` again now with +50 AI and one tier up below target; cd 24; AI 30 x money); Campaign for Soviet Jewry (a communist state with 500k+ Jewish pops, at peace; influence -10% 24 m via `cwp_isr_soviet_campaign`; +10 USA; cd 48).

### `je_cwp_isr_absorption` "Immigrant Absorption" (Israel)

Added by the first arrivals (`cwp_isr_note_arrival`: `.45`, `.30`, `.31`, `.47`), re-added by a later wave once concluded. Pattern 9 (pressure with a cost) plus 1 and 3; no bar. Monthly (`cwp_isr_absorption_monthly`): an Israeli state with `cwp_isr_arrivals` and 10%+ unemployment and no relief decree (`decree_emergency_relief`, `decree_cwp_public_housing`) gets `cwp_isr_maabarot` (SoL -2, mortality +5%), or `cwp_isr_maabarot_housing` (SoL -1) while `cwp_isr_amidar` runs; removed when unemployment is under 10% or a relief decree is in force. First camps: `.50` The Transit Camps (a free; b permanent housing, `cwp_cost_m` 12 m, `cwp_isr_amidar` 12 m). Status: camps in N states / none. Map: camps red, other arrival states orange.

| Button | Possible (+cd) | Price | Benefit | JE line |
|---|---|---|---|---|
| Transit Camps Closed (stage) | camps have opened, none remain | | legitimacy +5 24 m | |
| Austerity Ended (stage) | austerity introduced, not in force | | Trade Unions approval +2 24 m | |
| Introduce Austerity | camps, deficit or `scaled_debt` 0.25+; cd 36 | `cwp_isr_tzena` bureaucracy -10%, SoL -1, 24 m | savings `cwp_cost_m` 24 m | Rations food and housing |
| Found a Development Town | a state at 5%+ unemployment; cd 24 | `cwp_cost_m` 24 m | least populous non-capital state: manufacturing throughput +0.10, migration pull +20%, 60 m; becomes `cwp_isr_absorb_state` | Next arrivals settle in [state] |
| Open Ulpanim | 10,000+ Jewish pops of other cultures; cd 24 | bureaucracy -5% 12 m | 25% of them take Ashkenazi (European heritage group) or Sephardi culture | Immigrants learn Hebrew |
| Accept German Reparations | `c:GER` exists and is the FRG or not a subject, no war, relations neutral+; once, again 36 m after a refusal | legitimacy -5 24 m (`cwp_isr_herut_protest`) | `.51` to Germany: a sign (payer `cwp_cost_s` 60 m, +20 Israel and USA; Israel saves `cwp_cost_m` 60 m), b decline (-10); AI 60 (+20 cordial with the USA) / 40 | The German government is offered an agreement |
| Build the National Water Carrier | holds the coastal plain, at peace, 1.5M+ people; once | `cwp_cost_m` 48 m | agriculture throughput +0.15, 240 m | Our neighbors will object (global `cwp_isr_water_dispute` 36 m) |

Gold: a year since the entry opened (`cwp_isr_absorption_young`, deviation: stops it closing the month it opens), no camps, no state at 10%+ unemployment, `average_sol >= 10`, no austerity: legitimacy +5 60 m. Hidden invalid if not a Jewish state.

### `je_cwp_isr_security` "Border Security" (Israel)

From the founding. Israel declares no war: the AI thread owns Arab war weights and reads the contract below. Stage: Defence Service Law (mass conscription; Armed Forces approval +2 24 m). Buttons: Call Up the Reserves (tension 60+ or at war with an Arab state, not active; cd 12; `cwp_cost_m` 6 m; `cwp_isr_reserves` unit defense +15%, formation mobilization speed +50%, throughput -0.05, 6 m; all Arab tension -20 while active) and Found Border Settlements (an Israeli state bordering an Arab-owned state, without settlements; cd 24; `cwp_cost_s` 24 m; there: agriculture throughput +0.05, conscription +10%, 24 m; the Arab owners across get `cwp_isr_nahal`, -5 tension, 24 m). Monthly (`cwp_isr_security_monthly`): tension 60+ and at peace, at most every 36 months: `.61` The Waiting Period (a reserves, as the button; b guarantee: influence -10% 12 m, +15 with the most prestigious cordial great power, global `cwp_isr_guarantee` 24 m; c strike first: a claim on a border state of the leader, unit offense +15% 3 m, infamy +5, USA -30, no war; AI 50/40/10). Else tension 30+ and not at war with an Arab state: 10% a month `.60` Infiltration across the Armistice Lines (source the tension leader; a reprisal: authority -5% and offense +5% 12 m, infamy +3, -20 relations, source `cwp_isr_reprisal_target` 12 m; b restraint: +10 USA, SoL -1 12 m in border states facing it, source `cwp_isr_raids` 12 m). Status: at war / armies massing (60+) / raids (30+) / quiet. Map: states of countries at 60+ red, 30+ orange. Gold "peace with our neighbors": every adjacent Arab state cordial, ten years since the founding and since the last war; legitimacy +5 60 m.

**Repeated wars** (`cwp_isr_war_tracker`, global monthly): when Israel is at war with any `cwp_isr_is_arab_state` and `cwp_isr_war_active` is unset, it is set, `cwp_isr_arab_wars` +1, `cwp_isr_armistice_sent` and the last war's `cwp_isr_last_belligerent` marks are cleared. Every month at war: calm months 0, `cwp_isr_last_war_month` = now, new belligerents get `cwp_isr_in_war`, `cwp_isr_intervener`, `cwp_isr_intervener_fresh` (6 m). Three calm months: `.7` (repeatable), belligerents become `cwp_isr_last_belligerent` with `cwp_isr_after_war` (120 m), `war_active` cleared; from the second war also `.63` After the War (a withdraw for guarantees: the last belligerents -15 tension 24 m, +20 USA; b keep the buffer: unit defense +10% 24 m, USA -10).

### Variable contract for the AI thread (Arab war weights)

Read these; do not recompute. Full list in the header of `cwp_isr_effects.txt` (marked [AI]).

| Name | Kind | Meaning |
|---|---|---|
| `cwp_isr_is_arab_state`, `cwp_isr_is_jewish_state` | scripted triggers (country) | unchanged names |
| `var:cwp_isr_tension_v` | country var on each Arab state, 0-100, monthly | script value `cwp_isr_tension`: intervener +30, adjacent to Israel +15, relations under poor +20, `cwp_isr_raids` +10, `cwp_isr_reprisal_target` +15, `cwp_isr_after_war` +10, water dispute and adjacent +10, Israel's reserves called up -20, truce with Israel -30, relations cordial+ -40, `cwp_isr_nahal` -5, `cwp_isr_withdrawal_calm` -15; clamped |
| `global_var:cwp_isr_border_tension` | value | highest tension; 30 = raids, 60 = crisis |
| `global_var:cwp_isr_tension_leader` | country | the state with that tension |
| `global_var:cwp_isr_arab_wars` | value | war counter (+1 at each war's start) |
| `cwp_isr_war_active` | global flag | Israel at war with an Arab state now |
| `global_var:cwp_isr_last_war_month` | value | last month at war, on the `cwp_isr_month` count |
| `cwp_isr_intervener`, `cwp_isr_after_war` | country vars | fought Israel in any war; a war with Israel ended under 10 years ago |
| `cwp_isr_water_dispute`, `cwp_isr_guarantee` | timed global flags | water carrier built (36 m); a great power guarantees Israel (24 m) |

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

Nation-building debug (gated by `.99`): `.80` clear wave cooldowns and counts, run the scheduler; `.81 <TAG>` `.40` to it now; `.82` `.30` to Israel; `.83 <TAG>` move probe: 10% of its Jewish pops to Israel's capital, logged before and after for both; `.84` `.51` to Germany; `.85 <TAG>` tension 80 on it, then `.61`; `.86 <TAG>` `.60` with it as the source; `.87` log Israel's count and goal, the target, each source's count, last tier and refusals, each Arab state's tension, the war counter; `.88 <TAG>` drops closed borders (tests `.36` next month).

Nation-building hand checks: (1) `.93` then `.83 IRQ`: Iraq's Jewish pops fall about 10%, Israel's rise by the same, the pops land unemployed in the capital (debug.log `cwp_isr move before/after`). If this fails, swap to fallback (a) in `cwp_isr_move_jews` before anything else. (2) `.82`: 150,000 Ashkenazi on the coast; Immigrant Absorption opens. (3) `.81 ROM`: the wave chain; the tier is logged; both `.45` options work. (4) 10% unemployment gives the camp modifier; emergency relief removes it. (5) The Ingathering bar shows the Jewish population. (6) `.85`: map colours, status line, `.61` options. (7) Observer run to 1960: Jewish population within 15% of target (1.4M 1952, 1.9M 1960); wave sizes logged; no source asked twice within five years; `cwp_isr_arab_wars` counts.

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
- Nation-building: `move_partial_pop` with `population_ratio` (engine docs only, no use in the repo; hand check 1, fallback (a) written and commented in `cwp_isr_move_jews`).
- Re-adding a concluded `je_cwp_isr_absorption` with `add_journal_entry` after a later wave. If it fails at launch, add a copy `je_cwp_isr_absorption_2` and add whichever is not concluded.
- `current_value = { value = root.var:cwp_isr_jewish_now }` with `goal_add_value = { value = cwp_isr_jewish_pop }` (a script value evaluated once at activation); a JE `immediate` setting the variable before the bar is first read.
- Data functions in `debug_log` strings (`[THIS.GetCountry.MakeScope.Var('...').GetValue|0]`, `GetGlobalVariable`).
- `has_discrimination_trait_group = heritage_group_european` on a pop's culture (the Ulpan split; form from `00_political_movement_pop_support.txt`).
- `"relations(c:ISR)"` comparisons from an Arab state's scope inside a script value and an event `ordered_country`; `order_by = prestige`.
- `military_formation_mobilization_speed_mult` and `building_throughput_add` in a country static modifier (no mod use of the first).
- `set_variable` on a state (`cwp_isr_arrivals`) and `var:cwp_isr_absorb_state ?= { owner ... }` on a state variable.
- `[GetPlayer.MakeScope.Var('cwp_isr_devtown_target').GetState.GetStateRegion.GetName]` and `[ROOT.GetCountry.MakeScope.Var('cwp_isr_camp_count').GetValue|0]` in a button tooltip and a status line.
- Pop cost: Jewish pops of every source country are counted by iterating pops, once a year per source plus Israel monthly. Check the monthly tick in the observer run.

## Not built or changed from the spec

Nation-building (build spec of 18 Dec 2026):
- `.45` a uses `cwp_isr_wave_cost`, not the airlift button's `cwp_isr_airlift_cost`, so a wave does not block the airlift button for a year. Two waves within 12 months refresh one cost modifier instead of stacking it.
- `.30` and `.31` are scheduled only for the Palestine founding, not for alternative sites.
- Immigrant Absorption's gold outcome also waits a year after the entry opens (`cwp_isr_absorption_young`), so it cannot close in the month it opens, before the newcomers are counted.
- `.36` b's savings need `cwp_save_s_24m_tt`, a second new key in `cwp_event_choices_l_english.yml` beside `cwp_save_m_60m_tt`.
- The reparations button's JE line names "the German government", not the country (no variable holds it). The Israeli savings line (`cwp_save_m_60m_tt`) is shown on the button, where the viewer is Israel, so the amount is Israel's.
- Border Security's `_reason` does not mention armistice lines, which do not exist until the first war ends. Status lines still use "armistice lines" as the spec does; they read wrong before the first war.
- The security gold outcome counts ten years from the founding as well as from the last war (`cwp_isr_founded_month`), so it cannot complete before any war has been fought.
- The tension leader for `.60` and `.61` is the global `cwp_isr_tension_leader`. `.61` b picks the most prestigious great power that is cordial with Israel; if none exists, the option is hidden.
- Sources are recounted once a year (`cwp_isr_count_fresh`), not monthly, to save pop iteration; the spec allowed monthly.
- Loc for the new content has had no fresh Sonnet review yet.

- No independent review subagent was run on this build (the session that built it had no subagent tool); the staging review should cover it.
- `cwp_isr.4.a` reads "A new state in the Middle East." instead of "So it begins." (loc-style lists "So it begins" as a stock phrase to cut).
- `cwp_isr.21.d` does not state the July 1947 approval as fact (post-1946 events are not facts in text that can fire before or without them); it has the League ask for that approval.
- The holder's `_reason` speaks as the Mandate power ("Since 1922 we have governed Palestine"); after the entry moves to a non-British holder that sentence is inaccurate.
- The ruler of the seed's owner is not transferred even if Jewish (a country is never left without a ruler).
- The spec's `cwp_isr_site = palestine` is a set of flags (`cwp_isr_site_palestine`, `_crimea`, `_amur`, `_suriname`, `_east_africa`): variables cannot hold strings.
- Fresh loc review (Haiku/Sonnet per tiers) still to do before landing.
