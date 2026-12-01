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

The same-name overwrites of vanilla (`law_events.txt` and the three GUI files) are copies of vanilla 1.15.2:
re-diff them after every game update.

## Plan

Tools: the source branch's generators at `d90ffe618` (`docs/economy-rebuild/tools/*.py`, gdp-calibration
`model.py` and `pdx.py`), run from the scratchpad (CLAUDE.md rule 8), not stored in the mod. Pristine
commit: `b465e24ed` (CWP2 before the port).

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

(filled in as the port runs)
