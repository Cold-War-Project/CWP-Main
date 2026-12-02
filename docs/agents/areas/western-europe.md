# Area notes: Western and Southern Europe, 1946-1991 (`cwp_eur_`)

Built 2026-12-02 for Jack's "nominal but high-quality content through 1991" brief (testing waived; load check through staging only). Design: two competing plans (historian-first, systems-first) and a judge; this file records what was built. Germany, NATO, the 1946 constitutional questions, colonial wars and the energy crisis belong to other areas and are only read, never edited.

## Journal entries

| JE | Who | Pattern (je-design-patterns.md) | Vanilla exemplar | Twist |
|---|---|---|---|---|
| `je_cwp_eur_erp` European Recovery Program | contextless; opened by the West leader's `cwp_eur_erp_offer_decision` | 10 sign-up then 9-style conditional tranche, recovery stages | `je_cwp_nato_founding`, `01_ryukyu_rivalry.txt` | Aid is paid monthly only to members with no Communists in cabinet and no command economy (`cwp_eur_erp_conditions_met`); the East leader can walk out and pull its friends with it |
| `je_cwp_eur_communities` European Communities | contextless org on the intl-org template; opened by `cwp_eur_schuman_decision` | 3 inside an org JE | `je_cwp_nato` | Coal and steel first, then the Treaties of Rome need every member to ratify; enlargement by unanimity (a Gaullist ruler's "Trojan horse" veto) and an accession referendum. `cwp_eur_ec_apply_decision` needs a franchise and no autocracy, so the southern transitions lead to accession without a scripted link |
| `je_cwp_eur_italy` Christian Democrats and Communists | ITA after the institutional question | 2 competing checklists | `05_danubian_federation.txt` | The engine's own election decides; campaign events push party momentum |
| `je_cwp_eur_fourth_republic` | the holder of `cwp_amendment_assembly_government` (France) | 2 with a live count of fallen governments | `08_russification.txt` | The May crisis (`cwp_eur_fra.2`, also opened by `cwp_algeria_strongman`) starts a presidential-republic enactment that can fail |
| `je_cwp_eur_contestation` Student and Worker Protests | any West European democracy with high literacy and an agitating left movement | 9 pressure with a cost, then a second phase | `07_tenpo_crisis.txt` | Phase 1 ends through a law, the ballot or the police; if it doesn't, the JE hardens into the Years of Lead (historic compromise, the line of firmness) |
| `je_cwp_eur_greek_civil_war` | GRE with a communist revolution or an agitating communist movement | 8 territory | `09_forest_of_bayonets.txt` | A communist neighbour on good terms with Moscow shelters the guerrillas; a simulated Tito-Stalin split closes the sanctuary. `cwp_eur_truman_doctrine_decision` is the West leader's arms aid |
| `je_cwp_eur_transition` Transition to Democracy | European autocracies once the founder no longer rules, or a junta that lost a war or its legitimacy | 3 mission then button, with a failure list | `08_tsarpoints.txt` | Reform *de la ley a la ley*: the regime's own law system votes it out; the bunker and a 23-F-style coup can stop it |
| `je_cwp_eur_prec` Ongoing Revolutionary Process | holder of `cwp_portugal_carnation` still under the old laws | 2, three-way | `05_danubian_federation.txt` | Three real cabinet compositions race; the Hot Summer and a 25 November-style showdown |
| `je_cwp_eur_conspiracy` Military Conspiracy | West European democracy with a hostile, powerful Armed Forces IG and a centre-left government | 7 character-bound | tsarpoints favourites | Lives and dies with one officer (`cwp_eur_conspirator`); a coup installs a junta the transition JE can later end |
| `je_cwp_eur_csce` Conference on Security and Co-operation in Europe | contextless; `cwp_eur_csce_call_decision` under détente | 3 on a sign-up shell | `je_cwp_nato_founding` | Linkage: frontiers for Moscow and human contacts for the West must both be lodged before anyone signs; monitoring groups follow |

No scripted progress bars. Native bars: ERP months, CSCE months.

## Hooks for other areas

- Set: `cwp_eur_erp_begun`, `cwp_eur_erp_recovered`, `cwp_eur_eec_founded`, `cwp_eur_truman_doctrine`, `cwp_eur_ita_popular_front`, `cwp_eur_fifth_republic`, `cwp_eur_helsinki` (globals); `cwp_eur_junta` (country).
- Read: `cwp_algeria_strongman`, `cwp_portugal_carnation`, `cwp_iq_settled_var`, `cwp_fra_constitution_settled_var`, `cwp_gq_is_west_german`, `cwp_gq_marshall_aid` (the western zones are paid by the Germany JE, not the ERP), `cwp_saar_*`, `cwp_tg_moscow_treaty`, the Cold War camp triggers and `country_cwp_cw_communist_appeal_mult`, the intl-org template.
- Overlap to settle: the Cold War thread's planned military-assistance pact and the Truman decision. France leaving NATO's integrated command (1966) is left to intl-orgs; `cwp_eur_fifth_republic` is there for it.

## Engine facts learned

- `has_amendment` is a law-scope trigger: `active_law:lawgroup_x ?= { has_amendment = amendment_type:y }`.
- `remove_ruling_interest_group = yes` works in IG scope.
- A failed contextless conference deactivates (`can_deactivate`) rather than concluding, so it can reopen after a cooldown (NATO conference pattern). Not verified in game.
- Founders are tracked as a character flag set at `on_game_started`, not a character variable on the country: a ruler of fascist or integralist ideology, or else the governing IG leaders who hold it (Portugal: Salazar, not the figurehead President Carmona).

## Status

Branch `feat/western-europe`; not launched before staging (testing waived by Jack). Independent script and loc reviews done and fixed. Unverified in game: a concluded country JE reopening after its cooldown (contestation, conspiracy, transition), `activate_law = var:` with a saved law type (junta restore), the `map_color` if-block in the Greek JE, the conspirator name data chain.
