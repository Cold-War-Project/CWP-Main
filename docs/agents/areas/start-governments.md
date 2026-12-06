# Start governments: legitimate at start, leaders from the real base

Owner: history and politics (the start data), with the characters roster. Origin: the Indonesia playtest (5 Dec 2026): the republic started "completely illegitimate" and its head of government was flagged a trade unionist although Organized Labor holds under 1% of the clout. Audit and per-country before/after: the start-audit-2 notes outside the repo (`legitimacy.md`).

## The rule (every country)

1. **A starting government must be legitimate under its own government type.** Legitimacy comes from the clout share of the interest groups in government (times the law's `country_legitimacy_govt_total_clout_add`, 25 to 120), from their vote share where there are elections (`..._govt_total_votes_add`), from the head of state's IG being in government (`..._headofstate_add`), less 20 for each government entity above the size allowance and less the ideological incoherence of the governing IGs on the current laws. The levels are Illegitimate under 25, Unacceptable 25-49, Contested 50-74, Legitimate 75-89, Righteous 90+ (`common/legitimacy_levels`). Practical rule used for the start data: **the ruling IGs hold at least 50% of the country's start clout under the start laws**, using as few government entities as the size allowance takes. Between sets that pass, from IGs that backed the regime, the one the legitimacy model rates higher is used (round 3: XIN, EOT).
2. **History first.** The ruling IGs are the real social base of the real government on 1 January 1946 (who governed, through which parties or forces). Where the natural IGs hold under half the clout, the next IG that really backed the regime is added (the army behind a dictator, the landlords and chiefs a colonial state ruled through, the peasants of a peasant party), never one in real opposition.
3. **The head of government is placed where power is** (Jack, 6 Dec 2026, replacing "a leader's IG is the real base of their power" where the two conflict). The ruling set follows the real clout of the start laws, not party labels. Where the real head of government's own IG lacks the clout to rule, he is put in the IG that holds power, with an ideology that stands for what he represented and is valid for that IG (see [characters.md](characters.md), leader placement rule); the laws and the set are not bent to seat his historical IG. Under `parliamentary_elective` (parliamentary republics, parliamentary crowns, dominions) the ruler is the leader of the strongest ruling IG, so the real head of government leads that IG; under presidential rule the president leads an IG in the set; under dictatorial or hereditary rule the ruler is not an IG leader and his IG is in the ruling set (the head-of-state bonus needs it).

## Where it lives

- **Ruling party:** the block's `py:<party>` is the party holding the strongest ruling IG at start; `set_ruling_interest_groups` then sets the whole coalition.
- **Ruling IG sets:** `set_ruling_interest_groups` in `common/history/countries/<TAG> - <Name>.txt` for non-elective countries; for countries with elections (the start election would replace the set) a block in `common/history/governments/cwp_1946_ruling_parties.txt`: next election date, the ruling party, then `set_ruling_interest_groups` (the pattern the GBR fix proved). DDR has its own file (`ddr - east germany.txt`). A country whose start laws move it to an elective government type needs a block too (round 2: BOL, ECU, GUA, VNZ, TUR after the laws-as-practised audit gave them census or universal suffrage); one moved to autocracy needs no election date or ruling party (PRG keeps only its coalition).
- **Leaders:** `tools/character_roster/roster/*.txt`, then `python3 tools/character_roster/gen.py --write`. `tags.py` now accumulates the `activate_law` lines of a tag that has more than one history block (the `zz_cwp_1946_*` files hid the law package for LUX, GBR, CAN and others, which made the roster validator say `?`).
- **Check:** `gen.py` must report 0 errors. For each country, the leader of the strongest ruling IG (parliamentary) or the ruler's IG (otherwise) must be the intended head of government.

## Countries changed

| Tag | Ruling IGs | Share of start clout | Engine band, week 0, before |
|---|---|---|---|
| ABU | landowners, rural_folk, devout | 55% | 50-74 |
| ADE | bureaucrats, petty_bourgeoisie, devout | 50% | 50-74 |
| ALB | bureaucrats, armed_forces | 57% | 75+ |
| AOZ | armed_forces, trade_unions, petty_bourgeoisie | 59% | 50-74 |
| ARG | armed_forces, trade_unions, devout | 50% | <50 |
| AST | trade_unions, petty_bourgeoisie | 68% | 50-74 |
| AUS | trade_unions, rural_folk | 53% | <50 |
| BHN | landowners, devout, industrialists | 65% | 50-74 |
| BOL | armed_forces, petty_bourgeoisie, trade_unions | 46% | <50 |
| BOZ | armed_forces, trade_unions, petty_bourgeoisie | 58% | <50 |
| BRZ | rural_folk, landowners, armed_forces | 57% | <50 |
| BUL | rural_folk, trade_unions, armed_forces | 57% | 50-74 |
| CAN | petty_bourgeoisie, rural_folk, armed_forces | 49% | <50 |
| CHL | petty_bourgeoisie, trade_unions, rural_folk | 56% | <50 |
| CLM | intelligentsia, trade_unions, rural_folk | 51% | <50 |
| CNG | landowners, devout, rural_folk | 57% | 50-74 |
| COS | rural_folk, devout, trade_unions | 52% | <50 |
| CUB | intelligentsia, rural_folk, trade_unions | 52% | <50 |
| CYP | landowners, rural_folk, petty_bourgeoisie | 53% | <50 |
| CZH | trade_unions, petty_bourgeoisie | 60% | <50 |
| DAI | rural_folk, armed_forces, bureaucrats | 55% | 50-74 |
| DDR | armed_forces, trade_unions, rural_folk | 53% | 50-74 |
| DEN | petty_bourgeoisie, rural_folk | 37% | <50 |
| DJI | bureaucrats, industrialists, intelligentsia | 61% | <50 |
| DLA | landowners, devout, rural_folk | 59% | <50 |
| ECU | petty_bourgeoisie, devout, trade_unions | 54% | <50 |
| EGY | landowners, devout, industrialists | 51% | <50 |
| ELS | landowners, devout, armed_forces | 53% | <50 |
| EQA | devout, landowners, rural_folk | 57% | 50-74 |
| ERI | petty_bourgeoisie, devout, landowners | 53% | <50 |
| FEZ | armed_forces, landowners | 50% | 50-74 |
| FIN | trade_unions, rural_folk, intelligentsia | 54% | <50 |
| FOZ | armed_forces, trade_unions, petty_bourgeoisie | 57% | 50-74 |
| FRA | petty_bourgeoisie, devout, rural_folk | 59% | <50 |
| GNB | armed_forces, devout, landowners | 60% | <50 |
| GRE | rural_folk, petty_bourgeoisie | 53% | <50 |
| GRN | intelligentsia, bureaucrats | 60% | 50-74 |
| GUA | petty_bourgeoisie, intelligentsia, trade_unions | 38% | <50 |
| HAI | landowners, petty_bourgeoisie, devout | 55% | 50-74 |
| HND | landowners, armed_forces, devout | 56% | <50 |
| HON | landowners, devout, armed_forces | 51% | <50 |
| HUN | rural_folk, trade_unions | 58% | <50 |
| ICL | petty_bourgeoisie, industrialists | 40% | <50 |
| IDS | rural_folk, armed_forces, devout | 57% | <50 |
| IRE | petty_bourgeoisie, trade_unions | 73% | <50 |
| IRQ | landowners, petty_bourgeoisie, devout | 53% | <50 |
| JAP | rural_folk, landowners | 64% | <50 |
| KKY | devout, rural_folk, landowners | 58% | 50-74 |
| KUR | rural_folk, petty_bourgeoisie | 78% | 50-74 |
| KUW | landowners, petty_bourgeoisie, industrialists | 53% | 50-74 |
| LEB | rural_folk, petty_bourgeoisie | 61% | <50 |
| LIB | landowners, petty_bourgeoisie, devout, industrialists | 58% | <50 |
| LUX | petty_bourgeoisie, trade_unions | 68% | <50 |
| MAO | landowners, petty_bourgeoisie, rural_folk | 64% | <50 |
| MEX | trade_unions, rural_folk, petty_bourgeoisie | 56% | <50 |
| MGL | bureaucrats, armed_forces | 58% | 75+ |
| MGS | devout, landowners, rural_folk | 62% | 50-74 |
| MKU | armed_forces, devout, rural_folk | 51% | 50-74 |
| MLT | armed_forces, devout, rural_folk | 67% | 50-74 |
| MOR | landowners, devout, petty_bourgeoisie | 53% | <50 |
| MTB | landowners, petty_bourgeoisie | 25% | 50-74 |
| MYM | landowners, rural_folk | 70% | <50 |
| NAM | petty_bourgeoisie, devout, intelligentsia | 62% | <50 |
| NEJ | landowners, devout, petty_bourgeoisie | 50% | 50-74 |
| NET | trade_unions, devout | 57% | 50-74 |
| NEW | landowners, industrialists, rural_folk | 55% | <50 |
| NIC | armed_forces, landowners, devout | 47% | <50 |
| NRK | armed_forces, rural_folk | 67% | <50 |
| NZL | trade_unions, petty_bourgeoisie | 70% | 50-74 |
| OMA | landowners, industrialists | 51% | <50 |
| OVM | armed_forces, devout, rural_folk | 52% | 50-74 |
| PAL | landowners, petty_bourgeoisie, industrialists | 51% | <50 |
| PER | petty_bourgeoisie, landowners, industrialists | 52% | <50 |
| PEU | intelligentsia, rural_folk, trade_unions | 47% | <50 |
| PHI | landowners, rural_folk | 68% | <50 |
| PNM | petty_bourgeoisie, intelligentsia, landowners | 47% | <50 |
| POL | rural_folk, trade_unions | 59% | <50 |
| POR | devout, bureaucrats, armed_forces | 50% | <50 |
| PRG | armed_forces, rural_folk, petty_bourgeoisie | 49% | <50 |
| QAT | devout, landowners | 57% | 75+ |
| SAF | petty_bourgeoisie, rural_folk, industrialists | 43% | <50 |
| SDN | bureaucrats, landowners, devout | 51% | <50 |
| SIL | devout, landowners, rural_folk | 67% | 50-74 |
| SLL | landowners, devout, rural_folk | 53% | <50 |
| SML | rural_folk, landowners, petty_bourgeoisie | 54% | <50 |
| SOK | landowners, rural_folk, devout | 51% | <50 |
| SRI | rural_folk, landowners | 82% | 50-74 |
| SWE | trade_unions, petty_bourgeoisie | 73% | <50 |
| SWI | petty_bourgeoisie, trade_unions | 74% | <50 |
| SYR | petty_bourgeoisie, devout, landowners | 54% | <50 |
| THA | devout, landowners, intelligentsia | 46% | 50-74 |
| TUN | landowners, devout, rural_folk | 63% | <50 |
| TUR | armed_forces, intelligentsia, bureaucrats | 28% | <50 |
| URU | petty_bourgeoisie, trade_unions, intelligentsia | 62% | 50-74 |
| USA | trade_unions, intelligentsia, rural_folk (unchanged: the Democratic party's IGs, set by `usa - usa.txt`) | 48% | <50 |
| VNM | armed_forces, bureaucrats, landowners, petty_bourgeoisie | 56% | <50 |
| VNZ | trade_unions, petty_bourgeoisie, intelligentsia | 61% | 50-74 |
| WAU | devout, rural_folk, landowners | 82% | <50 |
| WPP | bureaucrats, devout, petty_bourgeoisie | 54% | <50 |
| XIN | rural_folk, devout | 72% | 50-74 |

Bands: `<50` means the engine counted radicals from low legitimacy in the first week of the save, `75+` loyalists from high legitimacy, `50-74` neither.

## Known limits

- **Not run in the game.** These changes were prepared without a game launch. Expect the owners' first start run to show whether the ruling sets stick (the AI reshuffles governments in months 0-2 where legitimacy is low) and what the bands are. The clout share is necessary, not sufficient: the incoherence term depends on the starting laws, which are a separate audit (laws as practised, not as aspired).
- **Below 50% even so** (the honest base is smaller): ICL, DEN, CAN, SAF, MTB, TUR, THA, GUA, PEU, PNM, PRG, NIC, BOL, ADE, USA (48.5% at start; its observed government is 57%), and the countries left unchanged with a working band (DCR, YEM, LBY, BRU, HKN, SGP, GLC, EWE, STK).
- **Forced by the engine rule (until round 3):** France (de Gaulle on 1 January, Gouin from 26 January, Bidault from June) and Japan (Shidehara) keep a head of government who leads the strongest ruling IG. A hand-over mechanism (a leader change by event, as Brazil's Linhares to Dutra needs) is not built. Indonesia, Finland and the others where the wrong leader was seated are covered by the round-3 leader placement below.

## Round 2 (round-2 start laws; notes `start-audit-2/legitimacy-2.md` outside the repo)

- **Why ruling sets do not hold.** Three engine paths, read from the round-2 probe save (rulers' start dates, government at 1946.11):
  1. **Startup strip.** `STARTUP_MIN_LEGITIMACY_IG_BARRIER = 40` (00_defines): at setup, while legitimacy is under 40, the engine drops ruling IGs whose presence lowers legitimacy. Every non-elective set above its size allowance (autocracy allows 1 entity, oligarchy 3, `country_legitimacy_govt_size_add`) or carrying an IG that disapproves of many laws came out stripped on day 0 with the ruler unchanged: ABU AOZ BHN BOZ FOZ HAI KUW NIC OMA PRG SPA (to the ruler's IG), and the colonial sets that lost Rural Folk (CNG DLA EQA MGS SIL SLL SOK TUN WAU).
  2. **Start election.** An elective country with no `set_next_election_date` in `common/history/governments` votes on 1 January, and the election can replace the set (round 1: Indonesia, Canada, France). The date alone stops it (Japan's block has no party and its set held). EOT, ROM and AZR had no block; they have one now (ROM's set was stripped in the probe, not replaced, so it is not itself evidence of a start election).
  3. **AI reform in the first weeks.** Every elective country's election record starts at 1946.1.1, which opens the free six-month reform window (`REFORM_GOVERNMENT_PERIOD`), and non-elective countries have no last-change date. The AI then picks the best of its top five constellations by legitimacy and political-strategy IG weights (`REFORM_GOVERNMENT_*`, 00_ai). The probe shows rulers replaced on 16-30 January in ARG BRZ CLM COS CUB MEX PEU PNM VNZ (presidential, government below 50) and IDS KUR XIN ROC DAI THA TUR. No script lock exists; a set holds only if it is legitimate and the AI does not score another set higher.
- **The round-2 start laws moved clout.** The sets were sized on CWP2 clout. On the round-2 laws, 23 sets that held at least 50% fall below it (AUS BEL ECU EGY ELS FEZ GRE GRN HON IDS KUR LEB NEJ NET NEW OVM PAL PER SDN SYR TUN VNZ XIN; TUR's CHP set holds 8% under universal suffrage) and the strongest ruling IG changed in 22, which in parliamentary countries seats another leader: IRE (Norton, Labour), SWI (Grimm), NZL (a generated National leader), KUR, XIN, SAF. Round 3 below resolves these by the leader placement rule.
- **Changed in round 2:** IDS rules with the Yogyakarta Republic's base (Landowners, Devout, Rural Folk, Army; 70% of round-2 clout). Landowners are the strongest IG, so Hamengkubuwono IX (Minister of State only from October 1946) led the government instead of Sukarno or Sjahrir (round 3: Sukarno leads the Landowners and rules); VNZ's ruling party is the social democrats (Betancourt leads Trade Unions, which the conservative party excludes); LEB's party is the one of its strongest ruling IG (conservative, Petty Bourgeoisie); new blocks for ROM (Groza, agrarian party, election 1946.11.19), EOT (Abdullah, conservative party, Legislative Council election 1947.10.20) and AZR (date only).
- **Checked by `gen.py --rules`** (check_mod runs it): every starting country with a voting franchise has a governments block with a next election date; each block's ruling party can hold the head of government's IG (the scripted ruler's IG outside parliamentary types, else the first-listed ruling IG, listed strongest first), read statically from the party's `available_for_interest_group` (type and leader-ideology tests only; marginal and franchise tests are not read); the ruler's IG is in the block's set. Limit: for parliamentary types the check trusts the strongest-first order of the list, which it cannot verify without clout; on the round-2 laws the strongest IG changed in 22 countries, so the order needs a probe save to confirm.

## Round 3: leader placement and ruling sets on start-law clout (Jack, 6 Dec 2026)

Jack: "a better, broader, general solution to the historical leader not being in control with enough clout is to just get creative with which interest group the leader in question is a part of, rather than fundamentally manipulating the politics." The as-practised start laws stay strict ([start-laws.md](start-laws.md)); no law falls back to seat a government.

- **Sets:** every history ruling set below 50% of start clout on the round-2 laws (first clout sample of the round-2 probe save) was widened or changed to IGs holding at least half, taken from the regime's real backers where they hold the clout. Autocracies (size allowance 1: ELS, HON, NIC, NEJ, PRG) are left to the engine's startup strip, which keeps only the IGs that add legitimacy.
- **Leaders:** in each country the real head of government on 1 January 1946 leads the IG that rules (roster rows; `gen.py --write`).
- **Election blocks:** every elective country keeps its `set_next_election_date`; DEN, IRE and SWI now name the social democratic party, the one that can hold Trade Unions, their strongest ruling IG (the party is the engine's container, not a history label). `gen.py --rules` 0 errors. Party lines checked against `available_for_interest_group` at start: CAN's liberal party holds Trade Unions (franchise; Educated Professionals 6%, not marginal; Mackenzie King's reformer ideology is allowed); SAF and PER conservative, PEU agrarian, NZL social democrat hold the head's IG. IDS, KUR, XIN (and DDR, FEZ, MOR, MYM, NEW, TUN) have no voting franchise at start, so no party exists and their party line does nothing; `gen.py --rules` now warns on that. Marginal-IG conditions are not read by the check (it has no clout).

| Tag | Ruling IGs (strongest first) | Share (was) | Head of government |
|---|---|---|---|
| AUS | trade_unions, petty_bourgeoisie, rural_folk | 67% (44%) | Figl (ruler) |
| BEL | trade_unions, petty_bourgeoisie, intelligentsia | 75% (46%) | Van Acker, Trade Unions |
| CAN | trade_unions, petty_bourgeoisie | 54% (48%) | Mackenzie King moved to Trade Unions |
| DEN | trade_unions, petty_bourgeoisie | 70% (37%) | Kristensen moved to Trade Unions |
| ECU | petty_bourgeoisie, rural_folk, devout | 55% (48%) | Velasco Ibarra, Petty Bourgeoisie |
| EOT | petty_bourgeoisie, landowners, devout, industrialists | 62% (49%) | Abdullah (ruler, Landowners) |
| FEZ | landowners, devout, armed_forces | 62% (47%) | Thiriet (ruler) |
| FIN | trade_unions, rural_folk, intelligentsia (unchanged) | 54% | Paasikivi moved to Trade Unions |
| GRE | rural_folk, devout, petty_bourgeoisie | 63% (40%) | Sofoulis, Rural Folk |
| GRN | intelligentsia, bureaucrats, devout | 62% (47%) | governor (ruler) |
| GUA | rural_folk, petty_bourgeoisie, intelligentsia | 50% (43%) | Arévalo (president, Intelligentsia) |
| ICL | petty_bourgeoisie, trade_unions, intelligentsia | 84% (38%) | Thors (the 1944-47 Innovation coalition) |
| IDS | landowners, devout, rural_folk, armed_forces (unchanged) | 70% | Sukarno moved to Landowners |
| IRE | trade_unions, petty_bourgeoisie (unchanged) | 71% | de Valera moved to Trade Unions |
| KUR | petty_bourgeoisie, rural_folk, devout | 51% (41%) | Qazi Muhammad moved to Petty Bourgeoisie |
| LEB | petty_bourgeoisie, rural_folk, intelligentsia | 55% (45%) | Riad al-Solh, Petty Bourgeoisie |
| MTB | rural_folk, landowners, petty_bourgeoisie | 56% (21%) | Huggins moved to Rural Folk |
| NEW | petty_bourgeoisie, rural_folk, landowners, industrialists | 58% (36%) | governor (ruler) |
| NZL | petty_bourgeoisie, trade_unions (unchanged) | 75% | Fraser moved to Petty Bourgeoisie |
| OVM | armed_forces, devout, rural_folk, petty_bourgeoisie | 62% (49%) | governor (ruler) |
| PAL | landowners, petty_bourgeoisie, devout | 55% (41%) | High Commissioner (ruler) |
| PER | petty_bourgeoisie, devout, landowners | 53% (47%) | Hakimi (PM on 1 January) moved to Petty Bourgeoisie |
| PEU | rural_folk, devout, petty_bourgeoisie | 57% (40%) | Bustamante (president) moved to Devout |
| PNM | petty_bourgeoisie, landowners, rural_folk | 52% (43%) | Jiménez (president, Landowners) |
| ROC | armed_forces, landowners, devout | 58% (34%) | Chiang (president, Armed Forces) |
| SAF | devout, rural_folk, petty_bourgeoisie | 61% (37%) | Smuts moved to Devout |
| SWI | trade_unions, petty_bourgeoisie (unchanged) | 68% | Kobelt moved to Trade Unions |
| SYR | petty_bourgeoisie, devout, landowners, industrialists | 59% (47%) | al-Quwatli, Petty Bourgeoisie |
| TUR | rural_folk, landowners, petty_bourgeoisie | 60% (8%) | İnönü moved to Rural Folk |
| VNZ | petty_bourgeoisie, rural_folk, trade_unions | 57% (46%) | Betancourt (president, Trade Unions) |
| XIN | devout, bureaucrats, petty_bourgeoisie, rural_folk | 50% (28%) | Elihan Töre moved to Devout |

Not changed: the autocracies above, sets already at 50% or more, and five sets within half a point of it (NET 49.95%, EGY 49.9%, SDN 49.8%, THA 49.6%, TUN 49.6%), which the 50% line does not separate given one probe's clout sample. Open for Jack: in IDS (Sukarno), TUR (İnönü), SYR (al-Quwatli) and LEB (Riad al-Solh) the seated leader is the head of state or party leader, not the 1 January prime minister (Sjahrir, Saracoğlu, al-Jabiri, Sami Solh), while FIN and FRA use the prime minister. ROC's set is the Chinese Civil War area's country; the change touches only its ruling IGs. Devout replaces Industrialists rather than joining them: Industrialists hold 1% of start clout (marginal), a fourth entity is above ROC's size allowance of 3 (−20), and the startup strip removes IGs that lower legitimacy while it is under 40 (model: ROC 20-46).

Model estimate (legitimacy-2 model on the round-2 probe's first save, notes `start-audit-2/start-round3.md` outside the repo; ± one band): countries below 50 at week 0 fall from 68 to 63 with the mod's law weighting and from 46 to 37 with vanilla's `ideological_opinion_impact` (best-fit variant). GRE and OVM get slightly worse (a third or fourth entity above the size allowance), the rest improve or hold. Not run in the game.
