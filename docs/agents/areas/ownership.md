# Who owns industry: the state, private owners, the workers

Two parts: the 1946 split (history files, written from a table) and what governments do with it afterwards (AI script).

## The 1946 split

- `tools/start_history/ownership_1946.tsv` holds the state's and the workers' share per country and sector, with a certainty
  mark and a source. Most rows are estimates marked `unchecked`; correct a row and rerun the tool, never edit the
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
- British coal and railways count as state-owned: the government controlled them from the war until they vested in 1947 and
  1948.

## Afterwards

The engine adds two numbers, the strategy's `nationalization_desire` (0, or 100 under a command economy) and the
building's `ai_nationalization_desire`. At 1 or more the AI nationalizes, at 0 or less it sells, in between it keeps what it has.
In an observer run to 1991 every mixed economy sold its power stations, mines and telephones within a few years, because
those buildings stood at 0. The per-building number is now a script value
(`common/script_values/cwp_ownership_values.txt`) that reads the government
(`common/scripted_triggers/cwp_ownership_triggers.txt`). No dates, no tags.

| Buildings | Ordinary government | Left or state-led nationalists govern | Business powerful, or `economic_globalization` | Laissez-faire, or market liberals / default after `floated_exchange_rates` |
|---|---|---|---|---|
| Coal, power, steel, telephones | keep | nationalize | sell | sell |
| Railways, ports | keep | nationalize | keep | sell |
| Oil and gas | keep | nationalize, unless a major power | sell | sell |
| Banks, cars, ships, chemicals | keep | keep | sell | sell |
| Everything else | sell (vanilla) | sell | sell | sell |

- "Left or state-led nationalists govern": such a politician rules, or leads a powerful group in government, business is not in
  the coalition, and the debt is under half the limit. Checked against saves: 17 countries at the start (Britain, the Nordics, Benelux,
  Austria, Argentina...), 8 to 10 in 1956 to 1991.
- "Business powerful": the industrialists are a powerful group. In 1946 that is the USA, not Britain, France, Italy or Japan.
- The AI builds factories with public money and sells them; consumer industry must stay at 0 or below or the state's
  share only grows.
- Under a command economy, farms on land the law already gave to peasants or collectives are neither seized nor sold.
- A state-owned level costs 1 bureaucracy and pays its profit to the treasury; a private one feeds the investment pool.

## Checking a run

`python3 -m tools.econ_bench.ownership SAVE [--sectors TAG]` prints the shares by value added. It counts every company as
private, including the state-run ones. Look for: the state's share of power, coal and railways outside planned economies
staying well above zero to about 1980 and falling after it; no mixed economy drifting past about half; budgets and
bureaucracy of DDR, YUG, CZH, POL and FIN.
The engine documents the field as a script value in the scope of the building's country, but vanilla only uses constants, so
the first launch must show no error for `ai_nationalization_desire`.
