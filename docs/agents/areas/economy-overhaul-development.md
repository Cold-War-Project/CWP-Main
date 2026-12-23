# Economy overhaul: development strategies, land reform, commodity swings

Part of the [economy overhaul](economy-overhaul.md). **Nothing here has run in game.** One commit per section. Section C needs section A for its notifications to dependent countries.

## A. Development strategies

A strategy is a reading of choices a country has already made. Once a year `cwp_dev_strategy_update` reads tariffs, subventions, schools and exports, names the strategy and applies one modifier. There is no button and no journal entry. The first match counts:

| Strategy | Conditions | Effect |
|---|---|---|
| **Export-led industrialization** | export subvention on 3 or more manufactures that are exported; those goods at least 30% of manufactured exports; Schools at level 2; no Isolationism; manufactures at least 30% of exports | factory throughput +5%, technology spread +10% |
| **Import substitution** | import tariff of 20% or more on 3 or more manufactures that are both made at home and imported; some exports; manufactures at most 30% of exports | factory throughput +10% for 10 years, then one point less a year, down to -5% |
| **Primary-commodity dependence** | one raw good is 50% of exports (45% to stay so); exports at least 5% of GDP | a label with the name of the good, no effect |

- **No restart.** `cwp_dev_isi_years` counts the years of import substitution and is never reset. Years without it do not count.
- **"20% or more"** follows from the tariff ceiling: "high" counts while agreements have taken at most 40 points off it, "maximum" up to 60 points (`cwp_trade_ceiling_cut_value`). A country that signs six rounds therefore leaves import substitution at "high".
- **The 30% test on import substitution** is not in the draft. Without it the USA could take +10% factory output for three tariffs. With it the strategy belongs to countries that export raw goods, which is what it was.
- **Free conditions are closed:** subventions count only on goods that are exported, tariffs only on goods that are produced.

**What script can read** (all documented in the reference; the first two have no use in vanilla script):

| Reading | How |
|---|---|
| Tariff and subvention level of a good | `import_tariff_level`, `export_tariff_level` on the state goods of the capital. `has_any_subventions_on` and `has_any_tariffs_on` (country) do not tell import from export. |
| Exports of a good | `market_goods_exports` of the market. There is no value per country: `state_exports` takes a good only as a comparison. In a shared market a country gets the part that its production is of the market's. |
| Value | `base_price` of the good, so a price fall does not change the reading. |
| Exports as a share of GDP | weekly exports x 52 / `gdp` |

The market owner sets the tariffs of the whole market, so only market owners can have the first two strategies. Goods moved by treaty are not counted. Raw goods, manufactures and the goods that count only in the total are the three lists in `cwp_dev_strategy_update`; a new good needs a line there, and a raw one also a `cwp_dev_dependence_<good>` modifier with its text.

**Where a player learns of it:** a notification when the reading changes, the modifier texts, and one paragraph in the Tariffs and Subventions concepts.

**The AI rarely qualifies.** It leaves tariffs on "none" or "low" and does not use export subventions. Needed in the AI's tariff choice, not built:

- "high" import tariffs on 3 to 5 manufactures it makes, for a country under Protectionism or Mercantilism with raw exports, `cwp_dev_isi_years` under 12 and a ceiling cut of at most 40;
- "low" export subventions on 3 manufactures it exports, for a solvent country with Schools at level 2, manufactures at 30% of exports, or after 12 years of import substitution;
- back to "low" after 12 years of import substitution.

`common/ai_strategies` has no weight for tariff levels in use here; the effects `set_import_tariff_level` and `set_export_tariff_level` in a yearly AI pulse would do it.

**Files:** `cwp_dev_strategy_*` in `common/` (on_actions, scripted_effects, scripted_triggers, script_values, static_modifiers, messages), `localization/english/cwp/economy/cwp_dev_strategy_l_english.yml`, `localization/english/replace/interface/cwp_dev_concepts_l_english.yml`.

**Pass:** dependence named in 20 to 45 countries at any date to 1990 (22 to 40 of the larger exporters were in the test saves); no country changes its reading more than 5 times in 20 years.

**Launch checks**

1. Set export subventions on three manufactures as a country that exports them, and "high" tariffs on three as Brazil or India. After the next yearly pulse the modifiers appear, with +5% and +10%.
2. `cwp_dev_exports` in effect: Cuba or Venezuela is named dependent on sugar or oil in 1947. If nobody is, `market_goods_exports` or `base_price` does not give the units assumed here. The section then does nothing.
3. A satellite in the Soviet market and a colony in the British one get no strategy but may be dependent.
4. The two concept texts, the three notifications and the empty dependence modifier look right (screenshots).
5. No slower yearly tick: 56 goods a country, and one pass over its states for each exported good in a shared market.

## B. The payoff of land reform

When Peasant Proprietorship or Homesteading replaces serfdom, manorialism, tenant farming or latifundia:

| Land Reform institution | Years 1-5 | Years 6-15 |
|---|---|---|
| none | farm throughput -10% | nothing |
| level 1 | -5% | nothing |
| level 2 | nothing | nothing |
| level 3 or more | +5% | +5% |

- **Once a country.** `cwp_land_reform_years` counts the years of owner farming after the first reform and is never reset, so switching laws back and forth neither repeats the loss nor restarts the gain. Countries that start with owner farming, and a move from commercial or collective farming, are not touched.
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
