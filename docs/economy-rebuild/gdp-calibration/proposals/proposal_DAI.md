# Proposal: 1946 building additions for DAI (Democratic Republic of Vietnam, Tonkin)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_DAI.md` and `building_values_cwp2.md`.

Method in one paragraph: in the mod's 1946, `DAI` holds one state, `STATE_TONKIN` (9.85 M pops), and only claims the rest: `STATE_ANNAM` and `STATE_MEKONG` (Cochinchina) belong to `VNM`. So the rice exports of Saigon-Cholon and the rubber estates of Cochinchina and southern Annam are not DAI's and are left out. Tonkin in 1946 was a rice-deficit delta just out of the famine of 1944-45, governed from Hanoi by the Viet Minh until the war with France began in Hanoi on 19 December 1946 (French troops had taken Haiphong in November). Its modern sector was small and French-owned: the Hongay and Campha coal basin of the Société française des charbonnages du Tonkin (SFCT), Indochina's main export mineral before the war (about 2.3-2.6 M tonnes a year in 1937-39 [D1, D2]); the cotton mills of the Société cotonnière du Tonkin at Nam Định (the largest textile plant in Indochina), Haiphong and Hanoi [D3]; the Haiphong Portland cement works (Société des ciments Portland artificiels de l'Indochine, founded 1899) [D4]; breweries, distilleries and rice mills; the Yunnan railway and the Hanoi-Haiphong trade. The proposal adds these at a war-year scale and gives the Hanoi-Haiphong-Nam Định commerce a moderate size, and **stops at about 71% of the gap on purpose** (see section 1).

## 1. Summary

- Gap to close: **1,940,993** game money a year.
- Net gain proposed: **1,370,722** (70.6% of the gap; below the 90-110% window on purpose).
- Levels added: 24; jobs added: 167,000.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 11 | 914,518 | 66.7% |
| `building_coal_mine` | 6 | 124,686 | 9.1% |
| `building_banks` | 1 | 103,938 | 7.6% |
| `building_combustion_plant` | 1 | 62,369 | 4.6% |
| `building_food_industry` | 2 | 60,258 | 4.4% |
| `building_cement_plants` | 1 | 58,754 | 4.3% |
| `building_copper_mine` (tin, zinc) | 1 | 28,061 | 2.0% |
| `building_beverage_industries` | 1 | 18,138 | 1.3% |
| **total** | **24** | **1,370,722** | |

Largest sectors: commerce and transport of Hanoi, Haiphong and Nam Định (`service_sectors`, two-thirds of the gain), Hongay coal, the Banque de l'Indochine, rice milling, Haiphong cement.

**Why it stops short.** The target applies Maddison's all-Vietnam figure (924 a head) to Tonkin alone. In 1946 the north was the poorer part of Vietnam: the export economy (Cochinchinese rice and rubber, Saigon's trade) was in the south and belongs to `VNM`; Tonkin was in the aftermath of the 1944-45 famine, its mines and mills were running far below pre-war, and the war started in December. Closing the full gap would need about 7 more service levels (110,000 more commerce jobs in a war-torn delta) with no historical sector behind them. The team can add them if it wants DAI at the target (7 x 83,138 = 581,966, to 100.6%).

Not added:
- **Textiles**: DAI already has 4 levels of `building_textile_manufactories` (40,000 jobs), enough for Nam Định, Haiphong and Hanoi (Nam Định employed "over 18,000" at an undated point of the colonial period [D3]).
- **Rice exports and rubber**: in VNM's states (above).
- **Apatite (Lào Cai) and the zinc smelter at Quảng Yên**: no fitting building or cap; left out.
- **Railway**: DAI has 1 level; the Yunnan line was cut and fought over in 1946; nothing added.

## 2. Additions

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_TONKIN | `building_service_sectors` | 11 (merge: 1 -> 12) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 914,518 | Commerce and transport of Hanoi, Haiphong (Tonkin's port) and Nam Định: Chinese and Vietnamese wholesale and retail, river and coastal shipping, the rice and coal trade of the delta | medium (activity) / low (size) | D0 |
| STATE_TONKIN | `building_coal_mine` | 6 | pm_manual_resource_extraction_coal pm_standard_process pm_manual_transportation_mines | financial district | 124,686 | Quảng Yên coal basin: SFCT at Hongay and Campha (about 30,000 workers around 1930; Indochina output 2,308,000 t in 1937, 2,588,000 t in 1939), smaller Đông Triều and Mạo Khê mines; 1946 output far below pre-war, sized at 18,000 jobs | high (activity) / low (size) | D1, D2, D5 |
| STATE_TONKIN | `building_banks` | 1 | pm_traditional_financial_services | financial district | 103,938 | Banque de l'Indochine (note-issuing bank) branches in Hanoi, Haiphong and Nam Định; Chinese remittance and credit houses | medium | D6, D0 |
| STATE_TONKIN | `building_combustion_plant` | 1 | pm_coal_fired_plant | country | 62,369 | Coal-fired power stations of Hanoi and Haiphong burning Hongay coal; state-owned as the mod's other power plants | low | D0 |
| STATE_TONKIN | `building_food_industry` | 2 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Rice mills of Haiphong, Hanoi and Nam Định; delta food processing | medium | D0 |
| STATE_TONKIN | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Haiphong Portland cement works, Société des ciments Portland artificiels de l'Indochine (founded 10 July 1899) | high (activity) / medium (1946 working) | D4 |
| STATE_TONKIN | `building_copper_mine` | 1 (merge: 1 -> 2) | pm_manual_resource_extraction_copper pm_standard_process pm_manual_transportation_mines | financial district | 28,061 | Non-ferrous mines of the upland (converted to the non-ferrous mine group): Tĩnh Túc and Pia Ouac tin (Cao Bằng), Chợ Điền zinc (Bắc Kạn); little worked in 1946 | medium (activity) / low (size) | D7 |
| STATE_TONKIN | `building_beverage_industries` | 1 | pm_traditional_distillation_liquor pm_no_automation | financial district | 18,138 | Rice-spirit distilleries of the alcohol monopoly (Hanoi, Nam Định) and the Hommel brewery, Hanoi (beer folded in: the building only has liquor PMs) | medium | D0 |
| **total** | | **24** | | | **1,370,722** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_TONKIN | 4,150,000 | 2,905,000 | 167,000 | 4.0% | yes |

Jobs: service 11 x 10,000; coal 6 x 3,000; bank 10,000; combustion 5,000; food 2 x 5,000; cement 1,000; copper 3,000; beverage 10,000 = 167,000.

### Capped resources (`capped_resources`, STATE_TONKIN; DAI is the only owner)

| state | building | cap | already there | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_TONKIN | `building_coal_mine` | 38 | 0 | 6 | 6 | yes |
| STATE_TONKIN | `building_copper_mine` | 18 | 1 | 1 | 2 | yes |

No farm, plantation, ranch or logging levels are added (arable land unaffected). The state carries the trait `state_trait_quang_yen_coalfield`, which matches the coal row.

## 5. Unverified facts and assumptions

**Could not verify:**
- **No 1946 output figure** was found for Tonkin coal, cement, textiles or tin. The pre-war coal figures are from the US Bureau of Mines (1939: 2,588 thousand tonnes) [D2] and a French source (1937: 2,308,000 t) [D1]; the SFCT workforce of "over 30,000" is from an article of 1930 (corrected 1933) [D5]. The 6 coal levels (18,000 jobs) assume 1946 working at well under half of pre-war; not checked.
- Whether the Hongay mines were in French or Viet Minh hands through 1946 was not checked (GK: French forces returned to Haiphong and Hongay in March 1946 under the Ho-Sainteny accords). In the mod the whole state is DAI's, so the levels are DAI's either way.
- The Nam Định workforce ("over 18,000") is undated [D3]; the mill's 1946 state (damaged and partly idle; the French retook Nam Định in 1947, GK) was not checked. No textile levels are added.
- The power stations, breweries, distilleries, rice mills and Banque de l'Indochine branches are GK (D0). The power plant is the least certain row (low).
- Pia Ouac (tin) and Chợ Điền (zinc) appear in search results on French colonial mining [D7]; Tĩnh Túc is GK. D6 and D7 were seen only as search-result titles; their contents were not read. The mines' 1946 working is unknown.
- Dates of the war: Haiphong (November 1946) and Hanoi (19 December 1946) are GK.

**Building-type substitutions:**
- Tin and zinc -> `building_copper_mine` (the only non-ferrous cap in the state; the chain converts it to the non-ferrous mine group).
- Beer -> `building_beverage_industries` with the liquor PM.

**Owner:** the power plant is `country`, following the mod's existing power plants; the colonial power companies were private concessions (GK), so `financial district` would also be defensible.

**Existing 1946 entries (not changed):** coffee plantation 1 (Tonkin had small French coffee estates, GK), 5 logging levels, 8 barracks. They already carry part of the model GDP.

## Review notes (2026-11-28)

An independent review found this proposal sound. Changes made after it, by the main session:

- No changes: stopping at 71% is well reasoned (the all-Vietnam target applied to Tonkin alone); the 1946 dates are correct.

## Sources

- [D1] L. Guillaumat, Mines de l'Indochine (Entreprises coloniales archive; 1937 coal output 2,308,000 t): https://www.entreprises-coloniales.fr/inde-indochine/Guillaumat-Mines_Indochine.pdf
- [D2] US Bureau of Mines, Minerals Yearbook, world coal production table 1938-44 (Indochina 1939: 2,588 thousand metric tons): https://search.library.wisc.edu/digital/ADCTPMSF6KGZOY85/text/AJZAR4TX62RO5284
- [D3] Wikipedia, "Nam Định Textile Museum" (mill founded 1898); Saigoneer, "Historic Nam Dinh Textile Factory, once Indochina's oldest" (over 18,000 employees under the French): https://en.wikipedia.org/wiki/Nam_%C4%90%E1%BB%8Bnh_Textile_Museum and https://saigoneer.com/vietnam-heritage/7763-historic-nam-dinh-textile-factory ; Société cotonnière du Tonkin (sites Haiphong, Nam Định, Hanoi): https://www.entreprises-coloniales.fr/inde-indochine/Cotonniere_du_Tonkin.pdf
- [D4] Entreprises coloniales, Société des ciments Portland artificiels de l'Indochine, Haiphong (société anonyme, 10 July 1899): https://www.entreprises-coloniales.fr/inde-indochine/Cimindo.pdf
- [D5] "Hongay coal mines", article of 1930 corrected 1933 (over 30,000 Tonkinese workers, over 300 Europeans): https://www.entreprises-coloniales.fr/inde-indochine/Hongay_coal_mines.pdf
- [D6] Banque de l'Indochine, Nam Định branch (Entreprises coloniales): https://www.entreprises-coloniales.fr/inde-indochine/Bq_Indoch.-Namdinh.pdf
- [D7] Pia Ouac tin and Chợ Điền zinc (Entreprises coloniales: "Étain en Indochine 1929"; "Minemet Indochine"): https://www.entreprises-coloniales.fr/inde-indochine/Etain_en_Indochine_1929.pdf and https://www.entreprises-coloniales.fr/inde-indochine/Minemet-Indochine.pdf
- [D0] general historical knowledge, not checked against a source in this session.
