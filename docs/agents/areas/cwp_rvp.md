# The Revolution in Power (`je_cwp_rvp_revolution`, prefix `cwp_rvp_`)

Built 24 December 2026 from the judged design of task 9, piece 2. Untested in game. Shape: competing checklists, one of them four live promises (je-design-patterns.md, pattern 2). No buttons and no bar: the player acts through laws, schools, treaties and a diplomatic action.

## How it opens

- Every revolutionary country carries `cwp_rvp_rising` (`on_revolution_start`, plus a monthly net). `on_civil_war_won` fires hidden `cwp_rvp.91` on a winner that still carries it, five days later; it waits while another civil war runs, and tries again up to three times, 30 days apart, if the winner is still marked revolutionary or has no radical government yet. A government that crushed a revolt never carries the marker; secessions are not marked.
- `cwp_rvp_can_open`: sovereign, below great power, not opened in the last 20 years, `cwp_rvp_is_radical` (a communist state, or a ruler or leading government group with one of seven radical ideologies). No population floor, no AI cap.
- Other content may call `cwp_rvp_try_open = yes` in country scope for a revolution that won without a war.

## The course

| Choice (`.1`) | What runs |
|---|---|
| Socialism in one country | `cwp_rvp_mobilization`; the promises decide |
| Proletarian internationalism | `cwp_rvp_export`; one supported country is remembered in `cwp_rvp_target`; `.2` a general leaves for it (a year in), `.3` news from the mountains (its movement under 3% after a year, or five years on) |
| Elections within two years | `cwp_rvp_ballot`; `.4` after 24 months. Without a free franchise (`cwp_rvp_free_franchise`: a single-party state has none) every vote on universal suffrage gets +20% once |

Promises (`cwp_rvp_kept`): land reform law, schools at 3, living standard one point above the day of victory, a great-power protector. Fewer than two after five years: `cwp_rvp_disillusion` until the second is kept.

`.5` "The Patron's Deliveries Stop": 24 months in a row with a great power behind us (its bloc, alliance, defensive pact, money transfer or economic aid), then 12 without any. Runs from `on_monthly_pulse_country` while the entry is open and for 15 years after `consolidated`. Economic aid alone could not carry it: `cwp_cw_economic_aid` excludes communist states.

## Endings (key `rvp_revolution`; the first that is true wins)

`overthrown` 12-22, `spread` 8-16, `ballot` 12-22, `consolidated` 35-45, `exhausted` 10-20, hidden `void` 0-5 (subject). `overthrown` needs a coup, or 12 months in a row without revolutionaries in the lead and no election to explain it. `ballot` needs the promise of elections to stand, or a vote that removed the revolutionaries: a revolution that wins ordinary elections without a promise can still be `consolidated`, which also needs peace at home. When rebels win a civil war against a revolution in power, the entry may vanish with the old government: the rebels carry `cwp_rvp_against` and their victory records `overthrown`, unless the entry had already closed (the cleanup takes the marker back). When rebels win in the supported country, `cwp_rvp_target` moves to the rebel country (`cwp_rvp_target_rebels`).

## The S1 switch

`cwp_rvp_pact_available` (`cwp_rvp_triggers.txt`) is `always = yes`: `cwp_cw_fraternal_support` is open to holders of `cwp_rvp_export` (S1, `cwp_cold_war_actions.txt`), limited to countries within earshot by `cwp_rvp_fraternal_target_ok`; the texts name the action and the target is read from the pact. If S1 is taken out, set it to `always = no`: internationalism then opens `cwp_rvp.6`, where the country picks one of up to three countries within earshot (adjacent, or both capitals in Latin America or both in Southeast Asia) and `cwp_rvp_radio` raises communist appeal there by 25% for 36 months.

## To check in a launch

The marker survives on the winner; which of the two ways the ledger counts a counter-revolution; the four ticks of the consolidated ending; how fast the AI keeps promises (`cwp_rvp_ai_wants_law` works only once it is hooked into `cwp_je_ai_wants_law`). Test: `event cwp_rvp.90 TAG` opens the entry with every condition skipped; `cwp_rvp_testing` then keeps a non-radical country from ending as overthrown at once.
