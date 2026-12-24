# Area notes: the counterculture and the rise of the New Left (`cwp_nl_`)

Built 2026-12-02 on branch `feat/new-left` (stacked on `feat/western-europe`). Jack widened the West European "student and worker protests" JE (`je_cwp_eur_contestation`, now gone) into one global JE for developed capitalist democracies: the United States, Canada, Japan, Australia, Western Europe and any other country that qualifies in the simulation. Untested in game.

## Files

| Path | Contents |
|---|---|
| `common/journal_entries/cwp_new_left.txt` | `je_cwp_new_left` |
| `common/scripted_buttons/cwp_new_left_buttons.txt` | 5 buttons (3 for phase 1, 2 for phase 2) |
| `events/cwp_new_left_events.txt` | namespace `cwp_nl`, events `.1` to `.6` |
| `common/static_modifiers/cwp_new_left_modifiers.txt` | prices, benefits, outcome effects |
| `common/scripted_effects/cwp_new_left_effects.txt` | start record, election counter, phase 2, cleanup |
| `common/scripted_triggers/cwp_new_left_triggers.txt` | `cwp_nl_is_developed`, `cwp_nl_can_open` and helpers |
| `localization/english/cwp/new_left/cwp_new_left_l_english.yml` | all text |

## Design

- **Pattern:** 9, pressure with a cost (`modifiers_while_active = cwp_nl_protest_wave`), then a second phase in the same JE. **Exemplar:** `07_tenpo_crisis.txt`, `00_strike_je.txt`.
- **Twist:** the government picks which real lever ends the wave: a reform law, the ballot, absorbing the movement's leaders into an established interest group, or the police. If none works and a left movement is still agitating after 18 months, the JE hardens into armed struggle.
- **Who (`cwp_nl_can_open`):** the country is not communist and not in the Eastern camp. It is developed (`cwp_nl_is_developed`: in the top 30 of the engine's `gdp_per_capita_ranking` and `literacy_rate >= 0.8`). It has universal suffrage, the right of assembly or protected speech, and the mass-culture tech gate (`cwp_eur_tech_mass_culture`, color television, kept in `cwp_eur_triggers.txt` so the tech audit has one place to rename it). It also needs a cause, any one of:
  - a left movement agitating (radicalism >= 0.25, support >= 0.05);
  - Trade Unions or Intelligentsia approval <= -5;
  - an unpopular war (at war and war support below 20);
  - Communists kept out of government: 15 years in which a communist movement had 10% support while no Communist-led group governed, and it has 10% now (`cwp_nl_excluded_years`, counted each year by `common/on_actions/cwp_new_left_on_actions.txt`; a Communist-led group in government, the end of universal suffrage or the open entry clears it). Meant for Italy and Greece, not Britain or France; the observer run at hand ends in 1958, so no run has shown it open yet.
  
  The JE has a 15-year cooldown after any ending (`cwp_nl_cd`). No date gates it.
- **Why a ranking for "developed":** the ranking is relative, so it ignores the mod's price level and currency multiplier and keeps meaning the same thing from 1946 to 2046. A country enters or leaves the club as its economy moves. Literacy filters out rich countries without a mass student body. Oil microstates fail the suffrage and free-speech laws instead.
- **Civil rights:** not modelled here. The USA thread's `je_cwp_usa_civil_rights` owns civil-rights legislation, and `movement_cwp_civil_rights` is not one of this JE's movements.

## Phase 1: the protest wave

- Buttons:
  - `cwp_nl_dissolve_button`: snap election. Price: bureaucracy. Benefit: legitimacy.
  - `cwp_nl_riot_police_button`: a standing policy (`cwp_stance_nl_riot_police`) that needs dedicated or militarized police. Price: authority. Benefit: lower turmoil. It ends by the player, when the protests turn armed, or with the JE; the intelligentsia's grievance fires once per JE (`cwp_stance_nl_riot_police_used` on the JE).
  - No social-pact button (it duplicated the law panel). Enacting `law_worker_protections` in the law panel while the protests are peaceful is the social pact: the monthly pulse (`cwp_nl_watch_social_pact`) adds the `cwp_nl_social_accord` enactment modifier (+0.15) once per enactment (variable `cwp_nl_social_pact_lever` stays while the vote runs, is cleared when it ends and in `cwp_nl_cleanup`, so a retried vote gets the bonus again). The bureaucracy cost (`cwp_nl_social_talks`) and the pulse's union concession are gone (review 6): the reform outcome already concedes the unions when the reform stands. The JE description tells the player to enact worker protections in the law panel. The AI is steered by `cwp_je_ai_wants_law` (common/scripted_triggers/cwp_je_ai_law_triggers.txt), which adds the petition weight to the law while the JE is active.
- Events:
  - `cwp_nl.1` the universities are occupied (on activation).
  - `cwp_nl.2` a general strike (25% a month, once).
  - `cwp_nl.5` the anti-war movement. Only while `cwp_nl_unpopular_war`. Options: escalate, seek a negotiated peace (influence price; no peace is forced), or end the draft (starts `law_professional_army` where the country has mass conscription).
  - `cwp_nl.6` the new social movements. Options:
    - the women's movement starts the next women's-rights law (`law_women_in_the_workplace`, then `law_womens_suffrage`);
    - the environmental movement gives the Intelligentsia an attraction modifier (`cwp_nl_environmental_cause`); who leads them is left to the engine's leader selection (green and democratic-socialist leaders appear when those ideologies' own triggers allow, 1975-1980);
    - dismiss them.
- Outcomes:
  1. Reform: a law the protesters lacked at activation has been enacted (worker protections or a women's-rights step, `cwp_nl_reform_won`), and neither Trade Unions nor Intelligentsia are angry.
  2. The party of order (`historical`): an election was held and the interest group that led the government at activation leads it again.
  3. The New Left joins the parties: an interest group in government has a green or democratic-socialist leader it did not have at activation (`cwp_nl_new_left_at_start` flags the ones that already had one).

## Phase 2: armed struggle

- On entry: `cwp_nl_armed_phase` is set and the modifier `cwp_nl_armed_struggle` ("Left-Wing Terrorism") is added. The status line names it "Years of Lead" only for ITA (`je_cwp_new_left_status_armed_ITA`).
- Buttons:
  - `cwp_nl_emergency_powers_button`: special police powers, a standing policy (`cwp_stance_nl_emergency`) that ends by the player or with the JE. Price: authority.
  - `cwp_nl_compromise_button`: talks with the Communists, a standing policy (`cwp_stance_nl_compromise`, which the historic-compromise outcome and the kidnapping event read) that ends by the player or with the JE. Visible only where `cwp_nl_has_communist_party`: an ML or neo-communist leader at the head of the Trade Unions or Intelligentsia, or a `py:communist_party`.
- Events:
  - `cwp_nl.3` Eurocommunism (any phase). Fires after an Eastern-camp shock (`cwp_nl_eastern_camp_shock`: the German question's `cwp_gq_uprising` or the Sino-Soviet split `cwp_asia_sss_split`), or where `cwp_eur_left_excluded` (set by `je_cwp_eur_cold_war_election`'s centrism outcome) is more than 15 years old. The government welcomes the party's new course (attraction modifier `cwp_nl_eurocommunism` on the party IG) or treats it as Moscow's party; no leader's ideology is changed by script.
  - `cwp_nl.4` a statesman kidnapped while the talks are open. The hostage is the leader of the strongest governing interest group. The firmness option risks his death (`kill_character`, 60%).
- Outcomes:
  - Historic compromise: talks open, a non-ML Trade Unions group in government with a centre or right group, and no `cwp_nl_firmness`.
  - The armed groups are defeated (`historical`): 24 months in phase 2, no agitating left movement, and no `cwp_eur_junta`.
- Hidden invalid: a revolution is under way, the country is a communist state, or it no longer has a voting franchise.

## Hooks

| Reads | Set by |
|---|---|
| `cwp_eur_left_excluded`, `cwp_eur_left_excluded_recent` | `je_cwp_eur_cold_war_election` (`cwp_eur_politics.txt`) |
| `cwp_gq_uprising`, `cwp_asia_sss_split` (globals) | Germany and Asia threads |
| `cwp_eur_junta` | set when a regime law is enacted under an Armed Forces government (`cwp_eur_south_on_actions.txt`) |
| `cwp_eur_tech_mass_culture`, `cwp_eur_ig_is_ml_led` | `cwp_eur_triggers.txt` |
| `cwp_cw_*`, `cwp_io_in_eastern_camp` | Cold War and intl-org threads |

## Not verified in game

- What a 1960s save gives for `gdp_per_capita_ranking`: is a cut at 30 the OECD world?
- That `has_war_support = { target = root value < 20 }` inside `any_scope_war` reads the root country.
- That the entry comes back after its cooldown: script adds it now ([western-europe.md](western-europe.md), "Entries that come back").
