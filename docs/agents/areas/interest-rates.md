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
| Superpower, -50% (was -75%) | 5% (2.5) | 4.5% (2) | 4% (1.5) | 3.5% (1) | 3% (0.5) |
| Great power, -40% (was -50%) | 6% (5) | 5.4% (4) | 4.8% (3) | 4.2% (2) | 3.6% (1) |
| Major power, -25% | 7.5% (7.5) | 6.8% (6) | 6% (4.5) | 5.3% (3) | 4.5% (1.5) |
| Minor power | 10% (10) | 9% (8) | 8% (6) | 7% (4) | 6% (2) |
| Insignificant power, +25% | 12.5% (12.5) | 11.3% (10) | 10% (7.5) | 8.8% (5) | 7.5% (2.5) |

Countries without `macroeconomics` start 4 points higher (base 14%). Superpower with laissez-faire at level 5 and a loyal Petty Bourgeoisie: 2.5% in 1946 and 1.5% from 1990; before, the cuts came to -1.1.

## The cuts (mults)

| Source | Now | Was |
|---|---|---|
| Rank: superpower / great / major | -0.5 / -0.4 / -0.25 | -0.75 / -0.5 / -0.25 |
| `law_laissez_faire`, per level of its institution (at most 5) | -0.03 (-0.15 at 5) | -0.05 (-0.25 at 5) |
| `ig_trait_treasury_bonds`, loyal Petty Bourgeoisie (vanilla) | -0.1 | -0.1 |
| `ig_national_dividends`, `secured_gold_reserves` (vanilla events, `zz_vanilla_static_modifiers.txt`) | -0.05 each | -0.2, -0.1 |
| `cwp_imf_conditionality_modifier`, then `cwp_imf_credit_restored_modifier` | -0.2, never both | -0.25 and -0.2, could stack |
| `cwp_latam_exchange_controls`, then `cwp_latam_stabilized` | -0.1, never both | could stack |
| `cwp_ebloc_austerity` | -0.1 | -0.1 |
| `cwp_guerrilla_war` + `cwp_indochina_currency_finance` (the DRV) | -0.45 + -0.4 | -0.5 + -0.5 |
| `special_character_colonial_business` (vanilla governor trait) | -0.1 | -0.1 |
| `amendment_economic_regeneration_1` / `_2` (Spain) | -0.2 / -0.1 | same |

The law's cut is an `institution_modifier`, so it multiplies by the level: easy to miss in a grep.

Worst cases: superpower with everything open to it -0.85; great power in an IMF programme with laissez-faire, a loyal Petty Bourgeoisie and both vanilla events -0.95; the DRV with a loyal Petty Bourgeoisie -0.95. A great power that also held `cwp_latam_stabilized`, or Spain's amendment, on top of all of those would pass -1; that takes six or seven cuts at once and is accepted.

## What dearer debt does

Estimated from observer saves (observed rate rescaled, same debt): in 1947 no country pays more than 2.5% of its income extra, Britain 0.1%. In 1962 the USA pays about 1% of income extra on 222M of debt. Later, small states that already borrow near their credit limit pay 5 to 15% of income extra and default sooner (LUX, LAO, PAL and others in the 1980 and 1991 saves; a few already insolvent ones far more). Their deficits come from spending, not interest.

## Links

- `feat/foreign-debt` sets its own loan rates (2.5% development loans, 6 to 12% bank loans) and does not read this one.
- The currency branch (`claude/project-thread-xzytkx`) replaces the whole scheme with a 2% base and adds only. It wins where the two meet.
- Untested in game. A launch should check the interest tooltip in the budget panel for the USA (interventionism, then laissez-faire at level 5), Britain and the DRV, and an observer run should count defaults per decade against the previous build.
