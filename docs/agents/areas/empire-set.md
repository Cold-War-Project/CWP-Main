# End of empire: settler states (`cwp_emp_set_`)

Package P2 of the end-of-empire story. **Untested in game.** Owner files: `cwp_emp_set_*` and the `cwp_afr_*` files. Older background: [usa-africa.md](usa-africa.md), [minority-rule.md](minority-rule.md).

## Who

A **settler state** (`cwp_afr_settler_self_government`) has a color bar law, primary cultures under half of the people but at least 0.5%, and no colonial administration. In 1946: South Africa (dominion), Southern Rhodesia (puppet), South West Africa (puppet of South Africa). A subject and an independent state are the same story.

## `je_cwp_afr_minority_rule`: three phases

Opens at 5% support for the civil rights movement. Phase pointer `cwp_sit_mr_phase`, months in the phase `cwp_sit_mr_months`, exit counters `cwp_sit_mr_hold_a/_b`. `cwp_emp_set_phase_pulse` takes at most one exit a month; the edge triggers exclude each other. Counters lose a month when their condition fails, except the lapse of Talks, which starts again.

| Phase | Bush War | Exits, in order |
|---|---|---|
| Entrenched | x0.5 | Talks: color bar gone, or talks stance on. Siege: civil war at once; or 6 months of support 15%+, a host, and radicals 15%+ or the ban in force |
| Siege | x1 | Talks: color bar gone, or stance on. `cwp_emp_set.6`: 12 months of 5+ embargoes with Industrialists below 0 or legitimacy under 35, or a squeezing neighbor. Entrenched: 12 months without civil war and without a host, or support and radicals under 10% |
| Talks | x0.25 | Siege: stance over 3 months, Landowners or Armed Forces governing, a host or civil war. Entrenched: the same without a host, or 24 months under any government |

**Endings, checked before any phase exit:** majority rule by law; the vote still restricted 36 months after the color bar fell, in Talks (`no_vote_order`); ruling cultures half the people for 6 months (`civil_rights`); hidden: put under colonial administration (`void`). They exclude each other.

**No dead end.** Entrenched and Siege can last, but the law, a neighbor's independence and the player's or AI's own talks always lead out. In a Siege prisoners can be released after 12 months whatever the embargoes, so that the talks button opens. An AI of the Landowners or Armed Forces breaks talks off after a year in Talks with no reform under way. Any AI does after 36 months, and it does not open talks again in that visit, so they lapse (3 or 24 months). A country without a phase (civil war winner) starts in Entrenched. If the color bar returns after an ending, the monthly pulse removes `cwp_afr_minority_rule_done` and adds the entry again (`cwp_emp_set_mr_returns`): the engine opens a country entry by itself only once.

Isolation: Industrialists -1 per 3 embargoes, at most 3, one step less with a **lifeline** (a settler-ruled neighbor or a colony that does not embargo us). The regime's own subjects and its overlord are no lifeline. In Talks each enactment of the vote or of a citizenship law that ends the color bar (National Supremacy counts, as in `cwp_afr_has_minority_citizenship`) gets +0.10 once, or +0.15 with guarantees at the conference, but not after pretended talks (`cwp_emp_set_stalling`, 36 months, ended by real talks). The AI pushes these laws in Siege and Talks only, and the vote also after the color bar fell.

## Leaving the overlord

- `cwp_emp_overlord_presses` +0.3 liberty desire a week: a law on the vote or citizenship demanded in the last 36 months (`cwp_emp_set_demanded`; `on_impose_law` runs when the demand is sent, so a refused demand counts), or an anti-colonial government at tide tier 3+. `cwp_emp_tide_settlers` +0.1 per tier, only without `cwp_colony`.
- **Republic:** a dominion that shares the crown (`cwp_shared_crown_var`) and enacts a republic sends `.2`, again after 60 months. Colonies that always were republics do not.
- **Declaration:** AI only, liberty desire 90 for 6 months, at peace: 5% a month, +5 pressed, +3 beside a majority-rule state; again after 24 months. Opens `dp_independence`, no forced war. A subject that could still raise its autonomy first gets the "request denied" catalyst.
- `.1` asks the former overlord 2 days after independence, unless it let the state go (`cwp_emp_set_let_go`: `.2` a, or a release).

## Sanctions

Yearly round (`cwp_emp_set_round`) against an independent regime with 20%+ support that is in the Siege, has banned the movements (not in Talks) or is unrecognized. AI chance: 10, +30 neighbor, +20 free former colony, +15 anti-colonial government; 100 for an overlord that refused recognition, until it or the world recognizes the state (`cwp_emp_set_refusal_pulse`, which also ends its AI embargo); 0 for an ally or a member of the regime's bloc. At most 3 a round; only a pact that exists afterwards counts. Players get `cwp_afr.22` once per regime, and once more when it enters the Siege. `cwp_emp_set_embargo` lowers relations to -30 first, because the pact needs poor relations, then makes the pact. `cwp_emp_set_can_embargo` repeats the other conditions of the pact in `zz_vanilla_diplomatic_actions.txt` (technology `international_monetary_policy`, no trade privilege, investment rights or treaty port of the target with us): change both together. `.4` needs an independent regime under an embargo and an independent neighbor. AI embargoes end at majority rule, and with 50% each on entering Talks.

## Reconstruction (`je_cwp_emp_reconstruction`)

Opens at majority rule while the ruling cultures are a minority, also where Minority Rule never opened. Lead culture: the largest that is not primary. `cwp_emp_accept` is its average acceptance in steps of 5 (0 to 60). At 60 for 24 months (+1 / -2) it becomes primary, and a primary culture whose loyalists are under 20% in a state where it is 5%+ stops being one. After 144 months `on_paper` is recorded once and the entry stays, quiet. `restored` when the color bar or a restricted vote returns; `void` after 6 months with the ruling cultures at half the people. Under `law_multicultural` an unrelated culture gets 40, so 60 takes religion laws or events. Popups `.11` to `.14`: 4% a month each, 18 months apart, twice each. Acceptance from `.12` to `.14` holds nationwide for 10 years; `.11` a is a state's delta and decays by 0.25 a month.

## Interface

| Name | Scope | Read by |
|---|---|---|
| `cwp_emp_restrains` (36 months) | free neighbor | frontline count here, bases count (P1) |
| `cwp_emp_land_guarantee` (months left, 120 to 0) | settler state | `.11` a, `cwp_afr.24` b |
| `cwp_emp_on_paper` | settler state | `cwp_frag_gate` |
| `cwp_emp_association` (P4), `cwp_emp_federation_pending` (P3) | | read here, set there |

## What a launch must check

1. Months in each phase, and two different roads into Talks across a batch.
2. An embargo pact against a regime exists by 1970 and outlives its first month at -30 (fallback -50). The effect sees the new pact in the same tick: otherwise a round makes more than 3 embargoes and `cwp_afr.22` a costs nothing.
3. `dp_independence` opens by effect from a puppet after the catalyst (`cwp_emp_set.94`).
4. `.1` comes after `cwp_recognition.1`; no `.1` after a release or `.2` a; and `on_country_released_as_independent` does not fire at the end of an independence play.
5. A dominion that enacts a republic: which ruler, one event.
6. `on_impose_law` runs for the vote and citizenship laws and passes `scope:law` to a chained on_action.
7. After `.93` and then `.98`: Minority Rule is back within two months, without "already has a journal entry" in the log. The same for a second civil war more than 5 years after a proxy war (`cwp_afr_pw_reopen`).
8. Screens: bar caption for a subject and an independent regime, four status lines and their tooltips, Reconstruction open and on paper (the culture's name in its text and tooltips, also after a civil war), `.11` with option a closed.

**If it goes wrong:** no AI declarations: 5% to 10%. Embargoes do not hold: -30 to -50. Drop first: `.4`, then `.13` and `.14`, then the subject half of the bar.

Console: `event cwp_emp_set.90` Siege, `.91` business, `.92` neighbor under siege, `.93` majority rule by law, `.94` declaration, `.95` republic, `.96` sanctions round, `.97` independence without agreement, `.98` the color bar returns, each with the country's tag.
