# Communist states and their blocs: the decline of the Soviet bloc as one line

Prefix `cwp_ebloc_`, event namespace `cwp_ebloc`. **Rule (2 Dec 2026):** outcomes come from the game's systems, entries only track and steer them. No tag, date or named person decides anything; the GDR is the one exception, because Germany has its own entries ([germany.md](germany.md)).

**The line:** succession -> crisis (can return) -> stagnation -> reform course -> renewal, putsch or the fall of communist rule. The breakup of a union belongs to `cwp_frag_*`, coups to the coup system. All four entries share one status hover (`cwp_ebloc_line_tt`).

## Entries

| JE | Opens when | Endings (shares: `outcome-targets.tsv`) |
|---|---|---|
| `je_cwp_ebloc_succession` | a leader of five years or more has gone, or the ruler is 72 | thaw, collective, hardline; hidden: lapsed (10 years, or 5 under an old ruler), void. Thaw and collective give +15% enactment and +300 AI weight for `law_single_party_state` |
| `je_cwp_ebloc_bloc_crisis` | script, monthly: see below | crushed, left_bloc, terms, goulash, order, stalled, void |
| `je_cwp_ebloc_stagnation` | a command economy whose living standards trailed the West's three years running, or that fell behind it for 15 years | reformed (+2), decay (-1 with debt or low legitimacy), stalled (120 months), abandoned (plan or communist rule gone) |
| `je_cwp_ebloc_perestroika` | history and pressure in a party-state, no succession or stagnation open | renewal, putsch_won, putsch_failed, communism_falls, stalled (120 months without renewal, and universal suffrage not being enacted), void |

## The crisis of party rule

**Unrest** (`cwp_ebloc_unrest_value`) adds up the support of every movement with radicalism 0.25 or more, except communist ones and those of the national question (`cwp_ebloc_is_national_question_movement`: cultural and religious minorities, minority rights, Muslim nationalist and pan-national movements). In the 1958 save no single listed movement carried a crisis while anger was spread over many. **Threshold** (`cwp_ebloc_crisis_threshold`): 20%; -5 each if the overlord denounced the cult, we signed Helsinki, or an ally left or was tolerated in the last 5 years (`cwp_ebloc_precedent_var`); -10 if it renounced intervention; +5 if it sent troops in the last 10 years (`cwp_ebloc_tanks_var`); never below 10%. The domino of 1989 follows from the rule. `cwp_ebloc_signed_helsinki` reads today's `cwp_eur_helsinki`; when `cwp_eur_helsinki_strong` exists, switch it there.

| Door (first that holds) | Condition |
|---|---|
| reform | a satellite under reformers with free speech or assembly, while its overlord censors or outlaws dissent |
| workers | living standards 1.0 below the peak of the last five years, and unions at 10% clout or price rises in force |
| street | unrest at the threshold, and radicals 5% or legitimacy under 50 |

- `cwp_ebloc_open_crisis = { DOOR = x }` adds the entry; it has no `possible`, so it can be added again. Cooldown 10 years, 5 after `stalled`. Not in a multi-party democracy, not during a takeover, not in the GDR while a German entry tells its story.
- The government chooses once (`.10`): reform, hold the line, or fill the shops (goulash then needs living standards 0.5 above the start of the crisis, `cwp_ebloc_crisis_sol_goal`). Terms, goulash and order need 12 months; the overlord's troops and leaving the bloc end it at once.
- Fallen living standards without organized workers can bring a price rise (`.21`); letting it stand opens the workers' door.

| JE | Who gets it | Opens when | Ends when |
|---|---|---|---|
| `je_cwp_ebloc_succession` | any communist state | a leader who held office five years or more has gone (yearly tracking), or the ruler is 72 or older | One of three endings: denunciation of the cult (the button, plus a repressive law gone or the Thaw allowed, with the intelligentsia content); collective leadership (two years, no IG above 35% clout, legitimacy 50); or a hardline restoration. The first two modifiers (`cwp_ebloc_destalinized`, `cwp_ebloc_collective_rule`, 10 years) give +15% enactment success for `law_single_party_state` and +300 AI enact weight (in the law's `ai_enact_weight_modifier`), so personal rule (`gov_soviet_dictatorship`) usually gives way to party rule after a party-led succession, but nothing forces it (Jack, 19 Dec 2026, outcome odds). It lapses ten years after the transfer of power and can return after 15 years. Opened by age with the ruler still in office five years later, it lapses without a cooldown, and that ruler cannot reopen it by age |
| `je_cwp_ebloc_bloc_crisis` | any communist subject of a communist overlord | radicals reach 15% and an opposition movement 20%. The movement threshold drops to 15% after the overlord denounced the cult, or after a Helsinki Final Act | it is no longer a subject (the game's independence mechanics); the overlord's troops crush it; order is restored after holding the line; the overlord accepts its reforms; or goulash communism |
| `je_cwp_ebloc_labour_unrest` | any communist state | radicals 10%, unions 10% clout, an opposition movement 15% | an accord with a registered free union; the strikes end without concessions; the overlord crushes it; or it is no longer a subject |
| `je_cwp_ebloc_stagnation` | any communist command economy | for three years running, living standards have not risen or have risen less than the western camp leader's, with peasants under 40% of the people (yearly tracking) | living standards rise by 1.5 (native bar on `average_sol`), or fall below the start for two years with debt or low legitimacy |
| `je_cwp_ebloc_perestroika` | any communist state | history and pressure (see "When the reform course opens") | renewal (laws on speech, religion, ownership and universal suffrage, with legitimacy 50), or a hardline coup that the worldwide coup system decides (see below); closes quietly when the state is no longer communist, unless renewal holds that tick or a coup is under way |
**The overlord answers** (`cwp_ebloc.11`, 30 days later) when a subject takes the reform course, declares neutrality, or has 35% unrest whatever it chose. Subjects queue on `cwp_ebloc_crisis_targets`. *Troops* prevail with legitimacy 30, no war and an Armed Forces that approves, otherwise liberty desire +50; they cost 20 relations with the western leader. `cwp_ebloc_tanks_shock` (global, 5 years) keeps the AI from declaring neutrality. A rising crushed in the GDR has the same effects (`cwp_ebloc_tanks_have_rolled`). *Tolerating* sets the precedent. Independence itself comes from the game's subject mechanics, never from script.

## Doctrine

`cwp_ebloc_limited_sovereignty` (claimed after an intervention, `.13`) and `cwp_ebloc_intervention_renounced` exclude each other; read these triggers, not the variables. Renouncing is a decision, open with a reform course, an ally in crisis, 50% debt or a war lost, and is final. The AI counts debt only under a reformer or after stagnation ended in decay or `stalled`. It ends the guarantee of the GDR too.

## When the reform course opens

- **History** (none can hold at game start, each needs a journal entry to have run): a succession in which a new leadership took over (permanent `cwp_ebloc_succession_settled_var`, set by `cwp_ebloc_end_succession`; the timed cooldown stays for the succession's own re-opening), or stagnation ended in decay, reform or without a turn (`stalled`).
- **Pressure**, any of: a reformer ruler (`cwp_ebloc_reformer_ruler`); a powerful governing IG led by a reform-ideology leader (`cwp_ebloc_reform_led_government`); a sustained decline against the western camp leader (`cwp_cw_west_leader`) on three five-year reviews in a row, so the 1946 baseline cannot set it before about 1961 (`cwp_ebloc_fell_behind_var`; a command economy goes through stagnation first); stagnation ended in decay or `stalled`; a ruler under 60 after an economic reform.
- **Falling behind** (`cwp_ebloc_on_actions.txt`): every five years a communist state compares its GDP per capita as a share of the western leader's (`country_gdp_per_capita`) and its living-standards gap with the last review. A review counts as a decline only if the share (while behind) fell by 5% or more of its value, or the gap widened by 1 or more; three declining reviews in a row (`cwp_ebloc_behind_checks`) set the marker for six years, and any review without a decline clears both.
- **Change of western leader:** the stored rival snapshot (`cwp_ebloc_rival_country`), its yearly rise, the review baselines, the decline count and the fell-behind marker are reset, so nothing compares two different countries.
- **Relative stagnation:** a year counts toward stagnation when living standards did not rise or rose less than the western leader's that year (with no western leader: strict non-increase), and peasants are under 40% of the people (23 Dec 2026, untested in game). Without the peasant line the entry opened in 1949-53 in eight observer runs of nine; replayed on the same runs with it, in 1968-84 in eight of nine.
- **Succession by age:** lapses after five years if the old ruler is still in office, with no cooldown and no settled marker; the ruler gets `cwp_ebloc_succession_outlasted_var` so age cannot reopen it, while his departure still opens it through the leader tracking.

## Interest groups (Jack, 2 Dec 2026)

The Bureaucratic Apparatus (`ig_bureaucrats`) is the nomenklatura and the party-state bureaucracy.
- **It gains from** backing the apparatus in a succession, a hardline restoration, normalization, plan coordination and a successful putsch.
- **It loses from** the denunciation of the cult, enterprise reform, promoting younger cadres and a defeated putsch.
- **Its displeasure or clout** can carry a putsch alongside the army.

Educated Professionals (`ig_intelligentsia`) appear only as pressure from below.

`ig_bureaucrats` is a mod IG with no `interest_group_ig_bureaucrats_approval_add` type, so its approval moves through IG-scoped modifiers (`cwp_ebloc_apparatus_pleased/_angered`).

## Shared templates (hooks, not our own mechanics)

- **Asia's `cwp_tmpl_` templates** (`docs/agents/areas/cold-war-templates.md` on `feat/asia-generalize`): communist states with a capital in Europe get `cwp_tmpl_<cs|na|sr|er>_flavor_ebloc` (communist schism, non-aligned leader, secessionist region, emergency rule), set yearly and removed if the state stops being communist. Loc: `cwp_ebloc_tmpl_<code>_<title|reason|open_t|open_d>`. These replace our own Tito-Stalin split, non-aligned conference, republic release and martial law; the crisis is the lead-in to emergency rule. The schism template does its own relations drop.
- **Europe's transition to democracy** (`je_cwp_eur_transition`, opens for any post-communist state; `docs/agents/areas/western-europe.md`, "Hook"): a formerly communist state with a European capital or bloc history (`cwp_ebloc_was_bloc_var`) whose regime has fallen gets `cwp_tr_flavor_ebloc`. Our entries in Europe's selectors read it; loc `cwp_ebloc_tr_title`, `cwp_ebloc_tr_reason`. This branch sits on top of `feat/western-europe` and must land after it.
- **USA/Africa's proxy war** (`je_cwp_afr_proxy_war` on `feat/content-usa-afr`; contract in `docs/agents/areas/usa-africa.md`, "Proxy war: shared entry and flavor contract"): a government at war with its own rebels while a camp intervenes. It replaces our client-war entry. Communist states with a European capital get `cwp_proxy_war_flavor_ebloc` in the same yearly block; loc `cwp_ebloc_proxy_war_title`/`_reason` (the open event uses their generic fallback). Their selector (`cwp_proxy_flavor.txt`) is theirs; we do not edit it.
- **Worldwide coup system** (`docs/agents/areas/coups.md`, flavor contract v2): communist states with a European capital get `cwp_coup_flavor_ebloc` in the same yearly block, and our block in `cwp_coup_flavor.txt` reads it; loc `cwp_ebloc_coup_` plus `_1/_2/_4/_5` `_t/_d`. Communist states are excluded from domestic and sponsored plots by the coup system's own rule, so the text shows only for plots started directly, such as the reform-course coup below, and then only `_2`, `_4` and `_5` (`ip4_coup.1` re-checks the plot gate, so `_1` never shows for a communist state; the contract still requires the key). **Reform-course coup:** in a party-state (`cwp_ebloc_is_party_state`: one-party state or council republic) at peace, when the government's legitimacy is under 40, the army or the apparatus disapproves (approval -5 or lower) and speech or assembly has been freed (an election law alone does not count), `je_cwp_ebloc_perestroika` starts a plot on a 6% monthly roll through `create_coup_from_character`, led by the strongest officer who meets the coup system's own `cwp_coup_is_plotter_candidate`. If none qualifies, nothing happens. The coup system's bar and roll decide the result. Our hooks on `cwp_coup_on_succeeded` / `cwp_coup_on_failed` record it for the entry. They accept any coup while the plot marker `cwp_ebloc_putsch_var` is set, which in practice is ours. A plot that ends without a coup (abandoned or aborted, no hook) clears the marker on the entry's next monthly pulse. This replaces event .62, which decided the putsch by a clout check. Universal suffrage shares a law group with the single-party state, so the putsch window runs from glasnost (speech or assembly freed) until elections are enacted. The party-state test also gates the entry itself: before 10 Dec 2026 a communist ruler in a multi-party democracy opened it, and the putsch fired at once in Iceland, West Germany and Malawi in the 1991 AAR run (11 of 36 matched coups).

## Check in game

- Console: `event cwp_ebloc.90` (street), `.91` (workers), `.92` (reform; a subject), `.93` stagnation, `.94` reform course.
- The crisis opens a second time after its cooldown; its title changes with the door; the hover ticks; the unrest tooltip matches the numbers.
- An observer run to 1991: how often each door opens, and the ending shares. All thresholds are first guesses.

## AI exit gate

`cwp_ai_plan_holds` (AI only, `fix/ai-command-economy-exit`, ai.md item 23) keeps a planned communist party-state in the command economy until a path opens. It reads `je_cwp_ebloc_perestroika`, `cwp_ebloc_reform_led_government`, `cwp_ebloc_fell_behind_var`, `je_cwp_ebloc_stagnation`, `cwp_ebloc_stagnation_months_value`, `cwp_ebloc_stagnation_decay`, `cwp_ebloc_opposition_movement`, `cwp_cw_is_communist_state` (overlord) and `cwp_tmpl_cs_independent_line`; it writes `cwp_ai_plan_*` variables, one modifier (`cwp_ai_plan_reform_course`, no effect) and posts notifications.

Since 11 Dec a reform agent (a reform-current ruler, or `je_cwp_ebloc_perestroika` carried by a ruler not committed to the plan or by a powerful governing IG led by a reformer) opens the exit on its own at half weight, and the exit posts world-wide notices (ai.md item 23). Stagnation alone does not open it, and the fell-behind marker counts as stagnation, not as an agent: a reform course opened only by the decline under a committed ruler keeps the plan. The renewal outcome's ownership law is left to the AI, so the gate is what lets a carried course reach it; a council republic stays a party-state under universal suffrage (only `law_single_party_state` gives way to suffrage), so for the USSR the gate still applies after elections.

**No grind buttons (2026-12-18).** *Accelerate Growth* is a standing stance (`cwp_stance_ebloc_acceleration`, cost_m): the +5% throughput holds with no duration, the price renews from the perestroika JE's pulse, it lapses when the economic law no longer fits or in default, and every outcome ends it. *Reform the Enterprises* is once per stagnation entry (`cwp_ebloc_kosygin_done` on the JE); the 60-month cooldown is gone. Outcomes end the acceleration stance only if it was adopted, so no lockout is set otherwise.
