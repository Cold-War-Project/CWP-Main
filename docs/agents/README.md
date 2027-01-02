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
| [landing-work.md](landing-work.md) | *(maintainers)* Getting your branch tested and into a release (pushed feature branches, staging queue, PRs only for dev/main) |
| [placeholders/](placeholders/README.md) | Replacing art or text, or adding a placeholder: the list of placeholder pictures and lines, and the tool that shows what is still open |
| [privacy.md](privacy.md) | Before your first commit: what must never reach the public repo, and the automatic hooks (`.claude/tools/privacy_setup.sh`) |
| [instruction-changes.md](instruction-changes.md) | You work the old Windows way, or wonder why `CLAUDE.md` / `.claude/` differ from Maddie's originals |
| [je-gui-purposes.md](je-gui-purposes.md) | What each journal entry GUI element (title, reason, status, bars, buttons, outcomes) is for in vanilla, the rule an auditor checks, and CWP's deliberate deviations |
| [je-design-patterns.md](je-design-patterns.md) | Designing a journal entry: shapes beyond bars, condition lists, missions, twists |
| [rebuild-crash-fix.md](rebuild-crash-fix.md) | Before changing override structure (`replace_paths`, `zz_vanilla_*.txt`, same-name overwrites): what the rebuild changed to stop the crash, and what must not be undone |
| `areas/<area>.md` | The area or feature you are changing: its rules, decisions and open calls. Read only the ones your task touches |
| `areas/event-art.md` | Any new event or picture request: pictures and flavor text by region and era, the catalogue (`event-pictures.tsv`), the no-photographs rule, still format and sizes, which events still need a painting (`event-art-needed.tsv`) |
| `areas/regional-struggles.md` | Regional struggles of the Cold War (`cwp_th_`): the monthly reading of influence, side and tension that other content reads, the four regional entries, policies, answers and crises |
| `areas/communities-votes.md` | The European Communities' votes (`cwp_ecv_`): packages, votes by population, majority voting, the empty chair |
| `areas/chapter-tools.md` | A long story told in chapters inside one journal entry (`cwp_sit_`): the shared effects and triggers, for a story of the whole world or of one country |
| `areas/nato-half-way.md` | A NATO member outside the integrated command (`cwp_nhw_`): causes, gains and losses, the way back |
| `areas/countryside-and-coalfields.md` | The journal entries on the rural exodus (`cwp_cs_`) and on closing coalfields (`cwp_coal_`): rules, numbers from the saves, tuning, seams |
| `areas/clothes.md` | Clothes for characters: what vanilla lacks, how a garment is built, the scripts in `tools/3d/clothes` |
| `areas/hair.md` | Haircuts, moustaches and eyebrows of our own: pieces, genes, the scripts in `tools/3d/hair` |
| `areas/workforce.md` | The share of people who can work: women's rights and health bonuses, the ILO figures behind them, and the tool that fits the 1946 jobs to it |
| `areas/outcome-variance.md` | Any mainline journal entry: target share per ending (`outcome-targets.tsv`), the `cwp_record_ending` ledger every ending must call, how AARs count endings |
| `areas/performance.md` | Any feature that runs weekly, monthly or yearly, adds things that stay, or has a window: the running cost rule and the tools that rank it |
| `areas/situations.md` | Long conflicts with chapters (`cwp_sit_`): the core's contract, and Korea, China after the civil war and Vietnam after the French |
| `areas/arms-and-doctrine.md` | What each army law costs, one doctrine per army, reliance on a foreign arms supplier and what happens when it stops |
| `areas/air-power.md` | Air superiority and denial on each front, air bases, and the variables a screen reads |
| `areas/bases-and-licenses.md` | Military bases abroad as treaty rights (rent, grievance, losing them, the bases of 1946), and building arms under license |
| `areas/irregular-war-and-draft.md` | Backed rebels who fight as guerrillas, tank armies tied to the roads, and what the dead of a chosen war cost a country with conscription |
| `areas/intelligence.md` | Espionage: directorates, black sites, missions, operations, foreign coups, the intelligence window |
| `areas/expeditionary-forces.md` | Soldiers for somebody else's war: expeditionary forces with limited aims, volunteers, withdrawal, what the engine allows and the dial for the AI |
| `areas/intelligence.md` | The intelligence service: capacity, rivals as targets, results, turned sources |
| `areas/broadcasting.md` | International broadcasting into countries without a free press |
| `areas/second-half.md` | The second half of the campaign (`cwp_sh_`): the Balance of Power, the Soviet question, the leading power, reform and opening, the left behind, backsliding, the union after the common market, ageing, climate, the last page |
| `areas/decade-chronicle.md` | The decade page for players (`cwp_chron_`): what it reads, story priority, the debug event |
| `areas/je-neglect.md` | Any journal entry: what it costs to ignore it, the shared `cwp_neglect` effect, and which entries cost nothing on purpose |
| `areas/interest-rates.md` | Anything that changes the interest on government debt: how the rate adds up, the rule that keeps it above zero, rates by rank and decade |
| `areas/africa-after-independence.md` | Border claims, breakaway regions, one-party states, the OAU and resource states after decolonization (`cwp_afr_`) |
| `areas/decade-chronicle.md` | The decade page for players (`cwp_chron_`): causes, past pages, how another feature reports a story, debug events |
| `areas/throughput.md` | Output per worker, throughput bonuses or GDP levels: Mass Production and Overtime (`cwp_prod_`), what they follow, their expected effect |
| `areas/power-grid.md` | Electricity shared between connected states (`cwp_grid_`): how the lines are sized and paid, what a launch must check |
| `areas/regime-change.md` | Which laws a regime change imposes: per-group thresholds, the progressiveness changes behind them, and what the 1946 law packages give |
| `areas/south-asia.md` | South Asia after independence (`cwp_sa_`): princely states, language states, minorities, succession, army, the majority province, buffer states, river waters |
| `areas/mass-migrations.md` | Scripted mass migrations (`cwp_mig_`): the flow system, the four hooks, the named exceptions with their switches, what to test in game |
| `areas/neighbour-quarrel.md` | Quarrel with the neighbours (`cwp_nbr_`; settlers, exiles, smuggling): trigger, opening events, settlement, journal entry on both sides, endings, frequency estimate, debug events |
| `areas/start-governments.md` | 1946 start governments: the legitimacy rule (ruling IGs hold at least half the clout), which IGs rule each country, and which IG each head of government leads |
| `areas/southern-dictatorships.md` | Spain, Portugal and other lone dictatorships (`cwp_eur_iso_`, `cwp_eur_suc_`): why a cabinet change no longer replaces the dictator, the isolation entry, the succession entry and how it feeds the transition to democracy |
| `areas/subject-types.md` | Subject types: which exist, how each is created, tributaries and vassals disabled, recognition rules left live |
| `areas/great-lakes.md` | The Great Lakes as sea, the St. Lawrence Seaway and its canals, how ship routes work, launch steps |
| `areas/great-dams.md` | Great dams (`cwp_dam_`): the site list, patron financing and withdrawal, downstream protests, rushed-work failure |
| `areas/epidemics.md` | Epidemics (`cwp_ep_`): what emerges when, the death arithmetic, simulated tolls and endings, console events |
| `areas/guest-workers.md` | Guest workers (`cwp_gw_`): the Labor Recruitment treaty article, the monthly flows and the counted stock, remittances, the recruitment stop |
| `areas/epidemics-hiv.md` | HIV and AIDS (`cwp_ep_hiv_`): what sets a country's prevalence, the simulated spread and endings, console events |
| `areas/refugees-and-kin.md` | War refugees (`cwp_rf_`): who flees from fighting, where to, the host's decision, return or ten years in camps |
| `areas/epidemics-eradication.md` | Smallpox and malaria eradication with the rival camp (`cwp_ep_era_`): who pays, what clears a country, simulated endings, console events |
| `areas/state-traits.md` | State traits for 1946-2046: the `tools/state_traits` spec and generator, the tech-gate rules, open map gaps |
| `areas/disaster-relief.md` | Disaster relief stories (`cwp_dis_`): when they open, aid, the relief scandal, frequency numbers, what to test |
| `areas/vanilla-events.md` | Vanilla events the mod still runs: the KEEP/REWRITE/DISABLE table (`vanilla-events-table.tsv`), the rules applied, the phase B rewrites and fixes, what is open |
| `areas/vanilla-updates.md` | Following Paradox patches: the `~/forge/vanilla` snapshot repo, the porting procedure, and what each patch (1.15.2, 1.15.3) needed |
| `areas/models-3d.md` | 3D models: the Blender scripts in `tools/3d`, engine conventions, sources and licences, and which Victorian models to replace next |
| `areas/painted-pictures.md` | State pictures and company backgrounds painted from the 3D models, how to make one, and which background a company uses |
| `areas/ig-ideology-shifts.md` | Interest-group ideology shifts: the 1946 start baseline, law-hook shifts, new IG ideologies, phase plan |
| `areas/economy-ladders.md` | PM ladder rules and `check_ladders.py`: same-tech rungs, backward rungs, add-on give-ups, decade gates; what the P0 fixes changed and what is still open |
| `areas/economy-overhaul.md` | Economy overhaul of 23 Dec 2026 (untested): the five repairs, and an index of its pages on planning, oil, trade, food, health and development |
| `areas/collective-farms.md` | Collectivized Agriculture: collective or state farms per state, the forced or gradual drive, household contracting, breakup losses; numbers and launch checks |
| `areas/pm-number-rounding.md` | The PM number rounding rule (whole below 10, 5s to 1,000, 100s to 10,000), profit-safe goods rounding, `tools/round_pm.py`, which generators call it, leftover exceptions |
| `areas/labour-density.md` | The factor-intensity rule: L/M/K jobs a level and VA a worker band, recipe x f and 1946 levels / f (`tools/labour_density`), the labor-intensive methods rung of the automation groups, script thresholds |
| `areas/economy.md` | Economy rules that span production-method ladders: which PMs may carry state modifiers (P1-4), trade-center capacity |
| `areas/economy-benchmarks.md` | Historical economy ranges for observer runs, and the `tools/econ_bench` tool that measures runs against them |
| `areas/subsistence.md` | Subsistence income ceiling (P1-1): one income PM per land law, the wealth-gap controller, coordination with P0-3 and collective farms |
| `areas/standard-of-living.md` | Standard of living: the wealth scale, what 1946 should show country by country, peasants, war damage and rationing, rising expectations, everything that reads SoL and which thresholds to use |
| `areas/population.md` | Population curve (long-term economy lever 1): the NPops growth keys, the fertility transition, land and urban birth terms, the current "Curve G", batch targets and pass lines |
| `areas/public-health.md` | The five health laws and which country starts 1946 under which, public hospitals and their coverage (`cwp_hl_`) |
| `areas/subsistence.md` | Subsistence income ceiling (P1-1): one income PM per land law, the wealth-gap controller, the own-produce SoL counter (base 3 + whole-level table), coordination with P0-3 and collective farms |
| `areas/population.md` | Population curve (long-term economy lever 1): the 16 NPops growth keys (stable SoL 50), the Land Availability and Urban Density birth terms, literacy penalty -0.2, batch targets and pass lines |
| `areas/population-policy.md` | Population policy (`cwp_fp_`): the Population Policy entry, family planning and the other policies, how they meet curve F, the generations, the simulation |
| `areas/pop-count.md` | Late-game speed: what was timed, what helped and what did not, how many pops a save holds, `tools/perf/census.py` |
| `areas/performance-trade.md` | Late-game speed, second part: a limit on new trade centers, how often the game refreshes its plans, batches of private construction, weekly trades, where the time goes against vanilla |
| `areas/start-situation.md` | The 1946 buildings history rebuilt by rule: the `tools/start_history` transformer, its locks and GDP model, and the construction rule (S1) |
| `areas/ownership.md` | Who owns industry and farms: the 1946 table and its tool, and when AI governments nationalize or sell |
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
| `areas/latin-america.md` | The `cwp_latam_` module: global agrarian reform, populism, debt crisis and intervention JEs, the worldwide coup chain (stable API and coup flavor-hook contract), Latin American flavor on the `cwp_tmpl_` templates |
| `areas/civil-nuclear.md` | Civil nuclear programs: the reactor gate, the program JE and its two routes, the cooperation pact, the dual-use reaction rule, what to check on Forge |
| `areas/proxy-wars.md` | Grievances and revolts (`cwp_rc_`), backers of civil wars (`cwp_px_`), regional wars over claims (`cwp_rw_`), the revolutionary situation entry (`cwp_rsit_`): design, levers, launch checks |
| `areas/fallout.md` | Fallout as a harvest condition, land that loses its people and its government (No Man's Land), colonizing it without the colonial laws |
| `areas/remnant.md` | Countries broken by a nuclear war, a lost war or fallout: Continuity of Government, regions out of reach, rival governments |
| `areas/reactor-accidents.md` | Reactor accidents: faults of a plant, the emergency, contaminated and uninhabitable land, how it spreads, the odds and what to check in game |
| `areas/nuclear-forces.md` | Nuclear arsenals, deterrence, arms limits, crises and use in war: variables, monthly pulse, AI terms, what to check in game |
| `areas/space.md` | The space race: launch complex, readiness and odds, the review event, firsts, AI, what to check in game |
| `areas/currency.md` | Money (`cwp_fx_`): the Currency tab, inflation, the central bank, banking laws, exchange rates, gold; files, tuning targets, what a launch must check |
| `areas/space.md` | The space program: missions, halls and lift, the window, the generator and its tables, AI, what to check in game |
| `areas/money-signs.md` | The sign of a country's money ($, £, ₽) in the top bar and the budget texts: table, generator, euro, what a launch must check |
| `areas/coups.md` | The worldwide coup system (vanilla's revived `ip4_coup.*` pipeline plus `cwp_coup.*`): flow, Orchestrate Coup, stable API, the coup flavor-hook contract (v2), frequency target and knobs |
| `areas/reactions-second-wave.md` | Second-wave reaction events (`cwp_rx2`): new regimes, bloc changes, fallen crowns, defaults, crushed risings, annexations, and what to check in game |
| `areas/opening-briefing.md` | The one-off opening popup (`cwp_brief`): the pressures and their priority, what start countries see, and the help entries with the files they were checked against |
| `areas/small-state-base.md` | The fishing limits dispute (`cwp_base_`): a small ally threatens to close a base; who qualifies, numbers, what to test |
| `areas/deals.md` | Patronage deals (corruption as a political choice): buying a vote, veto, exposure, trial, leaks, 1946 deals, AI limits, test list |
| `areas/nationalization.md` | Nationalization disputes worldwide: when foreign owners meet a demand, the answers on both sides, endings, hooks for coups and canal or oil crises |
| `areas/opening-briefing.md` | The briefing popup (once per player country, opens again from a button), and the rules for help entries, one file pair per feature, with links from `help-links.tsv` |
| `areas/army-weight.md` | How strong the Armed Forces are in politics: the +800 / +30 base, the negative terms on laws and institutions, the rule that they never add up to the base, the calculator, the amendment Subordination of the Military |
| `areas/wages.md` | What sets pay: the points each labor law adds to the pay employers aim for, and why wages stayed low |
| `areas/oil.md` | The crude-to-fuel chain: refinery yield rule (fuel per crude 1.00-1.40) and the crude output scale on the oil rig and platform ladders (P1-3) |
| `areas/deposits.md` | Deposits as bank funding with a floating price: owner buildings make no goods, the urban center rule (x0.08), bank intake, the funding rule for 1946 bank levels, what the first runs must show |
| `areas/goods.md` | Goods and their consumers: the rule that every good has a consumer in the era it is first produced (P1-8), the scan, and the known gaps |
| `areas/infamy.md` | What aggression costs: the territorial integrity premium and minimums, decay, the effects of each infamy level, which war goals are free on purpose, launch checks |
| `areas/power-blocs.md` | The Western, Eastern and Non-Aligned blocs: what makes a bloc superpower-led, who may found or join, how empire blocs break up, what each observer run showed |
| `areas/ebloc.md` | The decline of the Soviet bloc as one line: succession, the crisis of party rule that can return (unrest, threshold, three doors), stagnation, reform course, the overlord's doctrine on intervention, console tests |
| `areas/fragmentation.md` | The two collapse entries: national integration (`je_cwp_frag_integration`, third-party states) and the national question (`je_cwp_frag_nations`, imperial states, which replaced the ebloc union crisis): how a state is classified and opens one, the eight breakdown signals, the collapse into data-built successors, interlocks, open calls and launch checks |
| `areas/empire-col.md` | End of empire, the colonies (`cwp_emp_col_`): what raises liberty desire, the demand for independence, colonial war fatigue |
| `areas/empire-set.md` | End of empire, settler states (`cwp_emp_set_`): Minority Rule in three phases, leaving the overlord, sanctions, Reconstruction |
| `areas/empire-new.md` | End of empire, new states (`cwp_emp_new_`): terms of the handover, common currency, federations that part |
| `areas/empire-isl.md` | End of empire, small dependencies (`cwp_emp_isl_`): the ballot and its results |
| `areas/empire-line.md` | End of empire, the readable line (`cwp_emp_line_`): the status line of the Winds of Change and its tooltips, toasts of the tide, endings by another road |
| `areas/israel.md` | Israel (`cwp_isr_`): the Palestine Question entry and its railroad (a recorded exception to the no-scripted-history rule), the proclamation, the first Arab-Israeli war, nation-building (aliyah waves, Immigrant Absorption, Border Security and the tension contract the AI thread reads), the alternative sites, what is unverified until launch |
| `areas/foreign-debt.md` | Loans between governments: treaty article, debt slots, stopping payment, AI offers (`cwp_fd_`) |
| `areas/mass-campaign.md` | The mass campaign (`cwp_camp_`): who can launch it, the monthly mechanics, the death arithmetic, endings and the in-game test list |
| `areas/kin-return.md` | Ethnic kin return home (`cwp_rf_kin_`): the one-time repatriation decision and its slow monthly flow |
| `areas/mass-campaign.md` | The mass campaign (`cwp_camp_`): who can launch it, the monthly mechanics, the death arithmetic, endings and the in-game test list; the party purge (`cwp_purge_`) and the leadership struggle (`cwp_line_`) |
| `areas/formables.md` | Formable nations: the pan-national union rule (`cwp_pan_national_union_open`), which formables it gates and the classification test, the EQA base name |
| `areas/pan-national.md` | Pan-national movements made visible (`cwp_pannat_`): one contextless journal entry per current, map mode and toasts to every player; the registry of currents, the flavor-hook contract, how a region adds or takes over a current |
| `areas/helsinki.md` | The Helsinki conference (`je_cwp_eur_csce`): the bargain over the text, what other content reads, targets, the page inside the entry |
| `areas/election-promises.md` | Election promises (`cwp_ep_`): the order of a term, the ten promises and their measures, verdicts, lapses, what a launch must check |
| `areas/industrial-relations.md` | Industrial relations (`cwp_ir_`): wage rounds and the two hands, strikes, the three-day week, the social contract, endings |
| `areas/civil-rights.md` | Civil rights as chapters (`cwp_cr_`): the marked states, the courts, the legislature, three locks, endings |
| `areas/womens-rights.md` | Women's rights and family law (`cwp_wr_`): three questions and when each is ripe, the free vote and its odds, reforms as amendments, repeal, endings |
| `areas/leader-standing.md` | Standing of the president or prime minister (`cwp_pm_`): the four rungs, what moves popularity, staking the mandate, the Dismissal, hooks for other entries |
| `areas/major-unions.md` | Major pan-national unions (`cwp_union_`): one union awake at a time, candidacy from its journal entry, stances, lead, rarity calibration, the human-only `all_formable_nations` sandbox |
| `areas/games.md` | The Games (`cwp_games_`): the four-year cycle of bids, host, protest, boycott and medal table, numbers to tune, what a launch must check |
| `areas/trade-friction.md` | Export surpluses, voluntary restraint and currency accords (`cwp_tq_`) |
| `areas/asset-bubble.md` | Asset bubble and the crash (`cwp_ab_`) |
| `areas/strongman.md` | Strongmen, growth and elections (`cwp_sm_`) |
| `areas/founder-succession.md` | The founder of a one-party state and the struggle to succeed (`cwp_ls_`) |
| `areas/capital-crisis.md` | Crisis in the capital of a one-party state (`cwp_cm_`) |
| `areas/party-factions.md` | Factions of a dominant party (`cwp_pf_`) |
| `areas/party-merger.md` | Merger of conservative parties and the dominant-party count (`cwp_rmg_`, `cwp_dp_count_*`) |
| `areas/games.md` | The Games (`cwp_games_`): the four-year cycle of bids, host, protest, boycott and medal table, the records, the sports programme and the stories, numbers to tune, what a launch must check |
| `areas/war-room-look.md` | Drawing any window, icon or map texture: the war room theme (skin and map), its switch, the rule of the look, which words were cut from the screens, what to do after a game patch |
| `areas/gdp-display.md` | GDP shown a thousand times larger (1990 dollars): the script that writes it, what is not scaled, what a launch must check. Read before writing text or an interface that shows GDP. |
| `areas/world-firsts.md` | World firsts (`cwp_first`): who wins each of the five, the bonuses, why the satellite is left to the space program |
| `areas/default-and-bankruptcy.md` | Why the penalties for default and bankruptcy stay as in vanilla, and how institutions lose their effects at a bankruptcy |
| `areas/automatic-building.md` | Fewer clicks: larger orders, the automatic building panel, its script and generator, the 1,000 project limit, launch checks |
| `areas/click-load.md` | Before adding technologies, production methods, buildings or recurring tasks: how much the player has to click against vanilla, and the check that caps it |
| `areas/late-game-money.md` | State pensions paid from the budget, and why skyscrapers make less |
| `areas/oddities.md` | Strange but true stories (`cwp_odd`): rare player-only events, their gates, sources and tone |

House rules for writing mod script (encoding, override mechanisms, verification) stay in the root [`CLAUDE.md`](../../CLAUDE.md) and `.claude/rules/`. This folder covers how agents work on the project; it does not repeat them.

Keep these docs true. When something here turns out wrong, fix it in the same branch as the work that found it.
