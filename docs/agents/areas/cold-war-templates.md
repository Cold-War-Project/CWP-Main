# Cold War templates (`cwp_tmpl_`): shared journal entries, and how a region adds flavor

Owner: the Asia thread (branch `feat/asia-generalize`, from 2 December 2026). Regional threads (`cwp_eur_`, `cwp_ebloc_`, `cwp_mena_`, `cwp_latam_`, `cwp_usa_`, `cwp_afr_`, `cwp_asia_`) **add flavor text only**: they do not edit the template files and do not script outcomes.

Jack's rule (2 December 2026): "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." The templates therefore open from rules that any fitting country (or state) can meet, never from a tag check, and every ending is produced by game systems: wars and peace deals, elections, laws, interest-group power, political movements and revolutions, GDP, relations. Buttons only apply costs and modifiers that push those systems. The historical country gets its historical names through flavor text, nothing else.

## The templates

| Code | Journal entry | Owner | `scope:target` | What it tracks |
|---|---|---|---|---|
| `er` | `je_cwp_tmpl_emergency_rule` | any government (democratic or not, communist included) facing low legitimacy and high turmoil or a strong movement or insurgency | none | emergency rule: normal politics restored, or emergency rule entrenched |
| `ds` | `je_cwp_tmpl_developmental_state` | any country that adopts a growth plan (decision) | none | state-led growth: the plan's GDP target met, or abandoned |
| `dp` | `je_cwp_tmpl_dominant_party` | a democracy where one coalition has governed for years | none | dominant-party system: entrenchment or alternation in power |
| `ac` | `je_cwp_tmpl_army_vs_communists` | a country with powerful armed forces and a strong communist movement | none | the army against the communists: military regime, communist state, or civilian democracy |
| `na` | `je_cwp_tmpl_nonaligned_leader` | an independent country outside both camps | the ruler (character) | non-aligned leadership: judged when that leader leaves office |
| `dt` | `je_cwp_tmpl_disputed_territory` | the country that owns a state a neighbor claims | the state | disputed territory: kept, lost by war or treaty, or the claim dropped |
| `sr` | `je_cwp_tmpl_secessionist_region` | a country with a state where a separatist movement is strong | the state | secessionist region: autonomy settlement, or independence through the movement's own revolt or a war |
| `dn` | `je_cwp_tmpl_divided_nation` | each of two countries sharing a primary culture and claiming each other's states | the other country | divided nation: reunification by war or game diplomacy, or two states that accept each other |
| `cs` | `je_cwp_tmpl_communist_schism` | a communist country outside a communist great power's power bloc, or with a different ruling ideology | the great power | schism in the communist camp: open split, or reconciliation; relations fall through the JE's own buttons and pulse, not a scripted event |

Opening rules are scripted triggers named `cwp_tmpl_<code>_candidate` (`common/scripted_triggers/cwp_tmpl_triggers.txt`); read them if a region needs to know whether a country qualifies. Germany keeps its own JEs and its halves are excluded from `dn` by their shared primary culture. Korea has no bespoke JE since December 2026 and uses `dn` ([korea.md](korea.md)).

## Adding flavor for a region (the hook contract)

Each template shows four flavored strings: the journal entry **title**, its **reason** text, and the **title and description of its opening event**. Every other string is generic and dynamic (country, ruler, interest group and law names come from scopes).

The strings are chosen by a custom localization selector per template, `cwp_tmpl_<code>_flavor` (`common/customizable_localization/cwp_tmpl_flavor.txt`, owned by this thread), using vanilla's `parent`/`suffix` mechanism (`99_br_custom_loc.txt`). Its entries are fixed, one per region, in this order: asia, eur, ebloc, mena, latam, usa, afr, then the generic fallback. **Regions never edit that file.** To flavor a template for one or more of your countries:

1. **Set the switch.** From your own script (your own on_action or effect file), set a country variable on the country that should read your text:
   `set_variable = cwp_tmpl_<code>_flavor_<region>` (e.g. `cwp_tmpl_er_flavor_latam` on Chile). Set it whenever you like (at game start is fine); it only matters once that country has the template's JE. Remove it if your text stops fitting. For `dt` and `sr`, set it on the **owner** of the state; your own selector (step 3) can then pick text by the target state.
2. **Write the four keys** in your own loc file:
   `cwp_<region>_tmpl_<code>_title`, `cwp_<region>_tmpl_<code>_reason`, `cwp_<region>_tmpl_<code>_open_t`, `cwp_<region>_tmpl_<code>_open_d`.
   All four are required once you set the switch for that template (a missing key shows raw).
3. **Several countries in your region?** Make each key's text call a custom localization selector of your own: e.g. `cwp_latam_tmpl_er_reason: "[ROOT.GetCountry.GetCustom('cwp_latam_er_reason')]"` with `cwp_latam_er_reason` defined in your own `common/customizable_localization/cwp_latam_*.txt` (type `country`; for `dt`/`sr` use a `type = country` selector that tests `var:cwp_tmpl_dt_state ?= { ... }` (or `cwp_tmpl_sr_state`), called as `[ROOT.GetCountry.GetCustom('...')]` and `type = state`). End your selector with a fallback entry pointing at the generic key `cwp_tmpl_<code>_generic_<field>`.

Scopes available in the text: in the JE title and reason, `ROOT.GetCountry` is the owner and `JournalEntry.GetTarget` the target; in the opening event, `ROOT` is the owner and the target is saved as `scope:cwp_tmpl_target` (`SCOPE.sState('cwp_tmpl_target')`, `SCOPE.sCountry(...)` or `SCOPE.sCharacter(...)` by template). Exception: for the **second side of a divided nation** (`dn`, opened for both countries in the same tick) the opening event's `scope:cwp_tmpl_target` is that side itself and the other country is `scope:cwp_tmpl_dn_other`.

**Do not use `JournalEntry.GetTarget` in template loc** (5 December 2026): the title and status line are drawn in the outliner and the journal list, where there is no JournalEntry data context, and each draw logs "no JournalEntry data context" (about 6,000 lines in one GUI check). Read the target from the owner's variables instead, the form vanilla uses in status lines: `[ROOT.Var('cwp_tmpl_dt_state').GetState.GetStateRegion.GetName]`, `[ROOT.Var('cwp_tmpl_sr_state').GetState.GetStateRegion.GetName]`, `[ROOT.Var('cwp_tmpl_dn_other').GetCountry.GetNameNoFlag]`, `[ROOT.Var('cwp_tmpl_na_leader').GetCharacter.GetFullName]`, `[ROOT.Var('cwp_tmpl_cs_partner').GetCountry.GetNameNoFlag]`; these are vanilla's shapes (expedition status lines, `je_meiji_main`). Do not call `GetCustom` on a state reached through `Var`; make a region selector `type = country` and test `var:cwp_tmpl_dt_state ?= { ... }` in its triggers, called as `[ROOT.GetCountry.GetCustom('...')]`. The target variables are kept after the JE ends (the next opening overwrites them), so text shown after the end still resolves.

The templates also store their target on the owner as a country variable, which region selectors can test (the JE title has no target scope): `cwp_tmpl_dt_state` and `cwp_tmpl_sr_state` (state), `cwp_tmpl_dt_claimant`, `cwp_tmpl_dn_other` and `cwp_tmpl_cs_partner` (country), `cwp_tmpl_na_leader` (character). Test them with `var:<name> ?= { ... }`.

The switch variables for regions that have not written flavor yet are declared in `common/scripted_effects/cwp_tmpl_registry_effects.txt` (an effect that never runs) so the game's variable checker stays quiet; regions need not touch it.

### Rules for flavor text

- It must fit **every** moment the JE can open for that country, since the JE opens from rules, not dates: no "in 1975", no outcome or later event stated as fact (loc-style.md, "Nothing after the start date is settled fact"). Name institutions and terms ("Article 352", "Proclamation No. 1081", "Guided Democracy") only where they describe what the country is doing when the JE opens, or say them as the government's own name for its policy.
- Titles 39 characters or fewer (je-gui-purposes.md); reason 100 words or fewer, first person plural for a country JE; opening event description 80 words or fewer.
- Dynamic names for countries and leaders, American spelling, real quotations only.
- If a string needs a fact the switch can't guarantee, leave it generic.

### What regions must not do

- Edit `cwp_tmpl_*` files, add tag gates to a template, or fire template events.
- Script outcomes around a template (annexing, creating countries, starting wars, changing laws by effect). If a region needs a different mechanic, ask the template owner.

**One opener per template (fix 3 December 2026).** Each template's JE is added only by `cwp_tmpl_<code>_open` (in its group's effects file), which refuses if the country already has the JE or the flag `cwp_tmpl_<code>_opened`; it sets the flag first, and the JE's cleanup (run by every outcome) clears it. Candidates also refuse while the flag is set, and the developmental-state decision repeats the candidate in `possible`, since the AI takes decisions on `possible`. A yearly self-heal (`cwp_tmpl_heal_open_flags`) clears a flag whose JE vanished without an outcome. Engine fact (load check X, 3 December 2026): a country JE that declares `is_shown_when_inactive` gets an inactive instance in every country; `add_journal_entry` then fails with "already has a journal entry" while `has_journal_entry` (active JEs only) is false. JEs opened only by script therefore declare neither `is_shown_when_inactive` nor `possible`, like vanilla's decision-added JEs. Staging had shown the same JE added twice in one game year by the AI retaking the decision and by a choice event answered twice, because a JE added this tick is not yet visible to `has_journal_entry`.

### Divided nation: rank, cap and the aggressor (10 December 2026)

- **Who can be a half:** `cwp_tmpl_dn_sovereign` (not a subject, any rank above decentralized), not `cwp_tmpl_free`: a newly freed or unrecognized half ranks below minor power. There is no AI cap for `dn`: pairs are rare by rule (a shared primary culture and a claim on its homeland), so one divided nation never crowds out another.
- **Who started the war (for other content):** while the two halves are at war, each half's JE sets `cwp_tmpl_dn_war_now`, and at the first month of each such war it records `cwp_tmpl_dn_aggressor` (a country variable on both halves) = the half whose side started it: the war's `attacker_warleader` is that half or fights on its side. The variable stays after the war and after the JE ends (with `cwp_tmpl_dn_other`); the next war overwrites it. Read it as `var:cwp_tmpl_dn_aggressor ?= { ... }` or save it as a scope for loc: `var:cwp_tmpl_dn_aggressor ?= { save_scope_as = <name> }`, then `[SCOPE.sCountry('<name>').GetNameNoFlag]`.
- **For the reactions owner (`cwp_rx.20`, "War in Korea"):** two changes in the reactions files (not edited here). (a) Its detector fires only on the global `cwp_korea_war`, which the old Korea JE set; once Korea runs on this template nothing sets it, so detect instead a half with `has_variable = cwp_tmpl_dn_war_now` whose primary cultures include `cu:korean`. (b) Its `.d` assumes the communist side attacked; either half can start the war. In `immediate`, save the aggressor from that same Korean half, e.g. `random_country = { limit = { has_variable = cwp_tmpl_dn_war_now any_primary_culture = { this = cu:korean } } var:cwp_tmpl_dn_aggressor ?= { save_scope_as = cwp_rx_aggressor } }` (culture checks choose which reaction fires, not an outcome), and write `.d` with `[SCOPE.sCountry('cwp_rx_aggressor').GetNameNoFlag]` as the attacker, or a neutral "war has broken out between the two Korean states" if the scope is missing. The aggressor is recorded in the first monthly pulse after the war starts, so read it at event time (the detector's existing delay covers this).
- **Korea's own move onto the template** (removing the Korea exclusions in `cwp_tmpl_dn_candidate` and `cwp_tmpl_pair_in_bespoke_je`) is on the Korea thread's `feat/korea-template`; this change merges cleanly with it in either order.

## Boundaries with other threads' journal entries

Agreed with the USA/Africa thread (branch `feat/content-usa-afr`, 2 December 2026):

- **Army versus the communists (`ac`) is the political standoff before any war.** It ends with the outcome "Overtaken by civil war" as soon as a revolution or secession is actually being fought: `cwp_tmpl_in_civil_war` (`is_at_war = yes` and a revolutionary or secessionist country whose `civil_war_origin_country` is this one is at war with it), the same body as their `cwp_proxy_in_civil_war`. Since 3 December 2026 it also counts an unresolved scripted civil war (`cwp_in_unresolved_civil_war`, the China thread's trigger: the 1946 PRC-ROC war while its play or JE runs), so `ac` neither opens nor stays open for the ROC or PRC mid-war, and `dn` (divided nation) does not open while either half is still in a civil war. `er` keeps reading a civil war as one of the crises that can prompt an emergency. From there their proxy-war JE (`je_cwp_afr_proxy_war`, which opens on that civil war plus outside camp involvement) takes over. `ac` does not open while such a civil war is under way.
- **Emergency rule (`er`) does not open while the country has their abuse-of-power scandal JE (`je_cwp_usa_watergate`) or their demagogue JE (`je_cwp_usa_mccarthyism`).** In the other direction they read the country variable `cwp_tmpl_er_active`, which `je_cwp_tmpl_emergency_rule` sets in `immediate` and removes on every ending (`cwp_tmpl_er_cleanup`), so their branch does not depend on this one. This branch names their JE ids, so it must land with or after `feat/content-usa-afr`.

Agreed with the Soviet bloc thread (branch `feat/ebloc-content`, 2 December 2026):

- **Emergency rule (`er`) is open to any government type**, communist states included: low legitimacy plus high turmoil or a strong movement or insurgency, no democracy requirement. Its endings (normal politics restored, or emergency rule entrenched) are read from the same systems for every government type.
- **Secessionist region (`sr`) does not open while the state's owner has `je_cwp_ebloc_union_crisis`** (`NOT = { has_journal_entry = je_cwp_ebloc_union_crisis }` on the owner). The union crisis handles republics leaving a federal communist state.
- **Communist schism (`cs`)**: a communist great power paired with another communist country that is outside its power bloc or has a different ruling ideology or leader, so Yugoslavia against the Soviet Union qualifies. The Soviet bloc thread flavors it with `cwp_tmpl_cs_flavor_ebloc`.
- Landing: `sr` names their JE id, so `feat/asia-generalize` must land with or after `feat/ebloc-content`.

Agreed with the Middle East thread (branch `feat/mena-content`, 2 December 2026):

- **Emergency rule (`er`) does not open while the country has the variable `cwp_mena_confessional_breakdown`** (set by their confessional power-sharing JE during its breakdown phase). In return their breakdown phase does not run while `cwp_tmpl_er_active` is set. A variable on both sides, so neither branch depends on the other's load order.
- Their cartel, reform-from-above and confessional JEs stay separate; they add flavor to `na`, `ac`, `sr` and `dt` only.

## Status

On CWP2 since 3 December 2026 (feat/asia-generalize, then the fixes fix/tmpl-double-add, fix/tmpl-ds-double-add, fix/tmpl-ac-civil-war, fix/tmpl-dt-status-loc-alt). Script files are split by group: `cwp_tmpl_politics*` (er, dp, ac), `cwp_tmpl_blocs*` (ds, na, cs; the ds decision and values), `cwp_tmpl_territory*` (dt, sr, dn), with shared helpers in `cwp_tmpl_triggers.txt`, hooks in `cwp_tmpl_on_actions.txt`, the switch registry and flag self-heal in `cwp_tmpl_registry_effects.txt`, and loc under `localization/english/cwp/tmpl/`. Regions with flavor on CWP2 (10 December): asia (all nine), afr (er dp ac na dt sr), ebloc (er na sr cs), latam (er dp ac ds), mena (ac na dt sr), eur (ac); every switch has its four keys.

### Open rates (observer run b66e35e3d, 1946 to 1991, before tuning)

Countries that had the template open at some point (sampled from the half-yearly dumps, so short-lived entries may be missed):

| Template | Countries | Who (first year seen) |
|---|---|---|
| er emergency rule | 4 | DDR 1972, POR 1984, KOR 1985, USA 1987 |
| ds developmental state | 26 | incl. GBR, SWE, BEL, SPA, ITA, YUG 1946; USA 1950; RUS 1952; JAP 1954; HND 1975 |
| dp dominant party | 20 | incl. FRA 1954, USA 1955, GBR 1963, IDS 1959, HND 1973, JAP 1975, MEX 1981 |
| ac army vs communists | 1 | TUR 1975 |
| na non-aligned leader | 3 | BRZ 1946, ITA 1952, JAP 1952 |
| dt disputed territory | 18 | incl. KUR 1946, GBR/USA 1948, DAI 1962, HND 1975, PRC 1980 |
| sr secessionist region | 0 | |
| dn divided nation | 0 | |
| cs communist schism | 6 | PRC 1949, CHL 1950, GER 1957, SWE 1968, DDR 1974, RUS 1974 |

Tuned on `tune/tmpl-open-rates` (10 December): ds only below 1.5 times world GDP per capita; dp needs four terms and a lead group with clout 0.25 or more and at most one powerful group in opposition; sr also opens on a cultural-minority movement at 15% support without an engine secession under way. Not yet re-measured. Open: na never reaches India (major-power floor) and opens for Italy and Japan (outside both camps in the Cold War cache); ac reaches Indonesia only if its communist movement and army qualify; dn never opened (the two Vietnams coexisted 1956-91 without a claim between them).
