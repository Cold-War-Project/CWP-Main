# Companies

Companies for the Steam release, built on `econ/companies` from the approved plan ("Companies plan for the Steam release", Jack, 28 Nov 2026) and Jack's three changes of the same day. Vanilla reference: the 1.15.2 inventory kept outside the repo (231 types, 7 start companies, 7-slot ceiling).

## What ships

| Piece | Where | Count |
|---|---|---|
| Generic companies (vanilla's basic-company shape, dynamic names) | `common/company_types/cwp_00_generic_companies.txt` | 34 |
| Real firms, by region | `common/company_types/cwp_{americas_oceania_africa,western_europe,central_east_europe_asia}_companies.txt` | 84 |
| Regional speciality prestige goods (generics) | `common/prestige_goods/cwp_regional_prestige_goods.txt` | 10 |
| Branded prestige goods (real firms) | `common/prestige_goods/cwp_brand_prestige_goods.txt` | 12 |
| Shared gates | `common/scripted_triggers/cwp_company_triggers.txt` | 5 triggers |
| HQ ownership PMs by company category | `common/production_methods/11_private_infrastructure.txt` | +3 PMs |
| Start companies | `tools/start_history/companies*.tsv` -> buildings history + `common/history/countries/zz_cwp_1946_start_companies.txt` | see below |

`common/company_types` and `common/prestige_goods` are both in `replace_paths`, so nothing of vanilla's loads there. Vanilla keys are reused where vanilla models the same firm (D6), with 1946 names in `localization/english/replace/companies/`.

## Rules (one rule set, no per-firm exceptions)

**Generic coverage.** Every privately ownable building that makes a tradeable good is in exactly one generic's `building_types`. Local goods (power, telecom, services, railway, port, trade center) have no generic. Aristocrat-owned where the 1946 history owns the buildings through manor houses (farms, ranches, plantations); capitalist otherwise. Possible: an incorporated state with a level-5 building of the company's types (vanilla).

**Which real firms.** Operating on 1 Jan 1946, led its country in a sector the mod models, maps onto 1-3 mod buildings; 1946 names; no invented firms. Count per country by 1950 Maddison GDP rank (tiers A 1-2, B 3-9, C 10-25 sovereign at start, D the rest -> phase 2). Dominions (CAN, AST, SAF, HND) count as sovereign; military-occupation subjects do not. Denmark is 26th, so Burmeister & Wain moved to phase 2.

**Head office.** `preferred_headquarters` and the HQ gate use the head office on 1 Jan 1946, not the main works. A firm whose head office moved before 1955 lists both states (Siemens: Berlin/Brandenburg, Munich/Bavaria).

**Gates** (`cwp_company_triggers.txt`):
- `cwp_company_hq_state`: an incorporated state in the HQ state region that is a homeland of a primary culture, or whose pops average acceptance >= 60 (vanilla's "accepted" threshold; rule D10).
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

PENDING phase 0 probe.

## Start companies

PENDING phase 0 ranks.

## 1946 industry moves

PENDING.

## Decisions taken in the build (not in the plan)

- Gold mining and strategic minerals (uranium, rare earths) are generics of their own, so no generic has more than 3 buildings (34 generics, not 32).
- Integrated oil firms (Standard Oil, Shell, AGIP, Pemex, YPF, AIOC, CFP) list oil_refineries first: the scale gate counts the main building, and most of these countries refine far more than they drill.
- Kirov Plant added under vanilla's `company_putilov_company` key (same firm); Burmeister & Wain dropped (tier D).
- Company descriptions are written as `<key>_desc` loc, but vanilla's company panel has no description field, so nothing shows them yet. A tooltip hook is a follow-up.

## Not verified / follow-ups

- Whether a company type can exist in only one country at a time, and what happens to a company when its HQ state changes hands or its possible fails (in-game test).
- Prestige good `possible` scope: the regional rule enters `owner ?=`, which works from country or company scope.
