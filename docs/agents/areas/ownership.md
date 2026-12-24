# Who owns industry: the state, private owners, the workers

Two parts: the 1946 split (history files, written from a table) and what governments do with it afterwards (AI script).

## The 1946 split

- `tools/start_history/ownership_1946.tsv` holds the state's and the workers' share per country and sector, with a certainty
  mark and a source. Correct a row and rerun the tool, never edit the
  `add_ownership` lines by hand.
- `python3 -m tools.start_history ownership [--save SAVE] [--write]` applies it. It changes owners only, never levels, and is
  rerunnable. **Run it last**, after any slice that resizes blocks and after a merge conflict in `common/history/buildings`
  (take the other side's blocks, then run it).
- Industry and land are separate commits and separate options (`--only industry`, `--only land`).
- Owners in script: `country` is the state, a financial district or manor house is private, the building itself is
  what the game calls worker-owned (here also family farms and peasant plots), a company is private unless its category is
  `bureaucrat_owned`.
- Left alone: ROC and PRC (the Chinese Civil War owns those blocks), the Soviet-held Manchurian states, trade centers (start
  budgets rest on their income; the AI sells them within a few years) and foreign ownership, which the start barely models.
- The date is 1 January 1946 and the test is ownership, not wartime control: British coal (vested 1947) and railways (1948) start
  private, and a Labour government wants to take them over in play. Seized, abandoned or German property run by the
  state or an occupation authority counts as the state's (Poland, the Soviet zone, Austria, the Ruhr mines).
- Sources: a row's `source` column names the page read; `unchecked` marks an estimate. H: the source gives the number;
  M: a source or common
  knowledge describes it and the share is a reading of that; L: inference. Best sourced: Italian steel, shipyards and vehicles (ministry report of 1946), Turkey (Sarc 1948),
  Poland, Czechoslovakia, German electricity. Weakest: the western zones of Germany, France, India, and most small countries.
- Soviet farms stay with the state in the game although kolkhozes sowed 78% of the land in 1940 (Harrison): the state set their plan
  and took the surplus.

## Afterwards

The engine adds two numbers, the strategy's `nationalization_desire` (0, or 100 under a command economy) and the
building's `ai_nationalization_desire`. At 1 or more the AI nationalizes, at 0 or less it sells, in between it keeps what it has.
In an observer run to 1991 every mixed economy sold its power stations, mines and telephones within a few years, because
those buildings stood at 0. The per-building number is now a script value
(`common/script_values/cwp_ownership_values.txt`) that reads the government
(`common/scripted_triggers/cwp_ownership_triggers.txt`). No dates, no tags.

| Buildings | Ordinary government | Left or state-led nationalists | `economic_globalization`, not the left | Laissez-faire; or, after `floated_exchange_rates`, market liberals or a default |
|---|---|---|---|---|
| Coal, gold, power, steel, telephones | keep | nationalize | sell | sell |
| Railways, ports, airports | keep | nationalize | keep | sell |
| Oil and gas | keep | nationalize, unless a major power | sell | sell |
| Banks, broadcasting, cars, ships, chemicals | keep | keep | sell | sell |
| Arms, munitions, explosives, aircraft; tools, paper, plastics, biofuel (constants) | keep | keep | keep | keep |
| Other mines and factories | sell | sell; communists and other believers in state industry keep | sell | sell |
| Farms, plantations, services, hotels, fishing, logging, trade centers | sell | sell | sell | sell |

- "Left or state-led nationalists": such a politician rules, or leads a powerful group in government, and business is not in the
  coalition. Applied by hand to saves of older builds: 17 countries at the start (Britain, the Nordics, Benelux, Austria,
  Poland, Argentina...), 8 to 10 in 1956 to 1991.
- They buy only while the debt is under half the limit; above it they keep what they have, so they never flip to selling.
- Wanting to nationalize is not doing it. Gold mines stood at 1.0 in every country in that run, and Britain and South Africa
  still never took theirs, cause unknown (compensation, radicals or reserves).
- "Keep" does not make the state's share grow by itself where private investors build: American steel stood at "keep" in that
  run and was 2% state-owned in 1991. Where the government builds most of the power stations the share can rise; watch it.
- The AI builds factories with public money and sells them; consumer industry must stay at 0 or below or the state's
  share only grows.
- Under a command economy the strategy's 100 makes the AI take over everything else, cooperatives and private shops included. Farms
  are the exception: where the law gave the land to peasants or collectives they are neither seized nor sold, landlords'
  remaining estates included.
- A state-owned level costs 1 bureaucracy and pays its profit to the treasury; a private one feeds the investment pool.

## Checking a run

`python3 -m tools.econ_bench.ownership SAVE [--sectors TAG]` prints the shares by value added. It counts every company as
private, including the state-run ones. Look for: the state's share of power, coal and railways outside planned economies
staying well above zero to about 1980 and falling after it; no mixed economy drifting past about half; budgets and
bureaucracy of DDR, YUG, CZH, POL and FIN.
The engine documents the field as a script value in the scope of the building's country, but vanilla only uses constants, so
the first launch must show no error for `ai_nationalization_desire`.
