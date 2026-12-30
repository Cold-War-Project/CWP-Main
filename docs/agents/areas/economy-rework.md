# Economy Rework (CWP2)

Roadmap and rules for the phased Cold War Project economy rework on `CWP2`.

## Structure

- **Data source:** `tools/econ_rework/economy-spec.json` holds all goods, buildings, method groups, and production methods. Edit numbers here first, regenerate draft script with `tools/econ_rework/emit_script.py`, and run `tools/econ_rework/check_sync.py`.
- **Parts store:** `origin/full-economy-rebuild` is a read-only reference for scripts and generators. Do not merge it into `CWP2`.
- **Two releases:**
  - **Release 1 (Core Economy):** Phase 0 (tools & engine tests), Phase 1 (construction tiers & power), Phase 2 (mines & materials), Phase 3a (retail & deposit handoff), Phase 3b (towns, public services & core UI), Phase 4 (offices, digital & leisure), Phase 5 (farms, fertilizer & water + core UI), Phase 6 (industry ladders & two chip fabs), Phase 7 (R1 politics, AI, icons & loc), Phase 8 (R1 1946 history & calibration).
  - **Release 2 (Systems, Rural & Housing):** Phase 9 (economic planning, sector targeting, banking/press/SEZ), Phase 10 (research & companies), Phase 11 (rural life & informal sector), Phase 12 (housing, booms & busts), Phase 13 (R2 polish & final 2046 calibration).

## Key Design Decisions

- **Urban Center scale:** 1 level per 10,000 people (`x5` building-group urbanization, `2,000 X` per level), keeping world levels around ~54,000.
- **Retail & Deposit handoff (Phase 3a):** `building_retail` (`bg_retail` under `bg_urban_facilities`, `urbanization = 0`, `infrastructure_usage_per_level = 0`) takes over `pmg_retail` (`pm_open_air_markets`, `pm_enclosed_arcades`, `pm_enclosed_shopping_malls`, `pm_vertical_shopping_malls`) at the 5,000-job spec scale (producing `services` and `deposits`), with 1946 levels placed per state to match `funding_uc_1946.tsv` deposits and `building_service_sectors` trimmed proportionally. `bg_service` / `building_urban_center` is switched to `is_government_funded = yes` with a 5-clerk `pm_urban_center_administration` placeholder (`city_lights_color_index = 0`) while keeping current `20/30/35` metro infrastructure until Phase 3b rescales towns. Leftover `goods_output_deposits_add = 25` removed from `pm_financial_district_government_run` and `pm_financial_district_worker_cooperative`. `pm_online_retail`, `pm_automated_fulfillment`, and `pmg_retail_scale` wait for Phase 4 (`digital_services`).
- **Public services:** Healthcare, Education, and Public Security are local non-tradeable goods ordered by Urban Centers and supplied by Hospitals, Schools, and Police Stations. Order scaling uses state-level `average_sol` (clamped `0.75` to `2.0`).
- **Media / Entertainment:** Keeps the internal good key `media` (display name `Entertainment`) to avoid breaking existing event/history references.
- **Tourism:** Already `local = no, tradeable = yes` on `CWP2`.
- **Chip production:** Split into `building_semiconductor_fabs` (Semiconductor Works, 3,000 pts) and `building_advanced_semiconductor_fab` (Leading-Edge Fab, 5,500 pts).
- **Workflow:** Every phase branches from `origin/CWP2`, passes `check_mod.py`, `check_headcount.py`, `check_ladders.py`, `check_addon_rungs.py`, `check_doc_facts.py`, `check_spec.py`, and `check_sync.py`, plus an independent diff review and Forge `error.log` verification.
