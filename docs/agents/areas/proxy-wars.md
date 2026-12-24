# Proxy wars, falling regimes and regional wars (`cwp_rc_`, `cwp_px_`, `cwp_rw_`, `cwp_rsit_`)

Built 23 December 2026 on one branch, one commit per part plus a "review fix" commit for parts 1, 2, 3b, 4 and 5 (take both), so the maintainer can take parts in or leave them out. **Nothing here has been launched in game.** No tag, no date, nothing forced: every trigger reads state.

| Part | What | Prefix | Needs |
|---|---|---|---|
| 1 | Grievances push opposition movements toward open revolt | `cwp_rc_` | nothing |
| 2 | A superpower is asked, war by war, whether to back a side | `cwp_px_` (`cwp_px.1`) | 1 |
| 2b | AI countries stay out of distant secessions (`dp_secession`) | none | nothing |
| 3a | A parent state finishes off breakaway scraps nobody recognizes | `cwp_ai_reabsorbable_remnant` | nothing |
| 3b | Windows of opportunity for claimants; support for a rival's secession | `cwp_rw_` | 1 and 2 |
| 3c | Claims at the 1946 start: IRQ on Basra, AFH on Pashtunistan, GUA on Guatemala ([start-situation.md](start-situation.md)) | none | nothing |
| 4 | `je_cwp_revolutionary_situation` | `cwp_rsit_` | 1 |
| 5 | Abandoned clients switch sides, neighbours shelter rebels, patrons win or lose credit | `cwp_px_` (`cwp_px.3`, `.5`) | 2 |

Part 4 reads `cwp_px_patron_left`, which part 2 sets; without part 2 that test is false, and the log may note a variable that is read but never set.

## 1. Grievances (`cwp_rc_values.txt`)

Added to the activism (`additional_radicalism_factors`) of orthodox communist, peasant revolutionary, national populist and Islamist movements, each as its own tooltip line. Only independent, non-communist countries (`cwp_rc_grievances_apply`).

- **Slow:** no franchise +0.20, or a narrow one under a governing monarch +0.15; serfdom or tenancy +0.15; legitimacy under 40 +0.20.
- **Shocks:** a war lost in 5 years +0.25 (own flag `cwp_rc_lost_war_var`, because `recently_lost_war` is set on every subject of the loser); the patron left +0.25; default +0.20 (from 1 million people); famine +0.20.
- **Protection:** an elected executive -0.30 at legitimacy 50, fading to 0 at 30; oil income (3 rig levels per million people) -0.20; Armed Forces approval 5 or more -0.10; a defence pact with a superpower -0.10; this movement was crushed before, -1 fading over 20 years.
- **Who may revolt:** national populists and Islamists got a `revolution` block at 10% support, only against a brittle government (`cwp_rc_regime_is_brittle`). The communist types accept brittleness as an alternative cause.

Lever: if an observer run shows no new revolutions, multiply the raising terms by 1.3. Read the activism tooltip of Iraq, Ethiopia, Egypt, Afghanistan and Iran first.

## 2. Backers (`cwp_px_effects.txt`, `cwp_px.1`)

Each civil war has two patron places on the government (`cwp_px_patron_west/_east`): the two camp leaders in the Cold War, afterwards the two great powers of highest prestige with an interest in the region. Each is asked when the war starts and every 36 months: arm the government, arm the rebels, go on, leave, or stay out. At most three wars at a time. While aid lasts the recipient fights better and gains war support; the patron pays. The aid is recorded in the old `cwp_proxy_gov_aid_*` / `cwp_proxy_rebel_aid_*` variables, so the proxy-war entry, the client offer and the AI read it unchanged. The four proxy decisions are hidden from camp leaders. `cwp_px_review_decision` brings the question back early.

A patron that leaves, goes bankrupt or withdraws from a defence pact sets `cwp_px_patron_left` for 3 years: a grievance, +1 coup pressure ([coups.md](coups.md)) and a window for neighbours. The arms trade branch owns the penalty for cut-off spare parts. `cwp_px_patron_walks_away` calls `cwp_arms_apply_cut = { STRENGTH = 0.5 MONTHS = 12 }` in the client's scope, unless a cut already runs (added in the combined trial build). Do not add it to `cwp_px_pact_ended`: the arms branch already applies the cut when a military assistance treaty ends. That branch also reads `cwp_proxy_rebel_aid_east/_west` on the government, so keep those names.
Running cost: the monthly work runs only for rebel countries at war and for powers with commitments. The government keeps its rebels in the list `cwp_px_rebels`, so arming them needs no search of the world.
A patron that leaves, goes bankrupt or withdraws from a defence pact sets `cwp_px_patron_left` for 3 years: a grievance, +1 coup pressure ([coups.md](coups.md)) and a window for neighbours. The arms trade branch owns the penalty for cut-off spare parts. **Once both branches are in one build**, add `cwp_arms_apply_cut = { STRENGTH = 0.5 MONTHS = 12 }` (STRENGTH 1 for a client that relied on the patron for years) in the client's scope in `cwp_px_patron_walks_away`. It is not called now, because without that branch the effect does not exist and the log reports it. Do not add it to `cwp_px_pact_ended`: the arms branch already applies the cut when a military assistance treaty ends. That branch also reads `cwp_proxy_rebel_aid_east/_west` on the government, so keep those names.

**Wars without soldiers** (trial build 5a096d598, save of February 1958). The revolutions in Liberia (since November 1953) and Laos (since August 1956) stood still: neither side had a unit or a barracks. The cause is older than this work: about 35 countries hold no army, because the AI's peacetime ceiling (one barracks level per 1.5M GDP, [military.md](military.md)) leaves poor countries at zero, and a country without barracks never called up conscripts in the save. Two rules in the war itself:

- `cwp_px_muster_both_sides`: in the first month of a civil war, a side with no soldiers gets irregular brigades at its capital, 1 to 6 by population (`cwp_px_muster_*`), and a notification. Once per war (`cwp_px_mustered_against` on the rebels). It also reaches wars that already run in an old save.
- A side that has no soldiers and no ally with soldiers three months into the war loses 8 war support a week (`cwp_px_no_army_drain`). An AI side capitulates near 0; the engine's stalemate rule does not cover civil wars, so a player at 0 may still hold out.

Applies to every revolution and secession, colonies included. "No soldiers" counts battalions, so two sides with one empty battalion each are not covered. To check in a launch: the notification, the war support line, the units appear with their barracks, a front opens, and Laos and Liberia end.

## 3. Regional wars (`cwp_rw_`)

`cwp_rw_window`: we claim a state the holder keeps, and the holder is in civil war, lost a war, is bankrupt or lost its patron; or our own officers rule with legitimacy under 40. Never against a superpower, a nuclear power (`cwp_is_nuclear_power`), a camp's inner ring or a subject. While it is open the AI's `recklessness` rises by 0.75 (1.0 in a civil war), `aggression` by 1.5 (0.3 with a shared camp) and the return of the claimed state scores double. Once a year an AI claimant may demand it outright (`cwp_rw_quarrel_chance`, about 8 to 30%, only with at least half the holder's army strength) in an ordinary `dp_return_state` play.

Known gap: in the one run read (to 1980), Ethiopia had no army buildings in any save although it starts with one brigade, and Pakistan had about a fifth to a quarter of India's. Weak claimants stay quiet until the AI keeps armies. This belongs to the AI and military work.

Rump states: a shared camp no longer protects a country that is reabsorbable (ai.md item 27), and a remnant under 50,000 people gets a minimum score.

**Reform movements and elected governments.** In the same run a revolution won in Israel (war of summer 1957). Our grievances had no part in it: Israel had universal suffrage and our grievance terms touch only the communist, peasant, national populist and Islamist movements. The new laws (cooperative ownership and factory councils, with parliament and the vote kept) point to vanilla's labour movement, which could revolt with 5% support and no cause; the save doesn't name the movement. The government had no army, so it lost without a battle. Now the labour, socialist, land reform, liberal, radical, feminist and constitutional monarchist movements revolt only where the executive is not elected, or where legitimacy is under 50 and there is a cause as for the communists. Communists, anarchists, fascists, corporatists and absolutists reject the vote and keep their rules (`cwp_reform_movement_may_revolt`; it needs part 1's `cwp_rc_elected_executive`).

## 4. A Revolutionary Situation

Opens for an independent, unelected, non-communist country of minor power rank or above when one of the four movements has activism 0.65 and support 15%. No bar, no buttons. The entry lists the four supports of the regime (army, streets, treasury, patron). When three are gone, or a revolution is half prepared, it closes into `cwp_rsit.1`: concede the law, order the soldiers to fire (chance from Armed Forces approval), ask the patron (`cwp_rsit.3`), hand power to the generals (`cwp_coup_succeed`, so the coup ledger counts `strike_won` too), or leave (the groups behind the movement govern; a governing monarch goes into exile). If the soldiers or the patron refuse, `cwp_rsit.2`. `cwp_rsit_pending` makes sure each crisis records one ending, `civil_war` if a war breaks out before the event is answered. Endings and shares: `outcome-targets.tsv`.

## 5. Later depth

- `cwp_px.3`: a government abandoned during its war turns to the other patron (relations 50 each way, and the other patron is asked again at once), declares positive neutralism, or swallows it.
- `cwp_px.5`: every 3 years the strongest unfriendly neighbour is asked whether the rebels may use its territory.
- Winning and losing: `cwp_px_war_decided` on `on_civil_war_won` records `proxy_war` endings and gives the patrons prestige plus or minus 3% for 3 years.

Not built: expeditionary forces (sprint 2, task 11).

## 6. Wars between governments (`cwp_thw_`, needs `cwp_th_`, see [regional-struggles.md](regional-struggles.md))

- **Two clients at war** (`cwp_thw.1`): the superpower both depend on is asked at once. It arms one side and loses the other, which may turn to the rival superpower (`.4`), or it proposes a ceasefire, or it stays out.
- **Ceasefires:** any other war between governments that has lasted a year is put to the superpower with more influence on the two. Both sides are asked in turn (`.2`, `.3`); a refusal costs relations with the broker (`.5`). A ceasefire ends the war on the pre-war borders with a truce of five years. Not for civil wars, colonial wars, wars of a superpower, or the wars of the situations (`dp_cwp_sit_state_war`). Recorded as `th_broker`.
- **War credit** (`.6`): a government on a side that is at war for three months with debt at half its limit asks its superpower for a tenth of its revenue for a year. The bill comes after the war (`.7`): four years at a quarter of the rate, or refusal, with higher interest and no more credit for ten years.
- Limits: one war every six months per superpower, the same war once in 18 months, credit once a year.

## What a launch must check

1. `error.log`: new lines naming `cwp_rc_`, `cwp_px_`, `cwp_rw_`, `cwp_rsit_`.
2. The activism tooltip of a movement in Iraq or Ethiopia shows the grievance lines, and the numbers add up.
3. Screenshots of `cwp_px.1`, `.3`, `.5`, `cwp_rsit.1` to `.3` (use the console) and of the entry `je_cwp_revolutionary_situation`, with its list of four supports and its outcome tooltips.
4. `cwp_rsit.1` last option and "Hand power to the generals" in a monarchy: the king leaves, the new government holds office, no half-finished revolution remains. The generals' option runs the coup effect without a plotter; the leader of the Armed Forces should lead.
5. An observer run: endings of `revolutionary_situation` and `proxy_war`, revolutions per decade, wars over claims, and countries per secession war (was up to 37).
