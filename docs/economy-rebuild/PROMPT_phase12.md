# Prompt for a new session: calibration and the rest of phase 12

For the person starting the session. Open Claude Code in the mod root on branch `full-economy-rebuild`, choose Opus 5.5, and paste the prompt. Written 2026-11-28, at commit `b7574eca8`. If later sessions have moved the work on, `PROGRESS.md` wins over the state described here.

## The prompt

```text
Continue the CWP Economy Rebuild on this branch (full-economy-rebuild). This session is about one thing: finishing phase 12, the 1946 history and calibration, so that the rebuilt economy starts close to history and stays plausible in observer runs. Phases 0 to 11 are built. Phase 13 (Housing) waits until phase 12's baseline is stable: don't start it.

Start like this, and again whenever your context has been summarized:

1. Read docs/economy-rebuild/CLAUDE.md in full (your instructions for the rebuild), then root CLAUDE.md and AGENTS.md as they bind everything.
2. Read docs/economy-rebuild/PROGRESS.md: the phase 12 row, "History chain", "Open notes for later phases", "Open questions for the user", "Launches needed" items 24 and 25, the latest session log rows. Run git status and git log. Trust the files and the log over this prompt.
3. Read spec sections 0 to 3 (locked decisions and corrections C1 to C16).
4. Read the phase 12 notes: designs/phase12.md (12a as built, what remains, risks), designs/phase12b_additions.md (the researched additions and every answer I gave), designs/calibration_instrument.md (12c's observer instrument). For the method: "CWP Economy Rebuild - GDP and Goods Prices.md" and gdp-calibration/ (model.py, gdp.py, plan_levels.py, apply_levels.py, apply_additions.py), and Full Proposal sections 2.3, 45.1, 45.2 and 45.3.

Where phase 12 stands:

- 12a is built and reviewed: prices G1 (grain 22, professional_services 82), L1 (subsistence output x2), L3 (1946 building levels scaled to GDP, as chain step gdp_levels; farms, mines and oil never scaled).
- 12b additions are applied for 14 countries (HND, THA, SPA, YUG, WAU, ETH, PER, DAI, AFH, NEP, BUL, MYY, WPP, BUG) from gdp-calibration/proposals/, with the Dakar move. The GDP model after the chain: benchmark error x1.54, 76% of benchmarks within x1.5. West Papua is now x1.94, too rich: its existing buildings are unhistorical.
- 12c's observer instrument is built and untested in game: in observer games it writes CWP_CAL lines to debug.log at the start and every 1 January. tools/read_calibration.py turns copied log folders into CSV tables, per-snapshot raw files for fit_urbanization.py and fit_services.py, and the V52 GDP comparison.
- Nothing of phase 12 has run in game. This machine is Windows without the Forge tools: you can't launch the game. I run the launches (TESTING.md steps 15 and 16) and hand you the logs and screenshots.

What remains, roughly in order. Check each item against PROGRESS.md first:

1. When I hand you logs: read them with read_calibration.py, settle V52 (is the GDP model sound, and does the game count the construction sector's value added?), fold the results into TESTING.md and PROGRESS.md, and fix anything the instrument itself got wrong (error.log lines from cwp_cal_* files, missing or empty fields).
2. The rest of 12b, prepared for my approval, never applied without it:
   - the too-poor countries not yet researched (designs/phase12b_additions.md section 6 question 5 and plan_levels.csv, class research);
   - the too-rich small countries at the 0.2 floor (Gambia, Guinea-Bissau, Eswatini, Oman, Mongolia, Bhutan, Djibouti, Fezzan, West Papua, ROM, GRE...): a removal list and/or cwp_low_yield_subsistence, as a proposal;
   - Ecuador's negative model GDP and the construction sector question (V52).
3. L2, output per worker by method tier (FP 45.3; 20 fully employed economies such as the USA, Britain, Canada, Argentina; possibly the reverse for the USSR and Japan). This is a design question that changes every economy, so draft it with several independent Plan agents and a judge (AGENTS.md working rule 6), then put the design to me before building.
4. 12c, the FP 45.2 calibration steps 1 to 7 on observer data: re-fit urbanization and the Urban Center group values after L3, provider costs and output (provider sizing and staffing notes), mined-goods supply and demand (mines in surplus after L3), farming and the food balance (Famine from prices alone in India), climate pace, the law tables. Then check FP 2.3 and 45.1 success criteria and docs/agents/areas/economy-benchmarks.md.
5. The other phase 12 notes in PROGRESS.md: literacy after the start, the Eastern Bloc tags with no farms, California's wheat-farm inputs, the 20% loan interest and India's revenue (institutions thread).
6. Close the phase: rerun the chain, check_mod on every generated file, independent review, PROGRESS.md phase row and session log, observer checkpoint request (measure against the merge-base with CWP2, three runs per arm) for whoever runs on Forge.

Already decided, don't reopen:

- 12b: option (b) for services (every proposed row), L3 may not scale the additions up ("l3_up": false), Dakar's economy moves from the Gambia to French West Africa, commerce shares accepted as researched, Malaysia's rubber as commerce, Bulgaria +1 Madan lead-zinc level and no cement, West Papua's population 0.70 M.
- Special Economic Zone foreign investment: noted as an idea, not built.
- Phase order: phase 12 before Housing.
- Open for me: Q5 in PROGRESS.md (the instrument runs in every observer game, Forge's included).

How to work:

- Generated files are never edited by hand. common/history/buildings and map_data/state_regions come only from the chain: python docs/economy-rebuild/tools/chain.py --mod . --pristine 3316f3766 (add --dry to preview). Every other generated file is changed in its generator in docs/economy-rebuild/tools/ and regenerated. Each step prints totals before and after: those printouts are the evidence.
- gdp-calibration/model.json and tools/out/ are git-ignored scratch. gen_mines.py reads tools/out/model_pristine.json, which the gdp_additions step writes. Don't overwrite one model with another.
- Write scripts with the Write tool and change code with Edit. Bash heredocs mangle backslashes and nested quotes in this setup.
- Verify, don't recall: engine names in Claude-Vic3-Modding-Guide/reference/, database keys by grepping this mod.
- Sub-agents for research (historical 1946 building data, one country per agent, with gdp-calibration/proposals/BRIEF_12b.md as the brief), for inventories and for the required independent review before you report anything. A sub-agent's report is a lead: spot-check it.
- Main session only on shared files: common/on_actions, zz_vanilla_*.txt, shared localization, .metadata/metadata.json.
- Anything that can be undone: decide, mark [default] in PROGRESS.md, go on. Anything I must approve (history additions, removals, the L2 design, a change to a locked decision): prepare it as a proposal with the model's numbers and ask all open questions together.
- Commit after every coherent step, update PROGRESS.md after every step, don't push. Run python -I .claude/tools/privacy_check.py before you report.
- Facts about real places, firms and figures in history additions carry a source and a certainty; list what was not checked.

When you stop, report briefly: what was done and with what evidence, what is untested in game, what is waiting for me (approvals, launches) and what the next session starts with.
```
