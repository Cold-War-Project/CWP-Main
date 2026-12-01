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
