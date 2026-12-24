# Disaster relief as a test of the regime (`cwp_dis`)

## What it adds
A severe earthquake, flood or coastal storm in an independent or self-governing country opens `cwp_dis.1` (+20 devastation in the hardest hit state):
- pay from the budget (`cwp_cost_m`, 12 months): faster recovery, 10% loyalists in the state, +3 legitimacy for a year;
- appeal abroad (`.5`, `.2`): both camp leaders, or failing both the richest friendly neighbour, may offer; `.3` 60 days later. Accepting: donor pays `cwp_cost_s`, relations +15, +150 leverage if the donor leads a bloc and the victim is in none; otherwise the victim pays `cwp_cost_s` for 12 months. The victim's own subjects are not donors, and an offer lapses if the donor is gone or at war by the time `.3` fires. No offer: late relief with radicals, or nothing (+10 devastation, 15% radicals);
- friends of the government (`cwp_cost_s`): the strongest ruling IG gains approval. After a year (`.6`) it usually comes out (`.4`): prosecute (IG loses approval and clout, +5 legitimacy) or bury it (10% radicals, 20% if turmoil is high or the state is no homeland; movements more active). Outlawed dissent or censorship make it likelier to stay buried (3% radicals).

Only the victim and asked donors get popups. No tags or dates.

## Drought and famine (`je_cwp_drought`)

A slow disaster. A drought of intensity 3.5 or more in a state with 500,000 people and 30% peasants opens the journal entry and `cwp_dis.10`: buy grain (`cwp_cost_m`, 12 months), relief works (`cwp_cost_s`, +10% infrastructure in the state for 2 years) or keep exporting (earns `cwp_cost_s`). The choices left out stay open as once-per-drought buttons.

**Warning season** (6 months), then a count of the preparations that hold: grain bought, relief works open, the Emergency Relief decree in the state, market access of 75%, a grain farm past simple farming. Needed: 3, or 4 from intensity 5, one more while grain is exported.

| Preparations missing | Result |
|---|---|
| 0 | `avoided`: +5 legitimacy and +2 Rural Folk approval for 3 years, 10% loyalists |
| 1 | hunger (severity 2) |
| 2 or more | famine (severity 3) |

**Lean season** (9 months, `cwp_dis.11`). Severity = the start value, -2 free kitchens (`cwp_cost_m`), -1 relief works, -1 grain. A pass every 3 months kills part of the lower strata of the state:

| Severity | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| A pass | 0 | 0.1% | 0.3% | 0.8% | 1.2% |
| By the harvest | 0 | 0.3% | 0.9% | 2.4% | 3.6% |

Endings: `relieved` (some relief and under 1% dead: +3 legitimacy for 2 years, 5% loyalists), `unrelieved` (-10 legitimacy and -3 Rural Folk approval for 5 years, 15% radicals, movements more active). Exporting when hunger begins adds 10% radicals.

**One story.** The regions carry `cwp_dis_story` (natural disaster events 1 to 6 skip them), no quake story opens during a drought, and `famine_yearly_events` (vanilla's seven famine events) is off for a country while the entry is open: a one-line trigger in `common/on_actions/00_on_actions_yearly.txt`.

**Frequency.** 597 of 665 land regions can have droughts (script's count) x .0025 x 40 = 60 starts a decade; intensity 3.5 or more 60%: 36; self-governing owner about 80%: 29; peasants 30% and 500,000 people about 45% (guess): 13; about 1.5 countries each: 19; cooldown and repeats in China and India -30%: 13; the 60% gate: **about 8 a decade**, 1 to 4 a continent. Fewer as peasants leave the land. Tune the chance and the intensity floor in `cwp_dis_dr_check`.

Files: `cwp_dis_drought_*` in `common/scripted_effects`, `scripted_triggers`, `static_modifiers`; `common/script_values/cwp_dis_values.txt`; `common/scripted_buttons/cwp_dis_buttons.txt`; `common/journal_entries/cwp_drought.txt`; `localization/english/cwp/dis/cwp_dis_drought_l_english.yml`.

## Files (earthquake, flood, storm)
`common/on_actions/cwp_dis_on_actions.txt`, `common/scripted_effects/cwp_dis_effects.txt`, `common/scripted_triggers/cwp_dis_triggers.txt`, `common/static_modifiers/cwp_dis_modifiers.txt`, `events/cwp_dis_events.txt`, `localization/english/cwp/dis/`. One shared edit: `events/natural_disasters_events.txt` events 1 to 6 skip state regions with `cwp_dis_story` (3 years), so one disaster gives one popup.

## Frequency
Each state region is checked every 3 months (`HARVEST_CONDITION_PERIOD`), so 4 checks a year, at the type's `chance`. Region counts are a script's count of the region files; treat results as estimates.

| Type | Regions x chance x 40 = starts a decade | Severe (intensity) | Gate | Gated |
|---|---|---|---|---|
| Earthquake | 92 x .00225 (ring) = 8.3; 145 x .0021 (alpide) = 12.2; rift never reaches 3.5 | >= 3.5: 8.2 to 9 | 25% | 2.1 to 2.3 |
| Flood | about 519 x .0025 = 52 | >= 5: 17 to 26 | 9% | 1.5 to 2.3 |
| Extreme winds, coast only (guess 60%) | 677 x .0025 x .6 = 41 | >= 4: 14 to 20 | 8% | 1.1 to 1.6 |
| Tsunami | chance 0 | any | none | 0 |

The low figures assume the engine rolls intensity continuously, the high ones whole numbers. The hook runs once per country touched, about 2.1 eligible countries per disaster area, so 4.7 to 6.2 gated disasters give about 10 to 13 stories. A simulation with the 10-year cooldown per country and the subject filter gives about 9 to 12 a decade. Tune the three `random` chances and intensity floors in `cwp_dis_check`.

## Defaults chosen
Self-governing = dominion, personal union, tributary or a self-governing realm of the Crown. "Good relations" = cordial for neighbours, at least poor for camp leaders. Richest = highest GDP.

## A launch must check
No new error.log lines, above all from `scope:area.type` and `scope:intensity` in `cwp_dis_check`. Screens: the four popups' text and tooltips. Console:
- `event cwp_dis.90 TAG` (quake in the capital region, skips the gate) and `.91` (flood). Unproven: whether a scripted condition fires `on_harvest_condition_started_in_country`.
- `event cwp_dis.92 TAG` opens the story directly (no disaster needed).
- Take option c, then `event cwp_dis.93 TAG` for the scandal.
- Appeal abroad: `.2` reaches camp leaders, `.3` arrives 60 days later with their names.
- Count stories in an observer run over a decade.
- `event cwp_dis.94 TAG` (severe drought through the hook, in the state with most peasants) or `.95` (journal entry directly); `.96` ends the present season at the next monthly update.
- The Drought panel: status line, the ticked list of preparations in "Nobody starves", three buttons, no overflow. State name in the text (`ROOT.Var(...).GetState.GetStateRegion.GetName`).
- A pass: the state's population falls and "Dead" rises by the same number. Unproven: `kill_population_percent_in_state` with `strata`; a negative `state_food_security_add`; whether it brings the famine alert too soon.

## Not built
Changes to the emergency relief decree or its AI weight (the AI does not know a drought is coming when it picks decrees), stories for eruptions.
