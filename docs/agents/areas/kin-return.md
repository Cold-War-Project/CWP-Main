# Area notes: ethnic kin return home (`cwp_rf_kin_`)

Built 24 December 2026 (sprint 2, task 15 piece d2). **Untested in game.** War refugees (piece d1) are in `refugees-and-kin.md`; this piece does not need them.

Files: `cwp_rf_kin_*` in `common/decisions`, `scripted_effects`, `scripted_triggers`, `script_values`, `on_actions`, `static_modifiers`; `events/cwp_rf/cwp_rf_kin_events.txt` (debug only); `localization/english/cwp/migration/cwp_rf_kin_l_english.yml`.

## Rules

- **Offer.** Once a year a country of at least 2 million people, at peace, with open borders and not in default, looks for another country where at least 20,000 people of one of its primary cultures are a minority (not a primary culture there). That country must let people go, and either its average standard of living is at least 2 points lower, or it is not richer and its turmoil is 20% or its average acceptance of the minority under 20. A law such as segregation is no reason by itself: it counts through the acceptance it causes. Then the decision "Repatriate Our Kin Abroad" is open for 13 months. It can be taken once.
- **Policy.** While it holds: legitimacy +3 and 2% of revenue. The yearly check picks one source country at random. Every three months, in its state with the most kin, up to 3% of them leave (9% at 20% turmoil there or acceptance under 20), and no more than 0.6% of the home country's population. They go to the homeland state with the most open jobs, else the capital. Closed borders at home, a war or a default pause the flow and the cost.
- **End.** A second decision, or the yearly check finds nobody left. It does not reopen.
- States where war refugees leave or arrive (`cwp_rf_busy`, set by piece d1) are skipped, so nobody is moved twice. Without piece d1 the variable is only set by the debug event `.91`.
- Never a pair with ISR or PAL while `global_var:cwp_mig_exc_palestine` is not 1. ISR never gets the decision: aliyah is its own system (`israel.md`).
- States with a `cwp_mig` flow are skipped. Own loop because the flow is slow, open-ended and changes its source each quarter; a `cwp_mig` flow is fixed to one state and a number of months.
- Only opened borders matter: Soviet kin wait until the law allows emigration, as they did.

## Arithmetic

Per month, for reading; the script works with three times these rates every third month. One source state a month at 1%: with kin spread over about five states of the year's country, 0.2% of its kin a month, 2.4% a year; at 3%, 7% a year. The cap of 0.2% of the home population is 2.4% a year: for a country of 50 million 100,000 a month, for one of 2 million 4,000. Real: West Germany took 800,000 of about 4 million in 1950-75 (0.9% a year with closed borders in the way), 616,000 in 1976-87, and over 3 million in the 15 years after 1987 (roughly 5-7% a year). Source: bpb, *Historical and Current Development of Migration to and from Germany*. Not checked against a source: the Ingrian Finns, Pontic Greeks and Bulgarian Turks as further models.

Cost: the culture is read last, after living standard and borders, so only for sources no richer than the home country. A country keeps last year's source as its offer without a new search, and one that found nobody waits three years. The quarterly step searches nothing: it reads the stored country and culture. Of each group at least 50 people move or none, so that no tiny pops appear.

## What a launch must check

1. `event cwp_rf_kin.90 GRE` (and AOZ or the West German state, HUN, TUR): the debug log names the countries where kin live, and the decision opens.
2. The decision's tooltip, cost and modifier; the cost renews every three months and pauses when borders close.
3. After a year of the policy the kin in the first source state have fallen by some percent and the homeland state has them. `event cwp_rf_kin.91 TAG` marks TAG's states as busy with war refugees: for four months, so for one quarterly step, nobody moves from or to them.
4. `country_average_cultural_acceptance` on a 0-100 scale with a culture saved in a trigger.
5. Observer run: how many AIs take it, and whether countries that share cultures (Arab, Latin American, African neighbours) empty each other's border minorities. If so, raise the 20,000 floor or add a share of the state.
