# Organization of African Unity (`cwp_oau`)

Built 24 December 2026 on the organization template ([intl-orgs.md](intl-orgs.md)), ORG `oau`. **Untested in game.** No votes: the template's threshold and proposals are not used.

## What it does

| Part | Rule |
|---|---|
| Conference (`je_cwp_oau_founding`) | `cwp_oau_call_conference_decision`: 8 independent African states not under minority rule (Accra 1958 had eight). Each state backs a union government (Casablanca group) or cooperation (Monrovia group). An AI state follows the spokesman it has cordial relations with; with both or neither, its own politics (`cwp_oau_leans_union`). So a player who is spokesman wins states through relations. |
| Founding | Any participant hosts the summit when 15 states take part, one program has two thirds (after five years a majority), and the two spokesmen are not at war or on poor terms (the reconciliation of Addis Ababa, 1963). Union charter: +10% trade advantage, +5% army defense, -5% authority for each member. |
| Membership | +3 prestige, +5% influence. Join by decision, leave by button. Lost by subjects and under minority rule. |
| Borders (Cairo, AHG/Res. 16(I), 1964) | A button, once a year has passed and under a quarter of members claim land from another. Then a member that starts a war for land against another is condemned for five years (-15% prestige, -10% influence, -20 relations with every member), and a member that fights a secession gets +5 legitimacy and 10% cheaper military goods while it lasts. |
| Liberation Committee | Members switch a contribution on and off (2% of weekly revenue, reset yearly). Per contributor, at most ten: +0.01 weekly liberty desire in African colonies tracked by the Winds of Change; -0.5 legitimacy and +2% radicals from movements in African minority-rule states. When a country is freed, contributors get +5% prestige for two years and +10 relations with it. |
| African Union | From 20 years, no colony or minority rule left, and a third of members with elected governments: a button turns the same entry into the African Union. +1 coup resistance; a member whose government comes to power by a coup is suspended (up to five years), and a country with a coup in the last two years cannot join. |

Stacking: at most +0.1 liberty desire from the committee, beside +0.1 from the UN declaration (`cwp_unq_colony_modifier`) and +0.2 to +0.8 from the tide.

Not built: the AI recognizing breakaways less, Morocco's withdrawal over Western Sahara, the AU sending troops. Wars to unify (`dp_unify_*`) are not condemned.

## Triggers other content may read (stable, `cwp_oau_triggers.txt`)

No scope: `cwp_oau_conference_is_open`, `cwp_oau_is_founded`, `cwp_oau_is_union_government`, `cwp_oau_borders_in_force`, `cwp_oau_is_african_union`.
Country: `cwp_oau_is_member`, `cwp_oau_is_host`, `cwp_oau_is_condemned`, `cwp_oau_is_suspended`, `cwp_oau_is_contributor`, `cwp_oau_is_liberation_target`, `cwp_oau_faces_secession`, `cwp_oau_breaks_borders`; during the conference `cwp_oau_supports_union`, `cwp_oau_supports_cooperation`.
Do not write `cwp_oau_*` variables from other files. Full state layout: header of `common/scripted_effects/cwp_oau_effects.txt`.

## Files

`cwp_oau*.txt` in journal_entries, decisions, scripted_buttons, scripted_effects, scripted_triggers, script_values, static_modifiers and customizable_localization; `events/cwp_intl_orgs/cwp_oau_events.txt` (`.1` conference, `.2` founded, `.3` condemned, `.4` African Union, `.5` suspended; players only); `localization/english/cwp/diplomacy/cwp_oau_l_english.yml`.

## Targets (guesses, to tune)

Founded by 1970 in 75 to 95% of runs, with a union charter in 5 to 15% of those; borders pledge within ten years of the founding in 80 to 95%; African Union by 2010 in 40 to 70%. Endings: `oau_founding`, `oau_borders`, `oau_liberation`, `oau_reform`. If fewer than 15 states are ever independent (French West and Equatorial Africa stay whole), the founding threshold is the lever.

## Check in a launch

- The conference opens and involves every eligible state; sides follow relations; both spokesmen are named.
- The summit button's conditions tick; the conference entry closes and the organization opens the same month.
- Union charter and African Union modifiers appear on members only.
- Contribution cost renews after 12 months; the colony modifier follows the number of contributors and goes at independence.
- A war for a state between two members condemns the attacker once; a secession brings the support modifier and its end removes it.
- `prev` in the secession trigger, `GetPlayer` custom texts in observer mode, entry text height, no new error lines.
