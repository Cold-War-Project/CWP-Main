# Currency, exchange-rate regimes and interest

Status: stage 1 is a DRAFT on `design/currency-exchange`. It has passed static checks only. It has not been loaded in game. The design awaits Jack's answers on six decisions (see the proposal linked from the thread). Do not land this branch before those answers and a load check.

## Rule (the one documented exception to vanilla)

Vanilla sets loan interest from a 20% base, rank multipliers and banking technologies. None of that describes 1946-2046, when interest depended on income level, the exchange-rate regime and central-bank policy. CWP sets the rate as a sum of named terms, each shown in the interest tooltip.

Stage 1 terms (percentage points):

| Term | Value | Where |
|---|---|---|
| World base | 2.0 | `zz_vanilla_static_modifiers.txt` base_values |
| Income tier A / B / C / D | +2.0 / +3.0 / +4.5 / +5.5 | `cwp_fx_income_a..d` |
| Same under Inconvertible Currency | half of the above | `cwp_fx_income_a..d_administered` |
| Rank: superpower / great power / insignificant / unrecognized | -0.5 / -0.25 / +0.5 / +3.0 | `common/country_ranks` |
| Regime: gold / adjustable peg / hard peg / managed float / free float / inconvertible | -0.5 / 0 / -1.0 / +0.5 / 0 / 0 | the six laws |
| Key currency | -0.5 | `cwp_fx_key_currency` |
| Par value system member | -0.5 | `cwp_fx_par_value_member` |

Income tier = the country's GDP per head as a share of the largest economy's: A at 0.60 or more, B at 0.25, C at 0.10, D below (`cwp_fx_values.txt`). Other content that uses `country_loan_interest_rate_mult` still works and scales the whole sum.

Expected 1946 rates: USA 2.5, USSR 3.25, UK 3.25, France 4.25, India 6.25, Brazil 6.5, Egypt 7.0, ROC 8.0, unrecognized state 11.0. The engine's debt surcharge comes on top.

## Laws

Law group `lawgroup_cwp_monetary_regime` (economy category), file `common/laws/cwp_monetary_regime.txt`:

- `law_cwp_gold_convertibility`: interest -0.5, trade advantage +5%.
- `law_cwp_adjustable_peg`: trade advantage +5%, bureaucracy -5%.
- `law_cwp_hard_peg`: interest -1.0, trade advantage +5%.
- `law_cwp_managed_float`: interest +0.5.
- `law_cwp_free_float`: needs `floated_exchange_rates`; not with Command Economy.
- `law_cwp_inconvertible_currency`: trade advantage -25%, income term halved.

Only a currency authority may enact one (`cwp_fx_is_authority`: not a subject, or owns its market). A subject inside its overlord's market follows the market owner (`cwp_fx_follow_market_owner`).

## Start rule

`cwp_fx_assign_regime_by_rule` gives every country a law at game start from conditions, with no country tags: planned economy gives inconvertible; a country that cannot hold a parity (unrecognized, in revolution, in default, hyperinflation) gets a managed float; the rest get an adjustable peg. The key currency is the largest convertible economy (Fund members first) and gets Gold Convertibility. GDP may not exist on day 1, so the key currency and income tiers are set in the first month that any country has GDP (`cwp_fx_try_start`, monthly until `cwp_fx_started`).

## State

- Country variables: `cwp_fx_tier` (1-4), `cwp_fx_income_applied` (tier, +10 if administered), `cwp_fx_anchor` (country), `cwp_fx_key_var` (flag on the key currency).
- Global variables: `cwp_fx_key`, `cwp_fx_ref_gdppc`, `cwp_fx_par_value_system`, `cwp_fx_laws_assigned`, `cwp_fx_started`.
- Yearly pulse refreshes the reference income, the tiers and the system terms.

## Stage 1 simplifications

- The key currency keeps its place while it exists. The challenger rule comes with stage 3.
- The par value system is in force while the key currency is on gold. The pegged-GDP share test comes with stage 3.
- No inflation, stance, parity, buttons or journal entries. These are stage 2.
- No hysteresis on income tiers: a country on a boundary may change tier from year to year.

## Not yet verified (needs a load check on Forge)

- Every country holds a law in the new group on day 1 with no error-log lines.
- `market ?= { owner ?= prev }` resolves for subjects.
- The interest tooltip lists each term by name, and the 1946 rates match the table.
- The day-1 effect of the regime stances on interest-group approval (group `ideological_opinion_impact = 0.5`).
- The day-1 effect of trade advantage -25% on every inconvertible country.
- Law icons are stand-ins from vanilla trade-policy laws.

## Later stages

2a read-only logging of inflation pressure and parity (hard gate), 2b the yearly loop with stance and parity buttons, 3 gold cover and the par value system with two counterfactual observer arms, 4 currency areas and unions, 5 tidy-up and the optional deposits term. The on-hold `econ/interest-bands` branch is superseded by this rule and must not be merged with it.
