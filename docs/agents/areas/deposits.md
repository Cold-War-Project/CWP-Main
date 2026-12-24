# Deposits and banks

Owner decisions (Jack, 4 Dec 2026): the currency panel waits, but deposits and banks change now to match the currency design; deposits get a floating price now and urban centers shrink to the jobs that deposit sales pay for, and the economy calibration starts over from this change.

Design sources: the economy audit's deposits proposal (stage 0 without its removal of the professional services input, then stage 1), section 6A.6 of the currency spec (it lives with the currency branch `design/currency-exchange`), and the judged plan of 4 Dec 2026.

## What deposits are

`deposits` is **bank funding**: balances that households and businesses place with banks, which banks turn into `financial_services`. It is not money. The engine already has money (pop wealth, building cash reserves, the treasury, the investment pool).

The good has a floating price, base 25, and is not traded, so funding is national (or shared inside a customs union). A market with many cities and few banks has cheap funding; a market whose banks outgrow its cities has dear funding.

## Rules

1. **Owner buildings make no goods.** Financial districts and company headquarters produce no deposits. Their income is the dividends of the buildings they own, as in vanilla.
2. **Urban centers are the only supplier.** They make 2 / 4 / 6 / 10 / 10 deposits a level on the five `pmg_amenities` methods.
3. **The urban center rule:** every goods amount and every job number on the urban center's three method groups (amenities, public transport, urban churches) is 0.08 of the earlier design: 480 jobs a level on the amenity method, plus 16 on the church method. Value added a worker at base price is unchanged (104 to 538 a 1,000 workers). The one exception: the state modifiers of the transport methods (infrastructure 20 / 30 / 35, pollution) keep their values, because they describe the city and railway calibration relies on them.
4. **Every `pmg_banking_services` method buys deposits:** 30 / 45 / 55 / 70 / 85 / 85 / 90 a level. Deposits are 30% of a bank's output value on the first rung, falling to 14%. Bank outputs and jobs did not change.
5. **The funding rule (start history).** In every market, 1946 bank levels are sized so that deposit supply is 0.9 to 1.1 times bank demand (`python3 -m tools.start_history funding`). The table's supply is the settled urban-center method mix of its source save (1946.6.1), not the first month's: urban centers start on open-air markets and move to arcades within months, so the start is dearer than the target. Every unlocked bank block that named no banking method now names one in history: the best its owner's technology allows at start. Blocks that already named a method keep it. Levels are added or removed one at a time, in order of urban-center supply share, until the market is inside the band or as near as whole levels allow. Only if that ends outside the band does a local search (up to three one-level moves, level count the same or one off) look for a placement inside it. The result is not guaranteed to be the fewest possible levels. A market holds the banks its cities fund. Where that leaves financial services short (India, China and Brazil in the first estimate), the shortage is a pop-needs question, not a reason to add banks.
6. **Professional services stay an input of owner buildings (5 a level) for now.** They are the main buyer of skyscraper output: in the 1946.6.1 save their buy orders were 134,000 a week against 110,000 made. The economy thread moves that demand to industry later with its production-method generator; do not remove the input before that lands.

Why 0.08: one number links supply and intake. It is fixed by the owner's figure (about 38M jobs freed), by the proposal's 30% deposit share of bank output, and by banks staying in profit at base prices.

## 1946 figures behind the rules

Save `1946.6.1` of observer batch `20261204-1243-1204124351-batch-059d` (build e18cf82a5, before this change), read without a game launch. Full tables on Forge: `~/forge/reports/deposits-bank-funding/save-counts.md`. Market prices in that report are implied from sales and quantities; the save stores no order books.

| World, weekly | Before | After (computed) |
|---|---|---|
| Urban center levels | 7,653 (3,347 open-air markets, 4,306 arcades) | same |
| Urban center jobs | 46.0M places, 42.4M filled | 3.7M places |
| Deposits made | 1,009,000 (urban centers 342,000, financial districts 635,000, company headquarters 31,000) | about 27,400 to 29,800 |
| Deposits bought by banks | 10,400 (749 levels) | about 28,000 before the funding rule |
| Deposits as a share of all building sales | 20.2%, at a fixed price | under 1% |
| Urban center transportation output | about 30,000 (railways about 135,600, airports 15,000, static) | about 2,400 |

## Expected effects, and what the first runs must show

- **Building sales fall** by about 16.7M a week from rule 1 and about 8.3M from rule 3, a fifth of the world total, all of it sales that had no buyer. Measured GDP falls with it. Benchmarks that compare GDP with history are re-based on this change.
- **About 39M employed places go**, about 8.4M of them in the USA and 3.2M in the UK. Pops are placed when a new game starts, so nobody is dismissed in play. In poor countries urban center wages were the lowest in the mod (0.016 to 0.024 a worker a week) and peasants start 4 to 8 wealth levels above the lowest wage pops, so the move to subsistence does not lower their standard of living. The risk is in rich, land-poor countries, where the freed workers show as unemployment until the start-balance refit (S5 to S10) gives them real buildings. This change does not land without that refit.
- **Start unemployment guard (asked by the economy thread).** On the first save after the start-balance refit (S5 to S10), national unemployment, unemployed / (unemployed + subsisting + salaried), is at most 6%, or at most 2 points above the CWP2 control's rate, in each of USA, GBR, FRA, RUS, PRC, HND, BRZ and JAP. Script: `~/forge/reports/econ-audit-2026-12-03/followup/start-balance-staples/guard.py` (on Forge, outside this repo). The economy thread's static estimate before the refit is about 7.9M fewer employed jobs in the USA (9.4% of the workforce) and 3.2M in the UK (10.6%) for this branch alone. Together with the staples branch (`econ/start-balance-staples`, about 39M farm, food and textile job slots cut at start) it is about 13.6M in the USA (16%), 4.6M in the UK (15%) and 2.8M in France (9%), against about 4% real US unemployment in 1946. Whichever of the two branches lands second merges the other, regenerates the start history, runs a load check of the merged tree and re-checks the guard on its first save. If the refit does not re-absorb the urban center workers, the fallback is to phase the urban center cut: a larger factor at start, reaching 0.08 as the deposit price settles. That changes the owner's 4 Dec choice in degree, so it goes to Jack as a proposal first. The staples' softer fallback (`econ/start-balance-staples-soft`) is described on that branch and in the econ audit's followup/start-balance-staples notes.
- **State refill.** `refill.py` gives the lost urban-center jobs back as industry in the states whose farms cannot
  absorb them (rule and caps: `start-situation.md`, "State refill"). The second dry run (provisional table) needs
  3.5M jobs and places 1.22M; most of the rest has no market room. Refill never touches banks or any type that
  touches deposits. Its levels add urbanization (20 a level), so the game places more urban centers and deposits
  supply rises: in the dry run GBR's urbanization goes up 3.2% and its predicted urban-center supply 2.0%. Funding
  must be measured again on a save of the refilled tree. The refill table itself is measured only once, from a save
  of the tree without refill levels. Never run balance on refilled history without `--base` at the pre-refill
  commit: refill then refuses to run (run order: `start-situation.md`, "Bank funding").
- **Financial district profit** falls from about 26.9M to about 11M a week. A district now only costs: 450 a level a week for professional services at base price, paid from dividends. **To check:** financial district staffing, and whether districts with negative cash flow keep buying professional services.
- **Bank profit roughly halves** before wages adjust (deposits cost rises from about 260,000 a week in the save to about 694,000). **To check:** bank profit a level and the share of bank levels at a loss (target under 15%).
- **Transportation** is a local good. Urban centers made about a sixth of world supply. **To check:** state transportation prices against control, and the urban-center share of supply by state.
- **The reference wage of the subsistence ceiling (W_low)** counts urban center jobs. **To check:** peasant wealth against W_low per major market.
- **Class mix:** about a third of the freed places were clerks and an eighth shopkeepers; clergy places in urban centers fall from about 730,000 to 59,000. Interest-group clout is reported in the first run.
- **The tertiary share** in `econ_bench` falls; the service-transition target is re-based.
- **Supply grows with the capital stock**, not with banks: urban center levels come from state urbanization (100 a level; building groups carry it, banks 20). Five bank levels add one urban center level, so banks cannot fund themselves. New amenity methods at eras 3 and 7 raise supply by 50% and 100%; revisit after the first run to 1991.
- **AI.** Empty government-owned banks of AI countries now close after two years (`cwp_ai_empty_building_cleanup`). **To check:** that the AI and the investment pool build banks where funding is cheap.
- **First-month reading (the 1946.2.1 save of 9f5a57acd, a load check on the branch with bank methods named).** World deposits supply / demand 0.83 and price 1.13 of base; 13 of the 25 largest markets with a bank outside a price of 0.75 to 1.25 (12 dear, CLM cheap); 0% of bank levels at a loss. The start is dearer than the table's target because urban centers begin on open-air markets (6,470 open-air and 1,178 arcade levels on 1946.2.1, against 3,347 and 4,306 in June) and the country AI moves them to arcades within months: the world ratio is 0.94 on 1946.3.1 and 1.04 on 1946.4.1. This is an accepted, short transient.
- **Bank methods in the first month.** 626 of the 667 bank levels ran the method their history line names. The AI had already moved 41 levels in 16 blocks down to the traditional method (USA Illinois 12, California 5, District of Columbia, Tennessee and New Mexico 1 each; RUS Uralsk 5, Cherson, Minsk, Ryazan and Chelyabinsk 1 each; BOZ North Rhine 3, TUR Aydin 3, SWE Gotaland 2, NOR Eastern Norway 2, POR Beira 1, CUB Western Cuba 1). None moved up.
- **Market membership.** The table's `market` column is June's (the 1946.6.1 source save). On 1946.2.1 it differs in 10 groupings: BOZ and EOT are their own markets (table: GBR), JAP and STK their own (table: USA), FOZ its own (table: FRA), ROM its own (table: RUS), and HND is in GBR's market, PHI in the USA's, BUL and NRK in RUS's (table: each its own). ALB, CZH and HUN are their own markets on 1946.2.1 and in RUS's by 1946.10.1.

## Known results of the rule

These follow from where urban centers stand at start. They are for the start-balance refit and the owner to judge, not to patch by hand.

- No bank at start in Lebanon, Luxembourg, Panama, Paraguay, five Central American countries (Costa Rica, El Salvador, Guatemala, Honduras, Nicaragua) and Haiti.
- Switzerland goes from 17 bank levels to 4, India from 26 to 9, Czechoslovakia from 34 to 10, Italy from 9 to 21.
- The USA goes from 127 to 211: Michigan 16, a new 9-level block in Texas, New York 19.
- ROC and PRC bank levels are locked, so China starts with dear funding (supply/demand 0.61 and 0.76).
- The generic banking company needs a 5-level bank in one state. At start it is no longer available to CLM, ECU, EGY, HND, HUN, IRQ, LUX, PER, SWI and VNZ, and becomes available to BEL, ITA, NET and SPA.

Acceptance table and the ordered list of unverified engine points: `float-judged.md` in the project's deposits reports; the measures are produced by `python3 -m tools.econ_bench funding` (`economy-benchmarks.md`).

Unverified engine points the funding rule depends on, to check on the first save of the load check:

- **An unnamed bank block runs the best method by technology within nine months.** The 1946.10.1 probe save showed this (36 of 60 unnamed levels on the post-war method, CZH's 10 on the traditional one). History now names the method on every unlocked bank block, so the start no longer depends on the engine's default. Locked blocks that name none are counted at the same best method.

## The currency link

The currency branch reads the deposits price per market against base (cheap at 25% or more below, dear at 25% above, very dear at 50% above) and only where a bank exists. It switches its funding term on from its own start-up effect (`cwp_fx_funding_live`, which exists only on that branch) once this change has landed and the first-month measure shows every market with a bank inside 0.75 to 1.25. This change sets no flag of its own.

## Tools and regeneration

- `tools/start_history/funding.py`: the funding rule. It needs urban center levels by market, which are not in history; `funding --measure SAVE --save-rev REV` writes `tools/start_history/funding_uc_1946.tsv` from a save. The committed table is measured from the 1946.6.1 save of e18cf82a5, one row per state, attributed to the owners at the 1946.1.1 start. It is refreshed from each calibration save. The pass refuses `--write` on a table marked provisional. Details, the spec rows it fixes and its limits: `start-situation.md`. Tests: `.claude/tools/tests/test_start_history_funding.py` and `test_econ_bench_funding.py`. Observer saves are compressed to `.zst` after a run, and `--measure` needs a decompressed copy: `zstd -dc` it to a scratch folder and never touch the run folder.
- `tools/start_history/refill.py`: the state refill. `refill --measure --save SAVE --save-rev REV --control CTL --control-rev CREV` writes `tools/start_history/refill_1946.tsv`; `refill --write` reads only that table and the tree. The committed table was measured from staples-balanced2 1946.7.1 of 6187a10d2 against staging batch ac14 1946.7.1. The room check covers every good a block makes, by-products included, and a start company's entry keeps its levels when refill grows a block, so no `companies.tsv` claim is exceeded. Caps are need-scaled (`--cap-scale 4`, 10 Dec 2026): where a state's target is more than the 25% state cap, the state cap rises to the target (at most 4 x 25%) and the block caps in that state to 4 x 50%, so blocks with market room take the share of blocks without. With fixed caps GBR's predicted rate was 7.3% (guard limit: control 2.8% + 2 points); with the scaled caps it is 4.5%. Run order with balance and funding: `start-situation.md`, "Bank funding". Tests: `.claude/tools/tests/test_start_history_refill.py`.
- `tools/start_history/balance.py` leaves untraded goods out of the start-capacity rule.
- `tools/start_history/model.py` calibrates value added per level from a save. Use a save made after this change.
- `tools/labour_density` rewrites whole production method files from a base (`apply --base ... --write`). The base must contain this change, or the bank inputs and urban center numbers in `06_urban.txt` and the owner methods in `11_private_infrastructure.txt` silently revert.
- The four urban center transport methods sit in the "GENERATED CUSTOM AUTOMATION" block of `06_urban.txt`. No generator in the repo writes that block; they are edited by hand. The automation rule generator named in `labour-density.md` (`apply_rule.py`) lives outside the repo: **to check with its owner** that a rerun does not rewrite these four methods, and rerun the x0.08 if it does.
