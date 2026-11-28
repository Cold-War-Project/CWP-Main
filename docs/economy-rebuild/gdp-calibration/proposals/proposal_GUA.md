# Proposal: 1946 buildings to add for GUA (Guatemala)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_GUA.md` and `building_values_cwp2.md`.

Method in one paragraph: Guatemala in 1946, at the start of the Arévalo presidency, was an export-crop economy. About 70% of the people lived from agriculture (1950 census) [G1]; coffee and bananas made up about 81% of exports by value around 1950 [G1], coffee alone about three-quarters and bananas about an eighth [G2]. Coffee was grown on the fincas of the Pacific piedmont and the Alta Verapaz by German and Guatemalan owners with seasonal highland labour; bananas were grown by the United Fruit Company at Bananera (Izabal) and Tiquisate (Escuintla) [G3, G4]; the International Railways of Central America (IRCA) and Puerto Barrios carried the trade [G3]. Manufacturing was small: the Cantel textile mill near Quetzaltenango, Cementos Novella (Cementos Progreso), the Cervecería Centro Americana, sugar and flour mills [G5]. The mod's 1946 history already has most of these (37 building types, including 3 banana and 7 coffee levels and 2 railway levels), so the gap is a matter of size: coffee is far too small, and the commerce of Guatemala City and the coffee towns is almost absent (1 `service_sectors` level). The proposal raises coffee to its weight in the economy, adds commerce, a second bank level (the Banco de Guatemala opened on 30 June 1946 [G6]), the Novella cement works and more food processing.

## 1. Summary

- Gap to close: **2,038,915** game money a year.
- Net gain proposed: **1,906,572** (93.5% of the gap; window 90-110%).
- Levels added: 23; jobs added: 211,000 (54% of the spare workforce of 390,000).
- Gain by building type (largest first):

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_coffee_plantation` | 10 | 935,380 | 49.1% |
| `building_service_sectors` | 9 | 748,242 | 39.2% |
| `building_banks` | 1 | 103,938 | 5.5% |
| `building_food_industry` | 2 | 60,258 | 3.2% |
| `building_cement_plants` | 1 | 58,754 | 3.1% |

Largest sectors: coffee (about half of the gain, as it was about three-quarters of exports), commerce and transport (`service_sectors`, about 39%: Guatemala City, Quetzaltenango, the coffee towns and the ports), banking, then the small processing industry.

Not added, and why:
- **Bananas.** The 3 existing levels already carry 30,000 jobs; United Fruit had about 15,000 workers in Guatemala in the 1940s [G7], and exports were still recovering from the war and disease [G8]. More levels would overstate the banana economy.
- **Railway.** IRCA (US-owned, about 800 km in Guatemala, GK) is already represented by the 2 existing `building_railway` levels; those are state-owned in the history, which is not historical (see section 5), but adding a privately owned railway beside them would split the entry.
- **Chicle and mahogany** of the Petén: no chicle building; the 4 existing logging levels already cover timber.
- **Sugar, cotton, tobacco, cattle**: present already (3, 2, 5 and 4 levels); no evidence found that they were larger.
- Arable room limits further plantation levels: 17 levels free before this proposal (section 4).

## 2. Additions

"Merge" means the state already has this building for this owner in history: raise its `levels=` instead of adding a second `create_building`.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_GUATEMALA | `building_coffee_plantation` | 10 (merge: 7 -> 17) | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 935,380 | Coffee fincas of the Pacific piedmont (Costa Cuca, San Marcos, Quetzaltenango, Suchitepéquez, Escuintla), Alta Verapaz and the central highlands: about three-quarters of exports, the main source of foreign exchange, worked by colonos and seasonal highland labour | high (activity) / medium (size) | G1, G2, G3 |
| STATE_GUATEMALA | `building_service_sectors` | 9 (merge: 1 -> 10) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 748,242 | Commerce and transport of Guatemala City (the only large city), Quetzaltenango, Cobán, Mazatenango, Retalhuleu, Puerto Barrios and San José: coffee export houses, import trade, wholesale and retail, road haulage | medium | G1, GK |
| STATE_GUATEMALA | `building_banks` | 1 (merge: 1 -> 2) | pm_traditional_financial_services | financial district | 103,938 | Banking reform of 1945-46: Banco de Guatemala (central bank, opening on 1 July 1946, when the old Banco Central de Guatemala closed on 30 June), Crédito Hipotecario Nacional, private commercial banks financing the coffee crop | medium | G6, GK |
| STATE_GUATEMALA | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Cementos Novella y Compañía (today Cementos Progreso), founded 1899 at La Pedrera, Guatemala City, the country's cement works | high | G5 |
| STATE_GUATEMALA | `building_food_industry` | 2 (merge: 3 -> 5) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Sugar mills (ingenios) of Escuintla, flour mills of the western highlands, coffee processing for the home market | medium (activity) / low (size) | GK |
| **total** | | **23** | | | **1,906,572** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_GUATEMALA | 390,000 | 273,000 | 211,000 | 54.1% | yes |

Jobs: coffee 100,000; services 90,000; bank 10,000; cement 1,000; food 10,000.

### Capped and arable resources

STATE_GUATEMALA has two owners in `common/history/buildings/06_central_america.txt`: GUA and GBR (British Honduras). Both are counted.

| resource | arable land (`map_data/state_regions/06_central_america.txt`) | already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|
| arable land | 74 | 57 (GUA: maize 22, coffee 7, tobacco 5, livestock 4, logging 4, banana 3, sugar 3, cotton 2; GBR: maize 2, cotton 2, tobacco 2, coffee 1) | 10 (coffee, in `arable_resources`) | 67 | yes |

No capped building (mine, wharf, oil rig) is proposed.

## 5. Unverified facts and assumptions

- **Export shares**: "coffee and bananas 81 per cent (by value) of all exports" is from a 1950 CIA document seen only as a search abstract [G1]; the 77% coffee / 13% bananas split is from a Cambridge History of Latin America abstract whose years are not stated [G2]. No 1946 coffee export volume was found.
- **Coffee size**: 17 levels after the proposal means 170,000 jobs. The real coffee labour force (resident colonos plus seasonal migrants at harvest) was large, but no 1946 figure was found. The size follows coffee's weight in exports, not a labour count.
- **United Fruit's 15,000 workers** in the 1940s [G7] is from a secondary guide citing UNCTAD; not checked against a primary source.
- **Commerce**: no 1946 national accounts were found; the weight of commerce (here 39% of the gain) is an estimate. Without commerce, the historically supported additions reach about 57% of the gap.
- **Banking**: the Crédito Hipotecario Nacional and private banks are GK. The Banco de Guatemala's start date is from a Prensa Libre article [G6].
- **Food industry**: sugar mills, flour mills and their locations are GK. The existing GUA food-industry entry uses `pm_refrigerated_processing`; the merged levels follow the existing entry's methods, so the real gain may differ a little from the `building_values_cwp2.md` figure.
- **Cervecería Centro Americana** (founded 1885 or 1886, sources disagree [G5]) and the **Cantel** textile mill (1874 [G5]) are already represented by the existing `beverage_industries` (1) and `textile_manufactories` (3) levels; nothing added.
- **IRCA length** (about 800 km) is GK.
- **Owners**: rule 7 applied. The coffee fincas included many German-owned estates expropriated during the war and run by the state as Fincas Nacionales from 1944 (GK, not checked); the existing coffee entry is `manor house`, kept.
- **Existing 1946 entries that look unhistorical (not changed here):** `iron_mine` 4, `steelworks` 1, `munitions_plants` 1, `small_arms_manufactories` 1, `oil_refineries` 1, `chemical_plants` 1, `glassworks` 1, `shipyard` 1, `naval_administration` 1, and state ownership of the railway (IRCA was US-owned). They already carry part of the model GDP; moving or removing them would change the gap.
- **Mapping**: the mod has one Guatemalan state, so every addition is in STATE_GUATEMALA.

## Sources

- [G1] CIA document of 1950 (search abstract: coffee and bananas 81 per cent by value of all exports) and a USDA Economic Research Service foreign agriculture report (search abstract: 1950 census, about 70 percent of the people in agriculture; agricultural products over 90 percent of exports): https://cia.gov/readingroom/document/cia-rdp78-01617a001700030001-9 , https://ageconsearch.umn.edu/record/316483/files/ERSforeign14.pdf (neither could be opened in full)
- [G2] Cambridge History of Latin America, "Guatemala since 1930" (abstract: coffee about 77%, bananas about 13% of export revenue): https://www.cambridge.org/core/books/cambridge-history-of-latin-america/guatemala-since-1930/C6BEAE3D81431A0DCB557ED39D87A6D3
- [G3] Wikipedia, "Guatemalan Revolution" (three-quarters of the labour force in agriculture; United Fruit the largest landowner and employer, "virtually owned Puerto Barrios"; 550,000 acres in 1952, 15% cultivated): https://en.wikipedia.org/wiki/Guatemalan_Revolution
- [G4] United Fruit Company: Tiquisate plantations on the Pacific coast under a government contract (search abstracts): https://www.unitedfruitcompany.com/timeline/1940-1945 , https://en.wikipedia.org/wiki/United_Fruit_Company
- [G5] Cementos Progreso, founded 1899 as Cementos Novella y Compañía (BNamericas): https://bnamericas.com/en/company-profile/cementos-progreso-sa ; Cervecería Centro Americana, 1886 (Wikipedia): https://en.wikipedia.org/wiki/Cervecer%C3%ADa_Centro_Americana ; Cantel textile plant 1874 (USAC IIES bulletin): https://iies.usac.edu.gt/wp-content/uploads/2022/04/Bolet%C3%ADn-Econom%C3%ADa-al-d%C3%ADa-No.-4-abril-2022.pdf
- [G6] Prensa Libre (search abstract: Banco de Guatemala from the 1945-46 monetary and banking reform, opening on 1 July 1946, when the old Banco Central de Guatemala closed on 30 June); Wikipedia, "Bank of Guatemala": https://en.wikipedia.org/wiki/Bank_of_Guatemala
- [G7] "United Fruit Company in Guatemala" (secondary guide citing UNCTAD: about 566,000 acres and 15,000 workers in the 1940s): https://livinginguatemala.com/guides/united-fruit-company-in-guatemala/
- [G8] United Fruit Company timeline 1940-1945 (search abstract: wartime conditions and disease disrupted operations; exports resumed after 1943): https://www.unitedfruitcompany.com/timeline/1940-1945
- GK: general historical knowledge, not checked against a source in this session.
