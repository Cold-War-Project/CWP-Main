# International broadcasting

Built 2026-12-23 for the next patch; **not launched yet**. Nothing here lands until Jack has seen it.

`cwp_cw_broadcasting` (`common/diplomatic_actions/cwp_broadcasting_actions.txt`): a public, hostile pact for a major power or higher toward a country of the opposite camp with Outlawed Dissent or Censorship. 50 influence, relations -1 a month. `cwp_broadcast_reach` renews the effect monthly on the audience: +15% radicals from movements if at least 10% of the people are radicals, -5% if fewer are, nothing while the sender's average standard of living is lower. The audience answers once (`cwp_broadcast.1`): jam it for -5% authority and half the unrest, or let it through. The AI uses it as camp leader only, at most three pacts, toward countries with 10% radicals or more.

The lens icon `gfx/interface/icons/lens_toolbar_icons/cwp_cw_broadcasting.dds` is a **placeholder**, a copy of the technical assistance icon.

## Test in game

| # | Question | If it fails |
|---|---|---|
| T17 | Broadcasting: does the action appear in the diplomacy menu with its texts, does the modifier appear on the audience and fade after the pact, and how often does the AI use it? | Tune the AI block |
