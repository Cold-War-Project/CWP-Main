# Area notes: the Helsinki conference (`je_cwp_eur_csce`)

The Conference on Security and Co-operation in Europe as a bargain over one text (December 2026, judged design 3c, part C). Untested in game. Files: `cwp_eur_csce*` (entry, buttons, decision, effects, triggers, values, modifiers, events, loc).

## How it runs

1. **Call.** `cwp_eur_csce_call_decision`, unchanged: any European state, under detente, once the frontier question is settled.
2. **Demands.** The Eastern leader tables frontiers, the Western leader human contacts. The caller or either leader may table trade and credit once, while the text is open (influence -5% for 24 months).
3. **The text.** The monthly pulse (`cwp_eur_csce_ask_for_text`) asks one leader at a time; `cwp_eur_csce_stage` says whose turn it is.

| Event | Asked | Options | AI weights |
|---|---|---|---|
| `cwp_eur_csce.3` | East | full text / non-interference | 30 (+25 trade tabled, +15 cordial with the West) / 40 (+15 secret police or outlawed dissent) |
| `cwp_eur_csce.4` | West | weaker text (Intelligentsia -2 for 2 years) / hold out | 70 / 30 (+20 Intelligentsia in government) |
| `cwp_eur_csce.5` | East, 6 months later | full text / break off | 40 (+25, +15 as above) / 40 (+15 as above) |

4. **Signing** opens only then. The Final Act needs both leaders and two thirds of the states. Any other delegation may refuse: relations -10 with the Western leader, counted as an abstention, so it stops nobody else.
5. **Failure**: breakdown (war or relations below 0), lapse (24 months, 48 with both demands and detente), or no text (event 5). A new conference is possible after 5 years, or 2 after a follow-up call.

A Final Act gives Eastern signers legitimacy +5 for 20 years and every signer +10 relations with each leader. The full text adds monitoring groups after 180 days and +20 instead of +10 between the leaders. Trade gives signers in the camp opposite its sponsor export advantage +3% for 5 years; from a neutral sponsor both camps gain it, and the sponsor gains prestige +5% for 5 years.

## The page inside the entry

`gui/journal_entry_widgets/cwp_csce_widgets.gui`, shown through the entry's `widget` field in `custom_widget_container_3`, under the buttons. Three pictures (frontiers, trade, people), dark until tabled; a warning sign on the third when the weaker text was agreed. Then flags with a sign and a count: signed, not signed yet, and a third row only if somebody refused. No words on the page, the hover explains. The page exists only while the entry is open: vanilla's `journal_entry.gui` draws a concluded entry in a block of its own (icon and closing line) without widget containers, so the variables the Final Act clears are never read afterwards.

- Everything is drawn with vanilla's own icons and templates (`entry_bg`, `tiny_flag`), so it follows whatever skin is loaded. Our types are prefixed `cwp_csce_`.
- The pictures read the global variables directly; the flags read three global lists filled by `cwp_csce_fill_lists` (at opening, monthly, at each signature or refusal). Display only.
- Read from files, not seen in game: `GetGlobalVariable(...).IsSet` (vanilla uses `.IsSet` on `Var(...)`) and `GetGlobalList` (not in vanilla's own files). If the flags stay empty, draw them from `JournalEntry.GetInvolvedCountries` instead.

## For other content

- `cwp_eur_helsinki` (global): a Final Act was signed, either text.
- `cwp_eur_helsinki_strong` (global): it was the full text.
- `cwp_eur_helsinki_signed` (country): this country signed. **"The full Final Act binds this country" is the last two together**; a country that refused or never signed does not have it.
- `je_cwp_ebloc_bloc_crisis` still lowers its threshold on `cwp_eur_helsinki` alone; the bloc entries' own branch changes that.

## Targets

`outcome-targets.tsv`, key `eur_csce`: `full_text` 30-49% of runs, `weak_text` 17-31, `collapsed` 30-45, by 1991. A Final Act removes the `collapsed` counter, so a run counts once. From the weights alone, about two thirds of agreed texts are full and one bargain in twelve ends without a text; how often a conference is called and how many delegations sign is not known before an observer run. Levers: the weights above, then the sign button.

AI button weights work per evaluation, not as shares ([ai.md](ai.md), measured): refusing is 1 (+15 for a hard-line ruler) beside 20 to 60 for signing.

## Check in game

- `event cwp_eur_csce.90` as a European country, then play a month: the Eastern leader is asked. As the Soviet Union or the United States you get the events yourself.
- `event cwp_eur_csce.91` during a conference: the full text is agreed and everybody but us has signed.
- The page: dark and lit pictures, the sign on the weaker text, flags moving up as states sign, over 30 flags wrapping at 12 a row, the hovers, the same with another interface theme, and in observer mode. `gui.log` for data errors.
- The entry's panel: five buttons at most, status line on one line, two outcomes with their conditions.
