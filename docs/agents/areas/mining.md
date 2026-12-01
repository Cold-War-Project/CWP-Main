# Mining (Module M) port

Area note for the mining rework taken from branch `full-economy-rebuild`, document
`docs/economy-rebuild/CWP Economy Rebuild - Full Proposal.md` there, **Part IV (chapters 19 to 24)**.
Only the mining module comes over; the rest of the economy rebuild does not.

## Decisions (user, 2026-12-01)

- Scope: everything the source branch built as its **phase 1** (commits `5bcf355db`..`d90ffe618`, launched clean
  and GUI-checked there), plus two Part IV pieces it built later:
  - `precious_metals` as a jewellery entry in `popneed_luxury_items` (FP 22.1);
  - the AI rule for the gold Output group: AI countries switch to Refined Metals for Market when
    `precious_metals` is 20% or more above base price (FP 22.3; never built on the source branch).
- Not ported: Mining Decline (FP 24.1 / 16.6; shares a pass with Industrial Decline), `digital_services` in
  automated mining (the good does not exist here), every later calibration step.
- The mine sections of the yearly resource discovery script (`cwp_resource_discovery_*`) are removed; deposit
  growth and Geological Surveys replace them. Oil and gas discovery stay.
- Mine output per level is re-sized on **this** branch's 1946 history (world supply about 1.05 x demand,
  FP 22.4), not copied from the source branch.

## What the port contains

| Part | Files |
|---|---|
| Goods `ferroalloys`, `nonferrous_metals`, `precious_metals`, `industrial_minerals`; old `iron`, `copper`, `lead`, `bauxite`, `sulfur` removed (`gold` stays as the money good) | `common/goods/00_goods.txt`, goods modifier types, `gui/cwp_goods_texticons.gui`, loc |
| Mines: ferro-alloy, non-ferrous, precious metals, industrial minerals, plus coal, rare earths, uranium; layout Extraction / Ore Processing / Environment and Safety / Exploration / Transportation (+ Output on precious metals, Precious Metals Recovery on non-ferrous) | `common/buildings/03_mines.txt`, `production_method_groups/03_mines.txt`, `production_methods/03_mines.txt`, `building_groups/00_building_groups.txt`, loc |
| History and state regions converted (caps summed per group, levels merged per owner) | `common/history/buildings/*`, `map_data/state_regions/*` |
| Inputs rewritten at equal value (FP 22.2), precious metals buyers, sulphur by-product | `production_methods/01_industry.txt` and others |
| Every other reference to the old keys converted | AI strategies, scripted triggers/effects, ships, treaty articles, city types, route graphics, state traits (`zz_vanilla_state_traits.txt`), terrain (`zz_vanilla_terrain.txt`), `events/law_events/law_events.txt` (same-name overwrite) |
| Mining Royalties law group | `common/laws/00_mining_policy.txt`, `law_groups/00_laws.txt`, ideologies, starting law packages |
| Deposit growth and the Geological Surveys journal entry | `cwp_mine_*` script values, effects, triggers, scripted GUIs, on_actions, messages, journal entry, `gui/journal_entry_widgets/cwp_mine_widgets.gui` |
| Panels that fit five or six method groups | same-name overwrites `gui/building_details_panel.gui` (`datamodel_wrap = 4`), `gui/building_browser_panel.gui`, `gui/production_methods.gui` (scrolling strip for more than four groups), new `gui/cwp_production_method_scroll_types.gui` |

The same-name overwrites of vanilla (`law_events.txt` and the three GUI files) are copies of vanilla 1.15.3 (the game Steam installed on 2026-12-01; this branch otherwise targets 1.15.2):
re-diff them after every game update.

## Plan

Tools: the source branch's generators at `d90ffe618` (`docs/economy-rebuild/tools/*.py`, gdp-calibration
`model.py` and `pdx.py`), first run from the scratchpad; since 2026-12-01 kept in `tools/mining/` (see
"Rerunning the generators"). Pristine commit: `b465e24ed` (CWP2 before the port).

1. **Net diff.** Apply `git diff 16f95f818 d90ffe618` with 3-way merge, excluding `docs/`, the modding guide,
   `common/history/buildings` and `map_data/state_regions`. Check: applies, `check_mod.py` clean on the touched files.
2. **History chain.** `chain.py --mod . --pristine b465e24ed` (step `mines`). Check: printed totals, no old
   mine key left in history or state regions, line endings kept.
3. **Sizing.** Model of the pristine history (`model.py`, done: `model_pristine.json`); `gen_mines.py --pristine
   b465e24ed --model model_pristine.json`, then recompare with step 1's `03_mines.txt` so the later conversions
   (equal-value inputs, review fixes) are kept. Check: printed supply/demand per group about 1.05.
4. **References added since the source branch split.** `conv_refs_report.py` on the tree; convert what it lists
   (`conv_refs.py` or by hand). Check: grep for `\b(iron|copper|lead|bauxite|sulfur)\b` goods and
   `building_(iron|copper|lead|bauxite|gold|sulfur)_mine` / `bg_*_mining` finds nothing outside comments.
5. **Deposit growth data.** Rerun `gen_mine_growth.py` (prospectivity reads the converted state regions).
6. **Extras.** Luxury need entry; AI gold rule as a yearly country pass.
7. **Checks.** `check_mod.py` on every touched file, `check_doc_facts.py`, `.claude/rules/economy.md` facts.
8. **Independent review** (AGENTS.md rule 6), fixes, then a game launch (Windows: the user runs it) with a clean
   error.log and screenshots of the building panel, the Buildings list and the survey journal entry.

## Record

| Step | Result |
|---|---|
| 1 Net diff | 85 files, applied without conflict (`cwp_ai_effects.txt` merged 3-way) |
| 2 History chain | Caps: ferro-alloy 8,439; non-ferrous 7,717; precious metals 627; industrial minerals 3,726. 1946 levels: ferro-alloy 791 (102 entries), non-ferrous 904 (183 entries merged to 165), precious metals 174, industrial minerals 504; coal 1,672 and uranium 6 unchanged. No old key left. Where two old mines of one group stood in a state, the merged entry keeps the first entry's methods |
| 3 Sizing | Tier-1 output per level: ferro-alloys 31.10 (source branch 22.8), non-ferrous 13.11 (12.3), industrial minerals 20.88 (17.3), gold 14.94 (15). The ferro-alloy rise is real: 1946 demand for former iron is higher on this history. Only output numbers and their balance comments changed |
| 4 References | Removed-key report: nothing live in the mod (the hits are the `script_only` stubs in `unwanted_modifier_types.txt` and the wagon graphics names `iron`/`sulfur` in `cwp_railroad_vehicles.txt`); vanilla loc only (dead text) |
| 5 Deposit growth | Prospectivity 668 state regions, 2,717 entries |
| 6 Extras | `popneed_luxury_items` entry (weight 1, max share 0.15); `cwp_mine_ai_gold_output` in `common/scripted_effects/cwp_mine_ai_effects.txt`, yearly per state from `common/on_actions/cwp_mine_ai_on_actions.txt`: AI owners switch to market at `market_goods_pricier >= 0.2`, back to bullion at `<= 0` |
| 7 Checks | `check_mod.py` on 119 touched files: 0 findings. `check_doc_facts.py`: current. `economy.md` goods list and `gui-gfx.md` `gui/` line corrected |
| 8 Review | Independent review (2026-12-01): no live reference to a removed key; history levels per state and group equal to the pristine commit; every PM, PMG, technology, law and texture resolves; no PM combination gives negative employment. Fixed from it: the three GUI overwrites rebuilt from **1.15.3** (Steam updated the Windows game on 2026-12-01; the 1.15.2 copies dropped 1.15.3's construction-amount right-click menu, bulk actions and always-privatized marker), `law_events.txt` header to 1.15.3 (content already matched); AI weights so a state-led economy leaves Mining Concessions (concessions block command economy: Royalty Regime +200 under interventionism or cooperative ownership, State Mining Company +500 under council republic or single-party state); duplicate `building_nonferrous_mine` line removed from six mine city types; stale `iron` examples in `economy.md` and `chinese-civil-war.md`. Left as is: `precious_metals` keeps `category = industrial` although pops now buy it as jewellery |
| 9 First launch (user, 2026-12-01, Windows 1.15.3) | error.log: no line from the mining work (the `dynamite` lines come from vanilla mountain state traits the port does not touch). Confirmed: the building panel wraps six groups into 4 + 2; the Buildings list strips; the survey journal entry lists states, the buttons charge the treasury; bullion mode outputs gold only |
| 10 Survey feedback | (a) **Bug:** at game start the list held only full deposits. The journal entry activates and builds its list before `on_game_started` sets prospectivity, and the weekly refresh skipped AI countries (an observed country is AI); the list filled in only when a survey started. Fixed: `on_game_started` refreshes every country's list after prospectivity, and AI countries refresh monthly. (b) Button tooltips rewritten in vanilla style (header, dividers, indented breakdown): for a worked deposit, the survey's chance of a find with each factor, the likely find (levels, with the 0.5-1.5 range) and the yearly chance without a survey; for a new mineral, the chance from base, the region's prospectivity and technology, and the 3-10 level find. (c) A paragraph above the list explains the rules (user chose tooltips plus one paragraph over a per-mineral table). New preview values in `cwp_mine_values.txt` mirror the survey's end-of-year roll (checked against `cwp_mine_survey_*` and `cwp_mine_find_*` by an independent review). Review fixes: the textbox used `maxwidth` (vanilla's property is `max_width`); the paragraph now gives the yearly find (5-15% of the deposit by exploration method) apart from a survey's (about 20%) and is generated from the same parameters as the script; prospectivity is shown as "2 at the start" (every generated region gets 2, never 3); displayed chances are capped at 100%; the list also refreshes when an AI starts a survey. **Deviation from the JE rules (je-gui-purposes):** the rules paragraph sits in the journal entry body, behind its own collapsible header that starts collapsed, so the entry stays short |
| 11 Survey journal entry, second round (user, 2026-12-01) | Launch: list complete from day one, tooltips render, error.log clean of mining lines. User's choices: (a) "How discoveries work" becomes a factor table built from GUI rows (formula line; Technology, Price, Exploration, Maturity with range and what moves them, our own technology factor live; "Size of a find"; "A mineral new to the state"), every number generated from the parameters; (b) the state list split into "Extend a worked deposit" (open by default) and "Look for a new deposit" (collapsed), each with its count and hidden when empty, through per-section scripted GUIs `cwp_mine_survey_extend_<g>_sgui` / `_new_<g>_sgui`; (c) "Surveys under way" with mineral and months left (`cwp_mine_survey_months_left_<g>`, counted down monthly); (d) chances coloured green from 25%, red under 5%; (e) the deposit size line in the worked-deposit tooltip. Fixed: cost shown as whole K/M (`|*0`, as the mod's JE cost lines), the find range only when it is a range. Independent review fixes: range column widened (the new-mineral chance row keeps only `3%` there), the list refreshes when a survey ends (no empty "under way" row, a find moves the state to "Extend" at once), "1 month left" singular, timing and new-deposit size generated from the parameters (the price bands, exploration method factors and starting prospectivity are still written by hand in the generator, marked there), rules text: "no more surveys for this mineral in the region" at prospectivity 0, the survey bonus also applies to the yearly search while it runs, a survey can start within 10% of a full deposit |

### Untested in game on this branch

Everything the source branch confirmed (launch clean, building panel wrap, Buildings list strips, survey journal
entry, the Output switch both ways) holds for its own tree; the first launch on this branch (row 9) confirmed the same.
Specific risks:
- `activate_production_method` in state scope from a pulse (the AI gold rule): only vanilla history uses it.
  The engine's own AI may also switch the Output method back on profitability between yearly runs.
- The luxury-need entry changes demand on every high-wealth pop; precious metals had no pop buyer before.
- Mine output sizes rest on a static 1946 model, not an observer run.
- The survey journal entry of row 11 (factor table, three sections, coloured chances): needs a screenshot.

### Rerunning the generators

The generators live in `tools/mining/` (like `tools/start_history`: in git, out of Workshop packages). The mine
files now differ from what the source branch's copies would generate (paths, the survey tooltips), so edit
these copies, not the source branch's: `gen_mines.py`, `gen_mine_growth.py`, `gen_browser_panel.py`,
`conv_state_traits.py`, `chain.py` with `conv_mines.py`, `conv_refs_report.py`, and `model.py` with `pdx.py`.
The one-off conversions (`conv_inputs.py`, `set_inputs.py`, `conv_refs.py`, `add_mining_policy.py`) stay on the
source branch (`git show d90ffe618:docs/economy-rebuild/tools/<name>.py`). From the mod root
(pristine `b465e24ed`):

```
MODEL_OUT=<scratch>/model_pristine.json python tools/mining/model.py .   # 1946 model of the pristine history
python tools/mining/chain.py --mod . --pristine b465e24ed                 # history and state regions
python tools/mining/gen_mines.py --mod . --pristine b465e24ed --model <scratch>/model_pristine.json
python tools/mining/gen_mine_growth.py --mod . --game <vanilla game folder>
python tools/mining/gen_browser_panel.py --mod . --game <vanilla game folder>   # GUI overwrites, after a game update
python tools/mining/conv_refs_report.py --mod . --game <vanilla game folder> --set mining_goods --set mine_buildings --set mine_pms
```

`model.py` reads `common/history/buildings` of the folder it is given: for the pristine model run it on a
checkout of `b465e24ed` (or set `HISTORY_DIR`). `gen_mine_growth.py` writes LF files; git normalises them.

`tools/start_history` (the 1946 history transformer, `start-situation.md`) still names the old mines and goods
in its slice inputs (`specs/*.tsv`, `overrides*.tsv`, `s13.tsv`, `geo.tsv`, `africa.py`, `east_europe.py`;
about 300 uses). `check` passes on the converted history (no lock names a mine). Re-running a slice that writes
mine rows needs those inputs mapped first: iron -> `building_ferroalloy_mine`, copper/lead/bauxite ->
`building_nonferrous_mine`, gold -> `building_precious_metals_mine`, sulfur -> `building_industrial_minerals_mine`.

`chain.py` rebuilds `common/history/buildings` and `map_data/state_regions` from the pristine commit: rerun it
only on a tree whose history has no hand edits after the port, or convert new mine entries by hand.

## Plan: extraction ladder, 1946-2040s (user 2026-12-01; planned, not started)

**Why.** The extraction ladder has five tiers. Automated Mining (x12 output) unlocks with `programmable_industrial_robots`
(era_4, 1960s), about forty years before autonomous haulage went into service (around 2008). Nothing represents
1970-2040. No tier burns diesel (`refined_fuel`). `deep_subterranean_mining` (era_4) unlocks no group-mine method.
Coal, rare earths and uranium still use the old mod's five methods.

**Decisions (user).** A nine-tier ladder shared by all seven mines; three new mining technologies gate the
post-1980 tiers (the tree ends at era_5).

### The ladder

| # | Key `pm_<suffix>_<g>` | Name | Unlock | Output index | Jobs (laborers / machinists / engineers, share of the mine's jobs J) | Inputs per level |
|---|---|---|---|---|---|---|
| 1 | `artisanal_mining` | Artisanal Mining | none | 1 | 1 / 0 / 0 | tools 5 |
| 2 | `mechanized_mining` | Mechanised Underground Mining | `industrial_shaft_mining` (era_1) | 2 | .80 / .20 / 0 | tools 5, explosives 5 |
| 3 | `open_pit_mining` | Truck-and-Shovel Open-Pit Mining | `bucket_wheel_excavators` (era_2) | 3 | .60 / .33 / .07 | + engines 5, refined_fuel 5 |
| 4 | `block_caving` | Mass Mining: Block Caving and Longwall | `tunnel_boring` (era_3) | 4 | .47 / .43 / .10 | + electricity 5, refined_fuel 3 |
| 5 | `trackless_mining` (new) | Trackless Mechanised Mining | `deep_subterranean_mining` (era_4) | 5.2 | .40 / .48 / .12 | explosives 8, engines 8, refined_fuel 8, electricity 5 |
| 6 | `computerized_mine_planning` (new) | Computerised Mine Planning and Dispatch | `high_performance_personal_computers` (era_5) | 6.5 | .31 / .48 / .16 (0.95 J) | + computers 2, electricity 8 |
| 7 | `tele_remote_mining` (new) | Tele-Remote Operation | `cwp_tele_remote_mining` (new, era_7) | 8 | .21 / .43 / .21 (0.85 J) | + telecommunications 3, computers 4, electricity 10 |
| 8 | `automated_mining` (kept key) | Autonomous Haulage and Drilling | `cwp_autonomous_haulage` (new, era_8) | 10 | .13 / .43 / .17 (0.73 J) | engines 10, electricity 12, refined_fuel 8, computers 6, telecommunications 4 |
| 9 | `battery_electric_mining` (new) | Battery-Electric Autonomous Mining | `cwp_battery_electric_mining` (new, era_9) | 12 | .10 / .38 / .17 (0.65 J) | electricity 25, no refined_fuel; computers 6, telecommunications 4 |

- **Tiers 1-3 keep their keys and output index**, so the four group mines' 1946 history and sizing are unchanged.
  Tier 4 moves from x5.3 to x4 and the top stays x12. Laborers never go below `MIN_LABORERS` (700).
- **Inputs and jobs above are first figures.** The generator's balance comments show weekly productivity per tier;
  each tier should be more productive per worker than the one below, with the gain shrinking as input costs grow.
  Check this before writing and adjust the inputs, not the output index.
- **Mine-specific names are not used:** "Longwall" in tier 4 covers coal. Rare earths and uranium share the ladder as is.
- **Dates are from general knowledge, not checked against sources:** truck dispatch late 1970s, tele-remote loaders
  1990s, autonomous haulage about 2008, battery-electric fleets 2010s-20s.

### New technologies (`common/technology/technologies/10_production.txt`, production category)

| Key | Era | Prerequisites | Text (draft) |
|---|---|---|---|
| `cwp_tele_remote_mining` | era_7 | `deep_subterranean_mining`, `high_performance_personal_computers` | Operators drive loaders and drills from a control room on the surface, over the mine's communication network |
| `cwp_autonomous_haulage` | era_8 | `cwp_tele_remote_mining`, `autonomous_industrial_robots` | Driverless haul trucks and drill rigs, guided by satellite positioning and supervised from remote operations centres |
| `cwp_battery_electric_mining` | era_9 | `cwp_autonomous_haulage` | Battery-electric loaders and trucks replace diesel underground and in the pits, cutting ventilation and fuel costs |

- Fields as `autonomous_industrial_robots`: `texture` = `invention_placeholder.dds` unless a suitable unused
  invention icon exists in `gfx/interface/icons/invention_icons/`, empty `modifier`, `ai_weight = { value = 1 }`.
- Loc `<key>` and `<key>_desc` go in `localization/english/cwp/technology/cwp_technologies_l_english.yml` (shared loc:
  one writer). Not in any starting-tech tier (they are all after 1946).
- They are the only technologies in eras 7-9 until the tree is built out. Note this in `docs/agents/areas/tech.md`
  so the tech thread can re-home them. Prerequisites stay inside the existing tree, so nothing is orphaned.
- **Open choice for the build:** add the three to `cwp_mine_tech_factor` (deposit-growth technology factor)? The
  default is no: the factor stays at five technologies.

### Code changes (`tools/mining/`)

1. **`gen_mines.py`**
   - `TIERS` becomes the nine rows above (texture per tier from `production_method_icons/`, picked when building).
   - `OLD_EXTRACTION` maps the old ladder: `manual_resource_extraction` -> `artisanal_mining`,
     `mechanized_extraction` -> `mechanized_mining`, `bucket_wheel_excavators` -> `open_pit_mining`,
     `borehole_tunneling` -> `block_caving`, `deep_vein_mining` -> `trackless_mining`. It was `automated_mining`, which
     was the anachronism.
   - The `KEPT` groups (coal, rare earths, uranium) get the generated ladder and ore processing exactly like `NEW`,
     instead of copying their old extraction methods verbatim. Their tier-1 base B is sized to keep today's supply,
     like gold: B = today's output of the good from the pristine model / output units of their 1946 rows.
     Jobs J: coal 3,000, rare earths 3,000, uranium 3,000 (today's tier-1 jobs).
   - Their old PM keys and loc lines disappear; `pmg_base_<g>_mine` is generated.
2. **`conv_mines.py`** already remaps extraction through `OLD_EXTRACTION`; check it covers the kept mines.
   - History today names `pm_manual_resource_extraction_coal` (67), `pm_mechanized_extraction_coal` (53),
     `pm_bucket_wheel_excavators_coal` (19) and four uranium rows.
3. **Rerun from the pristine commit:**
   - `model.py` on `b465e24ed`;
   - `gen_mines.py --pristine b465e24ed`;
   - `chain.py --pristine b465e24ed`;
   - `gen_mine_growth.py`.
   - Expect the group mines' B to stay as recorded (31.10 / 13.11 / 20.88 / 14.94) and the coal, rare earth and
     uranium supply to equal today's.
4. **Leftover sweep:** grep `common/`, `events/`, `localization/` and `gfx/` for the removed coal, rare earth and
   uranium PM keys (`pm_manual_resource_extraction_`, `pm_mechanized_extraction_`, `pm_bucket_wheel_excavators_`,
   `pm_borehole_tunneling_`, `pm_deep_vein_mining_`), for example AI strategies and city types.
   `programmable_industrial_robots` stays a technology; only its pointer from the mines goes.
5. **Docs:** this note's Record; `.claude/rules/technology.md` says technologies exist only in era_1 to era_5. That
   becomes "...except three mining technologies in era_7 to era_9". Run `check_doc_facts.py`.

### Checks

- `check_mod.py` on every touched file; every new PM in a PMG; every unlocking technology exists.
- No pop type goes negative for any PM combination: the reviewer's check from round 1, rerun over the nine tiers
  with the transport and ore-processing methods.
- Balance comments: per-worker productivity rises tier over tier.
- Independent review (AGENTS.md rule 6); then a launch:
  - `error.log` clean;
  - the extraction group shows nine methods in the building panel (the wrap still 4 + 2 groups);
  - a tech panel screenshot of eras 7-9;
  - a 1946 coal mine on its remapped methods.

### Risks

- **The engine may not handle a technology alone in an empty era.** Era columns 6-9 have no other techs, and
  era_6 would be empty between them. A layout or research-path problem would show in the tech panel; the fallback
  is to put the three in era_6 to era_8, or in era_5.
- **AI building choices change:** more expensive late tiers, and a diesel input that competes with transport.
  It needs an observer run.
- **Coal supply depends on the 1946 coal rows' remap.** The sizing keeps the total, but individual states' output
  shifts where their old method's output differed from the new index x B.
