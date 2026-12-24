# Half-way out of NATO (`cwp_nhw_`)

A member may leave the alliance's integrated military command and stay in the alliance (France 1966, Greece 1974). Two buttons in `je_cwp_nato` ([intl-orgs.md](intl-orgs.md)). Built 24 December 2026, **untested in game**.

- **State:** country variable `cwp_nato_outside_command` and one modifier, `cwp_nhw_outside`: influence +5%, prestige +5, army defense -5% (cancels the +5% of `cwp_nato_member_modifier`; change the two together).
- **Leave:** any member but the Western camp's leader, five years a member, at war with no country outside the alliance, and one cause: nuclear weapons, relations with the leader under 20, a Gaullist or ethno-nationalist ruler, or a war with another member, running or lost in the last five years (a surrender plus a truce with a member). Relations -20 with the Western leader, +10 with the Eastern one.
- **Loses:** its turn in the chair (`cwp_nhw_rotate_chair` replaces the template's yearly rotation for NATO), and the AI answers its Article 5 call with half the weight. **Keeps:** membership, vote, Article 5 both ways.
- **Return:** after five years, with relations of 20 or more: influence -5% for 12 months, relations +20, and five years before it can leave again.
- **AI:** leaves at 25 with a Gaullist ruler (+15 with the bomb), +40 after a war with a member, -100 if the Eastern leader is on its border with poor relations. Returns at 25 when the ruler is no Gaullist or that threat exists.
- **Housekeeping:** `cwp_nhw_monthly` counts the five years from the first monthly pulse that sees a member and clears everything when a country leaves the alliance or becomes the Western leader.
- **Target:** `sys_nato_half_way`, 45 to 65% of runs with a member outside by 1991, recorded once per run (`cwp_end_nato_half_way__left_command`).

The ruler ideology "national populist" exists only as a text, so the ethno-nationalist stands in for it. If a populist leader ideology is added, put it in the leave button's ruler line.

**Test:** with NATO founded, `event cwp_nhw.90 FRA`, then press the button in the NATO entry; `event cwp_nhw.91 FRA` opens the way back.

**Check in game:** the army defense line of a member outside reads 0 from the alliance in total; the name of each button is not cut off; next January the chair skips the country.
