# Corruption (`cwp_corruption`)

Status 23 December 2026: built on its own branch, **not run in game**. Jack decides which parts go in; each part is one commit, followed by one commit of review fixes across all parts. Part 3 needs part 2; 4a needs only part 1. Part 4b (military goods) sits in the part 1 modifiers: to leave it out, delete the two `country_military_goods_cost_mult` lines and the sentences about it in the concept text and `cwp_corruption_systemic_desc`. To leave a part out, ask for a branch rebuilt without it rather than reverting by hand. It replaces the player-only system of the old `master`, which went with the 1.5 interface files.

## The rule

Every country has `var:cwp_corruption`, 0 to 100. Once a year it moves by at most 2 toward the script value `cwp_corruption_target`. No tag, date or start value is set by hand: at the start the level equals the target.

**The knob:** `cwp_corruption_strength` in `common/script_values/cwp_corruption_values.txt`. 1 = full, 0.5 = half, 0 = the level is counted and shown, and everything that changes the game is off, including the commission, campaign, scandals and journal entry (`cwp_corruption_is_on`). The coup term is a flat step: it is on at any strength above 0.

## Causes

The base is 15. Laws, institution levels, amendments and interest group traits add `country_cwp_corruption_add` (script only) in their own files, so the law panel shows them: `git grep -n country_cwp_corruption_add -- common`. The script value adds:

| Cause | Points |
|---|---|
| Contested elections with Judiciary below level 4 (a single-party state is not contested) | +15 |
| Amendment Electoral Clientelism | +10 |
| The strongest governing interest group has led for 10 / 20 years; it loses the count when it leaves government | +5 / +10 |
| Government wages very low / low / high / very high | +10 / +5 / -5 / -10 |
| Economy moved between state, cooperative and private ownership in the last 10 years, Judiciary below 4 | +10 |

A bureaucracy deficit is left out because the game already wastes taxes for it.

## Effects

A country has exactly one corruption modifier at a time (Jack, 24 December 2026: modifiers applied together for the same time are one modifier). Its values are per point above 20, times the knob.

| Level | Modifier | Effect at strength 1 |
|---|---|---|
| 0-20 | `cwp_corruption_low` | none, it names the band |
| above 20 | `cwp_corruption_moderate` | Tax Waste and government dividends waste +0.2% a point |
| 40 | `cwp_corruption_high` | the same, and approval of interest groups in government +0.05 a point (+1 at 40, +2 at 60, +3 at 80) |
| 60 | `cwp_corruption_systemic` | the same, and military goods cost +0.125% a point (+5% at 60) |
| 80 | `cwp_corruption_kleptocracy` | the same (+7.5% on military goods at 80; at 100, 16% waste, +4 approval, +10% military goods) |
| any above 20, strength 0 | `cwp_corruption_effects_off` | none; the level itself is in `var:cwp_corruption` |
| 60 | term in `cwp_coup_pressure` | +1 |

## Actions

- **Anti-Corruption Commission**: amendment, target -10.
- **Anti-Corruption Campaign**: decision from 40, once per ruler and at least 10 years apart. It moves the level only. The AI uses it from 60, or from 40 with the Educated Professionals in government.
- **Scandals** (`cwp_corruption.2` to `.4`): yearly chance 3% plus a fifth of the level, at most one in three years, only with contested elections and assembly or protected speech. While the dominant-party entry runs, `cwp_tmpl_dp.2` takes their place.
- **`je_cwp_corruption`**: opens after five years at 60 or more with the target there too (at most 20 countries at once unless it is the player, minor powers and up). Endings `reform` (level and target below 40), `contained` (40 to 60 after ten years), `kleptocracy`, `regime_fell`, `void`. The target shares in `outcome-targets.tsv` are first guesses.

## 1946 start values

From the laws and institution levels in the history files, before wages: Sweden 0, Britain 0, USA 5, Italy 15, Brazil 32, USSR 52, Nationalist China 57, India 75. 101 of 140 countries are at 40 or more, so they start with at least 4% waste. The order among corrupt countries fits 1980s surveys poorly.

## Test in game

1. Load: no new error.log lines. The first launch (24 December, combined build fe2e539f0) logged 688 lines because `is_strongest_ig_in_government` was asked about groups outside the government; use `cwp_corruption_leads_government` instead. Levels are read again three days after the start (`cwp_corruption_first_days`, a delayed on_action that nothing else in the mod uses); if they look wrong on day one, check them on 5 January.
2. Is `country_cwp_corruption_add` summed from a law's `institution_modifier`? Sweden should start near 0 and the USSR near 52. If institution levels are not counted, Sweden shows about 25.
3. `government_wage_level` in script (nothing used it before): set wages to very low, check that the target rises by 10.
4. Is a script-only type counted in an interest group trait while the group is unhappy?
5. Screenshots: a law tooltip, the Low and High Corruption modifiers with the concept tooltip open, the alert, the budget's Tax Waste tooltip, the decision, `cwp_corruption.1` and `.4`, `je_cwp_corruption`.
6. A revolution that wins against a corrupt government: does `cwp_corruption.5` fire? It relies on `civil_war_target_var` still being set when the chained on_action runs, as `cwp_tmpl_cs_mark_own_revolution` does. Rebels copy the level of the state they fight.
7. Two observer runs to 1966 at strength 0 and 1: defaults among small states, GDP, `tax_waste_share`, coups per decade, spread of the level.

## Not built

Numbered accounts, bans on bribes abroad, and the links to loans and clients.
