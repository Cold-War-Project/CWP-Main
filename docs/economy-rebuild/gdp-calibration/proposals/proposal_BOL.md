# Proposal: 1946 building additions for BOL (Bolivia)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_BOL.md` and `building_values_cwp2.md`. Building and method names are those of the pristine mod (`docs/economy-rebuild/tools/out/pristine_mod/`).

Method in one paragraph: Bolivia in 1946 was a country of peasant and hacienda farming with one export industry. At the 1950 census 72% of the economically active population worked in agriculture, and that agriculture produced only about a third of the national product [B1]. The rest came from tin and the other minerals of the Andes, the towns that served them and the railways that carried them out. Tin output was about 37,700 long tons of metal content in 1946, down from the 1945 peak of 42,500 [B2]. Three groups, Patiño, Hochschild and Aramayo, produced most of it (roughly 45%, 23% and 7% of tin around 1939-45 [B3]; about 70% of all mineral exports by value [B4]). Beside the mines stood a small consumer industry in La Paz and Cochabamba (breweries, flour, textiles, the Viacha cement works [B5]), the state oil company YPFB in the south-east [B6], and the banks of La Paz. Peasant farming is carried by subsistence output in the mod. The proposal adds the mines within the state caps, the railways (Bolivia has none in the mod's 1946), the urban industry, the ranching and Yungas coffee of the lowlands and valleys, and town commerce, and stops at 45% of the gap (see the summary).

The mod's states, read by their hubs: **STATE_LA_PAZ** = La Paz, Viacha, Cochabamba, Trinidad (the departments of La Paz, Cochabamba and the Beni; the capital state); **STATE_POTOSI** = Sucre, Potosí, Oruro, Uyuni (Potosí, Oruro, Chuquisaca: the tin belt); **STATE_SANTA_CRUZ** = Santa Cruz, Montero, Santo Corazón, Corumbá (the eastern lowlands; the YPFB fields at Camiri are taken to be in it, as its oil resource suggests). BOL is the only owner in all three.

## 1. Summary

- Gap to close: **5,565,304** game money a year (data pack).
- Proposed net gain: **2,512,590** (**45.1%** of the gap; stops short of the 90-110% window on purpose, see below).
- Levels added: **52**; jobs added: **343,000**.

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 14 | 1,163,932 | 46.3% |
| `building_banks` | 2 | 207,876 | 8.3% |
| `building_livestock_ranch` | 8 | 199,384 | 7.9% |
| `building_textile_manufactories` | 3 | 194,814 | 7.8% |
| `building_lead_mine` (tin) | 8 | 141,288 | 5.6% |
| `building_food_industry` | 4 | 120,516 | 4.8% |
| `building_copper_mine` (copper, tin) | 4 | 112,244 | 4.5% |
| `building_railway` | 4 | 103,876 | 4.1% |
| `building_coffee_plantation` | 1 | 93,538 | 3.7% |
| `building_gold_mine` (silver) | 1 | 60,276 | 2.4% |
| `building_cement_plants` | 1 | 58,754 | 2.3% |
| `building_oil_rig` | 1 | 41,538 | 1.7% |
| `building_oil_refineries` | 1 | 14,554 | 0.6% |
| **total** | **52** | **2,512,590** | |

Largest sectors: town commerce and transport (`service_sectors`, 46% of the gain, more than half of it in La Paz and Cochabamba), mining (tin, copper and silver together 12.5%, 39,000 jobs), banking in La Paz, ranching (Beni, the Santa Cruz plains, the altiplano), the La Paz and Cochabamba consumer industry, and the railways.

**Why it stops at 45%.** The 1950 census leaves about 28% of the active population outside agriculture [B1]: on the data pack's workforce of 1.15 M that is about 320,000 people in mining, industry, transport, commerce, administration, the army and domestic service together. BOL's buildings employ 60,000 now; this proposal adds 343,000, of which about 290,000 outside farming and ranching. That already puts BOL's building jobs at or above the whole real non-farm workforce, so more town services would be invented employment. The gap is a matter of value per worker, chiefly in mining: tin was the bulk of exports and a large share of the national product [B1, B4], but a mine level in the pristine mod carries 3,000 jobs for 17,661 (lead) or 28,061 (copper) a year, so the 39,000 mine jobs proposed (a size of the order of the real mining workforce, see section 5) yield 5.6% + 4.5% + 2.4% of the gain. Two ways to go further if the team wants: (a) about 37 more `service_sectors` levels in the three states (each state stays under 70% of its spare workforce except Potosí, which has no room left), which would double the real non-farm workforce, or (b) treat mining value separately (a higher-value method for the 1946 tin mines, or the non-ferrous group's own values after `conv_mines.py`), which is a modelling choice, not a history addition.

Not represented: **tin smelting** (Bolivia exported concentrates, smelted abroad, chiefly in Britain and the United States (GK); no smelter building); **tungsten, antimony, zinc** (Aramayo's tungsten at Caracoles and Tasna [B7], small antimony mines; carried only inside the `copper_mine` and `lead_mine` rows); **coca** of the Yungas and **wild rubber and Brazil nuts** of the Beni and Pando (no building); **chicha and the maize of the Cochabamba valley** (no maize farm in `arable_resources` of `STATE_LA_PAZ`; peasant farming is in subsistence); **telephones and radio** (BOL lacks `telephone` and `radio` in 1946, rule 11: `building_telecommunications` and `building_media_industry` are left out); **the Bolivian Power Company's hydro plants** near La Paz (no hydroelectric cap in `STATE_LA_PAZ`); **Tipuani gold** (small placer working, not sized).

## 2. Additions

"Merge" means BOL already has this building in this state: the applier raises the existing entry's levels.

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_POTOSI | `building_lead_mine` | 8 | pm_manual_resource_extraction_lead pm_standard_process pm_manual_transportation_mines | financial district | 141,288 | Tin (converted by the chain into the non-ferrous mine group): Patiño's Catavi-Siglo XX at Llallagua and Huanuni (Oruro), Hochschild's Unificada at Potosí, Aramayo's mines of Sud Chichas; Bolivian tin output about 37,700 long tons in 1946 | high (activity) / low (size) | B2, B3, B4, GK |
| STATE_POTOSI | `building_gold_mine` | 1 | pm_manual_resource_extraction_gold pm_standard_process pm_manual_transportation_mines | financial district | 60,276 | Silver (converted into the precious-metals group): the Huanchaca mines at Pulacayo (Potosí department), with the silver of Potosí's Cerro Rico worked alongside the tin | medium (activity) / low (size) | B8, GK |
| STATE_POTOSI | `building_railway` | 2 | pm_steam_trains pm_basic_rolling_stock | financial district | 51,938 | The Antofagasta (Chili) and Bolivia Railway's line through Uyuni to Oruro, with the branches to Potosí, Sucre and the mines; British-owned | high (activity) / medium (size) | GK |
| STATE_POTOSI | `building_livestock_ranch` | 1 (merge: 1 -> 2) | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Llama, alpaca and sheep of the Oruro and Potosí altiplano: wool, meat and pack animals for the mining camps | medium | GK |
| STATE_POTOSI | `building_service_sectors` | 3 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Oruro (the railway junction and tin-trade town), Potosí and Sucre (the judicial capital): commerce, mine supply, transport | medium | GK |
| STATE_LA_PAZ | `building_copper_mine` | 4 | pm_manual_resource_extraction_copper pm_standard_process pm_manual_transportation_mines | financial district | 112,244 | Corocoro copper (Corocoro United Copper Mines, British company of 1909, the largest copper mine in Bolivia), with the tin and tungsten of the La Paz department (Hochschild's Colquiri, Aramayo's Caracoles); converted into the non-ferrous group | high (activity) / low (size) | B7, B9, GK |
| STATE_LA_PAZ | `building_food_industry` | 4 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 120,516 | Cervecería Boliviana Nacional (La Paz) and the Taquiña brewery (Cochabamba), flour mills, sugar and food workshops of La Paz and Cochabamba (beer folded in here: the beverage building only has liquor methods) | medium | B10, GK |
| STATE_LA_PAZ | `building_textile_manufactories` | 3 | pm_tailored_garments pm_no_automation | financial district | 194,814 | Cotton and wool mills of La Paz (the country's main factory industry after food) and the woollen weaving of the altiplano | medium (activity) / low (size) | B10, GK |
| STATE_LA_PAZ | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Sociedad Boliviana de Cemento (SOBOCE), founded 1925, producing at Viacha from 1928, the only cement works | high | B5 |
| STATE_LA_PAZ | `building_banks` | 2 | pm_traditional_financial_services | financial district | 207,876 | La Paz banks: Banco Central de Bolivia, Banco Mercantil (Patiño), Banco Nacional de Bolivia, the state Banco Minero and Banco Agrícola, foreign branches | medium | GK |
| STATE_LA_PAZ | `building_railway` | 2 | pm_steam_trains pm_basic_rolling_stock | financial district | 51,938 | Arica-La Paz railway, the Guaqui-La Paz line to Lake Titicaca and the Peruvian Southern, the Oruro-Cochabamba line | high (activity) / medium (size) | GK |
| STATE_LA_PAZ | `building_livestock_ranch` | 4 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 99,692 | Cattle estancias of the Beni (the Moxos plains round Trinidad), beef flown and driven to the highland towns; altiplano sheep of La Paz | medium | GK |
| STATE_LA_PAZ | `building_coffee_plantation` | 1 | pm_traditional_growing_coffee_plantation pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Yungas haciendas (Coroico, Chulumani) east of La Paz: coffee and fruit beside coca, for the highland market | low | GK |
| STATE_LA_PAZ | `building_service_sectors` | 8 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 665,104 | La Paz (seat of government, the mining companies' offices, import trade through Arica and Mollendo) and Cochabamba: wholesale and retail trade, road haulage, crafts | medium | GK |
| STATE_SANTA_CRUZ | `building_oil_rig` | 1 | pm_rotary_drilling pm_tanker_trucks | country | 41,538 | Yacimientos Petrolíferos Fiscales Bolivianos (YPFB, created December 1936; Standard Oil's concession expropriated March 1937): the Camiri field; late-1940s national output about 600,000 barrels a year | high (activity) / medium (size) | B6, B11 |
| STATE_SANTA_CRUZ | `building_oil_refineries` | 1 | pm_thermal_distillates pm_no_refinery_process_controls pm_no_hydrogen_processing pm_no_automation | country | 14,554 | YPFB's small refineries of the south-east (Sanandita, Camiri); placement of Sanandita (Tarija) in this state assumed | medium (activity) / low (state) | B6, GK |
| STATE_SANTA_CRUZ | `building_livestock_ranch` | 3 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 74,769 | Cattle of the Santa Cruz plains, Chiquitos and the Cordillera province | medium | GK |
| STATE_SANTA_CRUZ | `building_service_sectors` | 3 | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 249,414 | Santa Cruz de la Sierra and the lowland towns (river and road trade to Brazil at Corumbá, cattle and sugar markets) | low | GK |
| **total** | | **52** | | | **2,512,590** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_LA_PAZ | 530,000 | 371,000 | 207,000 | 39.1% | yes |
| STATE_SANTA_CRUZ | 430,000 | 301,000 | 59,000 | 13.7% | yes |
| STATE_POTOSI | 130,000 | 91,000 | 77,000 | 59.2% | yes (the data pack rounds to 0.01 M; re-check with the exact figure) |

### Capped resources (`capped_resources` and `resource`, pristine `map_data/state_regions/07_south_america.txt`)

BOL is the only owner of the three state regions; no mine, rig or wharf exists there in the 1946 history.

| state | building | cap | already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_POTOSI | `building_lead_mine` | 12 | 0 | 8 | 8 | yes |
| STATE_POTOSI | `building_gold_mine` | 4 | 0 | 1 | 1 | yes |
| STATE_LA_PAZ | `building_copper_mine` | 10 | 0 | 4 | 4 | yes |
| STATE_SANTA_CRUZ | `building_oil_rig` | 8 discovered (18 undiscovered) | 0 | 1 | 1 | yes |

### Arable land (`arable_land`, `arable_resources`)

| state | arable_land | levels already there | levels added | total | added types in `arable_resources` | ok |
|---|---|---|---|---|---|---|
| STATE_LA_PAZ | 56 | 2 (rice 1, sugar 1) | 5 (livestock 4, coffee 1) | 7 | yes | yes |
| STATE_SANTA_CRUZ | 46 | 2 (tobacco 1, coffee 1) | 3 (livestock) | 5 | yes | yes |
| STATE_POTOSI | 13 | 3 (banana 1, livestock 1, logging 1) | 1 (livestock) | 4 | yes | yes |

### Technologies (rule 11)

BOL's 1946 technologies (`owner_techs_1946.json`) include `industrial_revolution`, `modern_urbanism`, `economic_science`, `railway_system` and `petroleum_refining`, which cover every building in the table; mines, ranches and plantations need none. `building_telecommunications` (`telephone`), `building_media_industry` (`radio`) and `building_skyscraper` (`early_highrises`) were left out because BOL lacks those technologies.

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- **Mining workforce.** No 1946 count was found. A later figure for the Catavi-Siglo XX complex alone is about 5,000 workers [B12]; 7,000 miners were dismissed around Catavi in 1949 [B12]. COMIBOL's payroll in the 1980s was 27,000 [B13]. The 39,000 mine jobs proposed (13 mine levels) are a guess of the right order for all of 1946 Bolivian mining, large and small; the split between Potosí/Oruro (8 tin levels, 1 silver) and La Paz (4 copper/tin levels) follows the location of the big mines (GK), not employment figures.
- **Tin output.** 37,700 long tons for 1946 and 42,500 for 1945 come from a CIA document seen only as a search-result excerpt [B2]; the company shares (45/23/7) are for 1939-45 [B3]. Neither was read in full.
- **Mine placement.** Catavi-Siglo XX (Llallagua, Potosí department), Huanuni (Oruro), Unificada (Potosí), Colquiri (La Paz, Hochschild) and Caracoles (La Paz, Aramayo) are GK; B7 confirms only that Aramayo's Caracoles-Tazna was the main tungsten source in 1946. The mod's `STATE_POTOSI` is taken to include Oruro from its hub names.
- **Pulacayo** is in the Potosí department and grew round the Huanchaca silver mine [B8]; that it was Hochschild's in 1946 and its 1946 output are GK, not verified. One silver level is a guess.
- **Corocoro** was worked by Corocoro United Copper Mines (British, 1909) [B9]; its 1946 operation and output are not verified.
- **YPFB.** Creation in December 1936 and the expropriation of Standard Oil in March 1937 are GK (Wikipedia [B6] not read in full); about 600,000 barrels a year in the late 1940s is from one article [B11]; the 1946 sale of Bermejo crude and Sanandita fuel oil to Argentina is from the 1946 Minerals Yearbook as excerpted in a search [B11]. Whether Sanandita and Bermejo (Tarija) are in `STATE_SANTA_CRUZ` or `STATE_POTOSI` in the mod was not checked province by province.
- **Oil rig method.** `pm_tanker_trucks` needs `automobiles`, which BOL lacks in 1946; every method of `pmg_fuel_transportation_land` needs a technology BOL lacks (`automobiles`, `hydraulic_fracking`, ...). The check prints this as a note, not a problem: the building is created and the game chooses the method. Whether the rig then runs without a transport method was not tested in game.
- **Industry.** SOBOCE (1925, Viacha from 1928) is from Wikipedia [B5]. The Cervecería Boliviana Nacional is named in a post-1950 labour history of La Paz [B10]; the Taquiña brewery, the La Paz textile mills and their sizes are GK. The textile row (3 levels, 30,000 jobs) is large for Bolivia and could be cut to 2 if the team prefers; its gain is 7.8% of the proposal.
- **Banks**: Banco Central de Bolivia (1928), Banco Mercantil (Patiño), Banco Nacional de Bolivia, Banco Minero (1936) and Banco Agrícola are GK.
- **Railways**: the Antofagasta (Chili) and Bolivia Railway, the Arica-La Paz and Guaqui-La Paz lines are GK; BOL has no `building_railway` in the 1946 history, so 4 levels are added.
- **Yungas coffee and Beni cattle** are GK; their 1946 size was not found. Coffee is low certainty.

**Mapping assumptions:**
- State contents follow the hub names (vanilla `hub_names_l_english.yml`): La Paz state includes Cochabamba and Trinidad (Beni); Potosí state includes Sucre and Oruro. The mod's pop split (Potosí state 0.38 M, which is low for Potosí, Oruro and Chuquisaca in 1950) was not questioned here.
- Tin -> `building_lead_mine` and `building_copper_mine`, because the chain converts lead, copper and bauxite mines into one non-ferrous group (`tools/conv_mines.py`), as in `proposal_MYY.md` and `proposal_DAI.md`. Silver -> `building_gold_mine` (converted into the precious-metals group). Until the conversion runs, the levels output lead, copper and gold.
- Owners: YPFB rows `country` (state enterprise); the mines, railways and banks `financial district`, as the brief asks for private firms (the big mines were private until the nationalisation of 31 October 1952 [B4]). The Banco Central and the state Banco Minero and Banco Agrícola are folded into the private-owner row.

**Existing 1946 entries that look unhistorical (not changed here):** a rice farm and a sugar plantation in `STATE_LA_PAZ`, a banana plantation in `STATE_POTOSI` (a cold highland state), refrigerated storage on the Potosí ranch. They carry part of the model GDP; moving them would change the gap.

## Sources

- [B1] H. S. Klein, chapter in a Cambridge history of Bolivia (1950 census: 72% of the economically active in agriculture, producing some 33% of GNP), seen as a search excerpt: https://www.cambridge.org/core/product/identifier/9781108953719%23CN-BP-8/type/BOOK_PART
- [B2] CIA reading-room document on Bolivian tin (1945: 42,500 long tons; 1946: 37,700; 1947: 33,259, tin content of concentrates), seen as a search excerpt: https://www.cia.gov/readingroom/print/2010861
- [B3] Journal of Latin American Studies, "Bolivia and British tin policy, 1939-1945" (Patiño about 45%, Hochschild 23%, Aramayo 7% of Bolivian tin), seen as a search excerpt: https://www.cambridge.org/core/journals/journal-of-latin-american-studies/article/abs/bolivia-and-british-tin-policy-19391945/F58DD5026DCB20A3C3EE6130BF887B19
- [B4] Allegheny College, "The Corporación Minera de Bolivia (Comibol) and the Triangular Plan" (the three groups about 70% of mineral exports by value before 1952; expropriation decree of 31 October): https://sites.allegheny.edu/latinamericanstudies/?p=135
- [B5] Wikipedia, "Cement industry in Bolivia" (SOBOCE founded 24 September 1925, producing from 1928): https://en.wikipedia.org/wiki/Cement_industry_in_Bolivia
- [B6] Wikipedia, "YPFB": https://en.wikipedia.org/wiki/YPFB
- [B7] US Bureau of Mines, Minerals Yearbook 1946 (Aramayo's Caracoles-Tazna the main tungsten source), seen as a search excerpt: https://search.library.wisc.edu/digital/AGWQN3ZKLMND3B8R/text/AWFJM3UTVMSTFV8N
- [B8] Wikipedia, "Pulacayo" (Potosí department; the Huanchaca silver mine): https://en.wikipedia.org/wiki/Pulacayo
- [B9] Wikipedia, "Corocoro United Copper Mines" (British company organised 1909; largest copper mine in Bolivia; La Paz department): https://en.wikipedia.org/wiki/Corocoro_United_Copper_Mines
- [B10] L. Oporto, Historia del movimiento fabril (Ministerio de Trabajo, 2023; chapters on the Cervecería Boliviana Nacional and La Paz textiles, 1950-1980), seen as a search excerpt: https://mintrabajo.gob.bo/wp-content/uploads/2025/11/Libro-No-60-Historia-del-Movimiento-Fabril-Luis-Oporto-2023.pdf
- [B11] Oil output "about 600 thousand barrels a year" in the late 1940s (article in H-industria, UBA) and the 1946 Minerals Yearbook on Bermejo and Sanandita sales to Argentina, both seen as search excerpts: https://ojs.econ.uba.ar/index.php/H-ind/article/download/416/759 and https://search.library.wisc.edu/digital/AGWQN3ZKLMND3B8R/text/AWFJM3UTVMSTFV8N
- [B12] Wikipedia, "Catavi mine" (some 5,000 workers at Catavi-Siglo XX under COMIBOL) and a history source on the 1949 dismissal of 7,000 miners, seen as search excerpts: https://en.wikipedia.org/wiki/Catavi_mine and https://www.globalsecurity.org/military/world/bolivia/economy-miner-disputes-1.htm
- [B13] Wikipedia, "Mining in Bolivia" (COMIBOL cut from 27,000 employees to under 7,000 in 1986-87): https://en.wikipedia.org/wiki/Mining_in_Bolivia
- GK: general historical knowledge, not checked against a source in this session.
