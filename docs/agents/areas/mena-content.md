# Area notes: Middle East and North Africa content (cwp_mena_)

Branch `feat/mena-content` (local, off CWP2). Testing waived to the staging startup check (Jack, 2 Dec 2026).

## History of this branch

1. First build (2 Dec 2026, commits up to f8c82a96a): ten journal entries replaying MENA history 1946-1991 (Palestine Mandate and partition, Arab-Israeli wars to Camp David, Suez, the UAR, Lebanon, Abadan, White Revolution, OPEC, Iran-Iraq War, the FLN's external front).
2. **Jack's rule, 2 Dec 2026 20:31 UTC:** "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." A fresh reviewer classified all 191 items; every one of the ten JEs was scripted history (tag-gated starts, war-declaring buttons, scripted partition/annexation/secession, named characters). All of it was removed (21ac5d292), including the war-support hook line in `zz_vanilla_script_values.txt` and the two save tooltips in `cwp_event_choices_l_english.yml`. The branch now touches no shared file.
3. Rework: three general mechanics any country can meet, plus flavor hooks for the shared Cold War templates.

## What the branch contains now

No tag, state, culture, character or date opens anything (the 1968 floor of the hijackings only makes them possible), and no effect declares a war or creates, annexes or transfers a country or state. Two options formalize a change that has already happened: `cwp_fm.2` a (the monarch governs) and `cwp_rr.4` c (theocracy). The holder of a concession can open a diplomatic play (`cwp_cd`). The outcomes read the game.

| Journal entry | Context | Opens when | Ends when |
|---|---|---|---|
| `je_cwp_mena_cartel` (producers' cartel) | contextless (`je_group_cwp_mena`, "Oil Producers") | 4 or more independent countries own 12+ levels of oil extraction (`bg_oil_rig`) | **Producer power**: oil sells 50%+ above base in the founder's market for 12 months in a row; **break-up**: fewer than 3 independent members after 2 years. Reopens 10 years after a break-up |
| `je_cwp_mena_reform` (reform from above) | country, internal affairs | the decision `Proclaim a Reform Program`: a monarchy whose monarch governs, voting or not (`cwp_coup_executive_monarchy`, so the Egypt and Iraq of 1946 qualify), or one under autocracy, neo-absolutism or oligarchy, with powerful landowners, no insurrection, at peace (authority cost) | **Consolidation**: land reform, women's suffrage and 40% literacy as stages, a referendum, then 60 months without an insurrectionary IG; **revolution**: the monarchy is gone (through the game's own revolutions or laws); **abandonment** |
| `je_cwp_mena_confessional` (confessional power-sharing) | country, internal affairs | an independent, non-autocratic country where no religion reaches 60% and two reach 20% (`religion_percent_country` over every religion key) | **Pact holds** (120 months of legitimacy 40+ and no insurrectionary IG), **reconciliation** (mission button with any cordial neighbor as mediator), **the fighting burns out**, **revolution**, abandonment |
| `je_cwp_fm_kings_dilemma` (The King's Dilemma) | country, internal affairs | yearly check: a sovereign monarchy whose monarch governs (`cwp_coup_executive_monarchy`), or a parliamentary crown with legitimacy below 40; not beside the royal or the institutional question | **Officers' revolution** or **republic** (told apart by a coup during the reign), **dynasty endures** (monarch dies, heir accedes; the entry reopens for the heir), **parliament governs** (60 months), **abdication** |
| `je_cwp_rcc_council` (The Revolutionary Command Council) | country, internal affairs | 60 days after a successful coup whose leader is an Arab socialist, Baathist, pan-Africanist, agrarian reformer or jingoist of the Armed Forces | **State of the masses** (button, amendment `cwp_amendment_peoples_authority`), **party of the revolution**, **return to the barracks**, **second coup**, **founder gone**, **ten years by decree** |
| `je_cwp_cd_dispute` (The Concession Dispute) | country (target: the holder), foreign affairs | the decision `Annul the Concession`: an independent canal or 3-level oil state with a foreign holder; not where `cwp_latam_expropriate_decision` can be taken | **Sovereignty** (12 months with bureaucracy not in deficit and no attack), **settlement** (button), **reversed** (a coup, or the canal port or the wells lost) |
| `je_cwp_rr_revival` (Religious Revival) | country, internal affairs | yearly check, one chance in four, at most four AI countries: religious groups out of government but not marginal, a religious movement with 10% support, and a secular modernizer (separation, state atheism, women's suffrage, a Baathist, Arab socialist or Kemalist ruler, or land reform from above) | **Theocracy**, **clergy in government** (24 months), **co-opted** (state religion or religious schools newly in force), **secular state** (support below 8% for 24 months) |
| `je_cwp_ter_haven` (Safe Haven) | country (target: the hijacked country), internal affairs | the host of a hijacked airplane shelters the hijackers (`cwp_ter.1` a). Hijackings: from 1968, in a country with jet airliners and an armed quarrel at home, one chance in five a year, 14 months apart worldwide | **Expelled** (the army), **surrendered**, **the haven's government falls** to a coup, **conflict settled at its source** (12 months without a cause) |

Cartel buttons: Convene the Exporters (influence), Agree Production Quotas (a standing stance, toggle button: the output cut and the legitimacy of controlling the nation's oil hold with no duration until the member ends it, leaves the cartel or the entry ends; `cwp_stance_mena_cartel_quota`) and Declare an Oil Embargo (once per war: `cwp_mena_embargo_war` is cleared by the entry's pulse when the member is at peace; the 6-month output cut via `building_group_bg_oil_rig_throughput_add`; the price change happens in the market, so the consumer-side `je_cwp_energy_crisis` can open by itself). Events: `cwp_mena_cartel.1` invitation, `.2` quota quarrel. Confessional buttons: Allocate Offices (bureaucracy), Rebuild the Army (`cwp_cost_m`) and Request Peacekeepers (influence) are standing stances (toggle buttons, `cwp_stance_mena_conf_*`; the army lapses with the fighting or default, the peacekeepers with the breakdown, all with the entry); Convene Reconciliation Talks is a mission with no cooldown. Reform's referendum button has no cooldown (the variable hides it after the first press). Reform events `cwp_mena_reform.1` (landowners resist), `.2` (clergy oppose). Confessional events `cwp_mena_confessional.1` census dispute, `.2` militias, `.3` communal violence.

Breakdown and the shared emergency-rule template are mutually exclusive by variables (agreed with the Asia thread, 2 Dec 2026): the breakdown phase sets `cwp_mena_confessional_breakdown` (cleared on every exit; Asia's emergency rule will not open while it is set), and breakdown cannot start, nor its modifier apply, while `cwp_tmpl_er_active` is set. Neither side names the other's JE. `cwp_tmpl_er_active` is only ever set by `feat/asia-generalize`; without that branch the guard is always false (the game may log it as read but never set).

Ownership boundaries: the confessional JE tracks national power-sharing and reads no state or separatist movement, so it does not overlap the Asia thread's secessionist-region template. Nationalization of foreign holdings and coups belong to the Latin America thread; nothing here nationalizes or dismisses a government.

## Flavor hooks for the shared templates (`cwp_tmpl_`, Asia thread)

Contract: `docs/agents/areas/cold-war-templates.md` on `feat/asia-generalize`. `common/on_actions/cwp_mena_flavor_on_actions.txt` sets `cwp_tmpl_na_flavor_mena` and `cwp_tmpl_ac_flavor_mena` on independent countries with their capital in `geographic_region_middle_east` or `geographic_region_north_africa_egypt`, and `cwp_tmpl_sr_flavor_mena` / `cwp_tmpl_dt_flavor_mena` on any country with its capital there; each is removed when the condition fails. Text: `localization/english/cwp/mena/cwp_mena_flavor_l_english.yml` with selectors in `common/customizable_localization/cwp_mena_flavor.txt` (Kurdish-majority states for `sr`; regional text for `dt`; falling back to `cwp_tmpl_<code>_generic_<field>`). The hooks reference no `cwp_tmpl_` script, so they are inert until `feat/asia-generalize` lands; the generic fallback keys come with that branch.

## The King's Dilemma (`cwp_fm_`)

One entry is one reign. It adds no coup and no bar: the coup system decides, `je_cwp_mena_reform` is the crown's way out, and the status line shows the first thing that threatens the throne, with the live figures (army approval, legitimacy, radicals, debt) in its tooltip. The opening event sets on whom the monarch relies until the reign ends (`cwp_fm_bargain_*`). A parliamentary crown can become a governing one: `cwp_fm.2` revokes the constitutional-monarchy amendment, which is the only way the Iran of 1946 reaches the officers' revolution. A succession is found by comparing `var:cwp_fm_king` with the reigning monarch each month, never during a regency.

If too few monarchies fall, lower `cwp_fm_bargain_army` (+3), not the coup system's gate. The wider reform decision (above) also changes the shares of `mena_reform`.

To check in game: whether revoking the amendment moves the country to a monarch-ruled government type at once; whether the heir takes the throne in `cwp_fm.5` and the old monarch goes into exile; the status line and its tooltip.

## The Revolutionary Command Council (`cwp_rcc_`)

Each road is a law or a fact of politics, so the entry never decides. The button needs autocracy, a presidential republic, 3 oil levels and legitimacy 40; it adds an amendment, and the amendment gives the government type `gov_cwp_state_of_the_masses` (its file must sort before `cwp_000_cold_war_regimes.txt`). While the entry or the amendment is held, one year in four brings a proposal of union to a cordial country of the same nation, at most every 5 years. A federation is a 5-year defensive pact; it never annexes. Where the Arab union (`cwp_union_`) is awake, both sides also take the pro-union stance there.

To check in game: whether adding the amendment changes the government type at once; whether `withdraw` ends the pact inside its binding period.

## The Concession Dispute (`cwp_cd_`)

`common/history/global/cwp_cd_concessions_1946.txt` names the 1946 holders (Egypt, Iran, Iraq: Britain; Nejd, Panama: USA), because the canals and wells are locally owned in the game. Any other canal or oil state finds its holder from foreign ownership (2% of GDP). Once per country and game. The holder answers with a conference, a boycott (oil), force (canal, if its army is stronger and the canal state passes `is_potential_treaty_port`), a sponsored plot through the coup system (oil), or not at all. Before force, the holder's camp leader decides whether to stop it; if the holder leads the camp, the next great power of that camp does.

To check in game: whether `dp_take_treaty_port` against the canal state is valid. If it never is, the force option never shows, and `dp_regime_change` is the fallback.

## Religious Revival (`cwp_rr_`)

The entry asks where the preacher is: `cwp_rr_place` 1 pulpit, 2 prison, 3 abroad, 4 dead. Each place puts one modifier on the stronger of the two religious movements (`movement_cwp_islamist`, `movement_religious_majority`), so it works for any faith. After 24 months abroad the exile's recorded sermons turn the loss into a gain. The funerals (`cwp_rr.2`) come at most three times, 40 days apart, then rest for 5 years; only Muslim countries see the name "The Fortieth Day". `cwp_rr.4` c activates theocracy outright, because the option formalizes a government that has already lost the army and the streets (army approval below 0, radicals 25%).

To check in game: whether an exiled preacher comes home with the agitator role.

## Safe Haven (`cwp_ter_`)

A hijacking needs a cause in the victim's own politics (`cwp_ter_has_cause`): an armed New Left, a secessionist region, or a suppressed or protesting national minority. The host is a country with bad relations, never of the victim's camp, a rival three times as likely. Sheltering is the only thing that opens the entry; its cost grows with the number of groups (`cwp_ter_guests`, 1 to 4), and at three the haven must fight, sign or hand them over. A government with elections never shelters under the AI.

## Flavor to add later (not built)

- Latin America's nationalization template (`feat/latam-cold-war-content`, not on CWP2 yet): canal nationalization by a canal-owning state, oil nationalization through a national oil company or a consortium.
- Emergency rule: martial law and rule by decree under a regent or officers' council. Dominant party: the Arab socialist party-state, controlled multipartyism. Developmental state: five-year plans, land reform, high dams. Divided nation or a union template: pan-Arab union projects.
- The Arab-Israeli wars, Suez, the Iran-Iraq War and the Palestine question now come only from normal diplomacy and claims; their texture belongs in the disputed-territory flavor once the template lands.

## Open points

- The confessional opening rule also catches some European countries with large colonial or minority religious populations (the Netherlands); Lebanon passes only narrowly (about 59% Sunni in the 1946 pops, no Christian pops seeded).
- Only USA, RUS and VNZ reach the exporter threshold in 1946, so the cartel opens only once more producers develop.
