# Area notes: quarrel with the neighbours (`cwp_nbr_`)

An opening exchange in events, then a journal entry on both sides. **Not run in game.** Files: `events/cwp_nbr_events.txt`,
`common/journal_entries/cwp_nbr_quarrel.txt`, `common/scripted_buttons/cwp_nbr_buttons.txt`,
`common/customizable_localization/cwp_nbr_custom_loc.txt`,
`common/{scripted_triggers,scripted_effects,script_values,on_actions,static_modifiers}/cwp_nbr_*`,
`localization/english/cwp/nbr/`. Quarrels are about people and traffic across a border; claims to land belong to the
disputed-territory template (`cwp_tmpl_dt_`).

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

## Opening exchange
`.1` host: expel, title, or register and tax. `.2` home after expulsion: resettle (`.9` tells the host), demand
compensation, embargo. `.3` host: pay (the smaller of the two countries' `cwp_cost_m`, saved as `cwp_nbr_sum`; `.8`
tells the home country) or refuse. A refusal opens the journal entry at step 1, an embargo at step 2. A monthly sweep
drops an exchange whose sides are at war or gone.

## The journal entry (`je_cwp_nbr_quarrel`, one on each side)
No bar. Both sides carry the same step (`cwp_nbr_stage`) and clock (`cwp_nbr_left`, kept by the host's monthly tick):
1. **Dispute** (12 months): trade advantage -5%.
2. **Closed frontier** (12 months): trade advantage -15%, influence -5%. `.10` lets each government that did not order it
   open the crossings to local people instead (-5% trade, -5 legitimacy, relations +10).
3. **Armed incidents** (12 months): trade advantage -20%, influence -10%, turmoil effects +10%. `.4` (shooting, football
   riot or consulate) goes to the side with the dead: rouse the nation (maneuvers +10, infamy generation -20% for 2
   years), ask a mediator, protest, or let it drop.

Then relations are cut: trade advantage -10% and influence -5% for 5 years on both sides. The clock stops while an
answer is awaited (`cwp_nbr_pending`, at most 4 months).

Buttons, each once: ask a third country (`cwp_nbr_pick_arbiter`: shared camp leader, else the most prestigious neutral
neighbour, else the most prestigious country on neutral terms with both; never one below -20 with either side), close
the frontier (step 2 now), move troops (step 3 now, `cwp_cost_s` for a year, the dead are on the other side), let the
matter drop (-5 legitimacy 2 years; the other side +5 legitimacy and prestige 3 years). Pressure works on a weaker
opponent: with half our army or less, its AI is six times as likely to give way at step 3.

`cwp_nbr_finish` ends both entries through `cwp_nbr_end` and records one ending per pair (key `nbr_quarrel`). No war is
started by script; a war between the two, however it starts, ends the entry.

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
- `event cwp_nbr.92 TAG` opens the journal entry at once with any neighbour; `event cwp_nbr.93 TAG` moves it one step.
  Title, status line and the names in the outcome boxes resolve on both sides; one step modifier at a time; all gone
  after the end, and the other side's entry closes too.
- All popups: names of countries, state and culture resolve; nothing overflows.
- Expel in `.1`: pops actually move over the next months; no `cwp_mig.3` for the home country; no error spam while
  the popup is open.
- `.3` compensation: the option tooltip shows a number (`SCOPE.GetValue`), the host pays it and the home country's
  budget shows the same as income.
- `.9` reaches the host after resettlement.
- The community command (`.90`) skips the homeland test.
- Observer run: count quarrels per decade; error.log for `cwp_nbr`.

## Not built
The football match has no tie to any sports system; no tracked settler count per state; no AI diplomatic play after
an incident beyond what relations and the modifier do.
