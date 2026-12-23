# Small state, big base: the fishing limits dispute (`cwp_base_`)

A minor country that its camp leader relies on can threaten to close its door to that leader unless it gets its way against a bigger partner over fishing limits (model: Iceland and Keflavik). Journal entry `je_cwp_base_fishing`, pattern "mission, then a button" (je-design-patterns 3). No bar.

## Files

`common/journal_entries/cwp_base_fishing.txt`, `scripted_buttons/cwp_base_buttons.txt`, `scripted_effects/cwp_base_effects.txt`, `scripted_triggers/cwp_base_triggers.txt`, `script_values/cwp_base_values.txt`, `static_modifiers/cwp_base_modifiers.txt`, `on_actions/cwp_base_on_actions.txt`, `events/cwp_base_events.txt` (`cwp_base.2` to `.6`), `localization/english/cwp/base/`.

## Who and when

- Small state: independent, below unrecognized major power, at least 3 fishing wharf levels, in a camp, not its leader, grants the leader military access by treaty or is in the leader's power bloc.
- Rival: independent, same camp, not the leader, larger GDP, fishing wharves on the same or a neighbouring sea (same strategic region, or a listed neighbouring pair in `cwp_base_sea_neighbour`; a hand-made table, since script has no test for shared sea).
- Yearly: candidates and their rival are cached (a rival with negative relations first); 15% chance to open one. Never more than two by the roll. It also opens by itself for a candidate whose relations with the rival are -50 or worse, so a player can bring it about.
- 15 years cooldown after any ending. 5 years to send the ultimatum.

## Flow

Button: two of three (relations with rival -20 or worse; other camp leader 0 or better; leader values the base). The third is always met while the entry is live, so one of the first two is needed. Protector (`.2`): lean (AI 50) / pay (25) / call (25), shifted by the correlation of forces, rival rank, relations and debt. Ally (`.3`): concede (65) / refuse (35). Small state (`.4`): back down (75) / carry out (25).

## Numbers to tune

Wharves +20% / -10% for 10 years. Payment: small state gets 5% of its own weekly revenue, protector pays 2% of its own, 5 years (not an equal transfer, so a great power's money cannot flood a small economy). Back down: -10% prestige, -10 legitimacy, 5 years. Carry out: relations -40 with the protector, +30 with the other leader. AI readiness to press: 2% a month (about 70% of entries over 5 years). Targets: `outcome-targets.tsv`, key `base_fishing`.

Carrying it out withdraws the small state from every treaty that gives the leader military access, including any other articles in that treaty.

## 1946 starts that can qualify

No military access treaties exist at the start, so these rest on bloc membership (all members of the Western bloc, with fishing wharves in history): Iceland (3 levels; rival Britain or Norway), Norway (23; rival Britain or France), Denmark (17; rival Britain or France). Norway and Denmark only while ranked below major power. Camps are set by the Cold War monthly pulse; the first roll is a year in.

## Game launch checks

1. New game as Iceland. Wait for the first yearly pulse, or set relations with Britain to -50 (debug), and see the entry appear.
2. Journal panel: status line, button tooltip (three conditions, two needed), five outcome headers and tooltips, text of `_reason`.
3. `event cwp_base.2` needs the saved scopes, so test through the button. Check all three answers, then `.3`, `.4`, `.5`, `.6`.
4. Carry out: confirm Iceland leaves the bloc and any access treaty ends. Check `error.log` for `cwp_base`.
5. Confirm the wharf modifiers change wharf throughput.

## Not built

Other disputes than fishing; a foreign base treaty as trigger; notices to third countries.
