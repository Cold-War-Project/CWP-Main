# Who leads a communist party-state

Branch `fix/council-republic-leaders` (4 Dec 2026, from the politics thread's run 9fb6f038c). Based on `fix/maoist-economy`, which edits the same ideology file.

## The problem

In run 9fb6f038c the Eastern bloc council republics had non-communist rulers. In 1950 CZH had a social liberal ruler, HUN a Christian Democrat and BUL a moderate; by 1970 HUN had a moderate, POL an ethno-nationalist and ROM a royalist. Without a communist ruler, the command-economy AI never adopts planning.

Root cause, from the 1950 save:

1. **The government never changed.** `je_cwp_peoples_democracy` succeeds through `cwp_sov.2`, which activates the council republic and the single-party law but leaves the 1946 governing IGs in office. In HUN, ROM and BUL that was Rural Folk with about 60% clout, led by a Christian Democrat (Nagy), a royalist and a moderate (Petkov). In CZH and HUN the communist-led unions were not in government at all. The ruler comes from the governing IGs.
2. **Leader generation favors non-communists.** The vanilla ideologies the mod keeps carry large weights (royalist up to 150, ethno-nationalist 100 and more, moderate 50) and nothing lowers them under a council republic. The mod's communist currents weigh 10-25 (Marxist-Leninist +10 only with a command economy already in place). As the 1946 leaders die, the generated ones are rarely communist.

## The fix (general, no tags, no forced outcome)

- **The party's monopoly of government** (`common/on_actions/cwp_party_state_on_actions.txt`, `common/scripted_effects/cwp_party_state_effects.txt`). It applies when a council republic and the single-party law are both in force (`cwp_party_state_monopoly`), checked as either law activates. The leading communist-led IG is the most powerful non-marginal IG whose leader belongs to a communist current (`cwp_party_state_communist_leader`: Marxist-Leninist, neocommunist, market socialist, Maoist, communist, vanguardist). That IG forms the government:
  - **With parties:** through vanilla's own lever. `set_only_legal_party_from_ig` makes its party the only legal one, and vanilla's single-party reshuffle follows: IGs outside the party leave, IGs in it join.
  - **Without parties** (no elections yet, the usual 1946 satellite): the communist-led IGs form the government, and the others leave it.
  - **The ruler:** if the ruler is not communist and the leading IG's leader is, that leader becomes ruler, as vanilla's Bolshevik content does under a council republic.
  - **No candidate:** if no non-marginal IG qualifies, nothing changes.
- **Which IG leads (#858, 19 Dec 2026).** `cwp_party_state_pick_lead_ig` picks it. With parties, the strongest communist-led IG that has a party of its own; if none has one, the single-party law's own choice stands. Without parties, the strongest communist-led IG. The sovietization event `cwp_sov.2` calls the same effect before the law flips, falls back to Organized Labor when no communist-led IG has a party, and hands the IG to vanilla's `sps_dominant_party_ig_var`, so the law's on_activate makes that party the only legal one instead of the ruler's. With the Organized Labor fallback and a non-communist leader, the ruler is not changed and may sit outside the party.
- **Party cadres as leaders** (`interest_group_leader_weight` of `ideology_cwp_marxist_leninist`, `_maoist`, `_neocommunist`, `_market_socialist`): +100 for an IG in government under communist-state laws (`cwp_party_state_ig`, built on the IG ideology-shift thread's `cwp_ideo_has_communist_state_laws`). It is a weight, not a filter: non-communist leaders remain possible, and the reform currents keep the 1980s reform path open once their own unlock conditions hold. Each ideology's own `interest_group_leader_trigger` (decision 11 of the IG ideology-shift thread) still decides which IGs may have it.

## Not done here

- No yearly re-check: if the AI later brings a non-communist-led IG into a single-party government, nothing removes it.
- Rural Folk, Devout and the business IGs cannot have a communist-current leader under decision 11. Under the monopoly they stay out of government.
- Untested in game; check the next observer run's 1950 and 1970 rulers in the satellites (`tools`: the leader parser used here reads `country_manager`, `interest_groups` and `character_manager` of a debug save).
