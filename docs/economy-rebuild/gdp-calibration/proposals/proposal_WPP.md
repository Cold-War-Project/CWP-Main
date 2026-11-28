# Proposal: 1946 building additions for WPP (Netherlands New Guinea)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_WPP.md` and `building_values_cwp2.md`.

WPP is the mod's "West Papua". It holds one state, `STATE_WESTERN_NEW_GUINEA` (state region 548 in `map_data/state_regions/12_indonesia.txt`, all its provinces in `common/history/states/00_states.txt`), and is a Dutch puppet (`c:NET` in `common/history/diplomacy/00_subject_relationships.txt`). The Moluccas, Sulawesi and the rest of the Indies are other states and other tags. So WPP is **the Residency of New Guinea of the Netherlands Indies** (from 1949 the separate colony of Netherlands New Guinea): the Vogelkop with Sorong and Manokwari, the Geelvink Bay with Biak, Hollandia, Fakfak and the south coast to Merauke. It is not a larger part of the Indies.

Method in one paragraph: the 1946 economy of western New Guinea was very small. Outside the subsistence economy of the Papuan population there were the Dutch administration returning to Hollandia, Manokwari, Merauke and Fakfak after the Japanese occupation; the run-down Allied bases at Hollandia and Biak; the oil concession of the NNGPM (Nederlandsch Nieuw-Guinee Petroleum Maatschappij, a Shell, Standard-Vacuum and Caltex consortium, at work since 1935 from Babo [W1]), whose fields near Sorong were being restored and produced only about 20,000 t in 1948 [W2]; and a coastal trade, largely by Chinese traders, in copra, nutmeg and mace (Fakfak), damar, massoi bark and crocodile skins [W3, GK]. The Indonesian revolution of 1945-49 was fought in Java and Sumatra; New Guinea stayed under Dutch control throughout, and in the Linggadjati settlement of November 1946 the Dutch parliament reserved it from the Indonesian federation [W1]. The disruption in 1946 was the war's, not the revolution's: oil installations and towns damaged in the 1942-44 fighting, shipping scarce. The proposal adds what that economy can carry and **stops far short of the gap, on purpose** (see the summary).

## 1. Summary

- Gap to close: **1,355,550** game money a year (data pack).
- Proposed net gain: **327,228** (24.1% of the gap).
- Levels added: 6; jobs added: 60,000 (3.4% of the spare workforce).
- Gain by building type:

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 2 | 166,276 | 50.8% |
| `building_fishing_wharf` | 2 | 72,676 | 22.2% |
| `building_logging_camp` | 1 | 46,738 | 14.3% |
| `building_oil_rig` | 1 | 41,538 | 12.7% |

- Largest sectors: the trade of the coastal towns (Hollandia, Sorong-Doom, Biak, Manokwari, Fakfak, Merauke), coastal fishing, forest products, the NNGPM oil restart near Sorong.
- **Why it stops at 24%: the gap is a population artefact, not missing industry.** The mod gives WPP 5.40 M pops (4.86 M `melanesian`, 0.54 M `moluccan`, `common/history/pops/12_indonesia.txt`), about the population of the two Indonesian provinces of Papua and West Papua today (about 5.4 M in the 2020 census [GK]). The territory had a few hundred thousand people counted by the Dutch administration in the 1950s (321,000 in 1955, with the interior largely uncounted [W1]) and well under a million in all [GK]. The GDP target (5.40 M x 1,127 a head) therefore asks for an economy several times larger than the real one, and the mod's existing 1946 buildings (3.67 M game money, with 22 levels of government administration, paper and textile mills, small-arms works, a shipyard, a coal power plant and a railway that New Guinea did not have) already exceed it. Adding real sectors cannot close such a gap; inventing them would break rule 1 of the brief. **Recommendation to the team**: correct WPP's 1946 population instead (a historical figure would remove the gap by itself), and treat the unhistorical existing buildings as a separate review.
- Not represented: **copra, nutmeg and mace** (no coconut or spice building; `arable_resources` has rice, livestock, coffee, sugar, banana, logging), **crocodile skins, damar and massoi** (no building; their trade is reflected only in the town `service_sectors`); **copper** (the Ertsberg was found in 1936 but mined only from the 1970s [GK]; the state's copper cap 10 stays empty); **iron** (cap 18, no 1946 mining); the Hollandia and Biak bases as such.

## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_WESTERN_NEW_GUINEA | `building_service_sectors` | 2 (merge: 1 -> 3) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Coastal towns and their trade: Hollandia (Allied headquarters 1944, then the Dutch residency seat), Sorong-Doom (oil port), Biak (airfield), Manokwari, Fakfak (nutmeg), Merauke; Chinese traders collecting copra, nutmeg, mace, damar, massoi and crocodile skins for export via the Moluccas; KPM coastal shipping | medium (activity) / low (size) | W1, W3, GK |
| STATE_WESTERN_NEW_GUINEA | `building_fishing_wharf` | 2 (merge: 2 -> 4) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 72,676 | Coastal and reef fishing of the Geelvink Bay, Biak and the Raja Ampat islands, sold in the towns and bases | low | GK |
| STATE_WESTERN_NEW_GUINEA | `building_logging_camp` | 1 (merge: 1 -> 2) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 46,738 | Forest products: damar resin, massoi bark, timber for post-war reconstruction of the towns and the oil camps | low | W3, GK |
| STATE_WESTERN_NEW_GUINEA | `building_oil_rig` | 1 | pm_rotary_drilling pm_tanker_trucks | financial district | 41,538 | NNGPM concession (Shell, Standard-Vacuum, Caltex), at work since 1935 from Babo; the fields near Sorong (Klamono, Wasian, Mogoi) restored after the Japanese occupation; output about 20,000 t in 1948, rising to 554,000 t in 1954 | high (activity) / low (1946 size) | W1, W2, W4 |
| **total** | | **6** | | | **327,228** | | | |

## 4. Checks

### Workforce (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_WESTERN_NEW_GUINEA | 1,790,000 | 1,253,000 | 60,000 | 3.4% | yes |

Jobs: services 20,000, fishing 20,000, logging 10,000, oil 10,000.

### Arable land and arable resources

WPP is the only owner in the state (one `region_state` in `common/history/buildings/12_indonesia.txt`).

| state | arable_land | levels already there (all owners) | levels added | total | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_WESTERN_NEW_GUINEA | 122 | 11 (rice 5, banana 2, livestock 2, logging 1, coffee 1) | 1 (logging) | 12 | yes (logging listed) | yes |

### Capped resources and oil

| state | building | cap | levels already there (all owners) | added | total | ok |
|---|---|---|---|---|---|---|
| STATE_WESTERN_NEW_GUINEA | `building_fishing_wharf` | 9 (`capped_resources`) | 2 | 2 | 4 | yes |
| STATE_WESTERN_NEW_GUINEA | `building_oil_rig` | 3 discovered (`resource`, plus 3 undiscovered) | 0 | 1 | 1 | yes |
| STATE_WESTERN_NEW_GUINEA | `building_copper_mine` | 10 | 0 | 0 | 0 | yes |
| STATE_WESTERN_NEW_GUINEA | `building_iron_mine` | 18 | 0 | 0 | 0 | yes |

## 5. Unverified facts and assumptions

- **Oil in 1946.** No 1946 production figure was found. The 1948 figure (about 20,000 t) and the 1954 peak (554,000 t) come from a search summary of a Utrecht student thesis on NNGPM oil workers in Sorong [W2]; the thesis itself could not be opened (HTTP 403). The field names Klamono, Wasian and Mogoi are from the same summary and from [W4]. One source says a major field near Sorong came into production in 1949, another that Klamono produced by 1939: the pre-war and early post-war dates conflict. One `building_oil_rig` level for 1946 is therefore a restart in progress; the team may prefer to leave it for the oil to come by play.
- **NNGPM owners.** The Shell, Standard-Vacuum and Caltex partnership is general knowledge (GK); [W4] calls NNGPM a Shell subsidiary.
- **Population.** The 1955 figure of 321,000 is the Wikipedia infobox [W1] and covers the administered population only; "well under a million in all" and the 2020 census total are general knowledge (GK), not checked. The Maddison figure behind the target (1,127 a head) looks like an Indonesia-wide value applied to New Guinea; not checked in `gdp-calibration/`.
- **Exports of the 1950s** (copra, nutmeg and mace among the main products) are from a search summary of a UN Article 73(e) report on the territory [W3], which could not be opened (HTTP 403); crocodile skins, damar, massoi and the Chinese role in the coastal trade are general knowledge (GK).
- **Hollandia and Biak**: their role as Allied bases in 1944-45 and the return of the Dutch administration (NICA) are general knowledge, not checked against a source in this session. The residency's capital in 1946 is assumed to be Hollandia.
- **Fishing and logging sizes** have no source; each is the smallest step that represents an activity that certainly existed.
- **Existing 1946 entries that look unhistorical** (not changed here): `building_government_administration` 22, `building_paper_manufactories` 2, `building_textile_manufactories` 2, `building_small_arms_manufactories` 2, `building_shipyard` 1, `building_combustion_plant` 1, `building_railway` 1, `building_banks` 1. They carry most of the current model GDP. Removing them would widen the gap; with a historical population they would be far above the target.
- The `moluccan` share (0.54 M) in the pops may stand for the Moluccan and Kei officials, teachers and traders in the towns, but at that size it is not historical either.

## Review notes (2026-11-28)

An independent review found this proposal sound. Changes made after it, by the main session:

- Population date: the UN report A/4088/Add.12 gives 321,000 as the **1950** administered population and about 700,000 as the 1954 total including unadministered areas (not 321,000 for 1955). The case for fixing the mod's 5.40 M stands; 0.7 M is the figure to fix it to. After such a fix the target falls and the existing unhistorical buildings may exceed it: recompute then.

## Sources

- [W1] Wikipedia, "Dutch New Guinea" (NNGPM at Babo from 23 April 1935; 1955 population 321,000; Linggadjati and the Dutch reservation of New Guinea; departments): https://en.wikipedia.org/wiki/Dutch_New_Guinea
- [W2] Student thesis, Utrecht University, "Nederlands Nieuw-Guinea en de behandeling van oliearbeiders in Sorong" (NNGPM output about 20 kt in 1948, peak 554 kt in 1954; Mogoi and Wasian the main fields; seen in a search summary only): https://studenttheses.uu.nl/bitstream/handle/20.500.12932/22534/OS-III%20Scriptie%20definitief.pdf?sequence=2&isAllowed=y
- [W3] United Nations, A/3112/Add.2, summary of information transmitted on Netherlands New Guinea (copra, nutmeg and mace among the main products; seen in a search summary only): https://digitallibrary.un.org/record/1471200/files/A_3112_Add-2-EN.pdf
- [W4] P. J. Haas, "The oil fields of Klamono" (NNGPM, a Shell subsidiary, found oil at Klamono before the war; pipeline to Sorong in the 1950s): https://www.peterjanhaas.com/places/2024/12/22/the-oil-fields-of-klamono ; Wikipedia, "Sorong" (NNGPM oil, the 58 km Klamono-Sorong pipeline): https://en.wikipedia.org/wiki/Sorong
- GK: general historical knowledge, not checked against a source in this session.
