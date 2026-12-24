# The second half of the game, 1991 to 2046

Design draft: Jack, 23 December 2026 ("just build it, keep it on a separate branch, and I'll tell you what goes in and out"). One commit per part, so each part can be left out. **Nothing here has run in game.** Key prefix `cwp_sh_`, namespaces `cwp_sh_*`.

Rules for every part: no tags, dates or named people in triggers (dates never decide anything); yearly readings cached in variables; no weekly loops and no loops over pops; works without the power bloc and foreign investment content; every ending records itself with `cwp_record_ending`.

## 1. The handover

**Camps are dissolved when the Cold War ends.** `cwp_cw_update_camps` runs only from `je_cwp_cold_war`, so after an ending the last camps used to stay frozen, and about 75 files read them. `cwp_cw_dissolve_camps` (`common/scripted_effects/cwp_cold_war_effects.txt`) now runs last in every ending, after the victory modifiers, which read `cwp_cw_west`. It clears the camp variables and leaders and closes the losing side's military treaty (`cwp_wp_dissolved` / `cwp_nato_dissolved`, read by a new outcome in each treaty's entry). `cwp_cw_has_ended` is the trigger to read.

Readers changed: the three aid pacts end (`requirement_to_maintain`); the non-aligned leader template no longer opens; an open Helsinki conference lapses instead of breaking down. The other readers treat a country with no camp as non-aligned, which is right: coup sponsors back anyone, proxy war decisions close, AI camp motives switch off.

**The Balance of Power** (`je_cwp_sh_world_order`): a page and a map mode, no buttons and no ending. It opens when the Cold War is over or a great power has `economic_globalization`. Once a year `cwp_sh_update_world_order` gives each country a weight: its own economy, its subjects' and half its bloc members'. Unipolar: nobody else above half of the first. Multipolar: the third is at half or more. Bipolar: otherwise. A change must be read three years running, then event `cwp_sh_world.1` reports it to major powers and above. The mood line reads rivalries and wars among the three, and the share of world output in open economies (under 60% = closed blocs).

Other parts read `cwp_sh_pole_1..3`, `cwp_sh_share_2/3` and `cwp_sh_is_leading_power`.

Checked offline on nine observer runs before the build (project files, `sprint-designs/1991-2046/sim/board.py`): 5 bipolar, 3 multipolar and 1 unipolar in 1991.

To check in game: force both endings from a save, then look for frozen camps, the pacts, the two treaties; the map mode and page on screen; whether the page opens on an old save.

## 2. The Soviet question

- **The crisis can come round again.** `cwp_ebloc_stagnation_done_var` and `cwp_ebloc_perestroika_done_var` last 15 years instead of forever, and `cwp_ebloc_stagnation_decay_var` 10 (as long as its modifier). Opening the reform course clears the coup results of an earlier one (`cwp_sh_reform_course_open`), which would otherwise end it at once.
- **Reform without democracy** (`economy_only`): a party-state with cooperative ownership or interventionism, neither free speech nor assembly, legitimacy 50, GDP per head up 25% since the course opened, all held five years. The Soviet Union already ran cooperative ownership in 3 of 9 test runs, so growth and the holding period do the work.
- **Openness without results**: while press or assembly is free and living standards have not risen by 0.8 since the course opened, legitimacy -20 (`cwp_sh_open_criticism`). This is the lever behind the break-up: `je_cwp_frag_nations` needs legitimacy under 40, and no long run had opened it.
- **Settlement**: a third ending of `je_cwp_cold_war`. The camp leaders are at peace, not rivals and at least cordial for 60 months. Both camps and both treaties dissolve. Expected to be rare: relations were around -60 with a rivalry in the one save read.

Target for a Soviet crisis: break-up about half the time, reform and a forced hold a quarter each (Jack has not ruled on it; default taken).

To check in game: whether the national question now opens for the Soviet Union in a long run; the reform course on a second opening; the settlement outcome forced by console (`set_global_variable cwp_sh_settlement_months`).

## Leading power, power transition, peace dividend

Files: `cwp_sh_powers*` in journal_entries, scripted_buttons, scripted_effects, scripted_triggers; events `cwp_sh_lead`, `cwp_sh_pt`, `cwp_sh_world.2-3`.

- **Primacy** (`je_cwp_sh_leading_power`) opens for the weightiest country when `cwp_sh_is_leading_power` holds (yearly check). Three grand strategies, one at a time, five years between changes. Deep engagement scales with the number of protected countries (subjects, bloc members, defense pacts; capped at 15) and its price grows with the same number.
- Twist: when a protected country is attacked by a foreign state, the leader has six months to join the war or to send money, arms or military assistance by treaty (other goods, such as food, do not count). The JE only reads the war and treaty screens. A country attacked counts once in five years.
- **Power Transition** (`je_cwp_sh_power_transition`, contextless) opens when the second power weighs 70% of the first. Middle powers next to the challenger may hedge. A challenger that asserts itself below 85% faces a counterbalancing coalition penalty.
- **Peace dividend**: offered to major powers of the winning side when `je_cwp_cold_war` ends (both sides in a settlement). The army must really shrink by a quarter (`army_size`) within five years.
- `primacy_held` is recorded by the last page of the campaign, not by the entry.

## Reform and opening

Files: `cwp_sh_opening*`, events `cwp_sh_ro`. Opens as an offer for a sovereign country with 1% of the world's people and at most 25% of the first power's income per head (`cwp_sh_ro_candidate`). Where the reformers have won the struggle over the founder's line (`cwp_ls_`), the offer can come before the second half; the leader of the West is then the measure. It is exclusive with the developmental state template.

- The checklist is the button's `possible` block (literacy 60%, a market law, a trade or investment treaty with a country twice as rich, peace, legitimacy 50, solvency). The AI is steered through `cwp_je_ai_wants_law`.
- The only economic effect is `country_tech_spread_mult`, 5% to 25%, shrinking as the gap closes. There is **no growth bonus**. The best 20 years of any test game gave 2.2 times, so `miracle` will not appear until the economy branch finds what holds poor giants back.
- Twist: when income per head doubles, the middle class asks for rights. A promise is judged by the laws in force after five years; surveillance is paid for every week.
- `cwp_sh_giant_open` (global) is read by the left behind.

## The left behind, democratic backsliding

Files: `cwp_sh_backlash*`, events `cwp_sh_lb` and `cwp_sh_bs`, game rule `cwp_sh_pressures` (`common/game_rules/cwp_sh_rules.txt`: full, gentle = half the economic penalties, off).

- **The Left Behind** marks the three most industrial states (20 factory levels or more) of a rich major power. Wave 1 needs `cwp_sh_giant_open` and `economic_globalization`; wave 2 needs `autonomous_industrial_robots`. Each wave comes once per country. The -10% throughput is a **push by the mod**: the game doesn't produce this decline itself.
- Endings read the simulation: workplaces in the marked states, the trade law, tax and welfare laws with social security level 4.
- **Democratic Backsliding** follows one interest group leader (`cwp_sh_bs_leader`). It opens at 15% radicals with one more grievance, for a leader in opposition. Two years out of power after governing count as voted out. While that person governs, one shortcut a year is offered. Each gives legitimacy, and `cwp_sh_bs_hollow` grows with years in power times shortcuts, so after some years the shortcuts are all that holds the government up.
- No new political movement was added; the design's `movement_cwp_sovereigntist` can follow if the entry works.

## Ever closer union, after the plan

Files: `cwp_sh_union*`, `cwp_sh_after_plan.txt`, events `cwp_sh_eu` and `cwp_sh_ap`; hooks in `cwp_eur_integration.txt` and two dynamic country name files.

- `je_cwp_eur_communities` goes on after the common market: `cwp_eur_ec_stage` 3 (single market) and 4 (common currency), each by a treaty every parliament must ratify. A member may keep an opt-out from the currency. A federation needs 20 years of common currency, two thirds of the members and the largest one; only countries that voted for it are annexed. The federation keeps the largest member's tag and gets the name European Federation (Germany, France, Britain, Italy; any other tag keeps its own name).
- Twist: a member of the currency that defaults is everyone's problem. The largest solvent member pays with conditions, pays without, or lets it leave. The payment is real money (`add_treasury`).
- A federation is formed once: `cwp_sh_eu_federation_formed` hides the Schuman decision afterwards.
- Exit: a member with a left-behind region, a nationalist in power or a bitter rescue may hold a referendum (one every ten years).
- One default, one answer: `je_cwp_latam_debt_crisis` stays closed for a currency member while the union can still rescue it, and for a year after its rescue (`cwp_sh_eu_answers_for_debts`). It opens if the country leaves the currency, if no member can pay, if the union has spent its rescue on another member in the last five years, or if the country is still in default a year later. A member already in that entry is not rescued. Debt strain short of default does not open the entry either: every default passes through strain first, so the rescue would never be used.
- **Interest rates.** No country may reach zero (`interest-rates.md`, on the interest rate branch). With every other cut at once a superpower already stands at -0.95, so the currency's -0.04 is the only cut in the second half. Austerity cuts government wages by 10% instead, shared debt gives back the 20% of minting that the currency takes, and the new contract between generations collects 5% more tax. A new rescue ends the terms of an earlier one (`cwp_sh_eu_end_rescue_terms`), so austerity and shared debt never apply together.
- `cwp_sh_eu_needs_rescue` and `cwp_sh_eu_can_pay` also read the foreign debt crisis (`cwp_in_debt_crisis`; refusing one small loan does not count), the rescue restarts stopped foreign payments, and trading partners cannot offer a rescue loan (`cwp_rx2.5`) while the union answers for the debts.
- In the Balance of Power, the largest currency member carries the weight of all of them, and no longer counts for its military bloc.
- **After the Plan** (`je_cwp_sh_after_plan`) opens for a country whose communist state has fallen (`cwp_sh_ap_due`, set with `cwp_tr_fell`). It is about ownership; the political side is `je_cwp_eur_transition`. Cash auctions strengthen the Industrialists and make every law harder to pass, which is how partial reform gets stuck.

## Ageing, a warming world, the last page

Files: `cwp_sh_slow*`, events `cwp_sh_ag`, `cwp_sh_cl`, `cwp_sh_world.4`; six harvest conditions in `common/harvest_condition_types/00_harvest_condition_types.txt`.

- **The Ageing Society.** The game has no ages. `cwp_sh_age` is an index read from smoothed yearly population growth (step 0.5 less a fifth of the growth in percent, 0 to 0.6), kept for every country over two million from 1946. The entry opens at 32 with 10 million people. Yearly jumps beyond 6% are taken for annexations and ignored.
- Exits: ten years of an open migration law, two thirds of factory levels on programmable robots or better (`cwp_sh_ag_robot_factory` lists the methods: extend it when a robot method is added), or ten solvent years with both a pension law and graduated taxation (no pensions used to count too, which rewarded doing nothing).
- **A Warming World.** `cwp_sh_heat` starts at 0.6 degrees when a great power knows `economic_globalization` and rises by 0.021 a year times world pollution over its first reading. The heat stays on a country after its entry ends. Steps at 1.0 and 1.5 raise the chance of droughts, floods, heatwaves, wildfires, storms and torrential rains by a quarter each. Farms lose 1% for every 0.1 degree above 0.8, 10% at most.
- The accord is an event for all countries with the entry, proposed by a button once in ten years. When the UN voting design is built, move it there.
- **The last page** (`cwp_sh_world.4`) shows to human players from June 2045. It tells the century from the recorded endings, names the order left behind, says what became of our own country and which goals it met, and records the endings of entries still open. It decides nothing.

## What fills the decades: the entries of the second sprint

One file code per entry (`cwp_sh_<code>*`), one commit or short run each, and each can be left out alone. All openers ask conditions, roll 35% a year, and cap the number of AI countries by counting a flag. Each yearly effect starts by clearing flags that a won revolution inherited without the entry.

| Code | Entry | Opens for | How it is played |
|---|---|---|---|
| gl | Goals for the Century | players, by event or decision | choose up to three of eight goals; the last page says which were met |
| gr | The Green Movement | a country with many reactors, dams or factories; the New Left's environmental ending helps | meet the demand, found a ministry, clear the camps, or let the Greens govern |
| sb | State Building | a poor country after a civil war, a break-up, or in lasting turmoil | strongmen, own officials or a protector keep the peace |
| dd | The Demographic Dividend | a young, still rural country | move people off the land within 20 years, or face an uprising |
| ai | The Artificial Intelligence Race | great powers and rich countries | choose a policy before the path (plateau, gradual, concentrated, transformative) is known |
| mp | Middle Power Diplomacy | strong or rich countries below the top two | mediate, found a group, or keep to an ally |
| td | Technology Denial | a rival of the chip leader | national champions or third countries; minerals event for mining states |
| ao | Life after Oil | states that live on oil | factories, or a fund paid into for 180 months |
| np | The National Project | rich or great countries with little debt | fusion plant, sea wall or maglev |
| ce | Climate Engineering | a major power with aircraft and `climate_engineering`, at 1.3 degrees | cools the planet alone; stopping at once causes a termination shock |
| dr | debt relief (events only) | a debtor in `je_cwp_latam_debt_crisis` | one of the three poles takes over part of the debt |

Facts that are not obvious from the files:

- **Pushes by the mod**, not produced by the simulation: the four AI paths' throughput and innovation modifiers, the spread penalty of technology denial, and the farm losses of a termination shock.
- **AI race:** the path is drawn once per world (`cwp_sh_ai_path`) and revealed later (`cwp_sh_ai_known`). Texts must not give it away before.
- **Heat is conserved:** climate engineering takes 0.10 degrees a year out of `cwp_sh_heat` into `cwp_sh_ce_mask` (0.80 at most). Every way out puts it back: 0.10 a year in a wind-down, 0.25 a year through `cwp_sh_ce_shock` after a sudden stop. Never remove the mask without one of the two.
- **AI countries and climate engineering:** the world draws one willing country a year at 5% from 1.6 degrees. A paper simulation with the technology about 2036 gives a start in 35 to 40% of runs.
- **Hooks for others:** `cwp_sh_haven` (a country where armed groups find refuge) is written by State Building and read by nothing yet; it is meant for the terrorism content. `cwp_sh_dd_other_strategy` keeps the dividend away while a rival development entry runs.
- **Last page:** it reads `cwp_record_ending` flags. The union it names is kept by `cwp_sh_page_keep_union` in `cwp_frag.txt`. A country's own sentences form one paragraph, opened only if `cwp_sh_page_has_own` holds: extend that trigger with every new line.
- Fusion odds stand twice: in `cwp_sh_np_monthly` and, for the texts, in `cwp_sh_np_odds_*`.

Console, in a late save: `effect cwp_sh_gl_start = yes`, `cwp_sh_gr_start`, `cwp_sh_sb_try_open` (first `set_variable = cwp_sh_sb_scar`), `cwp_sh_dd_yearly`, `cwp_sh_ai_world_yearly` then `cwp_sh_ai_try_open` and `cwp_sh_ai_reveal`, `cwp_sh_mp_try_open`, `cwp_sh_td_find_leader` then `cwp_sh_td_try_open`, `cwp_sh_ao_yearly`, `cwp_sh_np_start = { KIND = 1 }`, `cwp_sh_dr_try_offer`, `cwp_sh_ce_world_yearly`. Openers roll 35%, so repeat them.

A launch must show: `order_by = relations:root` in `ordered_country` (sb, dr); `take_on_scaled_debt` outside a treaty (dr); `any_scope_treaty` inside a counted `any_country` (mp); `random` and `random_country` in an on_action without a scope (ai, ce); whether a won revolution inherits variables; that the conclusion texts still name the right project after cleanup (np).

## What ignoring an entry costs

Uses the shared `cwp_neglect` counter ([je-neglect.md](je-neglect.md)); each cost doubles after another year and triples after two.

- **Backsliding:** the politician is in opposition, radicals are at 8% or more, and there is neither a cordon nor a listening tour. After a year legitimacy falls and the politician's interest group grows (`cwp_sh_bs_grow_party`), so ignoring it tends to put it in power. The twelve-year good ending also needs the cordon or fewer than 15% radicals.
- **Power transition:** the leader has chosen neither engagement nor containment, and the challenger is at 75% or more. After two years influence passes from one to the other. A standoff costs both powers for ten years, and is not declared while the two are in accord.
- **Ageing:** no pension law, no open door (nor either being enacted) and robots in under a third of factories. After two years, poverty in old age. With a pension law the pensions are the cost.
- **Climate:** from 1.0 degrees, with no adaptation, no accord and under half clean power. After two years, infrastructure and legitimacy fall.

## What a test launch must check

1. Load log: `add = pollution_generation` and `game_date >= 2045.6.1` have little or no vanilla precedent in this form.
2. From a late save, in the console: `effect cwp_sh_ro_try_offer = yes`, `effect cwp_sh_lb_try_open = yes`, `effect cwp_sh_bs_try_open = yes`, `effect cwp_sh_lead_try_open = yes`, `effect cwp_sh_show_last_page = yes`; check the entry, the status lines, the buttons and the map colors.
3. Whether the state penalty of the left behind reads as state modifiers in the state panel.
4. An observer run past 1991, with the time per year measured: the yearly pass loops over every state once (`cwp_sh_world_pollution`).

5. The `_reason` text of Democratic Backsliding, Power Transition, The Ageing Society and A Warming World, one sentence longer each, still fits the panel.
6. How often the AI pays the four neglect costs, and whether backsliding still lands inside its outcome targets.
7. Whether `is_diplomatic_play_initiator` and `is_diplomatic_play_target` stay true during the war itself: the attacked ally and the end of biding one's time depend on it.
8. The World Order page and the map with a currency union inside a military bloc.

An independent review read the whole branch once and its findings were fixed. Nothing here has been run in the game yet.
