# Communist states and their blocs (the Eastern Bloc thread), 1946-1991

Started as nominal Soviet and Eastern Bloc content (Jack, 2 Dec 2026: "some nominal content in there through the Cold War"; testing waived to a startup check). Branch `feat/ebloc-content`. Prefix `cwp_ebloc_`, event namespace `cwp_ebloc`.

**Jack's rule (2 Dec 2026, 3:31 PM ET):** "we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history." A review of the first version found 29 general and 17 scripted items. That version had the USSR, Hungary, Poland, Yugoslavia and Afghanistan by tag, date gates, and a scripted release of 14 republics. Every scripted item was cut or generalized. A second fresh review of the result found 0 scripted items, and the two borderline items it flagged were fixed. Nothing here checks a tag, a date or a named person. Historical names appear only where dynamic loc fits any country in the situation.

## Files

| File | What |
|---|---|
| `common/journal_entries/cwp_ebloc.txt` | seven journal entries (group `je_group_cwp_cold_war`) |
| `common/scripted_buttons/cwp_ebloc_buttons.txt` | seven buttons |
| `events/cwp_ebloc_events.txt` | 21 events, each with two or three options |
| `common/decisions/cwp_ebloc_decisions.txt` | four decisions |
| `common/on_actions/cwp_ebloc_on_actions.txt` | yearly: leader and growth tracking for communist states, template flavor switches |
| `common/static_modifiers/cwp_ebloc_modifiers.txt` | modifiers; costs follow the JE costs rule |
| `common/scripted_triggers/cwp_ebloc_triggers.txt`, `common/scripted_effects/cwp_ebloc_effects.txt` | helpers |
| `localization/english/cwp/cold_war/cwp_ebloc_l_english.yml` | all text, including the template flavor keys |

## Journal entries (general templates this thread owns)

| JE | Who gets it | Opens when | Ends when |
|---|---|---|---|
| `je_cwp_ebloc_succession` | any communist state | a leader who held office five years or more has gone (yearly tracking), or the ruler is 72 or older | One of three endings: denunciation of the cult (the button, plus a repressive law gone or the Thaw allowed, with the intelligentsia content); collective leadership (two years, no IG above 35% clout, legitimacy 50); or a hardline restoration. It lapses ten years after the transfer of power and can return after 15 years |
| `je_cwp_ebloc_bloc_crisis` | any communist subject of a communist overlord | radicals reach 15% and an opposition movement 20%. The movement threshold drops to 15% after the overlord denounced the cult, or after a Helsinki Final Act | it is no longer a subject (the game's independence mechanics); the overlord's troops crush it; order is restored after holding the line; the overlord accepts its reforms; or goulash communism |
| `je_cwp_ebloc_labour_unrest` | any communist state | radicals 10%, unions 10% clout, an opposition movement 15% | an accord with a registered free union; the strikes end without concessions; the overlord crushes it; or it is no longer a subject |
| `je_cwp_ebloc_stagnation` | any communist command economy | living standards have not risen for three years running (yearly tracking) | living standards rise by 2 (native bar on `average_sol`), or fall below the start for two years with debt or low legitimacy |
| `je_cwp_ebloc_client_war` | a communist major power | opened by `cwp_ebloc_client_war_decision`: a communist subject or friendly communist government in revolt | the client is pacified, our troops are withdrawn, or the client regime is lost |
| `je_cwp_ebloc_perestroika` | any communist state | a reformer rules, stagnation ended in decay, or stagnation is over and the ruler is under 60 | renewal (laws on speech, religion, ownership and universal suffrage, with legitimacy 50), or a putsch that succeeds or fails on army and apparatus clout |
| `je_cwp_ebloc_union_crisis` | any communist state | legitimacy under 40, radicals 20%, national movements 20%, and debt, a failed putsch or decay | a national movement rises in a war of secession (the game's secession decides the rest), a new federal treaty, or the state is held by force |

General triggers:
- `cwp_ebloc_is_satellite`: a communist subject of a communist overlord.
- `cwp_ebloc_is_communist_overlord`
- `cwp_ebloc_reformer_ruler`
- `cwp_ebloc_hardline_ruler`
- `cwp_ebloc_intervention_prevails`
- `cwp_ebloc_putsch_prevails`
- `cwp_ebloc_client_in_revolt`

## How an overlord answers a subject's crisis

A subject in crisis asks its overlord to decide when any of these happens:
- it takes the reform course;
- it declares neutrality;
- it holds the line but still faces a 35% opposition;
- in labour unrest, it faces a 35% opposition.

The subject then joins a queue on its overlord (`cwp_ebloc_crisis_targets`) and sends `cwp_ebloc.11`. The overlord can intervene, negotiate or tolerate. Intervening is hidden once the overlord has renounced intervention.

- **Intervention prevails** if the overlord's legitimacy is 30 or more, it is not fighting a client war, and its Armed Forces approve. Otherwise the subject's liberty desire rises by 50.
- **Tolerating** adds 40 liberty desire to a neutral subject, 20 to any other.
- **Independence** comes from the game's subject mechanics, never from script.

The overlord's own state (denunciation, hardline restoration, doctrine of limited sovereignty, renunciation of intervention) is a country variable on the overlord, not a global.

## Interest groups (Jack, 2 Dec 2026)

The Bureaucratic Apparatus (`ig_bureaucrats`) is the nomenklatura and the party-state bureaucracy.
- **It gains from** backing the apparatus in a succession, a hardline restoration, normalization, plan coordination and a successful putsch.
- **It loses from** the denunciation of the cult, enterprise reform, promoting younger cadres and a defeated putsch.
- **Its displeasure or clout** can carry a putsch alongside the army.

Educated Professionals (`ig_intelligentsia`) appear only as pressure from below.

`ig_bureaucrats` is a mod IG with no `interest_group_ig_bureaucrats_approval_add` type, so its approval moves through IG-scoped modifiers (`cwp_ebloc_apparatus_pleased/_angered`).

## Shared templates (hooks, not our own mechanics)

- **Asia's `cwp_tmpl_` templates** (`docs/agents/areas/cold-war-templates.md` on `feat/asia-generalize`): communist states with a capital in Europe get three flavor variables, set yearly and removed if the state stops being communist:
  - `cwp_tmpl_cs_flavor_ebloc` (communist schism);
  - `cwp_tmpl_na_flavor_ebloc` (non-aligned leader);
  - `cwp_tmpl_sr_flavor_ebloc` (secessionist region).

  Loc: `cwp_ebloc_tmpl_<cs|na|sr>_<title|reason|open_t|open_d>`. These replace our own Tito-Stalin split, non-aligned conference and republic release. The YUG-RUS relations drop on a split now belongs to the schism template.
- **Europe's transition to democracy** (`je_cwp_eur_transition` on `feat/western-europe`): a formerly communist European state that is no longer communist gets `cwp_tr_flavor_ebloc`. The loc keys `cwp_ebloc_tr_title` / `cwp_ebloc_tr_reason` are provisional until Europe documents the contract. TODO: that JE opens only for West European autocracies today.
- **TODO, emergency rule** (`cwp_tmpl_er`): it opens only in democracies, so communist martial law has no mechanic for now. Our own was cut.

## Cut in the generalization pass

- the Yugoslavia entry and its three events;
- the non-aligned conference and martial-law buttons;
- the Round Table event;
- the release of 14 named republics;
- the Virgin Lands decision;
- the Hungary and Czechoslovakia event variants;
- every `make_independent`;
- every tag, date and named-character gate;
- the stagnation malus that made stagnation self-fulfilling.

## Open

- Untested beyond the startup check (Jack waived testing). Thresholds are first guesses.
- An intervention is an event choice plus a condition check, not a war.
- The flavor only shows once `feat/asia-generalize` and `feat/western-europe` land. Without them the variables and loc are harmless, except that the guarded read of `cwp_eur_helsinki` logs one "used but never set" line.
