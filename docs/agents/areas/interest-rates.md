# Interest rates on government debt

Read this before adding or changing any `country_loan_interest_rate_add` or `country_loan_interest_rate_mult`. Reworked 24 December 2026 (Jack: "update interest rates") because superpowers could reach 0%.

## How the rate is built

`rate = sum of the adds x (1 + sum of the mults)`. Read off observer saves: interest paid against principal matches the sum (GBR in 1947: 10% x (1 - 0.5 - 0.1) = 4%, paid 3.95%). The engine cuts the weekly rate to five decimals. Whether it stops at zero is unknown: no save shows a negative payment, and no save shows a country that certainly had cuts of -1 or more.

**Rule: the mults a country can realistically hold together stay above -1, and the adds stay well above zero.** Two cuts that belong to the same story should replace each other instead of stacking.

## Base rate (adds)

`base_values` 20%, less `economic_science` 6 (every country holds it in 1946), `macroeconomics` 4 (the developed countries hold it), then 1 point each from `international_monetary_policy` (1940s), `consumer_credit` (1950s), `floated_exchange_rates` (1970s) and `digital_financial_transactions` (1980s). Those last four were 2 points each, which ended at 2%; the base now ends at 6%. The 1946 base is unchanged. Edit `tools/tech_tree/tree.csv`, not the generated file.

## Rate by rank, before and after

Rank and technology only, for a country that has the technologies on time:

| Rank | 1946 | 1950 | 1960 | 1975 | 1990 on |
|---|---|---|---|---|---|
| Base | 10% (was 10) | 9% (8) | 8% (6) | 7% (4) | 6% (2) |
| Superpower, -45% (was -75%) | 5.5% (2.5) | 5% (2) | 4.4% (1.5) | 3.9% (1) | 3.3% (0.5) |
| Great power, -35% (was -50%) | 6.5% (5) | 5.9% (4) | 5.2% (3) | 4.6% (2) | 3.9% (1) |
| Major power, -25% | 7.5% (7.5) | 6.8% (6) | 6% (4.5) | 5.3% (3) | 4.5% (1.5) |
| Minor power | 10% (10) | 9% (8) | 8% (6) | 7% (4) | 6% (2) |
| Insignificant power, +25% | 12.5% (12.5) | 11.3% (10) | 10% (7.5) | 8.8% (5) | 7.5% (2.5) |

Unrecognized countries pay 50, 75 or 100% more than the base. Countries without `macroeconomics` start 4 points higher (base 14%). Superpower with laissez-faire at level 5 and a loyal Petty Bourgeoisie: 3.5% in 1946 and 2.1% from 1990; before, the cuts came to -1.1.

## The cuts (mults)

| Source | Now | Was |
|---|---|---|
| Rank: superpower / great / major | -0.45 / -0.35 / -0.25 | -0.75 / -0.5 / -0.25 |
| `law_laissez_faire`, per level of its institution (at most 5) | -0.02 (-0.1 at 5) | -0.05 (-0.25 at 5) |
| `ig_trait_treasury_bonds`, loyal Petty Bourgeoisie (vanilla) | -0.1 | -0.1 |
| `ig_national_dividends`, `secured_gold_reserves` (vanilla events, `zz_vanilla_static_modifiers.txt`) | -0.05 each | -0.2, -0.1 |
| `cwp_imf_conditionality_modifier`, then `cwp_imf_credit_restored_modifier` | -0.15, never both | -0.25 and -0.2, could stack |
| `cwp_latam_exchange_controls`, then `cwp_latam_stabilized` | -0.05, never both | -0.1 each, could stack |
| `cwp_ebloc_austerity` (satellites) | -0.05 | -0.1 |
| `cwp_guerrilla_war` + `cwp_indochina_currency_finance` (the DRV) | -0.4 + -0.35 | -0.5 + -0.5 |
| `special_character_colonial_business` (vanilla governor trait) | -0.1 | -0.1 |
| `cwp_sh_eu_currency`, the common currency (1991-2046 branch, not in this one) | -0.04 | - |
| `international_monetary_policy`, `floated_exchange_rates` | -0.02 each | same; another branch (duplicate event modifiers) removes both |

The law's cut is an `institution_modifier`, so it multiplies by the level: easy to miss in a grep.

Not reachable, so not counted: `amendment_economic_regeneration_1` / `_2` and `amendment_zaibatsu_oligopoly_1` / `_2` (their journal entries are stubbed). Reviving either journal entry means cutting these first.

**Worst cases.** Debt relief is open to superpowers too: an IMF programme counts as the program that ends a debt crisis, so the two come together. With every cut at once (rank, IMF, laissez-faire at 5, loyal Petty Bourgeoisie, Latin American debt cut, both vanilla events, common currency) a superpower has -0.99 and a great power -0.89. Without the common currency it is -0.95 and -0.85. The DRV has -0.75 before its rank (unrecognized ranks add +0.5 to +1.0), and -0.95 if it is recognized as a minor power with laissez-faire and a loyal Petty Bourgeoisie. A colony that is a major power at war with its overlord, with a business governor, laissez-faire at 5 and a loyal Petty Bourgeoisie, also has -0.95. Accepted because it is far-fetched: a DRV recognized as a major power while the war lasts has -1. A new cut has to fit in what is left, or replace one of these.

**Landing order.** These sums hold only once the two -0.02 technology mults are gone. With them and the common currency together a superpower reaches -1.03, so the branch that removes them lands before, or with, the 1991-2046 branch.

## What dearer debt does

Estimated from observer saves (observed rate rescaled, same debt). In 1947 no country pays more than 4% of its income extra, and those that come near it (GRN, QAT, MLD) run large surpluses; Britain pays 0.15%. In 1962 the USA pays about 1.3% of its income extra on 222M of debt. Later, small states that already borrow near their credit limit are hit harder and default sooner: LUX pays about 17% of income extra in 1980 and 37% in 1991, PAL, LAO and CAM 6 to 10% in 1980. Countries already insolvent (deficits larger than their income) pay more still, but their deficits come from spending.

## The 0.3.1 hotfix version

Hotfix 0.3.1 has the same percentage cuts but keeps the technology points at -2 each, so its base still ends at 2%. Ten observer saves from 1947 to 1991 (about 500 debtors) showed that the discounts alone tip no healthy country toward its credit limit, while the 6% base makes small late debtors default sooner (LUX in about half the time). The 6% base therefore waits for the major update.

## Links

- `feat/foreign-debt` sets its own loan rates (2.5% development loans, 6 to 12% bank loans) and does not read this one.
- The currency branch (`claude/project-thread-xzytkx`) replaces the whole scheme with a 2% base and adds only. It wins where the two meet.
- Untested in game. A launch should check the interest tooltip in the budget panel for the USA (interventionism, then laissez-faire at level 5), Britain and the DRV, and an observer run should count defaults per decade against the previous build.
