# Small state, big base: the fishing limits dispute (`cwp_base_`)

A minor country that its camp leader relies on can threaten to close its door to that leader unless it gets its way against a bigger partner over fishing limits (model: Iceland and Keflavik). Journal entry `je_cwp_base_fishing`, pattern "mission, then a button" (je-design-patterns 3). No bar.

## Files

`common/journal_entries/cwp_base_fishing.txt`, `scripted_buttons/cwp_base_buttons.txt`, `scripted_effects/cwp_base_effects.txt`, `scripted_triggers/cwp_base_triggers.txt`, `script_values/cwp_base_values.txt`, `static_modifiers/cwp_base_modifiers.txt`, `on_actions/cwp_base_on_actions.txt`, `events/cwp_base_events.txt` (`cwp_base.2` to `.6`), `localization/english/cwp/base/`.

## Who and when

- Small state: independent, below unrecognized major power, at least 3 fishing wharf levels to open (1 to stay open), in a camp, not its leader, grants the leader military access by treaty or is in the leader's power bloc.
- Rival: independent, same camp, not the leader, larger GDP, fishing wharves on the same or a neighbouring sea (same strategic region, or a listed neighbouring pair in `cwp_base_sea_neighbour`; a hand-made table, since script has no test for shared sea).
- Yearly: candidates and their rival are cached (a rival with negative relations first, then the one with the most fishing wharf levels); 15% chance to call one up (`cwp_base_called`, 3 months), never while two are open. The entry has one opener, its own `possible` block: called, or relations with the rival at -50 or worse, so a player can bring it about. Script never adds it, because every country already holds the inactive entry and `add_journal_entry` would fail.
- 15 years cooldown after an ending, 2 after a lapse. 5 years to send the ultimatum.

## Flow

Button: the leader must value the base (military access or bloc), and either relations with the rival are -20 or worse or the other camp leader is cordial (20 or better). Neither of the two holds in 1946. While the entry is open, each month has a 6% chance of a clash at sea (rival relations -10, down to about -30 to -40). Protector (`.2`): lean (AI 65) / pay (25, +10 major rival, +5 correlation) / call (25), also shifted by relations and debt. Ally (`.3`): concede (65) / refuse (35). Small state (`.4`): back down (75) / carry out (25). Late answers do nothing once the dispute is closed.

## What ignoring it costs

After a year without an ultimatum our fishing wharves lose 10% throughput, renewed monthly until we send it or the entry closes. It pauses while we damage relations with the rival or improve them with the other camp leader, since that takes longer than a year. If five years pass with the dispute still live, the entry ends as `ignored`: wharves -10% and legitimacy -5 for five years, and the 15-year cooldown. It ends as `lapsed`, without a cost, only when the case itself falls away (war with the rival, an ultimatum that gets no answer in six months, or a party no longer qualifies). A player always has a step open: relations with the rival or with the other camp leader. The counter is the entry's own variable `cwp_base_grace`, not `cwp_neglect`, so this feature can land without that branch.

## Estimated shares (hand calculation, not observed)

Assumes cordial relations between the camp leader and both sides, and 30% of entries without an ultimatum (clashes and AI readiness, a guess): those end as `ignored`, or `lapsed` when the case falls away.

| Case | concede | pay | back down | closed | ignored or lapsed |
|---|---|---|---|---|---|
| Major rival | 24 | 20 | 20 | 7 | 30 |
| Minor rival | 27 | 15 | 20 | 7 | 30 |
| Major rival, correlation favours paying | 26 | 24 | 15 | 5 | 30 |

All stay inside `outcome-targets.tsv` with 20% to 40% ending without an ultimatum, nearly all of them as `ignored`.

## Numbers to tune

Our wharves +20%, the rival's wharf states on neighbouring waters -10%, for 10 years. Payment: small state gets 5% of its own weekly revenue, protector pays 2% of its own, 5 years (not an equal transfer, so a great power's money cannot flood a small economy). Back down: -10% prestige, -10 legitimacy, 5 years. Carry out: relations -40 with the protector, +30 with the other leader. AI readiness to press: 3% a month (about 84% of entries over 5 years). Targets: `outcome-targets.tsv`, key `base_fishing`.

Carrying it out withdraws the small state from every treaty that gives the leader military access, including any other articles in that treaty.

## 1946 starts that can qualify

No military access treaties exist at the start, so these rest on membership of the US bloc. Wharf levels from history: Iceland 3, Belgium 4, Netherlands 6, Portugal 9, Denmark 17, Norway 23, Italy 31. Each must also rank below unrecognized major power, which is set in game (Italy is the doubt), and have a larger fishing neighbour. Poland (5) and Albania (3) are Soviet subjects, so excluded. With the largest-wharf pick, Iceland likely faces France (63) rather than Britain (47). Camps are set by the Cold War monthly pulse; the first roll is a year in.

## Game launch checks

1. New game as Iceland. Wait for the first yearly pulse, which picks the rival, then set relations with the likely rival (France or Britain) to -50 (debug), and see the entry appear.
2. Journal panel: status line, button tooltip (value required, then one of two), the neutral reason text before activation, six outcome headers and tooltips, text of `_reason`.
3. `event cwp_base.2` needs the saved scopes, so test through the button. Check all three answers, then `.3`, `.4`, `.5`, `.6`.
4. Carry out: confirm Iceland leaves the bloc (or the tooltip says it cannot) and any access treaty ends with break penalties. Check `error.log` for `cwp_base`.
5. Leave the entry alone: "Foreign Boats on Our Grounds" appears after a year and goes when the ultimatum is sent; after five years "Fishing Grounds Given Up" follows.
6. After an ending and its cooldown, confirm the entry can open again (not known for certain).
7. Confirm the wharf modifiers change wharf throughput, including the state modifier on the rival's coasts.

## Not built

Other disputes than fishing; a foreign base treaty as trigger; notices to third countries.
