# Collective farms, state farms and household contracting

Part of the [economy overhaul](economy-overhaul.md). **Nothing here has run in game.** Keys start with `cwp_farm`.

Collectivized Agriculture used to farm exactly like Tenant Farmers. In the saves the peasant (subsistence) farms hold more than nine tenths of farm work everywhere: the USSR of 1950 has 95 million people on peasant farms and 0.3 million on commercial ones. So the farm organization sits in the peasant farms' land-law group (`pmg_serfdom_building_subsistence_*`, now shown as "Land Tenure"), and no new building is needed. The commercial farms a planned economy builds are already state-owned, paid in wages and mechanized; they are unchanged.

## The choice, per state

Both methods need the law. Every peasant farm under it starts as a collective farm (first valid method in the group), so the 1946 history is untouched. State farms also need `agricultural_mechanization`.

| Per level, base prices, a week | Tenants | Peasant Proprietorship | Collective farm | State farm | Contracted, at first | Contracted, for good |
|---|---:|---:|---:|---:|---:|---:|
| Workers | 25,000 | 25,000 | 25,000 | 20,000 | 25,000 | 25,000 |
| Output | 189 | 201 | 180 | 189 | 217 | 198 |
| Inputs (tools, fuel, chemicals 0.2 each) | 0 | 0 | 0 | 24 | 0 | 0 |
| Value added for 1,000 workers | 7.6 | 8.0 | 7.2 | 8.3 | 8.7 | 7.9 |
| Peasant income, a worker a year | 3 | 4 | 2.7 | 3 | 3.5 | 3.5 |
| State budget | 0 | 0 | +10 | -60 | +10 | +10 |

Peasant Proprietorship also moves 125 of its workers to farmers. Wet rice has 62,000 workers a level (state farm 50,000), so inputs are 0.5 each and the state farm costs 150; deliveries stay at 10, because crowded rice farmers have little left after eating. Output 810 / 822 / 770 / 810 / 932 / 850, value added for 1,000 workers 13.1 / 13.3 / 12.4 / 15.0 / 15.0 / 13.7.

For scale, the simple commercial wheat farm makes 300 with 3,000 workers, 100 for 1,000.

- **Collective farms** pay members what is left after deliveries (2.7) and work less hard (-5%). The deliveries are the state's gain. Share of revenue they would bring in the saves: the USSR 1% (38,000 a week from 3,800 staffed levels in 1950), Romania and Yugoslavia 5%, Vietnam 3%, China 11% in 1950 and 5% in 1958. Only the collapsed Nationalist China of 1950 would pass 11% (39%). The income ends with the law; the law text says so.
- **State farms** produce more with fewer hands but cost the budget. Fewer hands help only where land lies idle: there the same people work a quarter more farms. The USSR's farms are a third staffed, so they gain. Where every field is worked, as in China, they only put people out of work. Making the whole Soviet countryside state farms would cost about 325,000 a week with the lost deliveries, 7% of revenue in 1950. In poor countries it is out of reach: 45% of Romania's revenue in 1950, 195% of China's.
- **The income ceiling** ([subsistence](subsistence.md)) still applies. Where it cuts deeply (China, 13 steps) the lower income of collective farms and the higher income under contract mostly move the number of steps, not what peasants live on. There output and deliveries are the difference that remains.

## Collectivizing (`cwp_farm.1`)

Fires when the law passes in a country with more than 5% peasants. Countries that start with the law count as collectivized for ten years.

**Resistance**, 10 to 80: 20; +30 if peasants owned their land; +15 if the Rural Folk are in opposition; +15 if they disapprove, -15 if their approval is 5 or more; -5 from level 2 of the Land Reform institution, -15 from level 4.

| Option | Cost | Gain |
|---|---|---|
| Finish it within the year | three years of peasant farm output -0.4% and pastures -0.7% for each point; peasants radicalized 0.5% for each point; a food shock of half the points for two years, through `cwp_food_campaign_shock` | a week of state revenue at once; over in three years |
| Village by village | output -5% and bureaucracy -10% for six years | no famine, no radicals |

At resistance 20 the drive costs 8% for three years, at 80 it costs 32%, livestock 56%, and a shock of 40, the most the food model takes. The Soviet drive lost about a fifth of farm output and close to half the cattle by 1933. China's step-by-step years, 1952 to 1956, lost nothing measurable. The AI forces it a third to half of the time, never in an established democracy.

## Contracting (`cwp_farm_contract_decision`)

After five years. It adds the amendment `cwp_amendment_household_contracting` to the law: peasant farm output +10%, peasant income +30%, Rural Folk strength +25%, authority -10%, peasants' education access -5% and mortality +3%. A second +10% of output fades over eight years (`cwp_farm_first_harvests`; once a game, and gone if the law changes), and legitimacy is 5 lower for three years. The quota stays, so deliveries go on. It can be repealed like any amendment.

- **What it costs.** The communes lose the common income that paid for village clinics and schools (China's rural cooperative health care nearly vanished after 1980), and the state loses control. For good, a contracted farm makes slightly less than Peasant Proprietorship (198 against 201) and pays its peasants less (3.5 against 4). What it keeps is the deliveries and the way out without a breakup.

- **+20% at first** is Lin's estimate for China (*American Economic Review*, 1992): farm output rose 42% from 1978 to 1984, and just under half of that came from the change to household farming. The gain came once: grain harvests hardly grew from 1985 to 1988. So half of it fades.
- An amendment and not a method, because a production method cannot be locked behind a condition, and because it should carry a political price. An amendment and not a law, because the land stays collective.
- **AI weight** (`cwp_farm_contract_ai_value`): 3 while the plan is open to reform ([ai.md](ai.md), item 23), 3 outside a planned party-state, 1 after a famine.

## What the modifiers reach

The drives, the breakup and contracting use `building_group_bg_subsistence_agriculture_throughput_add` and `building_group_bg_subsistence_ranching_throughput_add` (types defined in `cwp_farm_modifier_types.txt`). `bg_agriculture` would also reach commercial farms and logging, which is its child in this mod.

The food shock of a forced drive is taken back in the month its two years end (monthly on_action).

## Leaving the law

Output falls at once and recovers over eight years (`cwp_farm_breakup`): 10%, plus up to 15% where farmland is plentiful, plus 10% outside a command economy, less 5% or 10% from level 2 or 4 of the Land Reform institution. Nothing after contracting, or with less than five years of collective farming. Russia lost about 40% of its farm output from 1990 to 1998, China and Vietnam nothing: land-rich, mechanized farming depended on suppliers and buyers that vanished (Rozelle and Swinnen, *Journal of Economic Literature*, 2004). The law change counts, not a date.

The historical percentages on this page are quoted from memory. Only the titles of the two papers were looked up, not the figures.

## No double counting

- **Law modifiers and institution** untouched. The worker ownership that the institution brings works alongside.
- **State grain collection** (factor 1.4 on food shortfalls) belongs to the law and is not repeated. The forced drive uses the campaign hook, never lowers another campaign's shock and takes back only its own.
- **Land reform years** count only after estates; collective farms never start or stop them. The breakup loss and the land reform loss cannot meet.
- **Improved seed** adds to these percentages as it does under any law.

## The AI

Once a year a collectivized AI country with debt under 10% and a surplus above 2% of revenue turns one state with half-empty farms into state farms, if the surplus is more than twice what that state would cost (`cwp_farm_state_farm_cost_value`: 85 a week for each staffed level, wet rice 196). In default, or in deficit with debt over 25% of the ceiling, it turns one back. The game's own AI must not choose state farms (`ai_value = -100000000` on both methods): in the run to 1960 it had turned every Soviet farm by 1950 and nearly every Yugoslav one by 1952.

## Launch checks

1. USSR, January 1946: all peasant farms run Collective Farms. If the game picked State Farms, or left "No Serfdom", mark `pm_cwp_collective_farm` as the default instead of relying on the order.
2. **The budget lines.** No vanilla method uses `country_tax_income_add` or `country_expenses_add` (gold mines use `country_minting_add` the same way). Read the Soviet budget: about +38,000. Switch one state: expenses rise by 60 a staffed level.
3. **Inputs on a peasant farm.** No other peasant farm buys goods. A state farm must buy its 0.2 of each and stay staffed.
4. **The AI's own method choice.** At base prices collective farms make more profit a level, so the game's AI may undo the yearly script. Count states with `pm_cwp_state_farm` in an observer save of 1960. The run to 1960 showed the opposite: all of them, chosen by the engine. After the repair: none, or states that flip back and forth, means the engine undoes the script's choice; harmless, but then the yearly rule does nothing.
5. `event cwp_farm.1`: tooltip fits; the numbers match the modifier applied.
6. Decision after five years: the amendment appears on the law with the modifiers. How often the AI takes it depends on how the engine reads the small weights: no more than one AI country in three within ten years without a famine or a reform.
7. The two new modifier types give no "unknown modifier type" line, and a contracted country's logging camps show no bonus.
8. Soviet living standards within 1 of the baseline, Soviet grain not dearer than its base price.

## Left out

- A one-off price for turning collectives into state farms: the game has none for a change of method. The running cost stands for it.
- A choice at decollectivization (divide the land or keep large farms), and virgin land campaigns that add arable land.
