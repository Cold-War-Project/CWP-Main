# Proposal: 1946 buildings to add for THA (Thailand)

Status: proposal for the mod team, not applied. Written 2026-11-24 from `datapack_THA.md` and `building_values.md`. Nothing in `D:/mod` was edited.

Method in one paragraph: Thailand in 1946 was a rice economy with a thin modern sector. For 1951, the first year with a reliable national income estimate, agriculture was about 50% of GNP and manufacturing about 10% [T1] (a UN survey of 1953 gives agriculture about 60% of national income [T2]). Peasant rice growing is carried by subsistence output in the mod. The modern economy outside the paddy fields was: rice milling (the main industry, concentrated in Bangkok), teak extraction in the north, tin mining and rubber in the south, a few state or Crown enterprises (Siam Cement, the Tobacco Monopoly), and a large Chinese-run trading and transport sector centred on Bangkok [T3]. The proposal sizes milling, teak, fishing, cement and banking from their weight in that economy and lets commerce close the rest of the gap.

## 1. Summary

- Gap to close: **3,863,589** game money a year.
- Net gain proposed: **3,831,832** (99.2% of the gap; window 90-110%).
- Levels added: 59; jobs added: 511,000.
- Gain by building type (largest first):

| building | levels | net gain | share of proposal |
|---|---|---|---|
| `building_service_sectors` | 32 | 2,660,416 | 69.4% |
| `building_food_industry` | 14 | 421,806 | 11.0% |
| `building_banks` | 3 | 311,814 | 8.1% |
| `building_logging_camp` | 5 | 233,690 | 6.1% |
| `building_fishing_wharf` | 4 | 145,352 | 3.8% |
| `building_cement_plants` | 1 | 58,754 | 1.5% |


Largest sectors: commerce and transport (`service_sectors`, about 69% of the gain), rice milling (`food_industry`), banking, teak (`logging_camp`), fisheries.

Two of Thailand's main 1946 exports, tin and rubber, cannot be represented: the allowed building list has no tin mine and no rubber plantation. Their trade is reflected only through the southern `service_sectors` levels. Without commerce, the historically supported additions reach about 30% of the gap.

## 2. Additions

"Merge" means the state already has this building for this country in history: raise the `levels=` at the given line instead of adding a second `create_building` (see section 3).

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_BANGKOK | `building_food_industry` | 12 | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 361,548 | Bangkok rice mills along the Chao Phraya (mostly Chinese-owned), the largest Thai industry | high | GK |
| STATE_NAKHON_RATCHASIMA | `building_food_industry` | 2 (merge: 3 -> 5) | pm_traditional_groceries pm_no_packaging pm_no_automation | financial district | 60,258 | Upcountry rice mills on the Korat railway line | medium | GK |
| STATE_BANGKOK | `building_cement_plants` | 1 | pm_wet_process_kilns pm_no_automation | financial district | 58,754 | Siam Cement Company, Bang Sue (founded 1913), the only cement works | high | GK |
| STATE_CHIANG_MAI | `building_logging_camp` | 5 (merge: 1 -> 6) | pm_manual_operations pm_axes_and_saws pm_manual_transportation_misc | financial district | 233,690 | Northern teak forests (Chiang Mai, Lampang, Phrae, Nan): Bombay Burmah, Borneo Co. and Thai concessions, recovering after the war | medium | GK |
| STATE_BANGKOK | `building_fishing_wharf` | 2 (merge: 1 -> 3) | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 72,676 | Gulf of Siam fisheries landing at Bangkok, Samut Prakan, Mae Klong | medium | GK |
| STATE_TENASSERIM | `building_fishing_wharf` | 2 | pm_simple_fishing pm_traditional_packaging_fishing | financial district | 72,676 | Peninsular fisheries (Songkhla, Pattani, Andaman coast); state composition assumed | low | GK |
| STATE_BANGKOK | `building_banks` | 3 | pm_traditional_financial_services | financial district | 311,814 | Siam Commercial Bank, Bangkok Bank (1944), Bank of Ayudhya (1945), foreign exchange banks, Chinese remittance houses | medium | GK |
| STATE_BANGKOK | `building_service_sectors` | 24 (merge: 1 -> 25) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 1,995,312 | Bangkok and central-plain commerce: rice export trade, Chinese wholesale and retail, river transport | medium | T1, T3, GK |
| STATE_NAKHON_RATCHASIMA | `building_service_sectors` | 4 (merge: 1 -> 5) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 332,552 | Korat and north-east market towns on the railway | medium | T3, GK |
| STATE_CHIANG_MAI | `building_service_sectors` | 2 (merge: 1 -> 3) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Chiang Mai and northern trade towns | medium | T3, GK |
| STATE_TENASSERIM | `building_service_sectors` | 2 (merge: 1 -> 3) | pm_general_services pm_no_restaurants pm_no_clubs | financial district | 166,276 | Southern port towns (Songkhla, Phuket, Hat Yai) serving tin and rubber exports | medium | T3, GK |
| **total** | | **59** | | | **3,831,832** | | | |

## 3. History blocks

Format copied from the existing THA entries (`key={` style, quoted strings, tabs). Each group goes inside the existing `s:STATE_X={ region_state:THA={ ... } }` block of the named file. Blocks are written for building types the state does not yet have; for types it already has, the table below gives the line to edit.

### STATE_BANGKOK (`common/history/buildings/11_east_asia.txt`)

```
			create_building={
				building="building_food_industry"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:THA"
						levels=12
						region="STATE_BANGKOK"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_groceries" "pm_no_packaging" "pm_no_automation" }
			}
			create_building={
				building="building_cement_plants"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:THA"
						levels=1
						region="STATE_BANGKOK"
					}
				}
				reserves=1
				activate_production_methods={ "pm_wet_process_kilns" "pm_no_automation" }
			}
			create_building={
				building="building_banks"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:THA"
						levels=3
						region="STATE_BANGKOK"
					}
				}
				reserves=1
				activate_production_methods={ "pm_traditional_financial_services" }
			}
```

### STATE_TENASSERIM (`common/history/buildings/10_india.txt`)

```
			create_building={
				building="building_fishing_wharf"
				add_ownership={
					building={
						type="building_financial_district"
						country="c:THA"
						levels=2
						region="STATE_TENASSERIM"
					}
				}
				reserves=1
				activate_production_methods={ "pm_simple_fishing" "pm_traditional_packaging_fishing" }
			}
```

### Level changes to existing blocks

Line numbers are those of the `levels=` line as the files stand on 2026-11-24; re-check before editing. The existing block keeps its own PMs unless noted.

| state | building | file:line | levels now | levels after |
|---|---|---|---|---|
| STATE_BANGKOK | `building_fishing_wharf` | `11_east_asia.txt:5430` | 1 | 3 |
| STATE_BANGKOK | `building_service_sectors` | `11_east_asia.txt:5469` | 1 | 25 |
| STATE_NAKHON_RATCHASIMA | `building_food_industry` | `11_east_asia.txt:6403` | 3 | 5 |
| STATE_NAKHON_RATCHASIMA | `building_service_sectors` | `11_east_asia.txt:6390` | 1 | 5 |
| STATE_CHIANG_MAI | `building_logging_camp` | `11_east_asia.txt:6273` | 1 | 6 |
| STATE_CHIANG_MAI | `building_service_sectors` | `11_east_asia.txt:6221` | 1 | 3 |
| STATE_TENASSERIM | `building_service_sectors` | `10_india.txt:3385` | 1 | 3 |

Notes on merges:
- `STATE_NAKHON_RATCHASIMA` food industry: the existing block already uses the `building_values.md` PMs.
- Why merge: [VERIFY] whether a second `create_building` of a type already present in the state adds levels or fails. Raising the existing `levels=` avoids the question.

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_BANGKOK | 2,650,000 | 1,854,999 | 351,000 | 13.2% | yes |
| STATE_CHIANG_MAI | 590,000 | 413,000 | 70,000 | 11.9% | yes |
| STATE_NAKHON_RATCHASIMA | 2,180,000 | 1,526,000 | 50,000 | 2.3% | yes |
| STATE_TENASSERIM | 790,000 | 553,000 | 40,000 | 5.1% | yes |

### Capped and resource buildings

| state | building | cap (map_data) | levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_BANGKOK | `building_fishing_wharf` | 8 | 1 | 2 | 3 | yes |
| STATE_TENASSERIM | `building_fishing_wharf` | 12 | 1 | 2 | 3 | yes |

Logging is listed in each THA state's `arable_resources` and has no `capped_resources` entry. `STATE_CHIANG_MAI`: arable_land 172; THA farm/plantation/ranch/logging levels after this proposal: 1 livestock + 1 sugar + 6 logging = 8. OK.

Fishing in `STATE_TENASSERIM`: MYM owns 1 fishing wharf in the same state region (`10_india.txt`), counted above.

## 5. Unverified facts and assumptions

**Could not verify (GK = general historical knowledge, not checked against a source in this session):**
- Sector shares are for 1951, not 1946 [T1, T2], and the two sources use different bases (GNP vs national income).
- The number of Bangkok rice mills in 1946 and their output were not found (GK: some 60-80 large steam mills in Bangkok in the inter-war years, hundreds of small upcountry mills; exports in 1946 were well below pre-war because of the rice levy under the 1946 settlement with Britain).
- Teak output in 1946 not found; post-war extraction was below pre-war (GK). 5 levels is a medium-size guess.
- Bank founding dates (Bangkok Bank 1944, Bank of Ayudhya 1945) and Siam Cement's founding (1913) are GK, believed correct.
- Wholesale and retail trade share of GDP was not found; Ingram's Table XVI is the place to check [T4].

**Mapping assumptions:**
- THA's part of `STATE_TENASSERIM` is taken to be the southern peninsula (tin and rubber country). Its history block is in `common/history/buildings/10_india.txt`, not the East Asia file.
- `STATE_BANGKOK` (7.6 M pops in the mod) is taken as Bangkok plus the central plain.

**Building-type substitutions:**
- Rice mills -> `building_food_industry` (outputs groceries).
- Not representable with the allowed list: tin mining (Phuket, Ranong, Phang Nga), rubber estates and smallholdings (south), the Tobacco Monopoly's cigarette factory, the Bangkok sawmills as such, river and canal shipping.

**Existing 1946 entries that look unhistorical (not changed here):** steelworks, shipyard and oil refinery in `STATE_NAKHON_RATCHASIMA`; tea (2) and banana (11) plantations in `STATE_BANGKOK`, banana (9) in Nakhon Ratchasima. They already carry part of the model GDP; moving or removing them would change the gap.

## Sources

- [T1] S. Chomchai, "Development and trade of Thailand", Asian Studies 4(2), 1966 (1951: agriculture 50.1%, manufacturing 10.3% of GNP; national income 25,340 M baht): https://asj.upd.edu.ph/mediabox/archive/ASJ-04-02-1966/chomchai-development-trade-thailand.pdf
- [T2] UN ECAFE, Economic and Social Survey of Asia and the Far East 1953 (Thailand: agriculture about 60% of national income): https://www.un-ilibrary.org/economic-and-social-development/economic-and-social-survey-of-asia-and-the-far-east-1953_783b1075-en
- [T3] Porphant Ouyyanont, Southeast Asian Studies 36(1), 1998 (Chinese role in Bangkok non-farm occupations): https://kyoto-seas.org/pdf/36/1/360104.pdf
- [T4] J. C. Ingram, Economic Change in Thailand 1850-1970 (Stanford, 1971), Table XVI p. 192, not consulted directly: https://newmandala.org/from-the-archive-table-xvi-from-ingram-1971
- GK: general historical knowledge, not checked against a source in this session.
