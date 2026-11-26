# Phase 8: Manufacturing (design note)

Spec §8 row 8: "B2B inputs by tier, SEZ decision"; acceptance: "First two tiers have no B2B input". FP 16.2 (industry needs services) and 16.5 (Special Economic Zones). FP 16.3 (mined inputs) was done in phase 1, 16.6 (Industrial and Mining Decline) in phase 4b; 16.4 adds no law group and its "optional small additions" are not built [default]; 16.7 changes nothing.

Written by the main session on 2026-11-26 from the spec and FP; not drafted by competing planners, since neither part is a new system of size L (one data pass over existing methods, one state button with a modifier). Every choice below beyond the FP is `[default]`.

## 1. Business-service inputs by tier (FP 16.2)

Generator: `tools/gen_manufacturing.py` (idempotent; `--dry --report` lists every method with its era and the amounts).

| Scope | Every production method in `common/production_methods/01_industry.txt` (302 methods: base, automation and secondary groups of the 28 industry buildings). The fertilizer plant (Module A) keeps the services `gen_agri.py` gives it |
|---|---|
| Tier | The highest `era` among the method's unlocking technologies. Era 1 to 3 (before 1960: the FP's "first two tiers", 1940s-50s, with era_1 the pre-1940 techs held at start) get nothing; methods without a technology get nothing |
| Amount | A share of the method's other goods-input value, priced at base cost, converted to units at the service's base price (professional services 90, digital services 80), rounded to 0.1, at least 0.1 |
| Shares | era_4 (1960s) 3%, era_5 (1970s) 5% (FP: 3-5%); era_6 8% + 1% digital, era_7 10% + 3% (FP 1980s-90s: 8-12%, 0-3%); era_8 10% + 4%, era_9 11% + 6%, era_10+ 12% + 8% (FP 2000s+: 8-12%, 3-8%) |
| Existing service inputs | Replaced by the computed amount (three methods had 5 professional services, set before the rebuild: `pm_vlsi_fabrication`, `pm_controlled_release_formulations`, `pm_targeted_biologic_delivery`) |
| Balance comments | Recomputed with `conv_inputs.rebalance` |

Result (2026-11-26): 302 methods; era_0 41, era_1 41, era_2 62, era_3 68, era_4 71, era_5 19 (technologies exist only up to era_5, so no digital services yet). 90 methods changed; 93.9 professional-services units per workforce unit summed over methods (15 before). Acceptance: first two tiers carry none (PASS). None of the 90 methods runs in the 1946 history, so the start's balance is unchanged; the demand comes as countries research 1960s technology. That is the intended pull towards a service economy (FP 16.2).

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
| AI | Yearly 20% chance under the export-led laws of FP 16.4 (Free Trade with Laissez-faire or Interventionism) with a free slot: its most populous eligible state. AI never ends a zone |
| Not built | "Foreign investment allowed in that state even without a treaty": 1.15 has foreign investment rights only as a country-level treaty article (`foreign_investment_rights`), with no state modifier or effect to open one state. The zone's profitability draws investors who already hold rights |

Engine names (guide reference, 1.15.2): `is_coastal` (state), `is_incorporated`, `law_stance` (interest group), `is_interest_group_type`, `every_interest_group`, `ordered_scope_state` with `order_by`, `save_temporary_scope_value_as`, `set_variable` with `days`, `state_tax_collection_mult`, `building_group_bg_manufacturing_throughput_add` (in vanilla decrees), `country_bureaucracy_cost_add`, `interest_group_approval_add`. Data functions in the GUI as in the phase 6 and 7c rows (`GetScriptedGui(...).IsShown/IsValid/Execute`, `AddLocalizationIf`, `GreaterThan_CFixedPoint`).

Untested in game: everything. Facts in text not checked against a source: the Shannon Free Zone (1959), Kaohsiung export processing zone (1966) and Shenzhen (1980) as examples (from FP 16.5; the text names them without years).
