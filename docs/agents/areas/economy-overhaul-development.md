# Economy overhaul: development strategies, land reform, commodity swings

Part of the [economy overhaul](economy-overhaul.md). **Nothing here has run in game.** One commit per section. Section C needs section A for its notifications to dependent countries.

## A. Development strategies

A strategy is a reading of choices a country has already made. Once a year `cwp_dev_strategy_update` reads tariffs, subventions, schools and exports, names the strategy and applies one modifier. There is no button and no journal entry. A country has one strategy at a time: the first match in this order counts, choices before endowments:

| Strategy | Conditions | Effect |
|---|---|---|
| **Planned economy** | Command Economy | heavy industry throughput +5%, light industry -5%; neither once the Five-Year Plan gives priority to consumer goods |
| **Export-led industrialization** | export subvention on 3 or more manufactures that are exported; those goods at least 30% of manufactured exports; Schools at level 2; no Isolationism; manufactures at least 30% of exports (25% to stay so) | factory throughput +5%, technology spread +10% |
| **Import substitution** | import tariff above 20% on 3 or more manufactures that are made at home and not sold abroad on balance; some exports; manufactures at most 30% of exports (40% to stay so) | factory throughput +10% for 10 years, then one point less a year, down to -5% |
| **Oil state** | crude, gas and fuel are 50% of exports (45% to stay so); exports at least 5% of GDP; its market sells at least as much crude as it buys | minting +20%, authority +5%, factory throughput -5%; in a price slump minting -10%, authority -5%, loan interest +15%, factory throughput -5% |
| **Laissez-faire** | the law; fewer than 3 manufactures behind a tariff above 20%, fewer than 3 exported ones with a subvention | capitalists' investment efficiency +10%, radicals and loyalists from living standard changes +10% |
| **Primary-commodity dependence** | one raw good is 50% of exports (45% to stay so); exports at least 5% of GDP | a label with the name of the good, no effect |

- **No restart.** `cwp_dev_isi_years` counts the years of import substitution and is never reset. Years without it do not count.
- **"Above 20%"** follows from the tariff ceiling (80%). "Low" is a quarter of it, exactly 20%, and does not count. "High" counts while agreements have taken less than 40 points off, "maximum" while less than 60 (`cwp_trade_ceiling_cut_value`). A country that signs five rounds therefore leaves import substitution at "high".
- **Imports are not required.** The first version counted only goods that are still imported, so a tariff that worked ended its own strategy.
- **The 30% test on import substitution** is not in the draft. Without it the USA could take +10% factory output for three tariffs. With it the strategy belongs to countries that export raw goods, which is what it was.
- **Free conditions are closed:** subventions count only on goods that are exported, tariffs only on goods that are produced and not exported on balance.

### Who would have which strategy

The rules laid over the saves, countries by GDP. The tariffs and subventions in the saves are the game AI's, so the first two rows show whom **our AI would choose them for**; the reading follows a year later.

| Strategy | January 1950 (5a096d598) | February 1958 (5a096d598) | June 1970 (a8a767bc6) |
|---|---|---|---|
| Planned | 6: USSR, East Germany, Yugoslavia, North Korea, Albania, Mongolia | 13: USSR, East Germany, Hungary, Romania, Bulgaria, Cuba, ... | 8: USSR, Poland, Hungary, Yugoslavia, ... |
| Export-led | 9: France, Italy, Netherlands, Mexico, Colombia, Czechoslovakia, Denmark, Norway, Ireland | 7: France, Czechoslovakia, Colombia, Norway, Finland, Ireland, Syria | 6: Japan, Switzerland, Sweden, South Korea, Ireland, Finland |
| Import substitution | 7: India, Brazil, Spain, Portugal, Pakistan, Guatemala, Vietnam | 16: Japan, Italy, Brazil, Spain, Turkey, Belgium, Indonesia, Pakistan, ... | 18: Italy, India, Spain, Colombia, Turkey, Indonesia, Portugal, ... |
| Oil state | 1: Venezuela | 1: Iraq | 2: Angola, West Papua (tags OVM, WPP) |
| Laissez-faire | 9: Chile, Tunisia, Singapore and small countries | 6: Chile, Sudan and small countries | 4: Singapore, Hong Kong, Macau, Malta |
| Dependence | 14 | 22, India (grain) the largest | 9 |

- **Rough.** Exports are those of the country's own states, so subjects and bloc members are blurred. A save doesn't hold the years already spent on protection, so the 1970 column overstates import substitution: countries that began in the 1940s and 50s would have stopped by then.
- **No tag is read.** India and Brazil protect because they are large and sell raw goods; South Korea starts as a tobacco exporter and turns export-led when it is schooled and sells manufactures.
- **Oil states are few** because crude is seldom half of a country's exports while the game's Gulf fields are small: Iraq sells 46% oil in 1950. In 1980 it would be Iran, Venezuela and one more, in 1991 six. By 1958 Venezuela has industrialists in government and protects its factories instead.

### Planned economy

- **The law decides alone**, so it comes first: a planner's tariffs say nothing.
- **What is not doubled.** The [Five-Year Plan](economy-overhaul-five-year-plan.md) steers which plants are ordered and has no output effect, the [planning burden](economy-overhaul-planning.md) charges bureaucracy, and the law gives faster construction. This is the only effect on output. It adds no net gain: 5% for steel, machinery and chemicals against 5% for food, clothing and light arms.
- **The plan's priority matters now.** Consumer goods first removes both sides at the next yearly reading. AI planners choose it when their treasury has been idle for a year.

### Laissez-faire

- **The conditions mirror the first two strategies**, three goods each, so a laissez-faire country that protects or subsidizes three manufactures loses the strategy and, if it meets the other conditions, takes the other one.
- **Sizes.** The Laissez-Faire institution gives +5% investment efficiency a level, 25% at most, so +10% is worth two levels. The +10% on radicals and loyalists is what the mod's lobbying law gives; labor laws range from -10% to +15%. It works both ways, so a boom also wins more support.
- **An oil state stays an oil state** under this law, because the budget lives on oil whatever the law says.

### Oil state

- **It replaces two labels.** Dependence on oil or on gas was a name without effect; both are now the oil state, and the two `cwp_dev_dependence_` modifiers are gone. `cwp_dev_main_export` is still set.
- **Not the cartel's test.** The cartel asks how large the oil surplus is in GDP ([oil](economy-overhaul-oil.md), section 3), this asks what the country exports. The cartel gives no modifier to its members for living off oil, and a concession's payment is money from the investor, so nothing is paid twice.
- **Minting** stands in for royalties, which the budget has no line for. It was 18-42% of Venezuela's revenue, 8-26% of Iraq's and 13-15% of Iran's in the saves of 1950 and 1958 and the older run's 1980, so +20% is worth 2-8% of revenue and the slump costs another 1-4%. The technologies give +10% each.
- **Factories -5%** is the "Dutch disease", as large as the gain of an export-led country.
- **The price slump** compares crude in the country's own market with its average of recent years, not with the base price: an exporter's crude is always cheap at home. World crude fell from 83% of base in 1950 to 69% in 1958 in the combined run, and hardly moved within the last four years of any save, so a slump should be rare.
- **The way out** is a choice: import substitution or an export drive goes first in the order, as Venezuela's "sowing the oil" (*sembrar el petróleo*, 1936) proposed.

**What script can read** (all documented in the reference; the first two have no use in vanilla script):

| Reading | How |
|---|---|
| Tariff and subvention level of a good | `import_tariff_level`, `export_tariff_level` on the state goods of the capital. `has_any_subventions_on` and `has_any_tariffs_on` (country) do not tell import from export. |
| Exports of a good | `market_goods_exports` of the market. There is no value per country: `state_exports` takes a good only as a comparison. In a shared market a country gets the part that its production is of the market's. |
| Value | `base_price` of the good, so a price fall does not change the reading. |
| Exports as a share of GDP | weekly exports x 52 / `gdp` |

The market owner sets the tariffs of the whole market, so only market owners can have the export-led and import substitution strategies. Goods moved by treaty are not counted. Raw goods, manufactures and the goods that count only in the total are the three lists in `cwp_dev_strategy_update`; a new good needs a line there, and a raw one also a `cwp_dev_dependence_<good>` modifier with its text.

**Where a player learns of it:** a notification when the reading changes (and when an oil state's price slumps), the modifier texts, the concept *Development Strategies* (`common/game_concepts/cwp_dev_concepts.txt`), and one paragraph in the Tariffs and Subventions concepts.

### How the AI chooses tariffs and export support

**What the game's own AI does.** No define, strategy weight or document describes it, so this is read from the saves (goods stance and tariff level of every good in 139 countries, 1950 and 1958):

| Stance of the AI's strategy (`goods_stances`) | Imports | Exports |
|---|---|---|
| wants_high_supply | none or low subvention | low tariff; high if the country has little of a capped resource left |
| wants_export | low tariff | low subvention while the good is not sold abroad, low tariff or none once it is |
| neutral | low tariff | low tariff |

- It moves one step at a time, looks again about once a week, and **puts a level back** when the stance that called for it is gone: of 73 subventions on goods whose stance turned neutral between the two saves, 71 were gone in the second.
- It sets no import tariff above "low" (2 goods in seven saves). Under Free Trade and Isolationism it changes nothing.
- So no country could reach import substitution, and none was export-led: of 250 export subventions in 1950, 2 were on a good that the country exported (1980: 3 of 295).

**How ours lives with it.** `cwp_ai_trade_*` chooses a plan once a year and sets only the goods of that plan, a few materials and, when it is scarce, food. All other goods stay with the game's AI. Because that AI will put a "high" tariff back to "low", a monthly pulse sets again what has slipped. How long a level survives is unknown; `TARIFF_LEVEL_COOLDOWN_MONTHS` (3) suggests most of the year.

| Choice | Who | What it sets | How long |
|---|---|---|---|
| **Protect** | market owner under Protectionism or Mercantilism, outside the 15 richest per head, manufactures at most 30% of exports, score of 25 | "high" (or "maximum") import tariff on up to 5 manufactures: consumer goods it makes for at least a quarter of its imports, then factory materials it makes twice as much of as it imports | at least 8 years; ends after 12 years of protection, 18 with industrialists or unions in government |
| **Export** | same laws and rank, Schools at level 2, literacy 50%, debt under half of the limit, manufactures 30% of exports (15% once protection is worn out), estate owners not governing alone | "low" export subvention on 5 manufactured exports, the largest first | at least 8 years; ends at debt of 75% of the limit or among the 10 richest |
| **Export duty** | debt of 40% of the limit, one raw good is half of exports | "high" export tariff on it, never on grain, meat or fruit | 5 years, or until debt is under 20% |
| **Food relief** | famine, or grain 25% above base at home | no import tariff and no export subvention on grain, meat, fruit and groceries | 2 years after the last bad month |

- **The score for protection** (`cwp_ai_trade_protection_score`): Protectionism 20, Mercantilism 10; people over 5, 20 or 50 million 10, 20, 30; main export at least 25% under base price 10; industrialists or unions in government 10 each; petty bourgeoisie, intelligentsia, armed forces 5 each; landowners or rural folk -10 each; an oil state -15, because oil pays for the imports. Large countries can therefore try import substitution and small ones rarely, and a land reform or a new cabinet changes the answer. No tag is read.
- **Both plans let foreign tools, engines, chemicals, steel and electronics in free** while more is imported than made at home, unless the export duty runs or debt is at 40% of the limit. Food relief also stops the export plan's subvention on groceries.
- **No flipping:** 8 years a plan, 3 years between plans, and protection never starts again once worn out.
- **Promises:** nothing is set on a good that a *No Tariffs* or *No Subventions* article covers. Tariff rounds lower the ceiling; at a cut of 60 points protection ends. Members of a customs union, Command Economy and Laissez-Faire have no plan.
- **Left alone on purpose:** `common/ai_strategies`. A `wants_export` stance on manufactures would not do: the subvention goes as soon as the good sells, and the stance also steers what the AI builds.

**The static check** is not in the repository: a script that reads each country's laws, exports, production and cabinet from the saves and applies the rules above.

**Files:** `cwp_dev_strategy_*` in `common/` (on_actions, scripted_effects, scripted_triggers, script_values, static_modifiers, messages), the AI's choice in `cwp_ai_trade_*` (on_actions, scripted_effects, scripted_triggers, script_values); `localization/english/cwp/economy/cwp_dev_strategy_l_english.yml`, `localization/english/replace/interface/cwp_dev_concepts_l_english.yml`.

**Pass:** dependence or oil state named in 10 to 35 countries at any date to 1990; import substitution in 5 to 20 to 1965 and fewer afterwards; export-led in 3 to 12; no country changes its reading more than 5 times in 20 years.

**Launch checks**

1. Set export subventions on three manufactures as a country that exports them, and "high" tariffs on three as Brazil or India. After the next yearly pulse the modifiers appear, with +5% and +10%.
2. `cwp_dev_exports` in effect: Cuba or Venezuela is named dependent on sugar or oil in 1947. If nobody is, `market_goods_exports` or `base_price` does not give the units assumed here. The section then does nothing.
3. A satellite in the Soviet market and a colony in the British one get no strategy but may be dependent.
4. The two concept texts, the notifications and the empty dependence modifier look right (screenshots).
5. No slower yearly tick: 56 goods a country, and one pass over its states for each exported good in a shared market.
6. Oil state: Iraq or Iran shows "Oil State" after a January. Give its market a glut of crude and the slump follows the next January, with a notification. `cwp_dev_oil_average` in the save is about 0.5 to 1; exactly 1 every year means `market_goods_pricier` and `market_goods_cheaper` do not work as values.
7. Planned economy: the USSR has "Planned Economy: Heavy Industry First" after January 1947. Choose consumer goods in the Five-Year Plan and it is replaced the next January. Soviet living standards and food output stay within 5% of the baseline.
8. Laissez-faire: Chile in 1946 or Singapore shows "Laissez-Faire" after a January. Set three import tariffs to "high" and it goes at the next.
9. The AI's choice, observer run to 1950: no error naming `cwp_ai_trade_`. A save holds `cwp_ai_trade_plan` for 10 to 25 countries, Brazil or India usually among those that protect, and in several monthly saves their goods stand at `high_tariffs`. If they mostly stand at `low_tariffs`, the game's AI wins between our pulses and the reading will flicker.

## B. The payoff of land reform

When Peasant Proprietorship or Homesteading replaces serfdom, manorialism, tenant farming or latifundia:

| Land Reform institution | Years 1-5 | Years 6-15 |
|---|---|---|
| none | farm throughput -10% | nothing |
| level 1 | -5% | nothing |
| level 2 | nothing | nothing |
| level 3 or more | +5% | +5% |

- **Once a country.** `cwp_land_reform_years` counts the years of owner farming after the first reform and is never reset, so switching laws back and forth neither repeats the loss nor restarts the gain. Countries that start with owner farming, and a move from commercial or collective farming, are not touched. Leaving collective farms has its own losses ([collective-farms.md](collective-farms.md)).
- **No double count with improved seed** ([food](economy-overhaul-food.md), section 3). The draft gave +5% for each level from the third. Here it is +5% in all, because the seed's +25% already stands for chemicals and advice. Together they reach +30% on peasant grain farms.
- `building_group_bg_agriculture_throughput_add` covers farms, peasant farms, ranches and logging camps, and not plantations. Peasant farms are included on purpose: the new owners are peasants.
- The old law is recorded in `cwp_land_had_estates` when an enactment starts and once a year, as in `cwp_ig_ideology_on_actions.txt`.
- The rule stands in the text of the Land Reform institution, so a player can read it before the law passes.
- **Files:** `cwp_land_reform_*` in `common/` (on_actions, scripted_effects, scripted_triggers, script_values, static_modifiers), `localization/english/cwp/economy/cwp_land_reform_l_english.yml`; one text in `cwp_institutions_l_english.yml`.
- **Pass:** no famine within five years of a reform that has no other cause; at least a third of AI reforms reach level 2 within five years. If fewer do, the AI needs weight on the institution after a reform.
- **Launch checks:** enact Peasant Proprietorship from Tenant Farmers with the institution at 0, then set it to 1, 2 and 3 and read the modifier after each yearly pulse. Enact Latifundias again: the modifier goes at once.

## C. Commodity swings

Once a year one export good is drawn at random (`cwp_commodity_yearly`). Its **three largest producers** (`goods_production_rank`) get a modifier for a year that names the cause:

| Goods | Shortfall, 60% | Glut, 40% |
|---|---|---|
| coffee, tea, sugar, tobacco, bananas, cotton | "Frost and Plant Disease", plantation throughput -30% | "Bumper Crop", +15% |
| copper, bauxite, base metals, iron, ferroalloys | "Strikes and Mine Accidents", mine throughput -20% | "New Mines Opened", +10% |

- Other producers and all buyers feel only the price. A good rests five years after its swing and needs a market that exports 100 units or more.
- **Notifications** go only to players who own one of the three producers, and to players whose country depends on the good (`cwp_dev_main_export`, section A). There is no event, because there is nothing to choose.
- **Left out on purpose:** grain, rice and meat (a shock alone must not cause a famine), oil, gas and coal (the oil part has the cartel), and uranium, lithium and rare earths (too few producers).
- **Smaller than the draft for mines** (-20% and +10% in place of -30% and +15%), because steel depends on them.
- **Files:** `cwp_commodity_*` in `common/` (on_actions, scripted_effects, scripted_triggers, static_modifiers, messages), `localization/english/cwp/economy/cwp_commodity_l_english.yml`.
- **Pass:** the world price of the good moves at least 10% within the year for crops and 5% for ores; no famine and no default caused by a swing alone. If prices move less, raise the crop sizes first.
- **Launch checks:** after a yearly pulse exactly three countries, or fewer if one has no such building, hold the same `cwp_commodity_*` modifier; it is gone a year later. The quoted trigger with a macro argument, `"goods_production_rank(g:$GOOD$)"`, gives no parse error. Play Brazil or Cuba until a notification appears and check that it names the good.

The content checker reports `cwp_commodity_*` and `cwp_dev_dependence_*` as unused, and `cwp_commodity_$GOOD$_$SWING$` and `cwp_dev_dependence_$GOOD$` as undefined. The names are built from macro arguments; every combination exists.
