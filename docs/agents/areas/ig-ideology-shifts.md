# IG ideology shifts 1946-2046

How interest-group (IG) ideologies change over the campaign. Design: the judged proposal rev. 4 (2026-12-02, kept outside the repo in the Forge design notes, `ig-ideology-shifts/04-judged-proposal.md`). Jack accepted every recommendation except decision 12 (the professions prefer suffrage to technocracy). His rules for this area:

- No forced outcomes: shifts come from laws, start laws and (phase 2) conditional events with real choices.
- The Educated Professionals (`ig_intelligentsia`) stay a free-minded intellectual class. No start rule or regime event changes their ideologies; regimes may only repress them. Regime-servant shifts land on the Bureaucratic Apparatus (`ig_bureaucrats`).
- Player-visible names use established literature terms; American spelling.

## Phase 1 (built, branch `feat/ig-ideology-shifts`; not yet run in game)

| Item | Where | Keys |
|---|---|---|
| Three new IG ideologies (not in any start list; added by rules and hooks) | `common/ideologies/cwp_interest_group_ideologies.txt`, loc `localization/english/cwp/cwp_interest_group_ideologies_l_english.yml` | `ideology_cwp_social_democratic` (unions after Bad Godesberg), `ideology_cwp_political_islam` (Devout; Islamized apparatus), `ideology_cwp_party_apparatus` ("Nomenklatura") |
| Decision 12 | same file | `ideology_cwp_professional_managerial`: universal suffrage strongly approve, technocracy approve; renamed from "Technocratic" to "Professional-Managerial" (Ehrenreich, 1977) |
| P1-1a End of monarchy (bug fix) | `zz_vanilla_journal_entries.txt` (`je_abolish_monarchy`), `zz_vanilla_scripted_effects.txt` (`transition_off_of_monarchy_effects`), `common/on_actions/cwp_ig_ideology_on_actions.txt` | No longer strips `liberal`. `cwp_ideo_on_law_activated` (chained `on_law_activated`, after the 1946 setup): a presidential, parliamentary or council republic or corporate state runs `cwp_ideo_monarchy_fell` (landowners paternalistic -> republican_paternalistic); `law_monarchy` runs `cwp_ideo_monarchy_restored` (exact reverse) |
| P1-1b Workers' self-management (bug fix) | `common/laws/00_labour_associations.txt` (`law_factory_councils` on_activate/on_deactivate), `zz_vanilla_amendments.txt` (`amendment_factory_councils`) | `cwp_ideo_councils_shift` (unions +socialist; party-states also -free unionism; sets `cwp_ideo_councils_var` only if it added socialist), `cwp_ideo_councils_revert` (established democracy only: +free unionism, -socialist). Amendment `possible`: communist state, revolutionary, or cooperative ownership; no longer adds the character ideology `ideology_communist` |
| P1-0 Start baseline, rules S1-S8 with S4b | `common/scripted_effects/cwp_ig_ideology_effects.txt`, called from `common/history/global/cwp_ig_ideologies_1946.txt` | `cwp_ideo_apply_baseline` = `cwp_ideo_baseline_<ig>` for trade_unions, armed_forces, bureaucrats, devout, industrialists, landowners. Global var `cwp_ideo_baseline_done_var` is set after the 1946 pass; from then on each IG's `on_enable` runs its own part (countries created in game). S3 revert markers: `cwp_ideo_party_army_var`, `cwp_ideo_party_apparatus_var` |
| Decision 11: apparatus leaders (additive) | `common/interest_groups/cwp_bureaucrats.txt`; leader triggers in the ideology files | `ideology_cwp_marxist_leninist`, `_neocommunist`, `_market_socialist`, `ideology_modernizer_leader`, `ideology_positivist`, `ideology_cwp_kemalist`, `_baathist` now admit `ig_bureaucrats`; the five regime currents (all but modernizer and positivist) only when the country is a party-state (`cwp_is_party_state`), so a democracy's civil service never gets a communist leader (which would also make `cwp_communists_in_government` true) |
| Dead drift events retired | `events/cwp_ideology_drift_events.txt` (hidden stubs), `common/on_actions/cwp_ideology_drift_on_actions.txt` deleted | Ids `cwp_ideo.1-6` reserved for phase 2 (.1/.2 P1-6, .3/.4 P1-10, .5 P2-12, .6 P2-13). `cwp_ideo_internal_strife` modifier kept |

Start-rule results (1946 starting lists: business plutocratic, laissez_faire, organized_employers; Devout pious, moralist, social teaching; landowners paternalistic, commercial, patriarchal; apparatus managerial, state_paternalism, statist):

| Rule | Condition | Change |
|---|---|---|
| S1 | council republic or command economy | unions -free unionism, +populist, +socialist (moved here from the unions' on_enable) |
| S2 | not S1, `cwp_communists_in_government` | unions +socialist |
| S3 | council republic and command economy | army jingoist -> socialist; apparatus managerial -> party_apparatus |
| S4 | corporate state and state religion | Devout social teaching -> corporatist |
| S4b | corporate state | apparatus managerial -> corporatist |
| S5 | no `law_monarchy` or variant (colonial administration stays under a crown; the doc's `country_has_monarchy_law` tests the exact law), not `cwp_cw_is_communist_state` | landowners paternalistic -> republican_paternalistic |
| S6 | Devout, not S4 | universal suffrage: -moralist (2 left); otherwise social teaching -> patriarchal |
| S7 | no `law_cwp_social_partnership` | business organized_employers -> individualist |
| S8 | landowners | commercialized agriculture: drop the paternalistic pole (2 left); otherwise commercial -> hierarchic |

Two IGs at 2 ideologies (democratic Devout, commercial landowners) is decision 10. No rule takes an IG below 2.

## Choices made in implementation

- P1-1a hooks `on_law_activated` instead of each law's `on_activate`: `law_monarchy` carries two `on_activate` blocks (vanilla does too) and the hook also catches revolutions and regime changes. The swap is state-based (paternalistic present, a republic law becomes active) rather than reading a "monarchy was held" marker; after S5 every non-communist republic already holds republican_paternalistic, so the swap only acts on a real end of monarchy, or on a former communist state becoming a parliamentary or presidential republic (then also right). Like S5 it skips a country that is a communist state after the change. `law_theocracy` is not in the list (as in the doc): Iran 1979 leaves the landowners paternalistic; revisit with P2-11. The optional "crowned republic" restoration choice is not built.
- The amendment's `on_deactivate` skips the reversal while `law_factory_councils` itself is active.

## Unverified (needs the load check and an observer run)

- That global history runs after characters and amendments, so S2's `cwp_communists_in_government` (reads IG leaders) sees the 1946 leaders.
- That IG `on_enable` for a country created in game runs after its laws are set (otherwise S7 or S8 may read a lawless country).
- That `on_law_activated` does not fire on 1946 history laws after `game_date > 1946.1.2` (the hook is gated on that).
- IG ideology changes move party membership in nearly every country: party `join_weight` blocks read the changed ideologies (paternalistic: agrarian, conservative, free trade, fascist, military parties and `zz_vanilla_political_lobbies.txt`; individualist: conservative, free trade, liberal, social democrats; moralist: conservative; patriarchal and corporatist: military, conservative, fascist, religious parties and `00_ideological_movements.txt`; socialist and populist: radical). Watch party shares in the observer run.
- `REPLACE:je_social_revolution` (older code) removes `ideology_socialist` from every IG on failure, which would undo S1-S3 and the councils shift (no IG drops below 2). The design drops that effect; not yet changed.

## Phase 2 and later

P1-2 to P1-10, P2-11 to P2-15 and the counters, locks and global flags of design section 5.0 are not built. Pop-weight changes (decision 13) belong to the IG-attraction work.
