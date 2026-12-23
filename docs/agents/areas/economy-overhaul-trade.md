# Economy overhaul: trade agreements

Part of the economy overhaul of 23 December 2026 ([economy-overhaul.md](economy-overhaul.md)). **Nothing here has run in game.** One commit per section, so each can be taken or left.

**One rule:** an agreement lowers the ceiling that the trade law sets on import tariffs. The player still sets each good's tariff on the normal screen, where "low", "high" and "maximum" are 25%, 50% and 100% of the ceiling.

## A. Tariff ceilings and tariff rounds

**Why.** In observer runs the same countries kept the same trade law for 45 years and tariff income stayed at 4 to 5% of trade from 1948 to 1991. In history average tariffs fell from about 22% in 1947 to about 4% after the eighth round.

| | Import ceiling (Protectionism, Mercantilism) | "Low" then means |
|---|---|---|
| No agreement | 80% (50% before) | 20% |
| Each round signed | -8 points | -2 points |
| Five rounds | 40% | 10% |
| Eight rounds, the most a country can sign | 16% | 4% |

Free Trade and Isolationism have no import ceiling, so nothing is cut there and the ceiling cannot go below zero (`cwp_trade_ceiling_cut_value`). Every signed round also gives +2% export advantage: the engine has no tariff per partner, so this stands for the concessions that outsiders do not get.

**How a round runs** (`cwp_trade_yearly_world`, once a year):

1. *Opening.* No round is open or cooling down, and market economies that can still sign hold at least half of the world's production. If communism wins the world, the rounds stop.
2. *Sponsor.* The largest eligible economy (major power or higher, no command economy, at peace, not in default) is asked by `cwp_trade.1`. Calling the conference costs 10% of influence for a year. After a refusal it is not asked for five years, and the next largest is asked the year after.
3. *Invitations.* Every self-governing country (dominions included) without Isolationism gets `cwp_trade.2`: sign, sign and aid the producers who lose (2% of revenue for a year), or stand aside. A newcomer that signs joins. No separate accession is needed.
4. *Result*, at the next yearly pulse, with a notification to players. The founding round needs three signatories with 50% of the world's production. Later rounds need 66% of the members' production (newcomers who sign count too). Success: five years until the next round. Failure: three.

**Who refuses** (AI weights): command economies and the Eastern camp when the other camp calls, high unemployment, industrialists or unions in the cabinet of a country with weak industry, poor relations with the sponsor, states in default. Reliance on tariff income is not weighed: no trigger reads it.

**Leaving.** Enacting Isolationism ends membership. `cwp_trade_withdraw_decision` does the same by choice. A country that returns starts from zero.

**Variables for an organizations screen.** Membership is the country variable `cwp_io_member_gatt`. The names follow the template in [intl-orgs.md](intl-orgs.md) with `ORG = gatt` and `PROP = gatt_round`: `cwp_io_gatt_round_open`, `cwp_io_gatt_round_cooldown`, `cwp_io_vote_gatt_round` (`flag:yes` / `flag:no`). Also `cwp_trade_rounds_signed` (country), `cwp_trade_rounds_held` and `cwp_trade_round_share` (global).

Files: `cwp_trade_*` under `common/` (static_modifiers, script_values, scripted_triggers, scripted_effects, on_actions, decisions, messages), `events/cwp_trade/`, `localization/english/cwp/economy/cwp_trade_l_english.yml`; the two ceilings in `common/laws/00_trade_policy.txt`.

**Pass** (three observer runs to 1991 against a baseline):

| | Now | Pass |
|---|---|---|
| Tariff income, % of exports plus imports, 1948 | 4.5 | 6-9 |
| The same, 1991 | 3.9 | 1.5-3, and below 1948 in every run |
| Rounds concluded by 1991 | none | 5-8 in the median run, not equal in all three |
| World exports, % of GDP, 1948 / 1991 | 17.5 / 31 | 14-18 / 27-35 |

GDP per head of the USA, Japan, Germany, India and Brazil within 5% of the baseline in 1970. No country loses more than 5% of its revenue in one year from a round. If too few rounds pass, raise the base weight of `cwp_trade.2.a`; if the rounds come too fast, lengthen the cooldown.

**Launch checks**

- `event cwp_trade.1` as the USA in 1947: both events show their text and tooltips without overflow (screenshots), and the result comes at the next yearly pulse.
- The modifier "Trade Agreements" with a multiplier of 8 lowers the maximum import tariff from 80% to 72% in a tariff tooltip. This is the main engine assumption: a negative country-level `state_tariff_import_add` adds to the law's.
- Changing to Free Trade removes the modifier, and Isolationism ends membership.
- Whether the AI changes its tariff levels when the ceiling moves.
- Poor countries in the late 1940s: the higher ceiling makes imports at "low" dearer (20% against 12.5%).

## B. Customs unions

The common market (`cwp_eur_ec_stage` 2) gave its members +5% factory and farm output, and no tariff was involved. Now:

- **-20 points on the import tariff ceiling**, on top of the rounds and never below zero. A founder that signed two rounds has a ceiling of 44%.
- **+5% export advantage** stays, as the stand-in for the members' preference for each other. Rural folk approval stays, for the common farm policy.
- The +5% factory and farm output are gone.
- The coal and steel stage is unchanged: a pool of two industries, not a customs union.

`cwp_trade_in_customs_union` holds the rule. Another union needs one more line there. Entering applies with the Communities' monthly pulse; after leaving, the cut ends at the country's next yearly pulse.

**Not built: the preference between members.** The engine weighs a trade-agreement partner's trade far more heavily (`TRADE_CENTER_PREFERENCE_TRADE_AGREEMENT_MULTIPLIER` 4.0). A free, hidden treaty article with the flag `is_trade_privilege` between each pair of members would use that. Test first, by console: create the article by script between two countries, wait a month and compare their mutual trade. If it works, it replaces the +5% export advantage.

- **Pass:** mutual trade of the members as a share of all their trade above the baseline by 1970; GDP per head of the founders within 5% of the baseline.
- **Launch check:** as a member after the Treaties of Rome, "Trade Agreements" shows the 20 points; the tooltip of `cwp_eur_int.2` fits the event window.

## C. Foreign ownership

Once a year each country reads how much of its economy is owned from abroad (`cwp_foreign_owned_share`, 0 to 1, `cwp_foreign_capital_update`).

| Foreign-owned share of GDP | Effect |
|---|---|
| under 10% | none |
| 10-25% | technology spread +5% |
| 25-40% | technology spread +10%; trade unions and petty bourgeoisie -1 approval |
| over 40% | technology spread +10%; both -2 approval |

The technology gain needs literacy of 50%. Resentment does not.

- **The trigger.** `gdp_ownership_ratio` (triggers.md; used the same way in vanilla's achievement effects) gives the share of a country's GDP that one other country owns. The share is the sum over all others. An overlord counts as foreign. It measures GDP, not building levels, and may leave out levels owned by companies.
- **Not built:** a demand for nationalization over 40%, the effects in the investors' home country, and the investment article without DLC (it is to be shared with the oil part).
- **Pass:** 8-15% of building levels foreign-owned worldwide in 1991; no country leaves the top band and returns more than twice in ten years.
- **Launch checks:** compare `cwp_foreign_owned_share` in a save with the building ownership of a heavily invested country (Chile had 61% of levels in 1991) and of one without foreign owners (0). No slower yearly tick: the reading is one pass over all countries per country and year.

## D. Trade centers grow again

**The fault.** Newly independent countries lost most of their economy without losing people or buildings. In three observer runs to 1991 (da73, 9d95, 6b31), 155 countries left an overlord. Two years later the median country had 42% of its GDP, and 63% had under half. Ten years later 43% were still under half. While they were still colonies, GDP halved in only 1% of two-year windows.

**The cause.** Inside the ruler's market a colony's tea, sugar or copper reaches buyers without trade capacity. On independence the country gets a market of its own, and every unit sold abroad needs trade capacity: 10 a trade center level, each moving `traded_quantity` units of a good. Mozambique grew about 3,160 tea a week in 1956, which needs about 40 levels, and had 15 for all its trade. Its tea fell from 114% of the base price to the 25% floor, while a 1962 save of another run shows a world price of 117%. In the 55 former colonies that kept over 95% of their people and 90% of their buildings, output fell to a median 68% and prices to 71% of their old level, which together cut GDP to 37%.

Trade centers did not follow, because `building_trade_center` had no `should_auto_expand`, which vanilla 1.15.3 has. The 1.15.3 port listed it as not ported and gave no reason ([vanilla-updates.md](vanilla-updates.md)). In that 1962 save 272 of the 462 trade centers were staffed and full, and all 272 made a profit.

**The change.** Vanilla's rule is back: a center that is 80% staffed, with savings over half full and no spare capacity in its state, adds a level. Vanilla lets subsidized centers expand without savings. That is left out, because `bg_trade` subsidizes every center in the mod. Vanilla's `can_downsize` only serves a law the mod does not have.

- **It is worldwide**, not a rule for former colonies: capacity was full almost everywhere. Expect more world trade and smaller price differences. Test it on its own.
- **It takes time.** A new country still falls at first and then climbs back, one level per state at a time. If the first two years stay too deep, the next step is to give a new country trade center levels for the goods that crossed its new border.
- **Not explained by this:** Austria (its power plants stop when the occupation ends) and the smallest Gulf states.
- **Pass (three runs):** median GDP two years after independence at least 65% of before, and at least 90% after five; trade centers under 3% of any large country's jobs; US and Soviet GDP within 5% of the baseline.
- **Launch checks:** no error on `trade_capacity_delta` (used in vanilla's own file, missing from our reference); within a year of play some full, profitable centers gain a level by themselves; states with spare capacity do not; the budget cost of trade center subsidies does not climb.
