# Nationalization disputes (worldwide)

One mechanism for every country: foreigners own a large part of the economy, or most of one commanding sector, and somebody with power wants it in national hands. It replaced `je_cwp_latam_nationalization` and its decision. Conditions only: no tags, no dates (Mexico 1938 appears as text for Latin American hosts).

Files: `cwp_nat_*` in `common/{scripted_triggers,script_values,scripted_effects,on_actions,customizable_localization,decisions,scripted_buttons,static_modifiers,messages}`, `common/journal_entries/cwp_nationalization.txt`, `events/cwp_nationalization/cwp_nat_events.txt`, `localization/english/cwp/economy/cwp_nat_l_english.yml`.

## How a dispute starts

Once a year (`cwp_nat_yearly`), for a sovereign country without Corporate Deregulation: foreigners own 10% or more of the economy (`cwp_foreign_owned_share`), and the unions or the rural folk are in government, or the ruler's ideology wants it, or a movement with 10% support does. Then:

- **Economic gate:** 25% of the economy, or 10% and at least half of three or more levels in one commanding sector (oil and gas, mines, plantations, railways/ports/airports/canals, power, telephones).
- **The investor** is the country that owns most, with at least 3% of the economy.
- **Grievance** (`cwp_nat_grievance`) of 5 or more. It counts the share, the sector, who governs, movements, a nationalization elsewhere in the last ten years, poor concession terms and newly let deposits. A richer host, an alliance with the investor and laissez-faire hold it back.
- **Chance:** 10% a year at 5, 50% from 9.

A player can also raise it with `cwp_nat_raise_question_decision`. The next dispute can come ten years after one ends.

## Answers and endings

| Host's answer (`cwp_nat.1`) | What follows | Ending |
|---|---|---|
| Offer to buy | The investor's government sells, wants twice the price or refuses (`.10`, `.2`). Bonds cost 5% or 10% of weekly revenue for 5 years; nationalizing gets 85% cheaper | `bought_out` at half of the levels |
| Demand half of the profit (mines and wells on poorer terms) | The investor signs the existing `cwp_concession_equal_split` treaty for 10 years, or refuses (`.11`, `.2`) | `renegotiated` |
| Decree | Free of cost, wary lenders for ten years. The investor accepts, asks for a tribunal, freezes credit, boycotts oil and ores, or opens its intervention file (`.12`, `.3`) | `settled` or `expropriated` at three quarters of the levels |
| Regulate and tax | 25% of the profit in the commanding sectors for 10 years; the investor may halt new investment (`.13`) | `regulated` |
| Contracts stand | Cheaper loans, less legitimacy, more communist appeal | `defended` |

Also `reversed` (a coup), `lapsed` (five years) and `void`. After a credit freeze or a boycott, the leader of the other camp may offer credit and engineers (`.4`, `.5`).

No script effect transfers ownership, so the host nationalizes with the game's own building action and the entry counts levels. An AI host gets `recently_liberated_state` on the states concerned, because the define `NATIONALIZATION_DESIRE_FROM_RECENTLY_LIBERATED` makes the AI nationalize foreign property there.

The levy is booked in `cwp_concession_monthly_payments` (`cwp_nat_pay_levies`): paid to the host and billed to the investor, so no money is created. It comes on top of a concession's share.

## Hooks for other content

- `cwp_nat_exempt` (country variable, set by you): this system leaves the country alone. For a canal or oil crisis with its own entry.
- `cwp_nat_dispute_with = { WHO = <country> }`, `cwp_nat_claims_unsettled`, `cwp_nat_under_pressure` (triggers, host scope): for coups, covert pressure and wars. `cwp_nat_claims_unsettled` reads the older variable `cwp_latam_expropriated`, which land reform also sets and the intervention entry reads.
- `var:cwp_nat_investor` and `var:cwp_nat_sector` on the host; global variable `cwp_nat_precedent`.

## Numbers

- Building price: 500 x 400 is about 200,000 a medium level. Venezuela in a 1958 save: 52 foreign levels, about 10M, against a GDP of 11.2M and 63,000 weekly revenue. Hence the 85% cut and payment in bonds.
- Countries past the economic gate, before politics, in observer saves: 5 in 1950, 12 in 1958, 14 in 1962, 30 in 1970, 44 in 1980. History: 136 acts of expropriation in the 1960s and 423 in the 1970s (Kobrin's count, from a secondary source).
- Target shares: `outcome-targets.tsv`, key `nationalization`. They come from the AI weights run over assumed mixes of hosts, not from observer runs.

## Known limits

- The cheap terms cover all foreign holdings, not only the investor's, and the AI takes every foreign holding in a marked state.
- A marked AI state shows the game's name "Recently Liberated".
- Investment rights that come from a power bloc are not lifted.
- A save with the old Latin American entry running loses it.

## Launch checks

1. No new error.log lines naming `cwp_nat`.
2. An AI host really nationalizes after a purchase or a decree. If it doesn't, the disputes end `lapsed`; the fallback is a scripted force-nationalization play.
3. A decree costs nothing and never pays money back, also with a command economy.
4. Ending the investment treaty unblocks nationalization the same day; the equal split appears after `cwp_nat.11` a.
5. Levy: the host's treasury rises monthly, and the investor's "Concession Payments" rises by the same weekly sum.
6. Screens: `cwp_nat.1` with five options, the journal entry with eight visible outcomes, its status lines.

**Pass:** by 1991 the endings lie in their target ranges, and `lapsed` stays under 10% of cases.
