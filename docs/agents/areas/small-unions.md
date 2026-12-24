# Unions of small newly independent states (`cwp_small_union_`)

Owner: outcome-variance thread, 19 Dec 2026. Branch `local/unions`.

## Why

The history review of the after-action reports found Somaliland (British protectorate in 1946) and Fezzan (French occupation) surviving as rump states to 1991 in every run, where in reality British Somaliland joined Somalia in 1960 and Fezzan joined Libya in 1951. A tag script would be scripted history, so this is a general rule that any country can meet.

## Existing mechanisms checked first

- Major pan-national unions (`cwp_union_`, [major-unions.md](major-unions.md)): a journal entry, a lead, a unification war; four fixed formations. Not reused: a different scale and a different shape. The small unions are separate files and variables, and need no war.
- Fragmentation (`cwp_frag_`) only splits states.
- Occupation exit (`events/cwp_postwar_settlement_events.txt`, option `cwp_occ.1.h`): a Fezzan, Eritrea or Ryukyus fragment may rejoin its parent once the parent is sovereign, with the occupier's consent, tag-listed (`cwp_occ_is_fragment`) and at AI weight 15 among the options. Left as it is. Once the Fezzan is free by any road (this option included) it has an open window here too.

## The rule

1. **Window.** When a former colony or protectorate becomes independent (`on_become_independent` with `cwp_former_colony`, plus a monthly safety net for a freed colony) it gets the permanent mark `cwp_small_union_emerged` and an 8-year timed variable `cwp_small_union_window` (`cwp_small_union_open_window`).
2. **Candidate.** Inside the window the state is a seeker (`cwp_small_union_seeker`: sovereign, not at war, not on cooldown) if some country is a partner (`cwp_small_union_partner`): independent, not at war or in a truce with it, no rivalry either way, adjacent, **at least as populous**, sharing one main people (a primary culture of both that is 20% or more of the seeker's population and 30% or more of the partner's), with relations above poor and no claim either way, and itself emerged from tutelage (`cwp_small_union_emerged` or `cwp_former_colony`), in the same Cold War camp (both east, both west or both outside, `cwp_small_union_same_camp`), and not a divided nation or German-question state (`cwp_small_union_not_divided`: `cwp_tmpl_dn_other`, `je_cwp_tmpl_divided_nation`, the German JEs). The seeker has under two million people; the offer checks the partner's conditions again when it arrives. A country is never offered a union with the one it left or was divided from (`cwp_su_seceded_from`, set on `on_secession_start`, by the partition of India and when Laos and Cambodia leave the Indochinese federation; `cwp_partition_successor`, `cwp_frag_successor`). The emerged condition keeps the rule to the decolonization cohort (Somaliland and Somalia, Fezzan and Libya, Tanganyika and Zanzibar, Rwanda and Burundi) and leaves established states (Iraq, Egypt) out.
3. **Roll.** Monthly, 4% per seeker with a partner (about 97% over the window); the most populous partner is chosen. `cwp_small_union.1` goes to the small state: propose a union, or keep its own flag (modifier `cwp_small_union_sovereign`, 3-year cooldown). A proposal is offered to the larger state as `cwp_small_union.2`: accept (`annex_with_incorporation`, modifier `cwp_small_union_unification`), refuse (relations -15, modifier `cwp_small_union_rebuffed` on the proposer, 4-year cooldown) or name a commission (relations +15, the question returns in 6 months).
4. **AI weights (motives).** Proposal: base 60, +10 the partner is also newly independent, +10 similar regime (monarchy, republic, council republic or autocracy), +5 poorer than the partner, +10 relations cordial or better. Keeping the flag: base 30, +15 regimes differ, +10 relations below amicable. Acceptance: base 50, +15 both newly independent, +10 similar regime, +10 relations cordial or better, +5 the partner is the larger, -10 we are a new nation ourselves. Refusal base 15 (+15 regimes differ, +10 cool relations); commission 15.
5. **Record.** The absorbing state keeps `cwp_small_union_year` (the year) and the global `cwp_small_union_count` counts unions, both save-readable. This is not a journal entry ending, so no `cwp_record_ending` call.

## Expected effect

Somaliland and Somalia (both colonial subjects, `cwp_former_colony` when freed) and Fezzan and Libya (see below): about 55 to 70% when both are independent during each other's window, none otherwise. Rough estimate: offer about 90 to 97%, proposal about 70 to 80%, acceptance about 60 to 75% with one retry after a commission. Not calibrated: this needs observer runs. Open: Somaliland's and Somalia's independence years may not overlap in a run; Fezzan depends on the occupation exit freeing it.

## Not verified in game

`on_become_independent` and `on_secession_start` roots (copied from `cwp_decolonization_on_actions.txt`), `save_temporary_scope_as` inside a limit, `ordered_country` with `max = 1` inside `random`, `annex_with_incorporation` of an independent state and the event popups. GUI check: events `cwp_small_union.1` and `.2` (three options in `.2`, long description).

Files: `common/scripted_triggers/cwp_small_union_triggers.txt`, `common/scripted_effects/cwp_small_union_effects.txt`, `common/on_actions/cwp_small_union_on_actions.txt`, `common/static_modifiers/cwp_small_union_modifiers.txt`, `events/cwp_small_union_events.txt`, `localization/english/cwp/union/cwp_small_union_l_english.yml`.

## Fix-up (19 Dec 2026, reviewer findings)

Occupation releases and secession starts no longer open a window (GER/DDR and NRK/STK could have reunified peacefully, and seceders could rejoin their parent). Fezzan is freed by the occupation exit, whose own rejoin option (cwp_occ.1.h) already covers Fezzan-Libya, so nothing is lost there. Pairs must share a camp or both be non-aligned.

## Fix-up (24 Dec 2026, run 60269e37e to 1962)

India absorbed Pakistan in April 1949 (75 million people, claims on Kashmir, relations at -50 since the partition), and Indochina absorbed Laos in June 1948. An older run (pb-44d74fa96) lost Pakistan the same way. The rule only asked for one shared entry on the two lists of primary cultures: Punjabi (about 3% of India after the partition, added at independence because half of Delhi is Punjabi, see [handover.md](handover.md)) and Lao (3% of Indochina). It also never tested that the "small" state was small, and `cwp_su_seceded_from` was set for wars of secession only, not for a country created by an agreed division. Now all three are tested. By the 1946 populations Somaliland and Somalia (76 and 62% Somali), Zanzibar and Tanganyika (77 and 58%), and Fezzan and Libya (24 and 32% Maghrebi) still qualify. Rwanda and Burundi (over four million each) no longer do. Libya with Tunisia, and Gambia or Guinea-Bissau with French West Africa, also fit the rule and are left in.
