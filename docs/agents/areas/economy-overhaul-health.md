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
