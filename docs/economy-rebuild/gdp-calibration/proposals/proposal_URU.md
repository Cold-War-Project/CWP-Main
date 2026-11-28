# Proposal: 1946 building additions for URU (Uruguay)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_URU.md` and `building_values_cwp2.md`. Building and method names are those of the pristine mod (`docs/economy-rebuild/tools/out/pristine_mod/`).

Method in one paragraph: Uruguay in 1946 was a highly urban country (GK) with an economy "almost completely dependent on meat and wool exports" for its foreign earnings [U1] and a manufacturing sector that grew fast behind tariffs and multiple exchange rates from the 1930s to the mid-1950s, mainly for the home market [U2]. In the 1940s industry overtook livestock raising as a share of GDP [U3]. The export economy ran from the estancias of the interior to the meat-packing plants (frigoríficos) of the Cerro in Montevideo, where around 1945 the US-owned Swift and Armour plants worked beside the state Frigorífico Nacional [U4], and to the Anglo works at Fray Bentos [U5]; wool went out through the port of Montevideo, and the woollen mills of Campomar y Soulas at Juan Lacaze held 28% of the textile workforce in 1936 [U6]. The Batllista state ran the bank of issue, the electricity and telephone utility UTE, and ANCAP (1931: fuels, alcohol, cement; the La Teja refinery, 1937) [U7]; UTE's Rincón del Bonete hydroelectric plant on the Río Negro came into service in December 1945 [U8]. Montevideo, with a large share of the country's people (GK), carried a large commerce, banking and seaside-tourism sector. URU already has 423,000 building jobs, much of the modern economy (24 levels of trade centre, paper, tools, chemicals, an oil refinery, steel, a port and railways). The proposal adds what the history lacks: ranching, the frigoríficos, wool textiles, the dam, cement, ANCAP's alcohols, wine, banks, hotels, telephones, the press and radio, and Montevideo commerce, and stops at 47% of the gap because the state's spare workforce runs out (see the summary).

The mod has one state, **STATE_URUGUAY** (hubs Montevideo, Punta del Este, Paysandú, Melo, Bagé), owned by URU alone.

## 1. Summary

- Gap to close: **6,336,311** game money a year (data pack).
- Proposed net gain: **2,992,938** (**47.2%** of the gap; stops short of the 90-110% window on purpose, see below).
- Levels added: **46**; jobs added: **365,000** (67.6% of the state's spare workforce).

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 16 | 1,330,208 | 44.4% |
| `building_banks` | 3 | 311,814 | 10.4% |
| `building_hydroelectric_power_plant` | 2 | 270,362 | 9.0% |
| `building_livestock_ranch` | 10 | 249,230 | 8.3% |
| `building_hotels` | 2 | 181,876 | 6.1% |
| `building_food_industry` | 6 | 180,774 | 6.0% |
| `building_textile_manufactories` | 2 | 129,876 | 4.3% |
| `building_vineyard` | 1 | 93,538 | 3.1% |
| `building_media_industry` | 1 | 85,230 | 2.8% |
| `building_telecommunications` | 1 | 83,138 | 2.8% |
| `building_cement_plants` | 1 | 58,754 | 2.0% |
| `building_beverage_industries` | 1 | 18,138 | 0.6% |
| **total** | **46** | **2,992,938** | |

Largest sectors: Montevideo commerce, port trade and transport (`service_sectors`, 44%), banking, the Rincón del Bonete dam, cattle and sheep ranching, tourism, and the frigoríficos.

**Why it stops at 47%.** The binding limit is workforce, not history. URU's single state has 540,000 spare workers; the brief allows 70% of them, 378,000 jobs, and this proposal uses 365,000. The remaining 3.34 M would need about 40 more `service_sectors` levels (400,000 jobs), which the state does not have. With the additions URU's buildings would employ about 788,000 of a workforce of 960,000 (82%), which is already the order of Uruguay's real non-farm employment plus the ranching workforce. What is missing is value per worker: Uruguay's Maddison income (5,903 a head) is that of a high-wage economy, while the 1946 methods of `building_values_cwp2.md` give the same value per job everywhere. Options, if the team wants more: (a) raise the 70% limit for URU (each further 10 points of the spare workforce is 54,000 jobs, about 0.45 M as services); (b) give URU's existing and added buildings their more advanced 1946 methods (URU has `conveyor_belt`, `production_assembly_line`, `mechanical_process_control` and `telephone`, and the pristine history already uses assembly lines on several of its factories), which is a modelling choice outside this proposal; (c) more hydroelectric levels, if the team reads Rincón del Bonete as larger than 2 levels (see section 5).

Not represented: **wool washing and tops** as a separate trade (folded into the textile row); **dairy** (CONAPROLE, 1935, GK: no dairy building; folded into the food row); **the British railways** (URU already has 4 `building_railway` levels; nationalised 1949, not touched); **the port** (4 levels exist); **fishing** (the cap is 6 and one wharf exists; Uruguayan sea fishing was small in 1946, GK, so none added); **ANCAP's La Teja refinery** (2 `building_oil_refineries` levels exist and are kept); **wheat and linseed** of the littoral (no wheat farm in `arable_resources`; the maize farm's net gain is 2,581 a level, so crop farming is left in subsistence); **office work** (`building_skyscraper` needs `early_highrises`, which URU lacks in 1946).

## 2. Additions

"Merge" means URU already has this building in this state: the applier raises the existing entry's levels.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_URUGUAY | `building_livestock_ranch` | 10 (merge: 1 -> 11) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 249,230 | Cattle and sheep estancias on natural pasture across the interior (Paysandú, Salto, Tacuarembó, Durazno, Cerro Largo): beef for the frigoríficos and wool, the two staple exports; a sector of poor performance since the 1920s | high (activity) / medium (size) | U1, U2, GK |
| STATE_URUGUAY | `building_food_industry` | 6 (merge: 1 -> 7) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 180,774 | Frigoríficos: Swift and Armour (US) and the state Frigorífico Nacional at the Cerro of Montevideo, the Frigorífico Artigas, the Anglo works at Fray Bentos; with flour mills, dairies and breweries | high (activity) / medium (size) | U4, U5, GK |
| STATE_URUGUAY | `building_textile_manufactories` | 2 (merge: 1 -> 3) | pm_tailored_garments pm_no_automation | financial district | 129,876 | Wool spinning and weaving: Campomar y Soulas at Juan Lacaze (28% of textile workers in 1936) and the Montevideo mills, growing under import substitution | high (activity) / medium (size) | U6, U2 |
| STATE_URUGUAY | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Compañía Uruguaya de Cemento Portland ("Artigas" brand from 1919) | high (activity) / medium (1946 plant) | U9 |
| STATE_URUGUAY | `building_beverage_industries` | 1 | pm_traditional_distillation_liquor pm_no_automation | country | 18,138 | ANCAP's alcohol monopoly (1931): industrial alcohol and spirits, sold from 1932 | high | U7 |
| STATE_URUGUAY | `building_hydroelectric_power_plant` | 2 | pm_hydroelectric_dam | country | 270,362 | UTE's Rincón del Bonete plant on the Río Negro, inaugurated December 1945, four units of about 38 MW put in over 1945-49 | high (activity) / low (levels) | U8 |
| STATE_URUGUAY | `building_vineyard` | 1 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Vineyards of Canelones and Montevideo (wine for the home market) | medium (activity) / low (size) | GK |
| STATE_URUGUAY | `building_banks` | 3 (merge: 1 -> 4) | pm_traditional_financial_services | financial district | 311,814 | Montevideo banking: the Banco de la República (state), Banco Hipotecario, Banco Comercial, Banco Italiano, the Bank of London and South America (the London and River Plate Bank until its 1923 merger) branches; capital flight from Argentina in the Perón years | medium | GK |
| STATE_URUGUAY | `building_hotels` | 2 (merge: 1 -> 3) | pm_boarding_houses pm_no_hotel_transport pm_no_gambling | financial district | 181,876 | Seaside tourism of Montevideo (Pocitos, Carrasco), Piriápolis and Punta del Este, largely Argentine visitors | medium | GK |
| STATE_URUGUAY | `building_telecommunications` | 1 (merge: 1 -> 2) | pm_copper_lines pm_operator_switchboard | financial district | 83,138 | Telephones (review 2026-11-28: the existing entry is owned by a financial district, so the merged level is too, not the state) run by the state utility UTE in Montevideo and the interior | medium | GK |
| STATE_URUGUAY | `building_media_industry` | 1 (merge: 1 -> 2) | pm_print_and_radio | financial district | 85,230 | Montevideo daily press (El Día, El País, La Mañana and others) and commercial radio, with the state broadcaster SODRE | medium | GK |
| STATE_URUGUAY | `building_service_sectors` | 16 (merge: 1 -> 17) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,330,208 | Montevideo (a large share of the population, GK): the export-import trade through the port, wholesale and retail, road and river transport, crafts and personal services; the interior towns (Paysandú, Salto, Melo) | medium | U1, U2, GK |
| **total** | | **46** | | | **2,992,938** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_URUGUAY | 540,000 | 378,000 | 365,000 | 67.6% | yes (close to the limit; the data pack rounds to 0.01 M, re-check with the exact figure and drop service levels first if needed) |

### Capped resources (`capped_resources`, pristine `map_data/state_regions/07_south_america.txt`)

| state | building | cap | already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_URUGUAY | `building_hydroelectric_power_plant` | 30 | 0 | 2 | 2 | yes |

No mine, rig or wharf is added (the fishing cap of 6 with 1 wharf is untouched).

### Arable land (`arable_land`, `arable_resources`)

| state | arable_land | levels already there | levels added | total | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_URUGUAY | 205 | 3 (livestock 1, maize 1, logging 1) | 11 (livestock 10, vineyard 1) | 14 | yes | yes |

### Technologies (rule 11)

URU's 1946 technologies (`owner_techs_1946.json`) include `industrial_revolution`, `modern_urbanism`, `economic_science`, `mass_electrification`, `telephone` and `radio`, which cover every building in the table. `building_skyscraper` (`early_highrises`) was left out.

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- **No 1946 employment or output figures** were found for the frigoríficos, the textile mills or ranching. The 1948 and 1951 industrial pre-censuses are considered unreliable except for textiles [U10], and the sector studies that would give the numbers (Bértola; Arnabal, Bertino and Fleitas) could not be read in full. The levels are sized by the sectors' weight, not by counts: 30,000 food-industry jobs (meat-packing plus other food), 20,000 more textile jobs, 60,000 ranch jobs.
- **Frigorífico Artigas and Anglo**: a 1944 law names the Nacional, Swift, Artigas and Anglo plants [U5]; that Anglo's works were at Fray Bentos is GK.
- **Rincón del Bonete size in levels.** The plant has four units of about 38.8 MW (152 to 160 MW in total by different sources) [U8]; how many were running in 1946 is not known (a thesis names unit 2 in 1945). The mod has no fixed MW per level: the pristine history gives the USA 640 levels (roughly 30 MW a level against US capacity of about 20 GW in the mid-1940s, GK) but Norway 4 and Paraguay 4. Two levels is about half the plant on the US scale.
- **Cementos Artigas**: the "Artigas" brand of the Compañía Uruguaya de Cemento Portland dates from 1 July 1919 [U9]; the plant that ran in 1946 (Sayago grinding, Minas clinker) and its size were not checked. ANCAP's own cement plants were not dated (ANCAP's charter included Portland cement [U7]).
- **ANCAP's alcohol**: sales of alcoholic beverages from 1932 are from Wikipedia [U7]; the size of the 1946 distilleries is not known. One level (10,000 jobs) is generous for it; it can be dropped (0.6% of the gain).
- **Banks, hotels, telephones, press, radio, wine** are GK: the Banco de la República as the state bank, UTE's telephone service (from 1931), Punta del Este's growth in the 1940s, the named dailies and SODRE, the Canelones vineyards. None of their 1946 sizes was found.
- **Industry overtaking livestock in GDP during the 1940s** is from Wikipedia [U3]; Uruguay's GDP per head was 26% of the US level in 1950 [U2].

**Mapping assumptions:**
- Owners: the hydroelectric plant, telephones and ANCAP's distilleries `country` (UTE and ANCAP were state enterprises); the frigoríficos row is `financial district` although it includes the state Frigorífico Nacional, and the banks row includes the state Banco de la República.
- Merges raise URU's existing entries; their methods stay as they are (the existing food industry uses `pm_conveyor_canning_lines`, the textile mill `pm_electric_shuttless_looms_for_textile_manufactories`), so the real gain may differ a little from the computed one.

**Existing 1946 entries that look large or unhistorical (not changed here):** 24 levels of `building_trade_center`, 8 of `building_tool_manufactories`, 5 of `building_paper_manufactories`, 3 of `building_chemical_plants`, 2 of `building_steelworks` and 2 of `building_shipyard`. Uruguay had small paper, chemical and metal industries, but these levels are generous; they carry part of the model GDP and moving them would change the gap.

## Sources

- [U1] Library of Congress country study "Uruguay", Growth and structure (economy "almost completely dependent on meat and wool exports"), seen as a search excerpt: https://countrystudies.us/uruguay/45.htm
- [U2] L. Bértola, "An Overview of the Economic History of Uruguay", EH.net encyclopedia (manufacturing grew behind protectionist tariffs, industrial share rose 1930-54, mainly for the home market; cattle sector's poor performance; GDP per head 26% of the US in 1950): https://eh.net/encyclopedia/bertola-uruguay-final/
- [U3] Wikipedia, "Economy of Uruguay" (in the 1940s industrial output overtook livestock raising as a share of GDP), seen as a search excerpt: https://en.wikipedia.org/wiki/Economy_of_Uruguay
- [U4] Claves (Universidad de la República), article on the Cerro meat-packing plants ("Hacia 1945 funcionaban los frigoríficos Armour y Swift de capitales estadounidenses, el Frigorífico Nacional de carácter estatal y ..."; Swift and Armour closed in late 1957), seen as a search excerpt: https://ojs.fhce.edu.uy/index.php/claves/article/download/506/440
- [U5] Ley 10.562 (1944), Caja de Compensaciones por Desocupación en la Industria Frigorífica (plants Nacional, Swift, Artigas and Anglo): https://www.impo.com.uy/bases/leyes/10562-1944
- [U6] M. M. Camou, on Campomar y Soulas (Juan Lacaze plant "La Industrial" from 1907; 28% of the textile workforce in 1936), seen as search excerpts: https://www.audhe.org.uy/Jornadas_Internacionales_Hist_Econ/III_Jornadas/Simposios_III/14/Camou.pdf
- [U7] Wikipedia (es), "Administración Nacional de Combustibles, Alcohol y Portland" (created 15 October 1931, Law 8764; alcohol and fuel monopolies, Portland cement; beverages sold from 1932; La Teja refinery 1937, or 1939 in another section): https://es.wikipedia.org/wiki/Administración_Nacional_de_Combustibles,_Alcohol_y_Portland
- [U8] IEEE Milestone "Rincón del Bonete, 1945" and Global Energy Monitor (inauguration 21 or 26 December 1945; four units, 152 MW; installation 1944-49 by GE and Westinghouse among others), seen as search excerpts: https://ethw.org/Milestones:Rinc%C3%B3n_del_Bonete,_1945 and https://gem.wiki/Rinc%C3%B3n_Del_Bonete_hydroelectric_plant
- [U9] Facultad de Ingeniería (UdelaR), document on the Compañía Uruguaya de Cemento Portland ("Desde el 1.º de Julio de 1919 el producto se expende con la marca 'Artigas'"), seen as a search excerpt: https://www.fing.edu.uy/biblioteca/bibliografias/431514.pdf
- [U10] Arnabal, Bertino and Fleitas, "Revisión del desempeño de la industria" (VII Jornadas de Investigación, UdelaR: the 1948 and 1951 industrial pre-censuses unreliable except for textiles), seen as a search excerpt: https://www.audhe.org.uy/jornadas/septimas-jornadas/Arnabal_Bertino_y_Fleitas-Revisi-n-desempeno-industria.pdf
- GK: general historical knowledge, not checked against a source in this session.
