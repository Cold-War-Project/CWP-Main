# Ferroalloy mines in the 1946 start history

Written by `tools/mining/gen_ferro_start.py` together with the history blocks (re-run it after a rebase; it replaces its own blocks and this file). Levels are sized to the 1946 world output of the metals the `ferroalloys` good covers, weighted by rough value: nickel about 30%, chromium and manganese about 15% each, platinum-group metals about 13%, molybdenum 7%, cobalt 6%, titanium 5%, tungsten and vanadium 3% each. The mining rework first trimmed the start to 52 levels so that 1946 ferroalloy supply met the steel and alloy demand of the recipes builder (supply / demand 1.00; BUILD item 4, Rule 2). The start balance (`python3 -m tools.start_history balance`, docs/agents/areas/start-situation.md) has since rescaled the blocks: x1.80 when the steel recipe doubled ferroalloy demand (52 -> 96), then x1.04 on the labour-density base; the levels below are that pass's, so a re-run leaves the history as it is. Size the start with the balance tool, then copy its levels into the START table.

Owners with `industrial_shaft_mining` at start (production tiers 1-2) get mechanized extraction with conventional blasting and rail haulage (bulk explosives need `tunnel_boring`, a 1950s tech in the 2046 tree, as for every other 1946 mine); the others (production tiers 3-5) get manual extraction, because a PM whose technology the owner lacks is invalid in history.

| State | Owner | Levels | Extraction PM | Ownership | Metals | Deposit |
|---|---|---|---|---|---|---|
| `STATE_ONTARIO` | CAN | 15 | `pm_mechanized_extraction_ferroalloy` | c:CAN financial district (STATE_ONTARIO) | Ni, Cu, Co, PGM | Sudbury: Inco and Falconbridge, about 80% of world nickel in the 1940s |
| `STATE_KANAK` | FRA | 3 | `pm_mechanized_extraction_ferroalloy` | c:FRA financial district (STATE_KANAK) | Ni, Cr | New Caledonia laterites (Thio) and Tiebaghi chromite; converts the copper stand-in |
| `STATE_UPPER_YENISEYSK` | RUS | 3 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | Ni, PGM | Norilsk combine, first matte 1942 |
| `STATE_KOLA` | RUS | 2 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | Ni | Pechenga (Petsamo) nickel, Soviet from 1944 |
| `STATE_EASTERN_CUBA` | CUB | 2 | `pm_mechanized_extraction_ferroalloy` | c:CUB financial district (STATE_EASTERN_CUBA) | Ni, Co, Mn | Nicaro plant (1943) and Oriente manganese |
| `STATE_TRANSVAAL` | SAF | 14 | `pm_mechanized_extraction_ferroalloy` | c:SAF financial district (STATE_TRANSVAAL) | Cr, PGM, V | Bushveld chromite (Steelpoort) and Rustenburg platinum |
| `STATE_ZAMBEZI` | MTB | 3 | `pm_mechanized_extraction_ferroalloy` | c:MTB financial district (STATE_ZAMBEZI) | Cr | Great Dyke chromite (Selukwe) |
| `STATE_DIYARBAKIR` | TUR | 2 | `pm_mechanized_extraction_ferroalloy` | c:TUR financial district (STATE_DIYARBAKIR) | Cr | Guleman chromite (Elazig) |
| `STATE_AYDIN` | TUR | 2 | `pm_mechanized_extraction_ferroalloy` | c:TUR financial district (STATE_AYDIN) | Cr | Fethiye and Mugla chromite |
| `STATE_AKTOBE` | RUS | 2 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | Cr | Kempirsai (Donskoy) chromite |
| `STATE_LUZON` | PHI | 2 | `pm_mechanized_extraction_ferroalloy` | c:PHI financial district (STATE_LUZON) | Cr | Masinloc (Zambales) refractory chromite |
| `STATE_PERM` | RUS | 2 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | Cr | Saranovsky Ural chromite |
| `STATE_CENTRAL_CUBA` | CUB | 2 | `pm_mechanized_extraction_ferroalloy` | c:CUB financial district (STATE_CENTRAL_CUBA) | Cr | Camaguey chromite |
| `STATE_TAURIDA` | RUS | 5 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | Mn | Nikopol manganese basin |
| `STATE_GREATER_CAUCASUS` | RUS | 3 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | Mn | Chiatura manganese |
| `STATE_GOLD_COAST` | GLC | 3 | `pm_manual_resource_extraction_ferroalloy` | c:GLC financial district (STATE_GOLD_COAST) | Mn | Nsuta manganese |
| `STATE_CENTRAL_PROVINCES` | HND | 3 | `pm_manual_resource_extraction_ferroalloy` | c:HND financial district (STATE_CENTRAL_PROVINCES) | Mn | Balaghat and Nagpur-Bhandara manganese belt |
| `STATE_MINAS_GERAIS` | BRZ | 2 | `pm_mechanized_extraction_ferroalloy` | c:BRZ financial district (STATE_MINAS_GERAIS) | Mn | Lafaiete (Morro da Mina) manganese |
| `STATE_ORISSA` | HND | 2 | `pm_manual_resource_extraction_ferroalloy` | c:HND financial district (STATE_ORISSA) | Mn | Joda-Barbil (Bonai) manganese |
| `STATE_NORTHERN_CAPE` | SAF | 3 | `pm_mechanized_extraction_ferroalloy` | c:SAF financial district (STATE_NORTHERN_CAPE) | Mn | Postmasburg manganese field |
| `STATE_KATANGA` | CNG | 4 | `pm_manual_resource_extraction_ferroalloy` | c:CNG financial district (STATE_KATANGA) | Co | Union Miniere copper-cobalt, Katanga |
| `STATE_ZAMBIA` | LZO | 2 | `pm_mechanized_extraction_ferroalloy` | c:LZO financial district (STATE_ZAMBIA) | Co | Copperbelt cobalt (Nkana) |
| `STATE_INNER_MOROCCO` | MOR | 2 | `pm_manual_resource_extraction_ferroalloy` | c:MOR financial district (STATE_INNER_MOROCCO) | Co | Bou Azzer cobalt (Ouarzazate) |
| `STATE_COLORADO` | USA | 5 | `pm_mechanized_extraction_ferroalloy` | c:USA financial district (STATE_COLORADO) | Mo | Climax molybdenum mine |
| `STATE_UTAH` | USA | 2 | `pm_mechanized_extraction_ferroalloy` | c:USA financial district (STATE_UTAH) | Mo | Bingham Canyon by-product molybdenum |
| `STATE_NEW_MEXICO` | USA | 2 | `pm_mechanized_extraction_ferroalloy` | c:USA financial district (STATE_NEW_MEXICO) | Mo | Questa molybdenum |
| `STATE_JIANGXI` | ROC | 1 | `pm_manual_resource_extraction_ferroalloy` | c:ROC financial district (STATE_JIANGXI) | W | Dayu and Ganzhou wolframite |
| `STATE_BEIRA` | POR | 2 | `pm_mechanized_extraction_ferroalloy` | c:POR financial district (STATE_BEIRA) | W | Panasqueira tungsten |
| `STATE_CHELYABINSK` | RUS | 2 | `pm_mechanized_extraction_ferroalloy` | c:RUS government | V | Kusa titanomagnetite vanadium |
| `STATE_TRAVANCORE` | HND | 2 | `pm_manual_resource_extraction_ferroalloy` | c:HND financial district (STATE_TRAVANCORE) | Ti | Travancore ilmenite beach sands |

**Total: 99 levels in 30 states** (82 mechanized, 17 manual).

New Caledonia (`STATE_KANAK`): the French-owned copper mine (1 level, the CWP2 stand-in for nickel) is converted into the ferroalloy mine and set to 3 levels; Kanak keeps a small copper pool on the map.

Shares are approximate (USGS Minerals Yearbook era figures and the deposit pages cited in `deposits.csv`); Sudbury's 15 levels reflect Inco and Falconbridge's dominance of nickel and their copper, cobalt and platinum by-products.
