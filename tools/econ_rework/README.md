# CWP Economy Rework: Design Data & Tools

Single source of truth for the Cold War Project economy rework (Victoria 3 1.15.3, based on `origin/CWP2`).

## Files

| File | Purpose |
|---|---|
| `economy-spec.json` | Source data for all 66 goods, 98 buildings, 247 production method groups, and 1,006 production methods |
| `production-methods.csv` | Flat table export of all 1,006 methods for reading and sorting |
| `emit_script.py` | Generates draft Victoria 3 script (`production_methods.txt`, `production_method_groups.txt`, `buildings.txt`) from `economy-spec.json` |
| `check_spec.py` | Validates goods, groups, headcounts, ladder monotonicity, and icon paths |
| `check_sync.py` | Verifies that landed phases in `common/production_methods/` stay in sync with `economy-spec.json` |

## Usage

```bash
python3 tools/econ_rework/check_spec.py tools/econ_rework/economy-spec.json --mod .
python3 tools/econ_rework/emit_script.py tools/econ_rework/economy-spec.json out --status new,changed --building building_semiconductor_fabs
python3 tools/econ_rework/check_sync.py tools/econ_rework/economy-spec.json --mod .
```

## Conventions

- Edit numbers in `economy-spec.json` first, then regenerate draft script and merge into the mod's sector files while preserving BOM, line endings, comments, `possible` blocks, AI weights, and city meshes.
- Amounts are per building level per week at full staffing. Jobs are per level.
- Add each building key to `meta.landed_buildings` once its phase lands so `check_sync.py` enforces parity.
