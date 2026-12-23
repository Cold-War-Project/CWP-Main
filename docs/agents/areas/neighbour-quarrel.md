# Area notes: quarrel with the neighbours (`cwp_nbr_`)

Events only, no journal entry. **Not run in game.** Files: `events/cwp_nbr_events.txt`,
`common/{scripted_triggers,scripted_effects,script_values,on_actions,static_modifiers}/cwp_nbr_*`,
`localization/english/cwp/nbr/`.

## Trigger
`on_yearly_pulse`: every eligible country (independent, below great power, at peace, no cooldown, no recent
`cwp_mig.4` expulsion) rolls 30%; those that pass and have a fitting neighbour enter a draw; one quarrel opens at
most per year. Neighbour: adjacent, independent, at peace, not allied or in the same bloc, population at most 1.25x
the host's, lower average standard of living, relations below cordial (20).
- **Community variant:** a primary culture of the neighbour, not of the host, is 8% and 20,000 in an incorporated host
  state (the `cwp_mig` thresholds), with a land law (pending or in force for under 3 years), exclusionary citizenship,
  10% unemployment or 20% turmoil.
- **Settler variant** (shared primary culture, flag `cwp_nbr_settlers`): the neighbour has 1.5x the people per free
  arable land, or unemployment where the host has none; the host has a land law or a state with 20+ free arable land.
  No pops move.

States in a `cwp_mig` flow, listed for `cwp_mig.4` or freshly conquered are skipped. Expulsion in the community
variant calls `cwp_mig_flow_start` (kind 4, mode 4, rung 4, 10 months, about 40% leave), sets the host's
`cwp_mig_expel_cd` and the home's `cwp_mig_recv_cd` (mutes `cwp_mig.3`). A full flow cap means nobody moves.

## Events
`.1` host: expel, title, or register and tax. `.2` home after expulsion: resettle, demand compensation, embargo.
`.3` host: pay or refuse. Refusal with relations below cold (-50) gives `.4` (shooting, football riot or consulate):
back down, rouse the nation (maneuvers +10, infamy generation -20% for 2 years, all plays), or ask a mediator (`.5`,
shared camp leader, else the most prestigious neutral neighbour). `.8` reports the end. `.6`, `.7` are hidden
follow-ups. No war is started by script.

## Frequency (estimate, not observed)
Hard ceiling 10 per decade (one a year, 15-year host cooldown). A static count of the 1946 history (borders from
`provinces.png`, pops, primary cultures, subjects; living standards, laws, unemployment ignored) finds 8 hosts with a
minority community from a neighbour and 17 with a shared-culture neighbour. If about a third to half pass the other
tests, 4 to 10 hosts are eligible a year, so P(a quarrel that year) = 1 - 0.7^k is 75 to 97%: about 7 to 9 per
decade early, more eligible hosts after decolonization. Tune `cwp_nbr_roll_chance` in the values file.

## Check in game
- `event cwp_nbr.90 TAG` (community) and `event cwp_nbr.91 TAG` (settlers), then `tag TAG` to see the popups. `.90`
  only needs a neighbour whose culture is 1% of some state.
- All popups: names of countries, state and culture resolve; nothing overflows.
- Expel in `.1`: pops actually move over the next months; no `cwp_mig.3` for the home country; no error spam while
  the popup is open.
- `.3` compensation: the home country's budget shows income (negative `country_expenses_add`).
- Observer run: count quarrels per decade; error.log for `cwp_nbr`.

## Not built
The football match has no tie to any sports system; no tracked settler count per state; no AI diplomatic play after
an incident beyond what relations and the modifier do; no journal entry.
