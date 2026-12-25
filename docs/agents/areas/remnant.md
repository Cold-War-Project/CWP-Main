# Continuity of Government: remnant countries

What happens to a country that nuclear weapons, a lost war or fallout has broken. **Run in game twice on 25 Dec 2026** ("Seen in game" below); the change to the takeover that came after it has not. Jack, 25 Dec 2026: "there should be an instance where, you know, nuclear war happens and the United States ends up as just Washington State, but they have claims on the entire continental United States", and of the design: "I like the remnant design. I like the competing governments, colonization, etc. All your decisions are good. Go build it on a branch." Two plans were drafted; the second won, with parts of the first. The land itself (uninhabitable, empty, settled again, the end of a country) is in [fallout.md](fallout.md).

Prefix `cwp_rem_`. No tag, date or state is named anywhere.

## How it runs

1. **Record.** At the start of a war (`on_diplo_play_war_start`; not revolutions, secessions or wars of independence) and before a nuclear strike or the loss of a state to fallout, `cwp_rem_record` lists the state regions where the country holds an incorporated state. Claims of 1946 and colonies never count. The record is dropped after a peace that does not open the entry, at the start of a war of secession, revolution or independence, and when a multinational state breaks up.
2. **Opening** (`cwp_rem_open`). After a strike that brings the dead of a year to 5% of the people (`cwp_rem.21`), whatever is left; after a peace or a state given up (`cwp_rem.20`), only if the country governs fewer than half of its recorded regions. At least four regions. Not for subjects, rival governments, countries in a civil war, or while the Chinese civil war runs.
3. **Judgment, every six months** (`cwp_rem_judge`), only for the country's own states. A state outside the capital with famine or devastation of 0.25 or more, and no decree that holds it, is in doubt (at most six, the worst first). If that is still so half a year later it is **out of reach**: `cwp_rem_no_authority` (no taxes, no construction), and 3% of its people leave each half year, mostly to our largest clean states. Emergency Relief always holds a state; State of Emergency and Reconstruction do where nobody starves. The three decrees can be issued in a state that is out of reach, and bring it back at the next judgment.
4. **Committees.** After a year out of reach, `cwp_rem.3`: make their leaders our officials (all such states return, legitimacy -10 for five years) or refuse.
5. **Rival government** (`cwp_rem_form_rival`). States out of reach for two years and their neighbors out of reach for one form a country (two states with 500,000 people, or 2 million in any number). At most two for each country and eight in a run. It is unrecognized, the old government claims its land, it claims every recorded region, and it takes a share of the warheads (`cwp_nw_mark_successor`). Other players get one toast (`cwp_rem_rival_formed`): `cwp_claims_quiet` on a claimant, for a day, silences the toast of each claim (`on_claim_added`).
6. **Which government?** Great and major powers and the neighbors get `cwp_rem.5`: recognize the new one, stand by the old one, or wait. After that the ordinary recognition rules run ([decolonization.md](decolonization.md), "Recognition"). When the world recognizes the rival (`cwp_recognition_grant`, from its own entry) without the old government's consent, both keep their claims. From then on the old government's monthly work compares the two (`cwp_rem_watch_rivals`; not on the day itself, because `total_population` is not counted again within an effect): a recognized rival with more people, at once or years later, takes the UN seat and the veto, and the old one becomes the unrecognized state two days later (`cwp_rem.24`), which can win recognition back the same way. The game does not let an unrecognized country lead a power bloc: a bloc it leads is dissolved first, by script, and its members are free. NATO as an organization stays.
7. **Ways back.** Negotiate a Return (button, cordial relations): the rival comes home (its applications to the UN, IMF, NATO and the Warsaw Pact are withdrawn first, `cwp_rem_withdraw_applications`), asks for self-government (authority -75 for ten years) or refuses. War over claims. Settling empty land.

**Remnant** (`cwp_rem_remnant`): from the moment it governs fewer than half, it claims every recorded region it doesn't own and chooses (`cwp_rem.1`) between regional commissioners (authority +150, legitimacy -5 more each year up to -30, elections put off) and the constitution (legitimacy +10, fading over five years).

**Endings:** Government restored (nine tenths governed for a year at peace, nothing in doubt, no rival), lost regions given up (the button, whenever less than nine tenths are left: claims dropped, legitimacy +15 for ten years), another government recognized, hidden void (a subject). A country that reaches none of them is still a remnant in 2046.

## Cost

Without the entry: one pass over the states of each participant when a war starts. With it: once a month a pass over the recorded regions, once in six months over the country's own states. Nothing on a pulse for other countries.

## Shared files touched

`00_code_on_actions.txt` (`on_claim_added`), `cwp_nw_actions.txt` and `cwp_coup_actions.txt` (not aimed at empty land), `cwp_nw_use_effects.txt`, `cwp_rad_effects.txt`, `cwp_recognition_effects.txt` (`cwp_recognition_grant`), `00_decree.txt`, `cwp_decrees.txt`, `cwp_ai_decree_values.txt`, `00_dynamic_country_names.txt`, `outcome-targets.tsv`.

## Known gaps

A country struck during its own civil war gets the entry only if a later peace finds it under half. A country that joins a war after it began is not recorded for that war.

## Seen in game (25 Dec 2026, trial build with f05824b50)

No crash and no error lines. The USA kept 43 of 49 regions; a Missouri Provisional Government appeared with its own name, flag, ruler, buildings and battalions, and came home by Negotiate a Return after about ten days. Fallout on Washington moved the capital to Philadelphia. A state cut off by the split (Illinois) had no market access: that is the split at work, and stays.

Fixed after it: the UN seat did not move to a recognized rival; the rival's ballot stayed open after its return; about 44 claim toasts for one rival; "11 months" on two modifiers; the menu of empty land offered diplomacy.

Second run (69ca900f9, 25 Dec): the UN seat and the veto moved to the larger rival, ballots close, no flood of claim messages, a one-region country ends with the game over screen, a war of secession drops the record. **One crash, not explained:** a few seconds after the takeover of 1 June 1946. That day the USA became unrecognized and the engine dissolved its bloc in the same step (13 countries left it on that date). A reload from the autosave of that day ran on, but it starts after the takeover, so it does not clear it. The bloc now ends by script, two days before the change of country type.

## Check in game

Console events for the trial build are in the project files (`cwp_rem_trial_test_events.txt`).

1. The entry opens, the status line fits, the map shows held, in doubt, out of reach, empty, rival and foreign regions, and each tooltip names the region.
2. A decree on a state in doubt holds it; one on a state out of reach brings it back within half a year. How many decrees can the authority of a struck USA pay for?
3. One toast about the rival, not one for each claim. What did it copy from the old country (laws, technologies, variables)?
4. `Negotiate a Return`: the land comes back incorporated.
5. The rival is recognized: UN seat and veto move with the next month (trial event .7); a bloc we lead ends that day, we become unrecognized two days later, and nothing crashes; the old government opens the recognition entry.
6. `call_election` puts elections off; if it doesn't, the texts must drop that.
7. `on_capitulation` and the peace on_action come before or after the land changes hands? The check runs five days later, so both should work.
8. Wars of 1946 to 1991 without nuclear weapons: does the entry open anywhere it shouldn't?
9. Devastation after an exchange: how many states stay above 0.25, and for how long?

## Not built

Grain treaties, a winter by latitude, the postwar settlement, playing on as a rival government.
