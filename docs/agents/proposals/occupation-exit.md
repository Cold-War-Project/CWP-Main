# Proposal: a general, rule-based end to military occupations

Status: Jack approved all eight recommendations (2026-12-10); built on branch feat/occupation-exit. Decision 1 was narrowed on 2026-12-29: see "Leaving the Soviet sphere" in areas/minor-content.md. Written 2026-12-10 by the minor-content thread for the Korea thread's request. Method: two independent plans (~/forge/notes/occupation-exit/plan-a.md, plan-b.md) and a judge who checked the disputed facts against the code and observer runs; this is the judge's merged design.

Inputs: plan-a.md, plan-b.md; repo docs/occupation-exit @ ab0fa7725; observer runs.

## Verdict
**Plan B is the better base.** Its diagnosis is right: the 1956 rule is dead code. Its fix is the vanilla one (`always = no`). It lets the occupier act first. It also catches two real bugs: statute pacts that break when the German question concludes, and Fezzan having no exit. Plan B has three errors to correct. Its Korea ownership rule would block Korea on feat/korea-template. Running sovietization alongside the general JE would give two paths to puppet status. Its statute stage is scope creep. Plan A gives the sharper stall analysis and the exclusion list, but it gets the AUS source wrong, and it keeps a will_break safety valve that cannot work. Both plans make the kindred-union outcome too broad.

## 1. Factual findings

**a. will_break never fires.** Vanilla `common/diplomatic_actions/diplomatic_action.md:118` says that in the ai block the AI country is always root and the other country is scope:target. `cwp_subject_type_military_occupation.txt:31-33` sets `target_can_break = always = no`, so only the overlord ever evaluates the rule. Its first line, `is_subject_of = scope:target_country` (:48), asks whether the overlord is a subject of its own subject, which is always false. The rule also uses `target_country`, while the doc names `target`. All vanilla subject types use `will_break = { always = no }` (20_subject_puppet.txt:50, 21_subject_dominion.txt:49, 19_subject_protectorate.txt:44). The statute pacts copy the same mis-scoped clause (cwp_subject_type_occupation_statute.txt:55,114).

The run data confirms it. In all three release runs at 43ec6372b (20261127-0143, -0735, -1742; that commit still has the date rule and runs to 1990), **FEZ and ERI were still military_occupation subjects of FRA and GBR in 1990**, 33 years after 1956-12. In ai-res-base-831affc99, ten occupations were still in place at 1962-08: FEZ, SYR, ERI, LBY, SML, AUS, DDR, ROM, GER, JAP. Content explains every exit after 1957 in the release runs:
- ROM (1962-04, 1971-02) and BUL (1963-12) became RUS puppets through sovietization.
- LBY (1957-08) left through decolonization; it carries `cwp_former_colony` in the 1957-8-1 dump.

The 43ec commit predates the Eritrea event, which is why ERI stayed. Run b66e35e3d, which has the event, released ERI in 1954. ai-base/ai-res also show a FRA→SYR occupation from a war. The general exit therefore has to cover occupations created by wars, not only the 1946 ones.

**b. AUS is in 00_subject_relationships.txt:339-342, inside the c:RUS block that starts at :282.** NRK is at :351-354. Plan A is wrong: cwp_austria_saar.txt:35 is the JE's `possible` check (`c:AUS = { is_subject_of = c:RUS }`), and it creates nothing. Plan B's start list is correct.

**c. Korea.** On CWP2 Korea is not blocked. cwp_korea_effects.txt:441 and :458 run `make_independent` when the ROK and DPRK are proclaimed, and the runs show NRK and STK leaving in 1947-52. On feat/korea-template (9f1410b97 "retire the bespoke Korea JEs") nothing calls make_independent for NRK or STK. The divided-nation template also requires `is_subject = no` in several places, for example cwp_tmpl_on_actions.txt:18 and cwp_tmpl_territory_triggers.txt:38. **On that branch the Koreas stay occupied forever unless the general exit covers them.** Plan B excludes NRK and STK "while both exist", which would block them permanently on that branch. The exclusion must key on a Korea JE being active.

**d. Fezzan.** No content ever releases FEZ. It is `country_type = colonial` (starting_countries.txt:901-906) and absent from cwp_qualifies_as_colony. It stayed occupied in every long run. FEZ has culture `maghrebi`; LBY has `maghrebi arab` (:909-913), so they share maghrebi. ERI has `amhara` (:1041-1045); ETH has `oromo amhara` (:1073-1077), so they share amhara. Calling Eritrea amhara is itself questionable as history, since its people are mainly Tigrinya and Tigre. Note the problem with a pure culture rule: STK/NRK, the German zones, and SYR with any Arab neighbor would also match it.

**e. Eritrea.** cwp_decolonization_on_actions.txt:14-26 fires cwp_decolonization.6 to GBR every 12 months once `game_date >= 1948.9.15`. The options are: annex to ETH (base 50), independence (15), or keep (15) (cwp_decolonization_events.txt:350-430). The date only unlocks a real choice, but a calendar date is not elapsed time. Under Jack's rule it should become an elapsed-time gate.

**Other findings.**
- Both statute pacts break on `cwp_gq_concluded` (statute.txt:28,87), as Plan B says.
- The occupation subject type has `can_start_own_diplomatic_plays = no` (cwp_military_occupation.txt:7). Plan A's idea that "rebellious is a valve" is untested.
- Sovietization stalls are real. In ai-base-b5bcea972, BUL, CZH, HUN, ROM and AUS were all still occupied in 1962-09. Plan A's "take over once cwp_sov_settled_var is set" never catches a stall, because a stalled country never gets that variable.

## 2. Comparison
| Point | A | B | Call |
|---|---|---|---|
| will_break | rebellious + in_default | always = no | **B.** A's rule is dead as scoped. A corrected overlord-root "walk away when broke" rule would be a silent outcome with no popup and no choice. |
| Sovietization | exclude until settled | run both | **Both are wrong.** A never catches stalls. B duplicates the puppet path. Merge: run both, but the general JE offers no Friendship treaty to sovietization candidates. |
| Occupier class | established democracy / communist / other | council republic or not | **B.** One law check that also covers juntas and wartime occupiers. |
| Outcomes | treaty+security, treaty, kindred union, friendship, neutrality, not yet | same, plus statute and an occupier-first decision | **B minus the statute.** Keep B's occupier decision because it is cheap. |
| Statute stage | none | non-German Western occupations | **Defer.** Fix only the cwp_gq_concluded bug. |
| Korea | owned while the Korea JE is active | owned while both Koreas exist | **A.** |
| AUS | wrong source | right | **B.** |
| Fezzan/Eritrea | kindred union, fold Eritrea in | unite option, keep the Eritrea event | **Restricted union.** Keep the Eritrea event but replace its date gate. |
| AI weights | relations, at war, default, liberty desire | adds influence shortage and "lines of communication" | **A's set plus B's influence shortage.** Drop "lines of communication": it is hard to read and it encodes the Hungary/Romania case. |

## 3. Merged recommended design (1-2 days)

**Mechanism.**
- Generalize `je_cwp_ending_the_occupation`. `cwp_occ_is_candidate` becomes: the country is a military_occupation subject, has no `cwp_occ_settled_var`, and `cwp_occ_handled_elsewhere = no`.
- Keep Japan's keys. Its constitution variable becomes one way to meet the franchise condition, and its .JAP loc becomes the triggered_desc.
- The occupied country presses one request button. AI timing comes from cwp_ai_mission_wait, and cwp_occ_request_ready becomes an OR.
- The occupier answers in a widened cwp_occ.1. The occupier can also open the same event through a decision, "Offer a Peace Settlement".
- Manual release in the diplomacy panel stays.

**Conditions** (shown as JE conditions; the occupier's class is read monthly):
- Every request needs: JE age ≥ minimum (decision 6) and no refusal in the last 2 years.
- Non-communist occupier (no law_council_republic) → **Peace Treaty**: suffrage or the constitution variable; legitimacy ≥ 25; no communists in government; no unrelieved devastation.
- Communist occupier → **Treaty of Friendship, Cooperation and Mutual Assistance**: communists hold the state; not a sovietization candidate.
- Any occupier → **State Treaty**: Permanent Neutrality pledged; not in another bloc; relations ≥ neutral.

**Outcomes** (options in the occupier's event):
1. **Peace Treaty and Security Treaty.** make_independent, then a 1-day follow-up event runs create_treaty with military_access and a defensive pact.
2. **Restore Full Sovereignty.** make_independent.
3. **State Treaty.** make_independent plus a neutrality modifier.
4. **Treaty of Friendship.** change_subject_type to puppet.
5. **Union with [parent].** Only for a fragment (decision 4) whose parent is sovereign and not at war with the occupier.
6. **Not Yet.** 2-year lock, relations -30, rising liberty desire.

AI weights:
- In favor of releasing: occupier at war, influence < 0 (each pact costs 25), cordial relations, a security or neutrality clause, and the subject being in the occupier's bloc.
- Against releasing: radicals > 0.2 and, for a non-communist occupier, communists in the cabinet.

**Coexistence and ownership.** `cwp_occ_handled_elsewhere` is true for:
- German zones or parties while `cwp_gq_concluded` is not set;
- AUS while `cwp_at_concluded` is not set;
- STK/NRK while a Korea JE is active and not concluded (on the template branch the general exit owns them);
- `cwp_qualifies_as_colony` (LBY, SML);
- ERI while `cwp_eritrea_settled` is not set.

Sovietization candidates stay eligible for the general JE, but only for outcomes 2, 3 and 6. Sovietization keeps the puppet path, and its "occupier left" ending becomes reachable. Anything a bespoke JE leaves behind still occupied is picked up automatically, for example DDR after "united in the West". In the statute pacts, `requirement_to_maintain` should check for German parties, not `cwp_gq_concluded`.

**will_break.** Set `always = no` on military_occupation and on both statute pacts. The guarantee of an exit is the catch-all candidate plus the occupier's own decision, not the AI.

**History it should reproduce.**
- Japan 1951-52 (minimum age plus the +20 at-war weight during Korea).
- Koreas: 1948 on CWP2 through their JE. On the template branch, the US zone leaves by peace treaty and the Soviet zone by Friendship, earliest at the minimum age.
- Eastern Europe 1947-49 through sovietization. A non-communist holdout can now neutralize instead of stalling until 1971.
- Libya 1951 and Somalia through the decolonization tide.
- Fezzan joins Libya once Libya is sovereign.
- Eritrea through its event, about 1950-52.
- Austria and the Germanies through their own content.
- Wartime occupations such as SYR end through the general JE.

**In-game checks.**
1. Console-set the age conditions, then confirm each button and outcome on JAP, FEZ, a Soviet zone and NRK.
2. Confirm create_treaty works in a follow-up event 1 day after make_independent.
3. Check that the subject's government is re-evaluated after change_subject_type to puppet.
4. Confirm that influence goes negative for an overlord holding many pacts.
5. Run a 1946→1965 observer run. Every 1946 occupation except DDR/AUS-type bespoke cases should be gone by 1962. Grep for orphan subjects and compare the occupation `subjects` lists across dumps, as was done in this review.
6. Run the same test on feat/korea-template.
7. Take a GUI screenshot of the JE, per Jack's rule.

## 4. Decisions for Jack
1. **Can Moscow leave a non-communist country it occupies?** (a) Yes, in exchange for a neutrality pledge, as in Austria and Finland; (b) no, the country stays occupied until it turns communist; (c) yes, but only after several refusals. *Recommend (a): without it, these countries can stall indefinitely, as the runs show.*
2. **When Moscow is turning a country communist, can it also negotiate the troops out at the same time?** (a) Yes, but only by full sovereignty or neutrality, never a puppet deal; (b) no, it waits until the communist takeover succeeds or fails. *Recommend (a): option (b) left Romania and Bulgaria occupied until the 1960s-70s in test runs.*
3. **Base rights after independence:** should a Western occupier be able to keep troops by treaty, as the US did in Japan? (a) Yes, as a security-treaty option; (b) no, independence is clean. *Recommend (a).*
4. **Who can merge into a neighbor?** (a) Only territories split off by the 1946 occupation, listed once at the start (Fezzan into Libya, Eritrea into Ethiopia); (b) any occupied country next to a country with a shared culture, which would also let one Korea or one Germany absorb the other; (c) nobody. *Recommend (a).*
5. **Eritrea's fixed date (September 1948):** (a) replace it with "two years under occupation"; (b) keep it. *Recommend (a), to fit the no-dates rule.*
6. **Minimum occupation before any exit:** (a) 4 years for all (Japan's current rule; on the new Korea branch the Koreas could not separate before about 1950); (b) 2 years for all (Japan could leave about 1948, too early). *Recommend (a); the Koreas on CWP2 keep their own 1948 path.*
7. **Occupation Statute (Germany's halfway stage) for other Western occupations:** (a) not now; (b) add it. *Recommend (a).*
8. **Bloc after independence:** (a) the new state chooses freely, with the security treaty as the only tie; (b) a follow-up popup asks whether it joins the occupier's bloc. *Recommend (a), for simplicity.*
