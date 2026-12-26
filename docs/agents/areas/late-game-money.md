# Money in late economies: pensions and offices

## State pensions
Vanilla's welfare payments only top up people paid less than a share of the normal wage, so with full employment they cost almost nothing (Italy 2002: 1.2% of GDP), and `law_old_age_pension` gave dependents more income for free. Now the treasury pays.

- `cwp_pension_cost` (weekly expense) and `cwp_pension_income` (the same money as percent of dependents' normal income), both set by `cwp_pension_refresh` with multipliers from `common/script_values/cwp_pension_values.txt`.
- Each level of the institution costs 0.4% of GDP a year plus 0.08% for every 1 of GDP per head (1,000 on screen), at most 2%; the total is capped at 20% of fixed income. Real pensions: 4 to 10% of GDP about 1960, up to 13% in 2000.
- Monthly for players, once a year for AI countries (`cwp_pension_checked`). Law, institution and modifier follow within a month when the law ends.
- The law keeps the institution's normal welfare payments but no longer adds to them, so countries that overspent (the Netherlands 40% of GDP, Switzerland 20% in 1962) pay less.
- The rule is written out in the law's description (`law_old_age_pension_desc`); change both together.

- **Budget name:** the engine lists the cost only as "Timed Modifiers" under Additional Expenses, whatever the modifier is called. `ADDITIONAL_EXPENSES_BREAKDOWN` therefore has a line of ours that reads `cwp_pension_paid`. The money signs branch (klqkc4) rewrites the same key: keep the line when merging.
- Italy, 1 March 1958, in a test save: pensions 67K a week, the balance -213K, construction goods 981K (half of it paid by private investors).

## Skyscrapers
Inputs were 7 to 15% of a level's output value against 30 to 60% in most industry, so a level still earned money at the lowest possible price. Nobody intended that. The base methods from electric word processors on now make 60, 75, 100, 135 and 190 professional services instead of 80, 105, 160, 240 and 280.

## What a launch must check
Budgets of AI countries with the pension law over some years (France, Britain, the USSR, small countries), living standards of dependents, the price of professional services, and skyscrapers closing down in number.
