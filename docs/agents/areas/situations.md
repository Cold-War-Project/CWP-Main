# Situations: Korea, China and Vietnam as chapter graphs

Approved by Jack on 18 December 2026 (early key cases exception to "no scripted history": stronger, case-specific mechanics that make the historical course possible and likely, never certain). Odds approved 19 December. Built 23 December 2026 for the major content update. **Untested in game**; what a launch must check is at the end.

A situation is one long conflict with chapters. Each chapter is a steady state the game can rest in for years; exits lead to other chapters or to an ending. A division is not an ending: two Koreas, two Chinas and two Vietnams can last to 2046.

## Contract of the core

Files: `common/scripted_effects/cwp_situation_effects.txt`, `common/scripted_triggers/cwp_situation_triggers.txt`, `common/script_values/cwp_situation_values.txt`, `common/static_modifiers/cwp_situation_modifiers.txt`, `common/diplomatic_plays/cwp_situation_plays.txt`, `common/on_actions/cwp_situations_on_actions.txt`.

**One contextless journal entry per situation, never one per chapter.** The slice 0 probe P1 showed that a contextless journal entry that has concluded cannot be added again. So `je_cwp_sit_<sit>` stays open, the chapter is `global_var:cwp_sit_<sit>_ch = flag:<chapter>`, the phase `cwp_sit_<sit>_phase`, and the entry's outcomes are only the endings. Any other design that closes and re-adds the same contextless key (Indochina, Indonesia, Algeria after a cooldown) may fail silently; not checked here.

| Piece | Use |
|---|---|
| `cwp_sit_chapter_set = { SIT CH PHASE }` | Move the pointer, count the visit, reset months and exit counters |
| `cwp_sit_phase_set = { SIT PHASE }` | Change phase, reset exit counters |
| `cwp_sit_hold_tick`, `cwp_sit_hold_tick_decay = { KEY COND }` | "Held N months" counters (global); read with `cwp_sit_held = { KEY MONTHS }`. `COND` is a scripted trigger's name |
| `cwp_sit_happen = { KEY MONTHS }` | A timed happening; read with `cwp_sit_happened = { KEY }` |
| `cwp_sit_c_happen`, `cwp_sit_c_hold_tick`, `cwp_sit_c_hold_tick_decay`, `cwp_sit_c_phase_set`, `cwp_sit_c_held`, `cwp_sit_c_happened` | The same store on a country, for a single-country entry (minority rule, civil rights, Israel) |
| `cwp_sit_open_war = { A B CULTURE NAME }` | A opens a war with one goal per homeland state (play `dp_cwp_sit_state_war`, goal `cwp_ccw_liberation`, negotiated peace allowed) |
| `cwp_sit_add_state_goals = { A B CULTURE }` | Monthly: gives A a goal on each homeland state of B, so a war opened through the ordinary diplomatic play counts too |
| `cwp_sit_join_side = { JOINER SIDE ENEMY }` | A power joins from an event (probe P8) |
| `cwp_sit_armistice = { A B MONTHS }` | States to their controllers, play ended, mutual claims, truce |
| `cwp_sit_stance_start/_stop/_pulse = { X MOD COST TIER }` | A button's standing stance whose modifier sits on the payer |
| `cwp_sit_war_support` | One term in `REPLACE:war_support_from_journal_entries` for all situations |
| `cwp_sit_battle_victory_factor` | One factor in `REPLACE:battle_victory_score`: the last-state guard (`cwp_sit_<sit>_guard`) |

Conventions: exits are checked on the entry's monthly pulse, war first; every chapter change fires an event to everyone involved, with options by role; each status line carries a tooltip that lists the exits with their live counters (`cwp_sit_<sit>_exits_*_tt`). Halves are marked with a role variable (`cwp_sit_<sit>_role`), because a united country may change its tag. In an effect called from the entry's pulse there is no root country: save a script value with `save_scope_value_as` before using it as a modifier's multiplier.

**No button duplicates a game action.** Wars start through ordinary diplomatic plays (a player's) or a monthly weighted decision (an AI's); pacts through treaties, offered in events; peace through the peace screen. The armistice events are the fallback that keeps a stalled AI war from lasting forever.

## Korea (`kr`, the pilot)

Two Zones, then Two Republics (both sovereign), War (phases fighting, talks), Armed Truce (phases armed, engagement). One bar throughout: tension, with "Renewed war" at its full end in the armed truce and "Crisis" before it (the thresholds 30, 60 and 80 are in its tooltip).

- **Release:** Korean halves ask for independence after 913 days of occupation instead of 1,460 (`cwp_occ_request_gate`), the AI occupier leans to yes (+25), and the release brings no superpower defensive pact (`cwp_occ.2`, `cwp_occ.3`).
- **War:** in Two Republics, or in an armed truce at tension 80, the AI North weighs an attack each month (5%, times 1.6 with an army 1.5 times the South's, 1.3 after an American withdrawal, 1.3 when the Communists hold all China, 0.25 under a US pact), only with a motive: Soviet arms and a 1.2 army edge, or an American withdrawal and either. The AI South attacks at 1% with an army 1.5 times the North's.
- **Decisions:** US entry (AI weights 85 intervene, 10 supply, 5 stay out), crossing the parallel (70 to 30), PRC entry (70, 20, 10), prisoners, armistice text.
- **Without a war:** 36 months (decaying) with no motive or a US pact lead to the armed truce.
- **Endings:** `sit_kr` union, south, north, void.

The shared divided-nation template no longer opens for the pair (`cwp_tmpl_pair_in_bespoke_je`). It had been used because the bespoke Korea entries were removed on 2 December under the "no scripted history" rule; the 18 December exception supersedes that for Korea, Vietnam and Taiwan.

## China (`cn`)

The civil war (`je_cwp_chinese_civil_war`) is the first chapter and stays an entry of its own. When it has concluded with both governments standing, `je_cwp_sit_cn` opens in The Strait (phases crisis, crossing), or in Two Chinas (phases standoff, ties) if the Nationalists kept ground on the mainland.

- **The strait** lowers the PRC's naval invasion efficiency by up to 50%, down to nothing at three times the reference navy (the ROC's, at least 8 flotillas). The ROC gets the island fortress modifier while it holds no mainland state and is not communist; the modifier also halves the appeal of communism (martial law). When The Strait opens, the ROC's debt is cleared: it was owed on the mainland, and in the combined run of 24 December an island with the debt and army of all China probably went bankrupt before its coup (1952) and communist revolution (1953).
- **The Seventh Fleet** is an American decision (event, or button as a standing stance), asked when The Strait opens and, in either chapter, when a Korean war breaks out or on another motive every two years.
- **Out of The Strait:** 12 months without war under a patrol, a US pact or a PRC navy below twice the reference. **Back:** a bombardment of the offshore islands, or a fleet with no American guarantee, for 3 months.
- **Ties:** ten years without war, an opening both accept, 12 months of neutral relations. Union can be offered after 15 years of ties between aligned governments.
- **Ignored:** a Chinese government that does not hold China's permanent seat in the United Nations (`cwp_io_veto_un`; the Nationalists hold it until the People's Republic is admitted) pays legitimacy -2 after 24 months outside war and ties, -4 after 36 and -6 after 48. Neutral relations, the Improve Relations action toward the other, an opening (for 60 months), landing preparations or its own application to the United Nations end it at once; the count then falls month by month. If neither holds the seat, both pay. It applies to the AI too. `cwp_sit_cn_ignored_tick` uses this branch's own counter, not the shared `cwp_neglect` effect, because that effect is on another branch and this one must load alone.
- **Two communist governments** (`cwp_sit_cn_both_communist`): the ROC decides every five years whether to ask to join the People's Republic (cn.20, answered in cn.21; ending `union`), Washington is told (cn.22), and the Seventh Fleet and the American pact are no longer offered. Neither side can form China (`CHI`) while the other stands.
- **Endings:** `sit_cn` communist, nationalist, union, void. The civil war's own ledger is unchanged.

## Vietnam (`vn`)

The Indochina war is the first chapter and is unchanged. `je_cwp_sit_vn` opens when both Vietnams are independent: Two Vietnams, Insurgency, The Vietnam War, Paris Talks, and back to Two Vietnams ("ceasefire in place").

- **Elections:** the South is asked once after 18 months; AI refuses at 95 to 5, or 95 to 10 when it expects to win. If held, population times legitimacy decides.
- **Insurgency:** the North's Resolution 15 (standing stance). Its weight on the South follows the support for its communist movement, levels 1 to 3.
- **War:** AI North 3% a month in the insurgency or after a ceasefire; doubled when the South is weak and again when the Americans have left, halved under a US guarantee.
- **US ground war:** event, AI 60 commit (+15 with advisers in place, +10 with a communist PRC, times 0.1 after a first withdrawal). Weariness: 0.1 a week for each year of the war, at most 0.6.
- **Talks** after 6 months without a state changing hands and US war support at 35 or less (without Americans, both Vietnams at 50 or less). An agreed union is led by Hanoi if both are communist, by Saigon if neither is, otherwise by the more legitimate government. Accords give a truce of two years.
- **Endings:** `sit_vn` north, south, union, void.

Not built: a Geneva conference event inside the Indochina entry (owned by [decolonization.md](decolonization.md)); a revolt in the South that a patron can join (probe P5 was never run).

## Targets

In [outcome-targets.tsv](outcome-targets.tsv). Judge from ordinary runs, no dedicated batches (Jack, 19 December). China and Korea shares are the approved ones; the `sit_cn` and `sit_vn` rows are design estimates.

## Endings after a peace

In the combined run the North annexed the South in January 1950 and Korea closed as `void` in the same days: on the day of a peace, states, tags and the removal of the loser do not all happen at once. So a government counts as standing only while it holds a state (`cwp_sit_<x>_stands`), and `void` needs two monthly counts in a row (`cwp_sit_<x>_void`, hold `<x>_void`). All three entries do this.

**Surrender and peace** (engine report on 1.15.3, 31 December: `on_peace_agreement_signed_war_leader` also fires after a surrender, on the same day, and outcomes are read only every four days). None of the entries hooks a peace on_action. Instead:

- The monthly pulse moves a finished war on to a truce only when nobody has won (`cwp_sit_<x>_conquered` = no). A conquest or a subjugated loser waits for its ending.
- `on_capitulation` notes a surrender for two months (`cwp_sit_hap_<x>_surrender`). A surrender that leaves both standing gets its own text, not the armistice or ceasefire one.
- A union or an armistice answered weeks after the question takes effect only while the offer still stands, so a conquest in between is not recorded as a union.
- The Chinese Civil War counts a landless or subject loser as beaten (`cwp_ccw_roc_beaten`, `cwp_ccw_prc_beaten`), not as a standoff. `je_cwp_sit_cn` opens only after a standoff or a divided ending.
- A half that is a third country's subject still stands. Only a subject of the other half has lost.
- Nobody can form Vietnam (`VNM`) while the Indochina War entry is open: its monthly check takes a missing `c:DAI` for a French victory (since 31 December only while the French side still holds Vietnamese ground, else void).

The Korean tension bar starts at a fixed 40 and moves only by steps, so the report's bar fault (`set_bar_progress` in `immediate` does not stick) does not touch these three entries.

## Check in game

1. error.log: no new lines naming `cwp_sit`.
2. The panels of all three entries as each participant: status line on one line with a working tooltip, the counters in it, the Korean tension bar (red, "Tension" on the left, "Crisis" on the right, "Renewed war" once there is a truce), buttons not cut off.
3. Korea: both halves sovereign in 1948 to 1949; a war whose goals cover every state on both sides; the US joins by event; talks, armistice and the armed truce follow. The American-led side carries "Combined Command"; it becomes "United Nations Command" only when `cwp_sit_kr_un_mandate` holds, when the Security Council has authorized help for the South (check the swap in game after a vote).
4. China: the entry opens the month after a standoff; the strait modifier appears on the PRC; the Seventh Fleet stance starts and ends; "Unsettled Claim to China" appears on the government without the UN seat after 24 months and goes when relations reach neutral; both long status tooltips fit the screen. Watch the `sit_cn` shares, since an AI People's Republic outside the United Nations now loses up to 6 legitimacy.
5. Vietnam: the entry opens after a partition; Resolution 15 opens the insurgency; `state_pop_support_movement_communist_add` in a country modifier moves the southern movement (probe P14 left it open).
6. The occupation exits of other countries (Japan) still give their pact.
