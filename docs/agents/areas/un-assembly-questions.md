# Questions before the UN General Assembly

Built 23 December 2026 in Jack's sprint (part of the UN work, un-security-council.md, intl-orgs.md). **Untested in game.** Nothing lands until Jack has seen it.

One question at a time (`je_cwp_un_question`, PROP `un_question`), tabled with a button on the UN entry. The vote takes four months: bloc leaders and permanent members in the first, the others after. Two thirds of those voting decide. Each country's vote has one main reason, shown on its flag (`cwp_unq_weigh`, `cwp_unq_reason`). An AI sponsor always votes for its own question, a country that survives an embargo or sanctions vote is left alone for four years, and after every vote the agenda is closed for four months. The buttons name the country a question would be about; the monthly pulse picks it (`cwp_unq_pick_candidates`). Players are told of every result: adopted, rejected or vetoed.

| Question | What has to be true first | If adopted |
|---|---|---|
| Independence for colonies | 12 former colonies in the UN, and colonies left to free | +0.1 weekly liberty desire in every tracked colony (half a tide tier), -5% prestige for countries that keep colonies. Permanent |
| Arms embargo | 12 former colonies in the UN, and a state under minority rule (`cwp_afr_is_minority_rule`) that is independent or a dominion with its own UN seat (South Africa in 1946) | Its military goods cost 15% more, -5% prestige, until minority rule ends |
| Mandatory sanctions | An embargo ignored for three years | -25% trade advantage, -10% prestige, until minority rule ends. A permanent member can veto |
| Cease-fire | A war between governments of a year or more, in which the UN has not named an aggressor | Both war leaders lose 0.5 war support a week. When the war ends: a five-year truce, and for a year members can join an emergency force (+5% prestige, +5% military wages, five years, up to eight; permanent members' AI and the two parties stay out) |
| Nuclear tests | Two countries test in the open air, no test ban, and 12 former colonies in the UN or a recent nuclear scare | The two largest arsenals can offer a test ban without thermonuclear weapons (`cwp_unq_tests_condemned`, read by `cwp_nw_tests_done`) |
| Non-Proliferation Treaty | The treaty is in force and a member could still sign | AI members 15 points likelier to sign when next asked (`cwp_unq_npt_commended`, read by `cwp_nw_npt_join_chance`) |

Nothing here fires on a date. The AI tables questions through buttons (former colonies and council republics for the first three) and votes in script.

**Files:** `common/scripted_effects/cwp_unq_effects.txt` (state layout, monthly pulse), `cwp_unq_triggers.txt`, `common/scripted_buttons/cwp_unq_buttons.txt`, `common/journal_entries/cwp_un_questions.txt`, `common/customizable_localization/cwp_unq_texts.txt`, `events/cwp_intl_orgs/cwp_unq_events.txt`, modifiers in `cwp_intl_org_modifiers.txt`, war support in `cwp_unsc_values.txt`.

**Why modifiers and not engine embargoes:** an engine embargo ends once relations are better than poor, so UN measures would not last. `je_cwp_afr_minority_rule` still counts the engine embargoes; the UN measures stack with it.

**Targets to tune (guesses):** independence declaration by 1965 in 85 to 98% of runs; mandatory sanctions by 1980 in 50 to 80% of runs with a minority-rule state. Adopted questions are counted as `un_question` endings (`info` rows).

**Check in a launch:** the entry's title and text change with the question; the monthly vote runs and closes in month four; colony and empire modifiers appear after the declaration and go when a colony leaves; the embargo goes when minority rule ends; the truce after a cease-fire; Winds of Change does not run too fast (liberty desire).
