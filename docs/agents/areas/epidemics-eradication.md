# Area notes: eradicating a disease with your rival (`cwp_ep_era_`, `cwp_ep_pox_`, `cwp_ep_mal_`)

Built 24 December 2026. **Untested in game.** Stands alone: it needs neither the influenza nor the HIV part of the epidemics area. Files: `cwp_ep_era*` in `common/` and `events/cwp_ep`. The same effects run both campaigns with `D = pox` or `D = mal`; the variable contract is in the header of the effects file. It reads the two camp leaders (`global_var:cwp_cw_west_leader`, `cwp_cw_east_leader`) and changes nothing in the Cold War files. The mod has no world tension value.

## How it runs

1. While both camps have a leader and the two are not at war, each leader with `mass_vaccination` gets **Smallpox Eradication**, but only while some country has the disease. The proposal lapses quietly (`lapsed`) when no country has it any more or after 240 months on offer without a donor; malaria then opens.
2. **Each leader pays or not** (a stance, 2% of revenue). The only bar is a war between the two. There is no relations gate: in 28 observer saves of 1947-91 the relations between the USA and the USSR stood at -20 to -40 in most runs, but at -57 and -77 in build 5a096d598 (1950, 1958), at -80 and then -100 in build 60269e37e (1950, 1955-62) and at -90 in one run in 1991, so a floor of -50 could have shut the campaign out for decades. The real campaign ran in the middle of the Cold War (Soviet proposal 1958, American money 1965). One donor is enough to start slowly.
3. At the first payment every country is checked once. Smallpox is endemic where average SoL is under 12, unless the country has `mass_vaccination` and a health institution of level 2. A country created later has it only if a neighbour does. The capital state of an endemic country carries a mark (`cwp_ep_pox_focus`), so whoever annexes it gets the disease and is asked in turn, unless its own services stop it (smallpox: `mass_vaccination` and health level 2; malaria: level 4). Conquest therefore does not eradicate. A capital that merges into a state the conqueror already holds in the same region may lose the mark.
4. **Each endemic country is asked to admit the teams** (-5% bureaucracy for 5 years) or refuses and is asked again after 5 years. The AI's weights are 90 to 10, 60 to 40 under closed borders. With less than 5% of its bureaucracy unused (`relative_bureaucracy`, a fraction) the first falls by 80: 10 to 10, and it refuses under closed borders. The simulation below ran before this rule, so real campaigns may take longer.
5. Each month an admitted country at peace is cleared with this chance: 1% per donor, +1 with health level 2, +2 when both pay and 10 countries or fewer are left, -1 without a health law. War means 0.
6. **Endings** (one record a run, written by the world pulse): `eradicated` when none is left and the campaign has been paid for 3 years (the teams search for hidden cases: the last case was in 1977, the declaration in 1980); `stalled` after 25 paid years; `broken` when the two leaders fight or nobody pays for 2 years; `lapsed` when it never began.

**Malaria** opens after smallpox has ended or lapsed (not if `broken`). Endemic: SoL under 14 and the capital in Africa, India, South-East Asia or Latin America. Same chances, but resistant mosquitoes take 1 point after 4 years and 1 more after 8; after 8 years a cleared country with a health level under 2 has it back at 0.2% a month. `stalled` after 15 paid years. Countries freed of malaria stay free when it stalls or breaks off, and get the -1% mortality of an eradication.

**Rewards.** A donor must pay on the last day and have paid for 36 months in all (`cwp_ep_pox_paid`, `cwp_ep_mal_paid`); joining at the end earns nothing. Eradication: donors +5% prestige (malaria +10%) for 10 years and 2% of revenue saved for 10 years; +30 relations between the leaders if both pay on that day; every country that had the disease -1% mortality for good. Malaria stalled: donors +5% prestige for 10 years and +10 relations with every country the campaign freed. A stalled smallpox campaign gives nothing. The -1% is the only permanent death cut, kept tiny because the population curve already holds the fall in deaths. At SoL 10 it is 3.4% x 1% = 0.03% of the people a year. Smallpox killed 1.5 to 2 million a year around 1966, about 0.05% of the world. A country rid of malaria has +2% agriculture throughput for 10 years.

A leader who never pays gets nothing, and the rival alone gets the prestige.

**Cost check.** The real campaign cost 23 million dollars a year, far below 2% of a superpower's revenue. 2% is the smallest tier the mod has; the equal saving afterwards pays it back.

## Simulation

Throwaway script, 1,500 runs, the chances and AI weights above. Endemic countries were counted in observer saves (average SoL of the primary cultures, which is close to the country's): 74 for smallpox in 1955 and 47 in 1962 in build 60269e37e, 10 to 16 in three other runs between 1956 and 1991; about 7 in 10 of them have no health institution. Half the simulated worlds are poor (45 to 75 endemic), half richer (9 to 20). The AI looks at a button about 26 times in the first 10 months and 8 times a year later (derived from the measured table in [ai.md](ai.md)); two leaders in five are short of money at any time, which halves the weight.

| Campaign | Eradicated | Stalled | Broken | Lapsed |
|---|---|---|---|---|
| Smallpox | 81% (90% in rich worlds, 71% in poor ones), in 1961 / 1970 / 1978 (10th percentile, median, 90th) | 10%, 1 country left | 8% | 1% |
| Malaria | 7% (13% in rich worlds, 0% in poor ones) | 85%, 22 of 41 countries freed | 7% | 1% |

**AI weights** of the pledge buttons: 2, +1 where relations are -50 or better, +3 when the rival pays, x the money factor. That is 40 to 55% within 10 months for one leader alone.

**Levers:** the two `_clear_chance` values, `MONTHS` in the on_action file, the AI weights of the pledge buttons.

## Launch must check

- Names built from the parameter `D` (`cwp_ep_$D$_is_endemic_here = yes`, `chance = cwp_ep_$D$_clear_chance`, `id = $EVENT$`) resolve.
- No "set but never used" lines for the variables built from `D`.
- How many countries are marked at the start of a campaign (`cwp_ep_pox_left` in the status line): 10 to 75 is right.
- How soon AI leaders pay.
- That annexing an endemic country hands on the mark (`on_state_owner_change` with the state as root).
- The reward lines before and after 36 paid months.
- The status lines, the long pledge tooltip and the hidden outcome of a leader that loses its camp.

**Console:** `event cwp_ep_era.90 TAG` both leaders pay now (36 months credited), `.91` all but one country cleared, `.92` all cleared in a campaign 3 years old, `.93` last month of the running campaigns, `.94` smallpox done and both pay against malaria. Wait a month after each. The endemic countries are marked at the month after `.90`.

## Sources

- 10 to 15 million cases and 1.5 to 2 million deaths a year in more than 50 countries in 1966; 23 million dollars a year in 1967-79, 98 million from donors and 200 million from endemic countries; last case 1977, declared eradicated 1980: [Center for Global Development](https://www.cgdev.org/page/case-1-eradicating-smallpox).
- The Soviet proposal of 1958, nearly 1.7 of about 2 billion doses from the USSR, the American commitment of 1965: [Manela](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/manela/files/manela-pox-dh.pdf).
- Refugees and civil war as the last reservoirs: [Origins, Ohio State University](https://origins.osu.edu/read/who-and-eradication-smallpox).
- The malaria campaign of 1955-69, resistance, the end of American money in 1963, no answer for tropical Africa: [PLoS Medicine](https://doi.org/10.1371/JOURNAL.PMED.1000412).
