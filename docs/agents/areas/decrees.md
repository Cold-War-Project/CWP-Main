# Decrees

Jack (3 Dec 2026): one cohesive decree set, vanilla decrees overhauled lightly plus eight new ones. Authority is the
real cost; minuses are small and sparse. Files: `common/decrees/cwp_decrees.txt` (new), `00_decree.txt` (same-name overwrite of vanilla's file: the
reworked vanilla decrees, one definition each, no `REPLACE:`); `zz_vanilla_decrees.txt` is a comment-only stub since 10 Dec 2026 (it used to repeat every block as `REPLACE:`, so 00_decree.txt's copies were dead text), Science City's pulse in
`common/{static_modifiers,script_values,scripted_effects,on_actions}/cwp_decree_*.txt`, loc in
`localization/english/cwp/decrees/` (new) and `localization/english/replace/cwp_decrees_l_english.yml` (renames).

## Broad decrees given a purpose (after 0.3.3)

Jack, 26 Dec 2026: the mod's own decrees are "a little bit more flavorful than the just kind of generic broad spectrum"; "differentiated some of the broader ones away from the more specific ones we have, so the decrees actually feel a little bit more dynamic". Nothing was merged or cut; the broad ones changed:

| Decree | Before | Now |
|---|---|---|
| Infrastructure Program | +1 infrastructure from population, cap +20, +10% construction, any state | same +1, cap +30, no construction; only where infrastructure is under 1.5 times its use (no limit once enacted, because the decree itself raises the ratio) |
| Encourage Manufacturing, now Heavy Industry Drive | +20% all factories and urban services | +30% steel, aluminum, chemicals, cement, motors, tools |
| Encourage Agriculture, now Farm Price Supports | +20% farms and plantations | same +20%, and farmers' living standard +1 |
| Encourage Resources, now Strategic Materials Drive | +20% mining, logging, fishing, fossil fuels | +30% mining and fossil fuels, +25 pollution |
| Literacy Campaign | +25% education access, +15% qualifications | +30% education access |
| Land Settlement Scheme | +20 and +25% migration pull | +30 pull, farmers' jobs 25% more attractive |

Consequences: Infrastructure Program and Reconstruction, and Literacy Campaign and Science City, share nothing and may stand together again. Defense Production leaves the Industrial Policy family and excludes only the Special Economic Zone, which also raises arms plants. AI weights: Reconstruction, Defense Production, the Special Economic Zone and Clean Air were raised (they had 0 to 2 states in twelve saves of 1946 to 1962); the Heavy Industry and Strategic Materials weights count only the buildings those decrees help. Decree events 100, 101, 104 and 105 name only those buildings too.

Launched for one month on a 2002 save (26 Dec 2026): tooltips and exclusions work, no log lines. `relative_infrastructure` has no text for a named state (the tooltip prints a BUG line), so a trigger a player can see wraps it in `custom_tooltip`. The AI's own weight only starts an Infrastructure Program under 1.25, as before. Still to watch in a run to 1962: output of states that lose +20% on consumer goods, electronics and services; whether the AI uses the four raised decrees; and that decrees still suit the Spanish vernacular buttons, which ask for the three Encourage keys.

## Grammar

- **Authority:** 50 (relief), 75 (Clean Air Controls), 100 (standard, including the narrow Defense Production Priority), 150 (one-per-country hub).
- **AI weights at vanilla scale:** the new decrees' ai_weight bands compete with vanilla's (an Encourage decree adds 5/10/15, plus up to 100 in the country's five best states): economic bands 10/25/35 (Defense Production), 15/35 (Special Economic Zone), 15/15 (Public Housing), Clean Air 15/20/20, Reconstruction 60 a band (180 at most, x1.5 with the postwar-reconstruction strategy; relief scores 150-300 in a devastated state), Hearts and Minds 25/25/15. Each new decree's ai_weight ends with the `cwp_ai_cannot_afford_new_decree` gate (fix/ai-authority), and `cwp_ai_withdraw_one_decree` (common/scripted_effects/cwp_ai_effects.txt) can shed them: Clean Air, Public Housing and Science City early, Special Economic Zone and Defense Production (kept in wartime) with the industry decrees, Hearts and Minds and Reconstruction late. The new decrees also multiply by `scope:country.cwp_ai_decree_authority_factor`, like the vanilla ones; Reconstruction, which an occupier pays for like relief, uses `cwp_ai_decree_relief_authority_factor` and skips the gate for military-occupation subjects. The vanilla decrees' weights and gates are econ/p0-parity's (`common/script_values/cwp_ai_decree_values.txt`); this branch adds only the State of Emergency strategy terms there (human-rights agenda x0.5; junta, security, autocratic and hardline-communist agendas x1.5).
- **Vanilla value trims:** Recruitment Drive `building_training_rate_mult` 0.25 to 0.2.
- **Minus only where it is the theme:** state tax waiver -5/-10/-25% (`state_tax_collection_mult`), output -5%,
  lives (turmoil mortality). No budget or weekly-revenue costs (Jack rejected them, 3 Dec).
- **Magnitude:** +20% for broad building groups, +30% for basic industry and minerals, +40% for narrow building sets (SEZ +25%: manufacturing only, coast only).
- **Families, one per state:** Settlement (`decree_greener_grass_campaign` = Land Settlement Scheme, `decree_cwp_public_housing`; since 26 Dec 2026, after a player stacked both and drew close to a billion people into Suzhou), Industrial Policy (three Encourage decrees, `decree_cwp_special_economic_zone`; `decree_cwp_defense_production` excludes only the Zone; a new member must be added to every member's `NOR`, including the mining
  branch's resource decree if it lands) and Order (`decree_violent_suppression` = State of Emergency, `decree_cwp_hearts_and_minds`, `decree_cwp_patrol_robots`).
- **No benefit twice** (Jack, 26 Dec 2026: "you can't stack the same effect multiple times on the same states"). Beyond the families, Hearts and Minds and Public Housing exclude each other because both raise the lower strata's standard of living. Two small overlaps with Emergency Relief were removed instead, so relief is never blocked: Hearts and Minds lost +10% infrastructure, Public Housing lost -5% mortality. Tax waivers still add up: they are costs. Relief's +10% infrastructure and the Infrastructure Program's infrastructure per population may meet; they are different modifiers and relief is temporary. Before giving a decree a modifier, check that no other decree has it.
- **Threshold decrees** use a stay band: `OR = { <enter>  AND = { has_decree = <self>  <lower value> } }`.
- **Reworks keep their keys** (vanilla events and script values check them); only body and loc change.

## Roster

| Decree (key) | Family | Authority | Minus |
|---|---|---|---|
| Heavy Industry Drive (`decree_encourage_manufacturing_industry`), Farm Price Supports (`decree_encourage_agricultural_industry`), Strategic Materials Drive (`decree_encourage_resource_industry`) | Industrial | 100 | none; Strategic Materials pollutes |
| Special Economic Zone (`decree_cwp_special_economic_zone`) | Industrial | 100 | tax -10% |
| Defense Production Priority (`decree_cwp_defense_production`) | not with the Special Economic Zone | 100 | none |
| State of Emergency (`decree_violent_suppression`) | Order | 100 | turmoil mortality; barred under `law_protected_speech` |
| Hearts and Minds (`decree_cwp_hearts_and_minds`) | Order | 100 | tax -5% |
| Emergency Relief | Recovery | 50 | tax -25% (vanilla -50%); also open in a state with a food shortfall ([economy-overhaul-food.md](economy-overhaul-food.md)) |
| Reconstruction Program (`decree_cwp_reconstruction`) | Recovery | 100 | none; an occupier carries its authority like relief's |
| Public Housing Program (`decree_cwp_public_housing`) | Recovery | 100 | tax -5% |
| Village Health Workers (`decree_cwp_village_health_workers`) | Recovery | 100 | none; needs a health system and a state at least half peasant (ends under 40%). Carries 3 of the 5 mortality points `mass_vaccination` used to give ([economy-overhaul-health.md](economy-overhaul-health.md)) |
| Literacy Campaign (`decree_promote_social_mobility`) | Recovery | 100 | none; ends at 75% literacy |
| Infrastructure Program (`decree_road_maintenance`) | Development | 100 | none; needs infrastructure under 1.5 times its use |
| Land Settlement Scheme (`decree_greener_grass_campaign`) | Development | 100 | none; needs free arable land |
| Science City (`decree_cwp_science_city`) | Development | 150 | tax -5%; one per country |
| Clean Air Controls (`decree_cwp_clean_air`) | Development | 75 | output -5% (steel, chemicals, motors, combustion power) |
| Carbon Capture Program (`decree_cwp_carbon_capture`) | Development | 100 | output -5% (manufacturing), -10% (combustion power); enters at pollution 200, stays to 100 |
| Network Shutdown (`decree_cwp_network_shutdown`) | Order, but stackable | 75 | trade capacity -25%, services -15%; needs a censorship or outlawed-dissent law, or turmoil 0.25 (stays to 0.1) |
| Nation-Building Campaign (`decree_promote_national_values`) | State and nation | 100 | vanilla radicalism effects |
| Recruitment Drive (`decree_enlistment_efforts`) | State and nation | 100 | none |
| Establish Missions | retired | | colonial missionary conversion; hidden stub (`always = no`), like the `_tsarpoints` twins |

## Numbers behind the costs

From per-state tax read from two 1946-1990 observer runs of 43ec6372b (Forge `~/forge/decree-numbers/`): a -10% state
tax waiver costs the median state 0.06-0.5% of its country's weekly income; command economies barely notice (USSR
85-87% of income is state-owned dividends). The former Encourage Manufacturing's +20% repaid a 0.08-0.18 tax cut in the median
Western industrial state; narrow decrees never repay one. Universities cost about 1,400-2,300 a week per level for about
3 innovation, so Science City's +10 is worth about 4,600-7,700 a week.

## Decree events (10 Dec 2026)

`events/decree_events.txt` and `_02` are vanilla's events with building keys mapped; the yearly on_action lists 1-6 and
100-109. Structure and options are vanilla's, only loc was rewritten (`localization/english/replace/cwp_decrees_l_english.yml`,
modifier names too). Two independent drafts, a judge merged them.

| Event | Decree | Decision |
|---|---|---|
| 1, 2 | Infrastructure | rewrite: highway engineers' bids; traffic smog |
| 3 | Literacy Campaign | rewrite: first-generation graduate rises (the Copperfield template is a generated intelligentsia politician) |
| 4 | Literacy Campaign | rewrite: officer promoted from the ranks vs a patron's protege |
| 5 | Nation-Building | rewrite: national film and radio commission (opera modifier keys keep their ids, new names) |
| 6 | Land Settlement | gated off: hidden stub (touring troupe has no counterpart here); key stays for the on_action |
| 100-105 | Encourage x3 | rewrite: surplus reinvested or paid out; credit claimed by owners, unions, small business, landowners, clergy |
| 106, 107 | Recruitment Drive | rewrite; 107's tech options 1 and 2 could never show (one tech tested researched and not researched); now a chain of mod techs, divisional_organization, squad_specialist_weapons, assault_rifle, each a third of its cost |
| 108, 109 | State of Emergency | rewrite 108; 109 retitled earlier |

The rewritten events' `.f` lines are plain one-sentence narration (no invented quotations); 109's text is still vanilla's except the title. Interest-group names in `?=` saves are blank in a
country lacking the group (vanilla's gap).

## Icons

Only 11 decree icons exist (158 px medallions; one, Establish Missions, is retired), so 18 live decrees cannot all differ and
no art was made. Pairs sharing one: Recruitment/Defense Production, Manufacturing/Special Economic Zone, Relief/Reconstruction/Village Health Workers,
Infrastructure/Public Housing, Literacy/Science City, Land Settlement/Clean Air. Hearts and Minds takes the retired Missions icon.
Only 11 decree icons exist (158 px medallions; one, Establish Missions, is retired), so 19 live decrees cannot all differ and
no art was made. Pairs sharing one: Recruitment/Defense Production, Manufacturing/Special Economic Zone, Relief/Reconstruction,
Infrastructure/Public Housing, Literacy/Science City, Land Settlement/Clean Air/Carbon Capture, State of Emergency/Network Shutdown. Hearts and Minds takes the retired Missions icon.

## Open

- The state `devastation` trigger reads 0-1 (confirmed in game 4 Dec 2026 with a temporary probe: at the 1946 start no state has `devastation > 1`, some have `> 0.2`), while `add_devastation` and the GUI's points are 0-100.
- bg_logging is a child of bg_agriculture, so Farm Price Supports covers logging camps.

- Thresholds to tune in an observer run: devastation 0.1/0.02, turmoil, pollution 100/50 (carbon capture 200/100), free arable land 20/5,
  urban centre 5, university 3.
- The AI overspends authority (USSR -1,190 free authority with 50 decrees in 1955); authority only works as the cost
  once that is fixed.
- `state_export_advantage_mult` as a state modifier is unverified in the 1.15 trade system.
