# Truth and Justice (`cwp_tj_`)

`je_cwp_tj_justice`: civilians govern after at least three years of military rule, and the officers who ran the country still command its troops. Worldwide, tag-free. Written December 2026; **untested in game**.

**Shape.** Pick a road, each with its own checklist (vanilla `05_danubian_federation.txt`). No bar. **Twist:** the approval of the Armed Forces is the whole danger, and the ordinary means to raise it (military wages, equipment) are paid from the defense budget. The status line shows it, and the ending `justice` has it as a tick.

**Opening.** `cwp_tj_count_regime` (yearly) counts years under `cwp_latam_military_regime` or `cwp_eur_military_regime` in `cwp_tj_regime_years`; five years without such a regime drop the count. A regime older than the game counts from 1946. From three years on, the monthly chain opens the entry when `cwp_tj_can_open` holds: universal or census suffrage, no single party, the Armed Forces out of government and not ruling, no executive monarchy, no minority rule, no civil war, not communist. AI cap 4, cooldown 10 years (`cwp_tj_cd`), none after `overthrown`.

| Road (event `.1`) | Later | Ends |
|---|---|---|
| Trials: Armed Forces -4 while they run (-3 with a precedent); needs an independent or an interfered-with judiciary | `.2` revolt, months 18 to 40, approval -5 or lower. At -10 with a plotter it becomes a real plot in the coup system | `justice` (60 months and approval above -5, or 84 months), `halted` |
| Commission of inquiry | `.3` report in month 18; Open the Archives | `truth` (36 months, 24 with the archives) |
| Amnesty | `.4` petition in month 48, `.6` referendum 60 days later, drawn by clout; repeal moves to the trials | `impunity` (120 months) |
| Military courts (also the default after 6 months without a decision) | neglect from month 24: `cwp_tj_unanswered`, radicals once a year; Appoint a Commission after 12 months | `impunity` (72 months) |

`overthrown` beats every other ending. `void` (hidden): lost independence or a communist government. After `impunity` or `halted`, `cwp_tj.5` can reopen the case once, 15 years later or more, at legitimacy 60 with Armed Forces clout under 5%.

**Precedent.** `justice` and `truth` set `cwp_tj_precedent` for 10 years. Countries with a capital in the same region (Latin America, Southeast Asia, Europe, Africa, Middle East, East Asia, India) are likelier to choose trials or a commission, and the trials anger their officers less.

**Hooks.** `cwp_tj_open` is the only opener; another module may call it. Coups are heard through `cwp_coup_on_succeeded`. `cwp_tj_months` is the clock of the current road and restarts with each road and when the trials are limited.

**Sources.** Charter of the International Military Tribunal, articles 7 and 8 (Avalon Project); Magna Carta clause 40 (Museum of Australian Democracy). Models for the design, never stated as fact in the text: the Argentine trials, the 1987 mutiny and the law of due obedience; the Uruguayan referendum of 1989, in which about 56% kept the amnesty.

**To tune after observer runs.** Targets: overthrown 6-12, halted 12-20, justice 12-20, truth 25-35, impunity 25-35. If `truth` runs high, lower the AI weight of the commission button (5) first. In `.1` a powerful Armed Forces adds 10 to the amnesty and takes 5 from the trials.

**Not covered.** Officials of fallen communist states (another text, a later piece); minority rule (`cwp_afr.23`).
