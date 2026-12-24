# Area notes: the southern dictatorships before their transitions

Companion to [western-europe.md](western-europe.md), which covers the transition to democracy itself.

## Why Portugal's transition opened in December 1946 (fixed 24 Dec 2026)

Found in the 1950 and 1958 saves of observer run 5a096d598:

- The founder's mark was right. Salazar takes office at the start (`ruler = yes`, Religious Groups, integralist), so `cwp_eur_mark_founders` marked him, and `cwp_eur_has_founder` is set in both saves.
- On 3 December 1946 a generated character became Portugal's ruler: the leader of Business Interests, by then in the government and its strongest group. Salazar held no other post, and he is in neither save.
- `gov_corporate_state` had `new_leader_on_reform_government = yes`, the parliamentary rule: when the AI took Business Interests into the cabinet, that cabinet's strongest leader replaced the dictator. Every founder was then gone, and the transition opened on 17 December. Its reform never came, so it was still open in 1958.
- Franco kept his office in the same run because Spain's three governing groups never changed.

Fix: `gov_corporate_state` now has `new_leader_on_reform_government = no`. A corporatist dictator stays until death, a coup, a revolution or a new type of government. The transition's own conditions are unchanged.

The type covers more than Iberia: any republic with personal rule, corporatized unions and National Supremacy or an ethnostate is a corporate state too. In both saves that is Laos and Cambodia, so their rulers now also stay when the cabinet changes.

**With universal suffrage** the corporatist law gives `gov_cwp_corporate_state_elected` instead, which keeps `yes`: after free elections a new cabinet brings a new head of government. The switch itself seats the ruler anew, like every change of government type.

Same rule, left alone: `gov_military_dictatorship` and `gov_junta` still have `yes`, so a cabinet change can replace a strongman there.

Check in a run: Portugal keeps Salazar past 1947, and `je_cwp_eur_transition` stays inactive for Portugal until he dies or is overthrown.

## A Dictatorship Alone (`je_cwp_eur_isolation`, "The Years of Isolation" in Spain)

Files `cwp_eur_isolation*`, keys `cwp_eur_iso_`. No bar, no buttons.

- **Opens once** for a corporate state, or personal rule with its marked founder in the country, that is sovereign and not communist, lies in Europe or passes `cwp_ideo_ba_eligible` (minor power, 5 million GDP, a civil service that is not marginal), and has at most one of four doors open.
- **Doors** (`cwp_eur_iso_door_*`, counted by the script value `cwp_eur_iso_doors_open`): UN member; relations of 50 with a camp leader, or NATO member; IMF or OEEC member; neither Protectionism nor Isolationism in law. All open through ordinary play.
- **While open:** export advantage -10%, legitimacy +5.
- **Second door:** `cwp_eur_iso.1`, once. The experts (5 years: Business Interests +3, armed forces -2, +15% success for votes on Free Trade or Mercantilism, and the AI wants Free Trade through `cwp_je_ai_wants_law`), or the old guard (5 years: armed forces +2, Religious Groups +2, authority +5%; the trade door stays shut until the entry ends).
- **Endings:** `opened` (three doors for 12 months in a row: throughput +3% for 10 years, legitimacy +5 for 5), `siege` (12 years with two doors or fewer: authority +10%, throughput -3%, 10 years), `regime_gone`, `void`.
- **What the saves say** (run 5a096d598): Spain had two doors in 1950 (UN, OEEC) and three in 1958 (the Soviet leader's relations were 70). Portugal had two in both (NATO, OEEC): it was refused by the UN and kept Protectionism, so Portugal without the experts ends in `siege`.
- **Check in game:** the entry in Spain on 1 January 1946, the ticks under "at least 3 of", the status line, the event at the second door, and whether the AI under the experts votes on Free Trade.

## Who Comes after Him? (`je_cwp_eur_successor`)

Files `cwp_eur_successor*`, keys `cwp_eur_suc_`. The non-communist mirror of `je_cwp_ebloc_succession`.

- **Opens** anywhere in a sovereign, non-communist dictatorship (`cwp_eur_tr_regime_law`) whose ruler is a marked founder, 65 or older, with legitimacy 25+. The marks already cover every country at the start and at every regime law, so nothing was widened. Left out on purpose: countries with a crown (the Gulf, Ethiopia: they have an heir) and countries with universal suffrage.
- **The event** `cwp_eur_suc.1` offers the heirs that are possible: 1 a regent for the crown (`cwp_crown_has_monarchy_tradition`, landowners or Religious Groups at 15% clout; that group's leader takes office, no monarch), 2 a man of the movement (a governing group led by a fascist or integralist), 3 a general (armed forces 15%), 4 a technocrat (Business Interests or Educated Professionals 15%). The group behind the heir gets +2 approval, the other groups with a candidate -2, until the end. Silence leaves the question open; a button names an heir later, another changes him once (legitimacy -5 for 5 years). Both wait while the event is unanswered (`cwp_eur_suc_pending`).
- **Endings** when the ruler is no longer the old man (`cwp_eur_suc_elder`, a mark on the character): `orderly` (heir named, his group at 15%+ clout: its leader is seated), `heir_fails` (under 15%: the strongest group's leader, legitimacy -5 for 5 years), `no_answer` (the same, -10), `regime_ends_first` (hidden: the regime fell, or a coup or revolution in the past year). A founder who lost office alive (a cabinet change) keeps the elder mark: he is never seated as his own heir, and the entry does not open for him again.
- **Bridge.** `cwp_eur_successor_kind` survives only an orderly ending. After it, `cwp_eur_successor_reformer` (the crown or a technocrat) opens the head-of-state test of the transition (`cwp_eur_tr_head_of_state_open`) and the AI's weight for universal suffrage (`cwp_je_ai_wants_law`). The crown also sets `cwp_crown_tradition_var`, so the constitutional stage aims at a crowned democracy, in Portugal too. The monarchy law is not enacted here: an executive crown without its amendment would stall that stage. `cwp_eur_tr_end_regime` clears the variable. The transition still opens on the founder's end.
- **A general who inherits** is not a takeover: `cwp_eur_suc_seat` sets `cwp_eur_army_led`, so the revolutionary process does not open.
- **Who gets it** (saves): Honduras and South Korea from the start or soon after, Portugal from 1954, Spain from December 1957, the Dominican Republic, El Salvador and Haiti in between.
- **Check in game:** the event fires when the entry opens; the seated ruler is the right group's leader; a second dictator gets the entry again (script adds it: [western-europe.md](western-europe.md), "Entries that come back").
