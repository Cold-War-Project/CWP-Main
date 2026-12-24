# Disaster relief as a test of the regime (`cwp_dis`)

## What it adds
A severe earthquake, flood or coastal storm in an independent or self-governing country opens `cwp_dis.1` (+20 devastation in the hardest hit state):
- pay from the budget (`cwp_cost_m`, 12 months): faster recovery, 10% loyalists in the state, +3 legitimacy for a year;
- appeal abroad (`.5`, `.2`): both camp leaders, or failing both the richest friendly neighbour, may offer; `.3` 60 days later. Accepting: donor pays `cwp_cost_s`, relations +15, +150 leverage if the donor leads a bloc and the victim is in none; otherwise the victim pays `cwp_cost_s` for 12 months. The victim's own subjects are not donors, and an offer lapses if the donor is gone or at war by the time `.3` fires. No offer: late relief with radicals, or nothing (+10 devastation, 15% radicals);
- friends of the government (`cwp_cost_s`): the strongest ruling IG gains approval. After a year (`.6`) it usually comes out (`.4`): prosecute (IG loses approval and clout, +5 legitimacy) or bury it (10% radicals, 20% if turmoil is high or the state is no homeland; movements more active). Outlawed dissent or censorship make it likelier to stay buried (3% radicals).

Only the victim and asked donors get popups. No tags or dates.

## Drought and famine (`je_cwp_drought`)

A slow disaster. A drought of intensity 3.5 or more in a state with 500,000 people and 30% peasants (and no famine yet) opens the journal entry and `cwp_dis.10`: order grain, relief works, keep exporting, or wait. Grain, works and an appeal stay open as once-per-drought buttons; exporting is offered only here.

**Warning season** (9 months under Protected Speech, 7 Right of Assembly with elections, 6 without, 5 Censorship, 3 Outlawed Dissent), then a count of the preparations that hold: grain arrived, relief works open, the Emergency Relief decree in the state, market access of 75%, a grain farm past simple farming, a famine code. Needed: 4, or 5 from intensity 5, one more after exporting. Lead times make the length of the warning count: Outlawed Dissent can still open works, but no grain arrives in time.

| Act | Cost for a year | Arrives in | In the lean season |
|---|---|---|---|
| Grain | `cwp_cost_m` with 6 or more months left, then `cwp_cost_l` | 4 months | severity -1 |
| Relief works | `cwp_cost_s` | 3 months | severity -1; +10% infrastructure for 2 years |
| Foreign grain | an obligation, or freight `cwp_cost_s` for both camps' grain | 2 for the answer + 2 | severity -2 |
| Free kitchens (lean season only) | `cwp_cost_m` | at once | severity -2 |
| Keep exporting | earns `cwp_cost_m` | | +1 preparation needed for good; no grain purchase or appeal while the contracts run (12 months); 10% radicals if hunger comes meanwhile. Buying the contracts back ends the income, costs `cwp_cost_s` and lifts only the ban |

| Preparations missing | Result |
|---|---|
| 0 | `avoided`: +3 legitimacy for 2 years, 5% loyalists; severe drought +5 legitimacy and +2 Rural Folk approval for 3 years, 10% loyalists |
| 1 / 2 / 3 or more | hunger (severity 2) / famine (3) / famine (4) |

Money: grain and works cost 7% of weekly revenue for a year, about what +3 legitimacy for 2 years is worth. Relieving a drought nobody prepared for costs the same 7% (kitchens and works) plus 0.9% dead, for +2.

**Lean season** (9 months, `cwp_dis.11`). Severity = the start value less what arrives in the lean season, +1 for denial, 0 to 5. What arrived earlier is already in the start value (its variable goes to -1). A pass 6, 3 and 0 months before the harvest kills 0.3% of the lower strata of the state per point: 0.9% a point by the harvest, 4.5% at most (denied, nothing prepared). The forecasts (`cwp_dis_dr_forecast*`) add up the passes to come with the relief that will have arrived. Relief that would save nobody is not offered, and `cwp_dis.11` stays away if what is under way is enough. No food security penalty: the game's own starvation would kill the same people twice.

Endings: `relieved` (under 1% dead: +2 legitimacy for 2 years), `unrelieved` (1% or more: -10 legitimacy and -3 Rural Folk approval for 5 years, 15% radicals, movements more active). Any neglected hunger ends in `unrelieved` (1.8% at least); so does a famine met with works or grain alone. `denied`: see below. State lost or no longer ours to relieve: `void`, the payments stop, hunger and deaths end with the story (the new owner gets no story: the region is marked for 3 years).

**A test of the regime** (Sen: famines are rare where the press is free). Laws decide, never tags. `cwp_dis_press_free`: Protected Speech, or Right of Assembly under an elected government (most autocracies of 1946 start with that law). `cwp_dis_press_silenced`: Censorship or Outlawed Dissent. The rest can neither deny a famine nor pays for ignoring one until the harvest.
- Free press: a long warning; leaving the hungry to charity costs 5 legitimacy for a year; the AI weighs relief higher.
- Silenced press: a short warning, and one more answer, denial: no new relief, severity +1, no unrest now. Denial and appeal exclude each other: who has asked abroad cannot deny, who denies cannot ask. "Admit the famine" ends it (-5 legitimacy for a year) and asks `cwp_dis.11` again.
- A famine denied until the harvest may come out in each of 4 years (`cwp_dis.14`): 15% under Outlawed Dissent, 25% Censorship, 60% free press, +20% under a new ruler. The scandal (`cwp_dis.13`): publish (-5 legitimacy, Intelligentsia +3 and Rural Folk +2 approval, 2 years), blame the officials (strongest ruling group -3 approval and -10% strength for 3 years), blame the last ruler (new ruler only: +5 legitimacy for 2 years, movements more active) or seize every copy (20% radicals, movements more active). Never out: 5% radicals.

**Appeal abroad** (once, from the event or a button; not under Isolationism): `cwp_dis.5` and `.2` as after a quake, answer in `cwp_dis.12`, the grain 2 months after it. One donor: grain, relations +15, leverage as before, and we owe an obligation; the other camp's leader, if it offered too, takes it badly (-10). A country in neither camp may take both: +10 each, no obligation, but it pays the freight (`cwp_cost_s`). The donor pays `cwp_cost_s` for a year.

**What lasts.** 3 months after `avoided`, `relieved` or a published scandal a commission reports (`cwp_dis.15`); never after a famine left unrelieved. After a scandal the report has its own text and no credit to take. One of:
- famine code, no time limit (-3% bureaucracy): a standing preparation, 2 more months of warning, and quake, flood and storm relief for `cwp_cost_s` instead of `cwp_cost_m`;
- grain reserve (`cwp_cost_s` for 2 years): opened in the next drought, counts as the grain at once, then empty;
- the credit: +5 legitimacy for 3 years.
A second good drought can add the other institution or refill the reserve.

**One story.** The regions carry `cwp_dis_story` (natural disaster events 1 to 6 skip them), no quake story opens during a drought, and `famine_yearly_events` (vanilla's seven famine events) is off for a country while the entry is open and for 730 days after (`cwp_dis_dr_told`, since a drought lasts up to 24 months): a trigger in `common/on_actions/00_on_actions_yearly.txt`. A state that already has a famine opens no entry.

**Running cost.** Nothing runs in countries without a drought. The hook is a code on_action: one check when a harvest condition starts. The monthly step lives in the journal entry (about 1 country at a time); the pops of the state are counted only at the start of the lean season and at the three passes.

**Frequency.** 597 of 677 land regions can have droughts (script's count) x .0025 x 40 = 60 starts a decade; intensity 3.5 or more 60%: 36; self-governing owner about 80%: 29; peasants 30% and 500,000 people about 45% (guess): 13; about 1.5 countries each: 19; cooldown and repeats in China and India -30%: 13; the 60% gate: **about 8 a decade**, 1 to 4 a continent. Fewer as peasants leave the land. Tune the chance and the intensity floor in `cwp_dis_dr_check`.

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

## Interface for other features
- `has_journal_entry = je_cwp_drought`: a drought or famine is being told; `cwp_dis_dr_hungry = yes`: the lean season; `var:cwp_dis_dr_state`: the state (kept 5 years after).
- `has_modifier = cwp_dis_dr_unrelieved` (5 years): the government let people starve. `has_variable = cwp_dis_dr_secret` (up to 4 years, 5 at most): it hides a famine. Both suit a coup's or a movement's grievances.
- `has_modifier = cwp_dis_famine_code`, `has_variable = cwp_dis_grain_reserve`: the lasting answers.
- `cwp_dis_press_free`, `cwp_dis_press_silenced`; `cwp_dis_dr_start = { NEED = 4|5 }` with `scope:state` opens a drought.

## When the economy branch lands (`cwp_food`)
Not needed by this branch; one link commit then keeps one famine to one story:
1. `cwp_food.1` gets the trigger `NOT = { has_journal_entry = je_cwp_drought }`, and `cwp_food_apply_state` skips the state in `var:cwp_dis_dr_state` while the entry is open: the shortfall of a drought is told here, war, campaign and second-year shortfalls there.
2. That branch stubs vanilla's famine events; the trigger on `famine_yearly_events` is then idle.
3. Let its Emergency Relief AI weight also count a drought in the warning season.

**With the mass campaign (`cwp_camp`).** No drought story opens while a campaign runs or for 24 months after it (`cwp_dis_dr_check`), and no campaign can be ordered while the drought entry is open (`cwp_camp_eligible`, shown in the decision). On `famine_yearly_events` both features share one trigger: keep all four conditions.

## A launch must check
No new error.log lines, above all from `scope:area.type` and `scope:intensity` in `cwp_dis_check`. Screens: the four popups' text and tooltips. Console:
- `event cwp_dis.90 TAG` (quake in the capital region, skips the gate) and `.91` (flood). Unproven: whether a scripted condition fires `on_harvest_condition_started_in_country`.
- `event cwp_dis.92 TAG` opens the story directly (no disaster needed).
- Take option c, then `event cwp_dis.93 TAG` for the scandal.
- Appeal abroad: `.2` reaches camp leaders, `.3` arrives 60 days later with their names.
- Count stories in an observer run over a decade.
- `event cwp_dis.94 TAG` (severe drought through the hook, in the state with most peasants) or `.95` (journal entry directly); `.96` runs the present season to its last month, arrivals and deaths included, and it ends at the next monthly update.
- The Drought panel: status line, the ticked list of preparations in "Nobody starves", four buttons at most, no overflow: the longest status line is "Lean season in 5 months · 2 of 4 ready · grain in 4, works 3" (60 characters). State name in the text (`ROOT.Var(...).GetState.GetStateRegion.GetName`).
- `event cwp_dis.95` in a country under censorship, `.96`, then deny; `.96` twice; `.97` for the scandal. After a good ending `.98` brings the commission; with the code, `cwp_dis.92` shows the cheaper relief. Appeal: `.12` arrives after 60 days, both buttons in a country of neither camp, an obligation in the diplomacy panel.
- A pass: the state's population falls and "Drought deaths" rises by the same number. Unproven: `kill_population_percent_in_state` with `strata`.
- Order grain and works in `.10`: the status line counts both down each month, "Ready" rises when they arrive. Under Outlawed Dissent the works open in the month the lean season begins; the grain comes too late.
- Neglect a famine (`.95`, wait, `.96`, charity): the forecast in the popup matches "Drought deaths" at the harvest, and the ending is "left to die".
- `cwp_dis.10` has four options, `cwp_dis.11` four or five: nothing cut off.
- The Emergency Relief decree must still be in force when the warning season ends. Its own condition needs a drought, famine or devastation in the state, so it may lapse if the drought ends first; `.95` starts no real drought, use `.94` for it.
- After a hidden famine whose ruler has died: "Blame the last ruler" shows in `.97`.

## Not built
Changes to the emergency relief decree or its AI weight (the AI does not know a drought is coming when it picks decrees, so it usually has one preparation fewer than a player; the outcome targets allow for it), stories for eruptions.
