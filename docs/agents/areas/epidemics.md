# Area notes: epidemics (`cwp_ep_`)

Built 24 December 2026. **Untested in game.** Each part stands alone and can be taken out alone: its files carry its own prefix and nothing shared.

Rule of the area: the population curve ([population.md](population.md)) was fitted with the death cuts the mod already has. Epidemics add temporary deaths. Fighting them withholds those deaths. Nothing here gives a country that does everything right a permanent new cut.

A static modifier with `state_mortality_mult` on a country adds to the base death rate, so excess deaths = base deaths x points / 100. Base deaths a year by average standard of living (SoL), from `common/defines/cwp_defines.txt`: SoL 8: 4.2%, SoL 10: 3.4%, SoL 12: 2.6%, SoL 18 and above: 1.1%. The same points therefore kill about three times as many people in a poor country.

## Pandemic influenza (`cwp_ep_flu_`)

Files: `cwp_ep_flu*` in `common/scripted_effects` (the variable contract is in its header), `scripted_triggers`, `script_values`, `static_modifiers`, `on_actions`, `scripted_buttons`, `journal_entries`, `events/cwp_ep`, `localization/english/cwp/epidemics`.

**Emergence.** No date. A world-wide roll each month, once 8 years have passed since the last pandemic or the start: 0.4% a month, 0.6% when 10 countries have `jetliners`, 0.8% when 10 have `wide_body_jetliners`. The country is drawn among those with a livestock ranch, weighted by population. Severity is drawn: mild 75%, severe 18%, grave 7%.

**Spread.** Each month every country not yet reached rolls: 8% + 2% per month of the pandemic, +8 if it flies jetliners, +20 if a neighbour is infected, +15 if a member of its bloc or customs union is, half under closed borders, 90 at most. The pandemic ends when 18 months have passed and no country has a wave left.

**Waves.** 8 months each with one month between: mild 1, severe 2, grave 3 (26 months).

**Deaths.** Points = severity x (1 - 4% per health institution level, 30% at most) x 0.8 with `antibiotics` x 0.7 with schools and borders closed x 0.4 with vaccine, rounded, at least 1. Each point is +1% mortality and -0.1% throughput. For SoL 10 (0.281% deaths a month):

| Severity | Points | Deaths without any care, SoL 10 | Model |
|---|---|---|---|
| Mild | 4 | 0.281 x 4% x 8 months = 0.09% | 1957-59: 0.04% of the world, 1.1 million (0.7 to 1.5; by other methods up to 2.1); 1968: about 1 million, 0.03% |
| Severe | 8 | 0.281 x 8% x 16 = 0.36% | COVID-19, 2020-21: 14.9 million excess deaths (13.3 to 16.6), 0.19% of the world |
| Grave | 50 | 0.281 x 50% x 24 = 3.4% | 1918: at least 50 million, about 2.8% of the world |

**Choices.** Close schools and borders (a stance: -3% throughput, -5% authority, 30% fewer deaths). Order a vaccine (`mass_vaccination` and a pharmaceutical industry; 5% of revenue for a year; ready in 6 months, 3 with `mrna_therapeutics`; 60% fewer deaths). It can be ordered only while it still helps: up to month 1 of a mild epidemic, 10 of a severe and 19 of a grave one, 3 months later with mRNA (`cwp_ep_flu_last_order_month`: ordered in month m, it protects from month m + 7, or m + 4). In a mild pandemic that covers only the end of the single wave, so the AI orders only from severity 2. Give vaccine away once: to the bloc (+20 relations each) or to the 10 most populous poor countries (+10 each, +5% prestige for 5 years).

**Who sees it.** Players and countries of minor power rank or above get the entry and one event at the start. All others take the same deaths and close by a weighted roll (40% severe, 70% grave). A country born in a civil war that inherits the modifiers but not the variables loses them at its next monthly pulse, or when the pandemic ends (`cwp_ep_flu_drop_orphans`). There is no event at the end: the entry's conclusion says how it ended.

**Endings** (`ep_influenza`): `vaccinated` (+3 legitimacy for 5 years), `passed`, `heavy_toll` (0.2% or more of the people dead: -5 legitimacy for 5 years).

**Simulation** (throwaway script, 2,000 runs of a century, 140 countries, the rules above, assumed AI choices):

| Measure | Result |
|---|---|
| Pandemics in a century | mean 4.4; 3 to 6 in 93% of runs (real 1946-2026: 1957, 1968, 2009, 2020 and the small one of 1977) |
| Deaths, mild | 1.9 / 3.1 / 3.7 million (10th percentile, median, 90th) |
| Deaths, severe | 6 / 10 / 12 million |
| Deaths, grave | 49 / 83 / 96 million |
| Endings, entries concluded | passed 77%, vaccinated 15%, heavy toll 8% |

**Hospital coverage.** The health branch adds a state script value `cwp_hl_coverage` (0 to 1). It is not referenced, because an undefined name is an error. When both have landed, replace the block `multiply = { value = "institution_investment_level(institution_health_system)" ... }` in `cwp_ep_flu_toll_value` with:

`multiply = { value = 1 subtract = { value = capital.cwp_hl_coverage multiply = 0.3 } }`

**Launch must check:** the monthly roll and `random_country` with `weight`; `"institution_investment_level(institution_health_system)"` for a country with no health law (expected 0); that `state_mortality_mult` on a country reaches its states; population lost against the estimate in the status line; the last month to order in the vaccine button's tooltip; the entry's four buttons and status line for overflow; that several months of 0.4% rolls inside `random_list` with weights of 992 to 996 behave.

**Console:** `event cwp_ep_flu.90 TAG` mild, `.91` severe, `.92` grave (starts in TAG), `.93` vaccine ready now, `.94` last wave passes now.

**Sources:** [Viboud and others 2016, deaths in the 1957 pandemic](https://pmc.ncbi.nlm.nih.gov/articles/PMC4747626); [CDC on 1968](https://archive.cdc.gov/www_cdc_gov/flu/pandemic-resources/1968-pandemic.html); [CDC on 1918](https://archive.cdc.gov/www_cdc_gov/flu/pandemic-resources/1918-pandemic-h1n1.html); [WHO on COVID-19 excess deaths](https://www.who.int/news/item/05-05-2022-14.9-million-excess-deaths-were-associated-with-the-COVID-19-pandemic-in-2020-and-2021).
