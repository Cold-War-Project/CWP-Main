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
| Decision 11: apparatus leaders (additive) | `common/interest_groups/cwp_bureaucrats.txt`; leader triggers in the ideology files | `ideology_cwp_marxist_leninist`, `_neocommunist`, `_market_socialist`, `ideology_modernizer_leader`, `ideology_positivist`, `ideology_cwp_kemalist`, `_baathist` now admit `ig_bureaucrats`; Kemalist and Ba'athist only in a party-state (`cwp_is_party_state`); the three communist currents (Marxist-Leninist, neocommunist, market socialist) only in a communist party-state (`cwp_ideo_has_communist_state_laws`: `cwp_ideo_is_communist_party_state` = council republic or single party under a communist ruler (`cwp_ideo_has_communist_ruler`); also a planned single-party state while it has no ruler, for the succession after a ruler's death). Reading the ruler is self-reinforcing (an apparatus leader may be the ruler) but cannot start a communist regime. A democracy's or a non-communist one-party state's apparatus never gets a communist leader, which would make `cwp_communists_in_government` true and could make the country a communist state through its ruler |
| Dead drift events retired | `events/cwp_ideology_drift_events.txt` (hidden stubs), `common/on_actions/cwp_ideology_drift_on_actions.txt` deleted | Ids `cwp_ideo.1-4` reused in phase 2, `.5` (P2-12) and `.6` (P2-13) in phase 3. `cwp_ideo_internal_strife` modifier kept |

Start-rule results (1946 starting lists: business plutocratic, laissez_faire, organized_employers; Devout pious, moralist, social teaching; landowners paternalistic, commercial, patriarchal; apparatus managerial, state_paternalism, statist):

| Rule | Condition | Change |
|---|---|---|
| S1 | communist party-state (`cwp_ideo_is_communist_party_state`) or command economy | unions -free unionism, +populist, +socialist (moved here from the unions' on_enable) |
| S2 | not S1, `cwp_communists_in_government` | unions +socialist |
| S3 | communist party-state (`cwp_ideo_is_communist_party_state`) with a command economy (RUS, MGL, YUG, ALB in 1946; other communist party-states get it at runtime by choice through `.7`/`.8`, which never require the plan) | army jingoist -> socialist; apparatus managerial -> party_apparatus |
| S4 | corporate state and state religion | Devout social teaching -> corporatist |
| S4b | corporate state | apparatus managerial -> corporatist |
| S5 | no `law_monarchy` or variant (colonial administration stays under a crown; the doc's `country_has_monarchy_law` tests the exact law), not `cwp_cw_is_communist_state` | landowners paternalistic -> republican_paternalistic |
| S6 | Devout, not S4 | universal suffrage: -moralist (2 left); otherwise social teaching -> patriarchal |
| S7 | no `law_cwp_social_partnership` | business organized_employers -> individualist |
| S8 | landowners | commercialized agriculture: drop the paternalistic pole (2 left); otherwise commercial -> hierarchic |

Two IGs at 2 ideologies (democratic Devout, commercial landowners) is decision 10. No rule takes an IG below 2.

## Choices made in implementation

- P1-1a hooks `on_law_activated` instead of each law's `on_activate`: `law_monarchy` carries two `on_activate` blocks (vanilla does too) and the hook also catches revolutions and regime changes. The swap is state-based (paternalistic present, a republic law becomes active) rather than reading a "monarchy was held" marker; after S5 every non-communist republic already holds republican_paternalistic, so the swap only acts on a real end of monarchy, or on a former communist state becoming a parliamentary or presidential republic (then also right). Like S5 it skips a country that is a communist state after the change. `law_theocracy` is not in the list (as in the doc): Iran 1979 leaves the landowners paternalistic. Phase 3 left this as is: the design's P2-11 adds no landowner rule. The optional "crowned republic" restoration choice is not built.
- The amendment's `on_deactivate` skips the reversal while `law_factory_councils` itself is active.

## Unverified (needs the load check and an observer run)

- That global history runs after characters and amendments, so S2's `cwp_communists_in_government` (reads IG leaders) sees the 1946 leaders.
- That IG `on_enable` for a country created in game runs after its laws are set (otherwise S7 or S8 may read a lawless country).
- That `on_law_activated` does not fire on 1946 history laws after `game_date > 1946.1.2` (the hook is gated on that).
- IG ideology changes move party membership in nearly every country: party `join_weight` blocks read the changed ideologies (paternalistic: agrarian, conservative, free trade, fascist, military parties and `zz_vanilla_political_lobbies.txt`; individualist: conservative, free trade, liberal, social democrats; moralist: conservative; patriarchal and corporatist: military, conservative, fascist, religious parties and `00_ideological_movements.txt`; socialist and populist: radical). Watch party shares in the observer run.

## Phase 2 (built, same branch; not yet run in game)

Events `cwp_ideo.N` in `events/cwp_ideology_drift_events.txt` (loc `localization/english/cwp/government/cwp_ideology_drift_l_english.yml`), helpers in `common/scripted_effects/cwp_ig_ideology_effects.txt`, detector in `common/on_actions/cwp_ig_ideology_on_actions.txt`, IG-scoped modifiers in `common/static_modifiers/cwp_ideology_drift_modifiers.txt`.

| Item | Events | IG: shift | Options |
|---|---|---|---|
| P1-2 Party army | `.7` | AF jingoist -> socialist (marker `cwp_ideo_party_army_var`) | political officers (BU "Political Commissars") / keep the officer corps |
| P1-3 Nomenklatura | `.8` | BU managerial -> party_apparatus (`cwp_ideo_party_apparatus_var`) | cadre lists (+`cwp_amendment_nomenklatura`, only when the leading-role amendment is in force) / purge the old intelligentsia / leave the universities alone / keep the old civil service |
| P1-4 Thaw | `.9` | BU party_apparatus -> managerial (socialist under cooperative ownership) | socialism with a human face (revokes the nomenklatura amendment) / economic reform, political control / normalization (tightens free speech, repression, legitimacy) |
| P1-5 End of the party-state | hidden `.19`, then `.10` (BU), `.11` (TU) | automatic: army back to jingoist, nomenklatura and leading-role amendments revoked, IN repression lifted; BU privatization or kept; TU democratic left / refoundation (former communist state) or leave / stay with the old party | |
| P1-6 Bad Godesberg / Winter of Discontent | `.1` / `.2` | TU proletarian <-> social_democratic | Godesberg / Clause IV stays / turn to austerity (government path); rank and file / leadership holds |
| P1-7 Eurocommunism / communist-led unions | `.12` / `.13` | TU -socialist (+free unionism) / +socialist | Eurocommunism / historic compromise (Chile flag only) / loyalty to the socialist camp; communists take the unions / the split |
| P1-8 Bureaucratic Authoritarianism | JE `je_cwp_bureaucratic_authoritarianism` (`common/journal_entries/cwp_bureaucratic_authoritarianism.txt`), `.14`, `.15`, `.16` | BU corporatist -> managerial (development) or managerial -> laissez_faire (stabilization; later debt crisis offers the pragmatic turn back) | universities: take over (IN repression) / leave the faculties |
| P1-9 Free Officers / infitah | `.17` / `.18` | AF jingoist <-> socialist (`cwp_ideo_free_officers_var`) | Free Officers / purge / caretaker junta; infitah / keep the course |
| P1-10 Christian democracy / Vatican II | `.3` / `.4`; reverse in `cwp_ideo_on_law_held` | DE moralist -> solidarity; corporatist -> solidarity after the council; theocracy or state atheism: solidarity -> moralist | Christian democracy / integralism; aggiornamento / bishops stay |

JE pattern: condition checklist (vanilla `je_zaibatsu`), no bar. Shown to non-democratic, non-communist countries with `macroeconomics`; activates on a debt crisis (`scaled_debt >= 0.3`, default, IMF programme) or a new junta (`recent_coup_or_revolution_var` + army in government). Completion (civil service, interventionism or national champions, public schools, BU not marginal, no movement in revolt) fires `.14`; universal suffrage ends it (neutral colour); timeout 10 years with a 10-year cooldown, after which the yearly tick re-adds the JE when its own shown and possible conditions hold (`cwp_ideo_ba_timed_out_var`; a concluded JE may not re-activate by itself, unverified). Junta path: the army joins the government and `cwp_amendment_military_guardianship` is added when the army law allows it.

Shared delivery (design 5.0):
- Yearly detector `cwp_ideo_yearly` (chained on `on_yearly_pulse_country`): `cwp_ideo_yearly_tick` first, then one `random_events` roll per item (35 for P1-2/P1-3/P1-9, 50 for P1-4, 20 for the rest). Every popup also has a 5-year cooldown.
- Counters: `cwp_ideo_tu_opposition_years` (reset when the unions enter government), `cwp_ideo_sol_falling_years` (+1 on a falling year, -1 otherwise; the doc did not say how a rise counts).
- Timed markers: `cwp_ideo_new_council_republic` (3 y), `cwp_ideo_new_universal_suffrage` (3 y), `cwp_ideo_new_censorship` (3 y, only when it replaced outlawed dissent, read through `cwp_ideo_had_outlawed_dissent`), `cwp_ideo_new_free_speech` (3 y), `cwp_ideo_communists_in_govt_recent` (10 y), `cwp_ideo_af_outside_govt_recent` (10 y).
- Locks: `cwp_ideo_lock_tu/_af/_de/_ind` (10 y), set by every event shift **and by every refusal option** (a refusal holds for the lock's term). The apparatus has per-axis locks: `cwp_ideo_lock_bu_party` (5 y) on the nomenklatura/Thaw axis (`.8`, `.9`; the refusals `.8` e 10 y, `.9` c 5 y), so a satellite's Thaw can follow its cadre lists within the decade; `cwp_ideo_lock_bu_market` (10 y) only on `.16` b. The takeover (`.14`) and the Islamization (`.22`) set no apparatus lock: `.16` is `.14`'s own reverse (it waits 5 years after the stabilization plan, `cwp_ideo_monetarist_recent`), `.22`'s reverse is law-driven. Law-hook reversions ignore all locks. P1-3 ignores the party-axis lock after an unsanctioned satellite reform (`cwp_ideo_reform_unsanctioned_var`, 5 y) or a bloc crushing (`cwp_ideo_bloc_crushed_recent`, 5 y).
- Global flags (`cwp_ideo_on_yearly_global`, on `on_yearly_pulse`): `cwp_ideo_bloc_intervention` (10 y), `cwp_ideo_council_convoked` / `_in_session` (3 y) / `_concluded`. `cwp_ideo_left_govt_overthrown` (10 y) is set by the country tick when a coup removes a government that had communists in it within 2 years.
- P1-5 hook: `cwp_ideo_party_state_ending` in the `on_deactivate` of `law_council_republic` and `law_single_party_state`; `.19` fires a day later and checks the country really left the party-state.

### Choices and deviations

- The tick and the events of one yearly pulse may run in either order, so counters can lag a year; the Chile check (`var:recent_coup_or_revolution_var <= 1`) allows for the vanilla yearly increment.
- P1-5 TU option (a) also swaps proletarian -> social democratic (the doc adds it next to proletarian, leaving both poles). The non-communist branch (c) has a second option so the event is a choice.
- P1-6 (c) gives the unions approval -5, not the doc's -10, for 5 years.
- P1-6 (b) removes the unions' leader (the doc's "leader replaced"); the engine picks the successor.
- P1-4 satellite rule: a reform while the camp leader's apparatus still holds party_apparatus (and the camp has not collapsed) sets `cwp_ideo_reform_unsanctioned_var`, which lets P1-3 normalize it within 5 years, instead of blocking the reform outright.
- P1-4 under cooperative ownership leaves BU `socialist` and sets `cwp_ideo_bu_socialist_var`; at the end of the party-state `.10` treats that pole like the nomenklatura (`cwp_ideo_bu_holds_regime_pole`).
- `.10` option b ("the apparatus keeps the state") holds 10 years (`cwp_ideo_apparatus_kept_var`); then the yearly detector re-offers `.10` (roll 20) while the apparatus still holds its regime pole. `.10` needs `cwp_ideo_post_party_state_var`, set by `.19` on a real end of the party-state, so it never fires in a state that is communist through its ruler alone.
- Corporate state at runtime: `cwp_ideo_on_law_activated` applies S4b/S4 when `law_corporate_state` activates (`cwp_ideo_corporate_state_began`: BU managerial -> corporatist; under a state church the Devout social teaching, else patriarchal, -> corporatist) and reverses them when any other governance law activates (`cwp_ideo_corporate_state_ended`: BU -> managerial; Devout -> social teaching under universal suffrage, else patriarchal). Portugal 1974 and Spain 1977 no longer keep a Movimiento apparatus.
- `.14` b (stabilization plan) also moves a corporatist apparatus to laissez_faire (Spain 1959), so `.16` can follow.
- P1-1a: colonial administration restores paternalism like `law_monarchy`, and every other non-communist form of government (theocracy and chiefdom included) removes it, as S5 does.
- The Bureaucratic Authoritarianism JE is also re-added after its democratization outcome, once the country is no longer a democracy and a crisis or junta follows.
- Muslim democrats (`.23`) can turn back to political Islam through `.21` after their 10-year lock if a shock or mass radicalism follows: legible, both ways locked; for Jack to judge.
- `.7` AI weights read simulation state (the camp leader's army holding the socialist pole, an orthodox ruler, a powerful apparatus; against: a powerful army, the army in government), not camp membership.
- `.3` (Christian democracy) needs a state religion of Christian heritage (`cwp_ideo_is_christian_state`).
- P1-8: `cwp_amendment_military_guardianship` already has `possible = { always = yes }`, so "becomes enactable" is delivered as a grant in the junta branch. "The universities" follows only options (a)/(b) of `.14`.
- P1-9 "colonial war 6+ years" is any war of 72+ months (`any_scope_war`); there is no colonial-war marker.
- P1-10 council flag: 1959 is a date gate on possibility only (decision 14); the flag's only reader is `.4`, which needs unrest and a choice. Its conditions can fail: half of the Catholic-majority democracies with a Christian-democratic Devout (true from the start through S6, fails only if Catholic democracy collapses), and at least one Catholic state with corporatist Devout (the problem the council answered and `.4`'s audience). In a run where Iberia's corporate states hold, the council is convoked on 1959.1.1.
- `.11` has a `default_option` on one option of each mutually exclusive branch.

### Overlap with queued branches

- `feat/ebloc-content` (succession, Secret Speech, bloc crisis, normalization) changes no IG ideology. P1-4 reads its signals as extra triggers: `cwp_ebloc_destalinized_var`, `cwp_ebloc_reform_course_var`, overlord `cwp_ebloc_thaw_var`; `cwp_ideo_yearly_global` copies `cwp_ebloc_crushed_var` into `cwp_ideo_bloc_crushed_recent` and the global `cwp_ideo_bloc_intervention`. None of its events are re-created. Its `cwp_ebloc.12` "Normalization" and its decision coexist with `.9` option (c) and P1-3's re-fire.
- `feat/western-europe` has no Bad Godesberg, Christian democracy or Vatican II content. P1-7 reads its Eurocommunist turn (`cwp_nl_eurocommunism_done`, set by `cwp_nl.3`); its historic-compromise JE outcome (`cwp_nl_national_solidarity`) is a party-level twin of `.12` option (b). No coup-against-the-left signal exists there, so the Chile flag comes from this branch's tick.
- Until those branches land, the variable checker will report the `cwp_ebloc_*` and `cwp_nl_*` reads as used but never set.

### Unverified (phase 2)

- Whether `add_amendment` (via `cwp_add_start_amendment`) honours the amendment's `possible`.
- Whether a law's `on_deactivate` fires when a revolution or regime change replaces it.
- Order of the `effect` and chained `random_events` inside one on_action; two `default_option`s in `.11`.
- Whether the SoL thresholds (15 for Godesberg, below 10 for P1-7 add) are reachable on the mod's SoL scale.
- Every new GUI string (JE conditions, headers, event options) needs the in-game screenshot check.

## Phase 3 (built, same branch; not yet run in game)

Same files as phase 2, plus `cwp_ideo_has_landed_estates` in `common/scripted_triggers/cwp_ig_ideology_triggers.txt`. Rolls are 20 each (`cwp_ideo_yearly_political_islam`, `_social_partnership`, `_solidarity`, `_party_unions`); every popup has a 5-year cooldown except the law-fired `.6` and `.22`.

| Item | Events | IG: shift | Options |
|---|---|---|---|
| P2-11 Islamic revival | `.21` (yearly) | DE moralist -> `cwp_political_islam` (`cwp_ideo_devout_to_political_islam`) | Islamic revival / quietist clergy (no shift) / Islamization from above (autocracy + army in government; +momentum for `movement_religious_majority`) |
| P2-11 the apparatus under theocracy | law hook, then `.22` (30 days) | `law_theocracy` in a Muslim state (`country_is_islamic`, vanilla trigger: state religion sunni, shiite or ibadi): DE to political Islam at once; BU managerial -> political Islam by choice (`cwp_ideo_islamized_apparatus_var`) | Islamize the ministries / and close the universities (IN repression only) / keep the technocrats. Repealing theocracy returns BU to managerial (`cwp_ideo_theocracy_ended`) |
| P2-11 Muslim democracy | `.23` (yearly) | DE political Islam -> solidarity | Muslim democracy / old leadership keeps the movement |
| P2-12 social partnership | `.5` (yearly) | IND individualist -> organized_employers (lock `cwp_ideo_lock_ind`) | social partnership / fight the unions |
| P2-12 neoliberal turn | `.20` (yearly) | IND organized_employers -> individualist | there is no alternative / concerted action (halves `cwp_ideo_sol_falling_years`) / Chicago Boys (autocracy; arms P1-8 for 5 years through `cwp_ideo_chicago_boys_var`: a third activation path of the JE and option `.14` b) |
| P2-13 land to the tiller | law hook, then `.6` | LO paternalistic (or republican) -> commercial; shares option also drops hierarchic | shares in state enterprises (IND clout) / land bonds (LO approval -10) / expropriation (no shift). Reverse, law-driven: tenancy, latifundia, manorialism or serfdom re-enacted after a compensated reform (`cwp_ideo_land_reform_var`) gives hierarchic + paternalism back and drops commercial |
| P2-14 independent unions | `.24` (yearly) | TU -populist, -socialist, +free unionism (`cwp_ideo_unions_independent`) | sign the agreement / martial law (`cwp_martial_law` on the country 3 y; `cwp_ideo_martial_law_regime` on BU and AF, `cwp_ideo_union_delegalized` on TU; counters kept) / register under the leading role (only with `cwp_amendment_leading_role_of_the_party`; TU enters government) |
| P2-15 party auxiliaries | `.25` / `.26` (yearly) | TU free unionism <-> populist (`cwp_ideo_party_unions_var`) | sector of the party / arm's length (TU leaves government; hidden if no other IG governs) / merge by law (single party: activates `law_corporatized_unions`); reverse: break with the party / old alliance holds |

New markers: `cwp_ideo_had_landed_estates` (2 y; set at any enactment start and by the yearly tick while a landed-estate law is held, cleared when the reform fires or commercial or collective farming replaces it), `cwp_ideo_new_peasant_proprietorship` (5 y, the White Revolution shock), `cwp_ideo_new_corporatized_unions` and `cwp_ideo_new_right_to_associate` (5 y), `cwp_ideo_de_outside_govt_recent` and `cwp_ideo_tu_outside_govt_recent` (5 y, yearly tick). The land-reform hook is `cwp_ideo_on_law_enactment_started` (chained on `on_law_enactment_started`) plus branches in `cwp_ideo_on_law_held`; the theocracy-repeal check runs before that file's else_if chain.

### Choices and deviations (phase 3)

- **Lobbying** (built on `fix/ig-ideology-polish` once `feat/lobbying-regulation` landed). `.20`: `law_corporatized_lobbying` blocks the event (trigger) and `law_unregulated_lobbying` multiplies the AI weight of both shift options (a, c) by 1.5, the design's lobbying branch. The yearly roll weight stays fixed (`random_events` weights take no conditions). `.5`, which the design gives no lobbying branch: corporatized lobbying x1.5 on the partnership option, unregulated lobbying x1.5 on fighting the unions (AI weights only). No option changes or pushes the lobbying law.
- P2-11 "the Devout take political Islam" swaps from moralist, else from solidarity, and adds outright only if they hold neither, so the IG never drops below its count. The `.21` trigger itself keeps the design's moralist requirement. The design's sunni/shiite test is the vanilla `country_is_islamic` (adds ibadi).
- P2-11 option c's "pressure toward state religion" is momentum for `movement_religious_majority`.
- P1-10 `.3` (Christian democracy) now skips Muslim states, which take the P2-11 path.
- P2-13 also counts `law_manorialism` as landlord tenure. Its reverse restores the S8 estate list (paternalistic, patriarchal, hierarchic) rather than only "+paternalistic, -commercial", so the shares option's dropped hierarchic pole comes back too.
- P2-14 removes populist and socialist only while the unions keep egalitarian and a labor pole (no IG below 2).
- P2-15's democratic path needs corporatized unions held 5 years **and** the unions in government for 5 years (the design's ahistorical clause); the party-state and corporate-state paths need only the unions in government. `.26` reads universal suffrage through the existing 3-year marker and the right to associate through a new 5-year one.
- `cwp_martial_law` keeps the design's name rather than the area's `cwp_ideo_` prefix.
- Rolls of the form `20 = a 20 = b 80 = 0` with mutually exclusive events: one review reads the modding guide as dropping invalid events before the pick (20%), another expected about 17%. Check in the observer run.
- "There is no alternative" (1980) is an option label on `.20`, gated by `floated_exchange_rates`; the Chicago Boys option needs autocracy, interventionism and powerful unions as the design says, so juntas that crushed the unions rarely see it. Both are for Jack to judge.

### Unverified (phase 3)

- That the new law is already active when `on_law_activated` fires (the theocracy-repeal check relies on it), and that `on_law_enactment_started` runs while the old land law is still active.
- `country_has_state_religion` under state atheism (a Muslim-majority atheist state may not count as Islamic).
- Whether `remove_ruling_interest_group` behaves when other IGs govern (guarded) and whether `activate_law` on corporatized unions bypasses its `can_enact`.
- Whether the yearly tick runs before the rolls (the 5-year "in government" markers may lag a year).
- History not checked against sources: Sun Yat-sen's "Land to the tiller" (marked attributed), Iran's purge of the ministries (the design lists it as unsourced).
- Every new event window needs the in-game screenshot check.

### Branch review (07 build, 08 loc, 09 history rule; 2026-12-02)

Applied: everything listed above, all loc findings except D4, D7, D10 and the `.2.f` cut (below), and the history-rule fixes (`.7` weights, refusal locks, Vatican II condition).

Not applied, with reasons:
- 07 #4: `cwp_ebloc_*` and `cwp_nl_*` reads are set only on `feat/ebloc-content` and `feat/western-europe`. Kept; **queue note: land this branch after those two** (otherwise the variable checker logs "used but never set").
- 07 #6: S2 at the 1946 start reads ruling IGs from `history/governments`; whether `history/global` runs after it is a **load-order item to check in game** (FRA and ITA unions should hold socialist at 1946.1.1). FIN gets no S2 in the data (its TU leader is a democratic socialist); CZH depends on the start government.
- 07 #3 (P2-14 in a communist state: free unions with no normalization path; a party army under a communist ruler without a party-state law has no `.19`): low impact, left for Jack.
- 07 #9: `.17` admits colonial administration as a monarchy (intended, as S5); `.11`'s two `default_option`s sit on mutually exclusive options; `REPLACE:je_social_revolution` no longer strips `ideology_socialist` on failure (fixed on `fix/ig-ideology-release`).
- 09 #4 (make `.19`'s automatic army reversion a choice): optional in the review; kept automatic as the design's law-driven P1-5.
- 08 D4 (Bad Godesberg, Winter of Discontent as titles for any country): kept as named analogues (loc-style "Alternate history"). D7 (JE condition names the Bureaucratic Apparatus): the name is static in this mod. D10 (`.6.f` repeats the title): kept, the slogan is the source of the title. `.2.f` (Shakespeare cut before "made glorious summer"): kept in its popular usage.

## Release fixes (`fix/ig-ideology-release`, 2026-12-04)

- `REPLACE:je_social_revolution` failure no longer strips `ideology_socialist` from every IG (nor adds isolationist to the army). The dead same-name copy in `common/journal_entries/00_communism.txt` (overridden by the REPLACE) still strips `ideology_internationalist`.
- Chicken-and-egg loop: the apparatus's communist-leader gate required the command economy that the nomenklatura pushes for; it now reads `cwp_ideo_is_communist_party_state` (council republic, or single party under a communist ruler; never the plan). `.7` and `.8` (the runtime path, by choice) never required the plan and now also require a communist party-state, so a planned Ba'athist or Kemalist one-party state gets neither. The start-state rule S3 keeps the plan as a condition (1946 and countries created in game), so it never forces the shift without a choice on an unplanned party-state.
- `.7` (party army) required `has_socialist_ideology` on the ruler. The live version of that trigger is the REPLACE in `zz_vanilla_scripted_triggers.txt` (communist, vanguardist, anarchist, nihilist, utopian), which misses the mod's Marxist-Leninist and Maoist rulers, so `.7` could not fire for Stalin-model rulers; the unreplaced copy in `00_scripted_triggers.txt` would instead count Ba'athists. It now reads `cwp_ideo_has_communist_ruler`.
- `ideology_socialist` gets mod text in `localization/english/replace/cwp_ig_ideologies_vanilla_l_english.yml` (vanilla's key exists in `laws_l_english.yml`; the override gives it the mod's law names).

## Polish and run-audit fixes (`fix/ig-ideology-polish`, 2026-12-10)

- **Lobbying** hook on `.5`/`.20` (see "Choices and deviations (phase 3)"). Lobbying stances: `cwp_social_democratic` as the proletarian pole it replaces, neutral on a ban (corporatized and unregulated disapprove, regulated approve); `cwp_party_apparatus` bans (approve), regulated neutral, unregulated and corporatized disapprove. `cwp_political_islam` has none, like moralist and managerial, the poles it replaces.
- **Event pictures:** `.1` `unspecific_politicians_arguing` (was the Qing-era `asia_union_leader`), `.2` `unspecific_factory_closed` (was a barricade), `.11` `votp_agitator_speaking`, `.24` `africa_public_protest` (was the Indian factory floor), `.25` `southamerica_election`. The others fit their scene and stay; every vanilla picture is 19th-century.
- **Run audit** (observer runs to 1952, notes `ig-ideology-shifts/10-run-audit.md`):
  - Bureaucratic Authoritarianism was active in 10-14 micro-states and protectorates by 1952 (a debt ratio of 0.3 is easy for a tiny economy, and the junta path read vanilla's 10-year coup marker). New `cwp_ideo_ba_eligible` (not a subject, at least a minor power, GDP at least 5M, apparatus not marginal) in `is_shown_when_inactive`, `possible` (two lines) and the yearly re-add; the junta path needs `cwp_ideo_ba_new_junta` (coup within about 3 years, army in government); becoming a subject is a hidden invalid outcome.
  - `.17` Free Officers: `is_subject = no`; the 6-year-war path needs the country to lead that war (`is_warleader`), not join one as an ally.
  - `.5` social partnership: the design's conditions must hold 5 years in a row (`cwp_ideo_partnership_years`, yearly tick), since every 1946 democracy starts interventionist with powerful unions; the AI halves the partnership option when the unions are outside government. Nothing in the simulation separates the USA from the Nordic cases (US unions hold ~37% clout, business ~5%), so the USA can still reach it after 1951, and the 1946 democracies reach the 5 years together (the 20% roll and the 10-year lock after a refusal spread them out; most start packages are unregulated lobbying, so the refusal weighs 6 against 10, or 5 with the unions out of government).
  - S2 (communists in government: unions +socialist) read IG leaders during the global-history pass, before they were final (GBR SWE NET TUR got it, FRA ITA did not). The 1946 start now runs it from `on_game_started` (`cwp_ideo_on_game_started`, `cwp_ideo_baseline_s2`); the `on_enable` copy runs only after the start. Whether leaders are final at `on_game_started` is checked by screenshot (FRA/ITA/GBR/SWE Organized Labor).
  - S6 hysteresis: the Devout `on_enable` re-runs S6 each time the group comes back; the first runtime decision now holds 10 years (`cwp_ideo_s6_democratic` / `_autocratic`). Ceylon flip-flopped with the franchise. Limits: the 1946 pole is not recorded, so the first runtime re-enable may still flip once; the pole can lag a real regime change for up to 10 years; this assumes on_enable resets the Devout to their default list (unverified).
  - Spain: the 1946 package (`effect_starting_laws_1946_fascist_corporatist_state`) already activates `law_corporate_state`, so S4/S4b apply at the start. In the runs the AI took `cwp_spa_law_of_succession_decision` on 1946.1.12, whose `activate_law = law_monarchy` replaces the corporate state (same law group); `cwp_ideo_corporate_state_ended` then reverts the apparatus and the Devout. Spain after 1947 was both a kingdom and a corporate state, which one governance law cannot hold; left for Jack (decision owner: postwar settlements).

## Paradigm alternative (`fix/ig-paradigm`, held for the politics lead, 2026-12-10)

Built on `fix/ig-ideology-polish` against Jack's 10 Dec 2026 politics paradigm (an IG's own ideologies change only with a permanent or semi-permanent change of structure: law, regime, economy; leaders are a temporary pull; ideological moments belong to movements and agitators). Spec: the Forge design note `ig-ideology-shifts/11-paradigm-audit.md`. Not queued; held until the politics lead signs off. Everything below replaces the corresponding rows earlier in this doc on that branch only.

### Comparison

| Item | Polish branch (queued) | Paradigm alternative |
|---|---|---|
| S2 start rule | French/Italian-style unions +socialist when communist leaders sit in a 1946 cabinet (`on_game_started`) | Removed; the communist union leaders and the communist movement carry it |
| `.1` Bad Godesberg | TU proletarian -> social democratic; option b removes the union leader | No IG shift. a/c: a social-democrat TU leader (`cwp_ideo_new_ig_leader`) and a setback for the democratic-socialist movement; b: strife and momentum for that movement. No leader removal |
| `.2` Winter of Discontent | TU social democratic -> proletarian | Fires on a social-democrat TU leader. a: democratic-socialist TU leader and movement momentum; b: strife and a democratic-socialist agitator in the unions |
| `.12` Eurocommunism | TU -socialist +free unionism | Fires on communist-led unions (orthodox TU leader or communist movement >= 10%) once `detente_politics` exists. a/b: neocommunist TU leader, setback for the orthodox movement, momentum for the new reform-communist movement |
| `.13` communists take the unions | TU +socialist | a: Marxist-Leninist TU leader and orthodox movement momentum; b: union split |
| `.21` Islamic revival | DE -> political Islam | a: theocrat agitator in the Devout and momentum for the new Islamist movement; c (from above): theocrat Devout leader, courted, Islamist momentum. Political Islam only under `law_theocracy` |
| `.23` Muslim democracy | DE political Islam -> social teaching | Fires on an Islamist current in a governing Devout. a: Islamic-democrat Devout leader and Islamist setback; b: strife and Islamist momentum |
| `.20` neoliberal turn | IND organized employers -> individualist | a/c: market-liberal business leader and market-reform momentum (c still arms the Chicago Boys path). Business turns individualist only when social partnership is repealed (S7 runtime) |
| `.4` Vatican II | DE corporatist -> social teaching (contradicted S4) | Christian-democrat Devout leader, Christian-democratic momentum, `cwp_ideo_church_distances`. DE corporatism ends with the corporate state (existing hook) |
| `.17` Free Officers | AF jingoist -> socialist before any coup; b removes the AF leader; c forces the army into government | a: national-development agitator in the army (Arab socialist where that ideology's gate holds, else agrarian reformer) and momentum; marker `cwp_ideo_free_officers_org_var` (20 y). The shift is structural: `cwp_ideo_officers_regime_check` (yearly) turns the army socialist once monarchy/oligarchy is gone, a land reform is law and the army governs. b keeps the purge modifier only; c a courted army, no forced seat |
| `.18` infitah | needed cordial relations with the West leader | Trigger without diplomacy; the West leader is only an optional scope for option b. New structural reverse: landlord tenure re-enacted |
| `.9` Thaw | BU party apparatus -> managerial/socialist on speech laws and moments | BU shifts when a law replaces the command economy (`cwp_ideo_on_law_structural`, `cwp_ideo_reform_shift`). a: revoke nomenklatura amendment, reform-communist momentum, neocommunist agitator among the professions (with `detente_politics`); b: market-socialist apparatus leader (with `management_cybernetics`); c normalization unchanged |
| `.14`/`.16` Bureaucratic Authoritarianism | `.14` swapped BU (a: corporatist -> managerial against S4b; b: -> laissez-faire); BU and AF forced into government | `.14` no swaps and no forced government; b enacts `law_laissez_faire`. Under a non-democracy the apparatus takes laissez-faire from the law (`cwp_ideo_bu_market_began`) and drops it when another economic law replaces it. `.16` fires on that and its a enacts interventionism. `cwp_ideo_monetarist_var` retired |
| `.24` Solidarność | TU independent by event; c forced the union into government | a and c enact `law_right_to_associate`; in a party-state the law hook frees the unions. b martial law adds civil-rights momentum |
| `.25` party auxiliaries | needed TU in government | Keyed on `law_corporatized_unions`: under a single party or corporate state the law hook makes the unions populist; `.25` c enacts it there, a applies the democratic path after 5 years of the law, b (arm's length) no longer removes the unions from government. `cwp_ideo_tu_outside_govt_recent` retired |
| `.5` social partnership / S7 | IND swap by event | S7 at runtime: `law_cwp_social_partnership` gives organized employers, any other labour-association law individualist. `.5` a enacts the law |
| `.3` Christian democracy / S6 | DE moralist -> social teaching by event (movement or govt) | S6 at runtime (`cwp_ideo_s6_democratic_runtime`, yearly): universal suffrage and religious freedom both held 5 years (`cwp_ideo_new_mass_democracy`) give the S6 democratic pole, any religion; in a Christian state it fires `.3` as the leadership choice (CD leader / integralism) |
| `.7` party army | communist ruler + camp/revolution | Communist party-state by law + leading-role amendment; ruler and camp in `ai_chance` only |
| S1 | 1946 and IG `on_enable` only | Also at runtime on council republic, single party, command economy, cooperative ownership, collectivization, state atheism and (party-states) corporatized unions; held off while the right to associate is law |
| `cwp_ideo_is_communist_party_state` | council republic, or single party under a communist ruler | council republic, or single party with command economy, cooperative ownership, collectivized agriculture or state atheism; `cwp_ideo_has_communist_state_laws` (apparatus leaders, `cwp_party_state_ig`) now equals it |
| theocracy repeal | reverted BU only | also DE political Islam -> moral defense (`cwp_ideo_theocracy_devout_var`) |

New keys: `movement_cwp_islamist` and `movement_cwp_reform_communist` (`common/political_movements/cwp_cold_war_movements.txt`; ideologies `ideology_cwp_islamist_movement`, `ideology_cwp_reform_communist_movement`; loc in `cwp_movement_ideologies_l_english.yml`); modifier `cwp_ideo_movement_setback`; effects `cwp_ideo_spawn_agitator`, `cwp_ideo_new_ig_leader`, `cwp_ideo_movement_setback`, `cwp_ideo_spawn_officers_agitator`, `cwp_ideo_party_state_unions`, `cwp_ideo_partnership_began/_ended`, `cwp_ideo_bu_market_began/_ended`, `cwp_ideo_s6_democratic_runtime`, `cwp_ideo_officers_regime_check`; trigger `cwp_ideo_ig_led_by_communist`; on_action `cwp_ideo_on_law_structural`. The neocommunist leader ideology moved from the civil-rights movement's support list to the reform-communist movement. `docs/ideologies/validate.py` expects 10 movements and exempts the two new ones from the pressure/eligibility match (their leader eligibility sits in a scripted trigger or depends on laws).

Leader rule: `cwp_ideo_new_ig_leader` never replaces a historical figure (`is_historical`, `cwp_is_historical_figure`) or the head of state; the current then arrives as an agitator in that IG instead. A replaced generated leader stays in the IG.

### Held for the politics lead

- `ideology_cwp_social_democratic` (TU) is now reachable only through `.11` a (end of a communist party-state). Re-key it on `law_cwp_social_partnership` held N years (with a start rule for the 1946 partnership states), or retire it.
- The law-based party-state test counts a single-party state with state atheism, collectivization or a plan as communist whoever rules (it may catch some African-socialist one-party states), and no longer counts a single-party state under a communist ruler without those laws.
- `ideology_cwp_islamic_democrat`'s `country_trigger` admits only Southeast Asian Sunni cultures; `.23` creates such leaders in any Muslim democracy (AKP, Ennahda). Widen the trigger or pick another ideology.
- Several options now enact a law by choice (`.5` a, `.14` b, `.16` a, `.24` a/c, `.25` c), as `.9` c already did. Whether `activate_law` honours `can_enact` is unverified.
- Free Officers: the army's structural shift needs the `.17` marker (the officers organized under a monarchy), so a republic's junta with a land reform never gets it. The Islamist movement has no revolution block.
- France and Italy lose their 1946 socialist unions (S2). If runs need it, a 1946 momentum modifier on the communist movement where the movement is strong, not a tag list.

- Start rule S6 keys on universal suffrage alone in 1946, its runtime half on suffrage and religious freedom held 5 years (as the spec asked); align one way or the other.
- `.18` infitah still turns the army back by event choice (its structural twin, landlord tenure restored, also does it); `.9` b names the reform but leaves the economic law to the player, unlike `.5` a, `.14` b, `.24` and `.25` c, which enact theirs. Pick one rule for laws in event options.
- `movement_cwp_reform_communist` is gated on `management_cybernetics` (era 4), so it does not exist for a 1950s Thaw; an era-3 gate (Nagy's New Course, 1953) is the alternative. `cwp_cw_is_communist_state` (leadership-based) still gates `.9`, `.13`, `.17`, `.25`, S5 and the P2-15 hook, outside this change.
- New leaders and agitators are created regardless of their ideology's `country_trigger`; `.12` and `.9` a check the neocommunist European gate, `.23` does not check the Muslim-democrat one (above).

Independent review (2026-12-10, read-only agent): applied the corporatized-unions return of S1 in party-states and the right-to-associate hold, cooperative ownership in the party-state test, direct structural calls beside each `activate_law` (in case `activate_law` skips `on_law_activated`), once-a-generation markers `cwp_ideo_godesberg_done_var` and `cwp_ideo_eurocommunism_done_var` (30 y) against leader churn, the 10-year Thaw hold, autocracy for the apparatus's market turn, `.3` without the Devout lock, one default option in `.25`, tooltip wording. Left as held questions above: law enactment in options, ideology `country_trigger`s, S6 split, `.18`, the reform movement's gate.

Unverified until a run: that `ig_leader = yes` in `create_character` replaces the leader without deleting the old one; that agitators created in play attach to the right IG and movement; that the law-hook order (`type` of the new law, `has_law` already showing it) holds for the economy and labour groups.

## Undefined ideology keys (branch `fix/undefined-ig-ideologies`)

`common/ideologies` is a replace_path, so a vanilla ideology the mod does not re-define does not exist, yet vanilla-derived script outside the replace_paths still loads. `python3 .claude/tools/check_ig_ideologies.py` reports every ideology key named by loaded script that is missing from the mod's `common/ideologies`: `ideology:ideology_x` lookups, any `= ideology_x` value (add/remove/has/set_core ideology, `ideology =` in characters and templates, scripted-effect parameters; localization keys such as `text = ideology_x_tt` and names of scripted triggers, effects and values are skipped) and members of `ideologies = { }` lists. It resolves what loads: mod files under `common/`, `events/`, `gfx/portraits/` and `gui/`, the same vanilla files when their folder is not a replace_path and no mod file has the same path, and per folder a `REPLACE:` block shadows every plain definition of its key. Each hit is LIVE, UNREACHABLE (a scripted effect or trigger that no live block reaches, followed transitively) or, with `--all`, DEAD-GUARD (a top-level `trigger`/`possible`/`is_shown`/... `= { always = no }`) or SHADOWED. Exit code 1 on a LIVE hit. The engine logs nothing for an undefined `ideology:` key at load (no such line in the 2026-12-04 batch logs), so error.log does not catch these.

State on CWP2 (07fef5454), re-checked 2026-12-04: 0 LIVE, 4 UNREACHABLE, 144 SHADOWED. Every `add_ideology` / `remove_ideology` to an undefined key, including those the 2026-12-02 audit listed (Ceylon, India, Java and Indonesia independence effects, `switch_from_colonial_slavery_to_pro_slavery`, `establish_pact_with_nafusis`, `shinto_decision`, `je_taikyo_proclamation_button`, `je_abolish_monarchy`, `je_communism_1`, `je_social_revolution`, `amendment_factory_councils`, `je_caudillo`, `je_matter_of_slavery`, the nomenklatura and intelligentsia effects), sits in a definition shadowed by a `REPLACE:` in a `zz_vanilla_*` or `zz_unwanted_*` file; most of those are stubbed whole (e.g. `REPLACE:on_become_independent_ceylon_effect = {}`, 2026-11-14 zero-error pass), the rest are rewritten without the undefined key. The four unreachable blocks were scripted triggers in same-name overwrite files that test undefined keys: `japanese_modernizer_character_trigger` (`00_clothes_triggers.txt`; its only caller chain, `european_clothes_trigger` -> `common_child_outfit_trigger`, has no live caller), `ig_is_dreyfusard`, `ig_is_anti_dreyfusard` (`00_scripted_triggers.txt`; called only by the vanilla Dreyfus events, which the mod's same-name file replaces) and `ideology_communist_leader_valid_trigger` (`00_victoria_scripted_triggers.txt`; called only by a shadowed effect). The branch edits them as hygiene, so the checker reads 0 in every category but SHADOWED and a future caller cannot revive the keys; runtime behaviour does not change.

Rule: **an undefined ideology counts as absent.** A swap to it is dropped, so the IG keeps the mod ideology it already holds (Ceylon's `buddhist_moralist` swap is gone with its stubbed effect, and the Devout keep `moralist`); a test of it is false, so the term goes from its `OR`, and an `AND` that needs it goes as a whole. No key is defined to satisfy vanilla: the mod's own ideologies already cover each case (state socialist and the `_modern` variants sat beside `has_socialist_ideology`, `liberal` and `egalitarian` in the same `OR`), and remapping a test to an equivalent would change behaviour where dropping it does not. Where the definition lives in a mod-owned same-name overwrite, it is edited in place (rebuild-crash-fix R3/R10; the file headers already say references to removed keys were stripped), which keeps one live copy; a definition that still loads from a vanilla file gets a `REPLACE:` in the folder's `zz_vanilla_*` file, as the existing stubs do.

## Later

Pop-weight changes (decision 13) belong to the IG-attraction work. P3 items stay parked.
