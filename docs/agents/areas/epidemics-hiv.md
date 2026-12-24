# Area notes: HIV and AIDS (`cwp_ep_hiv_`)

Built 24 December 2026. **Untested in game.** Stands alone: it needs neither the influenza nor the eradication part of the epidemics area ([epidemics.md](epidemics.md) if that part has landed). Files: `cwp_ep_hiv*` in `common/` and `events/cwp_ep`; the variable contract is in the header of the effects file.

Tone: sober and factual. The text names how the virus spreads and what speeds it up, and blames no group.

## How it runs

1. **It begins once**, 0.8% a month, in a country whose capital lies in equatorial or West Africa and that has a railway or port. That is where the virus passed from apes and monkeys to people, and railways carried it from Kinshasa. No date.
2. **It spreads unseen.** Each year a country without the virus rolls 3%, +5 with `jetliners`, +25 with a neighbour at 0.5% or more, half under closed borders. A new country starts at 0.05% of adults.
3. **It grows yearly** toward a ceiling C: p + 0.4 x p x (1 - p / C). Above C, p falls by a tenth of the gap a year (a twentieth under treatment, because patients live).
4. **Doctors describe it** when a country with `immunosuppressants` (modern immunology) has 0.3%. Countries still under 1% then, and all reached later, are "warned" (C x 0.2).
5. **The entry opens** at 1% of adults if the country has `immunosuppressants`, or `medical_science` and any health law once the disease is described. Until then the same deaths carry the name "Unexplained Deaths of Young Adults", and once the disease is described "AIDS Epidemic", also in countries that cannot diagnose it themselves.

**Ceiling C**, percent of adults: 1, + (4 - health institution level, at least 0), + 2 per mine level per million people where SoL is under 15 (12 at most), + 3 where women have no rights in law, + 3 at war, - 3 x literacy; at least 0.2; then x a spread drawn once (0.2 at 40%, 0.6 at 27%, 1.6 at 20%, 3.5 at 13%), x 0.2 warned, x 0.35 open campaign, x 0.7 treatment, x 0.5 with `precision_preventive_medicine`; kept between 0.1 and 30. The draw stands for what the game does not model (partner networks, other infections, male circumcision), which is why neighbours with the same poverty differed tenfold.

Example, a southern African mining country: 1 + 3 + 12 + 3 - 1.2 = 17.8, x 1.6 = 28%. A European one: 1 + 0 + 0 + 0 - 2.9, raised to 0.2, x 1.6 = 0.3%.

**Effects**, per 1% of adults (one modifier): +1.5% mortality, -0.1% workforce ratio, -0.2% throughput. At SoL 10 a point kills 3.4% x 1.5% = 0.05% of the people a year (about half of them adults, a tenth of the infected dying each year). At 20%: +30% mortality, -4% throughput. Under treatment +0.3% mortality only. The ledger `cwp_ep_hiv_loss` uses 0.05% and 0.01% a point.

**Choices.** Open campaign: 2% of revenue for 5 years, -2 approval of the clergy and the petty bourgeoisie for 10 years, kept for good. Silence: +2 clergy approval for 5 years, the epidemic runs on, and the campaign stays on offer. Patented drugs: 2% of revenue, 10% while 5% or more of adults are infected; a seller with relations of 0 or better. Generics: 2%, made with 3 levels of pharmaceutical industry or bought from a country that makes them, and -30 relations once with the largest economy that holds the technology. Both are stances, renewed monthly also after the entry has closed; a default ends them and lets the entry open again so that the buttons return, unless the country contained the epidemic. A second conclusion records nothing and has no effects: one ending per country.

**Endings** (`ep_hiv`): `contained` (5 years of campaign, under 2% and under 60% of the peak, under 5% of the people dead: +5% prestige for 10 years), `treated` (5 years of treatment, under 5% dead: +5 legitimacy for 5 years), `generation_lost` (either, but 5% or more dead: -5 legitimacy and -1% workforce ratio for 10 years). A country that neither campaigns nor treats keeps the entry and the deaths.

## Simulation

Throwaway script, 300 runs of a century, 140 countries in six regions with the rules above, assumed literacy, mines and health levels, and the AI weights of the event and the buttons (the AI looks at a button about 26 times in an entry's first 10 months and 8 times a year later, derived from the measured table in [ai.md](ai.md)); immunology in 1981, antiviral drugs from 1994.

| Measure | 10th percentile | Median | 90th |
|---|---|---|---|
| Year the epidemic begins | 1947 | 1954 | 1973 |
| Countries that ever pass 1% | 31 | 60 | 76 |
| 5% | 0 | 14 | 25 |
| 10% | 0 | 3 | 9 |
| 15% | 0 | 1 | 4 |
| 20% | 0 | 0 | 2 |
| 25% | 0 | 0 | 1 |
| Highest peak in the world, % | 4 | 17 | 26 |

Endings: contained 41%, treated 38%, generation lost 22% of entries. Real 2001 for comparison (adults 15 to 49, revised estimates): Botswana 26.3%, Zimbabwe 23.7%, South Africa 17.1%, Kenya 8.4%, Senegal 0.6%. The worst real epidemics lie near the 90th percentile of the simulation: possible, but graver than an ordinary run.

**AI weights** (before the money factor): campaign button 2, 4 where 5% or more of adults are infected, 0 at `scaled_debt` above 0.5 (the event's campaign option too); generics 1, +4 below SoL 15, +2 at 5% or more; patented drugs 10 from SoL 15 up, 1 or 2 below.

**Levers:** the growth rate 0.4 and fall 0.1 in `cwp_ep_hiv_step`, the spread draw in `cwp_ep_hiv_seed`, 0.8% a month in `cwp_ep_hiv_world_month`.

**Hospital coverage.** A commit of its own, which needs public hospitals: a weak health system adds 4 points to the ceiling, less 0.5 a Health System level and up to 2 for hospital coverage in the whole country (`cwp_hl_country_coverage`, each state's coverage weighted by its population). Before the link, it was 4 less 1 a level.

## Launch must check

- `var:x < { value = ... }` in `cwp_ep_hiv_held_down`, and `change_variable = { add = <script value that reads var:> }`.
- `"country_has_building_type_levels(bt:building_gold_mine)"` as a value, 0 for a country without the mine.
- `geographic_region_equatorial_africa` and `_west_africa` hold the capitals of the 1946 colonies, or nothing ever begins before independence.
- A colony that becomes a new country object loses its variables and is infected again by its neighbours.
- The three buttons, the status line and the outcome lists for overflow; the quarrel line names the right country.

**Console:** `event cwp_ep_hiv.90 TAG` begins here, `.91` 15% of adults and the entry opens, `.92` five more years of campaign and treatment at 1.5%, `.93` 5% of the people dead, `.94` one year passes.

## Sources

- Origin around 1920 in Kinshasa, spread by rail, faster growth from about 1960: [Faria and others 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4254776).
- Southern Africa in 2001 (39% in Botswana by the estimates of the time, since revised down) and life expectancy with and without AIDS: [US Census Bureau and USAID](https://pdf.usaid.gov/pdf_docs/Pnacp816.pdf).
- Uganda's open campaign from 1986 and the fall in prevalence; the size of the fall is disputed: [AIDS in Uganda](https://en.wikipedia.org/wiki/AIDS_in_Uganda).
- 10,400 dollars a year for patented triple therapy, 350 for the generic, February 2001: [MSF](https://www.doctorswithoutborders.org/latest/aids-triple-therapy-less-1-day).
- Adult prevalence in 2001, revised: [UNAIDS global report 2010, annex 1](https://www.unaids.org/globalreport/documents/20101123_GlobalReport_Annexes1.pdf).
- The treatment figures for Africa come from the task brief and were not checked again.
