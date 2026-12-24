# UN observers, elections in a divided nation, the headquarters (`cwp_un24_`)

Built 24 December 2026 after a comparison with the mod's 2024 United Nations screens. **Untested in game.** To remove it, delete the `cwp_un24` files, the `un24_elections` line in `common/script_values/cwp_intl_org_values.txt` and the rows in `outcome-targets.tsv`; grep `un24` first, because the organizations window may read its variables. Runs from its own monthly hook (`common/on_actions/cwp_un24_on_actions.txt`). State layout: head of `common/scripted_effects/cwp_un24_effects.txt`.

## Observers

`cwp_un24_observer_decision`: any independent state that is not a member sits as an observer at once, without a vote: +2 prestige. It ends on admission or with the loss of independence (monthly check). Players among members and observers get a toast. An AI whose application was rejected is far more likely to use it. List for the page: global list `cwp_un24_observers_list`.

## Elections in a divided nation

A second Assembly question on the organization template (PROP `un24_elections`, `je_cwp_un24_elections`), parallel to `cwp_unq` because `cwp_unq_adopt` treats every unknown kind as a cease-fire. While it is open it sets `cwp_unq_agenda`, so the two never meet.

- **Which nation:** picked monthly by condition. Two independent halves of an open divided-nation entry (`cwp_tmpl_dn_opened`, `cwp_tmpl_dn_other`); the two Germanies while their entry is open; or two zones occupied for a year under different occupiers who share a primary culture and whose occupiers are not on cordial terms (Korea). Zones in a bespoke entry (`cwp_tmpl_pair_in_bespoke_je`, the German question) are left out, and so are the governments of China. `_first` is always the more populous half.
- **Vote:** four months, two thirds, no veto. Backers of the more populous half vote yes, those of the smaller no, bloc members follow their leader, others mostly yes. The reason is in `cwp_un24_why`.
- **Adopted:** the government of each half, or the occupier of an AI zone, answers `cwp_un24.2` (a player always answers for their own country). If a half is at war by then, the question ends without elections or penalties. AI: the more populous half accepts about nine times in ten; the smaller one refuses, unless relations with the other half are cordial.
  - Both accept: an election, each side's chance its share of the population. Occupiers leave, the winner annexes the other half, +15 legitimacy for 10 years.
  - One accepts: its occupation ends, and it gets +10 legitimacy and +5% prestige for 10 years. The refuser (or its occupier) gets -10% prestige for three years, and an East German refusal costs 10 on the legitimacy bar.
  - Both refuse: both pay.
- Each nation comes up once in 10 years; two years pass between two questions.

Korea in 1947 is the model: [General Assembly Resolution 112](https://en.wikisource.org/wiki/United_Nations_General_Assembly_Resolution_112) called for elections by secret ballot under a commission and for the withdrawal of the occupying forces; the North kept the commission out and the South voted alone.

**Endings** (`info` rows, JE key `un24_elections`): united, one_side, refused, rejected, war. A united nation this way should stay rare (guess: under 10% of questions).

## Headquarters

The seat is open at the start and again whenever the host is gone or leaves the United Nations. Month 1: AI offers (great powers outside the Soviet-led camp 50%, a superpower about 92%, others 5%); players use `cwp_un24_offer_seat_decision` until month 4. Month 4: at most three offers go to the members (players choose in `cwp_un24.3`). Month 6: each member backs one, by relations, bloc, rank and continent; most votes win. Host: +5 prestige. The United States is the likely, not the fixed, host; New York is named only if it is.

## In the 2024 version and not rebuilt

Resolutions on the later sea conventions (1974 to 1982), environmental warfare, corruption, sustainable development and atomic energy, the partition of Palestine, and the columns with "diplomatic weight", GDP and standard of living. Each would need an effect of its own. Applications are the main session's work.

## Check in a launch

Korea offered from January 1947; both event texts name the right halves; the election's annexation leaves no empty country and no error; the South freed before 1948 does not break `je_cwp_ending_the_occupation`; one host by August 1946; the observer modifier goes on admission.
