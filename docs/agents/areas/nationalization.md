# Nationalization disputes (worldwide)

One mechanism for every country: foreigners own a large part of the economy, or most of one commanding sector, and somebody with power wants it in national hands. It replaced `je_cwp_latam_nationalization` and its decision. Conditions only: no tags, no dates (Mexico 1938 appears as text for Latin American hosts).

Files: `cwp_nat_*` in `common/{scripted_triggers,script_values,scripted_effects,on_actions,customizable_localization,decisions,scripted_buttons,static_modifiers,messages}`, `common/journal_entries/cwp_nationalization.txt`, `events/cwp_nationalization/cwp_nat_events.txt`, `localization/english/cwp/economy/cwp_nat_l_english.yml`.

## How a dispute starts

Once a year (`cwp_nat_yearly`), for a sovereign country without Corporate Deregulation: foreigners own 10% or more of the economy (`cwp_foreign_owned_share`), and the unions or the rural folk are in government, or the ruler's ideology wants it, or a movement with 10% support does. Then:

- **Economic gate:** 25% of the economy, or 10% and at least half of three or more levels in one commanding sector (oil and gas, mines, plantations, railways/ports/airports/canals, power, telephones).
- **The investor** is the country that owns most, with at least 3% of the economy.
- **Grievance** (`cwp_nat_grievance`) of 5 or more. It counts the share, the sector, who governs, movements, a nationalization elsewhere in the last ten years, poor concession terms and newly let deposits. A richer host, an alliance with the investor and laissez-faire hold it back.
- **An answer besides giving in:** something that can be taken over, or a base for the levy.
- **Chance:** 10% a year at 5, 50% from 9.

A player can also raise it with `cwp_nat_raise_question_decision`. The next dispute can come ten years after one ends.

## Answers and endings

| Host's answer (`cwp_nat.1`) | What follows | Ending |
|---|---|---|
| Offer to buy | The investor's government sells, wants twice the price or refuses (`.10`, `.2`). Bonds cost 5% or 10% of weekly revenue for 5 years; nationalizing foreign holdings gets 85% cheaper for 12 months | `bought_out` at half of the levels |
| Demand half of the profit (mines and wells on poorer terms) | The investor signs the existing `cwp_concession_equal_split` treaty for 10 years, or refuses (`.11`, `.2`) | `renegotiated` |
| Decree | Foreign holdings cost nothing for 12 months, wary lenders for ten years. The investor accepts, asks for a tribunal, freezes credit, boycotts oil and ores, or opens its intervention file (`.12`, `.3`) | `settled` or `expropriated` at half of the levels |
| Regulate and tax | 25% of the profit in the commanding sectors for 10 years; the investor may put credit pressure on the host and end its investment treaty, or contest the levy, which the host lifts or keeps (`.13`, `.6`) | `regulated` |
| Contracts stand | Cheaper loans, less legitimacy, more communist appeal | `defended` |

Also `reversed` (a coup), `lapsed` (five years) and `void`. After a credit freeze or a boycott, the leader of the other camp may offer credit and engineers (`.4`, `.5`).

A player nationalizes with the game's own building action, and the entry counts levels. The count covers what the investor's companies and citizens hold: not what a foreign state owns, nor a building type under a monopoly. Half is the goal because a company keeps its last levels.

**The AI host** (`cwp_nat_ai_carry_out`, monthly). No effect moves levels between owners, but the Force Nationalization war goal does. So the host opens `dp_force_nationalization` against the investor and `resolve_play_for` settles it at once in the host's favor. The truce and both sides' change of infamy are taken back; the fall in relations (with the investor, and with countries that have an interest there) stays, as after any nationalization. A play that was not resolved is ended a month later or when the dispute ends (`cwp_nat_end_leftover_play`). A script skips the play's `possible` block, so `cwp_nat_can_transfer` repeats it, except the blocker for cordial relations: a dispute can break out between friends. If the transfer isn't possible (an alliance, a common power bloc, a subject, a truce, a war, another play) or leaves too much, the states get `recently_liberated_state`, because the define `NATIONALIZATION_DESIRE_FROM_RECENTLY_LIBERATED` makes the AI nationalize foreign property there.

**Terms and laws.** `country_nationalization_cost_non_members_mult` ("buildings owned by a country outside of your power bloc") leaves domestic owners at the full price. An investor in the host's own bloc needs `building_nationalization_cost_mult`, which covers every owner. Traditionalism adds 100% to the price; `cwp_nat_surcharge_waived` takes exactly that back while the terms run and goes when the law goes (`on_law_activated`). Other laws, amendments and principles only lower the price; the terms are multiplied by what those leave (`cwp_nat_price_left`, `cwp_nat_price_left_bloc`), so the sum stops at -100% and "85% less" is true of today's price. That is why the smaller number of radicals sits in a modifier of its own.

**No quick resale.** Privatization (except by companies) is suspended while the entry runs and for the five years of Economic Sovereignty. The AI's `nationalization_desire` is 0.3 higher in that time: enough to keep consumer goods, too little to touch domestic arms firms or railways.

**Late answers.** A seizure can't end as `expropriated` until the investor has answered or six months have passed (`cwp_nat_answer_pending`). Policies work only while the entry runs. Claims left open can be paid later with `cwp_nat_pay_owners_decision`.

**Foreign Investment III.** Where this principle of a common power bloc gives a higher-ranked investor the right to invest, the game blocks nationalization: buying and seizing are not offered.

The levy is booked in `cwp_concession_monthly_payments` (`cwp_nat_pay_levies`): paid to the host and billed to the investor, so no money is created. It comes on top of a concession's share.

## Hooks for other content

- `cwp_nat_exempt` (country variable, set by you): this system leaves the country alone. For a canal or oil crisis with its own entry.
- `cwp_nat_dispute_with = { WHO = <country> }`, `cwp_nat_claims_unsettled`, `cwp_nat_under_pressure` (triggers, host scope): for coups, covert pressure and wars. Claims (`cwp_nat_claims`) and estates seized in a land reform (`cwp_latam_expropriated`) are settled separately; the intervention entry reads both (`cwp_latam_holds_seized_property`).
- `var:cwp_nat_investor` and `var:cwp_nat_sector` on the host; global variable `cwp_nat_precedent`.

## Numbers

- Building price: 500 x 400 is about 200,000 a medium level. Venezuela in a 1958 save: 52 foreign levels, about 10M, against a GDP of 11.2M and 63,000 weekly revenue. Hence the 85% cut and payment in bonds.
- Countries past the economic gate, before politics, in observer saves: 5 in 1950, 12 in 1958, 14 in 1962, 30 in 1970, 44 in 1980. History: 136 acts of expropriation in the 1960s and 423 in the 1970s (Kobrin's count, from a secondary source).
- Target shares: `outcome-targets.tsv`, key `nationalization`. They come from the AI weights run over assumed mixes of hosts, not from observer runs.

## Known limits

- The terms are sized once: a law, amendment or principle that changes later in the 12 months can still move the sum. The bloc terms are sized for the investor; for owners outside the bloc a non-member reduction comes on top. In the fallback, laws that already cut more than 25% pass -100% together with the liberated state's -75%, as they do in vanilla. `cwp_nat_ai_terms` does nothing for an investor in the host's own bloc, so there the AI pays a quarter of the price.
- That a country can read `modifier:building_nationalization_cost_mult` rests on vanilla reading a `state_` modifier the same way (`movement_values.txt`), not on a test.
- The cheap terms cover all foreign holdings, not only the investor's. In the fallback the AI takes every foreign holding in a marked state, and such a state shows the game's name "Recently Liberated".
- The modifier texts, not a test, say that the non-member price leaves out domestic owners.
- An outcome has no visibility trigger, so the three endings that an event option decides on the spot are hidden outcomes; four endings and the timeout stay visible.
- A save with the old Latin American entry running loses it.

## Launch checks

1. No new error.log lines naming `cwp_nat`.
2. An AI host really takes the holdings a month after the answer, through the resolved play: no crash, no new truce, no change of infamy on either side, and no confusing popup for a player investor. A month after the takeover no diplomatic play is left between host and investor. If neither way works, the disputes end `lapsed`.
3. A decree costs nothing for foreign holdings under Traditionalism (Persia) and any other law, never pays money back (command economy, Foreign Investment II), and domestic owners cost the full price.
4. Ending the investment treaty unblocks nationalization the same day; the equal split appears after `cwp_nat.11` a.
5. Levy: the host's treasury rises monthly, and the investor's "Concession Payments" rises by the same weekly sum.
6. Screens: `cwp_nat.1` with five options, `cwp_nat.13` with three, the journal entry with five visible outcomes, its status lines.

**Pass:** by 1991 the endings lie in their target ranges, and `lapsed` stays under 10% of cases.
