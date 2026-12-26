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
