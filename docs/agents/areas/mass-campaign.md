# The mass campaign (`cwp_camp`)

A rapid industrial campaign a party state or command economy can order. It speeds construction and heavy industry, takes labor off the farms, and ends in one of five ways. The death toll is small, exactly sized and visible. Nothing here has been run in game.

## Files
`common/{customizable_localization,scripted_triggers,script_values,scripted_effects,static_modifiers,on_actions,decisions,scripted_buttons,journal_entries,messages}/cwp_camp*`, `events/cwp_camp_events.txt`, `localization/english/cwp/camp/`. One shared file is touched: `00_on_actions_yearly.txt`, a trigger on `famine_yearly_events` (no generic political famine events during a campaign and for 24 months after; `cwp_camp_famine_yearly` keeps the migration and donation events).

## Who and when
`cwp_camp_eligible`: single party, council republic or command economy without protected speech; independent; at peace; no revolution or civil war; not in default; 3M people; half peasants; GDP per capita below the world average; never run one. The decision shows to party states and command economies that have not run one; the other tests show as requirements. A player takes it. The AI rolls yearly from its third eligible year in a row: 4% (about a third within ten years of rolls), 10% under a vanguardist or Maoist ruler (about two thirds), 0 with high debt, famine or SoL under 18. The SoL gate needs tuning (sampled candidates sit at 18 to 28, lowest country 14). A running campaign drops the speech test, so protected speech reveals the figures instead of ending it.

## How it runs (monthly)
- Strain +2, +1 outlawed dissent, -1 eased, -1 inspected, -3 with mechanized staple farms (not below 0). Stage 2 at 24, stage 3 at 48; stages never fall. Outlawed dissent reaches them at months 8 and 16, others at 12 and 24.
- Farms are "ready" when at least half of all incorporated states have a rice, wheat, rye, maize or millet farm with a harvesting method above manual. States without such a farm count against it, so a large country has to build farms (cheap, but many) as well as switch methods.
- Hunger counts months in stage 2 or 3. Official figure +1 a month (+2 outlawed dissent) from 105; the real estimate is 95, 85, 70 by stage (105 mechanized). The status line shows both once inspected, admitted or under protected speech.
- Grain procurement units (-1% food security, -2% births each): 0 / 5 / 10 by stage, +5 outlawed dissent, +3 exporting; 0 while inspected, eased or relieved.
- Events: month 5 record harvests, month 7 grain for machinery, hunger 1 reports, hunger 6 the official, hunger 20 in stage 3 famine. Call off button from month 6; ask for grain from stage 2.

## Death arithmetic
Passes at hunger 4, 10, 16, 22, 28, 34 only, on peasants: 0.4% in stage 2; 0.8% in stage 3 (0.4% if the engine already has famine, and always at hunger 34); 0.2% while grain relief, inspectors or easing suspend procurement. With peasants at 96% of the population (China and North Korea have 94 to 98%):

| Case | Passes (% of peasants) | Share of whole population |
|---|---|---|
| Stopped before shortage | none | 0 |
| No outlawed dissent, stopped month 30 | 0.4+0.4+0.8 | 1.5% |
| Outlawed dissent, stopped month 26 | 0.4+0.8+0.8 | 1.9% |
| No outlawed dissent, to 48 | 0.4x2+0.8x3+0.4 | 3.5% |
| Outlawed dissent, to 48 | 0.4+0.8x4+0.4 | 3.8% |

Engine starvation comes on top (unknown; guess under 1 point, so under 5% in all). If tests overshoot, cut the procurement quota first, then the 0.8% pass.

## Endings (`cwp_record_ending`, `JE = mass_campaign`; targets in `outcome-targets.tsv`)
overtaken (checked first), called off (stage 1 or 2, or 48 months without hunger on farms not ready), retreat (stage 3), succeeded (36+ months, farms ready, no hunger), carried through (48 months with hunger). Page `cwp_camp.8` states the ending; overtaken has none.

## Choices made where the plan was silent or did not fit
- `.3` option keys are `.a .b .c .e` (`.d` is the description). Timeout defaults are the mildest option.
- `.8` mentions deaths only if a pass has happened (`cwp_camp_had_deaths`).
- The farm share is over all incorporated states, so a country cannot switch the famine off by changing a method in two states.
- The called-off conclusion text is picked by custom localization (`cwp_camp_called_off_text`), by whether any death pass ran.
- A grain request with no answer after four months counts as refused; it can be repeated after 12 months.
- The decision has no waiting period for players; the three-year wait is the AI's.
- Relief lasts 24 months; procurement returns when it ends.

## Unproven
Whether building-group throughput reaches subsistence farms; how strongly grain prices react; engine starvation on top of the passes; whether peasants are over half in the likely countries (above all the PRC in the 1960s); whether the kill percentage counts dependents; which variables a civil war copies; AI rates and ending shares; that `ordered_country` accepts `cwp_camp_donor_warmth`; that the journal entry added by `add_journal_entry` works with `is_shown_when_inactive = { always = no }`.
Not built: leadership takeover, party split, later purges, moving real grain between markets.

## In-game test list
Debug events (hidden, console only): `event cwp_camp.90 TAG` starts, `.91` jumps to shortage, `.92` to famine. The country needs a party state or command economy, or it ends as overtaken at once.
1. No new error.log lines. The decision shows for an eligible country (Yugoslavia as the test case, North Korea, the PRC after its civil war; Mongolia is under the 3M floor); read peasant share and wealth ratio.
2. `.90`: journal entry, status line on one line, modifiers and their icons. Farm output falls (subsistence too) and grain gets dearer.
3. `.91`, then `.92`: each event and option, screenshot each; population before and after one death pass.
4. Inspectors: both figures. Ask for grain, accept and decline; annex the donor before it answers.
5. Each ending, then no campaign modifier left. A civil war during a campaign, both sides.
6. No `famine_political` event during a campaign or for two years after.
7. Observer runs: campaigns per run (expected 0 to 4, about 2 on average: a guess from some five candidate countries with 10 to 20 eligible years each), length, ending shares, total deaths, AI finances.
