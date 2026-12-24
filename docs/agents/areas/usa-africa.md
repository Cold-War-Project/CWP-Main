# Area notes: superpower-era domestic content and minority rule / proxy wars (cwp_usa_, cwp_afr_)

Nominal Cold War content, branch `feat/content-usa-afr` (2 Dec 2026). Built from two plans per area and a judge, reviewed twice, then **generalized under Jack's rule of 2 Dec 2026**: "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." The key prefixes stay `cwp_usa_` and `cwp_afr_` (they name the thread, not who can get the content).

## The rule as applied here (guidance for other threads)

- **Openers read game state any country can meet**: laws, IG power, movements, civil wars, camp membership, techs, economy. No `c:TAG ?= this` gate, no `game_date` gate. Tags and character templates (McCarthy, King, Mandela) appear only as a lookup for flavor text.
- **Endings read game state**, never a button flag or a scripted bar: laws in force, who governs, whether the civil war is over, whether the ruler is still in office.
- **Buttons and event options are levers**: costs and modifiers that push the systems (IG approval, popularity, legitimacy, unit offense). No effect sets an outcome directly: no `create_country`, `make_independent`, `annex`, `add_claim` on fixed states, law changes, `resign_and_retire`, or ending wars.
- **Shared templates are not rebuilt.** Emergency rule, developmental state, dominant party, army versus communists, non-aligned leader, disputed territory, secessionist region, divided nation and communist schism are the `cwp_tmpl_` templates owned by the Asia thread ([cold-war-templates.md](cold-war-templates.md)). Regions add flavor text to them only.

## Current content

### `cwp_usa_` (any qualifying country)

| JE | Opens when | Ends when |
|---|---|---|
| `je_cwp_usa_mccarthyism` "The Demagogue of the Red Scare" | the country has `je_cwp_red_scare` with fear >= 35 and the Red Scare's accuser (`cwp_rs_accuser`, see `red-scare.md`) leads a non-marginal IG and does not head the country; McCarthyism adopts that character (since 12 Dec 2026; before, the leader of one of four named IGs) | his popularity collapses or his IG is marginal (sets the Red Scare's `cwp_rs_accusers_discredited_var`), he is gone, or his IG governs with three Red Scare measures in force |
| `je_cwp_usa_civil_rights` "The Civil Rights Movement" (two chapters, own doc: [civil-rights.md](civil-rights.md)) | independent, voting franchise, racial segregation law with primary cultures between half and 95% of the population, no minority-rule entry; no movement needed (24 Dec 2026) | equal citizenship (law, unsuppressed vote, states, courts), equal on paper (the vote, the courts or the states stuck for 36 months), or an ethnostate |
| `je_cwp_usa_great_society` "Welfare Expansion" | universal suffrage, Organized Labor or Educated Professionals in government, and an industrial society (below) | 216 months of sustained welfare expansion (19 Dec 2026, was SoL +2) plus public health and social security reached, or retrenchment (default, laissez-faire, an unpopular war on credit, or 96 months without reformers in government) |
| `je_cwp_usa_watergate` "An Abuse-of-Power Scandal" | hidden event `cwp_usa.43`, 8 months after a cover-up is ordered in `cwp_usa.40` (75% chance, same president in office); `.40` is fired by `cwp_usa_on_actions.txt` for a presidential republic with an intelligence agency, secret police or the loyalty program, a hostile press and an election campaign | the implicated president leaves office (elections, death, resignation or conviction in `cwp_usa.42`), survives (censure, acquittal, or four years), the press is silenced after two years, or legitimacy collapses |
| `je_cwp_usa_stagflation` "Stagflation" | not a command economy, a sustained fuel price spike after ordinary prices (19 Dec 2026, was fuel 50% over base), prices rising across the basket, high unemployment in several states | deregulation plus 24 months of tight money (or a market reform movement) under Business Interests, an incomes policy or a social contract under Organized Labor, the shock passing by itself (12 months), or a crisis of confidence (default, or 12 months without a working majority; legitimacy under 30 where the leader does not answer to the voters) |
| `je_cwp_usa_arms_control` "Strategic Arms Limitation" | both camp leaders nuclear, detente tech, relations poor or better | detente when relations with the rival leader are friendly and there is no war; the race resumes on war or hostile relations. Three generic agreement tiers (proposed, answered by the other leader) are levers only |

**Welfare Expansion gate** (start audit, Dec 2026, after Jack's Indonesia playtest: the entry opened in an agrarian country whose unions had no clout). Besides the political test the society must be one where a welfare-state push was real: `cwp_usa_gs_labor_weight` (Organized Labor clout >= 10%) and `cwp_usa_gs_rich_economy` (GDP per head ranking <= 50, the engine's ranking, so price level and currency multiplier do not matter), both in `cwp_usa_triggers.txt`. Derived from the CWP2 1946.12 save: the 1946-75 welfare builders (Britain, Scandinavia, Benelux, France, Italy, Austria, Australia, New Zealand, Canada, USA, Japan) hold 16-61% union clout and rank 1-40 (Argentina, Uruguay, Chile, Czechoslovakia, Finland, Ireland and Switzerland pass too; Iceland fails on its low in-game GDP per head, rank 62); Indonesia, British India and China hold under 3% and rank 120+. Union clout alone fails as a test, since poor countries with laborer pops reach 10-24% (North Korea, Albania, Iraq, Bolivia, Paraguay); the ranking filters them. Both tests move with the economy, so a country that industrializes qualifies later. Gate only for opening: an entry already running is not closed by them.

### `cwp_afr_` (any qualifying country)

| JE | Opens when | Ends when |
|---|---|---|
| `je_cwp_afr_minority_rule` "Minority Rule" | exclusionary citizenship law (segregation or ethnostate) and primary cultures under half the population (`cwp_afr_is_minority_rule`, the minority-rule government types' test), no universal suffrage, civil-rights movement >= 25% | majority rule by law, or the law falls without elections; hidden invalid when the primary cultures reach half the population. Native bar: countries embargoing us. Bush-war modifier scales with free majority-rule neighbors. Constitutional talks, total strategy and extended national service are standing stances (price renewed by the JE pulse; the stance ends when prisoners are no longer released, no frontline neighbor remains or the bush war ends). The proxy-war offensive is a standing stance until the civil war ends |
| `je_cwp_afr_proxy_war` "A Proxy War" (shared, see below) | a civil war being fought against the country while a camp intervenes | the civil war is over; the government's camp at that moment picks the ending. Four decisions let either camp support a government or arm insurgents |

### Template flavor hooks

`common/on_actions/cwp_afr_tmpl_flavor_on_actions.txt` sets `cwp_tmpl_<code>_flavor_afr` for er, dp, ac, na, dt and sr on every former colony (`cwp_former_colony`) whose capital is in `geographic_region_subsaharan_africa` (removed when either stops holding). Text in `localization/english/cwp/africa/cwp_afr_tmpl_l_english.yml`. Variables and loc only, no `cwp_tmpl_` trigger or effect is referenced. Land **after `feat/asia-generalize`**, which reads the switches (without it the variables are set but never read). The `dt`/`sr`/`na` texts use the scopes the contract names (`JournalEntry.GetTarget`, `scope:cwp_tmpl_target`); confirm once the template script exists. No `usa` flavor yet.

## Proxy war: shared entry and flavor contract

`je_cwp_afr_proxy_war` is camp-generic and region-generic: any independent country can get it, and other threads (Asia, Latin America, the Middle East, the Soviet bloc) use it for their own civil wars by adding flavor text only.

**The civil-war test is `cwp_proxy_in_civil_war`** (renamed from `cwp_afr_in_civil_war`). It requires a civil war actually being **fought** against the country: an existing revolutionary or secessionist country that broke away from it and is at war with it. A brewing civil war (a movement close to revolt, an engine civil war not yet declared) does not count. A template that hands off to this entry (the Asia thread's `je_cwp_tmpl_army_vs_communists` tracks the struggle before the shooting) must use the same trigger for "the war has begun".

**Opening** (`is_shown_when_inactive` and `possible`, `common/journal_entries/cwp_afr_journal_entries.txt`): `NOT = { has_variable = cwp_afr_proxy_war_done }` (a 5-year flag set by every ending, so a later civil war can reopen it), `is_subject = no`, `cwp_proxy_in_civil_war = yes` and `cwp_proxy_camp_intervenes = yes` (`common/scripted_triggers/cwp_afr_triggers.txt`):

```
cwp_proxy_in_civil_war = {
	is_at_war = yes
	any_country = {
		OR = {
			is_revolutionary = yes
			is_secessionist = yes
		}
		civil_war_origin_country ?= prev      # prev = the country being tested, so it also works inside iterators
		has_war_with = prev
	}
}
cwp_proxy_camp_intervenes = {
	OR = {
		has_variable = cwp_cw_aid_recipient       # Western economic aid (cwp_cold_war_actions.txt)
		has_variable = cwp_cw_fraternal_target    # Eastern fraternal support
		has_variable = cwp_proxy_gov_aid_east     # the four proxy-war decisions
		has_variable = cwp_proxy_gov_aid_west
		has_variable = cwp_proxy_rebel_aid_east
		has_variable = cwp_proxy_rebel_aid_west
	}
}
```

Only the government (the civil war's origin country) qualifies; the rebel country does not. `can_revolution_inherit = yes`. "A camp backs the government" means `cwp_proxy_east_backs_government` (`cwp_cw_fraternal_target` or `cwp_proxy_gov_aid_east`) or `cwp_proxy_west_backs_government` (`cwp_cw_aid_recipient` or `cwp_proxy_gov_aid_west`); the status line and the opening event read these.

**Endings** (all read game state): the civil war is over (`NOT = { cwp_proxy_in_civil_war = yes }`) and the government is in the Eastern camp (`cwp_cw_in_east`), the Western camp (`cwp_cw_in_west`) or neither. Hidden invalid: the country becomes a subject.

**Decisions** (`common/decisions/cwp_afr_decisions.txt`). Targets satisfy `cwp_proxy_is_target`: independent (`is_subject = no`), fighting a civil war, not the deciding country. One target is picked at random, and the support itself can open the entry. A donor-side cooldown (`cwp_proxy_mission_cd` 48 months, `cwp_proxy_arms_cd` 24 months, checked in `possible`) keeps one cost from funding several missions. `possible` also needs `is_at_war = no`.

| Decision | Who | Target | On the target | Cost to the donor | Benefit to the donor |
|---|---|---|---|---|---|
| `cwp_proxy_east_support_government_decision` | East camp | not in the West camp | `cwp_proxy_gov_aid_east` 48 months, unit offense +10%, +20 relations | 5% of weekly revenue for 48 months, military goods +10% | prestige +10% |
| `cwp_proxy_west_support_government_decision` | West camp | not in the East camp | `cwp_proxy_gov_aid_west`, as above | as above | as above |
| `cwp_proxy_east_arm_insurgents_decision` | East camp | not in the East camp | `cwp_proxy_rebel_aid_east` 24 months, legitimacy -5, radicals +10%, -20 relations | 2% of weekly revenue for 24 months, military goods +10% | Defense Establishment approval +1 |
| `cwp_proxy_west_arm_insurgents_decision` | West camp | not in the West camp | `cwp_proxy_rebel_aid_west`, as above | as above | as above |

AI weights: camp leaders only; arming insurgents weighs more when a government of the opposite camp is at war.

**Flavor contract.** No tag may gate the entry; regions only set a variable and write loc, as in `cold-war-templates.md`.

1. Set the country variable `cwp_proxy_war_flavor_<region>` (regions: `asia`, `eur`, `ebloc`, `mena`, `latam`, `usa`, `afr`) on your countries by a condition-based rule, and remove it when the rule stops holding. Set it only if your loc exists. Until a region sets its variable, the game logs that variable as "read but never set" and its entry never shows: the ebloc branch, which already has `cwp_ebloc_proxy_war_title` and `_reason`, is expected to set `cwp_proxy_war_flavor_ebloc`.
2. Write `cwp_<region>_proxy_war_title` and `cwp_<region>_proxy_war_reason` (required). `cwp_<region>_proxy_war_open_t` and `_open_d` (the opening event, `cwp_afr.40`) are optional: the selectors list them only for regions that provide them (currently `afr`); ask to be added.
3. Selectors: `cwp_proxy_war_title`, `cwp_proxy_war_reason`, `cwp_proxy_war_open_t`, `cwp_proxy_war_open_d` (`common/customizable_localization/cwp_proxy_flavor.txt`, type country, regions in the order asia, eur, ebloc, mena, latam, usa, afr, then the fallback). Only regions that hook in are listed (now ebloc and afr in title/reason, afr in open_t/open_d): ask the owner of this file to add yours. Fallback keys: `cwp_proxy_war_generic_title`, `_reason`, `_open_t`, `_open_d` (`localization/english/cwp/cold_war/cwp_proxy_war_l_english.yml`). The JE title and reason keys are `[ROOT.GetCountry.GetCustom('cwp_proxy_war_title')]` and `..._reason`; the event's title and description use `_open_t`/`_open_d`.
4. Text rules (every region, ebloc included): fit every moment the entry can open, no dates, nothing asserted that may not hold (the entry can open with one camp backing either side, or both). That includes not assuming both camps are involved. Reason in the first person plural, 100 words or fewer; title 39 characters or fewer; open_d 80 words or fewer; dynamic names.

Africa's switch: `common/on_actions/cwp_afr_tmpl_flavor_on_actions.txt` sets `cwp_proxy_war_flavor_afr` on a country with `cwp_former_colony` and a capital in `geographic_region_subsaharan_africa`, and removes it when either fails.

The emergency-rule hand-off for the USA content reads `has_variable = cwp_tmpl_er_active`, a country variable the emergency-rule template is asked to set while its JE is open (not set on this branch yet).

## Cut and why (2 Dec 2026)

| Cut | Why |
|---|---|
| Space race | Jack deferred all space content. Kept on local branch `archive/usa-afr-space-race` (cc865856a: JE, three milestone buttons, events `cwp_usa.30-31`) |
| US tag and date gates on all six USA JEs; McCarthy/King templates as triggers; censure, prosecutor and treaty flags as endings | scripted history; replaced by the general forms above |
| `resign_and_retire` in the scandal | forced removal of a ruler |
| SALT/INF names and the outlawed-dissent condition for the third treaty | named historical sequence; glasnost encoded as a gate |
| Nigeria/Biafra (`create_country` BIA, claims) | named secession; secessionist region is a `cwp_tmpl_` template (`sr` flavor added) |
| Greater Somalia and the Ogaden (claims on STATE_OROMIA, union by annex) | disputed territory is a template (`dt` flavor) |
| Congo crisis | tag-gated; army and secession belong to the `ac` and `sr` templates |
| Ethiopian revolution (Derg), annex Eritrea | tag/date-gated; army versus communists is a template (`ac` flavor); annexation |
| Rhodesian UDI (`make_independent`), Lancaster House, Namibia release | forced independence; liberty desire and decolonization decide |
| Mozambique and Nkomati | tag-gated pair; the minority-rule JE's total-strategy lever covers destabilization of neighbors |
| South African state of emergency button | emergency rule is a template (`er` flavor) |
| Angola bar and accords button | the bar and a button decided the war; the proxy-war JE now ends on the civil war itself |
| Cuba and South Africa AI weights on the aid decisions | tags steering history |
| `cwp_afr_war_support` and its line in `zz_vanilla_script_values.txt` | its only lines were Biafra and the Ogaden |

## Deferred (Jack 2 Dec): space race

Script and loc are kept on local branch `archive/usa-afr-space-race` (cc865856a). Design as built: `je_cwp_usa_space_race`, a race (pattern 10) with milestone buttons (pattern 3), one JE per camp leader at great-power rank with `rocketry`; firsts (satellite, crewed orbit, Moon) in global variables. Buttons cost `cwp_cost_m` for 12/24/48 months, gated on techs (`rocketry`, `transistors`, `satellite_communication`, `third_generation_computers`) and building levels (untuned); benefit prestige, plus a "first" modifier. Events `cwp_usa.30` (a rival's satellite: fund science education or dismiss it) and `.31` (a Moon landing: congratulate, or wind down our program). To revive under the 2 Dec rule: drop its 1955 date gate, keep it open to any great power, and keep the firsts as levers rather than endings. Vanilla's video alias is `unspecific_airplane` (lowercase).

## Open follow-ups

- **Laws-as-practised follow-ups: done** (10 Dec 2026, branch `local/usa-afr-1210`). (1) The welfare gate (`fix/welfare-gate`) had already merged cleanly with our one-line tooltips on CWP2; no change. (2) `je_cwp_usa_civil_rights` now needs legal segregation (`law_racial_segregation`) in `is_shown_when_inactive`: national supremacy, the ordinary law of a nation-state where one nation dominates, opened it in NOR, HUN, PHI (1946) and BEL, LUX, FRA, AUS, POR, SYR, IRQ by 1952 (observer batch-6eab, CWP2 bdb860a72). The same rule applies to `cwp_afr_has_minority_citizenship` (segregation or ethnostate only), which had opened minority rule in Yugoslavia in April 1946. Endings follow: massive resistance counts segregation only; civil rights closes (hidden) once segregation and ethnostate are gone and the movement is under 5% (both replaced on 24 Dec 2026, see [civil-rights.md](civil-rights.md)); minority rule's second ending is the law gone without universal suffrage, so the entry cannot stick open under a limited franchise. (3) Red Scare fear: under protected speech the bar's free-press factor is now -0.25 a month instead of -0.5, so a democracy with a communist rival and a domestic communist threat drifts +0.25 a month instead of 0 (`cwp_red_scare_bars.txt`; the bar belongs to the Red Scare content, changed here on the coordinator's request).
- **Minority rule tests the population (10 Dec 2026, AAR run b66e35e3d).** Kenya, Northern Rhodesia, Angola and Mozambique start on the settler package's `law_racial_segregation`, kept it into independence and opened Minority Rule though their own cultures were the majority. Minority rule is now the exclusionary law and primary cultures under half the population (`cwp_afr_ruling_cultures_are_minority`, `common/scripted_triggers/cwp_afr_triggers.txt`); the civil rights entry is the same law with them at half or more. The movement threshold stays as the mobilization gate. New states drop an inherited colour bar when their primary cultures are the majority (`cwp_new_state_drop_segregation`, see [decolonization.md](decolonization.md)).
- **Settler-ruled states take the settler cultures as primary (Jack, 18 Dec 2026).** Southern Rhodesia (MTB) started with Shona, Chewa and Zulu primary and South West Africa (NAM) with Khoisan, Chewa and Mongo, so their colour bar (`effect_starting_laws_1946_apartheid_settler_state`) fell on the settlers and `je_cwp_afr_minority_rule` could never open there. Rule: a state on the settler law package has the settler cultures as primary, as SAF already had (boer, english). MTB is now `english`, NAM `boer north_german english` (`common/country_definitions/starting_countries.txt`). MTB had no European pops at all, so STATE_ZAMBEZI gains 82,000 `english` (1946 census, about 82,000 Europeans). The package sets `cwp_settler_state_var`, and the handover skips its local-culture-at-independence swap for such a state (`cwp_handover_effects.txt`): NAM runs under `gov_cwp_crown_colony_governor`, so without the skip it would take Chewa and Khoisan as primary the month it left SAF. MTB (`gov_cwp_self_governing_colony`) was never covered by the swap. Minority rule opens once either is independent and its movement qualifies. To check in the next observer run: the start IGs and legitimacy of MTB and NAM (the start-governments rule picked their ruling IGs under the old cultures), and NAM's European pops (about 7,000 against about 37,000 in 1946).
- **For Jack (not changed):** in the same run the USA never opened the Red Scare (so no McCarthyism) or civil rights by 1952. Red Scare candidates need a communist movement of 5% or more or a communist-led interest group at home, which the USA lacks; civil rights needed a civil rights movement of 5% or more (it now opens on the law, [civil-rights.md](civil-rights.md)). Whether the American scare should also open from threats abroad alone (a communist rival with the bomb, a lost ally) is a design call.
- **African coup flavor: done** (3 Dec 2026, branch `local/afr-coup-flavor`). `cwp_coup_flavor_afr` is set by the same switch as the template flavor (`common/on_actions/cwp_afr_tmpl_flavor_on_actions.txt`: former colony with a Sub-Saharan capital, no tags); the afr block sits before the generic fallback in `cwp_coup_flavor.txt`; text in `localization/english/cwp/africa/cwp_afr_coup_l_english.yml` (stem plus `_1/2/4/5` `_t`/`_d`). No USA flavor (a US coup is not a generalizable need). No sponsored plots: the proxy-war decisions send aid to a government or arms to insurgents, which does not map onto a coup plot.

- Observed (batch-6eab, 1946-52): minority rule opened in YUG (fixed above) and KKY (1951); Welfare Expansion 27 holders at 1946.11; the scandal never opened. Still untested: how often the generic welfare, stagflation and scandal JEs open, and whether the demagogue's popularity thresholds are reachable.
- Map: the Ogaden has no state region of its own (inside STATE_OROMIA, Ethiopia's capital).
- Decolonization: Eritrea stays a British military occupation forever.
- **AI enacts what a movement entry asks for** (10 Dec 2026, branch `aar/ai-laws`; AAR 1991 run b66e35e3d: the USA kept segregation to 1991 with `je_cwp_usa_civil_rights` open since 1947). Neither AI hook knew the entry, and no agenda listed a Cold War movement. Rule: an entry opened by a movement against a law counts as an enactment entry while that law stands. `cwp_ai_has_movement_enactment_je` (`common/scripted_triggers/cwp_ai_triggers.txt`: civil rights open in its Movement chapter (since 24 Dec 2026) or minority rule open, and `cwp_afr_has_minority_citizenship`) joins `has_enactment_je_or_law_commitment` (+25 change-law chance in the agendas); `cwp_ai_movement_je_wants_law` joins `ai_has_enact_weight_modifier_journal_entries` (+750 on any citizenship, distribution-of-power or judiciary law, the groups the entries' outcomes check, when the civil rights movement's `law_enactment_stance` for it beats the current law; universal suffrage added in the second review, since majority rule needs it). The step taken still depends on the agenda's progressiveness range: a conservative agenda can reach cultural exclusion, not multicultural. Movement allies: `movement_cwp_civil_rights` is now in the egalitarian, socialist, welfare and human-rights agendas' `pro_movements` (test in the note above `ai_strategy_socialist_agenda`); the liberal agenda fails the test (industrialists and petty bourgeoisie take no citizenship stance). Not observer-verified yet.
  - The +750 goes to four laws the entries' outcomes ask for (cultural exclusion as the step up from segregation, multicultural citizenship, universal suffrage, an independent judiciary), when the civil rights movement prefers it to the current law. The laws are compared (`scope:law.type = law_type:...`), not scoped into: `scope:law.type = { is_same_law_group_as = ... }` logged mixed trigger scopes (staging, 11 Dec 2026).

- **No grind buttons (18 Dec 2026):** the Great Society's War on Poverty is a standing stance (`cwp_stance_usa_gs_poverty`: programme modifier with no duration, money cost renewed from the JE pulse, ended by every outcome and by `cwp_usa.21` through `cwp_usa_gs_poverty_stance_end`). McCarthyism's embrace button is once per file (`cwp_usa_mcc_embraced` on the JE). Arms-control proposals stay timed responses (`cwp-grind-ok`). The McCarthy censure is once per demagogue (`cwp_usa_mcc_censured_var` on his character; the 24-month cooldown is gone). The Red Scare's defended-liberties fear bump expires after 35 days if no pulse clears it.

## US journal entries off the clock (19 Dec 2026, outcome-variance thread)

The observer runs shared one start, and these entries read start-state facts with deterministic bars, so they fired in the same years every run (`diag-recurring.md`, finding 2). No dates decide anything; the 1947 floor on the Red Scare stays a gate on what is possible.
- **Welfare Expansion** (`je_cwp_usa_great_society`): the bar is `cwp_usa_gs_months_var`, an absolute goal of 216 months. `on_monthly_pulse` adds a month while `cwp_usa_gs_expanding` holds (reformers in government, no laissez-faire, no default, no war, no slump of 10% unemployment in three states), double while the anti-poverty programme runs, and takes one back while `cwp_usa_gs_retrenching` holds (laissez-faire, default, no reformer in government). Postwar recovery alone used to lift average SoL by 2 within months. Endings unchanged (no new ledger calls). Tune: the goal, and the programme's double count.
- **Red Scare** (`je_cwp_red_scare`, [red-scare.md](red-scare.md)): `possible` also needs `cwp_rs_alarm_var`, set by `cwp_rs_monthly_alarm` (`common/on_actions/cwp_red_scare_on_actions.txt`): a candidate country rolls each month at `cwp_rs_alarm_chance` percent (`cwp_red_scare_values.txt`): 1, plus 1 each for a communist great power in reach, communists at home, a communist rival, a communist neighbour, a communist power with the bomb when we have none, and a war with a communist state (max 6). Expected: a threatened West opens about 1948-55, a sheltered one may never. McCarthyism follows the fear bar as before, so it now spreads too. Not yet in the weights: spy cases (no event feeds them), a lost war.
- **Stagflation** (`je_cwp_usa_stagflation`): `cwp_usa_sf_fuel_spike` (fuel 50% over base for six consecutive months (any month below 50% resets the counter) after a time in the last three years within 25% of base; tracked by `cwp_usa_sf_fuel_watch` in `cwp_usa_on_actions.txt`, variables `cwp_usa_sf_fuel_ordinary_var` and `cwp_usa_sf_spike_months`) plus `cwp_usa_sf_prices_rising` (two of groceries, clothes, services, electricity 15% over base: the stand-in for inflation, which the game does not model) plus the existing unemployment test. Fuel-poor markets (India, Germany, the zones, over base from 1946) never had an ordinary month, so they never qualify. The energy crisis entry is no longer an opening route. Untested: whether any run's fuel price ever passes 25% then 50% (if not, the entry never opens and the 25% band is the first lever).

## One story of presidential strength (24 Dec 2026, sprint 2, piece 10d)

Welfare Expansion and Stagflation can open again 20 years after an ending: `cwp_usa_reopen` adds them, because the engine never reopens a concluded entry by itself. Welfare Expansion, the scandal, Stagflation and the demagogue read and move the standing of the head of government ([leader-standing.md](leader-standing.md)) and show it in their status lines. **Untested in game.** Each closes for 240 months, not for good (the demagogue: once), and records an ending: `usa_great_society`, `usa_watergate`, `usa_stagflation`, `usa_mccarthyism`.
- **A mandate builds it:** a month of expansion counts 1, +1 with the war on poverty (declaring it needs a working majority), +1 with a mandate (`cwp_pm_welfare_pace`). Built: ruler popularity +10 for 24 months, lower-strata SoL +0.5 for 10 years (was legitimacy +5). `cwp_usa.20` A puts +15% on the health insurance bill (`cwp_usa_gs_health_lever_monthly`), or cuts the bureaucracy cost of the health system by 20% where it is law already.
- **A war drains it:** war stops the bar, an unpopular one runs it backward, unless `cwp_usa.21` paid for both, which also holds off retrenchment over war debt (money, or a surtax that costs the ruler 5 popularity; `cwp_usa_gs_war_funded`, 24 months).
- **A scandal turns on the legislature:** `cwp_usa_wg_articles_ready` needs a hostile legislature (`cwp_pm_legislature_hostile`) and any evidence, or a prosecutor who holds the tapes. In `cwp_usa.42` a friendly legislature offers censure; a trial convicts at `cwp_pm_conviction_odds` percent (10 to 85). The scandal costs the president 15 popularity; the old legitimacy -5 is gone.
- **Stagflation breaks a government:** ruler popularity -10 while it lasts (not in a new leader's first year, not under price controls; it leaves a leader who falls). A new leader starts the 12 months toward malaise at 0, with the first year free. Malaise: ruler popularity -10 for 36 months and, in a parliamentary system, an election in 3 months.
- **The demagogue:** each answer in `cwp_usa.2` and `.3` now has a price for somebody; running on the communist issue gives the ruler +5 popularity for 24 months.
- Optional popups keep the shared distance of six months for the player (`cwp_dem_quiet`); openers and `cwp_usa.40` to `.42` ignore it but set it.
