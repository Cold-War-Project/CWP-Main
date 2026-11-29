# 1946 service laws and day-one public services (phase 12, 2026-11-29)

The user asked (2026-11-29) that states not start 1946 at 0 for healthcare, education and public security, but at the
value that suits each state, and approved researching the 1946 service laws and applying the recommended changes.

## 1. Two zeros, two fixes

1. **The first month.** The monthly state pass sets coverage, funding step, reach and the outcome modifiers; until the
   first monthly pulse every state read 0 and had none. Fix: `cwp_econ_start_services` (on `on_game_started`, after the
   opening funding) gives every state its start values and runs the outcomes once (`cwp_econ_day_one_state`):
   - coverage = min(1, provider levels x output per level x staffing / demand), demand as `gen_providers` sizes it
     (Urban Center levels from the frozen measurement x funding input x opening step + other demand);
   - staffing, measured in the third observer run (February 1946, `fit_services.py --supply-out`, then
     `gen_start_services.py --measure`): hospitals 0.904 (647 states), schools 0.861 (694), police stations 0.993 (672);
   - step = the opening step of the 1946 law; reach from the Urban Center level x 100 (X / levels in that run: 99.6 in
     Bac Ky, 104 in the Home Counties).
   The start values are read once and removed; the first monthly pass reads the market and smooths each outcome from
   them (25% a month) instead of starting unsmoothed [default: C5's unsmoothed first month now applies on 1 January].
   Generator `tools/gen_start_services.py`; rerun after the chain or a 1946 law changes.
2. **States that really had none.** In the run, 126 states (309M people) had no healthcare, 79 (226M) no education, 98
   (572M) no public security a month in, because 58 countries started on No Health System, No Schools or No Police.
   Most were historically wrong. The research (below) replaced them in 52 country files (`activate_law` lines,
   commented); a law check over every country's 1946 law set finds 0 conflicts (8 before: DAI, IDS, KUR, XIN held No
   Schools with Compulsory Primary School, which the engine refuses).

After the chain rerun on the new laws: hospitals 6,899 -> 7,258 levels, schools 10,219 -> 10,699, police stations
6,411 -> 6,748. States starting at 0: healthcare 1, education 18, public security 3 of the 763 states with providers
(the 18 are the countries that can only hold No Schools, section 3); with the 15 states without any provider, about
16 / 33 / 18 of 778. Day one runs only on states with start values and an Urban Center that reads above 0 on 1 January
(review 2026-11-29); the others keep the unsmoothed first monthly pass at the market's reading, as before.

## 2. The laws applied

Sources are English Wikipedia articles of the title given unless noted; certainty: c certain, p probable, u uncertain.
H healthcare, E education, P police. Unchanged areas are not listed.

| Tag | Country | H | E | P | Sources and certainty |
|---|---|---|---|---|---|
| HND | British India | Charitable (c) | Mixed (c) | Dedicated (c; law choice p) | Bhore Committee; Education in British India; Indian Police Service, Police Act 1861 |
| ROC | Nationalist China | Charitable (c) | Mixed (p) | | National Health Administration (Modern Asian Studies, "Health and Nationalist Reconstruction"); Education in the Republic of China |
| PRC | Communist base areas | Charitable (u) | Public (u; Religious barred by state atheism) | Militarized (p) | Norman Bethune; Yan'an Soviet; Ministry of Public Security (China) |
| IDS | Indonesia | Charitable (p) | Mixed (p; forced by the school-law clash) | | Health in Indonesia; Education in the Dutch East Indies |
| SOK | Nigeria | Charitable (c) | | | Health in Nigeria |
| THA | Thailand | Charitable (c) | Mixed (c; Public barred by state religion) | | Ministry of Public Health (Thailand); Education in Thailand |
| EGY | Egypt | Charitable (p) | Mixed (c) | | Health in Egypt; Education in Egypt |
| ETH | Ethiopia | Charitable (p) | | Dedicated (c) | Health in Ethiopia; Law enforcement in Ethiopia (Proclamation 4/1942) |
| MYM | Burma | Charitable (p) | Mixed (c) | Dedicated (c) | Health in Myanmar; Education in Myanmar; Myanmar Police Force |
| PER | Iran | Charitable (p) | Mixed (c) | | Health care in Iran; Education in Iran |
| STK, NRK | Korea (south, north) | Charitable (p) | | | Health in South Korea; Health in North Korea |
| DAI | Vietnam (DRV) | Charitable (p) | Public (p; forced) | | Health in Vietnam; Education in Vietnam |
| SRI | Ceylon | Mixed (p) | Mixed (c) | Dedicated (c) | Health in Sri Lanka; C. W. W. Kannangara; Sri Lanka Police |
| AFH | Afghanistan | Charitable (u) | | Militarized (u) | Health in Afghanistan; Afghan National Police |
| NEP | Nepal | Charitable (p) | | | Bir Hospital |
| MOR | French Morocco | Charitable (p) | Religious (p) | | French protectorate in Morocco |
| MYY | Malaya | Charitable (p) | | | Malayan Union |
| IRQ | Iraq | Charitable (p) | Mixed (c) | | Health in Iraq; Education in Iraq |
| BUG | Uganda | Charitable (c) | | | Health in Uganda |
| VNZ | Venezuela | Charitable (c) | Mixed (p) | Militarized (p) | MSAS histories (saber.ucv.ve); Education in Venezuela; Venezuelan National Guard |
| RWD | Ruanda-Urundi | Charitable (p) | | | Ruanda-Urundi |
| SYR | Syria | Charitable (p) | Mixed (c) | | Health in Syria; Education in Syria |
| TUN | Tunisia | Charitable (p) | Mixed (p) | | French protectorate of Tunisia |
| HAI | Haiti | Charitable (p) | Mixed (c) | Militarized (c) | Health in Haiti; Education in Haiti; Garde d'Haïti |
| ECU | Ecuador | Charitable (p) | Mixed (p) | Militarized (p) | Health in Ecuador; Education in Ecuador; National Police of Ecuador |
| BOL | Bolivia | Charitable (p) | Mixed (p) | Militarized (p) | Health in Bolivia; Education in Bolivia; Bolivian Police |
| NEJ | Saudi Arabia | Charitable (p) | | Local (p) | Saudipedia "Timeline of the Ministry of Interior"; General Directorate of Public Security |
| GUA | Guatemala | Charitable (c) | Mixed (p) | Dedicated (p) | Guatemalan Institute of Social Security; Juan José Arévalo; National Police of Guatemala |
| ADE | Aden | Charitable (p) | | | Colony of Aden |
| DCR | Dominican Republic | Charitable (p) | Mixed (p) | Dedicated (p) | Health / Education in the Dominican Republic; National Police (Dominican Republic) |
| ELS | El Salvador | Charitable (p) | Mixed (p) | Militarized (c) | Health / Education in El Salvador; National Guard (El Salvador) |
| XIN | East Turkestan (Ili) | Charitable (u) | Mixed (u; forced) | | Second East Turkestan Republic |
| HON | Honduras | Charitable (p) | Mixed (p) | Militarized (p) | Health / Education in Honduras; Honduran National Police |
| AZR | Azerbaijan People's Government | Charitable (u) | | | Azerbaijan People's Government |
| ZZB | Zanzibar | Charitable (p) | | | Sultanate of Zanzibar |
| ALB | Albania | Public Health Insurance (u) | | | Healthcare in Albania |
| NIC | Nicaragua | Charitable (p) | Mixed (p) | Militarized (c) | Health / Education in Nicaragua; National Guard (Nicaragua) |
| LIB | Liberia | Charitable (p) | Religious (p) | Militarized (p) | Health / Education in Liberia; Armed Forces of Liberia |
| MGL | Mongolia | Public Health Insurance (p) | | | Health in Mongolia |
| PNM | Panama | Mixed (u) | | | Caja de Seguro Social (Panama) |
| BST, TSW, ESW | Basutoland, Bechuanaland, Swaziland | Charitable (p) | | | Basutoland; Bechuanaland Protectorate; Swaziland Protectorate |
| KUR | Kurdistan (Mahabad) | | Mixed (u; forced) | | Republic of Mahabad |
| SLL | British Somaliland | Charitable (p) | | | British Somaliland |
| OMA | Muscat and Oman | Charitable (c) | | | Health in Oman |
| EOT | Transjordan | Charitable (p) | Mixed (p) | | Emirate of Transjordan |
| KUW | Kuwait | Charitable (p) | | Local (p) | Health in Kuwait; Kuwait Police |
| BHN | Bahrain | Charitable (p) | | Local (c) | Health in Bahrain; openDemocracy, "History of British involvement in Bahrain's internal security" |
| FEZ | Fezzan | Charitable (u) | Religious (u) | | Fezzan |
| BRU | Brunei | Charitable (p) | | Local (c) | Brunei (British protectorate); Royal Brunei Police Force |

Kept on their No laws, historically right: Yemen, Tibet, Bhutan, the Trucial States and Qatar (all three); Nepal (E, P);
Oman (E, P); the Maldives (all three; police uncertain); Kurdistan (H). Optional police upgrades the research named
for countries already on Local Police (Iran, Malaya, Tunisia, Transjordan) were not applied: they were not at 0.

**Unchecked facts.** Most rows rest on general histories recalled by the research agent, not fetched; it searched only
for the Bhore Committee, Nationalist China's health administration, Venezuela's MSAS and IVSS, Guatemala's IGSS, the
Maldives, Oman and Brunei police, Bahrain's police, Saudi public security and the Ethiopian and Afghan police. Uncertain
dates: Kuwait police 1938, Afghan gendarmerie 1938 or 1942, Saudi police directorate 1927, Ecuador's social insurance.
Judgement calls: charitable or mixed healthcare for Egypt, Iraq, Ceylon and Panama; local or dedicated police for India.

## 3. Not changed, for the user

- **The 14 countries of the Islamic absolute monarchy package** (ETH, AFH, NEP, NEJ, YEM, TIB, OMA, BHU, KUW, ABU, BHN,
  MLD, BRU, QAT) hold Serfdom and State Religion, which together leave No Schools as the only legal education law.
  Religious or mixed schools would be right for Ethiopia, Afghanistan, Saudi Arabia, Kuwait, Bahrain, Brunei and
  Tibet; that needs a change to the package's serfdom or state religion (another thread's content).
- **State Religion bars Public Schools**, so Mixed Schools is the nearest legal law for Ecuador, Venezuela, Thailand,
  Egypt and Iraq; Ecuador (church and state separated in 1906) arguably should not hold State Religion.
- **Fiscal cost.** At their opening steps the new laws cost each country 1-22% of its GDP in public services (weekly cost over weekly GDP, the game's GDP / 52)
  (India 8.9%; Bolivia 22.5%, Venezuela 20.3%, Liberia 19.6%, Ecuador 18.9% the highest), against a median of 6.7% for
  the countries already on such laws (Brazil 8.3%, Mexico 8.6%, Turkey 17.4%). The cost follows Urban Center levels,
  not income. See the fiscal finding in `PROGRESS.md` (third run): debt is the main brake on growth.
- These lines replace comments in other threads' country files ("1946 poor agrarian state: start without the
  institutions it historically lacked"); flag to the CWP2 owner with the school-law fix.
