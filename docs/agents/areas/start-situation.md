# Start situation: the 1946 buildings history, rebuilt by rule

Goal (Jack, 2026-11-26): before release, refactor the starting situation country by country so that GDP is in line
with history, industries sit in sensible places, there are no crippling shortfalls, every country has some
construction to start with (within what it can pay: see the S1 cuts), and armies and navies match reality. The audit (one file per country, regional
summaries, two plans and the judge's merged plan with its slice list S0-S13) lives in the start-audit notes outside
this repo. This file holds what landed and the rules the tool applies.

Ownership: this thread owns `common/history/buildings` sizing. It does not edit institutions, arable land, AI
construction logic or army sizing scripts; those go to their owners as hand-offs (listed in the judge plan).

## The tool: `tools/start_history`

Stdlib Python, run from the mod root, export-ignored like `tools/econ_bench`.

```
python3 -m tools.start_history check                 # round trip, duplicate state/owner blocks, lock rules
python3 -m tools.start_history rows > rows.tsv       # one row per create_building
python3 -m tools.start_history gates --save SAVE [--before LIST --after LIST]
python3 -m tools.start_history gaps [--write]        # ports, railways, offices from gaps_1946.tsv
python3 -m tools.start_history s1 --save SAVE --reference REF [--base CWP2] [--write] [--report OUT.md] [--json OUT.json]
python3 -m tools.start_history s2 --save SAVE --reference REF [--base CWP2] [--pack DIR] [--regions FILE] [--write] [--report OUT.md]
python3 -m tools.start_history s5 --save SAVE --reference REF --pack DIR --save-rev REV [--base CWP2] [--s2-base REV] [--tags T,..] [--write] [--report OUT.md] [--json OUT.json]
python3 -m tools.start_history s5 --calibrate --save PROBE --save-rev PROBE_REV --pack PROBE_PACK --pre-pack DIR --k TAG=k,.. --base CWP2 [--write]
python3 -m tools.start_history s6 (the s5 options) [--s2-tip REV]
python3 -m tools.start_history s7 (the s5 arguments)  # eastern Europe (east_europe.py)
python3 -m tools.start_history s8 (same arguments as s5)
python3 -m tools.start_history s9 --save SAVE --reference REF --pack DIR --save-rev REV [--base REV] [--s2-base REV --s2-head REV] [--tags T,..] [--write] [--report OUT.md] [--json OUT.json]
python3 -m tools.start_history s10 --save SAVE --reference REF --pack DIR --save-rev REV [--base CWP2] [--tags T,..] [--write] [--report OUT.md] [--json OUT.json]
python3 -m tools.start_history fleets --navies TSV --bases TSV --names TSV --summary TSV [--s1-json JSON] [--write] [--update-navies] [--report OUT.md]
python3 -m tools.start_history s4 --armies ARMIES.tsv --data DATA_DIR --reference REF [--floor-data PROBE_PACK] [--base REF] [--write] [--update-armies] [--report OUT.md]
python3 -m tools.start_history s13-pred --save SAVE --reference REF --sources S6=JSON@PROBE,.. [--measured PROBE:T+T] [--s10-probe SUMMARY:REPORT] [--since REV] --out PRED.tsv
python3 -m tools.start_history s13-set [--set FILE] [--base REF] [--write]      # fixed rows in s13.tsv
python3 -m tools.start_history s13 --pred PRED.tsv --save SAVE --reference REF --data DIR --pred-data OUT --armies TSV --navies TSV --bases TSV --names TSV [--floor-data PROBE_PACK] [--base REF] [--write] [--json OUT]
python3 -m tools.start_history refill --measure --save SAVE --save-rev REV --control CTL --control-rev CREV [--table TSV] [--provisional] [--force]
python3 -m tools.start_history refill [--table TSV] [--state-cap 0.25] [--block-cap 0.5] [--band 0.9,1.1] [--majors T,..] [--write] [--report OUT.md] [--json OUT.json]
```

`--base REF` regenerates from the buildings files as committed at REF, with blame at REF: the way to re-run a slice
on a newer CWP2 instead of rebasing its output.

- `parse.py` reads every `create_building` with its byte span, state, owner, ownership entries, reserves,
  subsidies and PMs. `emit.py` re-renders a block from its tree. **Round trip:** re-rendering every block and
  reassembling the file gives back the original bytes on all 18 files (BOM, LF/CRLF and comments are kept,
  because only the rewritten spans change). The 22 hand-formatted monument blocks in `16_special.txt` do not
  render canonically and are never rewritten.
- Every block the tool writes carries a `# start_history <TAG> <rule>` comment on the line above; a re-touched
  block has its comment replaced. Removed blocks leave no comment; the S1 table lists them per country ("blocks removed").
- **Duplicates.** `check` fails on a state/owner pair that has two `region_state` blocks, unless `locks.tsv` lists
  it as a known duplicate (then the pair is locked). There is none since S2 merged the CZH `STATE_MORAVIA` pair
  (`00_west_europe.txt`). It also warns about one building twice in a state, e.g. monuments created both in a
  region file and in `16_special.txt` (Big Ben, the Eiffel Tower, the Statue of Liberty, Cristo Redentor, the
  Djenne mosque).
  In the game the later block wins (read from the 1946.1.1 save of c8c858588): leftover trade centres in `16_special.txt` cut
  Egypt's from 9 to 3 and Cambodia's from 3 to 2 until 26 Dec 2026. Only monuments may stand in both files. During play
  `create_building` adds its levels to a standing building instead.
- **Locks.** `locks.tsv` (other threads may append rows: tag, state, building, commit, mode, reason) plus the
  blame rule: a block whose data lines `git blame` gives to a commit other than the bulk generators (f61a8147b,
  15db926c9, c7999a7f7) is locked unless `overrides.tsv` names that commit for that building with a reason. Locks with a commit also close a state/owner pair to new rows when one of its rows carries that commit (the
  Java enclaves). A `floor` row lets a block grow but not shrink: `locks.check` returns *allowed* on the first
  matching floor row. A pass that must not grow another thread's blocks cannot trust that answer, because a floor
  row ahead of a tag lock shadows the lock (`refill` therefore treats floor rows as untouchable). A slice
  that re-sizes something another commit sized adds an override and says so. Note that a re-run on the tool's own
  output needs an override for the slice's commit; slices regenerate from current CWP2 instead of rebasing.
  **Locks carve-out (steel recipe, 3 Dec 2026):** an output-preserving recipe carry may touch a locked block, and
  nothing else may. When a building's recipe changes for every block in the game, a locked block keeps its owner's
  sizing in output, not in levels: `shares.py` rule 4 migrates locked steelworks blocks at equal steel (levels
  max(1, round(old steel / new steel per level)), route kept), tags them `shares: recipe carry (locked block, output
  kept)` and lists each one in its report. The lock's owner is told and may resize its own blocks afterwards.
- `model.py`: `GDP_pred = GDP_save + sum(d_levels x VA_per_level x 52) / r_tag`, VA per level per country and
  building from `tools/econ_bench/save.py` on a 1946.10 observer save, a type new to a country at the world median
  times the country's price index. Government, military and construction buildings have **no direct GDP effect**:
  they sell nothing, the budget pays their goods and wages, and the save's GDP does not subtract them (producing
  buildings' VA alone is ~0.91 of GDP, median over tags over 2M). Their demand for goods is not modelled.
- `report.py` writes the S1 tables; `war_damaged.py` the S5 report. `fit.py` solves one k per country on a spec's
  elastic rows (S5 on); `geo.tsv` holds the per-state weights of each tag's sectors, filled for the S5 tags.

## Model gates (S0, 1946.10 save of 0345d8eb1)

- **Held-out types: FAIL.** Fit on half the building types, predict the other half with world median x price
  index: a median 72% of the 81 tags over £2M land within 15% over 20 random splits (54-78%; the gate asks for
  80%). The fallback is the weak part: VA per level varies a lot between countries (PM mix, loss-making
  buildings). Slices that add types new to a country must probe and refit (judge plan step 3) rather than trust
  it. S1 does not depend on it.
- **ARG barracks change 7615ff12b: not testable as specified.** No observer runs isolate it: it reached CWP2 in
  the same staging batch as the private-ownership change (f54194144), which raised every economy's GDP 25-50%.
  The model predicts 0 (barracks are government-paid). Measured instead: ARG GDP over its nine Latin American
  peers, 19 runs before vs 45 after, +2.6% (95% bootstrap -2.3% to +8.0%), consistent with 0.

## Construction rule (S1, branch `history/start-construction`)

Points from the sector = k x min(target x aim, GDP_pred), on top of the free 10; a basis under £4M gives 0 levels.

| | value |
|---|---|
| k | 0.25; 0.35 for FRA ITA NET BEL LUX GRE AUS POL CZH HUN YUG RUS JAP AOZ BOZ FOZ DDR PHI; 0.15 under 1,000 GK$ per head |
| aim | 1.0; 1.2 for RUS and JAP; 0.75 under 1,000 GK$ per head |
| target | Maddison 1946 GDP / 0.92 (start-audit `reference.tsv`) |
| PM | steel framing (2 points) only where the country's own steel, cement and glass output is at least 1.5x the sector's need and the save's literacy is at least 35% (it reads about half of real 1946 literacy); brick and wood (1 point) elsewhere and in every puppet or protectorate (no `colony` pacts exist in history). Dominions and occupation zones are judged on their own economy. `country_type = colonial` is a vanilla leftover (set on CAN, AST, CLM, VNZ...) and is not used. |
| cap | full-use weekly cost (inputs at the save's prices plus measured wages) at most 30% of weekly income and 60% of the surplus with current construction spending added back; otherwise levels are cut and reported |
| placement | most populous incorporated states (history pops), about one state per 4 levels, in proportion, capped by the technology max level per state (`modern_urbanism` 15, `enclosed_arcades` +5, `modular_tower_crane` +10, `prefabricated_buildings` and `sky_lobbies` +5 each: 20 at society tiers 1-2, 15 at 3-5, NET 25) and 3% of the state's population in jobs |

Points per level and inputs are read from `common/production_methods/13_construction.txt`. Since `econ/construction-cost` (2026-12-07: goods per point about 3x vanilla, 2,144 / 1,620) the history's construction sectors are floor(total / 3) per country of the S1 output (684 -> 209 levels, 1,585 points; the 23 countries with 1-2 levels keep only free construction); k still holds, since it was set in points when a point cost about 2,100, and the `# start_history <TAG> S1 construction k= basis=` comments predate the cut. The labour cap reads the PM's jobs a level (1,000) instead of 5,000. ROC and PRC are locked
(Chinese Civil War thread), as are the Java enclave rows. The S1 report (before/after per country, cuts) is in
the start-audit notes.

**American construction, 2 Jan 2027.** The division by 3 left the USA with 57 levels, and the 61 of July 1946 bought goods for 6% of what its buildings earned; most other large countries stood at 15 to 30%. Measured in two runs of
52f082ad3: the American investment pool held 41 weeks of its own spending in July 1946 and 100 in February 1947, because builders, not money or private orders, were short, and under Interventionism half of all construction works for the government. The AI doubled the sectors during 1947 (69 to 132), and the pool was used up
(4 weeks) only by 1956. In March 1950 it held 36 weeks in one run, 80 in the other. Fixed investment was 11.9% of American GDP in 1946 and 15.1% in 1947 (BEA, FRED series A007RE1A156NBEA; it includes equipment, so the comparison is loose); construction goods came to about 4.5% of game GDP.
`methods_1946.tsv` now gives the USA 120 levels, 163 glassworks (were 117), 81 cement plants (were 63), and 21 more levels of steel and tools, in place of a few jobs in other trades. This breaks the caps of the S1 rule on purpose: don't let a re-run of S1 cut it. Expected: perhaps 2 to 4% more
GDP in early 1947 (GDP rose 3.7% in the year the AI doubled the sectors itself, all causes). It won't empty the pool by 1950, when even 188 to 207 sectors didn't. The budget comes out about even in 1946, with 50 million in hand and no debt: check that the AI
doesn't close sectors, and compare sectors and GDP in 1950 and 1956 with both runs of 52f082ad3. Britain and the
Netherlands also start low (4 to 5%), but Britain is above history in 1950 already, so both stay.

**Run of ee82ac86e to 1956: keep it.** American GDP in 1950 is the same as without it (1,302B), so the 2 to 4% didn't come. What it gives: glass at +7% in February 1947 and +17% in March 1950 (+38 and +43% in
two earlier runs), cement +16% (+28 and +40%), cars +14% (+23 and +24%), and investment money that is spent instead of idle in 1947 to 1950. In 1956 glass is at +26% (+35% in 52f082ad3) with 245 glassworks and GDP is 11% higher, but the search for short goods is in that run too.

Findings to carry forward:

- The save's literacy is about half of real 1946 literacy for developed countries (GBR, SWE, CAN, AST 46%, JAP
  42%, RUS 41%), so the test uses 35% (about 70% real); at 50% only the USA and Ireland qualified. Steel and brick cost about the same per
  point, but brick needs twice the labourers per point. The literacy gap belongs to the start-SoL thread.
- 83 tags end with no sector: a basis under £4M (game GDP or target) or the surplus test.
- The surplus test cuts countries that ran a deficit in the 1946.10 save to few or no levels (NET, NOR, CZH, HND
  and others): the slice report lists them.

## Strip and legality, paired with supply (S2, branch `history/start-cleanup`)

`cleanup.py` applies the rows of `tools/start_history/s2.tsv` (one row per change, each with a reason and a source)
and three global rules. `gamedata.py` reads production methods, groups, map caps and starting technologies.

- **Rows (`set`, `keep`, `kit`, `nokit`, `defer`).** Refineries in markets with no crude go to the real 1946
  centres the audit files name; phantom rigs go; consumer electronics (the only PM is `pm_televisions`) are cut to
  radio-era scale where an audit says so (GBR, FRA, AOZ, DDR, NOR, NZL, SAF, AUS); the real supply is added at the
  **US ratio**, stated in the file header: 94 US rig levels for ~234 Mt of 1946 crude (2.5 Mt a level), 620 US
  refinery levels for ~245 Mt of runs (0.4 Mt a level). Khuzestan +7 rigs and Abadan 40, Saudi 3 rigs, Kirkuk,
  Burgan, Bahrain (rig 1, Sitra 6), Haifa 7, Ploiesti +2 rigs, Venezuela 2 -> 21 rigs, Trinidad (rig 1, refinery 6),
  Curacao/Aruba 45 (NET), Zistersdorf, Lispe, Digboi, Syriam.
- **`defer` rows are not applied.** The GBR metropolitan and Italian refinery cuts wait for the slices that cut those
  countries' fuel consumers (S5/S6): those refineries ran unshort and made about a fifth of the world's refined fuel.
  With them stripped too, fuel supply falls to ~0.69 of demand (pops included) against ~0.94 with them kept; crude
  would go to ~44 instead of ~49.
- **Kit rule.** In tags under 1,500 GK$ per head (plus the `kit` tags, minus `nokit`: the slices that redesign them),
  every block of a modern heavy-industry type (`KIT_TYPES`) with at most 6 levels goes, except `keep` rows (RISCO
  steel, Rhodesian explosives and chemicals, the Katanga acid plant, Ras Tanura, Lutong, La Libertad).
- **Anachronisms.** Computer manufactories go except the USA's and 3 in Britain (tabulators). No prefab PM was left.
- **CZH merge.** The first `region_state:CZH` block in `STATE_MORAVIA` (Bohemia's share of the 15db926c9 seed; the
  game loaded only the second) is merged into Bohemia, levels added to Bohemia's blocks or copied there with the
  ownership region renamed, and the duplicate `s:` block is removed. The model counts those levels as new.
- **PM legality** on every surviving block except construction (S1's): agro trucks -> manual transport,
  `pm_citrus_orchards` -> `pm_no_secondary`, electronic metrology -> none, and in a state/owner with no power plant
  every PM with an electricity input -> the best PM of its group without one that the country has the technology for.
  Electric base PMs with no alternative (copper lines, vacuum tubes, Hall-Heroult, rotary kilns, nylon) are reported.
- **Power plants.** `pm_oil_fired_plant` (refined fuel, gas-turbine era) -> `pm_coal_fired_plant` where the country
  has `mass_electrification`, with levels x 160/110 so the plant keeps its electricity (347 -> 470 levels): 1946
  thermal power ran on coal, and the swap takes ~10k/wk of refined-fuel demand off the market that loses the
  phantom refineries, against a ~24k/wk coal surplus in the save (coal demand 97k -> 109k on 121k). The model
  counts the added plant levels as new VA (USA +£5.7M), which overstates GDP: output per level falls.
- Phantom rigs in the countries of later slices (BOZ, AOZ, GBR, ITA, DDR, CAN, RUS) are `defer` rows: they feed the
  refineries left in place.
- Naval administration in coastal states only is S3's.

Overrides added for S2 (`overrides.tsv`): the rebuild bulk port and error-fix commits, the ownership regenerator,
a syntax repair, and three targeted passes whose rows S2 only moves or re-PMs (urban jobs, trade capacity, Austrian
ownership) or re-sizes with a source (the GBR trim's TV plants). Rows of other commits stay locked and are listed in
the slice report (`pm_locked`).

The model now also reads per-building goods from the save (`model.building_goods`) for the oil and fuel balance.
Findings to carry forward:

- **The game's fuel economy is built on the phantom refineries.** World refined-fuel output in the 1946.10 save is
  ~62k/wk and clears near base price; refining sized at the US ratio everywhere would make well under half of that,
  because fuel demand (combustion plants, cars, shipyards, logistics) comes from the same oversized industries. Cut
  refining only together with the consumers it supplies.
- **Crude stays short at the US ratio.** The USA itself demands ~1.4x its crude at its own levels (rigs 57% staffed,
  catalytic refineries and oil-feedstock chemical plants). Economy thread (hand-off E2).
- Removing the kit lowers GDP in colonies whose real staples are still missing (MOR, MKU, TUN, IRQ, SYR, EGY): S9/S10
  add them.

## War-damaged economies (S5, branch `history/start-war-damaged`)

`war_damaged.py` applies one spec per country, `tools/start_history/specs/<TAG>.tsv` (JAP AOZ BOZ FOZ DDR ITA GRE RUS
MGL), one row per building with its total, distribution, PM, class, reason and source:

- **Classes.** `fixed` (primary, heavy industry, staples, mines: the total is set), `elastic` (offices, services,
  trade, banks, food, furniture, consumer textiles, hotels, media, telecoms: total = round(k x nominal)) and `strip`.
- **Distribution.** `geo:<sector>` (weights in `geo.tsv`), `scale` (the tag's current split, in proportion) or
  explicit `STATE_X:w` weights. States outside it lose the building; locked blocks keep their levels and count toward
  the total; map caps (all owners) and arable land clip the allocation and are reported, and a new rural block goes
  only where the state's `arable_resources` list the building.
- **PM.** `-` keeps the country's PMs (new blocks copy its most common set); a PM list applies to new blocks; a list
  starting with `=` is set on every block of the building (DDR's crude-oil fired power plants to coal).
- **Fit.** `fit.py` solves k in [0.3, 2.0] so that the prediction equals target x aim (aim 1.2 for RUS and JAP,
  0.75 under 1,000 GK$ per head, else 1.0). If the slice would add more than 3 pp of unemployment, the goal rises in
  5% steps up to 1.2 x aim (inside the band), keeping more of the elastic rows and their jobs. RUS, DDR, GRE and MGL
  have no elastic rows (their specs set every total; see below).
- **Prediction.** `model.py`'s baseline-plus-delta, measured from the history the save ran on (`--save-rev`): a cut
  block is predicted at min(after, the save's level), growth beyond that history adds on top of the save. Plus
  three knock-ons the S0 model left out: financial districts (their levels equal the levels they own, 1:1 in the
  save), urban centres (about one level per 100-170 urbanization) and labour. Freed workers (removed levels x jobs x
  the save's staffing) take new positions first, then the vacancies of profitable kept buildings (adding their VA per
  worker), then subsistence room (vacancies plus 25,000 places per arable unit freed from commercial farms, ranches
  and logging; 62,500 for rice paddies). The rest is unemployment, over salaried + unemployed as in S2. Subsistence
  levels follow free arable land (1946.10 save: subsistence levels = arable - rural buildings, to the unit, in
  wholly-owned states).
- **Checks** in the report: per-tag budget (income scaled with GDP, expenses with S1's sector), S1's basis
  (re-run S1 only if it moves more than 25%), domestic coverage of the main industries' inputs at the save's rates
  (tag level: BOZ and FOZ trade in their occupiers' markets), and S5's change to the world crude and fuel balance on
  top of S2's after state (`--s2-base`).

Overrides added for S5 (`overrides.tsv`): the bulk commits S2 overrode, the urban-jobs pass 24c393241 (S5 reports the
jobs it frees), S2's own commits, cb7262316 for the building types it re-sizes, and cd184ab9d for AOZ's trade centres.
`locks.tsv` gains the RUS-owned Manchurian states (Shengjing, Southern and Northern Manchuria, Hinggan) for the Chinese
Civil War thread. Barracks (S4), naval administration (S3), construction (S1), administration, universities and
railways are not in any spec.

Findings to carry forward:

- **Full employment caps how low GDP can go.** The game's buildings pay £5-20 a worker a year of value added; the
  1946 targets need ~£4 in the German zones. Cutting offices frees millions of workers, and only subsistence room
  absorbs them at near-zero value added. AOZ had almost none (27 subsistence levels: logging and commercial farms
  used the arable land), so its spec returns part of the land to peasant farms; BOZ and AOZ both land at 1.20 of aim
  under the jobs rule. The arable-land floor was computed from a 1946 save in which those peasants worked
  in factories (arable-land owner).
- **The world's crude and fuel balance rests on phantom capacity.** Stripping the zones' and Italy's phantom rigs
  takes world crude demand/supply from 1.50 to ~1.65; stripping Italy's refineries takes fuel supply/demand from 0.94
  to ~0.85. S5 moves them to the real fields and refinery sites at the same size instead (economy thread, E2).
- **Landlocked AOZ cannot import**, so its coal, steel and fuel stand in for what came from the Ruhr and abroad
  (Germany thread: a Bizone market).
- **War damage shows as subsistence.** JAP, ITA and the zones move millions of workers into subsistence farms: SoL and
  radicals need a probe (start-SoL thread).

**The probe correction (S5, judge plan 2.1 step 3).** `--calibrate` takes the quick probe of the slice as the model's
save (VA per level, levels, per-state labour from `model.state_labour`) and `--save-rev` the commit it ran; `--k` sets
each elastic tag's k' = k x aim / probe GDP without refitting. A tag still out of band then gets a spec fix. In this
mode unemployment is a per-state balance: the probe's jobless plus workers freed against the probe's history, minus new
positions and the state's subsistence room, against the tag's pre-slice rate (`--pre-pack`). Spec rows of class
`absorb` (total = share in percent) add that building in each state whose jobless exceed the pre-slice rate + 2 pp of
its population. Split states get a region's resource cap by their share of its provinces (`gamedata.state_shares`),
which matches the game's "can only support N" for the Ruhr (3 of 4 provinces: 41 of 55) but not everywhere: for
AOZ's Westphalia sliver the game allowed 3 against the rule's 10, so AOZ has no coal there, and the rule is an
approximation (stricter than the game elsewhere). Calibration unemployment is over population, as the probe brief asked;
over salaried + unemployed (S2's convention) the same numbers read about 2-4 times higher.

Findings from the S5 probe (1946.8):

- **Subsistence absorbs only where the land is.** The national model sent freed workers to subsistence room in other
  states; in the probe Kanto's paddies were full and 2.3M of JAP's 3.7M jobless sat there (AOZ Franconia 0.7M, BOZ North
  Rhine 0.7M). Urban jobless do not migrate to rural subsistence within seven months.
- **Demand falls with the jobs.** VA per level fell well below the 1946.10 save's (JAP services ~£3 a worker a year):
  the cut economies' own demand collapses, which the linear model does not see. The refit uses the probe's VA.
- **Trade centres carry exports.** They have no VA in the model, but cutting them choked trade: capacity was (nearly) fully used
  at the cut size (DDR 85 of 85, BOZ 431 of 431, ITA 994 of 1,013, against 263, 602 and 1,606 used in the 1946.10 save),
  and the DDR read 0.46 of aim (0.87-1.08 in two S4-branch probes at the same date). DDR and ITA are back at their
  pre-S5 size, BOZ at 110 (148 before S5).

## North Atlantic economies (S6, branch `history/start-north-atlantic`)

`s6` runs the S5 machinery (`war_damaged.py`, `fit.py`, `specs/<TAG>.tsv`) on 26 tags: USA CAN NEW GRN MEX GBR IRE
MLT CYP ICL AST NZL SAF FRA BEL NET LUX SPA POR SWI SWE NOR DEN FIN AUS TUR. Aims as in S5 (FRA 1.05: the judge's band
is 0.13-0.18 of the USA). The per-tag report (GDP, levels by building and state, jobs, input coverage, budget) is in
the start-audit notes (`s6-north-atlantic.md`). What S6 adds to the tool, for S6 only (S5 regenerates unchanged):

- **Labour cap.** New positions count at the save's staffing of their type (a relocation is neutral) and are filled
  by freed workers, then by the tag's jobless and subsistence workers; the value added of the added levels falls with
  the share left empty. **Labour rule:** if more than 5% would stay empty, the fit lowers k until they are staffed.
- **Capped resources** (mines, rigs, hydro, fishing) go only where the state region lists them.
- **Spec additions:** `scale!STATE_A,STATE_B` distributions; an optional 8th column `va`: `median` (added levels at
  the world median VA per level, for a save economy broken by a cause the spec removes) or `pm` (levels valued at
  their blocks' PMs and the save's prices, fully staffed: farms after S2's PM fix).
- **World oil** starts from S5's after state: S2's analysis plus the history change from S2's final commit to the
  base (`--s2-tip`).
- **S1 re-run** (the S1 rule with the slice's predicted GDP) for any tag whose construction basis moves more than
  25%: SPA 7 -> 12 brick, SWI 0 -> 3 steel. Overrides for S1's own commits allow it.
- Agriculture's share of GDP (farms; with forestry and fishing) per tag in the report.

Overrides added for S6 (`overrides.tsv`): the bulk commits S5 overrode, S2's own commits, the airport pass 7b77b65b8
(git gives it the structural lines of neighbouring blocks), the GBR trim 47cdb4898 (S6 re-sizes Britain toward the
same band), the bulk tech/cap reconcile f4cf06105, the Austrian ownership move 54acca0bd, and S1's 27fa9b4b0 and
f07804f9b for the S1 re-run. Trade centres sized by cd184ab9d stay locked.

Findings to carry forward:

- **The USA anchor holds** (predicted 1.01; the workforce pass of Dec 2026 lowers it, see workforce.md): relocations keep national totals, so they move GDP only through the farm,
  fishing and wine rows. Agriculture with forestry and fishing reaches ~5% of GDP; farms alone ~3% (the judge's 5% is
  not met), because farm goods sell at 0.3-0.8 of base in the save (gluts the slices are cutting).
- **The model's labour pool is national.** The US relocation leaves 11 states with net new positions above a quarter
  of their population (Oregon, Hawaii, the Carolinas, Michigan, Ohio...); a per-state cap is the follow-up.
- **Small rich economies are labour-bound.** SWI, LUX and DEN employ their whole workforce in the save at low value
  added per worker; adding buildings only adds empty levels. S6 swaps phantom low-value jobs for real high-value ones
  and they land at ~0.75 of aim; NEW is short of people (0.59 of its real population).
- **Refining still carries the world's fuel.** GBR's deferred cut stops at 249 -> 170 (with Curacao/Aruba 45 -> 75) to
  keep refined fuel supply/demand at 0.95; the audit's ~14 would take it to ~0.82.
- **The map decides several placements** the audits wanted elsewhere (Texas oil 26, Minnesota iron 45, no Sudbury or
  Porcupine in Ontario, no western beet sugar, no wheat in most of the Corn Belt); each spec row says so (map owner).
- **Budgets:** GBR goes into deficit at its target GDP (~-£0.4M/wk predicted); BEL and AUS slightly. Judge risk 1.

**S6 probe correction** (1946.10 probe of the slice; same `--calibrate` mode as S5's, now shared by `s6`). k' = k x aim /
probe GDP, absorb rows in the states the probe left jobless (GBR East Anglia, West Country, Jamaica; NET Holland,
Friesland, Gelre; Puerto Rico), trade centres back near their pre-slice size where the cut size ran at full staffing
(TUR IRE NOR FIN BEL MEX NET), spec fixes for SPA and TUR. Tool additions: a building is not placed for a country
without its unlocking technology (the game refuses it: SPA lacked Early Highrises); absorb rows round and respect
technology; the S1 rule is also re-run where the probe itself ran a deficit and S1's affordability test cuts (GBR
construction 37 -> 31), with S1's basis read from the pre-slice pack. Findings:

- **Labour-bound economies do not respond to added buildings.** SWI read 0.30 against a model 0.75: its workforce was
  fully employed and new levels stayed unstaffed. SWI, DEN, LUX (and NEW, short of people) stay out of band after the
  correction; the fix is value added per worker (economy thread), not more levels.
- **Cuts bite harder than the model says and additions realise less** (IRE, NET, BEL, TUR cuts 1.5-1.7x; SWI additions
  0.03x, SPA 0.78x): the corrected table, which rests on absorbers, is optimistic.
- **NET's deficit is not a buildings problem**: the theatre army and non-building budget lines exceed what any
  plausible Dutch GDP pays (military/institutions).

## Eastern Europe (S7, branch `history/start-east-europe`)

`east_europe.py` runs S5's machinery (specs, distributions, locks, caps, arable, fit, jobs rule, report) on
`specs/<TAG>.tsv` for POL CZH HUN ROM BUL YUG ALB, replacing the 15db926c9 seed (Finland's industrial mix,
government-owned, spread over each country's states by population, with no farms, mines or logging). It changes only
what that seed needs:

- **Baseline without the CZH duplicate.** The save loaded only the second CZH `STATE_MORAVIA` block, so the first
  (merged into Bohemia by S2) is left out of `--save-rev`'s history and its levels count as new.
- **Price index for new types** = the tag's index over its unshort, staffed types (input shortage <= 0.05, staffing
  >= 0.9; 1.0 with fewer than four). The plain index read CZH 0.30, BUL 0.55, HUN 0.58 in a Soviet market where POL reads
  1.20: input starvation, not prices.
- **Recovery.** In CZH (share 1.0), YUG and BUL (0.5) a type that ran at an input shortage >= 0.2 recovers that share
  of the gap to the median x that index, on kept and added levels, because S7 supplies the missing coal, iron, wood and
  grain. It is reported as its own part and is the first thing the probe checks (CZH at share 0.5 needed k 1.83 instead of ~1.4).
- **New blocks:** the tag's ownership pattern for the building, else f54194144's default (manor houses for farms,
  ranches and plantations; the state for power, ports and government buildings and in YUG and ALB; a financial district
  otherwise). PMs: the tag's most common set, else the world's most common set the tag has the technologies for;
  explicit manual PMs where a one-country market cannot supply chemicals, explosives or clippers (YUG, ALB).
- **Coverage** at the blocks' own PM rates (the save's rates only where the block was staffed and supplied) with a
  Soviet-market column; **S1 re-run** (`rerun_s1`) for tags whose basis moves more than 25%, with S7's GDP and income
  (override row for S1's own commit 27fa9b4b0), using S7's aims.
- **Displaced subsistence:** a new rural level takes a level of arable land from the subsistence farms, so their VA per
  level is subtracted (S5's prediction removes their places but not their output).
- **ROM** aims at 1.3x its target (the audit's 1938-based estimate, inside Jack's 1.5x), not the low-income 0.75, in
  the fit and in the S1 re-run.

Findings to carry forward:

- **Agrarian economies stop short.** With every primary sector the map allows, BUL (0.76), ALB (0.77 of its 0.75 aim)
  and YUG (0.78) land at the band's lower edge with k clamped at 2.0: commercial farms add little value per worker in
  the game (wheat ~£3k a level a year, subsistence less), so the gap is the economy thread's E1, not more buildings.
- **Vanilla's Polish states:** STATE_GREATER_POLAND holds Warsaw, Lodz, Radom and Czestochowa (CWP's loc names its hub
  Poznan); STATE_UPPER_SILESIA is the Opole-Katowice basin; STATE_LESSER_POLAND is Lublin.
- **Missing map caps** put real mines in neighbouring states: Bor copper (Eastern Serbia has none), Jiu coal (Southern
  Transylvania), Bosnian and Pernik coal (none placed). Map thread.
- **Thin markets glut.** One-country markets (YUG, ALB) and a bauxite or glass surplus in the Soviet market are valued
  at world median VA by the model but sell at the floor: size exporters to the market, not to the 1946 tonnage.
- **Isolated markets.** YUG (market 20) and ALB (21) trade with no one; a port needs clippers, and no shipyard PM is
  legal without the automobiles technology, so S7 adds none there. ROM and BUL ports sit in the Soviet market.
- **Nationalised industry.** Poland and Czechoslovakia had nationalised mining and heavy industry by 1946, but the new
  blocks copy the f54194144 private pattern; CZH's financial districts have negative value added (no professional
  services), which costs ~£3.6M of predicted GDP. Ownership question for the economy thread.

## Asia (S8, branch `history/start-asia`)

`asia.py` runs S5's machinery (`war_damaged.WarDamaged`) on HND PAK SRI MYM NEP BHU MLD THA VNM DAI MYY SGP BRU IDS PHI
PPN WPP AFH STK NRK HKN MAO (`python3 -m tools.start_history s8`, same arguments as `s5`, with `--base` at the pre-S8
revision a7255dcb3: freed workers are counted against the history being replaced, so a run on S8's own output is not
idempotent). Specs in
`tools/start_history/specs/<TAG>.tsv` use explicit state weights or `pop` (the tag's history population); S8 adds no
rows to `geo.tsv`. Blame-rule overrides for S8 are in `overrides_s8.tsv` (read in addition to `overrides.tsv`): the
bulk commits 55b6a3b64, f54194144 and 3e97a8091, and S1's 27fa9b4b0 for the construction re-run.

- **Pakistan is a virtual tag.** It has no history: the decolonization effect hands it six HND states during the run,
  and the 1946.10 save has it. S8 treats HND's blocks in PUNJAB, SINDH, EAST_BENGAL, BALUCHISTAN, QUETTA and
  PASHTUNISTAN as PAK's for the spec and the prediction; new blocks there stay in `region_state:HND` and are owned by
  `c:HND`.
- **Model additions.** New types at the world median x the tag's clean price index, clamped to [0.5, 1.0]; levels added
  beyond twice the save's count take min(own VA, that median), because a thin market's own VA is scarcity (HND tea
  £6.4k a level, median £2.0k); displaced subsistence as S7; input coverage from PM rates with HND, PAK and NEP as one
  market.
- **Ownership.** New food and furniture blocks in tags under 1,000 GK$ a head go to a manor house in the state
  (household and bazaar industry; not NRK, a command economy, or STK): a financial-district owner adds a district level
  per level owned, and the Asian districts run at a loss for want of professional services. A modelling stopgap for
  Jack's sign-off. New blocks of a type the tag lacks take the first PM of each group it has the technology for
  (1930s-40s methods), not the world's most common set.
- **Aims.** HND and PAK at 0.35 of target (Jack: India and Pakistan may sit at 0.35-0.45 at release, E1 owns the rest);
  the rest by the global rule (STK reads 1.32 of its 0.75 aim because its subsistence sells near base: a question for
  Jack).
- **Proxies (judge 3.5)**, labelled in the spec reasons: jute and abaca as cotton (the Hooghly mills as textiles), rubber
  as sugar plantations in the rubber districts, tin as lead, palm and copra as fruit (`banana_plantation`).
- **Locked and left:** the Java states (Dutch enclaves), DAI (DRV Tonkin, 50127a461 and e9a16ce96), the CCW blocks
  (blame), IDS military industry, cd184ab9d's trade centres, railway floors, S2's oil rows, and every barracks,
  conscription, administration, university, naval administration and construction block.

Findings to carry forward:

- **India's gap is subsistence pricing, not missing buildings.** With the real modern sector (steel 14, coal 45, cement
  9, mills 93, tea 38, railways 44) and household industry at twice its nominal size (food 400, furniture 100), HND
  reaches 0.32 of target and PAK 0.32. THA, IDS, NRK, NEP and AFH stay at 0.2-0.55 of aim for the same reason (E1).
- **Plantations displace paddy.** A plantation level takes a level of arable land (62,500 rice-paddy places) for 10,000
  jobs; Ceylon, with 31% too many pops, keeps 15 textile levels (handloom and coir) so the slice adds no unemployment.
- **Stripping placeholders costs colonial budgets.** SGP, PPN and WPP turn to small deficits in the model: their
  locked administration and universities were sized for the phantom economies, under a colonial tax package that took
  22-94% of GDP (institutions and politics owners). This fails the slice's "no new deficit tag" gate pending a waiver.
- **The map lacks slots** for Benguet and Bulolo gold, Burma's oil fields, East Bengal jute and Agra/Awadh wheat (map
  owner).

**S8 probe correction** (1946.8 probe of 3dc326e67). `s8` takes S5's `--calibrate`, `--pre-pack` and `--k` (the S5
correction e634e5156 is merged in; the regeneration base is a7255dcb3 with it, local ref `history/start-asia-base`).
k' = k x aim / probe GDP only where the 1946.8 and 1947.2 saves both put a tag out of band (SGP); the other tags keep k
or stay clamped. Findings:

- Pakistan is created days before 1946.8 in this run, so it has no GDP sample there and HND's figure is India alone
  (0.28 of target). By 1947.2 the first-pass history read HND 0.33 and PAK 0.31. After the correction the model (on
  the 1946.8 slump) reads HND 0.301 and PAK 0.23: PAK is below the 0.30 gate until a probe of the corrected history.
- Household industry has a market limit: India's 400 food levels sold groceries at £149 VA a level against the £862
  the first pass assumed. The correction halves them and adds handloom textiles and port trade centres.
- Cutting trade centres chokes exports, as in S5: PHI's 124 -> 4 left 44 of capacity against 306 used, part of its fall
  13.1 -> 6.5; it gets 30 back as its one correction. THA's capacity fell 60 -> 17 without an S8 cut (cause unknown);
  Bangkok's added trade centres are speculative. The model gives trade centres no VA, so neither is in its numbers.
- The game gave Brunei's sliver of NORTH_BORNEO no oil or fishing slot (Seria needs a map fix) and accepted the
  Maldives' wharf in CEYLON; S8 applies no province-share rule (a rounding share rule would fit every S8 case).
- Still out of band after the correction (model): PAK, MYY, PHI, THA (trade not modelled), MYM, IDS, NEP, AFH, BHU,
  MLD, DAI (locked), BRU, PPN, WPP. Gates failed: PPN is a new deficit tag; world fuel supply/demand is 0.89 on the probe
  (inherited, S8's increment is nil).

## Latin America and MENA (S9, branch `history/start-latam-mena`)

`latam_mena.py` (`s9` subcommand) runs S5's spec and fit machinery on 42 tags: BRZ ARG CHL CLM PEU VNZ CUB GUA HAI DCR
URU HON PRG ELS ECU NIC PNM BOL COS and EGY SYR IRQ PER NEJ ADE YEM KUW ABU OMA BHN QAT LEB PAL EOT KUR TUN MOR LBY FEZ
SDN ERI DJI (MEX is S6). Aims: Maddison / 0.92, 0.75 under 1,000 GK$ a head, VNZ at Maddison. The branch first merges
the decolonization thread's Libya split (LBY holds Tripolitania and Cyrenaica, FEZ only the Fezzan) and re-applies
S1/S2 to the moved blocks. Blame-rule overrides for S9 live in its own `overrides_s9.tsv`. Regenerate with `--base`
set to the commit S9 was generated on (the S1 re-run and blame read the tree at that commit).

What the module adds to S5's prediction:

- LBY/FEZ targets re-divided after the split; FEZ is valued bottom-up, LBY gets the pair's joint prediction minus FEZ.
- Added levels of a type new or nearly new to a tag use the world median x the tag's price index clamped to 0.5-1.5
  (own VA only from >= 3 save levels at >= 50% staffing); removed levels use the tag's measured VA.
- Jobs are netted per building over a tag's states, so relocations neither free nor add workers.
- **Labour bound:** after the fit, k falls until net new positions are at most 70% of the pack's subsisting +
  unemployed workers; the report flags tags above 50%. Tags with only fixed rows (KUW, QAT, FEZ) are not bound,
  only flagged.
- A type new to a tag takes each group's basic PM its technology allows; rows for buildings its technology does not
  unlock are dropped (tier-4 societies have no radio or telephone).
- The S1 rule is re-run on the predicted GDP where the construction basis moves by more than 25%.

Findings to carry forward:

- **Labour, not buildings, caps GDP in the richer Latin American tags.** A worker makes £1-2 of VA a year on a farm,
  £6-15 in services and light industry; URU, VNZ, PNM, NEJ need £8-15 a worker and have small subsistence pools.
  Argentina has none at all (every level ~43% staffed), so cutting its phantom industry lowers predicted GDP
  (0.75 -> 0.69): its manufacturing was moved to the littoral at the same totals rather than cut.
- **Oil by value equals S2's US ratio** (a rig level makes ~£140k a year at the save's price): no oil row changed.
  VNZ lands at 0.36 of the PPP target, about 1.0 of the audit's nominal reading (~£10M); a decision for Jack.
- Microstate GDP (ERI, ABU, DJI) sits in financial districts and urban centres that no history row sizes.
- Arable lists block some audit items (wheat in Santa Fe/Tucuman, tea in Corrientes, rice in Ecuador, dates in Basra,
  Nejd, Oman, Tunisia): map owner.

## Sub-Saharan Africa (S10, branch `history/start-africa`)

`africa.py` runs the S5 machinery on 29 specs (SOK CNG KKY GLC EQA TNZ DLA OVM MKU MTB MGS WAU SLL SML LZO NAM RWD BUG
BMB GAM SIL LIB TSW ZZB GNB ESW BST EWE ETH), each distribution written as explicit `STATE_X:w` weights (no `geo.tsv`
rows). Its blame-rule overrides are in `africa_overrides.tsv` (slice S10), read on top of `overrides.tsv`. SAF is S6's.

- **Proxies (Jack, 26 Nov, decision 3.5):** cocoa -> coffee plantation, palm and copra -> banana plantation,
  groundnuts -> millet farm, sisal -> cotton plantation, rubber -> sugar plantation (labelled, rubber districts only:
  LIB, SOK, CNG, DLA), diamonds -> gold mine, tin -> lead mine. Spec reasons say which rows are proxies.
- **Mines by value (decision 3.6):** a level is ~US$6M of 1946 output, anchored on the Copperbelt (~190 kt -> 11) and
  Katanga (~155 kt + cobalt -> 11); gold at $35/oz is ~0.17 Moz a level. The report's gold table gives every
  producer's implied level (SAF ~70, CAN ~16, USA ~9, AST ~5, GLC ~5). Where the map has no resource for a proxy
  (diamonds in Kasai, Lunda, Kono, SWA; gold in Kilo-Moto, Geita; coal at Luena) nothing is placed.
- **Model rules added for thin economies:** levels added to a type the tag holds fewer than 3 levels of take the
  region's median VA per level; removed levels take the tag's own measured VA; new rural levels displace subsistence;
  a resource building gets no room where the state has no cap for it; missing `region_state` blocks are created
  (WAU in Ivory Coast and Outer Hausaland) after checking the owner in `common/history/states`.
- **Elastic k at most 1, budget rule:** S10 never grows the generic package (k capped at 1.0). After the fit and the
  jobs rule, a tag in deficit has its goal raised in 5% steps up to 1.25 x aim (1.4 for CNG and LZO).
- **Ownership:** new blocks copy the tag's pattern; new ports and railways without one are country-owned (as every
  port and railway in the history is), other types take the financial-district default.
- **S1 re-run:** for tags whose construction basis moves more than 25% the S1 rule is re-applied (S1's commit
  27fa9b4b0 has an S10 override for construction only).
- **Price check:** for the goods the slice changes, the world price after under fixed demand (inferred from the save's
  price with the game's `price = base x (1 + 0.75 x (D - S) / min(D, S))`) and pooled over the pop need's goods.

Findings to carry forward:

- **Groundnuts as millet add jobs, not GDP:** the millet farm earns ~£10-40 a week a level, so the groundnut economies
  (Senegal, northern Nigeria, the Gambia) get their GDP from ports, oil mills and other crops (economy thread, E2).
- **Cocoa in coffee is the binding price constraint:** ~+60 coffee levels move the coffee price from 0.60 to ~0.48 of
  base with fixed demand (0.59 pooled with tea and wine); African cocoa at tonnage would be ~70 levels on its own.
- **Some GDP cannot be removed by buildings:** GAM and TSW have save GDPs about twice their buildings' value added
  (r 0.40 and 0.53), so they stay at 2-5x their tiny aims; ZZB's excess is its 5x pops (S11).
- **Colonial administration was sized to the phantom revenue:** cutting the generic industry puts KKY, DLA, EQA, MTB,
  SLL and NAM into small deficits (institutions thread, I1).
- **Map gaps:** STATE_SOMALILAND's `arable_resources` have no banana, sugar or cotton (Italian Somalia's Juba and
  Shebelle plantations), Katanga has no coal or hydro resource, Transvaal's gold cap was 12 (the Rand needs ~45-70; S13 raised it to 48).

## 1946 populations (S11, branch `history/start-pops`)

Pass: every tag's history pops within 0.75-1.33 of its 1946 population in the start-audit reference (Maddison 1946,
or the estimate stated per tag there). Edits are in `common/history/pops`; each changed `region_state` block carries an
`# S11 (1946 populations):` comment with the figure, its source and the old size, except TIB's two blocks, which
are kept byte-identical to `history/ccw-start` so the branches merge cleanly. No other tag's total changed.

| tag | before (M) | after (M) | 1946 (M) | what changed |
|---|---:|---:|---:|---|
| YEM | 2.24 | 3.87 | 3.87 | the YEM and ADE blocks were identical copies; Zaydi Shia ~45%, Shafi'i Sunni ~55%, Yemenite Jews 45k |
| ADE | 2.24 | 0.72 | 0.72 | Aden Colony and protectorates, Sunni Arab with Indians, Somalis and Jews in Aden |
| XIN | 1.76 | 0.70 | 0.70 | the block repeated ROC's Uighur and Kyrgyz numbers; now the Three Districts, Kazakhs the largest group (Benson 1990) |
| TIB | 2.01 | 1.09 | 1.10 | Lhasa and Ngari as on `history/ccw-start` (same hunk; Han 470k -> 5k, no Kachin) |
| WPP | 5.40 | 0.70 | 0.70 | contemporary Dutch estimate |
| ZZB | 1.31 | 0.25 | 0.25 | 1948 census 264k: Shirazi/Swahili (`shona`, Sunni), Arabs, Indians (`gujarati`) |
| PPN | 1.92 | 1.30 | 1.30 | both states scaled by 0.68 |
| NEW | 0.19 | 0.32 | 0.32 | 1945 census; a third Catholic (`anglo_canadian` with `religion = catholic`) |
| NET | 31.54 | 26.01 | 23.08 | Java enclaves (Batavia/Buitenzorg/Bandung 1.5M, Semarang 0.3M, Surabaya 0.5M with their Dutch pops) instead of 7.84M by province share |
| IDS | 43.58 | 49.12 | 63.61 | the enclaves' surplus Javanese and Chinese, in the same three states |
| NRK | 11.07 | 9.20 | 9.30 | Hwanghae 2.81 -> 1.70M, the Seoul-state part 1.66 -> 0.90M |
| STK | 15.45 | 17.31 | 19.37 | the North's 1.87M as refugees and repatriates (Seoul +1.2M, Yangho +0.67M) |
| YUG | 16.17 | 16.17 | 15.45 | Kosovo 3.48 -> 0.93M (no Greeks), the rest to the Serbian states, Croatia, Slovenia and Vojvodina by the 1948 census |

Rules and findings:

- **The Java enclave design stands.** NET still owns the same provinces and urban buildings; only the population in
  them was resized to the cities. The enclaves' staffing stays well inside their workforce (jobs 0.3-0.6 of it).
- **Moves stay where the land is.** Every state that gained pops has the subsistence room (arable land not used by
  rural buildings, x25,000 peasants a level, x62,500 for rice) for its workforce less its building jobs, with this
  branch's buildings and with the S7/S8 branches'. Slovenia is ~11k short on this branch's buildings and has room on S7's.
- **Employment after the cuts.** On this branch's buildings PPN's Eastern New Guinea (jobs 1.35x its workforce) and
  Bougainville (2.1x, already 1.4x before) have more jobs than workers, and WPP (0.98) and ADE (0.89) are near full;
  S8's and S9's buildings bring them to 0.5-0.95. For S13: size these with the S8/S9 buildings, not this base.
- **Still short or wrong, not fixed here:** Java holds ~37M against ~48M (the reference's IDS assumes all of Java and
  Sumatra), so IDS stays at 0.77; Java's Chinese pops (7.5M, ~0.6M real) and Dutch Borneo (4.05M, ~2.3M real) are
  culture and size errors left for a later pass. Tags outside the band that S11 does not own: ABU, ERI, MAO, GRN,
  QAT, PRC (Chinese Civil War) and PAK/HND/RUS, whose start totals change at runtime (Pakistan's release, Manchuria).
- SoL and radicals need an observer run; the cut blocks were the ones carrying most of the 1946.10 save's
  unemployment (ADE 190k, XIN 743k, ZZB 195k).

## 1946 culture shares (branch `fix/start-pops-1946`)

Rule: culture shares in `common/history/pops` follow the real population of about 1946-50 (a named census or estimate per
state, in the `# pops-1946:` comments). Movements before 1 Jan 1946 are applied, and so are the post-war transfers decided
in 1945 (Potsdam transfers of Germans, the Polish-Soviet exchange, Japanese repatriation); later ones are not (Partition,
1948, the Istrian exodus, Operation Vistula, emigration to Israel). A share is fixed when it is off by 8 points or more, or
is at least 4% and three times the real share; Jewish communities are also checked per country (off by 2x and 50k).
Labels use the closest mod key (`min` for Hokkien/Teochew, `bihari` for Bhojpuri and Indo-Caribbeans, `han` + sunni for
Hui, `arab` + oriental_orthodox for Copts). In South Asia a relabel keeps each person's religion. Kept on purpose:
Sakhalin's Japanese (37%, repatriation agreed Dec 1946) and Kaliningrad's Germans (12%). Totals are kept except: POL's excess 2.36M Germans moved to the DDR (POL
23.96M, DDR 18.00M), 335k Koreans from Chugoku to Busan, and West Micronesia's Japanese removed (0.56M -> 0.11M; its
buildings had 3.8x more jobs than workers; `fix/start-homelands` trimmed them from 169k jobs to ~36k, workforce 44k,
by hand: telecommunications, skyscrapers, hotels, service sectors, food industry and textiles dropped, banana 6 -> 2,
government administration 2 -> 1, `specs/USA.tsv` kept in step; the S6 probe rows were not re-run). Homelands follow the
corrected pops (rule: indigenous or long-settled and about 10% or more of the 1946 population, or a majority): the
homelands that branch had added for KUBAN and ROSTOV ukrainian, TOBOLSK tatar, DZUNGARIA mongol and UZBEKIA kazak were
dropped, 23 qualifying ones added (`homelands.md` in the start-audit-2 notes). Per-block before/after: `pops-1946.md`.

**Homelands without pops (19 Dec 2026).** The same rule applies in reverse: a homeland whose culture has no start pops in the
state *because of* the post-war repatriation or the 1941-44 deportations is dropped, since the engine's cultural-minority
movement otherwise fights a `dp_secession` for it (all 7 observer runs had a Japanese-rebel war against the USA over West
Micronesia). Dropped: `japanese` in STATE_WEST_MICRONESIA, `tatar` in STATE_CRIMEA, `mongol` (Kalmyks) in STATE_KALMYKIA. A scan
of every `add_homeland` against the start pops found other zero-pop homelands, left alone on purpose because their zero is a
label or map choice, not a post-war removal (`patagonian` on Brazilian and Paraguayan states, Armenians and Kurds in eastern
Turkey, `uzbek` in Akmolinsk, Manchu in Amur and Trans-Baikal and similar): they are outside this rule and are a separate
audit.

## Fleets (S3, branch `history/start-fleets`)

`python3 -m tools.start_history fleets` (`fleets.py`) writes `common/history/military_formations/cwp_1946_fleets_<group>.txt`
(europe, americas, asia_pacific, africa_middle_east), the fleet names in
`localization/english/cwp/military/cwp_1946_fleet_names_l_english.yml` (`cwp_mf_<tag>_<fleet>`) and the naval
administration rows. Its inputs are the start-audit tables `gen/navies.tsv` (one row per fleet and real class, with
source; the tool fills `game_type` and `game_count`), `gen/naval_bases.tsv` (real main bases and weights) and
`gen/fleet_names.tsv`. Edit those and regenerate; do not hand-edit the generated files.
One exception to repeat after regenerating: 2 `ship_type_troopship` in France's Mediterranean Squadron (`decolonization.md`,
"French troops in Indochina from day one").

| | rule |
|---|---|
| eligible | in commission on 1 Jan 1946 and still active on 1 Jul 1947 (ships commissioned or transferred in 1946-47 are out) |
| ratio game:real | 1:1 carriers, battleships, cruisers; 1:2 destroyers, submarines; 1:4 frigates/sloops/DEs and corvettes/minesweepers/small craft; 1:10 landing ships, troopships, replenishment. Per country and class, round half up |
| types | CV `fleet_carrier`; CVL, CVE `escort_carrier`; BB `battleship`; Yavuz `battlecruiser`; CA/CL and coastal-defence ships `cruiser`; DD `destroyer`; DE/sloop `frigate`; MS/PT/gunboat `corvette`; SS `diesel_electric_submarine`; LST `landing_ship`; AP `troopship`; AO `underway_replenishment_ship`. Every type unlocks with `naval_warfare`, which every military starting tier grants, except the two carriers (`naval_aviation`, tiers 1-3). Rule (Jack, 2026-12-24): a country can build the ships it starts with; checked for all 34 navies, hulls and parts |
| HQ | a strategic region where the tag owns a coastal state (bases may be unincorporated where the real main base was: Pearl Harbor, Guam, Bermuda, Gibraltar, Mers-el-Kebir, Port Arthur) (vanilla's rule: its 1836 stations sit in regions with land, not always a naval administration). GBR's East Indies/Pacific and FRA's Far East ships sit in their Mediterranean fleets: neither owns coast in those regions at start (Hong Kong, Singapore, Ceylon, Malta and Indochina are other tags) |
| upkeep cap | at-sea upkeep (0.006 x construction goods at base prices, x2.5 / x1.5 / x0.6 cost tier) <= 1.5% of GDP and <= 50% of the 1946.10 surplus left after S1 construction (raised from 25%, coordinator 2026-11-26); frigates and corvettes are cut first, then submarines, then cruisers, then the other types, destroyers last |
| sailors | naval administration = ceil(1.1 x crew / 1,000), only at the bases in `naval_bases.tsv` (coastal), by weight, capped at 5% of the state's population per 1,000 jobs. Every other movable row of the tag goes, and tags without a fleet keep none |

Findings to carry forward:

- The surplus test removes whole navies: NET, NOR, HND, THA and ECU ran a deficit in the 1946.10 save. At 50% of
  the surplus GBR keeps everything but 13 frigates and 9 corvettes (£59k/wk at sea, 0.66% of GDP).
- Locked naval administration stays: NET's Indies rows (Indonesia/Java locks). Upkeep counts hull goods only;
  modifications and `materiel_goods` (oil, groceries, ammunition) add goods, and ships also draw construction points (vanilla `SHIP_CONSTRUCTION_MAINTENANCE_FRACTION`),
  which the S3 report estimates but nothing caps. The slice report is in the start-audit notes (`s3-fleets.md`).

## Armies (S4, branch `history/start-armies`)

`tools/start_history/armies.py`, driven by the start audit's `gen/armies.tsv` (real force per country with sources,
garrison states and weights, mix) and the 1946.10 data pack. Ownership: this slice owns barracks levels and the
`cwp_1946_armies_<group>.txt` formation files; the AI's army sizing and the start-force floor stay with the
military thread (`docs/agents/areas/military.md`). One exception to repeat after regenerating: 11 of France's levels stand in
`cwp_1946_expeditionary_corps.txt`, so take them out of its western army again or France gets them twice
(`decolonization.md`, "French troops in Indochina from day one").

| | value |
|---|---|
| force | ground personnel in service on 1 Jan 1946 and still in service on 1 Jul 1947; marines count; SWI/SWE standing force only; forces held by colony tags (Troupes coloniales, KAR, RWAFF) count for the colony, not the metropole |
| ratio | 1 barracks level per 5,000, rounded up; a force of 2,500 or more gets 1 level, a smaller one none; the cap wins over that minimum (ALB, MGL, BOL, LEB, EOT, LBY end at 0 on their 1946.10 income) |
| cost per level | unit upkeep goods at the save's prices x the military cost tier (`cwp_military_effects.txt`) + barracks wages measured in the save; this reproduces the save's military spending (logistics centres pay the unit goods) |
| cap | at most 6% of basis GDP (12% under `law_mass_conscription` or at war at start) and 30% of weekly income; basis as in S1; locked levels count in the cost; levels are cut and reported |
| floor cap | (`--floor-data`, the integrated probe's data pack) the start-force floor's own test holds with a 10% margin: `cwp_military_force_cost_estimate` = (barracks battalions x 1,000 + ships x 800) x `cwp_military_cost_tier_factor` (x2.5 GDP rank 1, x1.5 ranks 2-5, x0.6 GDP per head rank > 90, ranked in the pack) <= 0.9 x 30% of the pack's weekly income. Battalions count locked and theatre rows, ships the fleet files; only new levels are cut. Locked armies are tested and reported, never changed |
| cap exempt | `CAP_EXEMPT` in `armies.py`: NRK (Soviet-funded army, coordinator 27 Nov, see `korea.md`) skips the cap and the floor cap and starts at its full 4 (3 infantry, 1 artillery; was cut 4 -> 1 by the floor cap); its floor lapses at start (73% of probe income), accepted: the Korea JE's Soviet aid builds it up |
| placement | real garrison states inside the country's own territory, by weight, capped by the army law's barracks max level (levies 25, militia 50, professional and mass conscription 100, disarmed 0) and 5% of the state's population per 1,000 jobs. Garrisons abroad are slice S12 |
| mix | by starting military tech tier: tier 1 60% infantry, 10% armored, 10% mechanized, 15% `wartime_artillery`, 5% `wartime_aircraft`; tier 2 70/5/5/15/5; tier 3 85% infantry, 15% artillery; tiers 4-5 infantry; irregulars `asymmetrical_forces` |
| formations | one `type = army` formation per strategic region (split at 40 units), `hq_region` that region. **Each history `combat_unit` creates its own barracks level**, so a sized country has no barracks rows left in `common/history/buildings` (only locked rows stay) and its formations alone give the planned levels; no unit is placed in a state that holds a locked barracks row |
| locked | IDS DAI VNM GRE (theatre), ARG (military thread), ROC PRC and every state they own land in, TIB and XIN (Chinese Civil War thread), NET's Indies theatre rows (on top of NET's home army; 11 of the 18 levels stand in `cwp_1946_netherlands_indies_army.txt` since 2026-12-24, and Borneo's 5, never manned, are gone); the CCW formation file and the tech files are not touched |

Findings to carry forward:

- **Buildings barracks plus formations double.** Vanilla gives every country its barracks either from buildings
  history (128 tags) or from military formations (139 tags), never both. The first S4 build had both and the
  2026-11-26 smoke run started RUS at 1,119 barracks levels (plan 560), GBR 320 (160), USA 311 (156), with one new
  error.log line, "Assertion failed: DownsizeMilitaryBuildingsToUnitCount called for building Building 'Barracks'".
  The Chinese Civil War file does the same on top of locked barracks (ROC 180 + 88 field-army units, 260 levels in the
  save): reported to that thread, not changed here.
- Barracks created by formations take the engine's production method, not the tier's best history PM.
- History barracks levels without a history unit are filled by the engine with the default group's last unlocked
  type; since the armor split that is `infantry_brigade` for every 1946 tier, so locked rows start as infantry.
- The start-force floor counts `army_size`, one battalion per barracks level, so typed units and filled levels count
  alike. Its validity test (`cwp_military_start_floor_valid`) estimates 1,000 a battalion and 800 a ship times the
  cost tier and lapses above 30% of `total_income`; then the GDP ceiling disbands the army. On the integrated probe
  (1946.9) that test failed at start for 23 sized countries (YUG 67 battalions at 90% of income, ROM 30 at 67%, NRK 4
  at 73%), so the floor cap above re-cut them: HND 81 -> 58, YUG 67 -> 18, ROM 30 -> 11, CZH 26 -> 12, PER 18 -> 10,
  MOR 10 -> 7, THA 9 -> 6, ETH 5 -> 1, IRQ 5 -> 2, NRK 4 -> 1, TUN 4 -> 2, YEM 3 -> 1, BOL 2 -> 1, NEJ 2 -> 1,
  SPA 70 -> 69, TUR 42 -> 41, and ALB 3, KUR 2, ADE, AFH, EOT, LEB, NEP 1 -> 0 (147 levels). Every sized army now
  passes (highest SPA 27.0%). Locked armies that fail on their own, not changed: ROC 90% (268 battalions with the CCW
  field armies), PRC 374%, IDS 37%, DAI 36%, XIN 181%, TIB 182%, and the single locked rows of FEZ (116%) and MAO
  (43%); AZR is not in the probe (no floor cap). These are cut against the real 1946 forces; the economy, not the
  army, is what keeps them low (YUG 400k real, 18 levels).
- Since S13 the armies are regenerated with `s4 --data <S13's predicted data pack> --floor-data <integrated probe
  pack>` on the working tree (blame at HEAD), which reproduces S13's army files byte for byte before the floor cap.
  Construction and fleets were not re-sized after the floor cap (the cut only lowers army spending).
- Regenerate S4 with `--base <the slice's base>` (blame at that commit): on its own output the S4 commit is neither a bulk generator nor an override, so its rows are locked.
- The S4 report (real strength, target, after cap, cost shares, mix, cuts) is in the start-audit notes.

## Integration and the final re-size (S13, branch `history/start-situation`)

The branch holds every slice (S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11 with their probe corrections) and four
other threads' branches, which must land on CWP2 first or together with it: `history/ccw-start` (4204f1184, through
the S8 base `history/start-asia-base`), `fix/libya-split` (09b0a6eae, plus S9's S1/S2 re-apply of its blocks),
`fix/military-start-floor` (a6b3ae87e) and `fix/ai-armor-group` (5908dc72e). `fix/ccw-barracks-double` is not in it.

**Merge method.** Each slice branch was merged for its code, specs, formations, pops and docs; its buildings rows were
regenerated with its own command and `--base HEAD` in the order S6, S7, S8, S9, S10, S3, S4, then compared per
state/owner block with the slice branch. Differences are only what the merged rules now enforce on slices built before
them: S7 gets the merged tool's PMs (S6's vineyard PM, a rye secondary, PM order); S9 loses COS and BOL hydro (no `mass_electrification`) and two pearling wharves in the
split STATE_ABU_DHABI; RUS's Port Arthur naval base moves to Vladivostok (STATE_SHENGJING is locked for the CCW thread);
LBY and FEZ keep fix/libya-split's barracks. `latam_mena.py` needed one fix for the corrected S5 machinery (its
per-building netting gives its stand-in units their base levels in `base_st`). `overrides.tsv` names the slice commits
and regeneration merges for the S1, S3, S4 and S13 rows that `git blame` attributes to them.

**S13 (`resize.py`).** One prediction per tag (`s13-pred`): measured in a probe of the same history where one exists
(S5's tags in the S6 probe, the CCW tags in the S8 probe), else the owning slice's report, probe-calibrated for S6, S8
and S10, model-only for S7 and S9; producing levels changed later are added at the model's VA. `s13-set` applies the
fixed rows of `s13.tsv`: gold by value (judge decision 3.6: SAF Witwatersrand 45 in Transvaal, Free State 0; USA 9,
CAN 16, MEX 3) and every split-state cap by int(region cap x province share). The Transvaal gold cap in
`map_data/state_regions/04_subsaharan_africa.txt` is 48 for this (its own commit; map owner to confirm). `s13` re-runs
S4's army caps on the predicted GDP, income and ranks (with `--floor-data` also the start-force floor cap), S1's
construction on min(target x aim, predicted GDP) with the surplus net of the new army and the navy S3 wants, and S3's
fleets on the surplus left after both, then trims escorts and then construction for a great power in deficit (none
needed). The floor cap was applied after that run, to the armies alone (see "Armies").

**Company relocations (s13.tsv, 28 Nov; companies thread):** JAP cars Chugoku 6 -> 2, Tokai 1 -> 5 (Toyota); FRA steel
Franche-Comte 5 -> Burgundy (Le Creusot); SWE cars Norrland -> Gotaland (Volvo). National totals kept; `s13-set` now
creates a missing block from the tag's donor block. SWI chemicals stay in West Switzerland (Basel is its mine hub).

Findings to carry forward:

- No great power is in deficit at start in the budget model (USA +1,160, RUS +2,165, GBR +264, FRA +433, ITA +241,
  JAP +156 £k/wk); GBR is the thin one.
- Predicted: 94 of 139 tags in band, 79.6% of target GDP; without HND, PAK, ROC and PRC, 90.4%. The judge's S13 bar
  (110 tags, 85%) is not met; the gaps are E1 (Asian subsistence), labour-bound services (SWI, DEN, LUX, VNZ, URU),
  the CCW tags, and S10's tags after their probe calibration.
- World fuel supply/demand: 0.944 on the S6 probe (the closest history) carried to this tree; the pre-S6 probes
  carried linearly read 0.85-0.86. Every real 1946 oil field and refinery site is already at or above its US-ratio
  size, so nothing was added; Abadan's catalytic cracking needs PER's `catalytic_cracking` (tech/economy owners).
- The CCW field armies still add their own barracks on top of the ROC/PRC buildings rows in nine states
  (`fix/ccw-barracks-double`, China thread). Five tags keep old pharmaceutical levels without `chemical_synthesis`
  (they raised no error in the probes).
- Not yet run in game: the next step is a quick probe of this branch and the combined measure to 1956. The per-tag
  table and owners are in the start-audit notes (`s13-integration.md`).


## War damage as devastation (`devastation.py`, branch `history/start-situation`)

Jack (28 Nov 2026): war-damaged economies start depressed by vanilla state devastation and recover as it clears,
by one rule for every country and with no date in it. `python3 -m tools.start_history devastation --probe SAVE
--pre-ref 43ec6372b [--base REF] [--write] [--report OUT.md] [--json OUT.json]` (SAVE: the integrated probe's
decompressed 1946.9.1 save).

- **Engine** (vanilla 1.15.2, not overridden): `state_region_devastation` scales linearly with devastation (at 100:
  throughput -25%, infrastructure -75%, construction -50%, mortality +100%, decay x4); decay is 0.04 a day x (1 + 3 x
  D/100) with no battle in the state for 180 days, so D0 clears after 833 ln(1 + 0.03 D0) days (60: 858 days). The
  integrated probe confirms it to the decimal (Japan's old 100/85/60 read 66.3/55.1/36.4 on 1946.9.1).
- **Rule.** devastation = min(`CAP` 60, `SCALE` 200 x damage) on every state of an exposed region, each owner at its
  own index, written as `region_state:TAG = { add_devastation = N } # start_history devastation` in the region's block
  of `common/history/states/00_states.txt` (replacing the old per-country `effect_*_devastation` lines; the probe shows
  devastation is held per state). damage = max(0, 1 - GDP 1946 / GDP 1938), Maddison's own series (`war_damage.tsv`;
  the start audit's 1946 estimate where Maddison has none); an owner with no index or 0 gets none; exposure = a 1939-45 land front or battle or a strategic-bombing campaign (`war_theatres.tsv`,
  one source per row). SCALE 200 reads half the 1938-46 loss as idle capacity; CAP 60 keeps the start infrastructure
  cut at -45% (the share of the applied population under its infrastructure usage goes 18% -> 36% at start, 28% on
  1946.9) and mortality at +60%.
- **Not applied** (computed and listed in the report for their threads): regions owned in part by ROC, PRC, TIB,
  XIN (Chinese Civil War), IDS (at war at start), DAI, VNM, and the RUS Manchurian states locked to the China thread.
- **Restore.** In applied regions, light industry and services (`RESTORE`: food, textiles, furniture, tools, paper,
  glass, beverages, services) up to the level before the slices (`--pre-ref`) come back on existing blocks until the
  model's 1946.9 GDP under the new devastation equals the probe's, where the slices left room; at most half the state's subsisting and unemployed
  workforce. Phantom mines, plantations and offices are never restored. Overrides: slice `DEV` rows in `overrides.tsv`, one per restored building type and commit.
- **Relief in occupied areas.** `decree_emergency_relief` (`common/decrees/00_decree.txt`) also gives
  `state_mortality_mult = -0.4` (100% of the devastation mortality at the median start value over devastated states,
  40; 67% at the occupied states' 60) and a higher AI weight in devastated states. The relief and reconstruction
  (`decree_cwp_reconstruction`, from 3 Dec 2026; decrees.md) decrees in a military occupation's states cost the subject their `decree_cost`; monthly (`cwp_occupation_relief_update`,
  `common/on_actions/cwp_occupation_relief_on_actions.txt`) the subject gets it back as `cwp_occupation_relief_subject`
  (country_authority_add +1 x the cost) and its direct occupier carries it as `cwp_occupation_relief_occupier` (-1 x
  the cost). It lapses when no decree is left, the occupation ends, or the occupier's authority goes negative (it
  resumes when the occupier can carry the whole cost). At game start each occupier enacts the decree in its
  occupations' devastated states while its available authority covers the cost. For journal entries:
  `cwp_state_has_occupation_relief` (scripted trigger, state), `cwp_occupation_relief_decrees`,
  `cwp_devastated_states_with_relief`, `cwp_devastated_states_without_relief` (script values, country).
  Used by the German question and Korea bars and Japan's constitution JE
  (germany.md, korea.md, minor-content.md, "Relief").

Findings to carry forward:

- The lever is small: at CAP 60 devastation gives at most 1.10x back from the 1946.9 level (BOZ, JAP, POL, GRE,
  AUS, ROM; ITA 1.06, FRA 1.04, RUS 1.03; the engine's -25% throughput at 100 would allow ~1.2x), well under
  Maddison's 1946-50 growth (1.4-1.9).
  Reconstruction growth beyond it needs ERP or catch-up content.
- Tags whose slices cut little light industry (DDR, PHI, MYM, BUL, YUG, POL) have little or nothing to restore and lose
  2-9% of 1946.9 GDP to the devastation; JAP and FOZ gain 4% because the old Japan history devastation (85-100) was
  above the rule's 60.
- Occupied countries could already enact decrees (the probe had 1-5 each); the blockers for relief were the AI
  weight and authority. The `devastation` trigger reads a fraction (0-1; confirmed in game 4 Dec 2026, decrees.md),
  so the decree's own `devastation > 0.2` means 20 points.
- Not yet run in game. The per-country table, the China/Indonesia list and the risks are in the start-audit notes
  (`s5-war-damaged.md`, "Devastation"; `gen/devastation.md`).

## Real 1946 shares: hydro, arc steel, gas (`shares.py`, branch `econ/start-shares-1946`)

Economy audit 3 Dec 2026 (P1-11; energy M1/M2/M5, heavy-industry H4/R6, extraction F1). `python3 -m tools.start_history
shares --base REF [--table TSV] [--write] [--report OUT.md]` applies four composition rules from
`tools/start_history/shares_1946.tsv` (one row per country, `*` = world default). Each row is marked `sourced` (every
figure checked against the cited table: UN Statistical Yearbook 1951, national steel statistics) or `approximate`
(the source column says which figure is an estimate). Each rule keeps the size of what it touches:

- **Hydro share of electricity** (hydro + combustion) = the country's real share. Electricity is a local good, so swaps
  stay inside a state at equal electricity: hydro cut in proportion over the country's hydro blocks becomes coal-fired
  combustion in the same state; combustion becomes hydro only in states with spare hydro capacity on the map (the owner's own share of a split state
  region, as the game caps it; gas wells likewise).
- **Gas power**: the table's share of thermal electricity switches whole coal-fired blocks to `pm_natural_gas_plant`
  (levels x 130/165), gas states first. Only the USA (0.15) has a figure.
- **Gas wells**: gas = (gas / (coal + crude) energy, real) x the country's coal + crude output; wells in the country's
  states with discovered gas, in proportion; coal mines lose the same units (at most half), so fossil energy is constant.
  Crude counts in coal-equivalent energy units: crude / `crude_output_scale` (`shares.crude_output_scale()`, read from
  `tools/mining/ladders.json`, 2.5). The refinery yield rule (ead1b6fc5) wrote crude outputs x2.5 at the same fuel per
  refinery level, so a crude unit now carries 1/2.5 of the energy; without the division the rule gave 8,650 gas instead
  of 7,100 (branch `econ/refinery-shares-fix`; it reproduces CWP2's pre-balance shares output exactly).
  Needs `mechanized_oil_and_gas_extraction` and `automobiles` (tanker trucks).
- **Steel recipe carry (rule 4, rewritten on `econ/steel-recipe`).** Arc furnaces are a base PM since the steel
  recipe (`economy-ladders.md`), so the rule is a route migration over every `building_steelworks` block at `--base`,
  locked included. Old steel = levels x per-level steel under the `--base` recipes (PMs and groups read with `git
  archive`: 28, or 73 with the old arc add-on); new steel per level is read from the tree (64). Route: blocks that ran
  `pm_early_electric_arc_furnaces` at base are the candidates; per country they stay electric, largest first, while
  that stays nearest the table's electric-furnace share (sourced 1946-50 figures: USA 0.04, GBR 0.04, CAN 0.17, SWE
  0.33, ITA 0.40, JAP 0.68 in FY1946, SPA 0.08; else the world share, 6%). Electric blocks get base PM
  `pm_early_electric_arc_furnaces`, the rest `pm_early_steelmaking`; arc is never added. Levels: the owner's total
  is round(sum of old steel / new steel per level) over its unlocked blocks, spread over those blocks by largest
  remainder weighted by their `--base` **levels** (the slices' sourced state shares), at least 1 a block. Not by their
  old steel: the legacy arc add-on (bulk history, kept through S1-S13) gave some blocks 2.6x the steel a level of
  their neighbours, and weighting by it overturned the sourced shares (RUS Chelyabinsk/Magnitogorsk 9 against
  Taurida 15; GBR Yorkshire 18 against Wales 29). This clarifies JUDGE §3.5's "per owner, largest remainder" (review
  F1, 3 Dec). A locked block keeps its route and gets max(1, round(old / new)) on its own (the locks carve-out
  above). Every block drops `pm_no_electric_steelmaking`. The report lists levels, jobs and steel per country
  before and after, every locked block, every block the 1-level floor lifts (its share rounds to 0), and countries
  below the table's arc share. Specs converted to the recipe use the owner's carry factor (unlocked carry total /
  base levels: RUS 121 -> 93, NRK 4 -> 3), not a flat 28/64, because the base history ran the arc add-on on blocks
  the specs list as open hearth.
- **No company floor in shares (rule 5 removed, 4 Dec).** An earlier build raised a country's steelworks to the
  `cwp_company_scale` floor (5) where a scale-gated company had its HQ (only BRZ, CSN). The coordinator left company
  levels to the companies step (`companies.py`, companies thread): a company's grant comes from the levels that exist;
  levels of the same type move in from the country's other states, keeping national totals; a country that cannot
  reach the floor loses the company, which is logged. Neither `shares` nor `balance` creates or keeps levels for a
  company. BRZ (about 4 steelworks levels) will likely lose CSN by that rule.
- `shares` writes every history file it parsed at `--base`, changed or not, so the tree is a function of `--base`
  alone: a file left over from an earlier run (start-balance's 06_central_america on the first steel build) cannot
  survive and take balance twice.
- Explicit locks (locks.tsv) apply, except rule 4's recipe carry (the carve-out above); the blame rule does not (no rule changes a block's, state's or country's output).

Result on CWP2 f34652773: world hydro 0.46 -> 0.31 (USA 0.67 -> 0.30, RUS 0.48 -> 0.12), arc steel 0.49 -> 0.09,
gas 0 -> 7.1k (USA 131 well levels, RUS 7, CAN 3, MEX 1) and 8.4k gas-fired electricity in the USA; steel unchanged.

**Steel recipe run (`econ/steel-recipe`, regeneration pass 2, 4 Dec, on CWP2 455843216).** Rule 4 is the recipe
carry with base-level weights; rule 3 counts crude / `crude_output_scale` (`econ/refinery-shares-fix`); there is no
company floor. Base B0 = `git merge-tree d5278c5e7 4ef80e186` (p0-ladders' history step-downs plus CWP2's pre-shares
history with the Palestine split and military-conversion's 1946 add-ons, old steel recipes; its history equals
`git merge-tree c0d6a2cd7 d5278c5e7`'s, refinery-shares' B0 plus p0-ladders), history checked out from B0, then
`shares --base B0 --write`. Shares stage: steelworks 1,257 -> 1,091 levels (USA 543 -> 587, GBR 120 -> 83, RUS
127 -> 96, BRZ 8 -> 3; Chelyabinsk 16, Yorkshire 29, New York 29), 1.37M -> 1.09M jobs, arc share 0.49 -> 0.07,
steelworks electricity 37.3k -> 1.7k; the 1-level floor lifts 16 blocks (4 of them locked). Locked blocks as before
(ROC 1/2/2/2/1 -> 1 each, RUS Shengjing 6 -> 3, NET Celebes 2 -> 1, Central Java and East Borneo 1 -> 1). Gas 7.1k
(142 well levels, coal 1,575), CWP2's own shares output. After balance (steel x1.21): 1,315 levels and 1.32M jobs
(USA 711, GBR 100, RUS 116; Chelyabinsk 19, Yorkshire 35, New York 35; BRZ 4). The old rule's numbers below are
history.

**Missing / follow-ups.** The swap stays inside a state, so a country falls short where its spare hydro capacity
lies in states without combustion: ITA 0.40 of 0.90, SPA 0.12/0.80, SWE 0.52/0.90, BRZ 0.61/0.80, MEX 0.29/0.65,
FRA 0.42/0.50, NOR 0.86/0.99, HND 0.00/0.35, GRE 0.00/0.05; only FIN and CHL lack the map capacity itself (review,
3 Dec). Moving power between states needs a demand-side rule too. The cut is proportional, so it lands on the
placeholder geography (AST keeps South Australia's hydro, not Tasmania's: the map gives South Australia the larger
cap). Arc steel: a country with one large block can keep up to twice the share (AOZ 0.11, USA 0.07 of 0.04). Removing arc
furnaces frees ~30k of electricity demand (steelworks 37.3k -> 7.1k) with power supply unchanged; electricity
started short at state level (energy HIGH-1), so this mostly fills unmet demand, but measure it. Steelworks levels
1,257 -> 2,231 (USA alone 543 -> 1,247: its real arc share was 3.8%; per-country shares saved only 56 levels, ITA,
JAP, CAN and SWE keeping their furnaces; +0.97M jobs; heavy-industry M3: 1,000 jobs per 28 steel is about half real labour productivity).
Coal demand +10k and iron +10k: balanced by the start-capacity rule on `econ/start-balance`. ROM has a gas figure
but no `automobiles` (tanker trucks). No citable electric-steel figure was found for France, Switzerland or Norway
(world default; Switzerland and Norway were probably mostly electric), nor a hydro figure for the US zone or Chile
(approximate rows). Gas use in industry is not modelled. Rerun: `shares --base <commit before the rule> --write` on a tree whose buildings
history is that commit's, then `balance`. The crude-energy fix on `econ/refinery-shares-fix` was not regenerated into CWP2's history. Fixed rule 3
reproduces CWP2's own pre-balance shares output byte for byte (gas 7,100, 142 well levels, coal 1,575 levels), so CWP2's
history is already consistent with it; the next regeneration (e.g. `econ/steel-recipe`) picks the fix up. Re-solving
balance on a newer save moved 18 building types and was left out of scope.

## Start capacity: one world factor per good (`balance.py`, branch `econ/start-balance`)

Jack (3 Dec 2026): "The market should be in relative balance at the start of the game." Economy audit P1-9 / P1-10b.

- **Construction uses tools** (`common/production_methods/13_construction.txt`): brick 10, steel framing 20,
  prefabrication 35 tools a level, vanilla 1.15.3's share of construction input value per rung (iron frame 11%,
  steel frame 15%, arc welded 18%); the other inputs are scaled down so a level costs the same. Tools keep a demand
  base that grows with construction when automation-v2's bundles shrink (heavy-industry R1).
- **`python3 -m tools.start_history balance --save SAVE --save-rev REV --clamp-rev f34652773 --base REF [--band 0.9,1.1] [--write] [--report OUT.md]`**
  (SAVE: a debug-mode save early in a new game made from commit REV; the load checks' 1946.10.1 autosave, whose
  prices already include the AI's first construction). Demand at base per good = max(producer-price
  implied demand, building orders), the producer price being sales / output over single-output buildings
  (review-2) and the implied demand/supply r = 1 + (p - 1) / 0.75 (vanilla PRICE_RANGE, BUY_SELL_DIFF_AT_MAX_FACTOR 2).
  The static model (every history block x its PM recipes) carries the changes since REV. Every traded industrial
  good (plus wood) outside the band gets one world factor on the levels of the blocks whose main output it is,
  to the nearest band edge, solved together (producers' inputs feed back); largest remainder per country, map
  caps (below), explicit locks. The 0.5-2x clamp is on the good's supply against `--clamp-rev`, a fixed
  reference (CWP2 f34652773, the history before shares and balance), so reruns on newer saves cannot re-open the
  range (bauxite cannot fall below 62 of CWP2's 124 levels); a good with no supply there (gas) is clamped against
  `--base`. Rerunning with the same arguments gives the same history and a byte-identical report. The report lists
  per owner the levels the map-capacity spread moves across borders (iron: LUX -7, BOZ -6 to BEL, CAN, CZH, ITA,
  SWE, USA and others; ferroalloys: SAF +10 from CAN -5 and others; oil: GBR -3, ITA -2 to CAN, IRQ, ROM, VNZ...). Pop-needs goods (buildings take under half of demand: clippers, commercial aircraft),
  professional services and goods with no 1946 consumer (computers, semiconductors, uranium, rare earths, lithium)
  are measured only. `balance --measure SAVE` prints the producer-price table of any save.
- **Military goods** (`econ/balance-military`, 5 Dec 2026): `small_arms`, `ammunition` and `artillery` are in the
  world rule with their own band, **1.0-1.1** (`MILITARY_BAND`; tanks, missiles and aircraft stay measured only).
  Demand is the save's **orders** (every building's `input_goods` of the good: the army and naval logistics centres
  and naval fortifications carry the army upkeep as a fixed order, not in the history; aircraft manufactories' input
  moves with the static model), not the price-implied r. The save does not separate government orders further than
  by building. Munitions plants make ammunition; small-arms manufactories make small arms and artillery, so they take
  ONE joint factor: the smallest that lifts every good to 1.0, capped at 1.1 where both fit; when they conflict the
  scarcer good's bottom wins (artillery then sits above 1.1). Clamp, map caps, locks, largest remainder and the
  input feedback are the world rule's; the market fill still skips military goods; no per-country terms. The dry run
  prints a military section with the factors and, per producer, each country's levels before -> after. The factors
  depend on the save's date (army orders change through 1946), so write only from a settled save.
- **Map capacity** (`gamedata.Caps`). No block ends above its state's capacity: the region's `capped_resources`
  or discovered `resource` amount for that building, or its `arable_land` for buildings whose group uses rural land
  (logging camps share it with farms, ranches and plantations; subsistence excluded). A split region gives each
  owner its province share, rounded: this reproduces the game's "can only support N" lines for split states
  (Luxembourg 2 of Wallonia's 15 iron, Spanish Inner Morocco 1 of 9, North Rhine 4 of 6); the game allowed more in
  Brunswick and Westphalia (resource discovery), so the rule is conservative there. Blocks over capacity (new or
  from the history) are clamped, to 0 (deleted) where the share is 0; the excess goes to the same building's other
  free blocks with spare capacity, same market first (market from the save's countries), then the world, in
  proportion to spare capacity; whatever finds none is logged and that good stays short. `python3 -m tools.start_history
  caps` checks the whole history (also run after `balance --write`): an error on any building type the rule scales,
  a warning otherwise. `balance --base REF --write` regenerates every buildings file from REF's history.
- **Run** on the CWP2 1946.10 load check (save efbedfe64 = f34652773), regenerated from start-shares 389036d79, and from 419ffd363 after the CWP2 4ef80e186 refresh
  (same levels and report; the Palestine split's blocks are CWP2's) (shares rule with per-country arc steel, construction tools), clamp pinned to f34652773: steel x1.31 (steelworks 2,231 ->
  2,909 levels; CWP2 had 1,257), iron x1.33, oil x1.28, ferroalloys x2.0, cement x0.70, electronics x0.66,
  lead x0.70, aluminum x0.73, bauxite x0.50, copper x0.85, glass x0.93, wood x0.94, plastics x0.96. **Predicted**
  world supply/demand after (static model): every scaled good in 0.9-1.1 except bauxite 1.20 and ferroalloys 0.75,
  both at the 0.5-2x clamp, not short of map capacity (nothing unplaced). **This band is a static prediction, checked
  once in game, and the game does not hold it**: the 1946.10.1 save of the previous build (29366f47d, same rule)
  measured, on the rule's own measure (demand = max of price-implied demand and building orders), bauxite 1.49,
  natural gas 1.30, aluminum 1.29, electronics 1.20, lead 1.17, wood 1.15, copper 1.12, plastics, chemicals and
  refined fuel 1.10, cement 0.89, explosives 0.89, sulfur 0.87, oil 0.86 (in band: steel 0.95, iron 0.96, coal 1.10,
  tools 1.05, engines 1.05, glass 1.00; ferroalloys 0.82, 0.96 predicted after the per-country arc steel). The rule
  aims at the band edge, so any slip of the static model (AI construction, demand that follows supply) lands
  outside it. These are known imbalances, accepted as "relative balance" and revisited after the long run. Tools went 1.27 -> 0.99 from construction alone. `caps`: 0
  errors; warnings for CWP2's own over-arable plantations/ranch (French West Indies 12 of 8, Bahrain's Abu Dhabi
  1 of 0), which the game does not log. The oil rig lines of the first long load check (Texas 26 vs 20, Colorado 9
  vs 6) are mid-game depletion (`EMPLOYMENT_RESOURCE_DEPLETE_CHANCE`), not start caps: Texas is 26 = its
  discovered amount on CWP2 too. Report: the econ audit's followup/start-balance notes (outside this repo).
- **Steel recipe rerun** (`econ/steel-recipe`, regeneration pass 2, 4 Dec, base ed85126ff, clamp f34652773). The
  save is an existing 1946.10.1 save of staging build 66fcad248 (CWP2 9c0cf53b3 plus local/history-angola-cultures),
  `--save-rev 66fcad248`, not a run of the branch (Jack cancelled the econ probes on 3 Dec): balance measures
  relative to that build and carries the branch's changes by the static model. Steel x1.21 (1,091 -> 1,315), iron
  x1.19 (791 -> 934, +0.70M jobs), ferroalloys x1.80 (52 -> 96, inside the clamp), coal x0.84 (1,575 -> 1,331),
  natural gas x0.88 (142 -> 125), aluminum x0.57, electronics x0.57, lead x0.60, bauxite x0.50 (clamp), cement x0.85,
  copper x0.83. Predicted static supply/demand after: steel 0.90, iron 0.90, coal 1.10, ferroalloys 0.90, gas 1.10;
  every scaled good in 0.9-1.1 except bauxite 1.86 (clamp). Ferroalloys keep the 2x clamp by decision (3 Dec) but no
  longer hit it. Because the save postdates CWP2's own balance, this is the next balance iteration for every good,
  not only steel's: against CWP2 oil rigs 349 -> 274 (CWP2's x1.28 came from a save before the refinery rule), coal
  mines 1,575 -> 1,331, aluminum, electronics, lead, chemicals and explosives down, cement up.
- **Jobs the deposits recipes removed** are not this rule's business. The state refill (`refill.py`, below) gives
  them back as industry after balance and its market fill, and counts the fill's levels against its target.
- **Missing.** Ferroalloys stay at 0.75 predicted (2x clamp; demand doubled by steel's base recipe at 1 per level) and
  bauxite at 1.20 (0.5x clamp): map or recipe call. The band is world supply/demand: the save gives prices per
  world, so no per-market band is measured or enforced (market-level demand needs a per-market save reader). The
  excess goes only to existing blocks (no new blocks in states without one). The rule moves jobs: iron +1.3M, steel +0.7M, wood -1.3M, electronics -0.6M
  (extraction F10 / heavy-industry M3 job densities). Luxury goods are not balanced here (tanks, missiles and aircraft stay measured only; small arms, ammunition and artillery are, see the military rule above):
  their gluts (grain 0.53, meat, sugar, fruit) are pop-needs and recipe questions (P1-1, P1-12). Natural gas has
  no save measure yet. Natural gas
  measured 1.30 in the previous build's save (no gas in the save the rule ran on); the next iteration would cut wells
  x0.84 by the same rule. **Next iteration (after the 3 Dec testing waiver):** a fresh 1946 save of this tree, then
  `balance --save <it> --save-rev <its commit> --clamp-rev f34652773 --base <start-shares tip> --write` (419ffd363 since the
  CWP2 4ef80e186 refresh) and `caps`; a dry run on
  the previous build's save moves 221 blocks (gas x0.84, bauxite x0.88, aluminum x0.85, electronics x0.92, lead x0.92,
  wood x0.95, oil x1.05, sulfur x1.04). Rerun also when econ/recipe-value-shares (stacked here) changes recipes.

## Bank funding: banks sized to urban-center deposits (`funding.py`, branch `econ/deposits-bank-funding`)

`deposits` floats and is not traded ([deposits.md](deposits.md)), so each market starts with the banks its cities
fund. `balance` leaves the good alone (untraded goods are out of its scope).

- **`python3 -m tools.start_history funding [--table TSV] [--band 0.9,1.1] [--base REF] [--force] [--write] [--report OUT.md]`**.
  Supply = urban-center levels by amenity method (the table `funding_uc_1946.tsv`; urban centers are not in the
  history) x the method's deposits x the row's measured throughput at full staffing (save output / (nominal at the
  save's recipes x staffing), clamped to 0.8-2.0). A row with staffing under 0.5, or without the figures, takes the
  default 1.245; the report lists every clamped row with its raw throughput and what the clamp does to supply, and
  every row at the default. Demand = the history's bank levels x the banking method's deposits x 1.03. A bank
  block that names no banking method counts at the best method its owner's technology allows at start
  (`best_method`). New blocks get `new_method` instead: the method most of the country's banks run in the table,
  and `best_method` only where the table names none, so the two can differ (POL, AUS). The 1946.10.1 probe save
  showed 36 of 60 unnamed levels on the post-war method and CZH's 10 on the traditional one; the rest is not
  explained. `--write` names the method on every such block that is not locked, in
  every market, including markets it does not resize. That is a method line only: the levels stay, the report lists
  these blocks under "Methods named" apart from moved blocks, and they add no `overrides.tsv` row, because the
  override rows record resizes. A locked block that names no method is left as it is and counted at the same best
  method (listed in the report). Amounts are read from `06_urban.txt`.
- **Sizing target.** The table's supply is the settled urban-center method mix of its source save, 1946.6.1, and
  its `market` column is that save's market membership. Urban centers start on open-air markets and the country AI
  moves them to arcades within months, so the first month is dearer than the target: on the 1946.2.1 save of
  9f5a57acd world supply / demand was 0.83 (price 1.13, 13 of the 25 largest markets with a bank outside 0.75 to
  1.25, 0% of bank levels at a loss), 0.94 on 1946.3.1 and 1.04 on 1946.4.1. Market membership on 1946.2.1 differs
  from the table in 10 groupings (deposits.md). Do not re-size from a first-month save: banks sized to that mix (555
  levels) would leave deposits cheap for the rest of the game.
- **Placement follows urban-center supply.** A market inside the band is not touched at all. In a market outside
  it, levels are added or removed one at a time, in order of urban-center supply share, until the market is inside
  the band or as near as whole levels allow (a single level stays only at 0.75 or more). The result is not
  guaranteed to be the fewest possible levels: banks go where the cities are. Each level of that change goes to the country furthest below its
  share of the market's levels by urban-center supply (for a cut: taken from the one furthest above), and inside
  the country to the state furthest from its share by state supply; ties go to the larger current count, then the
  name. Levels that are not part of the change stay where they are, a block is removed only when it reaches 0 (the
  plain comment lines directly above it go with it), and a new block is made only when the state that should gain
  has none. The report's market table shows the blocks moved.
- **Band search.** Only when that level-by-level placement still ends outside the band does a local search look
  for a placement inside it: up to three one-level moves away, level count the same or one off. It is a repair,
  not a global optimum. Blocks on different methods have
  different demand per level, so moving a level from a post-war block to a traditional one can land inside the band
  where no count of the first placement does. A gain goes only to a state with urban-center supply; locks and the
  rules for new blocks hold. Of the placements it finds inside the band it takes the one with the fewest levels
  changed against the history, then the ratio closest to 1.0, then the state names. The report lists these markets. Only
  when no placement fits does the report say "no whole number fits the band". The result is a fixed point: a
  rerun changes nothing.
- **New blocks.** The state's supply must fund 0.75 of a level at one reference method per country: the method
  the table says most of the country's banks run, else the best its technology allows. That is also the new
  block's method, and it does not depend on the history, so a rerun reads the same. The owner needs
  `economic_science` and no `law_industry_banned`; the state needs a `region_state` block that
  `locks.check_container` allows (tag, state and commit locks, as the other passes call it). States that fund a
  bank and may not hold a new block are listed.
- **No state-level supply.** A country with rows per country only (the provisional table: "country mode"), or
  with no urban-center supply in any state that could take its change, spreads the change over its blocks by
  their current levels, never into one state; with country rows no block more than doubles and a new block is made
  only if the market has supply and no bank block that can grow. The report names these countries.
- **Writes come from state-level placement only.** The doubling cap is measured from the levels a run starts
  with, so a rerun would double again (3 -> 6 -> 12). Changes placed that way are a dry estimate, listed as "not
  placed (no state data)": `--write` is refused for a table with rows per country, and whenever a country without
  state-level supply would grow. The rule also repeats on its own result until nothing moves (at most 20 rounds;
  a market still moving then is noted).
- **Locks.** `locks.tsv` rows and non-canonical blocks do not move and count in their country's total (ROC, PRC, the
  Dutch enclaves on Java). The blame rule is not applied, as in `shares` and `balance`; `--write` appends one
  `overrides.tsv` row per commit that last sized a changed block, slice **`FUND`**.
- **Specs.** Only the countries of markets the pass moved get their spec set; a market it left alone leaves its
  specs alone. `--write` sets the `building_banks` row of the spec that sizes each block: class **`fixed`**, the
  total, the distribution that results in the explicit form `STATE_X:n STATE_Y:m` (the row's own distribution
  stays where funding moved none of that spec's blocks, except `-`, which the refits would read as a state name,
  and an explicit one whose levels would not add up to the new total),
  and "; funding rule" after the hand-written reason (`strip`, 0 and the empty distribution `-` where no bank is
  left). So a later S5-S10
  refit neither rescales banks by its k nor moves them back. HND's blocks in the PAK states go to `specs/PAK.tsv`
  (the virtual tag of `asia.py`). A spec without the row gets one; a country without a spec file (ROC, PRC) is
  reported. Every row is read back with `war_damaged.load_spec`, and every file is rendered, before the first one
  is written. The refits only touch buildings their spec lists, and they keep blocks the blame rule locks, so a
  bank block funding wrote also stays unless the refit is given an override for the funding commit.
- **Guards.** `--write` is refused while the table carries the `PROVISIONAL` marker, and every report from such a
  table says so in its header. The committed table is measured from the 1946.6.1 save of e18cf82a5 (observer batch
  `20261204-1243-1204124351-batch-059d`): one row per state, attributed to the owners at start. It is refreshed
  from each calibration save. A measured table records its save's commit and each
  country's static urbanization there (history levels x group urbanization, **`building_banks` left out**, because
  this pass moves them and its own output must not make its table stale); the pass refuses to run when the tree is
  more than 10% away (`--force` overrides and is reported).
- **`funding --measure SAVE --save-rev REV [--assume-own-market] [--table TSV]`** writes the table from a
  debug-mode save. REV is resolved to a full hash; the goods index, the nominal output and the urbanization record
  are read at REV, not from the tree. It refuses to write when the save gives no market membership on states or
  countries, or leaves more than 5% of the urban-center levels without one (`--assume-own-market` writes those
  countries as their own markets; a smaller share is counted, printed and recorded), when urban centers exist and
  their measured deposits output is 0, when more than a third of the urban-center rows have no usable throughput
  or more than a third of the measured ones are outside the clamp, and when the save's bank levels by owner are
  more than 15% from the history at REV (a wrong revision or a late save; `--force` overrides, any difference is
  printed with both totals and the save's date). Urban centers on a method unknown at REV are left out, levels
  and output. A save without region names gives country rows, said loudly: `--write` refuses such a table. The table's `#market-source` line says where market membership came from; `--measure` prints it with
  "N countries in M markets" and every report repeats it. It reads the state's `region` name, the market owner
  (`market_manager`, `owner`) and the `staffing` field. These were confirmed on the 1946.6.1 save: its urban-center
  levels (7,653) and deposits output (342,366 a week) match an independent count. Without region names it falls
  back to country rows, without market owners to `m<id>` market labels.
- **Start owners.** The table describes the world at the 1946.1.1 start, not at the save's date. A state row
  whose save owner does not own the region at start (a country released, or a state transferred, during play)
  goes to the region's start owner from `common/history/states`; of several, the one with the most provinces
  there. A save owner that owns part of the region at start keeps its row. The row takes the start owner's market
  as the save reports it, and rows that end on the same tag and state are summed. `--measure` prints every such
  row, the table keeps them as `# start owner:` lines and the report lists them. The bank comparison with the
  history counts the save's banks by start owner too. On the 1946.6.1 save this gives Pakistan's states back to
  HND and the Manchurian states to RUS.
- Tests: `python3 .claude/tools/tests/test_start_history_funding.py` and
  `python3 .claude/tools/tests/test_econ_bench_funding.py` (synthetic save and history; a `--write` run end to end
  on a small synthetic repository; one test pins a provisional table's per-market result and skips on a measured
  table).
- **Run order with the state refill.** On the merged head: `balance --write`, then `refill --write`, then commit.
  Then a load check (its 1946.4.1 save is the guard's) and a settled run (1946.6 or later). Then
  `funding --measure <settled save> --save-rev <refill commit>`, `funding --write`, `companies --write`, and the
  guard. Refill never moves banks. Its levels add urbanization, so the game places more urban centers and deposits
  supply rises; funding follows that only when it is measured again on a save of the refilled tree.
  - **Never run balance on refilled history without `--base` at the pre-refill commit.** Without `--base`, balance
    rescales a refilled row, refill levels included, and keeps the refill note. The note's base no longer matches,
    and refill then refuses to run until the history is regenerated from the pre-refill commit.
  - **A stale market fill note.** A `--base` whose history already carries `balance: market fill +N` keeps that
    note. Refill reads it as fill and subtracts its jobs from the need again. Regenerate from a base without fill
    notes, or check that the notes match the run that wrote them.
  - **The refill table is measured once**, from a save of the tree without refill levels (the pre-refill merged
    head). `refill --measure` refuses a save whose history carries refill levels. A save of the refilled tree is
    for funding and the guard, not for refill.

## State refill: urban-center jobs back as industry (`refill.py`)

The deposits recipes cut urban-center jobs to 0.08 of the control's (about 39M places). Most states absorb the
workers on their farms. Where they cannot, `refill` gives the jobs back as levels of the industry the state already
has. Judged design: `state-refill/judgment.md` in the project's deposits reports.

- **Shortfall per state and start owner** (the table `refill_1946.tsv`). `static = max(0, uc_lost - farm_room)`
  from the control save: urban-center employment x (1 - jobs a level at REV / jobs a level at CREV), and
  subsistence levels x places a level (25,000, rice 62,500) - employed. `save = max(0, u_save - wf_save x rate_ctl)
  + filled_rev + refilled_rev`: the save's unemployed above the control's rate in the same state, plus the jobs the
  market fill already put into REV's history. It is 0 under max(10k, 1% of the workforce). `refilled_rev` is always
  0: the table is measured once, from a save of the tree without refill levels, and `--measure` refuses a save whose
  history carries refill levels. Re-measuring on a save of the refilled tree would not give a fixed point.
  `need = min(static, save)`, so neither source alone makes a gap. `target = max(0, need - filled)`.
- **Market fill.** `filled` is the last `balance: market fill +N` note of each block x its jobs a level, summed per
  state and owner. A row the fill restored to its `--base` level has no note and counts 0. A row cut and then
  filled past its base counts its full +N. The report also shows a static cross-check (jobs in the tree against
  REV's history, per state).
- **Which blocks grow.** The owner's existing canonical blocks under `bg_manufacturing` or `bg_urban_facilities`.
  Never government-funded, subsistence, construction, urban-center, owner, company or bank types, any type with
  deposits in a method, blocks whose main good is military, or blocks an `absorb` spec row sizes. No new type is
  added to a state.
- **The step rule.** States go in order of target, largest first. Each step adds one level to the block with the
  largest `t_i - a_i`, where `t_i = target x E_i w_i / sum E_j w_j` (E: base employment), `w = clamp((1.1 - r) / 0.2,
  0, 1)`, and r is the supply/demand of the block's main good. r is per market from the save, per state for local
  goods, and for goods in balance's scope the larger of the market's and balance's predicted world ratio. r is
  recomputed after each level, and the added levels' inputs count as demand in r. Hard limits: in a market (a state
  for local goods), added output is at most max(0, 1.1 x demand - supply) on the measured demand. Added inputs do
  not add room. For balance's goods, worldwide added output is at most the world room (1.1 x demand - supply). The
  world figures use balance's own formula: the save's output x static supply now / static supply at REV.
- **Caps.** A level goes in only while the remaining target is at least half its jobs. A block grows by at most
  half its base levels (at least 1); a state by at most 25% of its eligible employment. Need-scaled caps
  (`--cap-scale`, default 4 since 10 Dec 2026): where a state's target is more than 25% of its eligible employment,
  its state cap rises to the target (at most 4 x 25%) and every block cap in it to 4 x half the base, so blocks with
  market room take the share of blocks without. A state just over the threshold gets the full block caps too; the
  state cap still bounds it by its target. Scaled states stop up to half a level under their target (reported as
  cap). The remainder is not moved to other states. The report lists it by state and country with its reasons: cap, lock, w = 0, room, rounding or
  no block. When the last step finds no block to grow, the reason joins the first stop of each free block. Each
  block is checked in the order w = 0, cap, room, rounding, so "cap + w = 0" means some blocks hit their cap and the
  others had a weight of 0.
- **Locks.** `lock` and `floor` rows of `locks.tsv` both keep a block as it is: a floor row ahead of a tag lock
  would shadow the lock in `locks.check`. Non-canonical blocks and pairs `check_container` closes stay too. No blame
  rule. `--write` appends one `overrides.tsv` row per building and commit re-sized, slice **`REFILL`**.
- **Stranded levels.** A block with a refill note can become ineligible: an absorb row is added, its type is
  excluded, it is newly locked, or its base is 0. The report lists such blocks in their own section. On `--write`,
  refill takes their refill levels off and drops the note, unless the block is locked. A locked one is only
  reported. Its refill levels count as already added: against its state's target and state cap, in its market and
  in the world room. Removal is not a full undo. The spec rows refill set stay class `fixed`, and the override rows
  stay. Only regenerating from the pre-refill commit is a full undo.
- **Notes, specs, ownership.** A grown block gets `refill +n from b (state need Xk, market fill Yk)` after its earlier
  notes, and ownership by `emit.scale_ownership`. Each (spec tag, building) it changed gets class `fixed`, the new
  total and the explicit `STATE_X:n` distribution over all the tag's states, with "; refill rule" after the reason
  (HND's blocks in the PAK states go to PAK). Every spec row is read back and every file rendered before the first
  write. `companies --write` follows.
- **Rerun.** A block's base is the `b` of its last `refill +n from b`, so a rerun gives the same levels, and a smaller
  need lowers them. Rerunning on its own output changes nothing. Refill refuses to run when a block's levels minus n
  is not b (balance without `--base`, or a hand edit, re-sized it), or when a refill note has no `from b` (an old
  format). Each case has its own message. On a locked block either case is reported as stranded, and its levels and
  note are left as they are. Refill writes no note for +0 and drops an earlier refill note then, so no note pins a
  base. `--measure` allows a +0 note, because it carries no refill levels.
- **Deposits.** Banks and every type that touches deposits are excluded: bank rows and static deposits supply and
  demand do not change. The report shows each country's urbanization drift against the funding table and the
  predicted urban-center supply by market. Funding re-measures afterwards (run order in "Bank funding").
- **`refill --measure`** reads SAVE (of REV) and CTL (of CREV), plain or `.zst`. The goods index and recipes come
  from each save's own revision. It writes both saves with dates and full revisions, the per-market (and per-state,
  for local goods) supply and demand of SAVE, the world figures balance's prediction needs, and one row per state
  and start owner. It refuses when the owners' absolute differences between the save's eligible levels and REV's
  history, summed, exceed 15% of the history's total. This is one aggregate figure, not a per-owner test. The
  control gets the same check against CREV's history. `--force` overrides both. It also refuses a `--save-rev` or
  `--control-rev` that is not a commit (the message names the option), an urban-center method of the control save
  that is missing at REV or CREV (it would read 0 jobs and count a full loss), and a history at REV with refill
  levels. `--provisional` marks the table, and `--write` is refused while it is marked.
- **Committed table: PROVISIONAL.** Measured from the deposits-alone 1946.4.1 save of 9f5a57acd against the CWP2
  control (batch 8299, 1946.9.1, 9c5ba426c). The control is 1.1% from CREV's history by the level check. The dry
  run after the guards (`state-refill/refill-dry-2.md` in the project's deposits reports): need 3.5M jobs (static
  5.9M, save 6.2M), 1.22M added in 166 levels, 2.28M left. By reason: cap + room + w = 0 1.81M, room + w = 0 0.22M,
  w = 0 0.14M, cap + w = 0 88k, lock 22k. GBR: need 1.49M, 700k added in 95 levels, predicted rate 5.0% (save
  7.3%, control 2.4%). The first dry run (`refill-dry-1.md`) placed 1.27M in 175 levels; the stricter market room
  and balance's world formula account for the difference.
- **Acceptance.** The start unemployment guard (`guard.py` in the econ audit's followup/start-balance-staples notes,
  outside the repo) compares with a deposits-alone control at the same date, and only 1946.2.1, 3.1 and 4.1 exist.
  So acceptance runs on the merged head's 1946.4.1 save, or a deposits-alone control at the settled date is run
  first. GBR is the deciding major.
- Tests: `python3 .claude/tools/tests/test_start_history_refill.py` (synthetic saves and history; a `--write` run,
  its rerun and a refill then funding chain on a small synthetic repository).

## Jobs that fit the workforce (`workforce.py`, Dec 2026)

`python3 -m tools.start_history workforce --write` takes levels off where a state asks for more workers than it has, and moves some to states with spare workers. Run it last; take it off with
`--undo --write` before balance, refill, funding or start-admin runs again. Numbers and reasons: [workforce.md](workforce.md).

## Labour density: levels / f (`tools/labour_density`, branch `econ/labour-density`)

The factor-intensity rule (`labour-density.md`) resizes a level of each free-standing building on the recipe side
(goods x f) and divides its 1946 levels by f through `parse`/`emit`, so output per country is conserved:

- per owner and building the total is max(1, round(levels / f)), spread by largest remainder (floor(levels / f) a
  block, the rest to the largest fractional parts); a block left at 0 is removed (275 blocks), unless it holds a
  company entry; a country keeps at least one level of an industry it had;
- locked blocks are carried on their own at max(1, round(levels / f)) under the locks carve-out above (an
  output-preserving recipe carry), the ROC, PRC, RUS Manchurian, NET and other locked rows included;
- company entries become max(1, round(levels / f)), then the company floor on RAW levels (the engine's
  COMPANY_MINIMUM_LEVELS_PER_HQ = 5; the companies rule's mechanism): a firm under 5 is raised to 5, a short block
  is topped up by moving levels in from the owner's other states (never created), and a firm whose country has
  under 5 raw levels is dropped and logged (PEMEX, Tata); `companies.tsv` follows the grants (`labour-density.md`);
- steelworks: 1,315 -> 536 levels (x2.5 output a level; 2,500 jobs a level): world steel supply +1.9% from the
  presence minimum and the locked blocks.

Rerun: take the pre-rule history, PMs and `companies.tsv` from the base and run `apply --base <it> --write`
(`labour-density.md`), then `companies --write` and `balance`. **Balance and level units:** the clamp model reads
`--clamp-rev`'s history with the tree's recipes (right for a unit change paired on both sides, such as crude x2.5
with its demand); a level resize paired with the history (labour density: goods x f, levels / f) is counted at
`--clamp-rev`'s levels / f (`clamp_level_units`, from the generated `tools/labour_density/factors.tsv`; skipped when
that file is absent or `--clamp-rev` already has it). A balance note already in `--base`'s history is kept and the
new factor appended (the factors compound). Rerun on the steel-recipe c0f7cfbca base (save 66fcad248 1946.10.1,
clamp f34652773): oil x1.04, ferroalloys x1.04, iron x1.01, bauxite x0.88 (clamp), aluminium x0.97, chemicals and
electronics x0.98, lead and tools x0.99 (30 blocks); idempotent.


## Staples in the start-capacity rule (`balance.py`, branch `econ/start-balance-staples`)

Coordinator (4 Dec 2026): staples are balanced like the other goods, by the same one-world-factor rule, clamp and
procedure. In the 1946 saves the farm goods were glutted (world producer price of grain 0.47, meat 0.47, fruit 0.29,
sugar 0.38), so private farms earned about 2.5 a year per employee, under the engine's hiring floor of 3
(`BUILDING_DEFAULT_MIN_EARNINGS_TO_HIRE_EMPLOYEES`) (collective-farms fix 6).

- **Scope** (`scope_goods`, `staple_goods`): the traded staple-category goods (grain, groceries, fabric, clothes,
  furniture, paper, wood; not merchant marine, which the port rules size) plus the main goods of the history's rural
  buildings (farms, ranches, plantations: meat, fruit, sugar, coffee, tea, tobacco, wine). `in_scope` and the
  industrial list are unchanged. Liquor, military goods and the other luxuries stay measured only; services,
  transportation and electricity are local.
- **Why staples were left out, and the model fixes.** They were dropped as "pop-needs goods" (buildings under half
  of demand) because three things decide their balance that the static model did not carry:
  1. *Subsistence output.* Subsistence buildings are not in the history but sell into the market: 250k of the
     world's 305k grain a week and 35k of 107k fabric in the 1946.9 save. The save's output is split into a
     commercial part (moved by history x recipes, as before) and a subsistence part (kept), plus displacement: a level
     the rule removes frees its workers (jobs a level x the building's staffing in that country in the save, employees
     over the save's levels), who make the state's subsistence output per worker (the save's, per state and owner);
     an added level takes them back. Subsistence buildings are labour-bound (3.2B slots, 0.8B employed), so the
     per-worker rate is the margin. This also corrects wood and fabric, which the old model scaled with their
     subsistence share included.
  2. *Substitution.* Pops split a need over its goods by weight x market sell share, clamped to min/max_supply_share
     (the rule in vanilla's `00_pop_needs.txt` header; the weights are the mod's own file). A good's non-building
     demand moves with its share of every need it is in (need sizes from the save's pops: workforce + 0.5 x
     dependents times the buy package of the pop's wealth; shares at base value; world level). It applies to every
     good in a need, industrial ones included (natural gas, plastics, glass, refined fuel move slightly).
  3. *Per-market demand* (`market_demand`). Demand at base is summed over markets, each market's output times the
     ratio its own producer price implies (the world price where it has no single-output sale). The world
     quantity-weighted price hid the big grain markets at the -75% floor (USA, FRA, HND 0.25-0.27, BRZ 0.29, RUS 0.34):
     world grain reads 1.82, not 1.70. A market at the floor implies 2.0, a lower bound. This applies to every good.
  The pop-needs exclusion still applies to goods outside the staples (clippers, commercial aircraft).
- **Iteration changes** (every good): `--goods` limits which goods get a factor while the rest of the scope is
  still predicted; a good back inside the band with a factor (moved there by others' factors) relaxes toward 1 as far
  as the band allows; after ten rounds steps are damped (geometric mean) but "settled" is judged on the full step
  (up to 60 rounds), because whole levels made plastics and copper oscillate.
- **Run** (exact commands; rerun both after any merge that touches the history, recipes or this rule):
  `python3 -m tools.start_history balance --save <1946.9.1 save of 9c5ba426c> --save-rev 9c5ba426c --clamp-rev f34652773 --base 5be6a2881 --write`,
  then `python3 -m tools.start_history companies --write` and `caps`. The save is batch 8299's 1946.9.1 autosave
  (`~/forge/observer/...-batch-8299/saves/1946.9.1.v3.zst`, decompressed; staging build 9c5ba426c, whose history,
  recipes, buildings and pop needs equal CWP2 5be6a2881's, so no static carry). It is a full run: as a fresh save of
  the tree it is also the next iteration for the industrial goods asked for above. `companies --write` moves no
  levels (it re-splits three company grants inside their blocks: Unilever, Vale, Bombay Dyeing back to 5).
  Idempotent: rerunning both gives the same history and a byte-identical report; 1,935 blocks.
- **Result (static).** Clothes x0.74, groceries x0.70, furniture x0.94, paper x0.94, tobacco x0.81, tea x1.73;
  grain, meat, fruit, sugar, coffee and fabric at the 0.5x clamp; wine 1.00. Predicted world supply/demand (save ->
  after): grain 1.82 -> 1.56, meat 1.66 -> 1.26, fruit 1.90 -> 1.15, sugar 1.81 -> 1.16, coffee 1.31 -> 1.24, fabric
  1.54 -> 1.32, groceries 1.51 -> 1.10, clothes 1.47 -> 1.10, tea 0.95 -> 0.90. Industrial goods: chemicals x0.88
  (farms' fertilizer demand falls), natural gas x0.83, electronics x0.86, plastics x0.88, engines x0.94, wood x0.97,
  coal x0.99, iron x1.10, ferroalloys x1.04, aluminium x1.02, bauxite x0.97 (clamp). Levels: grain farms 2,608 ->
  1,410, ranches 1,850 -> 1,011, plantations 4,285 -> 2,968, food industry 2,220 -> 1,568, textiles 2,876 -> 2,153;
  about 39M fewer job slots, 33M employed at the save's staffing (USA 5.7M, RUS 1.7M, GBR 1.5M, FRA 1.2M, BRZ 1.2M,
  JAP 0.8M, HND 0.7M); PRC's blocks are locked (Chinese Civil War). Tables: the econ audit's
  followup/start-balance-staples notes (outside this repo).
- **Acceptance (grain farms, model_c's calculation).** At the world price (0.47 -> 0.58): 3.6-7.1 a year in USA, GBR,
  FRA, RUS, PRC, HND, BRZ, JAP (1.9-3.1 before). At each market's own price, scaled by the world change: USA 3.4, GBR
  7.0, RUS 4.9, PRC 6.0, HND 3.6, but **FRA 1.9, JAP 2.9, BRZ 0.7** (FRA and BRZ were negative before: the
  chemical-agriculture PMs' inputs cost more than grain at the floor). Ranches and plantations clear 3 in every
  market. **The subsistence ceiling closes most of the rest:** it is still cutting in 1946.9 (ROC, HND, PRC, PAK, IDS
  at 8 steps with positive gaps), and at its equilibrium steps world subsistence grain falls 14% (40k a week), grain
  1.56 -> 1.34 (price 0.74), and grain farms at market prices are 3.3-9.2 everywhere (BRZ 3.3, lowest). The tool holds
  subsistence output at the save's level; this is a sensitivity, not part of the rule.
- **Caveats.** (1) Grain is 82% subsistence, so the rule cannot move it much itself: with the substitution term off,
  grain stays above its save ratio and simple farming earns ~2.2. Its price rise comes from cutting the other basic
  foods, whose demand moves to grain; the save's cross-section shows flatter ratios between foods than weight x
  share predicts, so this strength is the assumption to check in game. (2) Jobs: the released workers go to
  subsistence where the state has some, else jobless (start-SoL risk). (3) Subsistence ceiling: subsistence sales
  rise 11-16%, peasant wealth +1.3-1.8 levels; W_low +0.0-0.3 from fewer, poorer farm laborers (farm laborers are
  4-47% of its workforce), up to +2.3 if farm wages follow earnings fully. Equilibrium steps change by -1 to +2
  (JAP 7 -> 8-9, FRA 0 -> 1-2, PRC 12 -> 12-13, BRZ 12 -> 11-13, HND 10 -> 10-11), none in USA, GBR, RUS.
- **Deposits (`econ/deposits-bank-funding`).** That branch leaves untraded goods (`tradeable = no`) out of `in_scope`.
  No staple is untraded (the untraded goods are services, telecommunications, deposits and gold), and `scope_goods`
  also drops any untraded good from the staples, so the two rules compose. The code merges cleanly; both branches
  regenerate the history, so **whichever lands second merges the other, then reruns `balance` (command above, on a
  fresh save if the first one changed the economy) and `companies --write`.** Collective farms are to be merged on top
  of this branch to re-estimate their subsidy at these prices: same rerun.
- **Merged with deposits (5 Dec 2026, merge of 9d9bfe995).** Generated history conflicts were taken from this
  branch's side, then regenerated:
  `balance --save <1946.4.1 save of 9f5a57acd (deposits first-month probe)> --save-rev 9f5a57acd --clamp-rev f34652773 --base 9d9bfe995 --write`,
  then `companies --write`. `--base` is 9d9bfe995 because `balance` regenerates every file from the base's history,
  and the merged tree's pre-balance history is deposits' own: this branch changed history only through `balance`,
  and CWP2 5be6a2881 changed none since the merge base. With a balanced base the factors would compound. Bank blocks
  come through unchanged from deposits (financial services is measured only, so `balance` never scales banks).
  `funding` (dry) moves nothing on its table. The run is idempotent (byte-identical history and report on a rerun).
  Result: 54.1M job slots cut (staples alone on the 1946.9.1 save: 39.4M). Groceries x0.52, wood x0.77, tools and
  engines x0.84, tobacco x0.55. The other staples are at the 0.5 clamp, as before.
- **The funding table is stale on the merged tree.** This rule's cuts lower static urbanization by 10-44% in 55
  countries, and urban centers follow urbanization. So `funding` refuses to run without `--force` until
  `funding_uc_1946.tsv` is measured again from a settled (about 1946.6) save of the merged tree. Then run `funding --write` and
  `companies --write`. `balance` need not rerun for banks.
- **Start-unemployment guard on the merged tree: fails statically for GBR.** Deposits alone measured GBR at 7.3% on
  1946.4.1 (2.2M unemployed: Midlands, East Anglia, Lancashire, West Country, Wales). The merged rule releases 2.6M
  more employed in Britain (static 15.6%, soft variant 11.3%; USA 11.0% / 5.8%). A per-market fill of short goods in
  states with unemployment, tested outside the repo, leaves GBR at 13.7% / 9.3%. Tables and scripts: the econ
  audit's followup/start-balance-staples/GUARD.md, "Merged tree". The fallback for GBR (a phased urban-center cut) is
  the owner's call.
- **Soft staples and the market fill (5 Dec 2026, coordinator's decision on the guard; review fixes the same day).**
  The branch carries the soft rule (it was the fallback branch `econ/start-balance-staples-soft`) and a fifth rule,
  the market fill, both in `balance.py` (module docstring, rules 4 and 5):
  - *Soft staples*: a staple's supply stays at least x0.75 of `--clamp-rev`'s (`STAPLE_MIN_FACTOR`, not the 0.5
    clamp), so its factor is at least 0.75 / moved_before (`staple_floor`; moved_before = static supply at `--base` /
    at `--clamp-rev`, as the 0.5-2x clamp divides by it). No country's levels of a staple fall below 0.75 of its own
    levels at `--clamp-rev` (its main producers' levels there, in the tree's level units) by rounding. The map-capacity
    repair of blocks already over capacity can still cut further: FRA sugar 14 -> 8 and BHN meat 1 -> 0. A staple's
    band reaches 1.3 at the top (`STAPLE_BAND_HI`). Because the floor is relative to `--clamp-rev`, a rerun on an
    already balanced base does not compound it to 0.56. The floor is at most 1, world and per country: it only limits
    a cut and never raises a country's levels (on a rerun FRA sugar, which the map-capacity repair had taken to 0.571
    of its `--clamp-rev` levels, got a floor of 1.31 and sugar came out +2 before this cap). A dry rerun on the
    balanced tree (`--base` the new tip, with or without the fill) moves a staple by 0-5 levels, all cuts toward
    exactly 0.75 where whole levels and the one-level minimum left a country above it (meat -5; groceries, fruit,
    sugar, tobacco -1; the rest 0); no staple goes below 0.75 of `--clamp-rev`. Of the other goods only cement
    (243 -> 232, still within the 0.5 clamp: the first run's whole levels left it at 0.60 of `--clamp-rev`) and glass
    (-1) move. Two fixes in the same change: the per-country floor's total is
    spread by largest remainder from the floor total itself (rows scaled by the factor could not reach it, so CZH
    groceries came out 89 for a floor of 90). And on a fresh base the floor moved a few levels where the labour-density
    rounding left the tree above `--clamp-rev`'s fractional levels (NET groceries 58.0 -> 60).
  - *Market fill* (`market_fill`, `fill_goods`): after the world factors, each market whose own supply of an
    eligible good is under 0.9 of its own demand gets levels of the good's main producers back. A good is eligible
    only if the world factors rule on it: in scope, not "measured only" (so no pop-needs or luxury good such as
    consumer electronics, automobiles, clippers or tourism, whose price-implied demand a three-month save does not
    pin down), and in `--goods` when that is given (`--goods` now limits the fill too). Its world factor must also be
    no cut (>= 1), both in this run and cumulatively against `--clamp-rev` (factor x moved_before, as the clamp
    counts it), not at the staple floor, and its world supply/demand before the fill not above the band's top, so the
    fill never works against the world factors, this run's or an earlier run's: 9d9bfe995 already carries the
    deposits branch's balance (aluminium and electronics x0.57, lead x0.60, copper x0.83, coal x0.84, explosives
    x0.90, chemicals x0.91), which the fill had been undoing. Over all markets together the fill also stops before a
    good's world supply/demand passes the band's top (`world_room`, in the good's own static output). Levels go on
    existing, unlocked blocks in member states with workers out of work (the save's unemployed + those the factors
    released there - those they hired - jobs already filled; a level needs half its jobs there), labour class L
    first, then M, then K (`tools/labour_density/classes.tsv`; unclassed buildings, such as mines and oil rigs, are
    not filled), within map capacity, one level at a time while it brings supply nearer to 0.9 x demand, at most
    doubling the market's levels. Market supply counts every row's output of the good (main producer or not), as the
    denominator at the save's history does. Fixed order (best class, market id, good), so it is deterministic; it
    runs from `--base`, so a rerun writes the same tree. `--no-fill` skips it. History notes say `market fill +N`.
    Known behaviours: the last level can overshoot 0.9 x demand by up to one level (furniture 1.12 in GUA's market),
    and the world ratio after the fill is reported, not re-balanced. The fill can push goods it did not fill slightly
    past their band through displacement and its producers' inputs (glass 1.0999 -> 1.1012; with the wider fill
    before the cumulative test, glass 1.1013 and plastics 1.1011). The input demand of earlier fills' levels (paper
    for furniture) is not counted, nor, in a market's supply, an earlier fill's levels of another good's producer
    that also makes this good (a by-product row). A state needs half
    a level's jobs out of work but the level takes all of them, so a budget can go up to half a level negative. A row
    the world rule moved and the fill brings back to exactly its base level is not rewritten and has no note. Log
    lines name a market by its owner's tag.
  - *Iteration*: whole levels per country made goods near a band edge cycle for all 60 rounds (oil between 0.942,
    inside, and 0.945, over 1.1; natural gas creeping to its next level and being cut back). A step that reverses a
    good's last one now takes the mean of the last two rounds' factors, or holds when the good is inside the band and
    within 0.5% (`SETTLE`) of its last factor. A good outside its band never counts as settled, however small its
    step, unless it is held at its clamp (tools had settled at 1.1008), and the iteration keeps the factors of its
    last evaluated round. It settles in 11 rounds; the log names the goods averaged, and if it does not settle, the
    goods whose step reversed in the last 5 rounds.
  - *Run*: the same command as the merge above (`balance --save <1946.4.1 save of 9f5a57acd> --save-rev 9f5a57acd
    --clamp-rev f34652773 --base 9d9bfe995 --write`, then `companies --write`). Idempotent (rerun: clean tree,
    byte-identical report); the 318 bank blocks equal 9d9bfe995's (urban centres have no history blocks). Known
    limitation: no later save of a deposits build exists, so it reads the 1946.4.1 first-month probe (three months
    in, not the settled ~1946.10 this rule asks for); some of the cut may be an unsettled-save artefact. Rerun on a
    ~1946.9-10 save of the merged tree when one exists.
  - *Result (static)*: 25.8M job slots cut against 9d9bfe995 (full staples on the merged tree: 54.1M; 25.5M before
    the review fixes, 23.4M before the fill-scope fix). Staples at the floor (grain, meat, fruit, sugar, coffee,
    tobacco x0.75; fabric, groceries x0.74, their floors relative to `--clamp-rev`), clothes x0.86; furniture, paper,
    tea, wine 1.00; cement x0.58, glass x0.80, plastics x0.78, natural gas x0.82, engines x0.86, tools x0.88, oil x0.94,
    steel x0.95. Eligible for the fill: ferroalloys, furniture, iron, refined fuel, sulfur, tea, wine (paper, at 0.99
    of `--clamp-rev`'s supply, is out). It adds 17 levels, 105k jobs, in 9 market/good pairs (furniture 10 levels in
    6 markets, refined fuel 7 in 3); 84 levels, 0.39M jobs, 39 pairs before the review fixes, whose explosives,
    paper, chemicals, electronics and aluminium undid the earlier balance's cuts. GBR's market (the sterling bloc)
    gets refined fuel +4 (9k jobs; explosives +14 and aluminium +2 are gone). At the floor, grain, fabric,
    fruit, sugar and meat (1.73) stay above the band's 1.3 top, as do groceries 1.41, coffee 1.38 and tobacco 1.33.
  - *Start-unemployment guard, static upper bound* (control = deposits alone, its 1946.4.1 save): GBR 11.3% against
    7.3% (limit 9.3%: fails by 2.0 points; 11.0% before the review fixes, 9.4% before the fill-scope fix, accepted:
    the fill is not tuned to the guard); USA 5.8%, JAP 4.5%, BRZ 3.2%, FRA 2.6%, RUS 1.4%, HND 0.5%, PRC 0.5% (all
    pass). Upper bound: it counts
    every released worker as unemployed unless the state has spare subsistence slots, and the farms the rule cuts
    free arable land for subsistence. The in-game load check decides.
- **Missing.** Per-market factors (the rule is one world factor; FRA, JAP and BRZ grain stay glutted at the clamp);
  per-state substitution supply (`LOCAL_GOODS_SUBSTITUTION_SUPPLY_GDP_FACTOR`); the ceiling's equilibrium in the
  subsistence term; grain, meat, coffee and fabric stay above the band at the clamp; liquor and pharmaceuticals (1.94)
  are not in scope. The static prediction is unchecked in game until the load check and a run set read it.
## Trade capacity (start audit round 2, `python3 -m tools.start_history trade`, branch `fix/start-trade-capacity`)

Trade capacity comes only from trade centre levels (+10 per staffed level, in the state that holds them); about one level
carries `traded_quantity` units of each good a week. In the CWP2 start 409 of 778 states had none, 247 were full, and 35
states in 11 landlocked countries had no world-market hub, so their trade centres gave zero. One rule for every country
(`trade.py` docstring has the details): need = the trade the save shows (sum of |net trade| / traded_quantity per state)
plus the units short at buildings where the world has a surplus (same unit); target = max(levels, ceil(1.1 x need));
extra levels go to hub states in proportion to trade centre + 2 x port levels + 0.1 per million people, at most 0.8% of
the state's people in trade centre jobs, skipping states whose centres run under half staffed. Countries with no hub get
vanilla's route, a `transit_rights` treaty from a coastal neighbour (`trade_transit.tsv` ->
`common/history/treaties/cwp_transit_rights.txt`, the mod's treaties path is replaced so vanilla's file is not read).
The table covers every country with no hub in the save plus every landlocked own-market country (CZH, HUN; FOZ and FEZ
left the table when they joined the French market, see "Start gaps" below; they borrow an occupier's hub in the save, a market reshuffle drops it; puppets
and protectorates share the overlord's market and need no row); the report lists all landlocked countries and fails
if one needing a row has none. Each added level also uses 4 merchant_marine a week (`pm_regular_trading`): per market
the part of that demand its own surplus does not cover is made by growing port blocks that already make it (about 60
a level, `pm_mechanized_breakbulk_port`), split by the countries' new demand, then by port levels, within the 90th
percentile port-jobs share of the state's people; a market with no such port (landlocked, on a transit route) is left
to imports (about 640 a week of the ~780 not covered). Only `building_trade_center` rows, `building_port` rows that
already make merchant marine, and that treaty file change. The rule supersedes the trade centre sizes of S2 and S5-S8
(their probes showed capacity full at the cut sizes); explicit locks (ROC, PRC: Chinese Civil War thread) are kept and
their need is reported. Run after the slices and `shares`, with `--base` the history before it; it is independent of
`balance` and `companies` (those never touch trade centres). The treaties work: in 17 saves from December 2026 every
country here had a hub as long as its treaty partner ran its own market.

### Transit rights when a market is merged (2026-12-23)

**Engine fact, read from 17 saves (seven builds).** A `transit_rights` treaty stops working when the granting country
becomes a junior partner in a customs union, although the treaty stays in force. The landlocked country then has no world
market hub unless a second treaty gives it one, and its trade centers stop. Seen for Austria (via Italy) after the US bloc
took Market Unification, Czechoslovakia (via Poland, in the Soviet market) once it left that market, Ethiopia without
Eritrea (via Djibouti, in the French market) and Fezzan (via France, in the US market). In the Austrian case GDP fell from
26.9M (March 1950) to 5.9M (January 1956) and all 13 hydroelectric levels, whose upkeep is imported, were gone.

A country that runs its own market can grant a hub on a junior partner's land, even with no border of its own: in 528c902ee
(May 1956) France held no land next to Fezzan, whose only transit treaty was with France, and Fezzan used the hub in
Senegal, which belonged to a French subject.

**Rule (every country).** Each month a country that runs its own market, has no world market access and holds transit
rights from a country that now trades in someone else's market gets the same rights from the owner of that market, for a
binding 10 years, tried at most once a year. The route has to be able to work: the market's owner reaches the world market
itself, and the landlocked country borders a state in that market. A hostile owner gives nothing (war, an embargo either
way, an antagonistic or belligerent attitude), so a Czechoslovakia embargoed by Moscow
gets nothing from Moscow; it may then ask a coastal neighbor
([economy-overhaul-trade.md](economy-overhaul-trade.md), section E). Isolationist
countries and rebels are left out. A landlocked player is asked first (`cwp_transit_market.1`); refusing closes the matter
for five years. The member's own treaty stays and works again if the markets separate. `cwp_transit_monthly`
(`common/on_actions/cwp_transit_on_actions.txt`), with its effects and triggers in `cwp_transit_*`. The treaty article also
accepts a border with any state in the granter's market, so players and the AI can negotiate such a treaty themselves.

**Deliberate.** The market's owner is not asked, a human one included: it takes over a promise its partner made when it
took over the partner's market. After the 10 years it can withdraw, but the rule renews the treaty while the partner's
own treaty stands and the owner is not hostile (an embargo counts).
The taker pays the article's influence cost for both treaties.

**Is a power bloc member a junior partner?** Vanilla's text says so: a customs union is "usually enforced via" a power bloc
principle, and Market Unification's modifier is described as putting all members in the same customs union. No script or
save proves that `is_junior_in_customs_union` reads it, so the rule compares each country with the owner of its market.

**Not covered here.** A landlocked country that has no transit rights at all (Palestine in 10 of those saves, Laos in 6):
see [economy-overhaul-trade.md](economy-overhaul-trade.md), section E, where it asks its friendliest neighbor for them.
The two rules land together. That one reads `cwp_transit_article_lost_to_merger` and `cwp_transit_borders_market_of` from
`cwp_transit_triggers.txt`, so keep their names and parameters.

**Check in game.** Untested. The one open engine question: does the hub also work across the land of a power bloc member
(Italy) rather than a subject? Quickest test: load a save where the US bloc has Market Unification level 2 and Austria is
outside it, run two months, and see whether Austrian states have world market access again. Also watch Austria's influence.

## Start gaps: cut-off states, railways and offices (`python3 -m tools.start_history gaps`, Dec 2026)

Rule (Jack): no shortage, missing market access or other problem a player would want to fix on day one, unless history
supports it. Measured on the 1946.2.1, 4.1 and 7.1 saves of an observer run of the 0.3.0 files. **A test game ran
on 9496ff678 (results below); everything marked as later there is untested in game.**

**What was wrong, and the fix**

| Found | Fix |
|---|---|
| Islands and exclaves with no port and no land route to their market capital lacked every input good (Iceland, Gotland, Faroes, Donegal, Azores, Crete, Surabaya, New Guinea, Micronesia, Fiji, Albania's coast, Republican Java and Sumatra; Karachi once Pakistan forms) | ports, `gaps_1946.tsv` |
| A transit right granted by a country that sits in someone else's market gives no trade hub: Ethiopia (from Djibouti) never had one, Afghanistan and Tibet (from India) only after India left the British market | grantor is the market's head (`trade_transit.tsv`): France for Ethiopia, Britain for Afghanistan and Tibet, India kept as a second row for when it leaves |
| North Korea, the Ryukyus, the Fezzan and the French zone each had `grant_own_market` but no trade centre (the French zone's southern half has no land route to its northern half); Brunei had no overlord at all | own-market pacts removed, so they trade in the occupier's market; North Korea and the Ryukyus get a trade centre for the day the occupation ends; Brunei is a British protectorate, which also makes it a colony in the Winds of Change entry |
| Oman, Tibet and Yemen had Isolationism, which bans all foreign trade | Mercantilism: they were closed to visitors, not to trade. Nepal and Bhutan keep it (they sit in the British market, so it cuts nothing off) |
| Every urban center opened on "No Public Transport"; 126 of 779 states were over their infrastructure | `common/history/production_methods/cwp_city_transit_1946.txt` runs city railways in the 23 countries that start with the technology, except in 26 states with no power station. Hungary, Spain and Greece also had underground lines but lack the technology |
| Most other states over their undamaged infrastructure | 1 to 5 railway levels each: undamaged infrastructure (saved value / (1 - 0.0075 x devastation)) must be 1.1 x use |
| Social Security at level 5 in three Western packages paid 14-35% of GDP | level 3 (see `institutions.md`) |
| Offices far above need in poor countries that opened in deficit; offices in the wrong states (USA: 88 in Maryland, none in Pennsylvania or California, 38% of the people beyond tax capacity) | offices moved to population or cut, same table. Tax capacity a state = (125 + 20 x Administration level + 50 x offices, + 200 with hereditary bureaucrats) x law multipliers, in units of 10,000 people |
| Yugoslavia ran every institution at 3; Macau had a railway and a university, South West Africa three universities | state capacity tier 2; removed |

**Problems kept, with the reason**

| Kept | Support |
|---|---|
| War-damaged transport in Germany | Most bridges over the big rivers down; in May 1945 about 1,000 of 13,000 km of track usable in the British zone, 500 of 5,667 km in the French ([bpb](https://www.bpb.de/shop/zeitschriften/izpb/deutschland-1945-1949-259/10057/infrastruktur-und-gesellschaft-im-zerstoerten-deutschland/)) |
| Same in Yugoslavia, and its budget deficit | Three quarters of the bridges and half the rolling stock gone; 415.6 million dollars of UNRRA relief ([Istorija 20. veka](https://istorija20veka.rs/wp-content/uploads/2020/07/2020_2_6_ajl_129-150.pdf)). That relief is not modelled |
| Same in Poland | 23,000 freight cars and 2,500 locomotives idle for lack of repair shops ([UNRRA, 7th report to Congress](https://www.govinfo.gov/content/pkg/GOVPUB-S-8a84b5b7007d67e7aac43148bedeb290/html/GOVPUB-S-8a84b5b7007d67e7aac43148bedeb290.htm)) |
| Same in Hungary | 79% of passenger carriages lost ([Peterffy](https://real.mtak.hu/91350/1/P%c3%a9terffy.pdf)) |
| Same in Bohemia and Moravia | "The most serious damage suffered by Czechoslovakia ... was to its transportation system", few bridges rebuilt by September 1945 ([UNRRA, 5th report to Congress](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5800-06b2fdc21c962fb2d595ba426c877dbf/html/GOVPUB-PR32_5800-06b2fdc21c962fb2d595ba426c877dbf.htm)); some places around Ostrava 80-90% destroyed ([Radio Prague](https://english.radio.cz/80-years-ago-moravia-ostrava-offensive-bloodiest-battles-czech-soil-8844927)) |
| Same in the western USSR | 65,000 km of track, 13,000 railway bridges and about 4,100 stations destroyed ([Rosstat](https://rosstat.gov.ru/storage/mediabank/VOV_ENG(1).pdf)) |
| Same in Java | the Japanese took up track (6,811 km in 1939, 5,910 km in 1950) and shipped locomotives away; the network was split between the Republic and the Dutch until 1949 ([Wikipedia](https://en.wikipedia.org/wiki/History_of_rail_transport_in_Indonesia)) |
| Chinese states cut off and short of goods (owned by the Chinese Civil War thread, not touched) | Tientsin-Pukow line cut and repair blocked in 1946 ([FRUS 1946 IX, 215](https://history.state.gov/historicaldocuments/frus1946v09/d215)); traffic on the Peiping-Mukden line stopped by sabotage ([Press, 14 Jan 1947](https://paperspast.natlib.govt.nz/newspapers/CHP19470114.2.15)) |
| No railway in Kabul | the only line, the Kabul tramway, closed and was dismantled in the 1940s ([Wikipedia](https://en.wikipedia.org/wiki/Afghan_railway_history)). Goods came by lorry over the Khyber, by which most foreign trade went ([Wikipedia](https://en.wikipedia.org/wiki/1948_in_Afghanistan)), so Kabul has the state trait Khyber Road (+25 infrastructure; it takes the slot of Mes Aynak, whose copper bonus only came with a late technology) and 3 trade centre levels instead of 1; before that 3 infrastructure served a use of 16. Lhasa also has 3 trade centre levels |
| India and the other colonies reach few taxpayers (74% of India's people beyond tax capacity) | taxes stayed at 5-7% of national income ([Encyclopedia of India](https://www.encyclopedia.com/international/encyclopedias-almanacs-transcripts-and-maps/fiscal-system-and-policy-1858-1947)) |
| Philippine deficit | revenue 30-40 million pesos against about 270 million of spending expected ([FRUS 1946 VIII, 664](https://history.state.gov/historicaldocuments/frus1946v08/d664)) |
| Romanian and Hungarian deficits, if any remain | reparations and occupation costs: about 35% of Hungary's national income in the first year, by a US estimate ([Cliff 1952](https://www.marxists.org/archive/cliff/works/1952/stalsats/pt1-ch04.htm)) |
| No railway in Lhasa | "no mechanical transport", "practically no wheeled traffic" ([The Spectator, 4 May 1951](https://archive.spectator.co.uk/article/4th-may-1951/8/unknown-tibet)) |
| No railway in Urga | the line from Naushki reached Ulaanbaatar in November 1949 ([Wikipedia](https://en.wikipedia.org/wiki/Trans-Mongolian_Railway)) |
| No railway in Urumqi | the line from Lanzhou was begun in 1952 and reached it in 1962 ([Wikipedia](https://en.wikipedia.org/wiki/Lanzhou%E2%80%93Xinjiang_railway)) |
| No railway in inland Mauritania and Niger | first Mauritanian line 1961-63 ([Wikipedia](https://en.wikipedia.org/wiki/History_of_rail_transport_in_Mauritania)); none in Niger in the colonial era ([Wikipedia](https://en.wikipedia.org/wiki/Roads_in_Niger)) |
| No railway in Santa Cruz (Bolivia) | completed in the 1950s ([Wikipedia](https://en.wikipedia.org/wiki/Rail_transport_in_Bolivia)) |
| Poor access in Isfahan, Mashhad and Urmia | the Mashhad line opened in 1957, a branch to Isfahan was still a proposal in the early 1960s, the line west of Lake Urmia was being built then ([Farnworth](https://rogerfarnworth.com/2020/03/28/railways-in-iran-part-3-1945-to-the-1960s/)). Isfahan and Khorasan keep the one level older history data gives them, which stands for the truck roads |
| Easter Island cut off | islanders were confined to Hanga Roa until the 1960s and could leave easily only once the airport was built in 1965 ([Wikipedia](https://en.wikipedia.org/wiki/Easter_Island_History)) |
| Almost no economy in eastern Colombia (Guaviare) | under 2% of Colombians lived there, see below |

**Tabriz and Mahabad** had no trade at all: Azerbaijan had no trade centre, and Mahabad's transit right came from Iran,
with which it is at war from the first day. Both now have a right from the USSR, which bought Mahabad's whole tobacco crop
([Wikipedia](https://en.wikipedia.org/wiki/Republic_of_Mahabad)), and Tabriz gets the railway to Soviet Julfa, opened in
1915 ([Wikipedia](https://en.wikipedia.org/wiki/History_of_rail_transport_in_Iran)), and a trade centre.

**Indonesian paper.** The Republic made 65 paper a week for offices that use 1,100, and their output fell from 157 to 62
bureaucracy a level by July. Java's two mills, Padalarang (1922) and Letjes (1940), were missing
([Wikipedia](https://en.wikipedia.org/wiki/Pulp_and_paper_industry_in_Indonesia)); both are in. It stays short: these
were its only modern mills. Yugoslavia is short too (234 made, 1,191 used): it has no sulfur in its market.

**Offices nobody needs** (24 Dec 2026, on Jack's word: "prune starting bureaucracy so that nobody's spending too much on
government admin when they don't need to"). In the 1 February save the world made 1.13 million bureaucracy and used 0.74
million: the United Kingdom used 31% of its supply, Canada 36%, Siam 12%, British West Africa 10%, and offices took over 90%
of all spending in Siam and Ethiopia. One rule for every country, rows in `gaps_1946.tsv`:

- A country keeps enough offices for its use to be at most 85% of supply in February (the `start-admin` margin) and at most
  95% in the April and July saves of the same run.
- A state keeps the offices its people need to be taxed (people + 10%, against the tax capacity formula in the table
  above); a state that isn't incorporated needs none, because it pays no such taxes. An office costs 500 to 1,300 a week.
- The larger of the two counts. Where bureaucracy needs more than taxes do, incorporated and fully staffed states keep
  theirs first (the Dutch offices in the outer Indies were half empty). Each country with an office keeps at least one.
  Cuts under a tenth of a country's offices are not made.

Result: 77 countries, 6,315 offices down to 5,192, about 940,000 a week saved. The largest:

| Country | Offices | Saved a week | Use of supply, February / July |
|---|---|---|---|
| United Kingdom | 401 to 148 | 313,000 (16% of income) | 85% / 91% |
| British West Africa (SOK) | 138 to 58 | 58,000 (35%) | 24% / 27%, the rest are for tax capacity |
| Canada | 86 to 36 | 49,000 (21%) | 84% / 90% |
| Siam | 83 to 30 | 39,000 (32%) | 34% / 36%, tax capacity |
| British zone of Germany | 143 to 98 | 35,000 (15%) | 84% / 84% in April |
| Argentina | 97 to 45 | 28,000 (9%) | 84% / 82% |
| Indonesia | 106 to 70 | 28,000 (10%) | 59% / 60%, tax capacity |
| Mexico | 100 to 66 | 27,000 (9%) | 84% / 85% |

Not cut: ROC and PRC (the Civil War's tags); India, Burma and Ceylon (`fix/india-1946-civil-service` gives them the laws
and institutions of their civil service and the offices for it); Russia, Japan and the Philippines (they need theirs by July). The economy
branch's Latin American laws keep the institution levels that are counted here. All percentages are calculated from saves
made before the cut. Work it out again from a new
1 February save if a start law, an institution level or an office's output changes: output of an office = (supply - 100) /
staffed offices in that save.

**Bureaucracy after the earlier office cuts** (before the round above; `gaps_1946.tsv` levels at the output per office of the 1 February save): use is at
most 92% of supply in every country cut (Iceland 36%, Bulgaria 54%, Hungary 72%, Romania 75%, Poland 76%, Yugoslavia 92%
before its institutions went to tier 2). Offices are fully staffed on 1 February. Fewer levels in the April save are
offices the AI pulled down (Bulgaria 28 to 13, Iceland 13 to 1), not empty ones. A later drop comes from the AI switching
offices to `pm_organic_administration` (Bulgaria by July, Yugoslavia by April, in debt) or from the paper shortage.

**Argentina's motorways** (24 Dec 2026). Argentina held nine National Highway Systems, one in most of its states, and no
other country had any. The building stands for a national net of controlled-access roads. In 1946 Argentina had one such
road, [Avenida General Paz](https://en.wikipedia.org/wiki/Avenida_General_Paz) around Buenos Aires (from memory, not checked
in a source: the rest of its road programme since 1932 was ordinary roads). They were a leftover and are gone. Each gave 100
infrastructure, 10% more of it, and a little from cars. Without them every state stays above its use: in the July save, with
railways far below full staff, the tightest is Rio Negro, at about 230 against 177.
Open on this branch: nobody can build the National Highway System (`potential` is `always = no`), so
`je_interstate_highway_system` can't be completed; the building tabs work corrects that on its own branch.

**Power bloc statues.** Venezuela (Miranda) and Uruguay each held a finished power bloc statue. The statue is something a
bloc's member builds in the game, not a monument of 1946, and no other country had one. Both, and the motorways, came in
with one commit in August 2026 ("building history", f61a8147b) whose follow-up calls it generated history, not a choice
anyone wrote down. They are gone (3 prestige, 25%
conscription in the state and 500 soldiers' jobs each).

**Easter Island.** The Easter Island heads stood in the French part of `STATE_TAHITI`; they are now in the Chilean part, which
is Easter Island (2,400 people). That part also lost a university and a railway. The other monuments of the start are real and
belong to the right country; Arg-e Bam stays in Laristan though Bam is in Kerman (it is only a map model).

**Colombia's people were in the wrong places.** Guaviare, the empty eastern plains, held 3.4 million people, 23 railway
levels and most government offices, while Cauca (the state with Cali, Buenaventura, Popayan, Pasto and Neiva) had 0.7
million and could not staff its industry (207 infrastructure used against 66). People now follow the 1951 census by
department ([CEPAL, table 1](https://repositorio.cepal.org/server/api/core/bitstreams/a0c3181a-2847-4c1e-9e3a-6c18066f4db6/content));
the national total and each culture's total are unchanged:

| State | Departments counted | 1951 census | Share | Before | Now |
|---|---|---|---|---|---|
| Antioquia | Antioquia, Atlantico, Bolivar with Cordoba, Magdalena, both Santanders, La Guajira | 4.64m | 40% | 4.36m | 4.36m |
| Cundinamarca | Bogota, Cundinamarca, Boyaca, Tolima, Caldas | 4.18m | 36% | 2.35m | 3.94m |
| Cauca | Valle, Cauca, Narino, Huila, Choco | 2.52m | 22% | 0.72m | 2.38m |
| Guaviare | Meta, Caqueta and the other eastern territories | 0.20m | 2% | 3.44m | 0.19m |

Its buildings moved with them (blocks marked `colombia-1951 census`): offices and universities mostly to Bogota, oil to
Antioquia (Barrancabermeja), logging, rice and small industry to Cundinamarca and Cauca. Its 23 railway levels are gone.
Cauca's industry is unchanged: Valle alone had 13% of the country's industrial jobs in 1945
([Espana and Sanchez](https://economia.uniandes.edu.co/sites/default/files/imagenes/eventos/Industrializacionregional-IrinaEspana-FSanchez.pdf)),
and by an estimate from the February save (about 1.05m jobs, 1.17m workers) its new population can staff all of it. Arable land was split by where the
peasants were, so it moved too (`arable-land.md`). `specs/CLM.tsv` is the older record and is not rerun. Left as it was: the map gives Cauca no sugar plantations, though the
Valle was cane country, so all 21 levels stand in the other two states.

Support for the changes: Oman took 5% customs, its main revenue, on trade of 510,120 pounds in 1928-29
([Muscat trade report](https://www.qdl.qa/en/archive/81055/vdc_100066080884.0x00001f)); Tibet traded freely through India
before the war and exported wool ([FRUS 1948 VII, 656](https://history.state.gov/historicaldocuments/frus1948v07/d656));
Yemen had commercial treaties with the USSR (1928) and Britain (1934) and imported Soviet oil
([al-bab](https://al-bab.com/yemen-myth-isolation%C2%A0)); trade between Japan and its former islands was banned in
February 1946 and Okinawa lived on US supplies ([Asia-Pacific Journal](https://apjjf.org/?p=26104)); the Soviet Union was
North Korea's major partner ([KINU](https://repo.kinu.or.kr/retrieve/11682)).

**Measured** (observer game on 9496ff678, before the Colombia, Tabriz, Java paper, Khyber and US zone fixes; before = next-patch
241881500 with the same settings, one game each):

| | 1 Feb before | after | 1 Apr before | after | 1 Jul before | after |
|---|---|---|---|---|---|---|
| States where most buildings lack goods | 36 | 11 | 47 | 13 | 39 | 10 |
| States over their infrastructure | 118 | 43 | 107 | 46 | 103 | 46 |
| Countries spending over 5% above income | 24 | 10 | 58 | 43 | 71 | 62 |
| Countries short of bureaucracy | 4 | 0 | 5 | 3 | 9 | 2 |

What is left on 1 February is the table above plus small or slight cases. By July the AI's own spending drives most
deficits. One fault the test showed: Britain took the British zone back into its market in January, so the US zone's
transit right from the zone gave no hub and it was short of ships, copper and iron by April. It now has a second row, from
Britain.

**Ceylon** (every run of 0.3.0, next-patch and this branch; short of most goods from spring 1946). It trades through Bombay
while India is in Britain's market. When India leaves (February to April), Ceylon becomes its own hub with 0 trade
capacity, although its port and trade centres are staffed, its infrastructure is 503 for a use of 114, nobody blockades it
and Britain has a shipping lane to it. The save counts how often a state's market access was calculated
(`counters={ market_access= }`): Ceylon stands at 33 right after the split and still at 33 on 1 July. Burma had the same
break in our run (0 capacity in May) and recovered in June, when its infrastructure rose past its use and the count jumped
from 36 to 51. Reading (inferred from the saves, not proved): the engine calculates access once at the split, before the
new lane exists, and again only when something changes. So `common/on_actions/cwp_shipping_routes_on_actions.txt` gives a
cut-off state with a port, no blockade and enough infrastructure a ten-day modifier that takes its infrastructure below its
use and back (at most every three months). It covers any port state this happens to, for example in decolonization.

**Vehicles for the Middle East's oil wells** (issue 863). Not seen in the test games of this branch: no rig in Saudi Arabia,
Kuwait, Iraq or Iran is short of inputs from February to July 1946 (in next-patch only Iraq's, 6 to 33%). The Gulf states
have started with Protectionism since 19 December, not Isolationism; Oman and Yemen leave Isolationism on this branch (Mercantilism, above). These are AI
games: a player who adds wells also needed trade centres to bring in 5 automobiles a level. Jack's decision of 23 December:
`long_distance_pipelines` is a 1940s technology and the exporters of 1946 start with it (tech.md, "Pipelines in the
1940s"). Sources, as wells or terminals fed by pipeline or first exports: Iraq [1934](https://en.wikipedia.org/wiki/Mosul-Haifa_oil_pipeline),
Iran [1912](https://en.wikipedia.org/wiki/Abadan_Refinery), Saudi Arabia [1939](https://saudipedia.com/en/oil-discovery-in-saudi-arabia),
Bahrain [1934](https://geoexpro.com/bahrain-80-years-and-still-producing/), Kuwait [1946](https://www.kpc.com.kw/OilHistory)
(first exports; that Bahrain's and Kuwait's crude reached the coast by pipeline is from general knowledge); Qatar only from
[1949](https://en.wikipedia.org/wiki/Dukhan_Field). A well level needs 7 steel and 3 engines instead of 5 automobiles, about
one trade a week either way, so only Iran (8 levels, trade always full) gets more trade centres: Khuzestan 3 to 5.

Also corrected after that test:

| Place | Was | Now |
|---|---|---|
| Oman | one trade centre, full (11 of 11) from February; a railway without rolling stock | three trade centres; no railway, it had none |
| Saudi Arabia | railways in Nejd and Hejaz; 1 and 2 trade centres there, always full, while iron, copper and coal ran short (a second Hejaz block in `16_special.txt` hid the intended 3) | no railway there ([the Dammam line was begun in September 1947](https://en.wikipedia.org/wiki/Dammam%E2%80%93Riyadh_railway); that the Hejaz line lay unused is from general knowledge); 4 and 5 trade centres. The Ha'il level stays and stands for the truck roads |
| Yemen | one trade centre, always full; port short of ships | four. Its railway level stays and stands for the roads |
| Andaman and Nicobar Islands (India's part of `STATE_PEGU`) | 1.08 million people, a railway, no port | 31,000 people ([33,768 in 1941, 30,971 in 1951](https://ecostat.andamannicobar.gov.in/stats/Economic%20survey%20ANI/CHAPTER%20-%202.pdf)), a port; the others live in Circars and Mysore, so India's total is unchanged |
| Miyako and Yaeyama (`xBB27F6` in `STATE_RYUKYU_ISLANDS`) | owned by China, with 787,000 Taiwanese | part of the US-run Ryukyus ([US Military Government from 1945](https://en.wikipedia.org/wiki/Government_of_the_Ryukyu_Islands)); the people live in Formosa, so China's total is unchanged |

**What a launch must check:** after the office cut, bureaucracy is positive in every country in the first year and the tax take is not lower than in the 9496ff678 run, first in GBR, CAN, THA, SOK, ARG, MEX, BOZ, TUR and CZH, and the AI does not rebuild the offices at once; the wells of NEJ, KUW, IRQ and PER run on pipelines with no steel or engine shortage, and the AI does not switch them back; the technology shows in the 1940s; transport prices in Nejd and Hejaz, where the railways were the only big source (transport is a local good); Saudi and Yemeni trade capacity above 100 and 30, with iron, copper and coal coming in; Ceylon after India leaves the British market: `cwp_shipping_routes_reorganized` appears, then trade capacity above 0 and no shortages within a month or two, and the modifier does not keep coming back; the Miyako province is US-run and China has no state there; Oman gets goods; (seen working: treaties FRA-ETH, GBR-AFH, GBR-TIB and their hubs, city railways) the US zone
keeps a hub after the British zone leaves or joins a market; Kabul and Lhasa get goods; Cauca (Colombia) staffs its railways and factories and Bogota its offices;
bureaucracy stays positive in ICL, BUL, ROM and YUG; the USSR-KUR and USSR-AZR treaties exist and give a hub; the French zone joins the French market with no error; input shortages in
the states above; budgets of the nine welfare states, POL, ROM, BUL, YUG, TUR; US tax income (more people are taxed now);
whether the AI raises Social Security again within the first year; Brunei in the Winds of Change entry.

## Western Allied relations at the 1946 start (`common/history/diplomacy/00_relations.txt`)

Rule (every country): every pair among the sovereign 1946 countries that fought the Axis in the West or were occupied Allied governments restored in 1944-45 starts at relations 40 or more: GBR, USA, FRA, CAN, AST, NZL, SAF, BEL, NET, LUX, NOR, DEN, GRE (78 pairs). The vanilla cordial threshold is `RELATIONS_THRESHOLD_CORDIAL = 20`, which is also the cutoff `cwp_cw_update_camps` uses (`relations:prev >= relations_threshold:cordial` against the US leader), so 40 leaves a margin of 20 for the first months' decay. Two reasons: the AI should not open diplomatic plays between wartime allies (an AAR saw Britain take Belgium's capital state in a 1947 play), and GBR/FRA must count as West from month one. Existing values at or above 40 are kept (GBR-USA 100, USA-NOR 60, USA-DEN 50 and so on); BEL, NET and LUX with USA, FRA, CAN, AST and NZL were 30 and are raised to 40; every other missing pair is set to 40. No pair in the list has a known 1946 tension, so none is exempt. Not in the rule: Soviet relations (US-USSR stays 0), ITA, POR, ICL and TUR (the earlier US pass), Poland and Yugoslavia (restored governments, but Soviet-aligned by 1946), and Brazil and Mexico (Allied but not Western-front or occupied governments). Each new pair is set once, in the first tag's block, as vanilla does; the old both-way pairs agree. Not run in the game. Pair list and values: `start-audit-2/relations.md` outside the repo.

## Territorial claims at the 1946 start (19 Dec 2026, branch local/claims)

Rule: **a claim a government actually asserted over territory another country held, at or soon after independence.** Claims are start data (`add_claim` in `common/history/states/00_states.txt`, inside the claimed state's block) when the claimant exists at 1946.1.1, and are added at creation when the claimant is created later. Why: the AI weights of the AI thread (slice 3, and the slice 4 regional irredentism motive) read claims, and the history review of the after-action reports found no Indo-Pakistani, Ogaden or Iran-Iraq wars because nothing licensed them. A claim only licenses; it forces nothing.

| Claim | Where | Source note |
|---|---|---|
| SML on `STATE_OROMIA` (Ogaden) | start data | Somali Youth League and the Greater Somalia programme, 1946-48; Britain administered the Ogaden until 1948. The Ogaden is not a separate state region here: the claim is on the whole Oromia state, which contains Ethiopia's capital region, so it is broader than the real claim. **Flag** (kept) |
| ROC and PRC on `STATE_EASTERN_HIMALAYAS` (NEFA) | start data | China never accepted the McMahon Line (Simla 1914); asserted in 1950s-62. The Bhutanese and Tibetan provinces in that state carry the claim too |
| ROC and PRC on `STATE_NGARI` (Aksai Chin) | start data | Aksai Chin is not a separate state region; by pixel position it lies in Ngari (held by TIB at start, 1946), not in `STATE_KASHMIR`. The claim is on the whole state: broader than the real claim. **Flag** |
| ROC and PRC on `STATE_LHASA` | start data | China claimed Tibet throughout 1913-50; added with Ngari so the claim is not on the western state alone |
| HND on `STATE_KASHMIR` | `cwp_india_partition_effect` (`common/scripted_effects/cwp_decolonization_effects.txt`) | Instrument of Accession, Oct 1947. HND owns the state when this runs, so the claim matters only after a holder change. **Unverified in game** that a claim on an owned state is kept |
| PAK on `STATE_KASHMIR` | already there (same effect) | existing |
| IRQ on `STATE_BASRA` | start data (23 Dec 2026) | Iraq claimed Kuwait under King Ghazi (1938), Nuri al-Said (1958) and Qasim (1961). Iraq already holds the rest of the state. Kuwait is a British protectorate at start, so the claim matters after its independence |
| AFH on `STATE_PASHTUNISTAN` | start data (23 Dec 2026) | Afghanistan rejected the Durand Line and voted against Pakistan's UN admission, 1947 |
| GUA on `STATE_GUATEMALA` | start data (23 Dec 2026) | The constitution of 1945 names Belize part of Guatemala. Britain holds the Belizean part of the state |

Not done: an Iraqi claim on `STATE_KHUZESTAN` (Arabistan: the Arab nationalist claim was not asserted officially in 1946, it fails the stated rule; dropped 19 Dec 2026); IND/HND on Aksai Chin (no separate state, India's claim came in the 1950s); a Somali claim on Kenya's northern frontier (`STATE_KENYA`), Djibouti and Ethiopia beyond the Ogaden; Kashmir states in the 14 other princely cases (this map has no separate princely states, so the rule leaves only Kashmir).

## Stray island provinces (30 Dec 2026)

A developer playing the USA got the territorial dispute over the South Atlantic Islands: the start gave the United States half of South Georgia (`xB5100C`), and Argentina claims the whole state. Every split state was checked against `provinces.png`, for pieces with only impassable provinces and for pieces of one or two provinces.

- Corrected: South Georgia is all British (its 4,542 people, mostly Americans, Micronesians and Filipinos, are gone, probably a leftover of an old Pacific split; the releasable North Mariana Islands no longer include the province). Aruba (`x1D9B6B`, was Venezuela) and Bonaire (`xECC061`, was Britain) are Dutch; no people or buildings moved. Christmas Island (`x5C2239`, was Australia) belongs to Singapore, which governed it until 1958; its 1,029 people went with it and its university is gone.
- Old saves: `cwp_save_repair_south_georgia` hands the American piece to Britain once, when neither country is at war or in a diplomatic play. It does nothing if Britain holds no part of the state by then. The other corrections need a new game.
- **Dominica, Nauru, Samoa and Tonga** (Jack, 30 Dec: "make those corrections", for the major update; new games only):
  - Dominica (`x70F001`) went from France to Britain, with its 47,624 people of the 1946 census added; the French block held Guadeloupe and Martinique only. Resource caps go by province share, so France keeps 2 of 4 tobacco levels and Britain gets the other 2; the French fishing wharf moved to Britain.
  - `STATE_NAURU` went from the United States to Australia. Its 9,083 people are now about 2,500: the Nauruans, other islanders and Chinese left after the occupation, and an estimate of the Australians. It has a port now.
  - `STATE_TONGA` was all American, with 3,125 people. Now Britain has `x208030` (Tonga; the Cook Islands, Niue and Tokelau were New Zealand's, but are the same province), New Zealand has Western Samoa (`xC00010`, `xD98CDA`), and the United States keeps American Samoa (`xA7F8A1`) with its buildings. 147,397 people in all. The British and New Zealand parts each have a port.
  - Tonga was a kingdom under British protection. It is British land here, like the Solomon Islands protectorate, not a country of its own.
  - Estimates, not counts: Tonga, the Cook Islands, Niue, Tokelau, American Samoa, and the Australians on Nauru.
- A claim always covers the whole state region, so Indonesia's claim on East Java also covers Singapore's Christmas and Cocos Islands once Singapore is independent.
- Right as they are, though they look odd: Chile on Easter Island, Britain in Tuvalu, Singapore on the Cocos Islands, Venezuela on Margarita.
- No script trigger tells an impassable province from a small one, and small claimed pieces such as Gibraltar are real disputes, so the dispute template has no rule against empty pieces.

## Names of the hubs

`localization/english/replace/map/cwp_map_names_l_english.yml` gives the cities, ports, farms, mines and forests of the map the names that were in use in 1946 (Kuibyshev, Stalinabad, Léopoldville, Ciudad Trujillo). Each name belongs to the place where the hub stands in the 1.15 map; many of our older names stood for hubs that the game has since moved (Los Angeles stood at Sacramento).

- The game renames hubs by the culture of the owner (`common/scripted_effects/00_dynamic_state_names_*.txt`: `HUB_NAME_STATE_X_city_russian` and the like). Those texts are in the same file, below the plain ones: change both.
- Nothing renames a hub during a campaign for any other reason, so Stalingrad stays Stalingrad. `set_hub_name` could do it from an event such as a de-Stalinization, with a second text per town. Beijing keeps its later name, Königsberg its German one (a German owner falls back to it).
- Independent India shows today's names (Mumbai, Chennai) from its first day, as in the base game.
