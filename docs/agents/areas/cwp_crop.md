# Area notes: The Illicit Crop (`je_cwp_crop_state`, `cwp_crop_`)

A country too weak to police or connect its hills finds an illicit crop there. The subject is the weak state, not the trade: people are named by role, no trafficker, brand, route or method appears, and no option pays the treasury. Untested in game.

**Pattern:** pressure with a cost, plus competing checklists; no bar. **Twist:** burning the crop ruins the poorest citizens, leaving it lets somebody else collect the taxes, and driving it out hands it to the next weak country (the balloon effect).

## Files

`cwp_crop*.txt` in `common/{journal_entries,scripted_buttons,scripted_effects,scripted_triggers,static_modifiers,on_actions}`, `events/cwp_latam/cwp_crop_events.txt`, `localization/english/cwp/latam/cwp_crop_l_english.yml`.

## Flow

- **Opens** (yearly, 8%, or 4% for ten years after a buyer chose the health option; at most 5 AI entries): `cwp_crop_can_open`. A free site state, no command economy, 20% peasants, a weak state (no police institution or level 2 at most, or legitimacy under 35, or 15% turmoil in a site state), and a buyer (`cwp_crop_is_buyer`: a great power with jetliners, the vote and living standard 18) or, in Asia, a civil war. Never a date or a tag. Sites are state regions (`cwp_crop_site_*`).
- **Years.** The monthly pulse judges every 12th month. Weak: 15% turmoil in the state, police at level 1 or none, or police at level 2 with no policy in force. Strong: police at level 3 and turmoil under 15%. Between them (police 2 under a policy) the year changes nothing: most countries start at level 2, so a policy holds the line, and only better police win. Three weak years raise the stage. A strong year takes a weak one off; the second strong year at zero lowers the stage.
- **Stages.** `cwp_crop_apply_stage` is the only place that puts a stage modifier on, and it strips the others first. Licensing replaces the state modifier only; the country's legitimacy loss stays with the stage.
- **Policies** are standing stances `cwp_stance_crop_{eradicate,substitute,license}`, one at a time. Ending one resets `cwp_crop_policy_years`.
- **AI** never presses the buttons (`ai_chance` 0). `cwp_crop_ai_choose` draws a policy when the stage rises, when a buyer sends money and when the crop arrives from next door.
- **Balloon.** `cwp_crop_displace` looks in the same highlands, then the same continent, then anywhere, and opens the entry there with `.4`, ignoring the chance and the AI cap. The draw is held in a variable, since a scope saved by an earlier move can still be alive in the chain.
- **State variable.** `cwp_crop_state` survives the cleanup, because the finished entry's text reads it. Ask `cwp_crop_opened` whether an entry is open.
- **AI patience.** An AI that pays for other crops without market, railway and farms draws a new policy every five years.
- **Healing.** `cwp_crop_heal` (yearly) clears flags and state modifiers when a civil war dropped the entry without an ending.

## Tuning levers

Opening chance; the 15% turmoil and police level lines (weak years); weights in `cwp_crop_ai_choose` and `.1`; five strong years; five years at stage 3 for `captured`. First guesses, to set from observer runs: `displaced` 22-32, `endemic` 20-32, `substituted` 18-28, `captured` 12-20, `licensed` 3-9, `void` 0-6.

## Sources for dated facts in the text

Coca before the Incas and under the Spanish crown (Wikipedia, "Coca"); the Indochina opium monopoly to 1945 (Wikipedia, "Opium Regie"); limits in the Shan hills never fully carried out, no other cash crop (Journal of Southeast Asian Studies, abstract on the Federated Shan States, 1937-48); Mexican sierra poppies from the 1920s (Wilson Center report on the Mexican opium crisis); the Afghan ban announced in 1944, from March 1945 (FRUS 1944, vol. II, doc. 913).
