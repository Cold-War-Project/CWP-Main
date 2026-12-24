# Agent documentation

Start with [`AGENTS.md`](../../AGENTS.md) at the repo root, then the file for your task.

| File | Read it when |
|---|---|
| [maintainers.md](maintainers.md) | **Maintainers' own sessions only** (project threads, coordinator, staging): sessions, branches, who decides, sub-agent models, Forge paths. Files marked *(maintainers)* below are part of that workflow |
| [plan.md](plan.md) | You need the current status or a standing decision from the porting phase (one page) |
| [repo-layout.md](repo-layout.md) | You need to find something |
| [reference-map.md](reference-map.md) | Linux and Windows paths, the `replace_paths` list, which guide file answers which lookup, the guide tools, the area-guide index |
| [worktrees.md](worktrees.md) | Starting work: which branch is for what, and reading `dev` and `master` without checking them out (everyone); *(maintainers)* the Forge worktree section |
| [forge-testing.md](forge-testing.md) | *(maintainers)* Launching the game, error.log, observer runs, performance, baselines |
| [run-requests.md](run-requests.md) | *(maintainers)* You need a test run (smoke, observe or A/B measure): request it with `cwp-runs` instead of queueing your own game |
| [landing-work.md](landing-work.md) | *(maintainers)* Getting your branch tested and onto CWP2 (pushed feature branches, staging queue, PRs only for dev/main) |
| [privacy.md](privacy.md) | Before your first commit: what must never reach the public repo, and the automatic hooks (`.claude/tools/privacy_setup.sh`) |
| [instruction-changes.md](instruction-changes.md) | You work the old Windows way, or wonder why `CLAUDE.md` / `.claude/` differ from Maddie's originals |
| [je-gui-purposes.md](je-gui-purposes.md) | What each journal entry GUI element (title, reason, status, bars, buttons, outcomes) is for in vanilla, the rule an auditor checks, and CWP's deliberate deviations |
| [je-design-patterns.md](je-design-patterns.md) | Designing a journal entry: shapes beyond bars, condition lists, missions, twists |
| [rebuild-crash-fix.md](rebuild-crash-fix.md) | Before changing override structure (`replace_paths`, `zz_vanilla_*.txt`, same-name overwrites): what the rebuild changed to stop the crash, and what must not be undone |
| `areas/<area>.md` | The area or feature you are changing: its rules, decisions and open calls. Read only the ones your task touches |
| `areas/outcome-variance.md` | Any mainline journal entry: target share per ending (`outcome-targets.tsv`), the `cwp_record_ending` ledger every ending must call, how AARs count endings |
| `areas/regime-change.md` | Which laws a regime change imposes: per-group thresholds, the progressiveness changes behind them, and what the 1946 law packages give |
| `areas/mass-migrations.md` | Scripted mass migrations (`cwp_mig_`): the flow system, the four hooks, the named exceptions with their switches, what to test in game |
| `areas/start-governments.md` | 1946 start governments: the legitimacy rule (ruling IGs hold at least half the clout), which IGs rule each country, and which IG each head of government leads |
| `areas/subject-types.md` | Subject types: which exist, how each is created, tributaries and vassals disabled, recognition rules left live |
| `areas/state-traits.md` | State traits for 1946-2046: the `tools/state_traits` spec and generator, the tech-gate rules, open map gaps |
| `areas/vanilla-events.md` | Vanilla events the mod still runs: the KEEP/REWRITE/DISABLE table (`vanilla-events-table.tsv`), the rules applied, the phase B rewrites and fixes, what is open |
| `areas/vanilla-updates.md` | Following Paradox patches: the `~/forge/vanilla` snapshot repo, the porting procedure, and what each patch (1.15.2, 1.15.3) needed |
| `areas/ig-ideology-shifts.md` | Interest-group ideology shifts: the 1946 start baseline, law-hook shifts, new IG ideologies, phase plan |
| `areas/economy-ladders.md` | PM ladder rules and `check_ladders.py`: same-tech rungs, backward rungs, add-on give-ups, decade gates; what the P0 fixes changed and what is still open |
| `areas/pm-number-rounding.md` | The PM number rounding rule (whole below 10, 5s to 1,000, 100s to 10,000), profit-safe goods rounding, `tools/round_pm.py`, which generators call it, leftover exceptions |
| `areas/labour-density.md` | The factor-intensity rule: L/M/K jobs a level and VA a worker band, recipe x f and 1946 levels / f (`tools/labour_density`), the labor-intensive methods rung of the automation groups, script thresholds |
| `areas/economy.md` | Economy rules that span production-method ladders: which PMs may carry state modifiers (P1-4), trade-center capacity |
| `areas/economy-benchmarks.md` | Historical economy ranges for observer runs, and the `tools/econ_bench` tool that measures runs against them |
| `areas/subsistence.md` | Subsistence income ceiling (P1-1): one income PM per land law, the wealth-gap controller, the own-produce SoL counter (base 3 + whole-level table), coordination with P0-3 and collective farms |
| `areas/population.md` | Population curve (long-term economy lever 1): the 16 NPops growth keys (stable SoL 50), the Land Availability and Urban Density birth terms, literacy penalty -0.2, batch targets and pass lines |
| `areas/start-situation.md` | The 1946 buildings history rebuilt by rule: the `tools/start_history` transformer, its locks and GDP model, and the construction rule (S1) |
| `areas/start-laws.md` | 1946 start laws as practised, not as written: the rule per law group, where exceptions go, the exceptions kept on purpose |
| `areas/latin-america.md` | The `cwp_latam_` module: global agrarian reform, populism, debt crisis, nationalization and intervention JEs, the worldwide coup chain (stable API and coup flavor-hook contract), Latin American flavor on the `cwp_tmpl_` templates |
| `areas/cwp_rfr.md` | Reform or Revolution (`cwp_rfr_`): countries near a new communist revolution choose reform or repression |
| `areas/cwp_rvp.md` | The Revolution in Power (`cwp_rvp_`): what a victorious revolution does: build, export, or hold the promised elections |
| `areas/cwp_tj.md` | Truth and Justice (`cwp_tj_`): what a new democracy does with the officers of the old regime |
| `areas/cwp_crop.md` | The Illicit Crop (`cwp_crop_`): the drug trade in weak states, moving from country to country |
| `areas/cwp_road.md` | The Democratic Road to Socialism (`cwp_road_`): an elected Marxist government without a majority changes the economy by law |
| `areas/cwp_vote.md` | The Disputed Election (`cwp_vote_`): a government that lost stops the count; how the election result is read |
| `areas/cwp_bargain.md` | The Communal Bargain (`cwp_bargain_`): a constitutional settlement between a majority and a large second community |
| `areas/cwp_city.md` | The City-State (`cwp_city_`): a port city without a hinterland, its three needs and its crossing |
| `areas/cwp_cap.md` | A New Capital (`cwp_cap_`): the decision to found a capital inland, the mission, `set_capital` |
| `areas/cwp_apt.md` | The way out of military rule (`cwp_apt_`): how juntas outside Western Europe use the Transition to Democracy entry |
| `areas/cwp_reg.md` | The Outer Regions (`cwp_reg_`): army councils in neglected export regions far from the capital |
| `areas/cwp_own_voices.md` | Country text for the shared `cwp_tmpl_` entries in Latin America and Southeast Asia: gates, keys, how to add a voice |
| `areas/civil-nuclear.md` | Civil nuclear programs: the reactor gate, the program JE and its two routes, the cooperation pact, the dual-use reaction rule, what to check on Forge |
| `areas/coups.md` | The worldwide coup system (vanilla's revived `ip4_coup.*` pipeline plus `cwp_coup.*`): flow, Orchestrate Coup, stable API, the coup flavor-hook contract (v2), frequency target and knobs |
| `areas/oil.md` | The crude-to-fuel chain: refinery yield rule (fuel per crude 1.00-1.40) and the crude output scale on the oil rig and platform ladders (P1-3) |
| `areas/deposits.md` | Deposits as bank funding with a floating price: owner buildings make no goods, the urban center rule (x0.08), bank intake, the funding rule for 1946 bank levels, what the first runs must show |
| `areas/goods.md` | Goods and their consumers: the rule that every good has a consumer in the era it is first produced (P1-8), the scan, and the known gaps |
| `areas/fragmentation.md` | The two collapse entries: national integration (`je_cwp_frag_integration`, third-party states) and the national question (`je_cwp_frag_nations`, imperial states, which replaced the ebloc union crisis): how a state is classified and opens one, the eight breakdown signals, the collapse into data-built successors, interlocks, open calls and launch checks |
| `areas/israel.md` | Israel (`cwp_isr_`): the Palestine Question entry and its railroad (a recorded exception to the no-scripted-history rule), the proclamation, the first Arab-Israeli war, nation-building (aliyah waves, Immigrant Absorption, Border Security and the tension contract the AI thread reads), the alternative sites, what is unverified until launch |
| `areas/formables.md` | Formable nations: the pan-national union rule (`cwp_pan_national_union_open`), which formables it gates and the classification test, the EQA base name |
| `areas/pan-national.md` | Pan-national movements made visible (`cwp_pannat_`): one contextless journal entry per current, map mode and toasts to every player; the registry of currents, the flavor-hook contract, how a region adds or takes over a current |
| `areas/major-unions.md` | Major pan-national unions (`cwp_union_`): one union awake at a time, candidacy from its journal entry, stances, lead, rarity calibration, the human-only `all_formable_nations` sandbox |

House rules for writing mod script (encoding, override mechanisms, verification) stay in the root [`CLAUDE.md`](../../CLAUDE.md) and `.claude/rules/`. This folder covers how agents work on the project; it does not repeat them.

Keep these docs true. When something here turns out wrong, fix it in the same branch as the work that found it.
