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
- **Launch checks:** no error naming `cwp_trade_need`, `cwp_trade_level` or `trade_capacity_delta`. Set a colony free as Britain and compare its trade center levels before and two months later: they must rise once, by about the need. Do the same for a split (Pakistan) and a release. No country gains levels in the first month of a new game or of an older save. A subject in its ruler's market has the variable `cwp_in_ruler_market`, one with its own market does not. The new centers have an owner, hire, and run on regular trading. As a player, the auto-expand button works on a trade center.

## E. Transit rights for landlocked countries

**The fault.** A landlocked country trades only with transit rights through a neighbor. The 1946 start hands these out, but a country born later has none. The game's AI can negotiate them and seldom does: the 1962 save holds one such treaty signed in play. Laos had no way to the world market in any of the three saves read (1949, 1956, 1962), next to a Thailand that trades freely.

**The rule (every country).** Each month, a landlocked country that runs its own market, has no world market access and holds no transit rights that could still work turns to the neighbor it has the best relations with. The neighbor must share a land border, own the market it trades in and trade from its own coast. An AI neighbor signs a treaty for 10 years. A player is asked: as the neighbor (`cwp_transit.1`; refusing costs 20 relations and closes the matter for five years), or as the landlocked country (`cwp_transit.2`). If both are players, the neighbor is asked first. Isolationist countries don't ask. The country asks at most once a year; with nobody to ask, the country looks again next month.

**A country can stay cut off.** Nobody helps across a war, an embargo either way, an antagonistic or belligerent attitude, or relations that are cold or worse. So a Palestine that only borders hostile states stays shut in.

- **Not this rule:** a country whose existing treaty stopped working because the granter's market was merged into a larger one (Austria through Italy, Ethiopia through Djibouti). `cwp_transit_monthly` covers it ([start-situation.md](start-situation.md), "Transit rights when a market is merged"), and this rule leaves it alone. A player who refuses that offer isn't sent to a neighbor either while the offer stands. If that rule does not apply (the market leader is hostile, or the granter lost its border or its own trade, as France does when Djibouti becomes independent), the old treaty does not count here and the country asks a neighbor. `cwp_transit_needs_route` therefore needs the triggers in `cwp_transit_triggers.txt`: take both rules together.
- **Neighbors inside someone else's market can't offer a route here.** The treaty article forbids it. A country whose neighbors are all landlocked or in someone else's market therefore stays without an offer.
- **Cost:** the landlocked country pays the article's influence, also for an old treaty that no longer works, until it withdraws. Watch a small state that goes below zero.
- **Pass:** Laos has world market access within a month or two of independence in most runs; no landlocked country without a transit treaty that has a friendly trading neighbor is without a route for over a year.
- **Launch checks:** no error naming `cwp_transit_`. First of all: does `create_treaty` sign the merged-market treaty? If it fails silently, that country never gets to ask a neighbor. The treaty is created whatever the seeker's technology or influence. In a save where Laos is independent, run two months: it has transit rights from one neighbor, world market access, and trade centers one month later. As Thailand, `cwp_transit.1` names Laos, its text fits the window, and each choice does what it says.
