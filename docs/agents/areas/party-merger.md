# Merger of the conservative parties (`cwp_rmg_`)

**Untested in game.** Any elected government with one state people, where the left has one strong party and the right is stronger but divided. Japan in 1955 is the model case; no tag or date decides anything. Needs the count files `cwp_dp_count_*` (camp triggers).

- Yearly chance = the clout of the left in points, between the limits in `cwp_rmg_values.txt`. At most eight AI countries. `cwp_rmg.1`: merge, or divide the districts. `cwp_rmg.2`: an angry group leaves or is bought off.
- No talks while a group that could join is a junior partner of a cabinet led by another party (`cwp_rmg_can_merge`): a whole party governs, so the merger would bring the opposition in.
- A merged group carries `cwp_rmg_joined`; the join weight (+300) in `common/parties/conservative_party.txt` keeps it in the party when the engine sorts groups again. A group that walked out has -100 for eight years.
- Clout conditions held for Japan in 7 of 14 saves of 1950 to 1962. Expect mergers in New Zealand, Finland, Austria and Norway too.
- Why it exists: in newer builds Japan never reached one-party dominance. The count followed one interest group and started again when the landowners overtook the farmers in the same cabinet. `cwp_dp_count_pass_lead` (in `cwp_dp_count_effects.txt`) repairs that for every country, without the merger.
- **Launch checks:** membership survives the next month; the government changes at once; the event text fits. Console: `cwp_rmg.90`, `.91`, `.92`.
