import csv, collections
D = 'D:/claude/economy-rebuild/gdp-calibration/'
ents = set(l.strip() for l in open(D + 'maddison_entities_1950.txt', encoding='utf-8-sig') if l.strip())

TAG = {
'ITA':'Italy','ABU':'United Arab Emirates','BHN':'Bahrain','QAT':'Qatar','OMA':'Oman','IDS':'Indonesia','BRZ':'Brazil',
'TUR':'Turkey','HND':'India','RUS':'Russia','USA':'United States','FIN':'Finland','ALB':'Albania','CAN':'Canada','POR':'Portugal',
'SYR':'Syria','FRA':'France','PRG':'Paraguay','ARG':'Argentina','ROC':'China','SPA':'Spain','ETH':'Ethiopia','DDR':'Germany',
'VNM':'Vietnam','CLM':'Colombia','CHL':'Chile','PEU':'Peru','GRE':'Greece','AUS':'Austria','MYM':'Myanmar','AOZ':'Germany',
'FOZ':'Germany','BOZ':'Germany','IRQ':'Iraq','GBR':'United Kingdom','KUW':'Kuwait','CNG':'Democratic Republic of Congo',
'PRC':'China','SOK':'Nigeria','SDN':'Sudan (former)','CZH':'Czechoslovakia','VNZ':'Venezuela','YUG':'Yugoslavia',
'TSW':'Botswana','NAM':'Namibia','POL':'Poland','ROM':'Romania','BUL':'Bulgaria','STK':'South Korea','SAF':'South Africa',
'NET':'Netherlands','CUB':'Cuba','AFH':'Afghanistan','HUN':'Hungary','SRI':'Sri Lanka','EQA':'Chad','JAP':'Japan',
'OVM':'Angola','IRE':'Ireland','COS':'Costa Rica','WAU':'Mali','XIN':'China','BHU':'Nepal','TIB':'China','PPN':'Indonesia',
'AST':'Australia','NOR':'Norway','DEN':'Denmark','SWI':'Switzerland','ECU':'Ecuador','EGY':'Egypt','ERI':'Ethiopia',
'DJI':'Djibouti','PER':'Iran','MOR':'Morocco','BEL':'Belgium','GLC':'Ghana','SWE':'Sweden','MAO':'Hong Kong',
'GNB':'Guinea-Bissau','NEJ':'Saudi Arabia','EOT':'Jordan','HAI':'Haiti','HON':'Honduras','ICL':'Iceland','KKY':'Kenya',
'BMB':'Malawi','LZO':'Zambia','LEB':'Lebanon','LIB':'Liberia','LBY':'Libya','FEZ':'Libya','MKU':'Mozambique',
'PHI':'Philippines','MLT':'Malta','MEX':'Mexico','MGS':'Madagascar','NRK':'South Korea','NEP':'Nepal','NIC':'Nicaragua',
'NZL':'New Zealand','MYY':'Malaysia','BRU':'Malaysia','DLA':'Cameroon','PAL':'Israel','PNM':'Panama',
'URU':'Uruguay','THA':'Thailand','DCR':'Dominican Republic','ELS':'El Salvador','SIL':'Sierra Leone','SML':'Ethiopia',
'SLL':'Ethiopia','AZR':'Iran','RWD':'Rwanda','TNZ':'Tanzania','BOL':'Bolivia','EWE':'Togo','ESW':'Eswatini','BUG':'Uganda',
'MGL':'Mongolia','KUR':'Iran','LUX':'Luxembourg','WPP':'Indonesia','ADE':'Yemen','YEM':'Yemen','ZZB':'Tanzania',
'BST':'Lesotho','MTB':'Zimbabwe','DAI':'Vietnam','GUA':'Guatemala','GRN':'Iceland','NEW':'Canada','SGP':'Singapore',
'HKN':'Hong Kong','CYP':'Cyprus','GAM':'Gambia','TUN':'Tunisia','MLD':'Sri Lanka',
}
ST = {}
O = {}
def s(state, ent, conf='high', note=''):
    ST['STATE_' + state] = (ent, conf, note)
def o(state, tag, ent, conf='high', note=''):
    O[('STATE_' + state, tag)] = (ent, conf, note)

# Soviet non-RSFSR republics -> USSR
REP = {'Kazakh':'Kazakhstan','Armenian':'Armenia','Azerbaijan':'Azerbaijan','Georgian':'Georgia','Moldavian':'Moldova',
       'Belarusian':'Belarus','Ukrainian':'Ukraine','Latvian':'Latvia','Lithuanian':'Lithuania','Estonian':'Estonia',
       'Uzbek':'Uzbekistan','Kirghiz':'Kyrgyzstan','Tajik':'Tajikistan','Turkmen':'Turkmenistan'}
for st, rep in [('AKMOLINSK','Kazakh'),('AKTOBE','Kazakh'),('JETISY','Kazakh'),('SEMIRECHE','Kazakh'),('SYRDARYA','Kazakh'),('URALSK','Kazakh'),
 ('ARMENIA','Armenian'),('AZERBAIJAN','Azerbaijan'),('ELIZAVETPOL','Azerbaijan'),('GREATER_CAUCASUS','Georgian'),
 ('BESSARABIA','Moldavian'),('BREST','Belarusian'),('MINSK','Belarusian'),('MOGILEV','Belarusian'),('VITEBSK','Belarusian'),
 ('CHERNIHIV','Ukrainian'),('CHERSON','Ukrainian'),('CRIMEA','Ukrainian'),('EAST_GALICIA','Ukrainian'),('KHARKOV','Ukrainian'),
 ('KIEV','Ukrainian'),('RUTHENIA','Ukrainian'),('TAURIDA','Ukrainian'),('VOLHYNIA','Ukrainian'),
 ('COURLAND','Latvian'),('RIGA','Latvian'),('LITHUANIA','Lithuanian'),('VILNIUS','Lithuanian'),('TALINN','Estonian'),('TARTU','Estonian'),
 ('FERGANA','Uzbek'),('UZBEKIA','Uzbek'),('KHIVA','Uzbek'),('KIRGHIZIA','Kirghiz'),('TAJIKISTAN','Tajik'),('TURKMENIA','Turkmen'),('MERZ','Turkmen')]:
    s(st, 'USSR', 'medium', '%s today; no %s entity in the 1950 list, USSR used' % (REP[rep], REP[rep]))
s('KHIVA', 'USSR', 'medium', 'Uzbekistan/Kazakhstan today (Khorezm, Karakalpakstan, Mangyshlak); no entity, USSR used')
s('CRIMEA', 'USSR', 'medium', 'Ukraine today (part of RSFSR until 1954); USSR used')
o('BUKOVINA','RUS','USSR','medium','Northern Bukovina, Ukraine today; USSR used')
o('KARS','RUS','USSR','medium','Soviet-held part (Georgian pops): Georgia today; USSR used')
o('TAJIKISTAN','AFH','Afghanistan','medium','Afghan border districts in this state')
o('EAST_PRUSSIA','RUS','Russia','medium','Kaliningrad area (Lithuanian pops suggest Klaipeda, Lithuania today, is included)')
o('EAST_PRUSSIA','POL','Poland')
o('OULU','RUS','Russia','high','Petsamo')
o('WEST_KARELIA','FIN','Finland','medium','Finnish-held remnant of the state')
s('TOBOLSK','Russia','medium','hub Omsk; may include parts of northern Kazakhstan')
s('ALTAI','Russia','medium','may include parts of East Kazakhstan')
for st in ['NORTHERN_MANCHURIA','SOUTHERN_MANCHURIA','SHENGJING']:
    s(st, 'China', 'high', 'Soviet-occupied Manchuria in 1946; China today')
o('HINGGAN','RUS','China','medium','Soviet-held part of Inner Mongolia; China today')
s('FORMOSA','Taiwan')
o('RYUKYU_ISLANDS','USA','Japan','medium','Okinawa under US administration; Japan today; Okinawa was well below mainland Japan per head c.1950')
o('RYUKYU_ISLANDS','ROC','Japan','low','ROC-held part with mostly Cantonese-culture pops in mod history; Japanese territory today, exact islands unclear')
# Europe
o('NORTH_RHINE','BEL','Belgium','medium','Belgian-held part (Wallonian pops in mod history; Eupen-Malmedy/Liege border area)')
o('LOMBARDY','SWI','Switzerland','high','Ticino')
o('ISTRIA','YUG','Yugoslavia','high','Slovenia/Croatia today; Yugoslavia entity')
o('TRANSDANUBIA','YUG','Yugoslavia','high','Prekmurje/Medjimurje; Yugoslavia entity')
o('TRANSDANUBIA','AUS','Austria','high','Burgenland')
o('SCHLESWIG_HOLSTEIN','DEN','Denmark','high','North Schleswig')
o('ULSTER','IRE','Ireland','high','border counties')
o('BRANDENBURG','POL','Poland','high','east of the Oder')
o('LOWER_SILESIA','DDR','Germany','high','Gorlitz area west of the Neisse')
o('POMERANIA','DDR','Germany','high','Western Pomerania')
o('ICELAND','DEN','Iceland','medium','Danish-held part (Faroe Islands likely): no entity; Iceland used as comparable North Atlantic fishing economy')
s('GREENLAND','Iceland','low','Greenland: no entity; Denmark would overstate a subsistence economy, Iceland used as nearest North Atlantic comparator')
o('UPPER_ANDALUSIA','GBR','Malta','low','Gibraltar: no entity; Malta used as comparable British Mediterranean fortress colony')
o('HUDAVENDIGAR','GRE','Greece','high','Greek Aegean islands in this state')
o('DOBRUDJA','BUL','Bulgaria','high','Southern Dobruja')
# Middle East
o('ALEPPO','TUR','Turkey','high','Hatay')
o('DEIR_EZ_ZOR','IRQ','Iraq','medium','Iraqi part (north-west Iraq)')
o('HAIL','IRQ','Iraq','medium','Iraqi western desert/Euphrates districts in this state')
o('HAIL','EOT','Jordan','medium')
o('HAIL','SYR','Syria','medium')
o('HEDJAZ','EOT','Jordan','medium','Aqaba/Maan area')
s('PALESTINE','Israel','low','Mandate Palestine: about 1.2M Arab and 0.65M Jewish pops in mod history; Israel holds most of the area today. A population blend of Israel and Palestine would describe 1946 better')
o('YEMEN','ADE','Yemen','high','Aden and protectorate (South Yemen), Yemen today')
# South Asia
for st in ['BALUCHISTAN','PASHTUNISTAN','QUETTA','SINDH']:
    s(st, 'Pakistan')
s('PUNJAB','Pakistan','low','hub Lahore; about 17.6M Punjabi plus about 10M Kannauji/Awadhi/Nepali pops in mod history, so part of the state is probably Indian Punjab/Haryana/Himachal today')
s('EAST_BENGAL','Bangladesh')
s('KASHMIR','India','medium','mostly Indian-administered today; Pashtun pops suggest part is Pakistan-administered')
o('TIANSHAN','HND','India','low','Ladakh/Gilgit-Baltistan border tract: split India/Pakistan today, India used')
o('LHASA','HND','India','medium','Indian-held border tract (Tawang/Sikkim area)')
o('EASTERN_HIMALAYAS','HND','India','medium','Sikkim/Arunachal area')
o('EASTERN_HIMALAYAS','BHU','Nepal','low','Bhutan: no entity; Nepal used as comparable Himalayan neighbour')
o('PEGU','HND','India','low','Indian-held part of the state (probably Andaman Islands; pops are Telugu/Kannada in mod history)')
o('BOMBAY','POR','India','high','Goa/Daman/Diu')
o('CEYLON','MLD','Sri Lanka','low','Maldives: no entity; Sri Lanka used as nearest neighbour')
# SE / E Asia
s('CAMBODIA','Cambodia'); s('LAOS','Laos')
for st in ['CELEBES','EAST_BORNEO','MOLUCCAS','WEST_BORNEO','CENTRAL_JAVA','WEST_JAVA','EAST_JAVA','SUNDA_ISLANDS','WESTERN_NEW_GUINEA']:
    s(st, 'Indonesia')
o('EAST_JAVA','AST','Australia','low','probably Christmas/Cocos Islands (Australian today); tiny')
o('EAST_JAVA','SGP','Australia','low','probably Christmas/Cocos Islands, run from Singapore in 1946, Australian today; tiny')
o('SUNDA_ISLANDS','POR','Indonesia','low','Portuguese Timor (Timor-Leste): no entity; Indonesia used as neighbour')
o('NORTH_BORNEO','BRU','Malaysia','low','Brunei: no entity; Malaysia used as neighbour (Brunei oil economy probably higher per head)')
o('NORTH_BORNEO','MYY','Malaysia','high','Sabah/Sarawak')
o('TENASSERIM','MYY','Malaysia','high','northern Malay states')
o('GUANGDONG','MAO','Hong Kong','low','Macau: no entity; Hong Kong used as nearest comparable (Macau was poorer)')
o('SEOUL','NRK','South Korea','low','North Korean part (Kaesong area): no North Korea entity; South Korea used')
for st in ['PYONGYANG','SARIWON']:
    s(st, 'South Korea', 'low', 'North Korea: no entity in the 1950 list; South Korea used as nearest comparable')
# Pacific
MEL = 'no entity; Indonesia used as nearest comparable low-income neighbour'
s('EASTERN_NEW_GUINEA','Indonesia','low','Papua New Guinea: ' + MEL)
s('BOUGAINVILLE','Indonesia','low','Papua New Guinea (Bougainville): ' + MEL)
s('SOLOMON_ISLANDS','Indonesia','low','Solomon Islands: ' + MEL)
s('VANUATU','Indonesia','low','Vanuatu: ' + MEL)
s('FIJI','Mauritius','low','Fiji: no entity; Mauritius used as comparable sugar-plantation island colony')
s('KANAK','Mauritius','low','New Caledonia (France): no entity; France would overstate, Mauritius used as comparable island colony')
o('TAHITI','FRA','Mauritius','low','French Polynesia: no entity; France would overstate, Mauritius used as comparable island colony')
o('TAHITI','CHL','Chile','medium','Easter Island')
MIC = 'no entity; Philippines used as nearest comparable Pacific economy'
s('WEST_MICRONESIA','Philippines','low','Guam/Marianas/Carolines (US): ' + MIC + '. Pops are mostly Japanese culture in mod history; Japan would be the alternative')
s('EAST_MICRONESIA','Philippines','low','Marshall Islands/Kiribati area: ' + MIC)
s('NAURU','Philippines','low','Nauru: ' + MIC)
s('TONGA','Philippines','low','Tonga: ' + MIC)
s('SOUTH_ATLANTIC_ISLANDS','Argentina','low','Falkland Islands: no entity; Argentina used as neighbour')
o('SOUTH_ATLANTIC_ISLANDS','USA','Argentina','low','US-held part; pops copy the US Pacific template, real location unclear; Argentina used as neighbour; tiny')
# Indian Ocean
o('INDIAN_OCEAN_TERRITORY','GBR','Seychelles','medium','British Indian Ocean islands (Seychelles and dependencies)')
o('INDIAN_OCEAN_TERRITORY','FRA','Mauritius','low','Reunion/French islands (hub Saint-Denis): no entity; France would overstate, Mauritius used as neighbour')
# Caribbean / Atlantic
s('BAHAMAS','Barbados','low','Bahamas: no entity; Barbados used as comparable British Caribbean colony')
s('BERMUDA','Puerto Rico','low','Bermuda: no entity; Puerto Rico used as comparable higher-income Atlantic island (Bermuda probably richer still)')
s('JAMAICA','Jamaica')
s('PUERTO_RICO','Puerto Rico')
o('GUATEMALA','GBR','Jamaica','low','British Honduras (Belize): no entity; Jamaica used as comparable British Caribbean colony')
o('GUAYANA','GBR','Jamaica','low','British Guiana (Guyana): no entity; Jamaica used as comparable British Caribbean colony')
o('GUAYANA','NET','Jamaica','low','Surinam: no entity; Jamaica used as comparable Caribbean colony')
o('GUAYANA','FRA','Jamaica','low','French Guiana: no entity; France would overstate, Jamaica used as comparable Caribbean colony')
o('WEST_INDIES','GBR','Barbados','low','British West Indies (Trinidad, Barbados, Windwards, Leewards; island mix unclear): Barbados used as middle value; Trinidad and Tobago would be higher, Saint Lucia/Dominica lower')
o('WEST_INDIES','FRA','Barbados','low','Martinique/Guadeloupe: no entity; France would overstate, Barbados used as comparable neighbour')
o('WEST_INDIES','VNZ','Venezuela','high','Venezuelan islands')
o('WEST_INDIES','NET','Venezuela','low','Curacao/Aruba: no entity; Venezuela used as neighbour (oil-refining economy)')
o('WEST_INDIES','USA','Puerto Rico','low','US Virgin Islands: no entity; Puerto Rico used as neighbour')
o('NEWFOUNDLAND','FRA','Canada','low','Saint-Pierre and Miquelon (France): no entity; Canada used as neighbour')
o('NEWFOUNDLAND','NEW','Canada','high','Dominion of Newfoundland, Canada today')
# Africa
s('ALGIERS','Algeria'); s('CONSTANTINE','Algeria'); s('ORAN','Algeria')
s('EAST_SAHARA','Algeria','medium','hub Bordj Mokhtar; Saharan state may reach into Mali/Niger')
s('SAHARA','Algeria','medium','hub Adrar (Algeria)')
o('AL_RIF','SPA','Morocco','high','Spanish Morocco and Tangier')
o('INNER_MOROCCO','SPA','Morocco','high','Ifni/Cape Juby')
s('WEST_SAHARA','Morocco','medium','Western Sahara: disputed, no own entity; Morocco used (Mauritania is the alternative)')
s('CAPE_VERDE','Cape Verde')
for st, e in [('DAHOMEY','Benin'),('EASTERN_MALI','Mali'),('WESTERN_MALI','Mali'),('TIMBUKTU','Mali'),('GUINEA','Guinea'),('INNER_MAURITANIA','Mauritania'),
 ('MAURITANIA','Mauritania'),('IVORY_COAST',"Cote d'Ivoire"),('WINDWARD_COAST',"Cote d'Ivoire"),('NIGER','Niger'),('OUTER_HAUSALAND','Niger'),
 ('SENEGAL','Senegal'),('VOLTA','Burkina Faso'),('CHAD','Chad'),('CONGO','Congo'),('GABON','Gabon'),('UBANGI_SHARI','Central African Republic'),('WADDAI','Chad'),
 ('SOUTH_CAMEROON','Cameroon')]:
    s(st, e)
o('GUINEA','GNB','Guinea-Bissau'); o('SENEGAL','GAM','Gambia')
o('WADDAI','DLA','Cameroon','medium','northern Cameroon part of the state')
o('CONGO','OVM','Angola','high','Cabinda')
o('GABON','SPA','Equatorial Guinea','high','Rio Muni')
o('SOUTH_CAMEROON','SPA','Equatorial Guinea','high','Fernando Po (Bioko)')
o('SOUTH_CAMEROON','POR','Sao Tome and Principe','high')
o('TOGO','GLC','Ghana','high','British Togoland')
o('BOTSWANA','NAM','Namibia','medium','Caprivi strip area')
o('KAZEMBE','BMB','Malawi','medium','Nyasaland core held by BMB; Luba pops suggest part lies in Zambia/DRC')
o('MOCAMBIQUE','BMB','Malawi','medium','southern Nyasaland')
o('TANGANYIKA','RWD','Rwanda','medium','Ruanda-Urundi: Rwanda and Burundi today, Rwanda used (similar level; Burundi also in the list)')
o('ZANZIBAR','ZZB','Tanzania','high','Zanzibar')
s('ERITREA','Ethiopia','medium','Eritrea: no entity; Ethiopia used (federated with Ethiopia from 1952)')
o('ERITREA','DJI','Djibouti')
s('SOMALILAND','Ethiopia','low','Somalia/Somaliland: no entity; Ethiopia used as nearest comparable neighbour')
s('EQUATORIA','Sudan (former)','high','South Sudan today; former Sudan entity covers it')

rows = []
for r in csv.reader(open(D + 'states_input.csv', encoding='utf-8-sig')):
    if r[0] == 'state':
        continue
    st = r[0]
    for p in r[2].split():
        tag = p.split(':')[0]
        if (st, tag) in O: e, c, n = O[(st, tag)]
        elif st in ST: e, c, n = ST[st]
        else: e, c, n = TAG[tag], 'high', ''
        assert e in ents, (st, tag, e)
        rows.append([st, tag, e, c, n])
for k in list(O) + list(ST):
    pass
# Gulf sheikhdoms (decision 2026-11-24): Maddison's 1950 figures for Kuwait, Qatar and the UAE are oil-boom
# values (25,000-48,000 a head) that do not describe the pearling and trading economies of 1946.
GULF = {'ABU': ('Oman', 'medium', 'Trucial States 1946: pre-oil pearling economy; UAE 1950 figure is oil-era, Oman used'),
        'QAT': ('Oman', 'medium', 'Qatar 1946: pre-oil pearling economy; Qatar 1950 figure is oil-era, Oman used'),
        'KUW': ('Bahrain', 'medium', 'Kuwait 1946: oil exports only began mid-1946; Kuwait 1950 figure is oil-era, Bahrain (small trading port with early oil) used')}
for r in rows:
    if r[1] in GULF:
        r[2], r[3], r[4] = GULF[r[1]]
unused = [k for k in O if not any((r[0], r[1]) == k for r in rows)] + [k for k in ST if not any(r[0] == k for r in rows)]
print('unused keys:', unused)
with open(D + 'state_country.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['state', 'tag', 'entity', 'confidence', 'note'])
    w.writerows(rows)
print(len(rows), collections.Counter(r[3] for r in rows))
g = collections.defaultdict(list)
for st, tag, e, c, n in rows:
    if (st, tag) not in O and st not in ST:
        g[(tag, e)].append(st.replace('STATE_', ''))
for k, v in sorted(g.items()):
    print(k, ' '.join(v))
