# Area notes: Middle East and North Africa content (cwp_mena_)

Branch `feat/mena-content` (local, off CWP2). Testing waived to the staging startup check (Jack, 2 Dec 2026).

## History of this branch

1. First build (2 Dec 2026, commits up to f8c82a96a): ten journal entries replaying MENA history 1946-1991 (Palestine Mandate and partition, Arab-Israeli wars to Camp David, Suez, the UAR, Lebanon, Abadan, White Revolution, OPEC, Iran-Iraq War, the FLN's external front).
2. **Jack's rule, 2 Dec 2026 20:31 UTC:** "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." A fresh reviewer classified all 191 items; every one of the ten JEs was scripted history (tag-gated starts, war-declaring buttons, scripted partition/annexation/secession, named characters). All of it was removed (21ac5d292), including the war-support hook line in `zz_vanilla_script_values.txt` and the two save tooltips in `cwp_event_choices_l_english.yml`. The branch now touches no shared file.
3. Rework: three general mechanics any country can meet, plus flavor hooks for the shared Cold War templates.

## What the branch contains now

No tag, state, culture, character or date opens anything, and no effect declares a war, changes a law, or creates, annexes or transfers a country or state. The outcomes read the game.

| Journal entry | Context | Opens when | Ends when |
|---|---|---|---|
| `je_cwp_mena_cartel` (producers' cartel) | contextless (`je_group_cwp_mena`, "Oil Producers") | 4 or more independent countries live off oil: spare crude and fuel worth 20%+ of GDP, GDP per head without oil under twice the world average, in a market that exports more of either than it imports. One of them has International Institutions ([economy-overhaul-oil.md](economy-overhaul-oil.md), section 3) | **Producer power**: world crude demand 10%+ over supply (`cwp_mining_world_ratio_oil`) for 12 months in a row; **break-up**: fewer than 3 independent members after 2 years; **given up**: 20 years without control of the price. The last two only make the entry go quiet (`cwp_mena_cartel_close_check`, events `cwp_mena_cartel.3` and `.4` to the members), so it reopens after 10 years; a concluded contextless entry cannot ([decolonization.md](decolonization.md), "Entries that come back") |
| `je_cwp_mena_reform` (reform from above) | country, internal affairs | the decision `Proclaim a Reform Program`: a monarchy under autocracy, neo-absolutism or oligarchy with powerful landowners, no insurrection, at peace (authority cost) | **Consolidation**: land reform, women's suffrage and 40% literacy as stages, a referendum, then 60 months without an insurrectionary IG; **revolution**: the monarchy is gone (through the game's own revolutions or laws); **abandonment** |
| `je_cwp_mena_confessional` (confessional power-sharing) | country, internal affairs | an independent, non-autocratic country where no religion reaches 60% and two reach 20% (`religion_percent_country` over every religion key) | **Pact holds** (120 months of legitimacy 40+ and no insurrectionary IG), **reconciliation** (mission button with any cordial neighbor as mediator), **the fighting burns out**, **revolution**, abandonment |

Cartel buttons: Convene the Exporters (influence), Agree Production Quotas (a standing stance, toggle button: the output cut and the legitimacy of controlling the nation's oil hold with no duration until the member ends it, leaves the cartel or the entry ends; `cwp_stance_mena_cartel_quota`) and Declare an Oil Embargo (once per war: `cwp_mena_embargo_war` is cleared by the entry's pulse when the member is at peace; the 6-month output cut via the rig and platform throughput modifiers; the price change happens in the market, so the consumer-side `je_cwp_energy_crisis` can open by itself). Events: `cwp_mena_cartel.1` invitation, `.2` quota quarrel. Confessional buttons: Allocate Offices (bureaucracy), Rebuild the Army (`cwp_cost_m`) and Request Peacekeepers (influence) are standing stances (toggle buttons, `cwp_stance_mena_conf_*`; the army lapses with the fighting or default, the peacekeepers with the breakdown, all with the entry); Convene Reconciliation Talks is a mission with no cooldown. Reform's referendum button has no cooldown (the variable hides it after the first press). Reform events `cwp_mena_reform.1` (landowners resist), `.2` (clergy oppose). Confessional events `cwp_mena_confessional.1` census dispute, `.2` militias, `.3` communal violence.

Breakdown and the shared emergency-rule template are mutually exclusive by variables (agreed with the Asia thread, 2 Dec 2026): the breakdown phase sets `cwp_mena_confessional_breakdown` (cleared on every exit; Asia's emergency rule will not open while it is set), and breakdown cannot start, nor its modifier apply, while `cwp_tmpl_er_active` is set. Neither side names the other's JE. `cwp_tmpl_er_active` is only ever set by `feat/asia-generalize`; without that branch the guard is always false (the game may log it as read but never set).

Ownership boundaries: the confessional JE tracks national power-sharing and reads no state or separatist movement, so it does not overlap the Asia thread's secessionist-region template. Nationalization of foreign holdings and coups belong to the Latin America thread; nothing here nationalizes or dismisses a government.

## Flavor hooks for the shared templates (`cwp_tmpl_`, Asia thread)

Contract: `docs/agents/areas/cold-war-templates.md` on `feat/asia-generalize`. `common/on_actions/cwp_mena_flavor_on_actions.txt` sets `cwp_tmpl_na_flavor_mena` and `cwp_tmpl_ac_flavor_mena` on independent countries with their capital in `geographic_region_middle_east` or `geographic_region_north_africa_egypt`, and `cwp_tmpl_sr_flavor_mena` / `cwp_tmpl_dt_flavor_mena` on any country with its capital there; each is removed when the condition fails. Text: `localization/english/cwp/mena/cwp_mena_flavor_l_english.yml` with selectors in `common/customizable_localization/cwp_mena_flavor.txt` (Kurdish-majority states for `sr`; regional text for `dt`; falling back to `cwp_tmpl_<code>_generic_<field>`). The hooks reference no `cwp_tmpl_` script, so they are inert until `feat/asia-generalize` lands; the generic fallback keys come with that branch.

## Flavor to add later (not built)

- Latin America's nationalization template (`feat/latam-cold-war-content`, not on CWP2 yet): canal nationalization by a canal-owning state, oil nationalization through a national oil company or a consortium.
- Emergency rule: martial law and rule by decree under a regent or officers' council. Dominant party: the Arab socialist party-state, controlled multipartyism. Developmental state: five-year plans, land reform, high dams. Divided nation or a union template: pan-Arab union projects.
- The Arab-Israeli wars, Suez, the Iran-Iraq War and the Palestine question now come only from normal diplomacy and claims; their texture belongs in the disputed-territory flavor once the template lands.

## Open points

- The confessional opening rule also catches some European countries with large colonial or minority religious populations (the Netherlands); Lebanon passes only narrowly (about 59% Sunni in the 1946 pops, no Christian pops seeded).
- In the combined run five countries depended on oil exports by 1950 (Venezuela, Iraq, Iran, Nejd, Peru), so the technology decided when the cartel could open. Older runs had one to three, too few for a cartel.
