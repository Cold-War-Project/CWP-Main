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
