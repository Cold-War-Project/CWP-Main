# Companies

Companies for the Steam release, built on `econ/companies` from the approved plan ("Companies plan for the Steam release", Jack, 28 Nov 2026) and Jack's three changes of the same day. Vanilla reference: the 1.15.2 inventory kept outside the repo (231 types, 7 start companies, 7-slot ceiling).

## What ships

| Piece | Where | Count |
|---|---|---|
| Generic companies (one per supply chain, dynamic names) | `common/company_types/cwp_00_generic_companies.txt` | 25 |
| Real firms, by region | `common/company_types/cwp_{americas_oceania_africa,western_europe,central_east_europe_asia}_companies.txt` | 84 |
| Regional speciality prestige goods (generics) | `common/prestige_goods/cwp_regional_prestige_goods.txt` | 10 |
| Branded prestige goods (real firms) | `common/prestige_goods/cwp_brand_prestige_goods.txt` | 12 |
| Shared gates | `common/scripted_triggers/cwp_company_triggers.txt` | 5 triggers |
| HQ ownership PMs by company category | `common/production_methods/11_private_infrastructure.txt` | +3 PMs |
| Start companies | `tools/start_history/companies*.tsv` -> buildings history + `common/history/countries/zz_cwp_1946_start_companies.txt` | see below |

`common/company_types` and `common/prestige_goods` are both in `replace_paths`, so nothing of vanilla's loads there. Vanilla keys are reused where vanilla models the same firm (D6), with 1946 names in `localization/english/replace/companies/`.

## Rules (one rule set, no per-firm exceptions)

**Generic coverage.** One generic per supply chain, within the industry cap below. A supply chain here is a set of buildings that make the same kind of product from the same kind of input: grain (wheat, rye, maize); rice and millet; cattle; fisheries; coffee, tea and tobacco; sugar, bananas and cotton; forestry and paper; coal, iron and ferroalloy mining; non-ferrous metals (copper, lead, bauxite, sulfur); precious and strategic minerals (gold, uranium, rare earths, lithium); oil and gas (rigs, platforms, gas wells, oil refineries); plastics and biofuels; chemicals (chemical plants, explosives, synthetics); pharmaceuticals; steel and materials (steel, aluminium, cement); machinery and appliances (tools, consumer electronics); motor vehicles (cars, engines); aircraft; shipbuilding; electronics (components, semiconductors, computers); armaments (small arms, munitions, tanks); food and drink (food, beverages, vineyards); textiles and home goods (textiles, furniture, glass); finance; media and leisure. That is 25 generics over 61 buildings (ferroalloy and lithium mines added 11 Dec 2026); each privately ownable building that makes a tradeable good is in exactly one core. Jack consolidated 34 narrow generics to 20 on 29 Nov 2026 so they could reach full prosperity; since prosperity per level is 10 (the level term caps at 5 levels) that reason no longer holds, and the industry cap split five of them back. Local goods (power, telecom, services, railway, port, trade center) have no generic. Category: aristocrat-owned where the 1946 history owns the buildings through manor houses (grain, rice and millet, cattle, both plantation generics); capitalist otherwise (fishing wharves and vineyards are mostly owned through financial districts, so they sit in capitalist generics). Each generic has one prosperity bonus, and no two share one. Possible: an incorporated state with a building of the company's types at the founding threshold N(b) (labour density). The first build had 34 narrower generics; in the 1966 measure their median prosperity was 51 with 8% at 100.

**Industry cap and charter industries (Jack, 11 and 13 Dec 2026: "a max of like 3 plus a charter, 4 if the buildings are really similar"; "every company should have at least one, potentially two charter industries"; "oil rigs and oil platforms as one industry").** One rule for all company types, enforced by `python3 -m tools.start_history.company_check`. `extension_building_types` are the industry-charter options (vanilla `companies.md`: "used for company additional industry charters"; a company holds one industry charter at a time). Core (`building_types`): at most 3 industries, 4 only if every core building has the same family group in its group chain (`bg_mining`, `bg_plantations`, `bg_fossil_fuels`, `bg_electronics`, `bg_power`); `building_oil_rig` and `building_oil_platform` count as one industry (`building_natural_gas_well` counts on its own). Never similar: `bg_manufacturing`, `bg_heavy_industry`, `bg_light_industry`, `bg_agriculture`, `bg_extraction`, `bg_service`, `bg_urban_facilities`, infrastructure. Charter industries: every type has 1 or 2, never a core building; they are not counted in the core cap. Picks are up- or downstream of the core or what the firm actually expanded into in 1946-90. History: the 11 Dec pass counted extensions inside the cap and trimmed six (a misreading); the 13 Dec pass restored GM aircraft, Krupp tanks, Siemens motors, Mitsubishi coal and Fiat steel (Skoda gets nuclear plants and keeps tanks: Czechoslovak small arms were Ceska zbrojovka's), gave the 22 types without a charter one or two (79 types now have two, 30 one), and let the integrated oil majors hold extraction and refining in their core (Standard Oil, BP, Shell, CFP, AGIP and Pemex: refineries, rigs and platforms, gas wells; YPF refineries, rigs, gas; Azneft rigs, refineries, platforms). Rolls-Royce's core is now motor industry only (it built engines, not airframes). Note `building_consumer_electronics_manufactories` is `bg_heavy_industry`, not `bg_electronics`. Plans A/B and judge: the companies thread's charter_plan_* notes; calls left for Jack are listed there (dropped weak charters such as GE hydro, Canadian Pacific shipyards, Volvo aircraft; Skoda; YPF and Azneft gas; EDF).

**Which real firms.** Operating on 1 Jan 1946, led its country in a sector the mod models, maps onto at most 3 mod buildings (4 inside one family group; industry cap); 1946 names; no invented firms. Count per country by 1950 Maddison GDP rank (tiers A 1-2, B 3-9, C 10-25 sovereign at start, D the rest -> phase 2). Dominions (CAN, AST, SAF, HND) count as sovereign; military-occupation subjects do not. Denmark is 26th, so Burmeister & Wain moved to phase 2.

**Head office.** `preferred_headquarters` and the HQ gate use the head office on 1 Jan 1946, not the main works (Schneider: 42 rue d'Anjou, Paris; Rolls-Royce: Conduit Street, London; Peugeot stays at Sochaux, its Paris seat dates from the 1960s; LKAB's 1946 seat is unconfirmed and stays in Norrland). A firm whose head office moved before 1955 lists both states (Siemens: Berlin/Brandenburg, Munich/Bavaria).

**Gates** (`cwp_company_triggers.txt`):
- `cwp_company_hq_state` (rule D10, revised 28 Nov 2026): the country owns an incorporated part of the HQ state region, and no other **independent** country that holds part of that region has a primary culture with a homeland there that is not also one of ours. Examples: the USSR can found Azneft in Baku (Iran holds none of the region); it could found Anshan only if it keeps all of Manchuria and builds the steel, a legible deviation (at the 1946 start the gate does not pass for Shengjing); South Africa can found Anglo American although protectorate Swaziland holds part of the Transvaal; Switzerland cannot found Montecatini from its corner of Lombardy. (The first version, "homeland of a primary or accepted culture", blocked Azneft: Soviet Azerbaijanis are not a RUS primary culture and average under 20 acceptance.)
- `cwp_company_scale`: at least 5 levels of the main building (listed first) across the country.
- `cwp_company_not_under_occupation`: only Krupp, BASF, Bayer and the four zaibatsu (D5).
- `cwp_company_nationalizing_economy`: only the National Coal Board and EDF.
- Firms founded after 1946: the product's technology (Intel `monolithic_integrated_circuit`, Tokyo Tsushin Kogyo `transistors`). No dates, no tag checks.

**State firms** are `category = bureaucrat_owned` (privately owned bureaucrats PM, government dividends +0.25). Under command economy or cooperative ownership the law picks the government-run or cooperative HQ PM for every company; nothing is scripted.

**Prosperity.** Two entries per real firm: +10% throughput on its main building (+15% for a single-building firm, never above +25%), plus one role stat from this whitelist:

| Role | Modifier | Range |
|---|---|---|
| research, engineering | `country_weekly_innovation_mult` | 0.05-0.1 |
| steel | `state_construction_mult` | 0.05 |
| arms, armour | `country_military_goods_cost_mult` | -0.05 to -0.1 |
| flagship brands | `country_prestige_mult` | 0.05-0.1 |
| state firms | `country_bureaucracy_mult`, `country_authority_mult` | 0.05 |
| infrastructure | `state_infrastructure_mult` | 0.05 |
| extraction exporters | `country_leverage_generation_mult` | 0.05 |

Throughput modifier types for 19 mod buildings had no definition and 36 had no loc; both were added (`cwp_company_modifier_types.txt`, `cwp_company_modifiers_l_english.yml`).

**AI.** Real firms: `ai_weight = 3`, `ai_will_do` = the HQ gate, construction target = main building level 5 in the HQ state if it can hold it, else any state with the resource (`has_potential_resource`).

**Prestige goods** (Jack's change 2: they ship). Texture = the base good's own icon. Brands: at most one per real firm, only a product known abroad by name (Ford, Volkswagen, Fiat cars; Boeing airliners; Rolls-Royce engines; Krupp steel; Philips radios; Sony electronics; IBM machines; Bayer aspirin; Nestle foods; Shell fuel). Regional specialities for generics (Scotch whisky, Cognac, Bordeaux, Champagne, Ceylon and Assam tea, Brazilian and Colombian coffee, Havana cigars, Argentine beef), one rule: the producing country holds an incorporated state in an origin state region with at least 5 levels of the building that makes the base good. No JEs. The monopoly charter is untouched; its AI condition now works.

## Slots

Rank modifiers (`common/country_ranks/00_country_ranks.txt`): superpower +3 slots +1 free charter, great power +2 +1, major power +1. Techs unchanged (economic_science +1, vertical_organization +1, horizontal_organization +1, modern_multinational_structure +2); horizontal_organization's free charters +2 -> +1. law_technocracy +1. Corporate affairs institution: kept (Jack's change 1), see "Institution" below. A country that falls a rank keeps its firms; over the cap the engine shrinks every company bonus in proportion (to no less than a third).

## Institution (corporate affairs)

Jack's change 1: the institution keeps giving slots. Measured in game (phase-0 probe, 28 Nov 2026): `country_max_companies_add` in an institution's `modifier` is applied **per investment level** (slots read 1 tech + investment level + rank bonus), and a fractional total is **floored** (level 5 at 0.5 per level gave 2, level 3 gave 1). Now:

- `institution_corporate_affairs`: `country_max_companies_add = 0.5` and `country_free_charters_add = 0.5` per level.
- Each law that runs the institution (national champions, corporate deregulation, antitrust legislation) adds a flat `country_max_companies_add = 1`.
- Each of those laws also adds a flat +1 free charter on top of its own charters, so the institution's charters follow the same shape.
- Result: +1 slot and +1 charter at level 1, +2 at levels 2-3, +3 at levels 4-5 (charters were 1 per level, up to 5). No corporate regulation runs no institution and gives nothing.

The "start mismatch" in the plan was a misreading of the save: inactive law entries carry an `activation_date` without `active=yes`. In 1946 saves of CWP2 and start-situation runs, USA, FRA, JAP, ITA, CAN are on antitrust legislation and GBR, NET on national champions, investment 4, as their law packages set.

## Start companies

Rule (D3, Jack's change 1): a sovereign country starts with as many firms as its **day-1 rank** grants slots (superpower 3, great power 2, major power 1); military-occupation subjects start with none; the firms are its largest on 1 Jan 1946 that pass the scale rule; 5 levels each, moved from existing owners at a real plant site, never added. Tech and institution slots start free (the AI fills them with generics within weeks).

Day-1 ranks read in game: superpower USA; great powers RUS, GBR, FRA, HND; major powers ITA, BRZ, ROC, CAN, MEX, NET, JAP (occupied: none). Ranks come from prestige against the world average (superpower 20x, great power 5x, major 2.5x).

| Country | Firms (state of the 5 levels) |
|---|---|
| USA | General Motors (Michigan), Standard Oil NJ (New Jersey, Bayway), US Steel (Pennsylvania) |
| RUS | Magnitogorsk (Chelyabinsk), GAZ (Nizhny Novgorod) |
| GBR | Unilever (Home Counties), Anglo-Iranian (Wales, Llandarcy) |
| FRA | Renault (Ile-de-France), Saint-Gobain (Poitou 4, Normandy 1) |
| HND | Tata (Bihar, Jamshedpur; dropped on labour density), Bombay Dyeing (Bombay) |
| ITA, BRZ, ROC, CAN, MEX, NET | Fiat (Piedmont), Vale (Minas Gerais), Shenxin (Suzhou; carved by the CCW thread under its lock), Canadian Pacific (Quebec), Pemex (Veracruz: refinery and rigs, back 13 Dec under the oil rule), Royal Dutch Shell (Curacao) |

Tool: `python3 -m tools.start_history companies [--write]` reads `tools/start_history/companies.tsv` (levels per block) and `companies_start.tsv` (HQ, founding date) and writes the ownership entries plus `common/history/countries/zz_cwp_1946_start_companies.txt`. It is rerunnable and must run after any other slice that rewrites these blocks (`balance`, the steel recipe). A company may take a whole block, as vanilla's start companies do. **Company floor** (3 Dec 2026, one rule for every start company): before carving, a claimed block that a later slice shrank below its claim is topped up from the same country's other blocks of that building, largest spare first, so national totals and GDP stay the same. A donor keeps at least one level (and its own claim, if it is a claimed block); locked rows, including the grow-only `floor` mode, never give levels; the target never exceeds its state's map capacity. A start firm whose claims cannot be met within the country (or whose claims total less than 5 levels, vanilla's COMPANY_MINIMUM_LEVELS_PER_HQ, which every vanilla start company meets) is dropped and logged rather than started weak; its levels from an earlier write go back to their blocks' other owners. Industry is never invented. The run prints the claimed blocks lifted, the levels moved and the firms dropped. A suggested 'grant = block levels - 1' rule was not adopted: nothing in the engine needs a non-company level in a block (vanilla's start blocks are wholly company-owned), and it would leave firms below 5 levels. Explicit locks in `locks.tsv` are respected.

## 1946 industry moves

Applied by the start-situation thread as pinned generator rows (417ef04d8), national totals unchanged: JAP car plants Chugoku 6->2, Tokai 1->5 (Toyota, Aichi); FRA steel Franche-Comte 5->0, Burgundy 0->5 (Schneider, Le Creusot); SWE car plants Norrland 1->0, Gotaland 0->1 (Volvo). Switzerland needed none: Basel is West Switzerland's mine hub on this map.

## Labour density (4 Dec 2026)

The labour-density rule (economy thread, docs/agents/areas/labour-density.md) divides 1946 levels by a factor f per building (`tools/labour_density/factors.tsv`; refineries 5.18, steel, chemicals and aluminium 2.5, cars 0.55). Companies follow two facts measured in game (probes 4 Dec 2026):

- **5 raw levels.** `COMPANY_MINIMUM_LEVELS_PER_HQ` counts raw building levels, and the engine silently removes a start company below it (Standard Oil at 2 and Shell at 1 refinery level never existed; GM at 5 did). No error line is logged.
- **Employed levels are raw.** The prosperity term counts raw levels weighted by how full they are, not jobs, and no modifier scales it, so capital-heavy firms hold fewer levels and, at multiplier 4, a smaller level term (cured by multiplier 10, see below).

Rules:

- **Start floor:** every start firm claims at least 5 raw levels, and at least round(5 / f) raw levels of its main building (its first claim row in companies.tsv), about 5 output-equivalent levels. A shortfall goes on its first claim row; the company floor fills it from the same country or the firm is dropped. The labour-density tool applies its own 5-raw floor when it rescales (`company_floor` in `tools/labour_density/apply.py`, economy thread); the companies tool runs after it and adds the round(5 / f) part, which only binds where f < 1. On the labour-density start (0ee157037, steel recipe included): 0 blocks lifted, 0 levels moved, 2 firms dropped (Pemex: Mexico has 4 raw refinery levels; Tata: India has 3 raw steel levels), 15 start firms remain. 13 Dec (oil rule): Pemex claims Veracruz's 2 refinery and 3 rig levels (5 raw, main building the refinery), so it starts again; 16 start firms, Tata still dropped. The labour-density tool's own per-building floor still drops Pemex's refinery entry when it rescales (Mexico has 4 raw refinery levels); the companies tool runs after it (regen order apply, companies, balance) and restores the claim.
- **Founding thresholds:** every company type's scale gate, AI construction target and generic per-building level check use N(b) = max(5, round(5 / f(b))) raw levels: cars, shipyards, combustion plants and pharmaceuticals 9, motors 7, tanks and nuclear plants 10, computers 11, consumer electronics 12, plastics 6; buildings with f >= 1 or not in the factors file stay at 5. Not below 5, because founding needs 5 raw levels. `cwp_company_scale` takes `LEVELS`. The values are generated from `factors.tsv` by `python3 -m tools.start_history.company_thresholds` (rerun it when the factors change).
- **Prosperity per level 4 -> 10 (4 Dec 2026, coordinator while Jack travels; reversible, pending Jack's review):** `COMPANY_PROSPERITY_EMPLOYED_LEVELS_MULTIPLIER` 10 in `common/defines/cwp_defines.txt` (previous value 4; to revert, set it back to 4). At 10 the level term reaches its 50 cap at 5 fully employed raw levels, the minimum every company must hold, so every fully staffed firm gets the full term (a firm at 80% employment gets 40) whatever its labour density: a refinery firm at 5 raw (26 output-equivalent) went from 20 to 50, a car firm at 9 raw from 36 to 50. Prosperity is then decided by productivity (50 at the world average) and popularity. Expected side effect: most generics reach 100 and turn on their throughput bonuses, so GDP rises; measured in the shared runs to 1991, not a separate measure.
- **`COMPANY_MINIMUM_LEVELS_PER_HQ` stays 5** (analysis 4 Dec 2026): it is the engine's founding bar (levels in a single state), the keep-alive minimum and probably the regional HQ presence. Lowering it to 2-3 would add 7-16% more founding options at the 1946 start (546 -> 586 -> 635 generic country x type pairs) and bring back Pemex and Tata, but only together with lower script gates, and companies would stop meaning large enterprises. Fairness across labour density is the multiplier's job.

## Decisions taken in the build (not in the plan)

- Integrated oil firms (Standard Oil, Shell, AGIP, Pemex, YPF, AIOC, CFP) list oil_refineries first: the scale gate counts the main building, and most of these countries refine far more than they drill.
- Kirov Plant added under vanilla's `company_putilov_company` key (same firm); Burmeister & Wain dropped (tier D).
- Company descriptions are written as `<key>_desc` loc, but vanilla's company panel has no description field, so nothing shows them yet. A tooltip hook is a follow-up.

## Known gaps

- Volvo (1 Swedish car level), CSN and Votorantim (3 levels), Hindustan Aircraft and Bayer (0 in their country or zone) open only once their country builds the industry.

## Tested in game

- 29 Nov 2026 probe: the gate blocks SWI for Lombardy (Montecatini) and passes RUS for Azerbaijan and SAF for the Transvaal. `has_homeland = s:STATE_X` is always false in culture scope, so the trigger uses `s:STATE_X = { is_homeland = prev }` (recorded in the modding guide's pitfalls chapter). Before that fix, SWI founded Montecatini in both 1952 staging runs.
- Staging runs to 1952 (batches 20c4 and f5b7, built from 3d02f33b3): 219-221 companies in 103 countries, about a quarter of them real firms; USA 8, FRA 7, GBR 6, ITA 5-6, RUS 3-4, GER (West Germany) 5-7 including Krupp and Siemens; no error lines attributed to the branch. Ford and Philips are flagged as able to produce their brand goods; no regional speciality was flagged by 1952.

- Measure companies-20261129010046 (3 runs each to 1966, e16e93c07 vs start-situation 417ef04d8), medians:
  - 1956 acceptance met: 227-229 companies in 106 countries; USA 8, GBR 7, FRA 7, ITA 6, USSR 5 (Azneft formed); Japan 4 listed firms (Sumitomo, Mitsubishi, Toyota, Hitachi), West Germany 2 (Daimler-Benz, Siemens); great powers' companies are nearly all real firms.
  - GDP: world +6.5% in 1956 and +13% in 1966; USA +8% in 1956; USA share of world GDP 33% vs 34%; ratios to the USA within run spread (USSR 0.29 vs 0.28 in 1956). USA growth 1951-1966 1.53x base vs 1.67x companies (Maddison ~2x for 1950-1970), so companies move growth toward history, not past the benchmark ranges. No trim. Mechanism: a firm's prosperity throughput is a country modifier on every building of that type, plus the engine's company throughput bonuses.
  - Prices: grain lower (0.70 -> 0.58 in 1956), cement higher (0.92 -> 1.17), oil and steel slightly lower.
  - Prosperity in 1966: real firms median 96, 37% at 100, 78% at or above 75 (the deactivation threshold); generics median 51, 8% at 100. The plan's "half of companies older than 5 years at full prosperity" is not met overall; real firms come close on the activated-bonus measure, generics stay small (5-level firms).
  - Prestige goods producible in 1966 (across runs): Philips, Fiat, Shell, Boeing, Krupp, Ford, Rolls-Royce brands, and the beverage-crops generic (a regional speciality), so the regional rule's scope works.

- Measure companies-20261129184952 (20 generics, 3 runs to 1966 against the same three 417ef04d8 base runs): generics in 1966 median prosperity 56 / 60 / 58, at 100 14% / 10% / 17%, at or above 75 34% / 37% / 39%; real firms median 93-97, 34-39% at 100. Jack's generic targets (median >= 75, half of generics older than 5 years at 100) are **not met**. Cause: consolidating types does not make companies bigger. The AI still founds about one generic per type per country (about 200 generics per run in 1966, as with 34 types), each stays near its founding 5 levels, and the prosperity target is about productivity (50 at the world average, up to 100) plus 1 per employed level (up to 50). GDP as before: world +5% in 1956 and +14% in 1966 against the base, USA share of world GDP 34% vs 33% in 1956. Brand goods and the plantations generic's regional speciality are producible.

- **Prosperity per level (Jack, 30 Nov 2026, option a; superseded 4 Dec 2026 by multiplier 10, see Labour density):** `NEconomy COMPANY_PROSPERITY_EMPLOYED_LEVELS_MULTIPLIER` 1 -> 4 in `common/defines/cwp_defines.txt`, so a company with about 13 fully employed levels reaches the 50 cap of that term (`COMPANY_PROSPERITY_EMPLOYED_LEVELS_MAX`, kept at 50: at 4 per level the cap still binds above 12.5 levels). Engine-wide: real firms below 50 levels gain too. Only the target moves; the weekly approach (0.2 + 0.04 per employed level) is unchanged. A 5-level company gains 20 from this term, so it still needs above-average productivity to reach 100. To be measured on branch econ/companies-prosperity.

- **Head-office collisions (found 1 Dec 2026 in the 1966 runs):** from about 1953-61, about 2 runs in 3 logged hundreds of "Tried to create building of Type building_company_<type> in State '<x>', but such a building already exists" lines (Westphalia after the German zone merge, Lebanon, Ceylon, Panama). Confirmed by the post-fix runs (zero collision lines): the engine gives every company type its own head-office building type, named `building_` + the company key (so `building_company_cwp_basic_food`), made at runtime from `building_company_headquarter`; when a company is disbanded its building can stay behind, and the AI then keeps trying to found the same type there. Cure, one rule for every company type: `can_establish_in = { NOT = { any_scope_building = { is_building_type = building_<company key> } } }`. The 1952 staging runs end before the first collision, which is why it was missed.

- Measure companies-20261201165011 (release branch econ/companies-prosperity: prosperity per level 4 + head-office rule; 3 runs to 1966 against the three 20-generic runs): **zero** "such a building already exists" lines in all three runs and no company, charter or prestige-good error lines (107 / 124 / 135 error lines in total, against 390-505 in the colliding runs before the fix), which confirms the leftover-building cause. Generics in 1966: median 83 / 77 / 75, at 100 24% / 20% / 16%, at or above 75 58% / 53% / 51% (Jack: median target met, the half-at-100 miss accepted for now). Real firms: median 96 / 97 / 90. GDP in 1966 within the 20-generic spread (world 8.35 / 8.87 / 9.77 B vs 8.68-9.79 B). In 1956 the USA ran above the 20-generic spread in two runs (2,201 / 2,357M vs 1,865-1,962M) and inside it in the third (1,929M); read as noise between runs.

## Ownership methods (Jack, 11 Dec 2026: not switchable by hand)

One rule, vanilla's: for each ownership building exactly one ownership method is available under any combination of laws, and the others are hidden, so ownership follows the law and the player cannot pick it.

- **Company headquarters** (`pmg_ownership_building_company_headquarter`) already matched vanilla: the private methods are gated by company category (`capitalist_owned`, `aristocrat_owned` with and without Commercialized Agriculture, `bureaucrat_owned`) and disallowed under Command Economy and Cooperative Ownership, which unlock the government-run and worker-cooperative methods. All hidden when unavailable. Government-run and worker-cooperative are not hidden (greyed out, as in vanilla); the private methods are. No change. Caveat: the HQ PMG has no shopkeeper_owned or academic_owned method (vanilla's were dropped), so a mod company given one of those categories would have no HQ method outside command and cooperative economies; the mod uses only bureaucrat_owned, aristocrat_owned and the default capitalist_owned.
- **Financial districts** (`pmg_ownership_building_financial_district`): before, Privately Owned was always available and Publicly Traded unlocked with `economic_science` (which every 1946 country has), so the player could switch and the AI always took Publicly Traded (productivity 1.75 against 0.7). Now Corporate Affairs decides: Publicly Traded under National Champions, Corporate Deregulation or Antitrust Legislation; Privately Owned under No Corporate Regulation (and with no corporate-affairs law). The tech gate is gone (a law without the tech would have left no method). Changing the law switches the buildings. Under Command Economy districts are Government Run (bureaucrats and clerks own them), under Cooperative Ownership Worker Cooperative (shopkeepers and clerks), mirroring the HQ methods, with the same deposits output as Privately Owned; Corporate Affairs decides only when neither law is in force (J2 option, separate commit, pending Jack's answer). The countries under Command Economy on 1 Jan 1946 (USSR, Yugoslavia, Albania, Mongolia, East Germany, North Korea) own no financial-district levels; the coalition people's democracies (Poland, Romania, Bulgaria and others) start under Interventionism and National Champions, so their districts are Publicly Traded and their HQs privately owned until they adopt a command or cooperative law, when both switch together. The 1946 split below is unchanged.
- 1946 effect, counting only countries that own financial-district levels at the start (all start packages: 98 No Corporate Regulation, 41 with another corporate-affairs law): the 80 such countries whose start package sets No Corporate Regulation (Latin American, colonial, Middle Eastern and South Asian packages; largest Argentina, Mexico, Colombia, India, Brazil, Peru, Chile, China; about 5,560 building levels owned through financial districts) keep Privately Owned; the 40 others (about 22,470 levels; USA, UK, France, Japan, Italy) are Publicly Traded from day 1. Deposits supply is sized from these methods (deposits thread).
- Open for Jack: (a) J2, built as the recommended option above (drop that commit to revert to Corporate Affairs alone). (b) Whether National Champions (state-guided, bank- or family-held capital) should give Privately Owned instead; that would move the UK, the Netherlands, Czechoslovakia and other champions countries (about 6,590 levels) to Privately Owned.

## Not verified / follow-ups

- Whether a company type can exist in only one country at a time, and what happens to a company when its HQ state changes hands or its possible fails (in-game test).
