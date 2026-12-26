# Territorial reversion (`cwp_rvn_`, events `cwp_reversion`)

Jack, 24 Dec 2026: "is Ryukyu independent? No. It should be US owned then handed over to Japan."

## Start state

- The United States owns all of `STATE_RYUKYU_ISLANDS` directly (unincorporated). There is no Ryukyuan country at the start and no occupation pact. The definition of `RYU` stays only because the disabled vanilla Ryukyu rivalry names it.
- Miyako and Yaeyama (`xBB27F6`) were the Republic of China's by mistake; they were part of Okinawa Prefecture and came under the US military government with the rest. The 787,000 people counted there belong to Taiwan's 1946 registry and are now in `STATE_FORMOSA`. The Han and Min homelands and China's war damage there are gone.
- The islanders keep Japanese-era schooling: `cwp_pop_had_colonial_schooling` leaves the Ryukyus out of the colonial literacy cut. They keep the colonial starting wealth tier (the islands were ruined).

## The rule

The only start fact is the global list `cwp_rvn_regions` (`cwp_rvn_mark_start`): territories taken from a country at the end of the war and administered apart without annexation. Everything else reads the list, not a tag or a date.

1. **Opening.** Monthly, a sovereign country gets `je_cwp_territorial_reversion` when its primary cultures are at least half the people of a listed state held by a country of another nation. Japan therefore has to regain its own sovereignty first.
2. **Request.** After five years, with relations at least cordial, no war with the holder and no recent refusal, the claimant asks: offering base rights by treaty, or asking without conditions (treaties already in force stay in force). The AI offers bases if it shares a power bloc or a military treaty with the holder, and waits a year before asking.
3. **Answer** (`cwp_reversion.1`). The holder agrees (state transferred and incorporated, relations +20 with a base treaty or +30 without) or refuses (10% radicals in the state, relations -10, no new request for four years). After a refusal (`cwp_reversion.2`) the claimant protests (relations -10, may ask again after two years, counts as another refusal) or lets it rest (legitimacy -5 for two years).
4. **Ending.** Any road that makes the claimant the owner counts as `returned`: the event, vanilla's state transfer in a treaty, a war. So a player holding the islands needs no button. The region then leaves the list. The hidden `void` ending (Japan a subject again, the islands independent) lets the question open again later.
5. **Not asking** for three years while the conditions hold costs legitimacy -5 until the request is made.

Guards: `cwp_rvn_movement_seeks_reversion` stops an islanders' secession war (in all seven long runs checked, Japanese in US-held islands had fought one, over West Micronesia), and the AI does not incorporate a listed state.

## Weights (untuned)

Refuse 100, +50 while the holder is at war, +150 if the claimant is in the other Cold War camp. Agree 5 with bases or 2 without, +5 each for a military tie, a major-power claimant and amicable relations, and +10, +20 or +40 after one, two or three or more refusals. By hand that is about 15 to 20% on the first request and 35 to 40% from the fourth, a median in the 1960s. Targets: `outcome-targets.tsv`, `territorial_reversion`.

Older saves: the list is set at game start only, so a game begun before this change keeps its Ryukyuan occupation subject and never opens the question.

## Check in game

US ownership of all three island groups on 1 January 1946 and no country called Ryukyu Islands; Formosa at about 6.3 million; no new error.log lines (state scopes in global lists, `random_scope_state` from a state region); the journal entry title, status line and two buttons; both events; the base treaty after a reversion with bases, with and without an earlier security treaty; whether the USA can release `RYU` as a country (its definition is still there).
