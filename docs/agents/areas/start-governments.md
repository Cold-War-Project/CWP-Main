# Start governments: legitimate at start, leaders from the real base

Owner: history and politics (the start data), with the characters roster. Origin: the Indonesia playtest (5 Dec 2026): the republic started "completely illegitimate" and its head of government was flagged a trade unionist although Organized Labor holds under 1% of the clout. Audit and per-country before/after: the start-audit-2 notes on Forge (`legitimacy.md`).

## The rule (every country)

1. **A starting government must be legitimate under its own government type.** Legitimacy comes from the clout share of the interest groups in government (times the law's `country_legitimacy_govt_total_clout_add`, 25 to 120), from their vote share where there are elections (`..._govt_total_votes_add`), from the head of state's IG being in government (`..._headofstate_add`), less 20 for each government entity above the size allowance and less the ideological incoherence of the governing IGs on the current laws. The levels are Illegitimate under 25, Unacceptable 25-49, Contested 50-74, Legitimate 75-89, Righteous 90+ (`common/legitimacy_levels`). Practical rule used for the start data: **the ruling IGs hold at least 50% of the country's start clout, using 2 or 3 IGs** (4 only where the history needs it: LIB, VNM).
2. **History first.** The ruling IGs are the real social base of the real government on 1 January 1946 (who governed, through which parties or forces). Where the natural IGs hold under half the clout, the next IG that really backed the regime is added (the army behind a dictator, the landlords and chiefs a colonial state ruled through, the peasants of a peasant party), never one in real opposition.
3. **A leader's IG is the real base of their power** (Sukarno: PNI and Marhaenism, the peasant mass base, so Rural Folk; Sjahrir's PSI was an intellectual cadre party, so Educated Professionals). The head of government must be able to rule: under `parliamentary_elective` (parliamentary republics, parliamentary crowns, dominions) the ruler is the leader of the strongest ruling IG, so the real PM leads that IG; under presidential rule the president leads his own IG; under dictatorial or hereditary rule the ruler is not an IG leader and his IG is in the ruling set (the head-of-state bonus needs it).

## Where it lives

- **Ruling party:** the block's `py:<party>` is the party holding the strongest ruling IG at start; `set_ruling_interest_groups` then sets the whole coalition.
- **Ruling IG sets:** `set_ruling_interest_groups` in `common/history/countries/<TAG> - <Name>.txt` for non-elective countries; for countries with elections (the start election would replace the set) a block in `common/history/governments/cwp_1946_ruling_parties.txt`: next election date, the ruling party, then `set_ruling_interest_groups` (the pattern the GBR fix proved). DDR has its own file (`ddr - east germany.txt`). A country whose start laws move it to an elective government type needs a block too (round 2: BOL, ECU, GUA, VNZ, TUR after the laws-as-practised audit gave them census or universal suffrage); one moved to autocracy needs no election date or ruling party (PRG keeps only its coalition).
- **Leaders:** `tools/character_roster/roster/*.txt`, then `python3 tools/character_roster/gen.py --write`. `tags.py` now accumulates the `activate_law` lines of a tag that has more than one history block (the `zz_cwp_1946_*` files hid the law package for LUX, GBR, CAN and others, which made the roster validator say `?`).
- **Check:** `gen.py` must report 0 errors. For each country, the leader of the strongest ruling IG (parliamentary) or the ruler's IG (otherwise) must be the intended head of government.

## Countries changed

| Tag | Ruling IGs | Share of start clout | Engine band, week 0, before |
|---|---|---|---|
| ABU | landowners, rural_folk, devout | 55% | 50-74 |
| ADE | bureaucrats, petty_bourgeoisie, devout | 50% | 50-74 |
| ALB | bureaucrats, armed_forces | 57% | 75+ |
| AOZ | armed_forces, trade_unions, petty_bourgeoisie | 59% | 50-74 |
| ARG | armed_forces, trade_unions, devout | 50% | <50 |
| AST | trade_unions, petty_bourgeoisie | 68% | 50-74 |
| AUS | trade_unions, rural_folk | 53% | <50 |
| BHN | landowners, devout, industrialists | 65% | 50-74 |
| BOL | armed_forces, petty_bourgeoisie, trade_unions | 46% | <50 |
| BOZ | armed_forces, trade_unions, petty_bourgeoisie | 58% | <50 |
| BRZ | rural_folk, landowners, armed_forces | 57% | <50 |
| BUL | rural_folk, trade_unions, armed_forces | 57% | 50-74 |
| CAN | petty_bourgeoisie, rural_folk, armed_forces | 49% | <50 |
| CHL | petty_bourgeoisie, trade_unions, rural_folk | 56% | <50 |
| CLM | intelligentsia, trade_unions, rural_folk | 51% | <50 |
| CNG | landowners, devout, rural_folk | 57% | 50-74 |
| COS | rural_folk, devout, trade_unions | 52% | <50 |
| CUB | intelligentsia, rural_folk, trade_unions | 52% | <50 |
| CYP | landowners, rural_folk, petty_bourgeoisie | 53% | <50 |
| CZH | trade_unions, petty_bourgeoisie | 60% | <50 |
| DAI | rural_folk, armed_forces, bureaucrats | 55% | 50-74 |
| DDR | armed_forces, trade_unions, rural_folk | 53% | 50-74 |
| DEN | petty_bourgeoisie, rural_folk | 37% | <50 |
| DJI | bureaucrats, industrialists, intelligentsia | 61% | <50 |
| DLA | landowners, devout, rural_folk | 59% | <50 |
| ECU | petty_bourgeoisie, devout, trade_unions | 54% | <50 |
| EGY | landowners, devout, industrialists | 51% | <50 |
| ELS | landowners, devout, armed_forces | 53% | <50 |
| EQA | devout, landowners, rural_folk | 57% | 50-74 |
| ERI | petty_bourgeoisie, devout, landowners | 53% | <50 |
| FEZ | armed_forces, landowners | 50% | 50-74 |
| FIN | trade_unions, rural_folk, intelligentsia | 54% | <50 |
| FOZ | armed_forces, trade_unions, petty_bourgeoisie | 57% | 50-74 |
| FRA | petty_bourgeoisie, devout, rural_folk | 59% | <50 |
| GNB | armed_forces, devout, landowners | 60% | <50 |
| GRE | rural_folk, petty_bourgeoisie | 53% | <50 |
| GRN | intelligentsia, bureaucrats | 60% | 50-74 |
| GUA | petty_bourgeoisie, intelligentsia, trade_unions | 38% | <50 |
| HAI | landowners, petty_bourgeoisie, devout | 55% | 50-74 |
| HND | landowners, armed_forces, devout | 56% | <50 |
| HON | landowners, devout, armed_forces | 51% | <50 |
| HUN | rural_folk, trade_unions | 58% | <50 |
| ICL | petty_bourgeoisie, industrialists | 40% | <50 |
| IDS | rural_folk, armed_forces, devout | 57% | <50 |
| IRE | petty_bourgeoisie, trade_unions | 73% | <50 |
| IRQ | landowners, petty_bourgeoisie, devout | 53% | <50 |
| JAP | rural_folk, landowners | 64% | <50 |
| KKY | devout, rural_folk, landowners | 58% | 50-74 |
| KUR | rural_folk, petty_bourgeoisie | 78% | 50-74 |
| KUW | landowners, petty_bourgeoisie, industrialists | 53% | 50-74 |
| LEB | rural_folk, petty_bourgeoisie | 61% | <50 |
| LIB | landowners, petty_bourgeoisie, devout, industrialists | 58% | <50 |
| LUX | petty_bourgeoisie, trade_unions | 68% | <50 |
| MAO | landowners, petty_bourgeoisie, rural_folk | 64% | <50 |
| MEX | trade_unions, rural_folk, petty_bourgeoisie | 56% | <50 |
| MGL | bureaucrats, armed_forces | 58% | 75+ |
| MGS | devout, landowners, rural_folk | 62% | 50-74 |
| MKU | armed_forces, devout, rural_folk | 51% | 50-74 |
| MLT | armed_forces, devout, rural_folk | 67% | 50-74 |
| MOR | landowners, devout, petty_bourgeoisie | 53% | <50 |
| MTB | landowners, petty_bourgeoisie | 25% | 50-74 |
| MYM | landowners, rural_folk | 70% | <50 |
| NAM | petty_bourgeoisie, devout, intelligentsia | 62% | <50 |
| NEJ | landowners, devout, petty_bourgeoisie | 50% | 50-74 |
| NET | trade_unions, devout | 57% | 50-74 |
| NEW | landowners, industrialists, rural_folk | 55% | <50 |
| NIC | armed_forces, landowners, devout | 47% | <50 |
| NRK | armed_forces, rural_folk | 67% | <50 |
| NZL | trade_unions, petty_bourgeoisie | 70% | 50-74 |
| OMA | landowners, industrialists | 51% | <50 |
| OVM | armed_forces, devout, rural_folk | 52% | 50-74 |
| PAL | landowners, petty_bourgeoisie, industrialists | 51% | <50 |
| PER | petty_bourgeoisie, landowners, industrialists | 52% | <50 |
| PEU | intelligentsia, rural_folk, trade_unions | 47% | <50 |
| PHI | landowners, rural_folk | 68% | <50 |
| PNM | petty_bourgeoisie, intelligentsia, landowners | 47% | <50 |
| POL | rural_folk, trade_unions | 59% | <50 |
| POR | devout, bureaucrats, armed_forces | 50% | <50 |
| PRG | armed_forces, rural_folk, petty_bourgeoisie | 49% | <50 |
| QAT | devout, landowners | 57% | 75+ |
| SAF | petty_bourgeoisie, rural_folk, industrialists | 43% | <50 |
| SDN | bureaucrats, landowners, devout | 51% | <50 |
| SIL | devout, landowners, rural_folk | 67% | 50-74 |
| SLL | landowners, devout, rural_folk | 53% | <50 |
| SML | rural_folk, landowners, petty_bourgeoisie | 54% | <50 |
| SOK | landowners, rural_folk, devout | 51% | <50 |
| SRI | rural_folk, landowners | 82% | 50-74 |
| SWE | trade_unions, petty_bourgeoisie | 73% | <50 |
| SWI | petty_bourgeoisie, trade_unions | 74% | <50 |
| SYR | petty_bourgeoisie, devout, landowners | 54% | <50 |
| THA | devout, landowners, intelligentsia | 46% | 50-74 |
| TUN | landowners, devout, rural_folk | 63% | <50 |
| TUR | armed_forces, intelligentsia, bureaucrats | 28% | <50 |
| URU | petty_bourgeoisie, trade_unions, intelligentsia | 62% | 50-74 |
| USA | trade_unions, intelligentsia, rural_folk (unchanged: the Democratic party's IGs, set by `usa - usa.txt`) | 48% | <50 |
| VNM | armed_forces, bureaucrats, landowners, petty_bourgeoisie | 56% | <50 |
| VNZ | trade_unions, petty_bourgeoisie, intelligentsia | 61% | 50-74 |
| WAU | devout, rural_folk, landowners | 82% | <50 |
| WPP | bureaucrats, devout, petty_bourgeoisie | 54% | <50 |
| XIN | rural_folk, devout | 72% | 50-74 |

Bands: `<50` means the engine counted radicals from low legitimacy in the first week of the save, `75+` loyalists from high legitimacy, `50-74` neither.

## Known limits

- **Not run in the game.** These changes were prepared without a game launch. Expect the owners' first start run to show whether the ruling sets stick (the AI reshuffles governments in months 0-2 where legitimacy is low) and what the bands are. The clout share is necessary, not sufficient: the incoherence term depends on the starting laws, which are a separate audit (laws as practised, not as aspired).
- **Below 50% even so** (the honest base is smaller): ICL, DEN, CAN, SAF, MTB, TUR, THA, GUA, PEU, PNM, PRG, NIC, BOL, ADE, USA (48.5% at start; its observed government is 57%), and the countries left unchanged with a working band (DCR, YEM, LBY, BRU, HKN, SGP, GLC, EWE, STK).
- **Forced by the engine rule:** the head of government can only rule as leader of the strongest ruling IG, so Indonesia (President Sukarno rules, as leader of Rural Folk, instead of Prime Minister Sjahrir, whose Educated Professionals hold under 1%), France (de Gaulle on 1 January, Gouin from 26 January, Bidault from June), Finland (Pekkala instead of Paasikivi until March) and Japan (Shidehara) pay in historical fidelity for a legitimate start. A hand-over mechanism (a leader change by event, as Brazil's Linhares to Dutra needs) is not built.
