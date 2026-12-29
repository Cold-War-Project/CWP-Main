# Area notes: scripted mass migrations (`cwp_mig_`)

Built 18 December 2026 from a judged spec (two independent plans and a judge) and Jack's rulings of the same day, then revised the same day after two independent reviews (review-fixes). **Nothing here has been run in game.** Files:

| File | Holds |
|---|---|
| `common/scripted_effects/cwp_mig_effects.txt` | variable contract (header), ledger, flow start/step/stop, destination picker, the steady flight (`cwp_mig_drain`), the four hooks, event option effects, the EXCEPTIONS section (every tag and state key of the system, each behind a switch; the general code tests no tag) |
| `common/scripted_triggers/cwp_mig_triggers.txt` | citizenship and border triggers, the pop filter `cwp_mig_pop_matches`, host and kin tests |
| `common/script_values/cwp_mig_values.txt` | caps, turmoil thresholds, the host score |
| `common/on_actions/cwp_mig_on_actions.txt` | chains only, onto start, monthly pulse, owner change, state created, formed, revolution, civil war won, release |
| `common/static_modifiers/cwp_mig_modifiers.txt` | nine modifiers (money only in `cwp_mig_resettlement_cost`) |
| `common/history/global/cwp_mig_start_1946.txt` | start flags for Istria, Sakhalin, East Prussia (East Prussia's former owner is set under its switch by `cwp_mig_start_flags`; `c:GER` does not exist at the start) |
| `events/cwp_mig/cwp_mig_events.txt` | `cwp_mig.1`-`.4`, the hidden follow-up `.5` (runs `.4` option a outside the popup tooltip dry run) and the hidden debug events `.90`-`.96` |
| `localization/english/cwp/migration/cwp_mig_l_english.yml` | event, tooltip and modifier text |

## Rule and the owner's ruling

The simulation decides, with a ladder of monthly shares (below) that a hook starts and a state steps. Jack, 18 Dec 2026, on the early cases: **"Build a general system where possible, but where things get a little spicy, the closer to 1946 they are, ask me for an exception... the top two definitely need a little bit of scripting."** The top two are India and the settler exits of the early decolonizations. Hooks 3 and 4 stay general, apart from the start-flag cases and Taiwan. Each exception is a named case in the `EXCEPTIONS` section of the effects file and is listed below with its switch.

## The mechanism

A **flow** sits on a sending state: kind (1 exchange, 2 settlers, 3 flight, 4 expulsion), pop filter mode, rung 1-9, months left, destination country and, each month, a destination state. Every month `move_partial_pop` moves the share of the rung from matching pops of that state. The share is the share of what is still there, so the total leaving after n months is 1-(1-r)^n:

| rung | r a month | 6 mo | 12 mo | 24 mo |
|---|---|---|---|---|
| 1 | 0.01 | 6% | 11% | 21% |
| 2 | 0.02 | 11% | 22% | 38% |
| 3 | 0.03 | 17% | 31% | 52% |
| 4 | 0.05 | 26% | 46% | 71% |
| 5 | 0.07 | 35% | 58% | 82% |
| 6 | 0.10 | 47% | 72% | 92% |
| 7 | 0.13 | 57% | 81% | |
| 8 | 0.20 | 74% | 93% | |
| 9 | 0.27 | 85% | 98% | |

Caps: 30 sender states at once (`global_var:cwp_mig_active`, recounted monthly); a hook starts only while the count leaves room for its batch (14, 22, 24: `cwp_mig_values.txt`), otherwise it waits for the next month. At most 8 sender states per side. No per-pop variables, no lists.

**Ledger.** Each state stores its last owner (`cwp_mig_owner`). On a change `cwp_mig_prev` (24 months) and `cwp_mig_fresh` (6 months) are set, and a new country that has never been seen gets `cwp_mig_born` (kept until hook 1 runs, so a full flow cap only delays it) and `cwp_mig_origin`; a released country gets only those two (not `cwp_mig_seen`, which would stop the ledger from setting them). A monthly sweep covers the case that `create_country` or `set_state_owner` does not fire `on_state_owner_change`, and gives a state with no ledger entry (a split state, also chained from `on_state_created`) an owner entry; if its owner has `cwp_mig_origin` it counts as a fresh state with that origin as `cwp_mig_prev`.

**Hooks.**

1. *Partition exchange.* A country with `cwp_mig_born`. Origin: `cwp_partition_successor`, else `cwp_mig_origin`. Line: different state religion (mode 2), else no shared primary culture (mode 1), else no flow (Korea and Vietnam end here). Tension per sender state: +1 turmoil 0.20, +1 war or partition violence, +1 a tracked partition; 0 means no flow, 1 rung 3, 2 rung 4, 3 rung 6, all 12 months. Senders: states with a 5% wrong-side group, top 8; O's side only states next to N.
2. *Settlers at independence.* A country with `cwp_former_colony`, not a subject, a living metropole, one month after the marker appears. Settler cultures are the metropole's primary cultures that are not primary in the colony and number at least 20,000 there; states where they are 3% or more, top 8. War of independence rung 5 x 12, otherwise rung 2 x 30; +1 turmoil 0.15, +1 exclusionary citizenship, -1 multicultural.
3. *Flight from a takeover.* A country that becomes communist (`cwp_cw_is_communist_state`), or wins a civil war as one, opens a 120-month window; the 1946 communists open it at start (Russia, Yugoslavia and Albania have closed borders, so in practice the East German, North Korean, Dai-Han and Chinese windows run). Phase A: elites of the largest primary culture leave the capital and five most populous states for the best host, rung 4 x 12 (+1 at turmoil 0.10). Phase B from month 4: the steady flight (`cwp_mig_drain`), once a quarter a share of the refugee culture in every state, to a random homeland state of the host (any incorporated state if it has none): 0.3% to a kin host (about 1.2% a year), 0.1% to any other, falling to 0.03% and 0.005% when the origin has more than 6 and 20 times the host's people (2 times for a kin host). It outlasts the window while the GDR has `cwp_tg_republikflucht`. The window ends when the origin or the host closes its border (law or the Wall), or the host score drops to 0. Path 3c (`cwp_mig_flight_by_state`): a state that passes to a communist owner from a non-communist one sends the elites of its largest primary culture to the old owner, rung 4 x 12, war allowed, at most 8 states per old owner in 12 months (the counter `cwp_mig_3c_n` counts flows that started and expires). The window closes when the regime falls (`cwp_mig_was_communist` removed: the window and phase B stop at once); running flows stop when the host score drops to 0.
4. *Expulsion after a border change.* A state with `cwp_mig_fresh` or the start flag, a minority of 8% and 20,000, a kin state (previous owner, enemy, truce or recent defeat), and an owner with exclusionary citizenship. One `cwp_mig.4` per (owner, kin state): expel (rung 5 harsh, 4 otherwise, +1 turmoil 0.15, 10 months) or keep. The batch is marked with the owner's round number (`cwp_mig_listed` = `cwp_mig_round`); either option acts only on its own round and then removes the mark. A country that ran hook 1 is skipped by hook 4 for 60 months (`cwp_mig_h1_cd`; `cwp_mig_part_done` stays permanent for hook 1 only). A state covered by an active exception (`cwp_mig_exc_covered`, Sakhalin) is never picked by hook 4. With no recorded former owner (a start flag with the Kaliningrad switch off) any country whose primary culture is the minority's is the kin state.

**Host score** (hook 3): +2 for a primary culture match, +1 for an opposite-camp host with a 1% kin community, +1 for any opposite-camp host that is no subject or borders the origin, plus 0.01 per point of `average_sol` so the best-off of equal hosts wins (Jack's ruling 4: asylum without a kin community, which covers Hong Kong, Cuba and the boat people with no exception), +1 for open migration law. The host also needs higher `average_sol` than the origin, open borders and no war with the origin.

**Hook 2 and Algeria.** The ALD marker `cwp_mig_exc_settler` is set where the country is first noticed (ledger, release, hooks 1 and 2), not in hook 1. Hook 2 defers (does not mark `cwp_mig_settler_done`) while a marked country has no living origin.

**Mode 2** (a different state religion) moves pops whose religion is the destination's state religion or the flow's explicit second religion, not every religion with a shared heritage trait.

**Events.** All four are popups; the effects clear `cwp_mig_ev_*` before setting them and each event's `after` block clears them again. `.1` exchange (to each sending government; guarantee lowers the Bengal-type flows one rung, or let it run), `.2` settler property (to the new state), `.3` arrivals (to the receiver, at most every 12 months: resettle, leave, or for hook 3 screen), `.4` a minority after a border change (expel or keep). Every option has an `ai_chance`. Money appears only in `.3.a` (`cwp_mig_resettlement_cost`, multiplier `cwp_cost_s`). `.2.b` (take over settler holdings) costs relations with the metropole (-20) and a 24-month decaying `cwp_mig_settlers_lost` (`state_construction_mult` -10%) on the states the settlers leave, besides the +5 legitimacy.

## Exceptions (Jack, 18 Dec 2026, with the rulings built in)

| Case | What it does | Switch |
|---|---|---|
| EXC-1a India | `cwp_mig_exc_hook1_dispatch` runs `cwp_mig_exc_india` in place of the general flows when the hook-1 pair is PAK born from HND: Punjab hindus and sikhs rung 9 x 6, Sindh hindus 7 x 12, East Bengal hindus 2 x 18, West Bengal muslims 2 x 7, Delhi muslims 7 x 6, Hill Punjab muslims 9 x 6; about 14.5M in all (14-18M historically). A guarantee lowers only the two Bengal rows | `cwp_mig_exc_india`, ON at start |
| EXC-1b Palestine | hook 1 skips any pair with ISR | `cwp_mig_exc_palestine`, **OFF** (0). Owned by the Israel thread and Jack |
| EXC-2a Algeria | ALD (no `cwp_metropole`) runs hook 2 with the ledger origin FRA as metropole: `cu:french` and (Jack's ruling 6) `cu:sephardic`, rung 9 x 7; hook 1 skips ALD (marker `cwp_mig_exc_settler`). Harkis are not modelled | `cwp_mig_exc_algeria`, ON at start |
| EXC-2b Indonesia | IDS to NET, `cu:dutch`, 36 months, rung from the share needed to move 300,000 | `cwp_mig_exc_indonesia`, ON at start |
| EXC-2c Portuguese Africa | OVM, MKU, GNB to POR, `cu:portuguese`, rung 8 x 10, war or not | `cwp_mig_exc_portuguese_africa`, ON at start |
| EXC-3 Taiwan | path 3c uses rung 6 (not 4) and Formosa as the destination when the old owner still holds `STATE_FORMOSA`; once, when that owner loses the state that was its capital, the owner is marked `cwp_mig_tw_pending` and, as soon as there is room (outside the cap of the 3c counter), soldiers, officers and bureaucrats (mode 7) leave its eight most populous mainland states for Formosa, rung 6 x 12. The capital is remembered by a state variable `cwp_mig_was_cap`, refreshed monthly | `cwp_mig_exc_taiwan`, ON at start |
| EXC-4a Sakhalin | the start flag on `STATE_SAKHALIN` (marked `cwp_mig_exc_covered`) starts the japanese flow rung 9 x 24 to Japan before the hooks each month, with no keep option, no event and no expel cooldown for the sender | `cwp_mig_exc_sakhalin`, ON at start |
| EXC-4b Kaliningrad | the former owner (so the kin state) of `STATE_EAST_PRUSSIA` is DDR when it exists (the Soviet zone), recorded by `cwp_mig_start_flags`; with the switch off none is recorded and the general kin search applies | `cwp_mig_exc_kaliningrad_ddr`, ON at start |

All switches are global variables set in `cwp_mig_on_start` (`cwp_mig_exc_palestine` to 0). Hook 1's Palestine hold, the India dispatch, the Algeria marker, the settler second culture and size, the Taiwan destination, rung, check, ledger and army, and the Sakhalin start are effects of the EXCEPTIONS section that the general code calls; each tests its switch. The start flags (`cwp_mig_start_changed`, `cwp_mig_prev`) are recorded facts about a pre-1946 change of sovereignty, in the manner of `add_homeland`. Inclusion test: the 1944 owner differs, a culture of at least 8% and 20,000 people is present, and it is primary in the former owner. Istria (italian 107k), Sakhalin (japanese 294k) and East Prussia (north_german 107k) pass.

**Skipped in v1 (Jack's ruling 5):** Hungary 1956 and Iran 1979. They are not communist takeovers and the mod has no general "revolution" signal; they would need the regime-change thread's marker.

## Unknowns to check in game

1. `move_partial_pop` across countries (no same-country-only example is in the mod). Test (observer: `tag TAG` first, else the event runs on the player country): `event cwp_mig.95 TAG` starts a 3-month kind-4 test flow (5% a month of the capital's primary culture to the largest neighbour) and turns detector logging on; it logs FLOW NOT STARTED when the cap or an existing flow stops it. Staging 18 Dec: cross-country `move_partial_pop` works (Israel's `.83`); the first `.95` was kind 3 and was ended at the first step by the host-score test, and the start effect hung on `on_game_started_after_lobby` (now `on_game_started`, plus a once-only start in the monthly effect for older saves). Also unverified: `on_state_created` with Root = state (as the Palestine names file assumes), `owner.var:` in a value, `popup = yes` without `days`. Fallback in `cwp_mig_flow_step`: `create_pop` at the destination plus `kill_population_in_state` at the origin.
2. `on_state_owner_change` for `create_country` and `set_state_owner`: the monthly sweep covers it; confirm with `cwp_mig.94`.
3. State access and `?=` on `s:KEY.region_state:TAG` in `common/history/global`; `cwp_mig_on_start` repeats the start flags if it fails.
4. A culture, religion or state stored in a variable and read back with `var:x = { save_scope_as }` (flow record, `cwp_mig_dest_s`). Fallback: store the key and resolve it.
5. `ordered_primary_culture` and `ordered_scope_culture` with `order_by = "scope:x.culture_percent_country(this)"` (same pattern as the state version in vanilla's Russian civil war). Fallback: `random_primary_culture`.
6. PAK's own religion (mode 2 now compares religions, not heritage traits); EXC-1a names religions, so it does not depend on it.
7. The `average_sol > scope:x.average_sol` comparison in `ordered_country` and the turmoil scale (thresholds are in `cwp_mig_values.txt`).
8. Whether `has_modifier` on a state still removes cleanly after `is_decaying`; whether a second `add_modifier` after expiry behaves.
9. Tuning from an observer run 1946-65: India total 14-18M, France about +0.9M after Algeria, Portugal after Africa, Istria, Sakhalin, hosts' unemployment, the DDR window against 1949-61.
10. Proxies: hook 1's "receiver gets `.3` when 100,000 or more are scheduled" is a sender state of 300,000 people or more; hook 3 and 4 pick the most populous primary culture.

## For other threads

- **Israel thread:** `cwp_mig_flow_start` (modes 4 and 5) is callable; set `global_var:cwp_mig_exc_palestine` to 1 only with Jack's ruling. Sephardi of Algeria are covered by EXC-2a.
- **Germany thread:** `cwp_mig_effects.txt` reads the modifiers `cwp_tg_republikflucht` (keeps the steady flight going after the 120-month window) and `cwp_tg_wall` (stops it). Keep both names, or change them here too.
- **History thread:** Hungary's German minority, Indonesian `dutch` (943k, probably too high), Angolan `portuguese` (51k, probably too low).
- **Debug:** `set_global_variable = cwp_mig_debug` makes the hooks log. Console: `event cwp_mig.90 TAG` (hook 1) to `.93` (hook 4), `.94` all flows, `.95` test flow, `.96` run the India exception on PAK.

Follow-up after the re-check (18 Dec): options a/b of `cwp_mig.4` read the round's own `cwp_mig_r_kin` / `cwp_mig_r_cu` (not the `cwp_mig_ev_*` inputs another popup can clear). Open, in-game check: if `on_country_formed` fires on `create_country`, it marks the new country `cwp_mig_seen` and hook 1 never runs for it (check with `cwp_mig.94` after the India split).

## Phase B emptied East Germany (24 Dec 2026, run 5a096d598, saves of January 1950 and February 1958)

Phase B used `create_mass_migration` every quarter. The engine runs each wave for 12 months (`MASS_MIGRATION_DURATION_MONTHS`) at up to 1.5% of a state a week, and script passes its 48-month cooldown, so up to four ran at once: the 1958 save lists ten waves of `north_german` from the GDR that ended between February 1954 and October 1956, three months apart. The GDR fell from 16.5 to 8.0 million by April 1957, then stayed level (8.07 in February 1958) once the window had closed, although `cwp_tg_republikflucht` and `cwp_tg_refugees` were still on: those two change migration inside one market only, and the two states have separate markets. Romania (17.9 to 16.1) and Bulgaria (7.7 to 6.5) shrank the same way. 249,000 Germans had also gone to a colony in Zambezi, because all asylum hosts tied. Phase B is now the measured share above: about 200,000 a year from a GDR of 16.5 million, but only while West Germans live better than East Germans (`cwp_mig_host_ok`), so it starts when the West has recovered, not in 1946. Expect 1 to 2.7 million to have left by 1961: about 2.3 million if the West pulls ahead in 1949, about 1 million if only in 1956. History registered 2.7 million from 1949 to 1961 (from general knowledge, not checked against a source). A pop too small to lose one person at the given share is skipped (`MIN` in `cwp_mig_drain_move`). When the two Germanies entry ends, the Wall goes and the border counts as open again. Not run in game. A launch should check the GDR's population in 1950, 1955 and 1961 (target 16 to 17.5 million), how many had left by 1961 and that `random_scope_state` in the host always finds a state.
