# Area notes: scripted mass migrations (`cwp_mig_`)

Built 18 December 2026 from a judged spec (two independent plans and a judge) and Jack's rulings of the same day. **Nothing here has been run in game.** Files:

| File | Holds |
|---|---|
| `common/scripted_effects/cwp_mig_effects.txt` | variable contract (header), ledger, flow start/step/stop, destination picker, wave tool, the four hooks, event option effects, the exceptions section |
| `common/scripted_triggers/cwp_mig_triggers.txt` | citizenship and border triggers, the pop filter `cwp_mig_pop_matches`, host and kin tests |
| `common/script_values/cwp_mig_values.txt` | caps, turmoil thresholds, the host score |
| `common/on_actions/cwp_mig_on_actions.txt` | chains only, onto start, monthly pulse, owner change, formed, revolution, civil war won, release |
| `common/static_modifiers/cwp_mig_modifiers.txt` | eight modifiers (money only in `cwp_mig_resettlement_cost`) |
| `common/history/global/cwp_mig_start_1946.txt` | start flags for Istria, Sakhalin, East Prussia |
| `events/cwp_mig/cwp_mig_events.txt` | `cwp_mig.1`-`.4` and the hidden debug events `.90`-`.96` |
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

**Ledger.** Each state stores its last owner (`cwp_mig_owner`). On a change `cwp_mig_prev` (24 months) and `cwp_mig_fresh` (6 months) are set, and a new country that has never been seen gets `cwp_mig_born` (3 months) and `cwp_mig_origin`. A monthly sweep covers the case that `create_country` or `set_state_owner` does not fire `on_state_owner_change`.

**Hooks.**

1. *Partition exchange.* A country with `cwp_mig_born`. Origin: `cwp_partition_successor`, else `cwp_mig_origin`. Line: different state religion (mode 2), else no shared primary culture (mode 1), else no flow (Korea and Vietnam end here). Tension per sender state: +1 turmoil 0.20, +1 war or partition violence, +1 a tracked partition; 0 means no flow, 1 rung 3, 2 rung 4, 3 rung 6, all 12 months. Senders: states with a 5% wrong-side group, top 8; O's side only states next to N.
2. *Settlers at independence.* A country with `cwp_former_colony`, not a subject, a living metropole, one month after the marker appears. Settler cultures are the metropole's primary cultures that are not primary in the colony and number at least 20,000 there; states where they are 3% or more, top 8. War of independence rung 5 x 12, otherwise rung 2 x 30; +1 turmoil 0.15, +1 exclusionary citizenship, -1 multicultural.
3. *Flight from a takeover.* A country that becomes communist (`cwp_cw_is_communist_state`), or wins a civil war as one, opens a 120-month window; the 1946 communists open it at start (Russia, Yugoslavia and Albania have closed borders, so in practice the East German, North Korean, Dai-Han and Chinese windows run). Phase A: elites of the largest primary culture leave the capital and five most populous states for the best host, rung 4 x 12 (+1 at turmoil 0.10). Phase B from month 4: the engine's own mass migration (`cwp_mig_wave`) once a quarter. The window ends when the origin or the host closes its border (law or the Wall), or the host score drops to 0. Path 3c (`cwp_mig_flight_by_state`): a state that passes to a communist owner from a non-communist one sends the elites of its largest primary culture to the old owner, rung 4 x 12, war allowed, at most 8 states per old owner.
4. *Expulsion after a border change.* A state with `cwp_mig_fresh` or the start flag, a minority of 8% and 20,000, a kin state (previous owner, enemy, truce or recent defeat), and an owner with exclusionary citizenship. One `cwp_mig.4` per (owner, kin state): expel (rung 5 harsh, 4 otherwise, +1 turmoil 0.15, 10 months) or keep.

**Host score** (hook 3): +2 for a primary culture match, +1 for an opposite-camp host with a 1% kin community, +1 for any opposite-camp host (Jack's ruling 4: asylum without a kin community, which covers Hong Kong, Cuba and the boat people with no exception), +1 for open migration law. The host also needs higher `average_sol` than the origin, open borders and no war with the origin.

**Events.** `.1` exchange (to each sending government; guarantee lowers the Bengal-type flows one rung, or let it run), `.2` settler property (to the new state), `.3` arrivals (to the receiver, at most every 12 months: resettle, leave, or for hook 3 screen), `.4` a minority after a border change (expel or keep). Every option has an `ai_chance`. Money appears only in `.3.a` (`cwp_mig_resettlement_cost`, multiplier `cwp_cost_s`).

## Exceptions (Jack, 18 Dec 2026, with the rulings built in)

| Case | What it does | Switch |
|---|---|---|
| EXC-1a India | `cwp_mig_exc_india` runs in place of the general flows when the hook-1 pair is PAK born from HND: Punjab hindus and sikhs rung 9 x 6, Sindh hindus 7 x 12, East Bengal hindus 2 x 18, West Bengal muslims 2 x 7, Delhi muslims 7 x 6, Hill Punjab muslims 9 x 6; about 14.5M in all (14-18M historically). A guarantee lowers only the two Bengal rows | none (tag-scripted, runs once) |
| EXC-1b Palestine | hook 1 skips any pair with ISR | `cwp_mig_exc_palestine`, **OFF** (0). Owned by the Israel thread and Jack |
| EXC-2a Algeria | ALD (no `cwp_metropole`) runs hook 2 with the ledger origin FRA as metropole: `cu:french` and (Jack's ruling 6) `cu:sephardic`, rung 9 x 7; hook 1 skips ALD. Harkis are not modelled | none |
| EXC-2b Indonesia | IDS to NET, `cu:dutch`, 36 months, rung from the share needed to move 300,000 | none |
| EXC-2c Portuguese Africa | OVM, MKU, GNB to POR, `cu:portuguese`, rung 8 x 10, war or not | none |
| EXC-3 Taiwan | path 3c uses rung 6 (not 4) and Formosa as the destination when the old owner still holds `STATE_FORMOSA`; once, when that owner loses the state that was its capital, soldiers, officers and bureaucrats (mode 7) leave its eight most populous mainland states for Formosa, rung 6 x 12. The capital is remembered by a state variable `cwp_mig_was_cap`, refreshed monthly; no tag appears | `cwp_mig_exc_taiwan`, ON at start |
| EXC-4a Sakhalin | the start flag on `STATE_SAKHALIN` starts japanese flow rung 9 x 24 to Japan, with no keep option and no event for the sender | `cwp_mig_exc_sakhalin`, ON at start |
| EXC-4b Kaliningrad | the kin state of `STATE_EAST_PRUSSIA` is DDR when it exists (the Soviet zone), not the German state | `cwp_mig_exc_kaliningrad_ddr`, ON at start |

The start flags (`cwp_mig_start_changed`, `cwp_mig_prev`) are recorded facts about a pre-1946 change of sovereignty, in the manner of `add_homeland`. Inclusion test: the 1944 owner differs, a culture of at least 8% and 20,000 people is present, and it is primary in the former owner. Istria (italian 107k), Sakhalin (japanese 294k) and East Prussia (north_german 107k) pass.

**Skipped in v1 (Jack's ruling 5):** Hungary 1956 and Iran 1979. They are not communist takeovers and the mod has no general "revolution" signal; they would need the regime-change thread's marker.

## Unknowns to check in game

1. `move_partial_pop` across countries (no same-country-only example is in the mod). Test: `event cwp_mig.95 TAG`. Fallback in `cwp_mig_flow_step`: `create_pop` at the destination plus `kill_population_in_state` at the origin.
2. `on_state_owner_change` for `create_country` and `set_state_owner`: the monthly sweep covers it; confirm with `cwp_mig.94`.
3. State access and `?=` on `s:KEY.region_state:TAG` in `common/history/global`; `cwp_mig_on_start` repeats the start flags if it fails.
4. A culture, religion or state stored in a variable and read back with `var:x = { save_scope_as }` (flow record, `cwp_mig_dest_s`). Fallback: store the key and resolve it.
5. `ordered_primary_culture` and `ordered_scope_culture` with `order_by = "scope:x.culture_percent_country(this)"` (same pattern as the state version in vanilla's Russian civil war). Fallback: `random_primary_culture`.
6. Sikh and hindu heritage traits for mode 2; PAK's own religion; EXC-1a names religions, so it does not depend on them.
7. The `average_sol > scope:x.average_sol` comparison in `ordered_country` and the turmoil scale (thresholds are in `cwp_mig_values.txt`).
8. Whether `has_modifier` on a state still removes cleanly after `is_decaying`; whether a second `add_modifier` after expiry behaves.
9. Tuning from an observer run 1946-65: India total 14-18M, France about +0.9M after Algeria, Portugal after Africa, Istria, Sakhalin, hosts' unemployment, the DDR window against 1949-61.
10. Proxies: hook 1's "receiver gets `.3` when 100,000 or more are scheduled" is a sender state of 300,000 people or more; hook 3 and 4 pick the most populous primary culture.

## For other threads

- **Israel thread:** `cwp_mig_wave` and `cwp_mig_flow_start` (modes 4 and 5) are callable; set `global_var:cwp_mig_exc_palestine` to 1 only with Jack's ruling. Sephardi of Algeria are covered by EXC-2a.
- **Germany thread:** DDR phase B waves could add to `cwp_tg_republikflucht`; nothing is wired.
- **History thread:** Hungary's German minority, Indonesian `dutch` (943k, probably too high), Angolan `portuguese` (51k, probably too low).
- **Debug:** `set_global_variable = cwp_mig_debug` makes the hooks log. Console: `event cwp_mig.90 TAG` (hook 1) to `.93` (hook 4), `.94` all flows, `.95` test flow, `.96` run the India exception on PAK.
