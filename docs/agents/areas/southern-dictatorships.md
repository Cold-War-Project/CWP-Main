# Area notes: the southern dictatorships before their transitions

Companion to [western-europe.md](western-europe.md), which covers the transition to democracy itself.

## Why Portugal's transition opened in December 1946 (fixed 24 Dec 2026)

Found in the 1950 and 1958 saves of observer run 5a096d598:

- The founder's mark was right. Salazar takes office at the start (`ruler = yes`, Religious Groups, integralist), so `cwp_eur_mark_founders` marked him, and `cwp_eur_has_founder` is set in both saves.
- On 3 December 1946 a generated character became Portugal's ruler: the leader of Business Interests, by then in the government and its strongest group. Salazar held no other post, and he is in neither save.
- `gov_corporate_state` had `new_leader_on_reform_government = yes`, the parliamentary rule: when the AI took Business Interests into the cabinet, that cabinet's strongest leader replaced the dictator. Every founder was then gone, and the transition opened on 17 December. Its reform never came, so it was still open in 1958.
- Franco kept his office in the same run because Spain's three governing groups never changed.

Fix: `gov_corporate_state` now has `new_leader_on_reform_government = no`. A corporatist dictator stays until death, a coup, a revolution or a new type of government. The transition's own conditions are unchanged.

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
