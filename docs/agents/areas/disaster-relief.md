# Disaster relief as a test of the regime (`cwp_dis`)

## What it adds
A severe earthquake, flood or coastal storm in an independent or self-governing country opens `cwp_dis.1` (+20 devastation in the hardest hit state):
- pay from the budget (`cwp_cost_m`, 12 months): faster recovery, 10% loyalists in the state, +3 legitimacy for a year;
- appeal abroad (`.5`, `.2`): both camp leaders, or failing both the richest friendly neighbour, may offer; `.3` 45 days later. Accepting: donor pays `cwp_cost_s`, relations +15, +150 leverage if the donor leads a bloc and the victim is in none. No offer: late relief with radicals, or nothing (+10 devastation, 15% radicals);
- friends of the government (`cwp_cost_s`): the strongest ruling IG gains approval. After a year (`.6`) it usually comes out (`.4`): prosecute (IG loses approval and clout, +5 legitimacy) or bury it (10% radicals, 20% if turmoil is high or the state is no homeland; movements more active). Outlawed dissent or censorship make it likelier to stay buried (3% radicals).

Only the victim and asked donors get popups. No tags or dates.

## Files
`common/on_actions/cwp_dis_on_actions.txt`, `common/scripted_effects/cwp_dis_effects.txt`, `common/scripted_triggers/cwp_dis_triggers.txt`, `common/static_modifiers/cwp_dis_modifiers.txt`, `events/cwp_dis_events.txt`, `localization/english/cwp/dis/`. One shared edit: `events/natural_disasters_events.txt` events 1 to 4 and 6 skip state regions with `cwp_dis_story` (3 years), so one disaster gives one popup.

## Frequency
Each state region is checked every 3 months (`HARVEST_CONDITION_PERIOD`), so 4 checks a year, at the type's `chance`. Region counts are a script's count of the region files; treat results as estimates.

| Type | Regions x chance x 40 = starts a decade | Severe (intensity) | Gate | Stories |
|---|---|---|---|---|
| Earthquake | 92 x .00225 (ring) = 8.3; 145 x .0021 (alpide) = 12.2; rift never reaches 3.5 | >= 3.5: 5.2 to 9 | 70% | 4 to 6 |
| Flood | about 519 x .0025 = 52 | >= 5: 17 to 26 | 25% | 4 to 7 |
| Extreme winds, coast only (guess 60%) | 677 x .0025 x .6 = 41 | >= 4: 14 to 20 | 20% | 3 to 4 |
| Tsunami | chance 0 | any | none | 0 |

The low figures assume the engine rolls intensity continuously, the high ones whole numbers. Total about 11 to 17 before the 10-year cooldown per country and the subject filter, which should leave roughly 8 to 14 a decade. Tune the three `random` chances and intensity floors in `cwp_dis_check`.

## Defaults chosen
Self-governing = dominion, personal union, tributary or a self-governing realm of the Crown. "Good relations" = cordial for neighbours, at least poor for camp leaders. Richest = highest GDP.

## A launch must check
No new error.log lines, above all from `scope:area.type` and `scope:intensity` in `cwp_dis_check`. Screens: the four popups' text and tooltips. Console:
- `event cwp_dis.90 TAG` (quake in the capital region, skips the gate) and `.91` (flood). Unproven: whether a scripted condition fires `on_harvest_condition_started_in_country`.
- `event cwp_dis.92 TAG` opens the story directly (no disaster needed).
- Take option c, then `event cwp_dis.93 TAG` for the scandal.
- Appeal abroad: `.2` reaches camp leaders, `.3` arrives 45 days later with their names.
- Count stories in an observer run over a decade.

## Not built
Victim-side journal entry, changes to the emergency relief decree, stories for droughts, famines or eruptions.
