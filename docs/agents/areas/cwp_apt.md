# The way out of military rule (`cwp_apt_`)

Lets a regime born of a coup, anywhere outside Western Europe, into the Transition to Democracy (`je_cwp_eur_transition`, [western-europe.md](western-europe.md), "Hook"). No journal entry of its own. Untested in game.

- **Who:** `cwp_apt_regime`: a successful coup in the last five years (`cwp_apt_seized`), oligarchy or autocracy as the law, not in Western Europe, not communist, not a former communist state (`cwp_tr_was_communist`: those keep the parliamentary test). `cwp_apt_origin` keeps the case for as long as the regime lasts and until the entry closes (`cwp_apt_case`).
- **Openings** (`cwp_apt_opening`, called by `cwp_eur_tr_opening`): a war lost after the coup; five years of army government in a row with legitimacy under 40; founders gone; legitimacy under 20 under another ruler. European countries keep the old list, unchanged.
- **After a coup** (`cwp_coup_on_succeeded`): the founders' mark is cleared and the new rulers are marked (next pulse, again after four months of army government), so a fallen dictator's death does not open the entry against a new junta. A war lost before the coup does not count (`cwp_apt_prior_defeat`), nor do elections held before it.
- **Limited vote:** landed, wealth or census voting (`cwp_apt_limited_vote`) shows its own status line and starts a ten-year clock (`cwp_apt_limited`, `cwp_apt_limited_clock`, kept by `cwp_apt_track`). When it runs out the entry ends as stalled with its own text.
- **Presidential republic:** `cwp_apt_settled` counts it as a finished constitution for these countries only; its enactment gets `cwp_apt_constitution_enactment` in the constitutional stage.
- **AI:** `cwp_apt_ai_wants_law` (through `cwp_eur_tr_wants_law`) raises the petition weight of universal suffrage while the entry is open, the army tolerates it and the reason for the opening still holds. A weight, not an enactment.
- **Text:** `cwp_tr_title` and `cwp_tr_reason` choose The Abertura (Portuguese), The Apertura (Spanish) or The Return to Civilian Rule. The switch `cwp_tr_flavor_latam` is set in `cwp_apt_track`. Own status lines and condition lines come first in the entry, behind `cwp_apt_case` / `cwp_apt_regime`.
- **Events:** `cwp_apt.1` and `.2` stand in for `cwp_eur_tr.1` and `.3` with the same effects; the entry's `immediate` (`cwp_apt_enter`) marks the European two as held. `cwp_eur_tr.2` (social pact) is shared.
- **Test:** `event cwp_apt.90 BRZ` makes a junta that lost a war; `event cwp_apt.91 BRZ` gives it suffrage and two elections.
- **Ledger:** endings of these cases are recorded as `apt_transition`, apart from `eur_transition`.

Open: a governing monarch without the constitutional amendment can only stall. Expected endings for these cases: consolidation 50-65%, stalled 10-20, bunker 15-25, rupture 5-15.
