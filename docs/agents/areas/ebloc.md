# The Soviet Union and the Eastern Bloc, 1946-1991

Nominal content asked for by Jack on 2 December 2026 ("some nominal content in there through the Cold War"; testing waived to a startup check). Branch `feat/ebloc-content`. Prefix `cwp_ebloc_`, event namespace `cwp_ebloc`.

Design: two independent outlines and a judge (lightweight, per Jack). The judge merged them: a generic succession entry that reacts to whoever rules, one crisis template for every satellite but Poland, a separate Poland entry, no scripted bars (the stagnation entry reads the real standard of living).

## Files

| File | What |
|---|---|
| `common/journal_entries/cwp_ebloc.txt` | the eight journal entries (group `je_group_cwp_cold_war`) |
| `common/scripted_buttons/cwp_ebloc_buttons.txt` | nine buttons |
| `events/cwp_ebloc_events.txt` | 25 events (each with 2 or 3 options) |
| `common/decisions/cwp_ebloc_decisions.txt` | four decisions |
| `common/static_modifiers/cwp_ebloc_modifiers.txt` | modifiers; costs follow the JE costs rule |
| `common/scripted_triggers/cwp_ebloc_triggers.txt`, `common/scripted_effects/cwp_ebloc_effects.txt` | helpers, including the union's dissolution |
| `localization/english/cwp/cold_war/cwp_ebloc_l_english.yml` | all text |

## Journal entries

| JE | Owner | Pattern (je-design-patterns.md) | Opens when | Ends when |
|---|---|---|---|---|
| `je_cwp_ebloc_succession` | RUS | 2 competing checklists + 3 mission then button (Secret Speech) | the 1946 leader no longer rules, or the ruler is 72 or older | de-Stalinization (speech given, a repressive law gone or the Thaw allowed, intelligentsia content), collective leadership (two years, no IG above 35% clout, legitimacy 50), or hardline restoration (hardline leadership, outlawed dissent, army or apparatus powerful); lapses quietly ten years after the transfer of power |
| `je_cwp_ebloc_bloc_crisis` | any Soviet satellite except Poland and East Germany | 9 pressure with a cost; the Soviet response event decides | sovietization finished, radicals 15%, an opposition movement at 20% (15% after de-Stalinization), no crisis in the last ten years | independence, crushed by Soviet troops (rejoins the Warsaw Pact), order restored after holding the line (opposition under 10%, radicals under 10%), reform accepted by Moscow, or goulash communism (cooperative ownership or peasant proprietorship, radicals under 8%) |
| `je_cwp_ebloc_poland` | POL | 2 competing checklists with flashpoint events | communist, radicals 10% | Round Table (registered union, opposition 30%, legitimacy under 50), martial law holds (button, then radicals under 10%), crushed, or independence |
| `je_cwp_ebloc_yugoslavia` | YUG | 2 competing checklists | communist and independent | non-alignment (conference button), self-management (factory councils and cooperative ownership after the split), or back in the Soviet bloc |
| `je_cwp_ebloc_stagnation` | RUS | 11 native bar on `average_sol` + 9 pressure | from 1964, command economy, no succession open, ruler 58 or older | the standard of living rises by 2 (reform) or falls below where it stood with debt or low legitimacy (decay) |
| `je_cwp_ebloc_afghanistan` | RUS (target AFH) | 3 missions plus buttons | Afghanistan communist and in revolt or civil war | Kabul's regime pacified, the contingent withdrawn, or the regime lost |
| `je_cwp_ebloc_perestroika` | RUS | 1 checklist of laws against a putsch | from 1970, a reformer rules, stagnation ended in decay, or stagnation is over and the ruler is under 60 | renewal (openness, religious freedom, mixed economy, universal suffrage, legitimacy 50), putsch won, or putsch defeated |
| `je_cwp_ebloc_union_crisis` | RUS | 9 pressure | from 1960, legitimacy under 40, radicals 20%, national movements 20%, and debt, a failed putsch or stagnation's decay | dissolution (the Soviet government's choice in `cwp_ebloc.70`), a new union treaty with national movements under 10%, or restoration by force |

## Hardliners and reformers

Marxist-Leninist is the default ideology of every communist leader in the mod (Stalin, Khrushchev and Gorbachev's templates alike), so it cannot mark a hardliner. `cwp_ebloc_hardline_ruler` is a vanguardist ruler, a ruler from the Armed Forces IG, or a leadership that backed the marshals in `cwp_ebloc.1` (15 years). `cwp_ebloc_reformer_ruler` is a reform ideology or a ruler from the Intelligentsia or Trade Unions. Backing the party apparatus in `cwp_ebloc.1` (the historical First Secretary) sets the reform line that makes the AI give the Secret Speech.

Interest groups (Jack, 2 Dec 2026): the Bureaucratic Apparatus (`ig_bureaucrats`) is the nomenklatura and party-state bureaucracy, and the Soviet leader templates belong to it. It gains from backing the apparatus in the succession, a hardline restoration, normalization purges, Comecon and the putsch's state of emergency. It loses from the Secret Speech, the Kosygin reform, promoting younger cadres and a defeated putsch, and its displeasure or clout can drive the putsch alongside the army. Educated Professionals (`ig_intelligentsia`) appear only as pressure from below: writers of the Thaw, reform intellectuals, the glasnost press and dissidents. They are never the regime's own apparatus. Because `ig_bureaucrats` is a mod IG, its approval changes are IG-scoped modifiers (`cwp_ebloc_apparatus_pleased/_angered`), not `interest_group_ig_bureaucrats_approval_add`.

## How the Soviet response works

A satellite in crisis that takes the reform course, declares neutrality, holds the line but still faces a 35% opposition, or (Poland) faces a 35% opposition without martial law, joins a queue (`cwp_ebloc_crisis_targets`, a variable list on the Soviet Union) and sends `cwp_ebloc.11` to Moscow: intervene (hidden after the Sinatra Doctrine), negotiate, or tolerate. Intervention prevails if Soviet legitimacy is 30 or more, the army is not tied down in Afghanistan, and the Armed Forces IG approves; otherwise the satellite goes free. Tolerating a neutral satellite frees it; otherwise it adds liberty desire. The AI leans to intervention under an orthodox ruler or after a hardline restoration, and to tolerance under a reformer or the Sinatra Doctrine. Nothing fires by date.

## Dissolution

`cwp_ebloc_dissolve_union` releases each union republic (EST LAT LIT UKR BYE MLV GEO ARM AZB KAZ UZB KYR TJK TKM) that does not yet exist, from the Soviet states inside its 1946 borders: explicit state-region lists in `cwp_ebloc_republic_state_<TAG>` (homelands overlap too much to use). Crimea (RSFSR until 1954) and Kars stay with the Soviet state. It runs only from the dissolution option of `cwp_ebloc.70`, which appears only when Soviet legitimacy is under 30 or a putsch has failed. Not checked in game.

## Cross-thread

- Afghanistan is Soviet-side only; Asia and MENA threads own Afghan domestic content.
- Reads the Western Europe thread's global `cwp_eur_helsinki` (guarded) to lower the bloc-crisis opposition threshold; it logs "used but never set" unless `feat/western-europe` is merged too.
- The Tito-Stalin split lowers Soviet-Yugoslav relations by 75 (the Europe thread reads YUG-RUS relations); submitting raises them 30 and the Cominform-fold ending 40.
- Reuses the Cold War group, `cwp_cw_is_communist_state`, the sovietization JE (crisis waits for it to finish) and the Warsaw Pact leave hook (`cwp_io_remove_member`). Does not edit IG ideologies or Germany.

## Open

- Untested beyond a startup check (Jack waived testing). Thresholds (radicals, movement support, legitimacy) are first guesses.
- The intervention is a choice plus a condition check, not a war: a later slice could start a real diplomatic play.
