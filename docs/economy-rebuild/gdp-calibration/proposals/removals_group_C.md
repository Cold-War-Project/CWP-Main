# Group C: proposed removals of single-level 1946 entries

For the lead developer to check (decision 2026-11-24). Nothing here is applied yet.

**How the list was made.** These tags are above 1.5× their Maddison GDP even after their buildings were scaled down to the 0.2 floor. Only single-level entries of a productive building can go; farms, plantations, mines, logging, fishing and oil are never listed, nor government, military or infrastructure. Entries are taken in order of how unlikely they are in a poor 1946 economy (arms, then high technology, heavy industry, metropolitan services, light industry, power), highest value first, and the list for a tag stops once it is at or below 1.2× target.

**How to approve.** Strike any row you want kept (or tell Claude which). Approved rows go to `removals.csv` and `build_history.py` applies them. If Burma's rows are approved, its subsistence modifier drops from ×9 (−45%) to ×6 (−30%), because the removals do part of the job.

**Total:** 164 entries in 10 tags.

## MYM (Burma): 1.5× → 1.32× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_SHAN_STATES | `building_explosives_industry` | arms | 1.5 |
| STATE_TENASSERIM | `building_small_arms_manufactories` | arms | 1.49 |
| STATE_SHAN_STATES | `building_small_arms_manufactories` | arms | 1.48 |
| STATE_PEGU | `building_munitions_plants` | arms | 1.48 |
| STATE_TENASSERIM | `building_shipyard` | heavy industry | 1.47 |
| STATE_TENASSERIM | `building_steelworks` | heavy industry | 1.46 |
| STATE_MANDALAY | `building_oil_refineries` | heavy industry | 1.46 |
| STATE_TENASSERIM | `building_banks` | metropolitan services | 1.45 |
| STATE_SHAN_STATES | `building_banks` | metropolitan services | 1.43 |
| STATE_MANDALAY | `building_banks` | metropolitan services | 1.42 |
| STATE_PEGU | `building_banks` | metropolitan services | 1.4 |
| STATE_TENASSERIM | `building_paper_manufactories` | light industry | 1.39 |
| STATE_ARAKAN | `building_textile_manufactories` | light industry | 1.38 |
| STATE_SHAN_STATES | `building_textile_manufactories` | light industry | 1.37 |
| STATE_MANDALAY | `building_textile_manufactories` | light industry | 1.36 |
| STATE_KACHIN | `building_tool_manufactories` | light industry | 1.36 |
| STATE_SHAN_STATES | `building_tool_manufactories` | light industry | 1.35 |
| STATE_PEGU | `building_tool_manufactories` | light industry | 1.35 |
| STATE_SHAN_STATES | `building_combustion_plant` | power | 1.34 |
| STATE_MANDALAY | `building_combustion_plant` | power | 1.33 |
| STATE_PEGU | `building_combustion_plant` | power | 1.32 |

## TNZ (Tanzania): 1.85× → 1.52× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_LINDI | `building_small_arms_manufactories` | arms | 1.83 |
| STATE_ZANZIBAR | `building_motor_industry` | heavy industry | 1.81 |
| STATE_LINDI | `building_oil_refineries` | heavy industry | 1.81 |
| STATE_ZANZIBAR | `building_oil_refineries` | heavy industry | 1.8 |
| STATE_LINDI | `building_banks` | metropolitan services | 1.77 |
| STATE_ZANZIBAR | `building_hotels` | metropolitan services | 1.74 |
| STATE_TANGANYIKA | `building_hotels` | metropolitan services | 1.71 |
| STATE_LINDI | `building_telecommunications` | metropolitan services | 1.68 |
| STATE_LINDI | `building_paper_manufactories` | light industry | 1.65 |
| STATE_ZANZIBAR | `building_textile_manufactories` | light industry | 1.63 |
| STATE_TANGANYIKA | `building_textile_manufactories` | light industry | 1.61 |
| STATE_LINDI | `building_furniture_manufactories` | light industry | 1.6 |
| STATE_ZANZIBAR | `building_furniture_manufactories` | light industry | 1.59 |
| STATE_TANGANYIKA | `building_furniture_manufactories` | light industry | 1.58 |
| STATE_LINDI | `building_tool_manufactories` | light industry | 1.57 |
| STATE_TANGANYIKA | `building_tool_manufactories` | light industry | 1.57 |
| STATE_ZANZIBAR | `building_tool_manufactories` | light industry | 1.56 |
| STATE_LINDI | `building_combustion_plant` | power | 1.54 |
| STATE_TANGANYIKA | `building_combustion_plant` | power | 1.52 |

## EQA (United States of Latin Africa): 1.57× → 1.19× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_CHAD | `building_explosives_industry` | arms | 1.56 |
| STATE_UBANGI_SHARI | `building_explosives_industry` | arms | 1.55 |
| STATE_CHAD | `building_small_arms_manufactories` | arms | 1.54 |
| STATE_WADDAI | `building_small_arms_manufactories` | arms | 1.53 |
| STATE_UBANGI_SHARI | `building_small_arms_manufactories` | arms | 1.52 |
| STATE_CHAD | `building_pharmaceutical_industry` | high technology | 1.5 |
| STATE_GABON | `building_shipyard` | heavy industry | 1.48 |
| STATE_UBANGI_SHARI | `building_motor_industry` | heavy industry | 1.46 |
| STATE_UBANGI_SHARI | `building_steelworks` | heavy industry | 1.45 |
| STATE_CHAD | `building_chemical_plants` | heavy industry | 1.44 |
| STATE_GABON | `building_chemical_plants` | heavy industry | 1.44 |
| STATE_CHAD | `building_oil_refineries` | heavy industry | 1.43 |
| STATE_GABON | `building_oil_refineries` | heavy industry | 1.43 |
| STATE_CHAD | `building_banks` | metropolitan services | 1.4 |
| STATE_WADDAI | `building_banks` | metropolitan services | 1.38 |
| STATE_UBANGI_SHARI | `building_banks` | metropolitan services | 1.35 |
| STATE_CONGO | `building_banks` | metropolitan services | 1.33 |
| STATE_GABON | `building_banks` | metropolitan services | 1.3 |
| STATE_WADDAI | `building_hotels` | metropolitan services | 1.28 |
| STATE_UBANGI_SHARI | `building_hotels` | metropolitan services | 1.25 |
| STATE_CONGO | `building_hotels` | metropolitan services | 1.23 |
| STATE_CHAD | `building_media_industry` | metropolitan services | 1.21 |
| STATE_CHAD | `building_telecommunications` | metropolitan services | 1.19 |

## DLA (Duala (North Cameroon)): 1.84× → 1.17× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_SOUTH_CAMEROON | `building_small_arms_manufactories` | arms | 1.8 |
| STATE_SOUTH_CAMEROON | `building_explosives_industry` | arms | 1.79 |
| STATE_NORTH_CAMEROON | `building_small_arms_manufactories` | arms | 1.77 |
| STATE_NORTH_CAMEROON | `building_munitions_plants` | arms | 1.77 |
| STATE_SOUTH_CAMEROON | `building_munitions_plants` | arms | 1.77 |
| STATE_WADDAI | `building_pharmaceutical_industry` | high technology | 1.74 |
| STATE_WADDAI | `building_shipyard` | heavy industry | 1.71 |
| STATE_SOUTH_CAMEROON | `building_shipyard` | heavy industry | 1.68 |
| STATE_WADDAI | `building_motor_industry` | heavy industry | 1.66 |
| STATE_SOUTH_CAMEROON | `building_motor_industry` | heavy industry | 1.63 |
| STATE_SOUTH_CAMEROON | `building_steelworks` | heavy industry | 1.62 |
| STATE_WADDAI | `building_chemical_plants` | heavy industry | 1.61 |
| STATE_WADDAI | `building_oil_refineries` | heavy industry | 1.61 |
| STATE_NORTH_CAMEROON | `building_oil_refineries` | heavy industry | 1.6 |
| STATE_SOUTH_CAMEROON | `building_oil_refineries` | heavy industry | 1.6 |
| STATE_WADDAI | `building_banks` | metropolitan services | 1.56 |
| STATE_NORTH_CAMEROON | `building_banks` | metropolitan services | 1.52 |
| STATE_SOUTH_CAMEROON | `building_banks` | metropolitan services | 1.48 |
| STATE_WADDAI | `building_hotels` | metropolitan services | 1.45 |
| STATE_NORTH_CAMEROON | `building_hotels` | metropolitan services | 1.42 |
| STATE_SOUTH_CAMEROON | `building_hotels` | metropolitan services | 1.38 |
| STATE_WADDAI | `building_media_industry` | metropolitan services | 1.35 |
| STATE_WADDAI | `building_telecommunications` | metropolitan services | 1.32 |
| STATE_NORTH_CAMEROON | `building_media_industry` | metropolitan services | 1.29 |
| STATE_NORTH_CAMEROON | `building_telecommunications` | metropolitan services | 1.26 |
| STATE_SOUTH_CAMEROON | `building_media_industry` | metropolitan services | 1.23 |
| STATE_SOUTH_CAMEROON | `building_telecommunications` | metropolitan services | 1.2 |
| STATE_SOUTH_CAMEROON | `building_glassworks` | light industry | 1.17 |

## MTB (Zimbabwe): 1.59× → 1.19× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_ZAMBEZI | `building_small_arms_manufactories` | arms | 1.54 |
| STATE_ZAMBEZI | `building_explosives_industry` | arms | 1.51 |
| STATE_ZAMBEZI | `building_pharmaceutical_industry` | high technology | 1.46 |
| STATE_ZAMBEZI | `building_motor_industry` | heavy industry | 1.42 |
| STATE_ZAMBEZI | `building_steelworks` | heavy industry | 1.4 |
| STATE_ZAMBEZI | `building_chemical_plants` | heavy industry | 1.38 |
| STATE_ZAMBEZI | `building_banks` | metropolitan services | 1.32 |
| STATE_ZAMBEZI | `building_telecommunications` | metropolitan services | 1.27 |
| STATE_ZAMBEZI | `building_paper_manufactories` | light industry | 1.19 |

## PPN (Papua New Guinea): 2.01× → 1.38× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_EASTERN_NEW_GUINEA | `building_small_arms_manufactories` | arms | 1.99 |
| STATE_BOUGAINVILLE | `building_small_arms_manufactories` | arms | 1.96 |
| STATE_BOUGAINVILLE | `building_munitions_plants` | arms | 1.95 |
| STATE_BOUGAINVILLE | `building_shipyard` | heavy industry | 1.91 |
| STATE_EASTERN_NEW_GUINEA | `building_oil_refineries` | heavy industry | 1.9 |
| STATE_BOUGAINVILLE | `building_oil_refineries` | heavy industry | 1.89 |
| STATE_EASTERN_NEW_GUINEA | `building_banks` | metropolitan services | 1.82 |
| STATE_BOUGAINVILLE | `building_banks` | metropolitan services | 1.75 |
| STATE_EASTERN_NEW_GUINEA | `building_hotels` | metropolitan services | 1.7 |
| STATE_BOUGAINVILLE | `building_hotels` | metropolitan services | 1.64 |
| STATE_EASTERN_NEW_GUINEA | `building_paper_manufactories` | light industry | 1.56 |
| STATE_EASTERN_NEW_GUINEA | `building_textile_manufactories` | light industry | 1.52 |
| STATE_EASTERN_NEW_GUINEA | `building_furniture_manufactories` | light industry | 1.5 |
| STATE_BOUGAINVILLE | `building_furniture_manufactories` | light industry | 1.48 |
| STATE_BOUGAINVILLE | `building_tool_manufactories` | light industry | 1.47 |
| STATE_EASTERN_NEW_GUINEA | `building_combustion_plant` | power | 1.43 |
| STATE_BOUGAINVILLE | `building_combustion_plant` | power | 1.38 |

## ERI (Eritrea): 2.93× → 0.97× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_ERITREA | `building_tank_factory` | arms | 2.49 |
| STATE_ERITREA | `building_explosives_industry` | arms | 2.38 |
| STATE_ERITREA | `building_small_arms_manufactories` | arms | 2.27 |
| STATE_ERITREA | `building_munitions_plants` | arms | 2.25 |
| STATE_ERITREA | `building_pharmaceutical_industry` | high technology | 2.01 |
| STATE_ERITREA | `building_shipyard` | heavy industry | 1.77 |
| STATE_ERITREA | `building_motor_industry` | heavy industry | 1.56 |
| STATE_ERITREA | `building_steelworks` | heavy industry | 1.44 |
| STATE_ERITREA | `building_chemical_plants` | heavy industry | 1.35 |
| STATE_ERITREA | `building_oil_refineries` | heavy industry | 1.31 |
| STATE_ERITREA | `building_banks` | metropolitan services | 0.97 |

## FEZ (Fezzan): 5.25× → 1.49× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_TRIPOLI | `building_explosives_industry` | arms | 5.18 |
| STATE_TRIPOLI | `building_small_arms_manufactories` | arms | 5.11 |
| STATE_LIBYAN_DESERT | `building_small_arms_manufactories` | arms | 5.04 |
| STATE_TRIPOLI | `building_munitions_plants` | arms | 5.07 |
| STATE_LIBYAN_DESERT | `building_munitions_plants` | arms | 5.1 |
| STATE_LIBYAN_DESERT | `building_pharmaceutical_industry` | high technology | 4.87 |
| STATE_TRIPOLI | `building_shipyard` | heavy industry | 4.73 |
| STATE_LIBYAN_DESERT | `building_shipyard` | heavy industry | 4.47 |
| STATE_TRIPOLI | `building_motor_industry` | heavy industry | 4.23 |
| STATE_LIBYAN_DESERT | `building_steelworks` | heavy industry | 4.1 |
| STATE_TRIPOLI | `building_chemical_plants` | heavy industry | 4.0 |
| STATE_LIBYAN_DESERT | `building_oil_refineries` | heavy industry | 3.95 |
| STATE_TRIPOLI | `building_banks` | metropolitan services | 3.56 |
| STATE_TRIPOLI | `building_hotels` | metropolitan services | 3.22 |
| STATE_LIBYAN_DESERT | `building_media_industry` | metropolitan services | 2.9 |
| STATE_LIBYAN_DESERT | `building_telecommunications` | metropolitan services | 2.59 |
| STATE_TRIPOLI | `building_glassworks` | light industry | 2.23 |
| STATE_LIBYAN_DESERT | `building_textile_manufactories` | light industry | 2.0 |
| STATE_TRIPOLI | `building_furniture_manufactories` | light industry | 1.88 |
| STATE_LIBYAN_DESERT | `building_furniture_manufactories` | light industry | 1.76 |
| STATE_LIBYAN_DESERT | `building_tool_manufactories` | light industry | 1.72 |
| STATE_LIBYAN_DESERT | `building_combustion_plant` | power | 1.49 |

## SLL (Somaliland): 3.2× → 1.05× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_SOMALILAND | `building_explosives_industry` | arms | 3.07 |
| STATE_SOMALILAND | `building_small_arms_manufactories` | arms | 2.95 |
| STATE_SOMALILAND | `building_munitions_plants` | arms | 2.94 |
| STATE_SOMALILAND | `building_pharmaceutical_industry` | high technology | 2.63 |
| STATE_SOMALILAND | `building_shipyard` | heavy industry | 2.34 |
| STATE_SOMALILAND | `building_motor_industry` | heavy industry | 2.06 |
| STATE_SOMALILAND | `building_chemical_plants` | heavy industry | 1.95 |
| STATE_SOMALILAND | `building_oil_refineries` | heavy industry | 1.88 |
| STATE_SOMALILAND | `building_banks` | metropolitan services | 1.44 |
| STATE_SOMALILAND | `building_hotels` | metropolitan services | 1.05 |

## TSW (Tswana (Botswana)): 4.69× → 3.06× target

| state | building | category | GDP ratio after this row |
|---|---|---|---|
| STATE_BOTSWANA | `building_hotels` | metropolitan services | 3.94 |
| STATE_BOTSWANA | `building_textile_manufactories` | light industry | 3.41 |
| STATE_BOTSWANA | `building_furniture_manufactories` | light industry | 3.14 |
| STATE_BOTSWANA | `building_tool_manufactories` | light industry | 3.06 |
