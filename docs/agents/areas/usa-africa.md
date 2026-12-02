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
| `je_cwp_usa_mccarthyism` "The Demagogue of the Red Scare" | the country has `je_cwp_red_scare` with fear >= 35 and an anti-communist IG (Petty Bourgeoisie, Agrarian Communities, Religious Groups, Rural Landowners) has a non-ruler leader | his popularity collapses or his IG is marginal (sets the Red Scare's `cwp_rs_accusers_discredited_var`), he is gone, or his IG governs with three Red Scare measures in force |
| `je_cwp_usa_civil_rights` "The Civil Rights Movement" | voting franchise, segregation or national supremacy law, civil-rights movement >= 5% | legal equality by law, or massive resistance (ethnostate, or powerful governing landowners against a strong movement) |
| `je_cwp_usa_great_society` "Welfare Expansion" | universal suffrage, Organized Labor or Educated Professionals in government | SoL target plus public health and social security reached, or retrenchment (default, war debt) |
| `je_cwp_usa_watergate` "An Abuse-of-Power Scandal" | event `cwp_usa.40`, fired by `cwp_usa_on_actions.txt` for a presidential republic with an intelligence agency, secret police or the loyalty program, a hostile press and an election campaign | the implicated ruler leaves office (elections, death), the press is silenced after two years, or legitimacy collapses |
| `je_cwp_usa_stagflation` "Stagflation" | not a command economy, the energy crisis or dear fuel, high unemployment in several states | deregulation under Business Interests, an incomes policy under Organized Labor, or a crisis of confidence |
| `je_cwp_usa_arms_control` "Strategic Arms Limitation" | both camp leaders nuclear, detente tech, relations poor or better | detente when relations with the rival leader are friendly and there is no war; the race resumes on war or hostile relations. Three generic agreement tiers (proposed, answered by the other leader) are levers only |

### `cwp_afr_` (any qualifying country)

| JE | Opens when | Ends when |
|---|---|---|
| `je_cwp_afr_minority_rule` "Minority Rule" | exclusionary citizenship law (segregation, national supremacy, ethnostate), no universal suffrage, civil-rights movement >= 25% (proxy for "the excluded are the majority") | majority rule by law, or the law falls without elections. Native bar: countries embargoing us. Bush-war modifier scales with free majority-rule neighbors |
| `je_cwp_afr_proxy_war` "A Proxy War" | a revolution or secession civil war while a camp aids the government (`cwp_cw_aid_recipient` / `cwp_cw_fraternal_target`) | the civil war is over; the government's camp at that moment picks the ending. Decisions let any East-camp or West-camp country aid or arm the sides |

### Template flavor hooks

`common/on_actions/cwp_afr_tmpl_flavor_on_actions.txt` sets `cwp_tmpl_<code>_flavor_afr` for er, dp, ac, na, dt and sr on every former colony (`cwp_former_colony`) whose capital is in `geographic_region_subsaharan_africa` (removed when either stops holding). Text in `localization/english/cwp/africa/cwp_afr_tmpl_l_english.yml`. Variables and loc only, no `cwp_tmpl_` trigger or effect is referenced. Land **after `feat/asia-generalize`**, which reads the switches (without it the variables are set but never read). The `dt`/`sr`/`na` texts use the scopes the contract names (`JournalEntry.GetTarget`, `scope:cwp_tmpl_target`); confirm once the template script exists. No `usa` flavor yet.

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

- Untested: whether movement support ever reaches the minority-rule threshold of 25%, how often the generic welfare, stagflation and scandal JEs open, and whether the demagogue's popularity thresholds are reachable.
- Map: the Ogaden has no state region of its own (inside STATE_OROMIA, Ethiopia's capital).
- Decolonization: Eritrea stays a British military occupation forever.
