# Currency, exchange-rate regimes and interest

Status: stage 1 is a DRAFT on `design/currency-exchange`. It has passed static checks only. It has not been loaded in game. The design awaits Jack's answers on six decisions (see the proposal linked from the thread). Do not land this branch before those answers and a load check.

## Rule (the one documented exception to vanilla)

Vanilla sets loan interest from a 20% base, rank multipliers and banking technologies. None of that describes 1946-2046, when interest depended on income level, the exchange-rate regime and central-bank policy. CWP sets the rate as a sum of named terms, each shown in the interest tooltip.

Stage 1 terms (percentage points):

| Term | Value | Where |
|---|---|---|
| World base | 2.0 | `zz_vanilla_static_modifiers.txt` base_values |
| Income tier A / B / C / D | +2.0 / +3.0 / +4.5 / +5.5 | `cwp_fx_income_a..d` |
| Same under Inconvertible Currency in a planned economy (state bank credit) | half of the above | `cwp_fx_income_a..d_administered` |
| Rank: superpower / great power / insignificant / unrecognized | -0.5 / -0.25 / +0.5 / +3.0 | `common/country_ranks` |
| Regime: gold / adjustable peg / hard peg / managed float / free float / inconvertible | -0.5 / 0 / -1.0 / +0.5 / 0 / 0 | the six laws |
| Key currency | -0.5 | `cwp_fx_key_currency` |
| Par value system member | -0.5 | `cwp_fx_par_value_member` |

Income tier = the country's GDP per head as a share of the key currency country's: A at 0.60 or more, B at 0.25, C at 0.10, D below (`cwp_fx_values.txt`). Other content that uses `country_loan_interest_rate_mult` still works and scales the whole sum.

Expected 1946 rates: USA 2.5, USSR 3.25, UK 3.25, France 4.25, India 6.25, Brazil 6.5, Egypt 7.0, ROC 7.0, unrecognized state 11.0. The engine's debt surcharge comes on top. Assumptions, none checked in game: USA superpower, tier A, key currency on gold; USSR great power, tier B, planned; UK great power, tier A, Fund member; France great power, tier B, Fund member; India great power, tier D, inside the British market (Hard Peg); Brazil major power, tier C, not a Fund member; Egypt minor power, tier D, Fund member; ROC major power, tier D, Fund member. The first load test replaces these with the real ranks and tiers. The ROC reaches the design's 8.0 or more only when stage 2 adds inflation; stage 1 has no general inflation condition, and the rule does not read the Chinese Civil War's own modifier.

## Laws

Law group `lawgroup_cwp_monetary_regime` (economy category), file `common/laws/cwp_monetary_regime.txt`:

- `law_cwp_gold_convertibility`: interest -0.5, trade advantage +5%.
- `law_cwp_adjustable_peg`: trade advantage +5%. First in the file and the default in every starting law package. (The design's bureaucracy -5% waits for stage 2b, with the buttons it pays for.)
- `law_cwp_hard_peg`: interest -1.0, trade advantage +5%.
- `law_cwp_managed_float`: interest +0.5.
- `law_cwp_free_float`: needs `floated_exchange_rates`; not with Command Economy.
- `law_cwp_inconvertible_currency`: trade advantage -10% (the design says -25%; the larger figure waits for a measured Eastern bloc run). The income term is halved only in a planned economy.

Only a currency authority may enact one (`cwp_fx_is_authority`: not a subject, or owns its market). A subject inside its overlord's market follows the market owner (`cwp_fx_follow_market_owner`).

## Start rule

Every starting law package sets Adjustable Peg, so no country is ever without a law in the group. `cwp_fx_assign_regime_by_rule` then gives every country a law at game start from conditions, with no country tags. First match wins: a decentralized country gets a managed float; a subject inside its overlord's market follows the market owner (Hard Peg, or Inconvertible Currency if the owner's is); a planned economy (Command Economy or Council Republic) gets Inconvertible Currency; a subject with its own market under an inconvertible overlord gets Inconvertible Currency; a country that cannot hold a parity (unrecognized, in revolution, secessionist, in default) gets a managed float; the rest get an adjustable peg. The key currency is the largest convertible economy (Fund members first) and gets Gold Convertibility. GDP may not exist on day 1, so the key currency and income tiers are set in the first month that any country has GDP (`cwp_fx_try_start`, monthly until `cwp_fx_started`). One month later the rule runs a second time (`cwp_fx_settle`), because Fund membership and other start state are set by journal entries after `on_game_started`.

AI in stage 1: Hard Peg and (for all but the key currency) Gold Convertibility carry -300, because stage 1 has no cost for giving up monetary policy and they would be strictly best. The key currency has -500 on leaving gold while the system is in force. Stage 2 and 3 replace these with real costs.

## State

- Country variables: `cwp_fx_tier` (1-4), `cwp_fx_income_applied` (tier, +10 for state bank credit), `cwp_fx_anchor` (country), `cwp_fx_key_var` (flag on the key currency), `cwp_fx_income_wanted` (transient).
- Global variables: `cwp_fx_key`, `cwp_fx_ref_gdppc`, `cwp_fx_par_value_system`, `cwp_fx_laws_assigned`, `cwp_fx_started`, `cwp_fx_settled`, `cwp_fx_start_pending` (transient).
- Yearly pulse refreshes the reference income, the tiers and the system terms.

## Stage 1 simplifications

- The key currency keeps its place while it exists. The challenger rule comes with stage 3.
- The par value system is in force while the key currency is on gold. The pegged-GDP share test comes with stage 3.
- No inflation, stance, parity, buttons or journal entries. These are stage 2.
- No hysteresis on income tiers: a country on a boundary may change tier from year to year.
- The income modifiers do not explain their thresholds to the player. A tooltip or concept comes with stage 2.
- A former subject keeps its Hard Peg or Inconvertible Currency after independence; the AI has +200 to return from an inherited inconvertible currency to an adjustable peg.
- `digital_financial_transactions` has no modifier left; it becomes the union gate in stage 4.

## Not yet verified (needs a load check on Forge)

- Every country holds a law in the new group on day 1 with no error-log lines.
- `market.owner` resolves for subjects, and dominions sit where the table assumes.
- What the engine gives a country created after the start (the rule covers a country with no regime, not one that inherits the wrong one).
- Whether `on_activate` runs for a scripted `activate_law`, and with the new law already active.
- Interest multipliers can now sum below -100% (the DRV's two -50% modifiers plus two technologies and the economic-system institution). Whether the engine clamps at zero is unknown; if not, cut one of the two to -0.4.
- The order of `on_yearly_pulse` against `on_yearly_pulse_country`.
- The interest tooltip lists each term by name, and the 1946 rates match the table.
- The day-1 effect of the regime stances on interest-group approval (group `ideological_opinion_impact = 0.5`).
- The day-1 effect of trade advantage -10% on every inconvertible country and +5% on every peg.
- Law icons are stand-ins from vanilla trade-policy laws.

## Reviews

Two independent reviews on 3 Dec 2026: the design (`review-2.md`) and this build (`review-stage1-build.md`), both in the project's `reports/currency-design/` folder. Their stage 1 findings are applied; the first load test list is at the end of the build review.

## Later stages

2a read-only logging of inflation pressure and parity (hard gate), 2b the yearly loop with stance and parity buttons, 3 gold cover and the par value system with two counterfactual observer arms, 4 currency areas and unions, 5 tidy-up and the optional deposits term. The on-hold `econ/interest-bands` branch is superseded by this rule and must not be merged with it.
