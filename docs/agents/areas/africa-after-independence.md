# Area notes: Africa after independence (`cwp_afr_`)

What a new state does after independence: its borders, its regions, its neighbors, its party and its export. Built 24 December 2026, **untested in game**. Older Africa content (minority rule, proxy wars) is in [usa-africa.md](usa-africa.md). No tag, culture or date opens anything: every opener reads `cwp_former_colony`, laws, cultures, claims, legitimacy, prices or wars, so India or Indonesia can meet it too. Region checks only weight the AI and choose text.

Each piece has its own files (`cwp_afr_<piece>_*`, own on_action file, own text file) and can be removed by deleting them.

| Piece | Opens when | What it feeds |
|---|---|---|
| `border` | former colony, neighbor's non-capital state where one of our primary cultures has its homeland and 30% or more of the people; asked once, 40% a year | the claim opens Disputed Territory (`dt`). A war between two former colonies draws a mediator after a year |
| `region` | former colony that passes `cwp_frag_gate`, after a shock (`cwp_afr_region_shock`: recent coup, refused revenue share, or legitimacy below 40 with turmoil); 35% a year, once in 15 years | the war uses the shared Secessionist Region entry (`sr`), proxy wars (`cwp_proxy_in_civil_war`) and Diplomatic Recognition |
| `tyrant` | adjacent former colony without a vote, legitimacy below 40, relations below -20, and turmoil, a recent coup or a claim on us | own play `dp_cwp_afr_depose`; the engine's `regime_change` needs a holder of higher rank |
| `party` | founding question once (35% a year); the entry `je_cwp_afr_one_party` for any non-communist single-party state of a former colony or with its capital in Sub-Saharan Africa | coups (`cwp_coup_recent`) end it; a national conference helps laws pass (law panel), never passes one |
| `oau` | `cwp_oau_founded` and `cwp_io_member_oau` from the organizations branch; silent without them | border rule, seat of a coup government, African force |
| `resource` | former colony with a copper mine or oil well of level 5, price 25% above or below base; producing region outside the capital's homeland | a refused share sets `cwp_afr_revenue_refused`, a shock for `region` |

## Why a script makes the breakaway state

The engine lets only minority cultures secede. Nigeria, Congo and the French federations have several **primary** cultures, so observer runs never saw a secession in Africa. `cwp_afr_region_departs` uses the fragmentation system's `cwp_frag_make_successor` for one people; the war is an ordinary war (`dp_cwp_afr_secession_war`), and nothing decides who wins. `cwp_afr_region_watch` (monthly while a breakaway state exists) reads the result.

A region that has its own story sets `cwp_afr_region_skip` on the country to keep this one out. The story never opens on a country's first yearly pulse after independence, so that switch has time to be set. The border and tyrant stories leave a country alone while `cwp_emp_federation_pending` is set (a federation deciding whether to split; end of empire branch).

## Levers

- Odds of a proclamation: `cwp_afr_region_values.txt` (new states 35%, decree 50%, last offer 45%; protected people -20, abandoned +20, refused revenue +10). The tooltips read the same values.
- How often: the `random` chances in the `_effects` files and the cooldowns beside them.
- Endings and targets: `afr_region` and `afr_one_party` in [outcome-targets.tsv](outcome-targets.tsv); `afr_founding`, `afr_mediation` and `afr_ouster` are counters.

## Launch checks

1. `event cwp_afr_region.91 SOK` (after independence): the region leaves, war begins within a week, both sides have soldiers, Secessionist Region says that a secession war is under way, and the entry closes after the war (not before 12 months).
2. The breakaway state's name and flag; no error for `create_dynamic_country`.
3. `end_play` ends a running war (`cwp_afr_border.3` a): the war disappears and a truce remains.
4. `dp_cwp_afr_depose`: `possible = always no` on the war goal does not stop a play made by script; the ruler leaves when the goal is enforced.
5. One-party entry: three buttons on one line each, goals change with the course chosen, one founder change ends nothing by itself.
6. A region that the story picks has at least 500,000 people in one state, so a proclamation always makes a country; if one does not appear, `cwp_afr_region_departs` failed to find it through `cwp_frag_successor`.
7. A mediated ceasefire with a breakaway state leads to `cwp_afr_region.7` within a month.

## When the organizations branch lands

`cwp_afr_oau.2` (the seat of a coup government) needs `cwp_oau_is_african_union = no` in its trigger, because the African Union suspends such governments itself. The trigger exists only on that branch.
