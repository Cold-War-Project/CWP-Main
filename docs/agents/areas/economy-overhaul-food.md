# Economy overhaul: food and famine

Part of the [economy overhaul](economy-overhaul.md). **Nothing here has run in game.** All sizes are in `common/script_values/cwp_food_values.txt`.

## 1. The food shortfall

The engine already turns low food security into deaths, lost births, radicals and the famine alert. It reads only shortages and prices, so a failed harvest or a war starved nobody, and the only famines in nine observer runs were decades-long ones in tiny states the market does not reach.

`shortfall = shock x exposure x response`, in points. One point is -1% food security in the state. Under 10 points nothing is applied; the most is 60. There are no scripted deaths.

| Part | Sizes |
|---|---|
| **Shock** (add) | failed harvest 15, or 25 in a second bad year; the owner is at war and devastation is over 50% 10; forced campaign up to 40; at most 60 |
| **Exposure** | 0.5, plus 0.5 x lack of farmland per person (`cwp_demog_land_lack`), plus 0.25 if peasants are over 60% of the state |
| **Response, worse** (multiply) | state grain collection (Collectivized Agriculture or Command Economy) 1.4; Outlawed Dissent or Censorship without elections 1.3; market access under 50% 1.3; Isolationism 1.2 |
| **Response, better** | elections with Right of Assembly or Protected Speech 0.5; Emergency Relief 0.6 |

A harvest fails when a drought, flood or locust swarm is stronger than 4 (they run from 2 to 6). War counts once, as a shock; the draft also counted it as a response.

| Case | Points |
|---|---|
| One bad year, crowded peasant democracy | 9: nothing |
| Second bad year, crowded peasants, censorship | 41: some starve |
| War alone, crowded peasants, censorship, poor roads | 21: hardship |
| War and a second bad year, the same people | 60: famine |
| Second bad year, room to spare, state collection, censorship | 34 |
| The same with Emergency Relief | 20 |

Four modifiers, one at a time, carry the cause in their name ("Food Shortfall: Failed Harvest and War"). Their text and the Food Security concept say what makes it better or worse. Above 30 points the state also gets -25% migration attraction.

**When it runs.** On the half-yearly country pulse, because a harvest condition lasts 36 to 104 weeks and a yearly check would miss many. A country with no failed harvest, war damage, campaign or famine stops after one look at its states. A decree enacted by the player counts at the next check, at most six months later; its own +5% food security and lower mortality work at once.

**The AI** gives Emergency Relief +300 weight in a state with 20 points or more, and keeps it while the shortfall lasts. The decree may be enacted in any state with a shortfall.

**Hook for a mass campaign.** `cwp_food_campaign_shock` on the country, 0 to 40. This part sets it to 0 when missing and reads it; the campaign must set it, and set it back to 0 at the end. It counts at the next half-yearly check, or at once if the campaign calls `cwp_food_apply = yes` (country scope).

**Hunger without a cause.** A state in famine with no shock gets Food Imports (+15% food security a step, up to four) after a year if it has under 2 million people, after three years otherwise. They last ten years; if hunger returns afterwards, the same step returns at the next check.

## Files

`cwp_food_*` in `common/script_values`, `scripted_triggers`, `scripted_effects`, `on_actions`, `static_modifiers`; `localization/english/cwp/economy/cwp_food_l_english.yml`; `localization/english/replace/interface/cwp_food_concepts_l_english.yml` (the vanilla Food Security concept plus a paragraph). Edited: `common/script_values/cwp_ai_decree_values.txt` (relief weight), `common/decrees/00_decree.txt` (relief may be enacted in a shortfall).

## Pass marks (observer runs, 1946-91)

| Measure | Pass |
|---|---|
| Excess famine deaths, world | 2-15M in the median run |
| Famines over 100,000 dead | 2-8 a run, not the same country every time |
| Famines in elected countries with a free press, over 5M people | at most one a run |
| A state in famine more than five years running | none |
| World population 1990 | within 1% of a run without this part |

Too many famines: lower `cwp_food_scale` first.

## Launch checks

1. **The normal food security of peasants.** Read the food security panel for a Chinese, an Indian and a Ukrainian state in 1946. If peasants sit near 100%, 60 points only just starve them; if they sit near 60%, 20 points do. Set `cwp_food_scale` from this.
2. **A negative `state_food_security_add`.** Nothing in vanilla uses one. Apply `cwp_food_shortfall_harvest` to a state with multiplier 60 and watch for the alert.
3. **The intensity test** (`any_harvest_condition` with `prev.owner`, as in vanilla's `disease_outbreak_level`): a state with a drought over 4 gets `cwp_food_bad`.
4. The state's modifier list and the Food Security concept show the new text without overflow.
5. Brunei, Bahrain and Qatar leave famine within three years.
