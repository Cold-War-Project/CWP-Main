# Area notes: quarrel with the neighbours (`cwp_nbr_`)

An opening exchange in events, then a journal entry on both sides. **Not run in game.** Files: `events/cwp_nbr_events.txt`,
`common/journal_entries/cwp_nbr_quarrel.txt`, `common/scripted_buttons/cwp_nbr_buttons.txt`,
`common/customizable_localization/cwp_nbr_custom_loc.txt`,
`common/{scripted_triggers,scripted_effects,script_values,on_actions,static_modifiers}/cwp_nbr_*`,
`localization/english/cwp/nbr/`. Quarrels are about people and traffic across a border; claims to land belong to the
disputed-territory template (`cwp_tmpl_dt_`).

## Trigger
`on_yearly_pulse`: every eligible country (independent, below great power, at peace, no quarrel or settlement running, no
cooldown, no recent `cwp_mig.4` expulsion) rolls 30% (`cwp_nbr_roll_chance`); those that pass and have a fitting neighbour
enter a draw, and in 65% of years (`cwp_nbr_year_chance`) one of them opens a quarrel. Neighbour, for every kind:
adjacent, independent, at peace, not allied or in the same bloc, relations below cordial (20), or below -50 if the two
once kept a settlement. The two halves of a divided nation never quarrel this way (`cwp_is_divided_nation_pair`).
One reason is drawn among those that fit the pair (weights 3 people, 3 exiles, 2 smuggling):
- **People, community variant** (kind 1): a primary culture of the neighbour, not of the host, is 8% and 20,000 in an
  incorporated host state that is not that culture's homeland (the `cwp_mig` thresholds), with a land law (pending or in
  force for under 3 years), exclusionary citizenship, 10% unemployment or 20% turmoil.
- **People, settler variant** (kind 2; shared primary culture, flag `cwp_nbr_settlers`): the neighbour has 1.5x the people
  per free arable land, or unemployment where the host has none; the host has a land law or a state with 20+ free arable
  land. A neighbour with no free land at all counts as crowded if the host has 20+. The state picked has 20+ free land
  where one is open. No pops move. Both people variants need a neighbour with at most 1.25x the host's population and a
  lower average standard of living.
- **Exiles** (kind 3): an agitator whose `home_country` is the neighbour lives in the host; or the regimes are opposed
  (communist against not, or opposite camps) and the neighbour has a movement with 10% support and 50% activism.
- **Smuggling** (kind 4): different markets, and one of seven consumer goods is 20% or more above its base price at the
  neighbour's and at or below it at the host's. Tariffs are not read.

Exiles and smuggling also need a complaining country below great power that has not complained for 5 years. Water is not a
kind: river traits sit on too few states to say which neighbours share a river.

States in a `cwp_mig` flow, listed for `cwp_mig.4` or freshly conquered are skipped. Expulsion in the community
variant calls `cwp_mig_flow_start` (kind 4, mode 4, rung 4, 10 months, about 40% leave), sets the host's
`cwp_mig_expel_cd` and the home's `cwp_mig_recv_cd` (mutes `cwp_mig.3`). A full flow cap means nobody moves.

## Opening exchange
**Exiles.** `.40` host: send them away (quarrel over; intelligentsia -2 for 3 years, relations +20), grant asylum, or fund
them (`cwp_cost_s` 2 years, 3 infamy; the neighbour's movements +10% activism). The last two open the journal entry.
**Smuggling.** `.50` neighbour: demand action (step 1), seal the frontier (step 2, petty bourgeoisie +2 for 2 years), or
tolerate it (trade advantage -5%, petty bourgeoisie -1, rural folk +1 for 3 years; no quarrel).
**People.** `.1` host: expel, title, or register and tax. `.2` home after expulsion: resettle (`.9` tells the host), demand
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

Buttons: offer terms (once per step), propose arbitration (once per quarrel), close the frontier (step 2 now), move
troops (step 3 now, `cwp_cost_s` for a year, the dead are on the other side), let the matter drop (-5 legitimacy 2
years; the other side +5 legitimacy and prestige 3 years). Pressure works on a weaker opponent: with half our army or
less, its AI is six times as likely to give way at step 3.

`cwp_nbr_finish` ends both entries through `cwp_nbr_end` and records one ending per pair (key `nbr_quarrel`). No war is
started by script; a war between the two, however it starts, ends the entry.

## The settlement (`cwp_nbr_settlement_effects.txt`)
**Talks.** `.20` offers terms 1 (guarantees: host pays compensation, acceptance of the community +10 in the state), 2
(crossings and work permits, shared) or 3 (population agreement: the home country pays for resettlement, the community
leaves through `cwp_mig`). `.21` the other side signs, offers terms 2 instead, or refuses. An AI answers by
`cwp_nbr_accept_1` to `_3` (accepts at 0 or more), and the terms event shows that number: army ratio +25/+10/-10/-25,
relations +10 (0 or more), -15 (below -50), -25 (below -80), step 2 +10, step 3 +20, debt +10, open crossings by the
other side +10, own nation roused -10; terms in its favor +30, against it -35, shared -5.

For exiles the terms are: 1 the exiles leave, 2 mutual non-interference, 3 an amnesty and they go home. For smuggling: 1
customs patrols paid by the host, 2 a border trade agreement with a real treaty (trade privilege both ways, 10 years
binding, only if `can_create_treaty` allows it), 3 duty-free frontier trade.

**Arbitration.** `cwp_nbr_pick_arbiter`: shared camp leader, else the most prestigious neutral neighbour, else the most
prestigious country on terms of 0 or better with both; never one below -20 with either side. `.22` the other side
consents or refuses (-5 prestige 2 years). `.5` the arbitrator: compromise (+5 prestige 3 years, both relations +10), an
award to one side (that side +20 and an obligation, the other -20), or decline. `.24` the loser accepts, or rejects the
award (-10 prestige, -5% influence 5 years, 5 infamy; the winner gets +10 maneuvers and -20% infamy 3 years).

**10 years.** Modifiers `cwp_nbr_p<term>_*` (people), `_x` (exiles), `_g` (smuggling) on both sides; any embargo between them ends; relations rise 3 a month while
below 20; no new quarrel for either country. After 4 years `.30` tests the side that gave more: hold (-3 legitimacy 2
years) or tear it up. Breaking it (that choice, an attack, an embargo, a new kind-4 `cwp_mig` expulsion toward the
partner, or leaving the trade treaty): -5 legitimacy and -10 prestige 5 years, 5 infamy, relations -40; the partner (`.32`) reopens the quarrel at
step 2 or shames the breaker (+5 more infamy). Kept to the end: `.31`, a trade or legitimacy reward for 5 years, and the
pair (`cwp_nbr_kept_with`) quarrels again only below -50 relations.

**For other features.** Read `has_variable = cwp_nbr_pact` (its value is the partner) or `has_variable = cwp_nbr_stage`
(a quarrel runs, `cwp_nbr_other` is the other side). Call `cwp_nbr_pact_break_by_me = yes` on a country whose act breaks
its settlement. To open a quarrel of your own: save `scope:cwp_nbr_h` (accused) and `scope:cwp_nbr_n` (complaining), set
`cwp_nbr_kind` on both and call `cwp_nbr_je_open = { STAGE = 1 }`; both must pass `cwp_nbr_home_basic`-style checks.

## Frequency (estimate, not observed)
With 65% of years open the ceiling is 6.5 quarrels a decade on average, all kinds together (15-year host cooldown). Two
more kinds make it likely that a year finds a willing pair, so expect 4 to 6. No count of the 1946 start was made for
exiles or smuggling, because market prices only exist in a running game.

For the two people variants alone, before the 65%, a static count of the 1946 history (borders from
`provinces.png`, pops, homelands, primary cultures, subjects, the divided nations; living standards, laws,
unemployment and free land ignored) finds **1 community pair** (Kurds in Konya, host Turkey) and 27 shared-culture
pairs with 17 hosts, 18 hosts in all. Twelve pairs with a large minority are native to that state and do not count,
so the community variant mostly waits for migration to create communities. If a quarter to half of the 18 pass the
other tests (4 to 9 hosts), a decade gives about 4 to 8 quarrels, fewer than one a year because each host drops out
for 15 years. More eligible hosts after decolonization raise it. Tune
`cwp_nbr_year_chance` first, then `cwp_nbr_roll_chance` (values file).

## Check in game
- `event cwp_nbr.90 TAG` (community) and `event cwp_nbr.91 TAG` (settlers), then `tag TAG` to see the popups. `.90`
  only needs a neighbour whose culture is 1% of some state.
- `event cwp_nbr.92 TAG` opens the journal entry at once with any neighbour; `event cwp_nbr.93 TAG` moves it one step.
  Title, status line and the names in the outcome boxes resolve on both sides; one step modifier at a time; all gone
  after the end, and the other side's entry closes too.
- Offer Terms: the three options list the modifiers of both countries and a number for the other side's answer; the AI
  does what the number says. `event cwp_nbr.94 TAG` settles at once on shared terms, `event cwp_nbr.95 TAG` fires the
  midterm test. The 10-year timer shows on the modifier; an embargo on the partner breaks it at the next month.
- The arbitrator's four options, the obligation after an accepted award, `add_acceptance` in the state.
- All popups: names of countries, state and culture resolve; nothing overflows.
- Expel in `.1`: pops actually move over the next months; no `cwp_mig.3` for the home country; no error spam while
  the popup is open.
- `.3` compensation: the option tooltip shows a number (`SCOPE.GetValue`), the host pays it and the home country's
  budget shows the same as income.
- `.9` reaches the host after resettlement.
- The community command (`.90`) skips the homeland test.
- `event cwp_nbr.96 TAG` (exiles, TAG is the host) and `event cwp_nbr.97 TAG` (smuggling, tag to the neighbour for
  `.50`): the named exile's name, the good's name. Terms 1 and 3 over exiles: the agitator is gone, or is in the
  neighbour's list. Terms 2 over smuggling: a Border Trade Agreement in the treaty list of both.
- Observer run: count quarrels per decade; error.log for `cwp_nbr`.

## Not built
The football match has no tie to any sports system; no tracked settler count per state; no AI diplomatic play after
an incident beyond what relations and the modifier do.
