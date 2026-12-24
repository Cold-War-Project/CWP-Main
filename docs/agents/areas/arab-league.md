# The Arab League (`cwp_arl`)

Built 24 December 2026 on the organization template ([intl-orgs.md](intl-orgs.md), `ORG = arl`). Untested in game.

## What it does

- **Active from the start** with the seven signatories of 1945: EGY, IRQ, EOT (Transjordan, a British protectorate at the start that keeps its seat), LEB, NEJ (Saudi Arabia), SYR, YEM. Tags are used for this one historical fact only.
- **Joining**: `cwp_arl_join_decision`, by right for an independent country with an Arab primary culture or a capital in an Arab homeland (Sudan). States of the Sahel (Mauritania) and the Somali coast need cordial relations with three members. Membership gives +3 prestige and +10% improve relations speed.
- **Resolutions**, its own mechanic: a boycott or support binds only the members that vote for it (Pact, Article 7). Two months, one question at a time, twelve months between proposals. A member that votes against loses 10 relations with each member that is bound, one that abstains or is silent loses 5. A member that is a subject cannot bind itself and loses nothing.

| Resolution | Ground | Effect |
|---|---|---|
| Boycott | a non-Arab country at war with a member, or a Jewish state that holds land in Palestine | target: -2% trade advantage per member bound, up to -20%. Bound members: -3% trade advantage, +3 legitimacy, -20 relations with it |
| Support | a member attacked by a non-member | for each supporter, up to ten: +2% army defense, -2% military goods cost. Supporters pay 2% of revenue while the war lasts |
| Suspension | a member that ended its part in a boycott still in force | two thirds. Loses its seat, 10% prestige and 10% trade advantage. Members that voted for it lose 30 relations with it |

- **Separate peace** (Egypt 1979): the "End our boycott" button, or joining the boycotted country's bloc, an alliance or a defensive pact. When the boycott ends, every separate peace is forgotten. AI: 1% a month if its bloc leader is a friend of the boycotted country, 10% with cordial relations.
- **Leaving** by choice bars a country from joining again for five years. A member bound by the boycott also makes a separate peace by leaving (`cwp_arl_withdraw`).
- **A question lapses** when its ground is gone (the war or the boycott has ended); players among the members are told (`cwp_arl.2`).
- **Headquarters**: Cairo at the start, +5 prestige for the host. It moves to the most prestigious independent member at peace when the host is suspended, leaves or is gone, and returns with a former host.
- **Return**: when the boycott ends, or after five years once at least half of the members have better than poor relations with the country.
- Not repeated here: the oil cartel (`cwp_mena_cartel`), Arab unity (`cwp_union`), Israel's wars (`cwp_isr`). The League reads `cwp_isr_is_jewish_state` and `cwp_pannat_arab_in_power`. No oil embargo: it belongs to the cartel.
- The vanilla embargo pact is not used: it costs the initiator 100 influence and lapses when relations rise above poor.

## State layout

Header of `common/scripted_effects/cwp_arl_effects.txt`. `cwp_arl_monthly` runs everything from `je_cwp_arl`; one boycott and one support resolution can be in force at once.

## Files

`cwp_arl*.txt` in `common/` journal_entries, decisions, scripted_buttons, scripted_effects, scripted_triggers, script_values, static_modifiers and customizable_localization; `events/cwp_intl_orgs/cwp_arl_events.txt`; `localization/english/cwp/diplomacy/cwp_arl_l_english.yml`.

## Endings

`arl_boycott`: `adopted`, `rejected`. `arl_support`: `adopted`, `rejected`. `arl_suspension`: `suspended`, `kept`, `readmitted`. Expected: a boycott of a Jewish state in most runs, a suspension in some.

## Launch checks

- January 1946: seven members, headquarters in Egypt, the seat modifier on Egypt.
- After Israel is founded: the boycott button names it, the AI proposes it, and its trade advantage falls with the number of members bound.
- As Egypt, bound: end the boycott, then the vote on suspension, the move of the headquarters, and the return.
- As Transjordan while a protectorate: the vote in favor is disabled, with the reason.
- Sudan, Libya, Morocco, Tunisia and Algeria join after independence; Mali and Niger rarely.
- No error lines from `is_homeland`, from `is_in_same_power_bloc` for countries without a bloc, or from `GetPlayer` in observer mode.
