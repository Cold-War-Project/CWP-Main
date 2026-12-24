# Economy overhaul: village health workers and disease outbreaks

Part of the [economy overhaul](economy-overhaul.md). **Nothing here has run in game.** The Medicines need is part D of that page. Not built: public hospitals, new health laws at the start, a pandemic, HIV.

## 1. Village Health Workers

`decree_cwp_village_health_workers` in `common/decrees/cwp_decrees.txt`.

| | |
|---|---|
| Needs | any health law except No Health System; `antibiotics` researched; peasants at least 50% of the state (it ends under 40%) |
| Effect | deaths -5%, the same as the Public Housing Program |
| Cost | 100 authority |

**Vaccination needs delivery.** `mass_vaccination` gave every owner -5% deaths at once. It now gives -2%; the other 3 points sit in the decree. The rule for health content is that it moves or withholds mortality cuts and does not add to them, because the released population curve was fitted with them. In one place the decree does add: a covered state has -7% with `mass_vaccination` (5% before), and -5% before that technology.

**World deaths.** The technology takes 3 points from everybody, the decree gives 5 points to the people it covers, so the two balance when it covers 60% of the world. Coverage will be far lower: the decree costs authority in each state, and countries without a health system (India and Nationalist China at the start) cannot use it. The most this can add is 3 points of mortality, about 0.3 to 0.5 deaths per 1,000 a year, or 1 to 2% fewer people in 1990. The test runs had 6.0-6.2 billion in 1990 against about 5.3 billion in history, so the error is on the right side. Rich countries have no peasant states and lose the 3 points for good.

**The AI.** `cwp_ai_decree_weight_village_health_workers`: 30 x (20 x the state's share of the country's people, between 0.5 and 2), so 15 to 60, and x1.5 under a welfare, egalitarian or socialist strategy. As for every other decree, the weight shrinks when little authority is free and is 0 when the country cannot pay.

A country short of authority drops it in `cwp_ai_withdraw_one_decree`.

- **Pass:** world population in 1990 within 2% of the baseline, India and Nationalist China no higher than the baseline +1%; at least a few poor countries with a health system run the decree in 1960-80; no more countries with negative authority than in the baseline.
- **Launch check:** the decree shows in the decree list of a peasant state (an Indonesian or Egyptian state after passing a health law), is greyed out with a readable reason in a country without a health system, and its icon and text fit. No error lines from `cwp_decrees.txt` or the new weight.

## 2. Disease outbreaks

`disease_outbreak` in `common/harvest_condition_types/00_harvest_condition_types.txt`. Vanilla's version is a crop blight that kills nobody, with extra rules for the 1840s, Ireland and Krakatoa. Those are gone, and the outbreak is now an epidemic.

- **Deaths:** +5% per point of intensity, so +15% to +35% (intensity 3 to 7), the same step as earthquakes. `medical_science` still cuts every effect by a fifth. Emergency Relief (-40% deaths) can be enacted in a state with an outbreak, as before.
- **Chance:** the base is unchanged (0.0008 a check) and multiplies by:

| Cause | x |
|---|---|
| No health system | 1.5 |
| Health system at level 1 or 2 | 1 |
| Health system at level 3 or more | 0.6 |
| `mass_vaccination` researched | 0.5 |
| Average living standard under 10 / 10 to 21 / 21 and over (new living standards scale) | 1.5 / 1 / 0.6 |

The worst case is 2.25 times the base, the best 0.18. In a state region split between countries the worst-served part counts. An outbreak also spreads to neighbouring regions, however healthy they are.

**Size (estimate).** An outbreak lasts 36 to 96 weeks. At intensity 5, in a state with 20 deaths per 1,000 a year, it costs about 5 lives per 1,000. If the game checks each region once in three months and an outbreak reaches about five regions, a region is ill about 2% of the time at the base chance, which adds about 0.5% to world deaths, and about 1% in the poorest countries. The draft counted the length in days and expected a tenth of this toll; if an outbreak proves too deadly, lower the 0.05 first.

The farm event that follows an outbreak (`natural_disaster_events.5`) spoke of a blight; its text now speaks of sick farmhands (`localization/english/replace/cwp_health_l_english.yml`).

- **Pass:** world population in 1990 within 2% of the baseline for both parts of this page together; outbreaks clearly rarer in Western Europe than in South Asia after 1960; no state loses more than 2% of its people to one outbreak.
- **Launch check:** `start_harvest_condition_with_params = { type = disease_outbreak intensity = 5 duration = 60 }` on one state region by console: the state's mortality tooltip shows about +20 to 25%, the harvest-condition tooltip shows the new text without overflow, and there are no error lines from the chance block (it runs in state region scope and reads owners through `any_scope_state`). After a year of observing, some outbreaks exist.

**Left in a shared file.** `common/on_actions/00_code_on_actions.txt` still sets `hungry_forties_var` when 15 European states have an outbreak (block "Potato Famine" in the monthly global pulse) and marks regions with `had_disease_outbreak_recently`. Nothing outside that file uses either any more, so both blocks can go.
