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

**Hook for a mass campaign.** `cwp_food_campaign_shock` on the country, 0 to 40. This part sets it to 0 when missing and reads it; the campaign must set it, and set it back to 0 at the end. Forced collectivization is the first user ([collective-farms.md](collective-farms.md)). It counts at the next half-yearly check, or at once if the campaign calls `cwp_food_apply = yes` (country scope).

**With the mass campaign (`cwp_camp_`) in the same build.** The campaign lowers food security with its own modifier (`cwp_camp_procurement`) and reports its own famine, so it does not set the hook above: setting both would count one hunger twice. From its shortage stage on, and for two years after a campaign that cost lives, `cwp_food.1` stays silent (`cwp_camp_tells_of_famine`); while it runs no Food Imports arrive. A drought or a war during a campaign still adds its own shortfall.

**Hunger without a cause.** A state in famine with no shock gets Food Imports (+15% food security a step, up to four) after a year if it has under 2 million people, after three years otherwise. They last ten years; if hunger returns afterwards, the same step returns at the next check.

## 2. Choices and memory

**One event** (`cwp_food.1`, "Famine in Bihar"), 90 days after a shortfall of 20 points or more, if it has become a famine for 500,000 people or a tenth of the country. At most once in five years. It names the state, the cause and how the country handles its food. The relief decree is not an option, because it already has its own button.

| Option | Who sees it | Effect, two years | Memory |
|---|---|---|---|
| Lower the grain deliveries | states that collect the harvest | the 1.4 becomes 1; manufacturing throughput -5% | 2 |
| Buy food and ration it | everybody else | shortfall x 0.7; costs 5% of weekly revenue | 2 |
| Ask a named country for food | if a country can help | prestige -5%; if it agrees, shortfall x 0.6 | 2 |
| There is no famine | censorship or outlawed dissent, no elections | no cost; shortfall x 1.2; the AI stops giving relief for the shortfall | 4 |
| Leave it to the charities | where the press may report | radicals in the state | 3 |

**The donor** (`cwp_food.2`) is the largest economy that lives better than the country in famine, is not at war with it or on cold terms, has grain at no more than 10% over base price and passes the shared donor check (section 4). Allies in the same bloc come first. It pays 0.003 a week for each hungry person, at most 2% of its revenue, and gains 30 relations; refusing costs 15. If its money or its last free commitment has gone since the appeal, it can only decline, without a loss of relations. The asker gets a notification either way. Aid is a modifier and not a treaty, because nobody has tested whether script can start a goods transfer treaty.

**The AI.** Free elected countries choose relief or an appeal about 15 times in 16. A silenced state that collects the harvest denies the famine one time in three, or half the time if nobody can send food. A country in default rarely buys food. Donors accept 8 times in 10, or half the time if relations are below 0.

**Afterwards.** Births +15% for two years in the states that had the famine. The Rural Folk and the Intelligentsia lose the approval in the table, fading over ten years. A new ruler inherits half of what it was at first, fading over five.

**Vanilla's seven famine events** are hidden stubs (`events/famine_political_events.txt`, `events/major_famine_events.txt`).

## 3. Improved seed for peasant farms

Commercial farms have a high-yield method; peasant farms had none, and in nine runs China and India never put one farm level on improved seed.

Once the country has `green_revolution`, each state with peasant grain or rice farms gets `cwp_food_seed`, 0 to 100% of those farms, updated once a year:

| Situation | Points a year |
|---|---|
| water, market access of 75% or more, and chemicals neither short nor over 25% above base price | +5 |
| one of the three missing | +2 |
| two missing | 0 |
| at war with devastation over 50% | -5 |

At 100%: farm throughput +25%, food shortfall x 0.6, in proportion below that. Good conditions give 40% in eight years, about Asia's rice by 1980. "Water" is a river, delta or irrigated plain among the state traits (`cwp_food_seed_has_water`). The modifier's name says what is missing: "Improved Seed: Poor Market Access".

**Why +25% and not the draft's +50%.** Depeasantization-v2 is not coming, so freed labour has nowhere to go, and world grain already sells 25 to 36% under base price. The farms do not buy the chemicals; the price is only a condition.

**The modifier.** `building_subsistence_farm_throughput_add` is defined and used by vanilla. `building_subsistence_rice_farm_throughput_add` is on the engine's list of valid types but vanilla never defines it, so `common/modifier_type_definitions/cwp_food_modifier_types.txt` does. Orchards, pastures and fishing villages get nothing.

**Pass:** 30 to 50% of the peasant farms of India and South-East Asia on improved seed ten years after the technology; world grain no lower than 45% under base; no jump in peasant radicals.

## 4. Donors: one check for every appeal (`cwp_donor_*`)

Several systems ask a third country for money or grain. They share one book, so that together they cannot drain it. The library is `cwp_donor_*` (values, triggers, effects, one modifier, one monthly on_action); how to call it is at the top of `common/scripted_effects/cwp_donor_effects.txt`. Relations, camp, war and self-exclusion stay with the caller, so both superpowers can still court one recipient.

| Rule | Value |
|---|---|
| Can pay | not in default, debt under half the ceiling, no famine, a free slot, room under the cap |
| Cap on everything promised | 6% of weekly revenue (`cwp_donor_cap_share`): three grants of 2%, or one of 5% and little else |
| Open commitments | at most four |
| Appeals | at most two a year reach one donor; a country it refused may not ask it again for a year |
| A full donor | is passed over, so the next one in order takes it. One request is never split |

A commitment is three or four variables on the donor that expire with it, so a release that never comes cannot block anyone. The donor sees one modifier, Aid Promised Abroad, with the weekly sum; it is recounted monthly and at every booking. A recipient that no longer exists is dropped. A war between the two does not end the payment unless the calling system releases it.

**Joined here:** famine relief. **Joined by patch when the branches meet:** disaster relief, the mass campaign's grain appeal, the great dam's backer, the rescue loan after a default, the yearly grain gift (foreign debt) and help after a reactor accident. **Left out:** foreign loans and project aid (repaid, with their own lender limits), programs a great power starts itself (Marshall aid, economic aid pacts, arms to a client) and the East German credits, a bargain between two countries.

## Files

`cwp_donor_*` (section 4); `cwp_food_*` in `common/script_values`, `scripted_triggers`, `scripted_effects`, `on_actions`, `static_modifiers`, `modifier_type_definitions`, `customizable_localization`, `messages`; `events/cwp_food_events.txt`; `localization/english/cwp/economy/cwp_food_l_english.yml`; `localization/english/replace/interface/cwp_food_concepts_l_english.yml` (the vanilla Food Security concept plus a paragraph). Edited: `common/script_values/cwp_ai_decree_values.txt` (relief weight), `common/decrees/00_decree.txt` (relief may be enacted in a shortfall).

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
6. `event cwp_food.1` in a country with a famine: the text names a cause and a donor, no option overflows, and the title fits. Then the donor's `cwp_food.2` (the cost line shows the sum) and the two notifications. After accepting, the donor has Aid Promised Abroad with the same sum; it is gone a month after the two years.
7. `cwp_food_aid_received` and `cwp_food_famine_denied` have no effects of their own; check that their tooltips do not look broken.
8. No "unknown modifier type" line for `building_subsistence_rice_farm_throughput_add`. With `cwp_food_seed` at 100 in one wheat and one rice state, the grain output of the peasant farms rises by a quarter.
