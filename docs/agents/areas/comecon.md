# Comecon (`cwp_cmea`)

Built 24 December 2026 on the organization template ([intl-orgs.md](intl-orgs.md), `ORG = cmea`). Untested in game.

## What it does

- **Founding**: `cwp_cmea_found_decision`. A council republic that leads a power bloc, from 1949, at peace, with three other council republics on its continent (independent or its subjects) and relations better than poor. All such states are invited; players can decline.
- **Joining**: `cwp_cmea_join_decision` for a council republic, independent or the leader's subject. A state on another continent can join only while a joint plan is in force (Mongolia 1962, Cuba 1972, Vietnam 1978). The AI of another bloc's leader stays out, as China did.
- **Members**: +10% trade advantage. No influence cost.
- **Joint plans**, its own mechanic: the leader proposes, each member takes part or stands aside (the charter's "interested party" rule). It goes ahead with two takers besides the leader. Three months to answer; silence is standing aside.

| Plan | Possible when | Member that takes part | Leader |
|---|---|---|---|
| `spec` | 5 members | +10% throughput in the industry in which its share of the members' total is largest (heavy, light, agriculture, extraction), -5% in heavy industry (light, if heavy is its own) | heavy industry +3% |
| `pipeline` | `long_distance_pipelines`, 20 levels of oil | oil refineries +20% | oil rigs +5% |
| `grid` | leader 20 levels of power, three members 5 each | power plants +10% | power plants +5% |

- **Price of taking part**: leverage resistance -10% and liberty desire -0.05 a week. The leader pays 5% influence per plan.
- **Standing aside**: +5 legitimacy for three years, -10 relations with the leader. The member can join the plan later.
- **Leaving a plan or the council**: -15 relations, and -3% throughput for two years for a member that was in a plan; the leader accepts or cuts deliveries (`cwp_cmea.5`).
- **AI**: `cwp_cmea_weigh` picks a visible reason. Own oil (10+ levels) or an agricultural part make standing aside likely, as in Romania in 1964, without a tag.
- **End**: the leader is no longer a council republic, or has fewer than two partners. Every member loses 15% trade advantage for two years. It can be founded again after ten years.

## State layout

Header of `common/scripted_effects/cwp_cmea_effects.txt`. `cwp_cmea_monthly` runs everything from `je_cwp_cmea`. The per-plan effects (`cwp_cmea_enter_spec` and so on) are written out, because no file in the repo shows a parameter inside an effect's name working.

## Files

`cwp_cmea*.txt` in `common/` journal_entries, decisions, scripted_buttons, scripted_effects, scripted_triggers, script_values, static_modifiers and customizable_localization; `events/cwp_intl_orgs/cwp_cmea_events.txt`; `localization/english/cwp/diplomacy/cwp_cmea_l_english.yml`.

`cwp_ebloc_comecon_decision` ("Coordinate Our Allies' Plans") covers the same ground. It is hidden while `cwp_cmea_founded` is set.

## Endings

`cmea`: `leader_changed`, `members_left`. `cmea_plan`: `all_joined`, `some_aside`, `dropped`. Expected: founded by 1955 in most runs, and at least one plan with a member standing aside in most runs.

## Launch checks

- As the USSR in 1949: the decision, its count of partners (sovietization must have run), members in the entry.
- Propose each plan; the terms name the right industry; the modifiers appear on takers only.
- The modifier names `building_group_bg_power_throughput_add` and `building_group_bg_extraction_throughput_add` load without an error line.
- As Romania: the event, both answers, leaving a plan, and the USSR's answer.
- Change the USSR's government law from council republic: the council dissolves within a month, and no plan modifier is left on a former member.
- Titles and buttons fit the panel; an observer game logs no `GetPlayer` errors.
