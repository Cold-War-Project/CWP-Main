# Patronage deals (`cwp_deal`)

Corruption as a political choice. Status 24 December 2026: built, **not run in game**, lands only if Jack finds it fun. It replaces the corruption level on `claude/project-thread-aze355`; never merge both. Ready-made deals for 1946 were built and taken out again (42c92304c, reverted): a veto nobody chose is a tax.

Jack's test (24 December 2026): not a tax, not a button to press every few years, part of politics, rewards good play, does not wreck the AI.

## Rules

A deal lives on the interest group (variables in the header of `common/scripted_effects/cwp_deal_effects.txt`). No money is involved.

| Step | Rule |
|---|---|
| Buy | While a law is being enacted, from a group that opposes it, has 10% clout and is not the ruler's. One deal per law, two open at a time. X = its clout in points, at most 20. The law gets +X% enactment success. While the deal stands the group gets +5 approval and +10% political strength, and every group outside the government gets -2 approval per open deal. Cancelling the law does not end the deal |
| Veto | Every later law the group opposes gets -X% enactment success (at most -10% in total for the AI) |
| Exposure | While the group that signed governs (it is in government or has the ruler): a group outside it with 15% clout and approval of -5 or less publishes the deals after 6 months under Protected Speech, 12 under Right of Assembly, 18 under Censorship, 24 under Outlawed Dissent. In a month without the conditions the count falls by one. The bought group can do so too. Event `cwp_deal.1`: -15 legitimacy for 3 years, or the ruler resigns, or the partner leaves the government. All deals end |
| Trial | The signing group is out of government and does not have the ruler, the bought group is out of government, and a governing group without a deal has more clout. Event `cwp_deal.2`: convict the group (-20% political strength, -5 approval, 5 years) or only its leader. The government gets +10 legitimacy for 3 years |
| Leak | A country without deals publishes one in a rival, or where a lobby supports it. Same event there, relations -20, once in 10 years per target |
| Other endings | The group falls below 5% clout; a coup succeeds; rebels win a civil war |

## Files

`common/{script_values,scripted_triggers,scripted_effects,static_modifiers,on_actions,scripted_guis,alert_types}/cwp_deal_*`, `events/cwp_politics/cwp_deal_events.txt`, `localization/english/cwp/politics/cwp_deal_l_english.yml`, `gui/00_cwp_deals.gui`, `gfx/interface/icons/generic_icons/cwp_deal.dds` (drawn for the mod as vector art). The GUI file replaces three vanilla types (`ig_button`, `negotiate_interest_group_button`, `negotiate_interest_group_active_widget`): the first type loaded wins. Re-diff them after a game update, and join them by hand with any other branch that replaces the same types (war room skin).

## AI

Buys only a partner it governs with, below 25% enactment success and from 50 legitimacy, with no deal open, one chance of 25% per enactment. Holds a trial within a year or so of being able to, unless the group has more than 30% clout. When a deal comes out below 40 legitimacy, the AI has its ruler resign, or drops the partner where the ruler cannot resign, before it takes the legitimacy loss. Leaks: 15% a year, minor powers and up, against its own rivals.

## Paper test

A small simulation of 20 years of lawmaking (not the game, exposure rates assumed): never dealing passed 7.9 laws; buying at every chance 6.4 to 8.3, with the higher numbers bought with 3 to 8 legitimacy lost on average; buying only groups that oppose this law but not the rest of the program 7.7 to 8.4 with 0 to 2 lost. So a deal does not add laws in bulk. It moves success from later laws to the one wanted now, and the player who picks the partner well pays little. If play shows that judgment pays too little, lower the veto first (`cwp_deal_veto_points`).

## Test in game

1. Load: no new error.log lines, above all from `gui/00_cwp_deals.gui`, `AddScope( 'actor' )` and `GetInterestGroup` texts.
2. Start a law that a group with 10% clout opposes. Law screen, Negotiate: is the handshake beside the group, does its tooltip fit, does the enactment chance rise by the points shown? Does it drop out when the law passes or is cancelled?
3. Is the seal on the group's emblem wherever the emblem is a button, readable at small sizes (outliner, map markers), with the right tooltip? Does clicking the emblem elsewhere still open the group?
4. Start another law the group opposes: a line "Partners in Patronage Deals" with minus the same points.
5. Drop the group from government until its approval is -5: red alert, and `cwp_deal.1` after the months for the speech law. Try all three options.
6. Form a government without the signing group and the partner: green alert, click the seal, `cwp_deal.2`. Try both verdicts.
7. As a rival of a country with a deal, open its politics screen and click the seal.
8. Two observer runs to 1966, with and without the branch: laws passed, revolutions, coups. Drop it if laws passed fall or revolutions rise by more than 5%.
9. Fun test: play 1946 to 1966 buying at every chance, never, and by judgment. Drop it if judgment does not clearly win.

## Not built

Foreign powers that pay for a deal and keep the receipt, spies that find deals (task 22's espionage branch), links to coup plots.
