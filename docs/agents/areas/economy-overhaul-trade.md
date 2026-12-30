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

**Variables for an organizations screen.** Membership is the country variable `cwp_io_member_gatt`. The names follow the template in [intl-orgs.md](intl-orgs.md) with `ORG = gatt` and `PROP = gatt_round`: `cwp_io_gatt_round_open`, `cwp_io_gatt_round_cooldown`, `cwp_io_vote_gatt_round` (`flag:yes` / `flag:no`). The list `cwp_io_gatt_members_list` is written each January, for the tab only. Also `cwp_trade_rounds_signed` (country), `cwp_trade_rounds_held` and `cwp_trade_round_share` (global).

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
- **Not built:** the effects in the investors' home country, and the investment article without DLC (it is to be shared with the oil part).
- **Built elsewhere:** the demand to nationalize foreign holdings ([nationalization.md](nationalization.md)).
- **Pass:** 8-15% of building levels foreign-owned worldwide in 1991; no country leaves the top band and returns more than twice in ten years.
- **Launch checks:** compare `cwp_foreign_owned_share` in a save with the building ownership of a heavily invested country (Chile had 61% of levels in 1991) and of one without foreign owners (0). No slower yearly tick: the reading is one pass over all countries per country and year.

## D. Trade centers for new countries

**The fault.** Newly independent countries lost most of their economy without losing people or buildings. In three observer runs to 1991 (da73, 9d95, 6b31), 155 countries left an overlord. About two years later the median country had 42% of its GDP, and 63% had under half. Ten years later 43% were still under half. While they were still subjects, GDP halved in only 1-2% of two-year windows.

**The cause.** Inside the ruler's market a colony's tea, sugar or copper reaches buyers without trade capacity. On independence the country gets a market of its own, and most goods sold abroad then need trade capacity: 10 a trade center level, each moving `traded_quantity` units. Exports pile up at home: two years on, tea fetched a median 24% of its old price, coffee 33%, cotton 39%, sugar 40%. Imported inputs meet the same wall, so input prices rose while the goods the country makes got cheaper, and industry cut back. In Mozambique (6b31) tea fell from 114% of the base price to the 25% floor, and the country had 15 trade centers. A 1962 save of another run shows the world paying 117%.

The countries' own trade centers grew only slowly afterwards (median 4.5 levels before, 5 after). Not tested separately as causes: the laws a new state gets, its currency, and the ruler's lost funding. Austria is a different case: its transit route through Italy closes when the American bloc merges its markets (section E).

**The change, two commits.**

1. **A new country gets the trade centers its trade needs** (`cwp_independence_trade_monthly`), within one or two months of leaving another country's market. The monthly check covers every road: a subject set free or released, and a country that did not exist a month ago (Pakistan, Algeria, Laos, a won secession). A subject that already had its own market gets nothing. For each traded good: the gap between what the country makes and uses, divided by `traded_quantity` and by 10. Add them up and subtract the levels it has. The result is shared out over its states by people, and new centers open on regular trading. They employ at most 0.8% of the people, the limit that sized the 1946 start. One rule for every country; not under Isolationism. Counting only buildings, the 1956 save gives Ceylon about 70 levels against 5, Burma 65 against 12, Tanganyika 25 against 5, CNG about 55 against 26. What people buy moves these.
2. **Vanilla's `should_auto_expand` is back** on the trade center. The 1.15.3 port had listed it as not ported ([vanilla-updates.md](vanilla-updates.md)). A staffed center with savings and no spare capacity in its state adds a level **if auto-expand is switched on for it**. A player can now do that. Whether AI countries ever switch it on is unknown: no building in the 1962 save shows a sign of it. So the first part has to carry the fix.

- **Limits.** World prices still decide what the exports earn. In that 1962 save tea, coffee and copper sold near their base price or above, but sugar at 65%, fabric at 56% and grain at 42%, so grain and cotton countries gain less. The former ruler gets no centers for the trade it loses.
- **A landlocked new state waits** until it has a way to the world market (section E), then gets its centers.
- **Large countries get large numbers.** Counting only buildings, Japan leaving the American market in 1949 would need about 790 levels against 121 it has. Each level also uses 0.5 infrastructure and 4 merchant marine a week. Watch Japan first.
- **In a common market** the centers come only when the country leaves it, which can be years later.
- **Later technologies** let a level move 1.5 or 2 times as much, so the need is overstated for countries that have them.
- **Pass (three runs):** median GDP two years after independence at least 60% of before (42% now); under 40% of new countries below half (63% now); trade centers of new countries at least 80% staffed after two years; US and Soviet GDP within 5% of the baseline.
- **Launch checks:** no error naming `cwp_trade_need`, `cwp_trade_level` or `trade_capacity_delta`. Set a colony free as Britain and compare its trade center levels before and two months later: they must rise once, by about the need (until 26 Dec 2026 a state that already had a trade center got its old levels a second time; now the new levels go to the government's share, and private levels, staff and the trading method stay, except that small-scale trading becomes regular; only a center with at least as many private levels as new ones, or with owners from abroad beside a government, is removed and built anew at its full size, all of it state-owned, and hires again). Do the same for a split (Pakistan) and a release. No country gains levels in the first month of a new game or of an older save. A subject in its ruler's market has the variable `cwp_in_ruler_market`, one with its own market does not. The new centers have an owner, hire, and run on regular trading. As a player, the auto-expand button works on a trade center.

## E. Transit rights for landlocked countries

**The fault.** A landlocked country trades only with transit rights through a neighbor. The 1946 start hands these out, but a country born later has none. The game's AI can negotiate them and seldom does: the 1962 save holds one such treaty signed in play. Laos had no way to the world market in any of the three saves read (1949, 1956, 1962), next to a Thailand that trades freely.

**The rule (every country).** Each month, a landlocked country that runs its own market, has no world market access and holds no transit rights that could still work turns to the neighbor it has the best relations with. The neighbor must share a land border, own the market it trades in and trade from its own coast. An AI neighbor signs a treaty for 10 years. A player is asked: as the neighbor (`cwp_transit.1`; refusing costs 20 relations and closes the matter for five years), or as the landlocked country (`cwp_transit.2`). If both are players, the neighbor is asked first. Isolationist countries don't ask. The country asks at most once a year; with nobody to ask, the country looks again next month.

**A country can stay cut off.** Nobody helps across a war, an embargo either way, an antagonistic or belligerent attitude, or relations that are cold or worse. So a Palestine that only borders hostile states stays shut in.

- **Not this rule:** a country whose existing treaty stopped working because the granter's market was merged into a larger one (Austria through Italy, Ethiopia through Djibouti). `cwp_transit_monthly` covers it ([start-situation.md](start-situation.md), "Transit rights when a market is merged"), and this rule leaves it alone. A player who refuses that offer isn't sent to a neighbor either while the offer stands. If that rule does not apply (the market leader is hostile, or the granter lost its border or its own trade, as France does when Djibouti becomes independent), the old treaty does not count here and the country asks a neighbor. `cwp_transit_needs_route` therefore needs the triggers in `cwp_transit_triggers.txt`: take both rules together.
- **Neighbors inside someone else's market can't offer a route here.** The treaty article forbids it. A country whose neighbors are all landlocked or in someone else's market therefore stays without an offer.
- **Cost:** the landlocked country pays the article's influence, also for an old treaty that no longer works, until it withdraws. Watch a small state that goes below zero.
- **Pass:** Laos has world market access within a month or two of independence in most runs; no landlocked country without a transit treaty that has a friendly trading neighbor is without a route for over a year.
- **Launch checks:** no error naming `cwp_transit_`. First of all: does `create_treaty` sign the merged-market treaty? If it fails silently, that country never gets to ask a neighbor. The treaty is created whatever the seeker's technology or influence. In a save where Laos is independent, run two months: it has transit rights from one neighbor, world market access, and trade centers one month later. As Thailand, `cwp_transit.1` names Laos, its text fits the window, and each choice does what it says.

## F. Deliveries of a missing input

**The fault.** A trade center imports a good only when the orders for it come close to one lot (10 iron, 13 coal, 8 sulfur). Counted in the 1950 save, for industrial inputs that a country with its own market does not make:

| Buildings' orders, in lots | Imported | Not imported |
|---|---|---|
| under 0.5 | 4 | 125 |
| 0.5 to 1 | 8 | 19 |
| over 1 | 159 | 3 |

A country that leaves a larger market loses its foreign inputs all at once. A plant whose input is missing loses up to 75% of its output (`GOODS_SHORTAGE_PENALTY_MISSING_INPUTS`), lays its people off and then orders far less than a lot. From then on nothing is imported and the plant never starts again.

**Israel** (combined build 5a096d598): steel, chemicals, paper, cement and hydropower stand at 1% of their staff in January 1950, all with the full penalty. Inputs are missing, not buyers: the steelworks orders 0.4 iron a week. In 1950 Israel's trade centers were half staffed and nearly full; in 1958 they were fully staffed with a third of their capacity free, and the plants still stood idle.

**How common.** In four saves 95-125 of about 45,000 building levels are caught like this, nearly all in countries that run their own market and own one plant of a kind: Israel 22-25% of its levels, Eritrea 4-21%, Luxembourg 4-36%, Costa Rica, El Salvador, Paraguay, Bolivia, Lebanon and Thailand 4-15%. In a larger country's market it hardly happens (0.1%). In 1950, 98 of the 120 levels were in countries that used over 90% of their trade capacity, so want of capacity is a second cause there.

**What happened to countries that left a market** in this run, which has the trade centers of section D: a sharp fall at once in all three cases. Japan lost 23% and needed over three years to regain it. The Ryukyus lost 92% and were back after a year and a half. Eritrea lost 60% and stayed there to 1958, though its trade centers were staffed: its port, tobacco and tools earn much less. Newly founded Pakistan, Laos, Cambodia and South Korea grew. East Germany fell too, but also lost half its people. No large colony became independent before 1958, so section D still has to prove itself on Africa.

**The rule (every country, player or AI).** Each month, in a country that runs its own market, trades with the world and has a building short of inputs: every industrial input that is ordered but that nobody in the market makes or imports arrives in lots, up to 60% of the orders four lots a month and eight lots in all; merchant ships one lot a month (24 Dec 2026: one lot was not enough, Israel got 10 iron in January 1947 for plants that ordered several times as much, and lost a fifth of its output), in the state with a working trade center that orders most of it. This goes on for six months for each good, starting when the good is absent, then stops for a year. The check runs from the first month, while the plants of a new country still work and order whole lots, so the engine's own trade can take over. For plants that already stopped, six months is meant to outlast the penalty, which takes about 150 days to clear. The country pays the world price like for any import. Deliveries take at most half of what the working trade centers can carry. Merchant ships come first and need no staffed trade center, because trade centers stop without them (Luxembourg, Ethiopia and Sinkiang in 1962).

- **Counted on the saves:** about 50 countries would get deliveries in the first month, about four goods each.
- **Files:** `common/scripted_effects/cwp_first_delivery_effects.txt`, `common/scripted_triggers/cwp_first_delivery_triggers.txt`, called from `cwp_independence_trade_on_actions.txt`.
- **What it can't cure.** Loss of buyers (Eritrea). Plants whose full order is under a lot: a hydropower dam uses 5 lead, 6 copper and 10 cement, against lots of 10, 10 and 17, so a lone dam will stop again after the six months. Plants without electricity until the power station runs. Of Israel's idle levels in 1958, about four in ten had no missing input at all (tool workshops, banana plantations, fishing, banks); they simply earned nothing.
- **Pass:** Israel's steel, cement, paper and chemical plants above half staffed in 1950; under half as many levels caught in 1950 and 1958; Japan and the Ryukyus lose less on leaving the American market (23% and 92% now); no country's trade centers close.
- **Launch checks:** no error naming `cwp_first_delivery`. **First:** does `add_imports` work after the start? The base game uses it only in the start history. Load the 1950 save and run eight months: Israel imports iron, sulfur and copper, and its steelworks hires. Note how long one delivery lives. Then check that `market_goods_sell_orders` counts imports; if it doesn't, the same good arrives every month and piles up.

## G. Taxes of a new country

**The fault.** `create_country` starts a country on `law_consumption_based_taxation`: no tax on income, people or land. In the 1950 save Israel, Laos and Cambodia had it, in 1958 Laos, Cambodia and a breakaway state in Chad (a dynamic country); Israel had passed an income tax by then. The three of 1958 were in debt with an empty treasury. Pakistan and South Korea had a land tax; we don't know whether they started with it or passed it. Released countries kept the laws they had as subjects. Venezuela started the campaign with it, from its law package.

**The rule** (`cwp_new_country_taxes`, run once by `cwp_independence_trade_monthly` in the month a country first appears; for secessionists, once they have won; also for a country born as a subject): a country still on consumption taxes alone gets

| When | Law |
|---|---|
| its economy is still traditional (`law_traditionalism` allows no other) | land-based taxation |
| at least half can read | proportional taxation |
| otherwise | per-capita taxation |

A country whose founding gives it another tax law keeps it, so Israel's own founding laws (branch of the Israel thread) win. Laos and Cambodia get land-based taxation, and so will most others, because the engine also starts a new country on traditionalism.

**Sources.** Cambodia under the protectorate lived on direct taxes: in 1943 the personal tax brought 49% of the budget and the land tax 17% ("Taxes in the French Protectorate of Cambodia", CamEd Business School). A head tax would fit better, but the law forbids it under traditionalism; the AI may move there later. Laos is assumed to be alike. Venezuela: income tax law of 1942, in force since 1943 (eumed.net, 2007a/244), and the surtax of Decree 112 of 31 December 1945 on incomes above 800,000 bolivares (FRUS 1946, vol. XI, doc. 1110); it now starts on proportional taxation.

- **Pass:** no country on consumption taxes alone in 1950 or 1958; Laos and Cambodia out of debt within five years of founding.
- **Launch check:** Cambodia has land-based taxation the month after it appears. Dynamic countries keep traditional or other laws the engine gave them; only the tax law changes.

## H. Trade preferences between two countries

**What the engine offers (1.15).** No tariff has a partner: the trade law sets one ceiling, each good one level. The one bilateral lever is an article with the flag `is_trade_privilege`. Its receiver gets more trade advantage (`TRADE_CENTER_ADVANTAGE_TRADE_AGREEMENT_FACTOR` 100) and trade with the giver is preferred (`TRADE_CENTER_PREFERENCE_TRADE_AGREEMENT_MULTIPLIER` 4.0, added for each agreement between the two). No modifier type names a partner. `no_tariffs` zeroes one good's tariffs against everyone. So the existing `trade_privilege` is extended, shown as **Trade Preference**, and no article is added. Bilateral agreements and free trade areas (EFTA, LAFTA, ASEAN) are pairs of these.

- **The giver pays:** import tariff ceiling -4 points per country it gives a preference to, at most -12, on imports from everyone (part of `cwp_trade_ceiling_cut_value`, so the development strategy reading stays right). Nothing under Free Trade or Isolationism. Rounds (up to -64), a customs union (-20) and preferences share the floor of zero.
- **The receiver gets** the engine's two effects above.
- **One market or customs union:** the article ends, and cannot be signed, when both share a market or are both in a customs union (`cwp_trade_share_market`).
- **A group** is several pairs. The preference weight is relative, so a country that gives one to everybody favours nobody. A treaty of nothing but two preferences, one each way, is named "Reciprocal Trade Agreement".
- **AI:** offers as well as asks. Added to the giver's score: preference in return +10, neighbors +8, industrial with primary producer +4, same power bloc +5; protected industry in the cabinet -8, high unemployment -8, a fourth preference -20 and 10 more for each after it. In a treaty with one preference each way both countries are givers, so each reason counts once for each (at most +27). For giver and receiver: rival camps -30, rivalry -50, once per article. Neighbors are also proposed more often. The vanilla penalty for incompatible economic systems could never apply (it asked one country to be both) and now does.
- **Count:** `cwp_trade_prefs` (country), recounted monthly for countries in such a treaty.
- **Files:** `common/treaty_articles/zz_vanilla_treaty_article_trade_privilege.txt`, `cwp_trade_pref_triggers.txt`, `common/dynamic_treaty_names/cwp_trade_treaty_names.txt`, and additions to the `cwp_trade_*` files.
- **Baseline:** saves of earlier builds hold 7 such articles in 1950, 31 in 1958 and 63 in 1991 (an older build).
- **Pass:** 1.5 to 3 times as many preferences in 1970 as the baseline, some of them reciprocal between neighbors; hardly any between rival camps; no country with more than about eight.
- **Launch checks:** **first**, the article is called Trade Preference and shows in the treaty lens. Sign one as a protectionist country: within a month "Trade Agreements" takes 4 points off the maximum import tariff; withdraw: they return. A fourth changes nothing. The acceptance breakdown names the new terms. A treaty with one each way is named Reciprocal Trade Agreement. After the Treaties of Rome, preferences among members end. Compare mutual trade before and a year after signing.
