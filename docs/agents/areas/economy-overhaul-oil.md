# Economy overhaul: oil, concessions, nationalization

One commit per part. **Nothing here has run in game.** Rules for the crude-to-fuel chain are in [oil.md](oil.md).

## 1. Foreign owners and the resource concession

**What.** Where a foreign concession was in force on 1 January 1946 and the host could not work the field itself, the foreign country's investors own the wells and the refinery beside them. A treaty article, *Resource Concession*, keeps that ownership safe and pays the host 15% of the profit.

| Host | Rigs | Refineries | Treaty with |
|---|---|---|---|
| Saudi Arabia | 3 US | 1 US | US |
| Kuwait | 1 British | - | Britain (its overlord) |
| Iraq | 1 British, 1 US | 1 British | Britain, US |
| Iran | 8 British | 8 British | Britain |
| Venezuela | 15 US, 7 Dutch | 1 US | US, Netherlands |
| Colombia | 5 US | 1 US | US |
| Peru | 3 US, 1 British | 1 US (Talara); Lima's stays Peruvian | US, Britain |
| Ecuador | 1 British | 1 British | Britain |
| Indonesia | 2 Dutch, 2 US | 1 Dutch, 1 US | none: the republic confirmed no colonial grant, so it may nationalize |

Mexico and Argentina keep national oil. Bahrain's refinery (American in fact) stays local: it has no wells, and it would need a second treaty.

**The article** (`common/treaty_articles/cwp_resource_concession.txt`): directed, host = source, investor = target. Flag `is_investment_rights`, no DLC check. The rights cover every building in the country, because the engine has no narrower form; the text says so. No influence cost, in any of the three forms: the investor pays the host out of the profit. (Vanilla's rights cost 25 and pay the host nothing. At 10 a contract, five concessions cost Britain 50 influence in the test run.) It can't stand beside vanilla's article between the same two countries when the concession is signed second. An overlord and its own subject may sign one, which vanilla forbids: that is how Kuwait has a royalty now and keeps the concession after independence.

**The money** (`cwp_concession_monthly_payments`): on the first of the month each host gets share x `weekly_profit` x the fraction the investor's country owns, x 4.33 weeks, for each mine, well and platform in profit. The investor carries the same sum as a weekly expense (`cwp_concession_paid`). Loss-making buildings count as 0; an investor in default pays nothing and can be dropped without a relations penalty. Dividends are private, so script can't take the share from them. Refineries pay no share.

**Disputes.** Poor terms on mines and wells feed the demand to nationalize, and a dispute can end in an equal split or a profit levy booked with these payments ([nationalization.md](nationalization.md)).

**To widen it** to all foreign investment: `cwp_concession_covers_building` (what pays) and `cwp_concession_has_resources` (who can sign).

### Start data and regeneration

Owners are set by a table, never by hand: `tools/start_history/concessions_1946.tsv`, applied by

```
python3 -m tools.start_history concessions --write
```

It moves existing levels and never adds any: whatever a block holds is split over the owners by weight. The sizing slices keep foreign owners in proportion when they rescale a block, so ownership survives; rerun `concessions --write` last, after `companies --write`, to restore the exact split. It is idempotent. A foreign owner holds through a financial district in New York, the Home Counties or Holland, as vanilla's foreign entries do, and the command stops if that country has none there.

The blame rule in `locks.py` treats these 27 blocks as hand-edited after the commit. A slice that must resize them needs an `overrides.tsv` row (building, this commit, slice, reason). Add it with the landed commit id.

Each new owner in the table also needs its treaty in `common/history/treaties/cwp_resource_concessions.txt`.

Sources are in the table; rows marked [mem] were not checked.

### Pass marks

Three runs against three of the same build without the part: seven Gulf producers at 5% or more of world crude in 1970 (0-1% before); Saudi rig levels 5 or more in 1970; Kuwait 3 or more in 1960; Venezuela's GDP in 1955 within 10%; US and British GDP inside the spread; at most two nationalizations in 1946-50.

### Launch checks

1. No new error.log lines from `cwp_resource_concession*`, `cwp_concession_*` or the 27 building blocks.
2. DLCs off: as the US, the Saudi build menu is open and the treaty is listed with its 25-year term. If the flag needs the DLC, the owners stay but no one can build more.
3. As Britain: the Kuwait treaty exists. If the engine refuses investment rights towards a subject, that treaty is missing and Kuwait gets no royalty; nothing else changes.
4. As Venezuela: the levels show US and Dutch owners, nationalize is blocked, and it opens when the treaty ends.
5. After one month: Venezuela's treasury rises by 4.33 x the weekly sum in the treaty text; the US and Dutch budgets show "Concession Payments" adding up to the same sum. This also tests `"fraction_of_levels_owned_by_country(scope:x)"` as a number, a documented form with no vanilla use.
6. Observer run to 1955: foreign-owned levels grow. Vanilla's define names its own article type (`TREATY_ARTICLE_INVESTMENT_RIGHTS_ARTICLE_TYPE`), so the AI may ignore ours.
7. Screens: treaty panel, article tooltip, treaty article lens.

## 2. Supergiant fields double output

One rule: a trait whose state or states hold supergiant fields (about ten billion barrels or more [mem]) gives +100% throughput instead of 15-25%. It lets a small country pump much from few workers: ten Kuwaiti levels need 35,000 workers, as many as Kuwait has.

| Trait | States | Before | Now |
|---|---|---|---|
| Ghawar Field | Nejd | +25% | +100% |
| Rumaila and Burgan | Basra (Iraq and Kuwait) | +20% | +100% |
| Kirkuk Field | Baghdad | +20% | +100% |
| Zagros Foothill Fields | Fars, Khuzestan, Luristan | +15% | +100% |
| Lake Maracaibo | Zulia | +20% | +100% |
| Songliao Basin (Daqing) | Northern Manchuria | +20% | +100% |
| Persian Gulf Shelf, from offshore extraction | Abu Dhabi | +20% | +100% |
| West Siberian Basin, from long-distance pipelines | Tobolsk, Ob, Surgut | +20% | +100% |
| North Slope, from long-distance pipelines | Alaska | +20% | +100% |
| Hassi Messaoud, full from long-distance pipelines | Sahara | +10%, +20% | +10%, +100% |

Left alone: Volga-Ural and the Precaspian Basin, whose traits cover whole basins with a giant field in only one or two of their states. They need a trait of their own.

Source of truth: `tools/state_traits/spec.json`, applied by `gen.py`.

- **Effect at the start:** 1946 crude capacity rises by about 3,200 a week, 9% of the world's, half of it in Venezuela, where crude is already cheap. Throughput raises inputs as well as output, but not jobs, so a doubled well stands a lower price.
- **Pass:** crude in Iran and Venezuela no more than 0.1 of base below the control in 1947-55; Venezuela's GDP within 10% in 1955.
- **If Venezuela suffers:** put Lake Maracaibo back to +20% first.
- **Launch check:** the trait tooltip reads +100% and fits.

## 3. Cartel and energy crisis repairs

**Producers' cartel** (`je_cwp_mena_cartel`)

- Success reads the world: crude demand at least 10% over supply for 12 months in a row (`cwp_mena_cartel_oil_short`). It used to read the founder's home price, the lowest in the world, so it could not succeed.
- Quotas (-10%) and embargoes (-25%) also cut offshore platforms.
- **Who belongs** (`cwp_mena_cartel_exporter`): an independent country whose spare crude and fuel, at base price, is worth at least 20% of its GDP, whose GDP per head without that oil is under twice the world average, in a market that sells more oil or fuel abroad than it buys. See below.
- **When it can open:** four such countries, one of which has researched International Institutions. The technology keeps it from opening in the first years. The share is first read in January 1947.
- The AI likes a quota when the world has too much oil, not when its own price is low.
- The AI accepts an invitation 4 times in 5, a great power 1 time in 6. A member can agree a quota even if its share has fallen, because the quota itself lowers the share.

**Why not wells.** The first rule asked for 12 levels of extraction and a market that exports. In the combined build's run (5a096d598) that gave a cartel of the USA, Germany, Italy, the Netherlands, Venezuela and Argentina. No Gulf state came near 12: in February 1958 Iran had 10 levels, Iraq 9, Nejd 4 and Kuwait 3, because a well needs 4,000 workers and these countries have few. The country with the most wells is the one that burns the most oil. Foreign ownership plays no part, in the old rule or the new one.

| February 1958 | Spare oil and fuel, share of GDP | Joins now |
|---|---|---|
| Venezuela | 150% | yes |
| Iraq | 67% | yes |
| Ecuador | 55% | yes |
| Nejd | 50% | yes |
| Iran | 21% | borderline |
| Peru | 15% | no (20% in 1950) |
| Germany, Argentina, Netherlands, USA, Italy | 7-10% | no |
| Kuwait, Bahrain | 214%, 65% | not while British subjects |
| Canada, Australia | 25%, 13% | no: British dominions, and rich without oil |

The shares come from the saves' building output and input; what households burn is an estimate (the world's spare fuel, split by GDP), so they are rough: a borderline country can fall either way. The market column was checked for crude only. Shares above 100% come from valuing crude at base price where it sells for far less.

- **Why the income test.** The share alone lets in rich industrial countries: Canada at 25% if it left Britain's market, and the Netherlands at 25% in May 1962 of an older run (a8a767bc6). GDP per head without oil tells the two groups apart. In four samples of 1950-62 the poor producers stay at 1.7 times the world average or below (Colombia; Venezuela, Iraq, Iran, Nejd, Ecuador and Peru below 0.9), while Canada, the USA, Germany, Argentina, Norway and Australia stay above 2. The Netherlands had 1.5 in 1950, but lived off oil only later, at 3.0.
- **Known limit: too few exporters is possible.** The combined run had five in January 1950 and in February 1958. Runs without this branch had three in July 1946, two in June 1949, one in January 1956 (Venezuela) and one in May 1962 (Peru). There the cartel could not have opened.
- **Known limit:** these five members pumped 6% of the world's crude in 1958 and sold a third of what crossed borders, while supply ran far over demand (stored ratio 0.64). Their quotas can't make oil scarce until the large consumers' own fields run down, so producer power should be rare before the 1970s.

**Energy independence** (`je_cwp_energy_crisis`): the refinery stage asked for a building that *raises* crude demand. It is now met by three new levels of our own energy, or by a tenth less fuel used in our market, counted from the day the program starts.

- **Pass:** the cartel opens in 1950-65; its members are mostly countries like those marked yes above, and never the USA, the USSR, Germany or Japan; Kuwait qualifies within two years of independence; crude 10% short for a year in some runs after 1965, not in all; producer power in at least one run of six.
- **Launch check:** the save holds `cwp_mena_oil_dependence_var` for independent countries after the first January, about 1.0 for Venezuela and under 0.1 for the USA; the exporter line and the technology line on the convene button fit; the energy program's second stage ticks after three wells or hydro levels; its condition text fits; the cartel entry shows the new line; as a cartel member with platforms, a quota lowers platform output.

## 4. Better terms by renegotiation

**What.** Two more articles, *Equal Profit Split* (50%) and *Participation Agreement* (60%). They are copies of the resource concession except for the share, the AI scores and who proposes: keep the three files alike. They are separate articles because the game shows a quantity slider only for money and goods, so one article could not carry the share visibly. A host renegotiates the treaty and swaps one article for the next. No journal entry, no dates.

**What the investor's AI weighs** (`cwp_concession_bargaining_score`, one tooltip line each):

| Reason | Score |
|---|---|
| World crude demand 10% over supply, and the host has wells | +20 |
| Host literacy, from 20% to 60% | 0 to +20 |
| Host runs mines or wells of its own | +10 |
| Another host already gets half or more from this investor | +20 |
| Host is in the producers' cartel | +15 |
| Investor's market sells more oil abroad than it buys | -15 |
| Host is the investor's subject | -30 |
| Host is the investor's ally | -10 |

Before relations and the other general reasons, an equal split beats the royalty from about 30 points and participation from about 50. So literate Venezuela can move first, and its success opens the way for others. The scores are a first guess.

**The binding period.** The game's general acceptance adds -1000 when a treaty signed before the start is renegotiated inside its 25 years *and* the new deal is worse for the AI. By our reading a host with enough bargaining power avoids that line, since its deal no longer counts as worse. If a launch shows the line anyway, exempt concessions in `common/script_values/static_treaty_acceptance.txt` (last block).

**AI hosts.** Only countries that already host a concession propose the better articles. Whether the AI ever proposes them by renegotiation is unknown; if it does not, only a player's host, or a host whose old treaty ended, gets better terms.

### Launch checks

1. As Venezuela, renegotiate the US treaty: the royalty can be removed and the equal split added in one draft, and each reason shows as its own line.
2. After signing, the monthly payment rises to 50% and relations do not drop (`on_break` must not fire on an amendment).
3. The treaty tooltip fits with all reasons shown.
4. Observer run to 1975: count the hosts at 50% and 60%. Aim: some by 1960, not all.
