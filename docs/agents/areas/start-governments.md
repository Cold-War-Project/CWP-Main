# Start governments: legitimate at start, leaders from the real base

Owner: history and politics (the start data), with the characters roster. Origin: the Indonesia playtest (5 Dec 2026): the republic started "completely illegitimate" and its head of government was flagged a trade unionist although Organized Labor holds under 1% of the clout. Audit and per-country before/after: the start-audit-2 notes outside the repo (`legitimacy.md`).

## The rule (every country)

1. **A starting government must be legitimate under its own government type.** Legitimacy comes from the clout share of the interest groups in government (times the law's `country_legitimacy_govt_total_clout_add`, 25 to 120), from their vote share where there are elections (`..._govt_total_votes_add`), from the head of state's IG being in government (`..._headofstate_add`), less 20 for each government entity above the size allowance and less the ideological incoherence of the governing IGs on the current laws. The levels are Illegitimate under 25, Unacceptable 25-49, Contested 50-74, Legitimate 75-89, Righteous 90+ (`common/legitimacy_levels`). Practical rule used for the start data: **the ruling IGs hold at least 50% of the country's start clout under the start laws**, using as few government entities as the size allowance takes. Between sets that pass, from IGs that backed the regime, the one the legitimacy model rates higher is used (round 3: XIN, EOT).
2. **History first.** The ruling IGs are the real social base of the real government on 1 January 1946 (who governed, through which parties or forces). Where the natural IGs hold under half the clout, the next IG that really backed the regime is added (the army behind a dictator, the landlords and chiefs a colonial state ruled through, the peasants of a peasant party), never one in real opposition.
3. **The head of government is placed where power is** (Jack, 6 Dec 2026, replacing "a leader's IG is the real base of their power" where the two conflict). The ruling set follows the real clout of the start laws, not party labels. Where the real head of government's own IG lacks the clout to rule, he is put in the IG that holds power, with an ideology that stands for what he represented and is valid for that IG (see [characters.md](characters.md), leader placement rule); the laws and the set are not bent to seat his historical IG. Under `parliamentary_elective` (parliamentary republics, parliamentary crowns, dominions) the ruler is the leader of the strongest ruling IG, so the real head of government leads that IG; under presidential rule the president leads an IG in the set; under dictatorial or hereditary rule the ruler is not an IG leader and his IG is in the ruling set (the head-of-state bonus needs it).

## Where it lives

- **Ruling party:** the block's `py:<party>` is the party holding the strongest ruling IG at start; `set_ruling_interest_groups` then sets the whole coalition. Blocks that name an interest group (`ig:<group>` with a party) make the party of the head of government's group the ruling one instead; see "Ruling party names" below.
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
  3. **AI reform in the first weeks.** Every elective country's election record starts at 1946.1.1, which opens the free six-month reform window (`REFORM_GOVERNMENT_PERIOD`), and non-elective countries have no last-change date. The AI then picks the best of its top five constellations by legitimacy and political-strategy IG weights (`REFORM_GOVERNMENT_*`, 00_ai). The probe shows rulers replaced on 16-30 January in ARG BRZ CLM COS CUB MEX PEU PNM VNZ (presidential, government below 50) and IDS KUR XIN ROC DAI THA TUR. No script lock exists; a set holds only if it is legitimate and the AI does not score another set higher. Since 22 December 2026 this no longer costs a president his office (see "Presidents and cabinet changes").
- **The round-2 start laws moved clout.** The sets were sized on CWP2 clout. On the round-2 laws, 23 sets that held at least 50% fall below it (AUS BEL ECU EGY ELS FEZ GRE GRN HON IDS KUR LEB NEJ NET NEW OVM PAL PER SDN SYR TUN VNZ XIN; TUR's CHP set holds 8% under universal suffrage) and the strongest ruling IG changed in 22, which in parliamentary countries seats another leader: IRE (Norton, Labour), SWI (Grimm), NZL (a generated National leader), KUR, XIN, SAF. Round 3 below resolves these by the leader placement rule.
- **Changed in round 2:** IDS rules with the Yogyakarta Republic's base (Landowners, Devout, Rural Folk, Army; 70% of round-2 clout). Landowners are the strongest IG, so Hamengkubuwono IX (Minister of State only from October 1946) led the government instead of Sukarno or Sjahrir (round 3: Sukarno leads the Landowners; round 3b: Devout, the strongest at setup); VNZ's ruling party is the social democrats (Betancourt leads Trade Unions, which the conservative party excludes); LEB's party is the one of its strongest ruling IG (conservative, Petty Bourgeoisie); new blocks for ROM (Groza, agrarian party, election 1946.11.19), EOT (Abdullah, conservative party, Legislative Council election 1947.10.20) and AZR (date only).
- **Checked by `gen.py --rules`** (check_mod runs it): every starting country with a voting franchise has a governments block with a next election date; each block's ruling party can hold the head of government's IG (the scripted ruler's IG outside parliamentary types, else the first-listed ruling IG, listed strongest first), read statically from the party's `available_for_interest_group` (type and leader-ideology tests only; marginal and franchise tests are not read); the ruler's IG is in the block's set. Since round 3b the order is verified against the setup-clout snapshot (`tools/character_roster/setup_clout.json`, see below); before that the check trusted the list order, and on the round-2 laws the strongest IG changed in 22 countries.

## Round 3: leader placement and ruling sets on start-law clout (Jack, 6 Dec 2026)

Jack: "a better, broader, general solution to the historical leader not being in control with enough clout is to just get creative with which interest group the leader in question is a part of, rather than fundamentally manipulating the politics." The as-practised start laws stay strict ([start-laws.md](start-laws.md)); no law falls back to seat a government.

- **Sets:** every history ruling set below 50% of start clout on the round-2 laws (first clout sample of the round-2 probe save) was widened or changed to IGs holding at least half, taken from the regime's real backers where they hold the clout. Autocracies (size allowance 1: ELS, HON, NIC, NEJ, PRG) are left to the engine's startup strip, which keeps only the IGs that add legitimacy.
- **Leaders:** in each country the real head of government on 1 January 1946 leads the IG that rules (roster rows; `gen.py --write`).
- **Election blocks:** every elective country keeps its `set_next_election_date`; IRE now names the social democratic party (round 3 did the same for DEN and SWI; since round 3b DEN names the liberal party, Venstre, SWI the radical party, the FDP, and LUX the religious party, the CSV, each available to the head's IG), the one that can hold Trade Unions, their strongest ruling IG (the party is the engine's container, not a history label). `gen.py --rules` 0 errors. Party lines checked against `available_for_interest_group` at start: CAN's liberal party holds Trade Unions (franchise; Educated Professionals 6%, not marginal; Mackenzie King's reformer ideology is allowed); SAF and PER conservative, PEU agrarian, NZL social democrat hold the head's IG. IDS, KUR, XIN (and DDR, FEZ, MOR, MYM, NEW, TUN) have no voting franchise at start, so no party exists and their party line does nothing; `gen.py --rules` now warns on that. Marginal-IG conditions are not read by the check (it has no clout).

Shares are on the first clout sample of probe 460eb0c62; on the round-3 probe (e03c2715a) several sets fall below half again (GRN, MTB, GBR, NET, NOR, THA, GUA), not re-derived here.

| Tag | Ruling IGs (strongest first) | Share (was) | Head of government |
|---|---|---|---|
| AUS | trade_unions, petty_bourgeoisie, rural_folk | 67% (44%) | Figl moved to Trade Unions (23 December 2026, when Austria stopped being an occupied subject and became a parliamentary republic) |
| BEL | trade_unions, petty_bourgeoisie, intelligentsia | 75% (46%) | Van Acker, Trade Unions |
| CAN | trade_unions, petty_bourgeoisie | 54% (48%) | Mackenzie King moved to Trade Unions |
| DEN | petty_bourgeoisie, trade_unions | 70% (37%) | Kristensen, Petty Bourgeoisie (round 3b; Trade Unions in round 3) |
| ECU | petty_bourgeoisie, rural_folk, devout | 55% (48%) | Velasco Ibarra, Petty Bourgeoisie |
| EOT | petty_bourgeoisie, landowners, devout, industrialists | 62% (49%) | Abdullah (ruler, Landowners) |
| FEZ | landowners, devout, armed_forces | 62% (47%) | Thiriet (ruler) |
| FIN | trade_unions, rural_folk, intelligentsia (unchanged) | 54% | Paasikivi moved to Trade Unions |
| GRE | devout, petty_bourgeoisie, rural_folk | 63% (40%) | Sofoulis moved to Devout (round 3b) |
| GRN | intelligentsia, bureaucrats, devout | 62% (47%) | governor (ruler) |
| GUA | rural_folk, petty_bourgeoisie, intelligentsia | 50% (43%) | Arévalo (president, Intelligentsia) |
| ICL | petty_bourgeoisie, trade_unions, intelligentsia | 84% (38%) | Thors (the 1944-47 Innovation coalition) |
| IDS | devout, landowners, rural_folk, armed_forces (unchanged) | 70% | Sukarno moved to Devout (round 3b; Landowners in round 3) |
| IRE | trade_unions, petty_bourgeoisie (unchanged) | 71% | de Valera moved to Trade Unions |
| KUR | petty_bourgeoisie, rural_folk, devout | 51% (41%) | Qazi Muhammad moved to Petty Bourgeoisie |
| LEB | petty_bourgeoisie, rural_folk, intelligentsia | 55% (45%) | Riad al-Solh, Petty Bourgeoisie |
| MTB | rural_folk, landowners, petty_bourgeoisie | 56% (21%) | Huggins moved to Rural Folk |
| NEW | petty_bourgeoisie, rural_folk, landowners, industrialists | 58% (36%) | governor (ruler) |
| NZL | petty_bourgeoisie, trade_unions (unchanged) | 75% | Fraser moved to Petty Bourgeoisie |
| OVM | armed_forces, devout, rural_folk, petty_bourgeoisie | 62% (49%) | governor (ruler) |
| PAL | landowners, petty_bourgeoisie, devout | 55% (41%) | High Commissioner (ruler) |
| PER | devout, petty_bourgeoisie, landowners | 53% (47%) | Hakimi (PM on 1 January) moved to Devout (round 3b; Petty Bourgeoisie in round 3) |
| PEU | rural_folk, devout, petty_bourgeoisie | 57% (40%) | Bustamante (president) moved to Devout |
| PNM | petty_bourgeoisie, landowners, rural_folk | 52% (43%) | Jiménez (president, Landowners) |
| ROC | armed_forces, landowners, devout | 58% (34%) | Chiang (president, Armed Forces) |
| SAF | devout, rural_folk, petty_bourgeoisie | 61% (37%) | Smuts moved to Devout |
| SWI | petty_bourgeoisie, trade_unions (unchanged) | 68% | Kobelt, Petty Bourgeoisie (round 3b; Trade Unions in round 3) |
| SYR | petty_bourgeoisie, devout, landowners, industrialists | 59% (47%) | al-Quwatli, Petty Bourgeoisie |
| TUR | rural_folk, landowners, petty_bourgeoisie | 60% (8%) | İnönü moved to Rural Folk |
| VNZ | petty_bourgeoisie, rural_folk, trade_unions | 57% (46%) | Betancourt (president, Trade Unions) |
| XIN | bureaucrats, petty_bourgeoisie, devout, rural_folk | 50% (28%) | Elihan Töre moved to Bureaucrats (round 3b; Devout in round 3) |

Not changed: the autocracies above, sets already at 50% or more, and five sets within half a point of it (NET 49.95%, EGY 49.9%, SDN 49.8%, THA 49.6%, TUN 49.6%), which the 50% line does not separate given one probe's clout sample. Open for Jack: in IDS (Sukarno), TUR (İnönü), SYR (al-Quwatli) and LEB (Riad al-Solh) the seated leader is the head of state or party leader, not the 1 January prime minister (Sjahrir, Saracoğlu, al-Jabiri, Sami Solh), while FIN and FRA use the prime minister. ROC's set is the Chinese Civil War area's country; the change touches only its ruling IGs. Devout replaces Industrialists rather than joining them: Industrialists hold 1% of start clout (marginal), a fourth entity is above ROC's size allowance of 3 (−20), and the startup strip removes IGs that lower legitimacy while it is under 40 (model: ROC 20-46).

Model estimate (legitimacy-2 model on the round-2 probe's first save, notes `start-audit-2/start-round3.md` outside the repo; ± one band): countries below 50 at week 0 fall from 68 to 63 with the mod's law weighting and from 46 to 37 with vanilla's `ideological_opinion_impact` (best-fit variant). GRE and OVM get slightly worse (a third or fourth entity above the size allowance), the rest improve or hold. Not run in the game.

## Round 3b: the seat follows setup clout, not the list order (6 Dec 2026)

The round-3 probe (build e03c2715a: round 3 plus vanilla `ideological_opinion_impact`, first save 1946.11.1) did not seat the intended head in IDS, TUR, JAP, SWI, DEN, SAF and XIN. Read from the save (each character's ruler and IG-leader start dates, the IGs' first clout sample):

- **Wrong IG at setup (IDS, SWI, DEN, XIN; also FRA, GRE, LUX, PER):** under `parliamentary_elective` the engine seats, on 1 January, the leader of the ruling IG with the most clout at that moment. Round 3 placed each head in the IG that was strongest in an older probe (460eb0c62), and the setup clout moved between builds: for IDS, XIN and GRE the round-2 build's own probe (8b5b7ad0a, before round 3 and the law weighting) already had the new order, so the round-2 election blocks and sets (government membership from day 0) moved it; DEN, SWI, FRA, LUX and PER flipped between 8b5b7ad0a and e03c2715a. Pop attraction depends on leader popularity, government membership and loyalist/radical shares; which of these did it is a hypothesis, not measured. Setup clout in the probe save: IDS Devout 26.8% against Landowners 26.3% (Natsir seated on 1 January; Landowners only overtook later, and the ruler is not reseated without a government change), SWI Petty Bourgeoisie 35.0% against Trade Unions 31.4% (generated Comtesse), DEN Petty Bourgeoisie 40.6% against 31.1% (generated Leuenbach), XIN Bureaucrats 19.5% against Devout 12.6% (then the AI reform of 27 January kept Bureaucrats on top: Yaqub Töre). FRA (Rural Folk 24.2% against 22.5%: de Gaulle seated only after the June election), GRE (Devout 40.1% against Rural Folk 11.2%), LUX (Trade Unions 36.3% against 29.9%: Rasquin, not Dupong) failed the same way, and in PER Devout (23.4% against 19.8%) was the strongest ruling IG, though the save cannot show who sat on 1 January there: Hakimi (75) is gone from the save, Petty Bourgeoisie had a new leader from 28 February (probably his death), and Kashani's seat dates from a re-seat on 21 March. No head was stripped of his IG leadership at setup.
- **Seated, then lost in play (not changed; no forced outcomes):** TUR İnönü ruled from 1 January; the scheduled 21 July 1946 election brought Devout into the government as its strongest IG, and its generated leader Hamza Bey took over on 22 August. JAP Shidehara (73) ruled from 1 January and is gone from the save by 16 April 1946 (vanilla mortality; in the round-2 probe he lived), so Rural Folk's new leader Tachibana became Prime Minister. SAF Smuts (76) ruled from the first week and was retired by the engine on 20 October 1946 (flag `retired`, all roles gone; old historical characters retire this way in every probe, e.g. Bevin, Blamey); Selkirk took Devout and the premiership.

**Rule (every country):** the head of government leads the strongest ruling IG on the **setup clout of the current build**: `tools/character_roster/setup_clout.json`, made by `setup_clout.py` from a probe's first save (first weekly clout sample of each IG, 1 to 22 January by country; clout is recomputed about every four weeks, so it still holds the setup value). The governments block lists that IG first. `gen.py --rules` errors when the first-listed ruling IG of a parliamentary country is not the strongest in the snapshot, or when that IG has no roster leader, and warns on a near tie (under 3 points: FRA 1.7, IDS 0.5, which one probe cannot settle). Re-run `setup_clout.py` on the next probe after any change to start laws, sets or leaders; the snapshot is valid only for the build it was taken on.

Moves (Jack's placement rule, ideology valid for the IG): IDS Sukarno to Devout (ethno-nationalist; Natsir no longer leader, Hamengkubuwono IX leads Landowners again); SWI Kobelt back to Petty Bourgeoisie (social liberal; Grimm leads Trade Unions again); DEN Kristensen back to Petty Bourgeoisie (Hedtoft leads Trade Unions again); XIN Elihan Töre to Bureaucrats (ethno-nationalist, the Turkestan independence leader: traditionalist is not valid there, and theocrat is valid outside Devout only under theocracy laws, which `gen.py`'s static trigger reading accepts by mistake); FRA de Gaulle to Rural Folk (reformer: Gaullist is not valid for Rural Folk; Coty off); GRE Sofoulis to Devout (moderate); LUX Dupong to Trade Unions (moderate: Christian democrat is not valid there; Rasquin off; party: the religious party, the CSV); PER Hakimi to Devout (moderate; Kashani off, Qavam leads Petty Bourgeoisie again). Not run in the game; the moved leaders' popularity shifts pop attraction toward their new IG, which should widen these margins, but the next probe must confirm the seat in IDS and FRA.

## Ruling party names (21 December 2026, Steam release list)

The ruling party slot follows the interest group the head of government leads, so its historical name has to sit on that slot. Before this, South Africa showed the National Party under Smuts, Ireland Labour under de Valera, Austria the Socialists under Figl, Chile the Communists, and Mexico, Brazil, Cuba, Peru and Greece a generic or wrong name.

- **Name follows the interest group, not the slot.** The first Forge start of the batch (9eaf7051e) showed that the head's group often joins another slot than expected (SAF Devout in the religious party, MEX and GRE without an agrarian party in government). So each of the six main party files in `common/parties` first asks whether the head's group sits in it and then uses the historical name; the old slot carries the name only while that group has no party. The governments block makes that group's party the ruling party, with the fixed slot as fallback. Head's group: SAF ig_devout; IRE ig_trade_unions; AUS ig_trade_unions while a Christian Democrat leads it (`cwp_aus_unions_with_peoples_party`), else ig_rural_folk; CHL ig_petty_bourgeoisie; MEX ig_rural_folk; CUB ig_petty_bourgeoisie; GRE ig_devout; PEU ig_devout; GUA ig_petty_bourgeoisie; COS ig_rural_folk; CLM ig_intelligentsia; PHI ig_landowners; URU ig_petty_bourgeoisie. BRZ keeps the slot rule (agrarian = PSD): Dutra leads the Armed Forces, which may have no party.
- **Whole parties govern (22 December 2026, day-0 screens of c563dc9b7).** In all 14 countries checked, `set_ruling_interest_groups` seats a listed group only if the strongest member of its party is listed too, and then seats the whole party. Inferred from screenshots, not documented. It would explain the empty Peruvian government (the listed groups in parties led by stronger landowners), the missing head's group in CHL, CUB and CLM, and Educated Professionals staying in the British Liberal opposition.
- **Repair (untested in game):** while the 1946 president himself leads his group, `cwp_ig_backs_1946_president` weights (+200 or -200, end of `join_weight`) shape his party: CHL Petty Bourgeoisie and Rural Folk in the liberal slot (Radical Party); CUB Petty Bourgeoisie with Rural Folk in the agrarian slot (Authentic Party); CLM Intelligentsia and Rural Folk with Trade Unions in the social democratic slot (Liberal Party); PEU Devout, Rural Folk and Petty Bourgeoisie in the religious slot, landowners out (National Democratic Front). When he goes, the ordinary weights apply and the parties may reshuffle. A head's group without a party can still sit in government (CHL, if Intelligentsia is marginal and no liberal party forms; then no party is named Radical). GUA and CLM name the social democratic slot after the head's party while his group has no party.
- **Left as they are (superseded 23 December, see below):** the other party in government in IRE (Fine Gael), GRE (People's Party), MEX and URU (Communists), because the coalition needs that group's clout or its labour leader is a communist; and GBR Educated Professionals. Changing them changes who governs.
- **Austria's gap:** if the unions under Figl sit in the social democratic slot, that slot is named the People's Party and no Socialist Party shows, although the Socialists were his partners. When someone other than a Christian Democrat leads the unions, that party becomes the Socialist Party at once, without an election, and the People's Party name moves to Rural Folk's party. Raab's Petty Bourgeoisie most likely sits in the conservative slot, which is named the Austrian Business League (the People's Party's business wing) meanwhile.
- **Later in the campaign** the name stays with the group's party, as every 1946 name stays with its slot. If the group joins a party outside the six files (communist, fascist, military), the historical name is not shown.
- **When the main name sits elsewhere,** the leftover slot takes a splinter party's name: CLM liberal = Liberal Revolutionary Movement, CHL radical = Democratic Radical Party, PHI liberal = Democratic Party (from memory, not checked against a source).
- `gen.py --rules` reads only the `py:` fallback of these blocks, not the interest group branch.
- **Other names:** SAF agrarian = National Party, IRE agrarian = Clann na Talmhan and radical = Labour, GUA radical = Popular Liberation Front (it left the Revolutionary Action Party in 1946), BRZ conservative = Republican Party.
- **EWE (Togo)** now has laws, state capacity and a ruling set, copied from WAU. **CYP** is a British puppet only (it also had a dominion pact).
- **To check in game:** the party shown in government on day 0 for each tag above, and that the coalitions still hold. `setup_clout.json` predates the lobbying bonus and the steeper wealth curve, so a new setup probe is due; the near ties (IDS, FRA) may flip.

## Presidents and cabinet changes (22 December 2026)

- **Cause.** Within months of the start the presidents of CHL, CUB and PEU gave way to the leader of the strongest group in the new government. GUA and CLM changed too. The AI reforms a government that starts below 50 legitimacy, and the mod's eight presidential types carried `new_leader_on_reform_government = yes`, the parliamentary rule, so each reform also seated a new president. Vanilla's standard presidential democracy has `no`. The December start probe above already showed it in ARG, BRZ, CLM, COS, CUB, MEX, PEU, PNM and VNZ, before the lobbying bonus and the wealth curve.
- **Fix.** All eight types now have `no`: a president keeps the office through cabinet changes and goes at an election, by death, or by coup, revolution or a change of government type. Parliamentary types keep `yes`, except that the minority-rule republic is one type for both presidential and parliamentary constitutions, so a parliamentary one now also keeps its leader. The oligarchic and technocratic republics hold no elections, so there a president stays until death, coup, revolution or a new government type (vanilla makes those types dictatorial and leaves the field unset).
- **Test start (b967df4ae, to 1 July 1946, error.log clean).** Held: PEU, GUA, BRZ, COS, PNM, VNZ, USA, LIB. An election still seats a new president (CLM, 5 May, Ospina Perez).
- **Open: a second cause.** Still replaced: ARG (17 January, Peron), CLM (18 January, Rural Folk), MEX (21 January, Landowners), CUB (10 March, Rural Folk) and CHL (29 March). From the 1 April 1946 save:
  - The old president's group is out of government in ARG (only Trade Unions are in) and MEX (Armed Forces, Devout, Landowners, Petty Bourgeoisie are in), but in government in CUB (Petty Bourgeoisie, with Rural Folk) and CLM (Intelligentsia, with Rural Folk). BRZ held although Dutra's Armed Forces look to be out (uncertain reading). So "the group left the government" does not explain all of them.
  - CHL: Rios is alive (health 0.2, `cancer` trait) but Pezet has replaced him as leader of Petty Bourgeoisie and became president with it. The presidency seems to follow the group's leadership there.
  - PEU, GUA, COS, PNM, VNZ, USA and LIB held with the president's group in government.
  - Not ruled out: a cabinet reform still seats the leader of the strongest ruling group in some cases, and the countries that held had no reform. Next test: compare each country's governing groups on 1 April with its start set, and log the date of each reform (`on_government_reformed`) and each new ruler (`on_new_ruler`). ARG, CLM and MEX were in an election campaign when it happened; CUB was not.
- **Also to check:** legitimacy where the cabinet leaves out the president's own group; the USA scandal entry (a cabinet change no longer ends it) and `je_cwp_latam_populism` (a Trade Unions president now comes mainly by election).
- **Follow-up:** the coup event's "hand power back" option (`events/cwp_coup/cwp_coup_events.txt`) only takes the Armed Forces out of government where there is no franchise; in an oligarchic or technocratic republic the general stayed president (fixed 23 December, below).
- **Names on day 0.** Parties re-sort only at the first monthly updates, so the corrected 1946 party names in CHL, CUB, CLM, PEU and GUA appear by about March.

## First update after 0.3.0 (23 December 2026, untested in game)

- **Likely second cause (guess).** On 1 April 1946 every president who held had his own group in government (gov-apr.md and rulers-b967.md in the project files). gov-apr.md calls Dutra "bureaucrats, NOT in government", but he leads the Armed Forces (rulers-b967.md), which govern. In CUB and CLM the president's group was missing on the day-0 screens and had returned by April under another president. In ARG and MEX it was out in April, after the change on 17 and 21 January; who governed before is not known (MEX started at legitimacy 3). So a reform may replace a president whose group does not govern at that moment, although the type says `no`. CHL is unexplained: Pezet took over from Rios in the same group, so there the presidency followed the group's leadership.
- **Why the 22 December weights did not help on day 0.** Parties are sorted before the governments are seated and again only in the first months. `cwp_1946_ig_joins_party` (common/scripted_effects/cwp_1946_party_effects.txt) now moves the groups in the governments block itself, before the ruling party is set; the `join_weight` lines keep them there. `cwp_1946_ig_leaves_party` takes Landowners out of that party in MEX, PEU and GRE. It uses `add_ig_to_party` and `remove_ig_from_party`, which vanilla defines but never calls, so check them first in game. The weights also hold on 1 January before the leaders are seated.
- **Coalitions.** One party is one government entity, so this also removes the extra parties and their legitimacy cost:

| Tag | Party slot (name) | Groups | Notes |
|---|---|---|---|
| MEX | agrarian (PRI) | Rural Folk, Trade Unions, Petty Bourgeoisie | The party's peasant, labour and popular sectors. Fidel Velazquez (CTM secretary-general since 1941) leads Trade Unions instead of Lombardo Toledano, who is still in the country; no Communist Party in government |
| URU | social democratic (Colorado Party) | Petty Bourgeoisie, Trade Unions, Educated Professionals | Batlle Berres moved to Trade Unions as a reformer, instead of a generated communist |
| IRE | social democratic (Fianna Fail) | Trade Unions, Petty Bourgeoisie | While de Valera is Taoiseach. Lemass leads Petty Bourgeoisie; Fine Gael goes into opposition |
| GRE | religious (Liberal Party) | Devout, Petty Bourgeoisie | Only while Sofoulis is Prime Minister; Landowners kept out, Rural Folk no longer in the ruling set (56% of setup clout without it) |
| GBR | social democratic (Labour) | Trade Unions, Educated Professionals | While Attlee is Prime Minister |
| ARG | social democratic (Peronist Party) | Trade Unions, Armed Forces | Only while Farrell is president; the February 1946 election still chooses his successor |
| CHL, CUB, CLM, PEU | as on 22 December | as on 22 December, CUB Rural Folk added | Now also on day 0 |

- **When the leader goes** the ordinary weights apply and the party may split (MEX after Avila Camacho in particular). Watch whether the PRI survives the July 1946 election.
- **To check in game (day 0, 1 April and 1 July 1946):** no new error.log lines from the party effects; parties, governing groups and legitimacy of the ten tags; the rulers of ARG, CLM, CUB, CHL and MEX. Rios has the `cancer` trait and may still go by himself.
- **Removing a president by script** (`common/scripted_effects/cwp_presidency_effects.txt`): `cwp_president_leaves_office` (the abuse-of-power scandal's new option to resign, cwp_usa.42) and `cwp_military_returns_power` (cwp_coup.5: a civilian leader replaces the general in a republic without elections, and civilians join a government the officers held alone).
