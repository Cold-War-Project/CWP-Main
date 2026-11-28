# Brief: L2, output per worker by production-method tier (phase 12 of the CWP Economy Rebuild)

This brief is given, unchanged, to each of several independent planning agents and to the judge that compares their
drafts (`AGENTS.md` working rule 6). Planners do not see each other's drafts.

## The goal

Victoria 3's GDP is value added at market prices. In this mod, output per building worker is nearly the same in every
country (FP 45.3: USA 12.8 a year, India 8.8), so GDP per head depends almost only on the share of people working in
buildings rather than in subsistence. After the 1946 building levels were scaled to Maddison 1946 GDP (L3, done), a
class of countries stays too poor because their buildings **already employ the whole workforce**: only output per
worker can raise them. FP 45.3 asks for "output per worker that rises with the production-method tier in advanced
economies, +30% to +80% for the fully employed ones (chapter 16)".

Design L2: the mechanism, its numbers and how it is calibrated and checked, such that

1. the fully employed economies reach their 1946 GDP targets in the GDP model (within about x1.25 where the history
   allows; say where it cannot),
2. the mechanism is a general rule of the economy (it changes every economy, not just these), legible to a player
   ("why is American labour more productive?"), and it keeps working after 1946: it must make sense in 1970 and 2020
   as countries climb the method ladder;
3. nothing is decided by date or by country tag (`AGENTS.md`, "the simulation decides, not the calendar");
4. it does not break what is built: the B2B service inputs by tier (phase 8, `tools/gen_manufacturing.py`: industry
   from the 1960s tier on buys professional and digital services), equal-value mining inputs (phase 1), the farm
   ladder (phase 7a), provider buildings, the Urban Center funding steps;
5. optionally: whether L2 should also run **in reverse** for the USSR and Japan. L3 cut their 1946 factories to
   0.38 and 0.45 of the history's levels to reach their GDP targets; historically their output per worker was low
   rather than their factories few. Say whether restoring levels and lowering productivity on low tiers is the truer
   lever, what it costs, and whether it belongs in L2 or later.

Deliver a design, not code. The design is put to the user for approval before anything is built.

## The numbers (the GDP model on this branch, after L3; `gdp-calibration/plan_levels.csv`)

Columns: tag, population (M), Maddison target GDP per head (2011 dollars), model GDP per head now, ratio now, ...,
class, ratio after, building jobs per workforce. Class `L2` rows (20 tags, the "fully employed" ones, jobs per
workforce at or above about 1):

| tag | pop M | target | model now | ratio | jobs/workforce |
|---|---|---|---|---|---|
| USA | 141.9 | 14,498 | 7,704 | 0.53 | 1.35 |
| GBR | 53.4 | 10,247 | 7,317 | 0.71 | 1.30 |
| ARG | 15.7 | 7,436 | 3,028 | 0.41 | 2.13 |
| CAN | 12.5 | 11,048 | 6,529 | 0.59 | 1.66 |
| BEL | 8.9 | 7,291 | 5,132 | 0.70 | 1.36 |
| AST | 7.7 | 10,504 | 5,856 | 0.56 | 1.45 |
| SWE | 6.8 | 9,000 | 5,242 | 0.58 | 1.24 |
| CHL | 6.1 | 5,918 | 6,076 | 1.03 | 1.28 |
| SWI | 4.5 | 10,866 | 4,730 | 0.44 | 1.53 |
| DEN | 4.0 | 9,199 | 5,342 | 0.58 | 1.23 |
| FIN | 3.9 | 5,871 | 5,338 | 0.91 | 1.04 |
| NOR | 3.2 | 6,910 | 6,181 | 0.89 | 1.69 |
| NEJ | 3.0 | 3,132 | 2,605 | 0.83 | 1.54 |
| NZL | 1.8 | 11,415 | 7,050 | 0.62 | 1.84 |
| LUX | 0.3 | 11,782 | 6,895 | 0.59 | 3.18 |
| KUW, ICL, BHN, MLD, GRN, QAT | small | | | | (BHN, MLD, GRN, QAT have near-zero model GDP from broken history, not productivity; the Gulf targets were already replaced) |

Jobs per workforce above 1 means the history has more building jobs than workers: some buildings run understaffed in
game, so the model's full-staffing GDP is itself an upper bound for these countries (note this in the design).

## Where to read (paths relative to the mod root; the caller gives its absolute path)

Read-only: report, do not edit any file.

1. `docs/economy-rebuild/CLAUDE.md` (the rebuild's instructions), then `docs/economy-rebuild/PROGRESS.md` (the phase
   table, "History chain", "[default] choices" for phases 1, 7a and 8, the V18 and V20 rows of the verification table).
2. `docs/economy-rebuild/CWP Economy Rebuild - Build Spec (Claude Code).md` sections 0 to 3 (locked decisions and
   corrections C1 to C16: do not break them) and section 4.1 (engine names confirmed).
3. `docs/economy-rebuild/CWP Economy Rebuild - Full Proposal.md`: Part I once, chapter 16 (manufacturing ladder),
   45.3, and Appendix C.4 (G1 to G3 decisions).
4. `docs/economy-rebuild/CWP Economy Rebuild - GDP and Goods Prices.md` (the GDP model and its assumptions, section 10;
   sections 12 to 12.2 for the classes A to D) and `docs/economy-rebuild/designs/phase12.md` (12a as built, risks).
5. The GDP model and planner: `docs/economy-rebuild/gdp-calibration/model.py`, `gdp.py`, `plan_levels.py`,
   `apply_levels.py`; the chain `docs/economy-rebuild/tools/chain.py` and step `tools/conv_gdp_levels.py`.
6. Production methods: `common/production_methods/` and `common/production_method_groups/` (the industry ladders),
   `common/technology/` (eras `era_1`..`era_12`), `tools/gen_manufacturing.py` (how phase 8 defined "tier").
7. Engine names: `Claude-Vic3-Modding-Guide/reference/` (grep `^## <name>$` in `effects.md`/`triggers.md`;
   modifier types in `modifier_types_static.md` and `modifier_types_dynamic.md`; patterns in chapter 07 of the
   guide). Database keys: grep this mod (most vanilla databases are replaced). `.claude/rules/economy.md`,
   `.claude/rules/modifiers.md`, `.claude/rules/technology.md`.
8. Vanilla game files (read-only reference): the vanilla game folder (the caller gives its path).

## Constraints you must respect

- Engine names must exist in 1.15 (look them up; mark anything you could not confirm `[VERIFY]`). Facts from the
  engine that bind: the AI changes scripted production methods freely (V18: a scripted PM is not a lock); every
  building must have jobs (V20); building throughput, PM `building_modifiers` (`workforce_scaled`, `level_scaled`,
  `unscaled`) and modifiers on technologies and laws are the usual carriers.
- Every tunable number goes in a script value or a generator's parameter table, never inline (spec 6.1).
- Generated files are produced by generators in `docs/economy-rebuild/tools/`; history only by the chain from a
  pristine commit. Your design names which generator owns each change.
- Performance: nothing may loop over pops or buildings monthly (FP 43); the 1946 start already holds several times
  vanilla's building levels.
- Player-facing names use established terms (e.g. "labour productivity", "total factor productivity", "mass
  production"), not invented phrases.
- Prices are not the lever (G1 is decided; FP 45.3).

## What to return (as your final message; no files)

1. **Mechanism**: what carries the productivity difference (PM outputs by tier, throughput by technology era, a
   country or state modifier derived from something simulated, ...), with the reasons, and the alternatives you
   rejected and why.
2. **Numbers**: the values by tier or era, how they were derived, and the model check: which of the class-L2 tags reach
   their target, and what the change does to two or three non-L2 economies (India, the USSR, Brazil, France) so the
   reader sees it is general. You may run `python docs/economy-rebuild/gdp-calibration/model.py` style calculations
   by reading the code, but do not write files; estimates from the code and the plan table are acceptable if marked.
3. **Interactions**: with L3 (does the planner have to be rerun after L2; L3 may then scale some countries up or down
   again), with B2B inputs by tier, with the AI's PM choices, with prices and employment (higher output per worker
   with the same demand means lower prices or fewer jobs: say which and how big).
4. **Files and order of work**: which generators and files change, which new keys, which chain steps rerun.
5. **Tests**: what the in-game check is (observer run, which numbers), and the fallback if an engine assumption fails.
6. **The reverse for the USSR and Japan** (goal 5): your recommendation.
7. **Risks and open questions** for the user, and a separate list of everything you assumed or could not confirm.
