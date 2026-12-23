# Area notes: quarrel with the neighbours (`cwp_nbr_`)

Events only, no journal entry. **Not run in game.** Files: `events/cwp_nbr_events.txt`,
`common/{scripted_triggers,scripted_effects,script_values,on_actions,static_modifiers}/cwp_nbr_*`,
`localization/english/cwp/nbr/`.

## Trigger
`on_yearly_pulse`: every eligible country (independent, below great power, at peace, no cooldown, no recent
`cwp_mig.4` expulsion) rolls 30%; those that pass and have a fitting neighbour enter a draw; one quarrel opens at
most per year. Neighbour: adjacent, independent, at peace, not allied or in the same bloc, population at most 1.25x
the host's, lower average standard of living, relations below cordial (20). The two halves of a divided nation never
quarrel this way (`cwp_is_divided_nation_pair`).
- **Community variant:** a primary culture of the neighbour, not of the host, is 8% and 20,000 in an incorporated host
  state that is not that culture's homeland (the `cwp_mig` thresholds), with a land law (pending or in force for under 3 years), exclusionary citizenship,
  10% unemployment or 20% turmoil.
- **Settler variant** (shared primary culture, flag `cwp_nbr_settlers`): the neighbour has 1.5x the people per free
  arable land, or unemployment where the host has none; the host has a land law or a state with 20+ free arable land.
  A neighbour with no free land at all counts as crowded if the host has 20+. The state picked has 20+ free land
  where one is open. No pops move.

States in a `cwp_mig` flow, listed for `cwp_mig.4` or freshly conquered are skipped. Expulsion in the community
variant calls `cwp_mig_flow_start` (kind 4, mode 4, rung 4, 10 months, about 40% leave), sets the host's
`cwp_mig_expel_cd` and the home's `cwp_mig_recv_cd` (mutes `cwp_mig.3`). A full flow cap means nobody moves.

## Events
`.1` host: expel, title, or register and tax. `.2` home after expulsion: resettle, demand compensation, embargo.
`.3` host: pay (the smaller of the two countries' `cwp_cost_m`, saved as `cwp_nbr_sum`) or refuse. Refusal with
relations then below hostile (-80) gives `.4` (shooting, football riot or consulate):
back down, rouse the nation (maneuvers +10, infamy generation -20% for 2 years, all plays), or ask a mediator (`.5`,
shared camp leader, else the most prestigious neutral neighbour). `.8` reports the end to the home country, `.9` to the host where
the host did not end it itself. A monthly sweep drops a quarrel whose sides are at war or gone, and the triggers of
`.2` to `.5` and `.8` refuse it too. `.6`, `.7` are hidden
follow-ups. No war is started by script.

## Frequency (estimate, not observed)
Hard ceiling 10 per decade (one a year, 15-year host cooldown). A static count of the 1946 history (borders from
`provinces.png`, pops, homelands, primary cultures, subjects, the divided nations; living standards, laws,
unemployment and free land ignored) finds **1 community pair** (Kurds in Konya, host Turkey) and 27 shared-culture
pairs with 17 hosts, 18 hosts in all. Twelve pairs with a large minority are native to that state and do not count,
so the community variant mostly waits for migration to create communities. If a quarter to half of the 18 pass the
other tests (4 to 9 hosts), a decade gives about 4 to 8 quarrels, fewer than one a year because each host drops out
for 15 years. More eligible hosts after decolonization raise it. Tune `cwp_nbr_roll_chance` in the values file.

## Check in game
- `event cwp_nbr.90 TAG` (community) and `event cwp_nbr.91 TAG` (settlers), then `tag TAG` to see the popups. `.90`
  only needs a neighbour whose culture is 1% of some state.
- All popups: names of countries, state and culture resolve; nothing overflows.
- Expel in `.1`: pops actually move over the next months; no `cwp_mig.3` for the home country; no error spam while
  the popup is open.
- `.3` compensation: the option tooltip shows a number (`SCOPE.GetValue`), the host pays it and the home country's
  budget shows the same as income.
- `.9` reaches the host after mediation, a dropped matter, resettlement or embargo.
- The community command (`.90`) skips the homeland test.
- Observer run: count quarrels per decade; error.log for `cwp_nbr`.

## Not built
The football match has no tie to any sports system; no tracked settler count per state; no AI diplomatic play after
an incident beyond what relations and the modifier do; no journal entry.
