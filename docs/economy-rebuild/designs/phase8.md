# Phase 8: Manufacturing (design note)

Spec §8 row 8: "B2B inputs by tier, SEZ decision"; acceptance: "First two tiers have no B2B input". FP 16.2 (industry needs services) and 16.5 (Special Economic Zones). FP 16.3 (mined inputs) was done in phase 1, 16.6 (Industrial and Mining Decline) in phase 4b; 16.4 adds no law group and its "optional small additions" are not built [default]; 16.7 changes nothing.

Written by the main session on 2026-11-26 from the spec and FP; not drafted by competing planners, since neither part is a new system of size L (one data pass over existing methods, one state button with a modifier). Every choice below beyond the FP is `[default]`.

## 1. Business-service inputs by tier (FP 16.2)

Generator: `tools/gen_manufacturing.py` (idempotent; `--dry --report` lists every method with its era and the amounts).

| Scope | Every production method in `common/production_methods/01_industry.txt` (302 methods: base, automation and secondary groups of the 28 industry buildings). The fertilizer plant (Module A) keeps the services `gen_agri.py` gives it |
|---|---|
| Tier | The highest tier among the method's unlocking technologies. A technology's tier is its `era`, raised to the decade it belongs to where the tree files a later technology in era_4 or era_5 (the tree beyond 1980 is unbuilt: lithium-ion batteries, stealth aircraft, smartphone-era computers sit there). The table `DECADE` in the generator gives those decades from general knowledge, unchecked; it never touches an era of 3 or less. Era 1 to 3 (before 1960: the FP's "first two tiers", 1940s-50s, with era_1 the pre-1940 techs held at start) get nothing; methods without a technology get nothing. Redo `DECADE` when the post-1980 tree is built |
| Amount | A share of the method's other goods-input value, priced at base cost, converted to units at the service's base price (professional services 82 since phase 12 G1, 90 before; digital services 80), rounded to 0.1, at least 0.1 |
| Shares | era_4 (1960s) 3%, era_5 (1970s) 5% (FP: 3-5%); era_6 8% + 1% digital, era_7 10% + 3% (FP 1980s-90s: 8-12%, 0-3%); era_8 10% + 4%, era_9 11% + 6%, era_10+ 12% + 8% (FP 2000s+: 8-12%, 3-8%) |
| Existing service inputs | Replaced by the computed amount (three methods had 5 professional services, set before the rebuild: `pm_vlsi_fabrication`, `pm_controlled_release_formulations`, `pm_targeted_biologic_delivery`) |
| Balance comments | Recomputed with `conv_inputs.rebalance`; the automation methods' 'weekly productivity per worker removed' figure has no single formula behind it, so it is kept and marked '(before services)' |
| Per method, not per building | The share is of each method's own inputs. A building on a 1950s base method with a 1960s automation method pays services on the automation method's inputs only (a reading of FP 16.2's 'share of input value'). Military manufacturing (jets, tanks, munitions) and biofuel methods are included |

Result (2026-11-26, after the review's decade fix): 302 methods; by tier era_0 41, era_1 41, era_2 62, era_3 68, era_4 7, era_5 32, era_6 21, era_7 14, era_8 16. 90 methods carry services: 207.2 professional-services and 51.2 digital-services units per workforce unit summed over methods (15 professional before phase 8). Examples: smartphones 8.9 professional + 4 digital; stealth jets 2.7 + 0.4; the steelworks' Computerized Furnace Management 1.1. Acceptance: first two tiers carry none (PASS). None of the 90 methods runs in the 1946 history, so the start's balance is unchanged; the demand comes as countries research 1960s technology. That is the intended pull towards a service economy (FP 16.2).

## 2. Special Economic Zones (FP 16.5)

Generator: `tools/gen_econ_sez.py`; state-panel row in `tools/gen_state_overview.py`.

| Item | Built |
|---|---|
| Form | A state-panel row "Economic Zone" with two buttons, Designate and End (scripted GUIs). The FP says "decision", but decisions act on the country and cannot pick a state |
| Eligible | Our incorporated, coastal states (export zones, as at Shannon, Kaohsiung, Shenzhen); not under Isolationism; not within 5 years of a zone there ending |
| Number | 1, and 1 more for every 15 incorporated states, at most 5 ("scaled by country size") |
| In the state | +10% manufacturing throughput (`building_group_bg_manufacturing_throughput_add`), -25% tax collection (`state_tax_collection_mult`) |
| Cost | 150 bureaucracy a zone (`country_bureaucracy_cost_add`, the same usage line as the rural campaigns) |
| Opposition | Trade Unions, and every interest group whose stance favors Protectionism (`law_stance > neutral`), lose 1 approval a zone, at most 3 |
| Refresh | On every change and yearly per country (states that changed owner) |
| AI | Yearly, with a free slot and not under Isolationism: 5% (20% under Free Trade) to designate its most populous eligible state. Not tied to the export-led law combination of FP 16.4: only six 1946 entrepots (Cyprus, Djibouti, Hong Kong, Macau, Malta, Singapore) start under Free Trade, and the real zones came under Protectionism (Ireland, Taiwan) or a planned economy (China) (review). The AI never ends a zone itself |
| Lapse | Each year a zone lapses (no waiting time) if its state is no longer incorporated or its owner is under Isolationism, which covers a zone state that changed owner; if a country holds more zones than its slots, the smallest lapse first. Upkeep and opposition follow on the same pass, so an owner change is settled within a year |
| Not built | "Foreign investment allowed in that state even without a treaty": 1.15 has foreign investment rights only as a country-level treaty article (`foreign_investment_rights`), with no state modifier or effect to open one state. The zone's profitability draws investors who already hold rights |

Engine names (guide reference, 1.15.2): `is_coastal` (state), `is_incorporated`, `law_stance` (interest group), `is_interest_group_type`, `every_interest_group`, `ordered_scope_state` with `order_by`, `save_temporary_scope_value_as`, `set_variable` with `days`, `state_tax_collection_mult`, `building_group_bg_manufacturing_throughput_add` (in vanilla decrees), `country_bureaucracy_cost_add`, `interest_group_approval_add`. Data functions in the GUI as in the phase 6 and 7c rows (`GetScriptedGui(...).IsShown/IsValid/Execute`, `AddLocalizationIf`, `GreaterThan_CFixedPoint`).

Untested in game: everything. Facts in text not checked against a source: the Shannon Free Zone (1959), Kaohsiung export processing zone (1966) and Shenzhen (1980) as examples (from FP 16.5; the text names them without years).
