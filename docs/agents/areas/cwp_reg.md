# The Outer Regions (`je_cwp_reg_council`, prefix `cwp_reg_`)

Built 24 December 2026 (sprint 2, task 9, piece 13). Untested in game. Files: `cwp_reg*` in `common/{journal_entries,scripted_triggers,scripted_effects,script_values,static_modifiers,scripted_buttons,on_actions}`, `events/cwp_latam/cwp_reg_events.txt`, `localization/english/cwp/latam/cwp_reg_l_english.yml`. No shared file is changed. The variable contract is in the header of `cwp_reg_effects.txt`.

**Idea.** A country lives from the exports of regions far from the capital and spends the money in the capital. The regions want a share and a voice, not independence. Models: the army councils on Sumatra and Sulawesi in 1956-58, Santa Cruz in Bolivia, northeastern Brazil. No tag, date or region gates, and no text states a post-1946 event as fact. The history is background from general knowledge; the encyclopedia pages could not be opened from the build machine, so nothing specific from them is printed.

**Pattern.** Competing checklists (`je_danubian_federation_observer`) around one named general. No bar. **Twist:** the country's most popular general governs the regions for the councils, and he is still our officer: he can be ordered away, and may refuse.

## Opening (`cwp_reg_candidate`, yearly)

Eligible sovereign country, not communist, below great power, 1 million people or a player, 4+ incorporated states, 10+ battalions, at peace, legitimacy under 60, an available general, no long-established electoral democracy (`cwp_coup_established_democracy`), not in `je_cwp_indonesian_revolution`, 15-year cooldown, AI cap 3. An **outer state** is incorporated, not the capital, not next to the capital, with 3+ levels of plantations, mines, logging, oil or gas. The **leader** needs 5+ levels and must lag behind the capital in two of three: standard of living, infrastructure below its use, fewer government administrations and universities. Outer states hold 15%+ of all such levels. Chance a year: 5%, +10 where a state that can lead shares no homeland with the capital (Indonesia, Burma, Nigeria), +10 under 40 legitimacy, +8 at a 30% share. Up to three council states, largest exporter first; a state whose cultures have no homeland in the capital state counts three times, which puts Sumatra before East Java. `cwp_reg_open` writes the numbers to debug.log.

Yields to `je_cwp_tmpl_secessionist_region`, `je_cwp_frag_integration`, `je_cwp_frag_nations` and any civil war: it does not open beside them, and closes as `void` if one opens.

## Running

- **Neglect has a price:** council states pay half their taxes (`cwp_reg_own_account`, renewed monthly).
- **Share the Export Revenue:** standing policy at `cwp_cost_m`; the councils stop keeping the taxes and send no ultimatum.
- **Order the Commander Away:** from month 3, once per commander, armed forces approval -2. Chance `cwp_reg_obey_chance` (10-85%, printed on the button) from army approval, legitimacy, the general's popularity and foreign arms. Rolled by hidden `.10` after 14 days.
- **Land an Expedition:** once per entry, after a refusal or a rejected ultimatum. `cwp_cost_l` while it runs, 9 to 24 months (`cwp_reg_exp_length`: 18, less 3 each for 5 ships, army approval 0+, a dismissed commander; plus 6 for foreign arms; an amnesty in `.5` saves 3 more). War stops its progress; default, legitimacy under 20 or fewer than 10 battalions end it.
- **Ultimatum** (`.4`, 15% a month from month 12, or at once after a dismissal, legitimacy under 50): refuse (a coup plot under the commander if army approval is below 0, else radicals), one national conference (18 months), or give in.
- **Foreign arms** (`.7`): once per entry, a camp leader with poor relations or worse is asked. An even chance of discovery after 240 days (`.8`).
- A commander who dies, retires or is dismissed through the game's own screen is replaced by the next general within a month.

## Endings (ledger key `reg_council`)

| End | When | Target % of cases |
|---|---|---|
| `autonomy` | share paid 24 months, and works in the council states up 15% (3 to 10 levels) or a voice: their interest group in government, or elected bureaucrats | 15-30 |
| `heel` (historical) | the commander obeyed and 6 months passed, or the expedition finished | 40-60 |
| `capital` | we accepted the ultimatum, or the commander's own coup succeeded | 5-15 |
| `drift` | 72 months, nothing under way | 10-30 |
| `void` | subject, communist state, leading state lost, or another entry took over | 0-12 |

Shares are first guesses. Levers: the AI weights of the three buttons, `cwp_reg_obey_chance`, the 72 months. `heel` is the one most likely to run high. The works goal is fixed at the opening, so losing a council state can put it out of reach; the voice in the government remains.

## For a launch to check

1. Which countries open it, and how often (debug.log, "cwp_reg opened"), and whether Indonesia finds one of the three AI slots free by 1956. Whether `any_neighbouring_state` counts sea crossings: if so, South Sumatra counts as next to the capital.
2. Status lines and the works condition fit; the general's portrait shows in the events.
3. The obey chance on the button matches the roll over several tries.
4. The two-line voice condition (`trigger_if`) draws correctly in the autonomy box.
5. Refusing the ultimatum with an angry army opens the coup entry with the same general.
