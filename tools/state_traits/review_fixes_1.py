# One-off pass applying the independent review of 2 Dec 2026 to spec.json (kept for the record).
import json,collections
P='tools/state_traits/spec.json'
d=json.load(open(P));T=d['traits'];A=d['assign']
def unassign(t,states):
  for s in states:
    if t in A.get(s,[]): A[s].remove(t)
# 1. One technology_modifier per trait (vanilla only ever uses one): merge later gates into the first.
for k,t in T.items():
  tms=t.get('tech_modifiers',[])
  if len(tms)>1 and k not in ('state_trait_malaria','state_trait_severe_malaria'):
    m=collections.Counter()
    for tm in tms:
      for x,v in tm['modifier'].items(): m[x]=round(m[x]+v,3)
    t['tech_modifiers']=[{'techs':tms[0]['techs'],'modifier':dict(m)}]
# malaria: DDT era ends the trait (disabling_technologies, as vanilla does), chloroquine halves it
T['state_trait_malaria'].update(modifier={'state_mortality_mult':0.1},tech_modifiers=[{'techs':['medical_science'],'modifier':{'state_mortality_mult':-0.05}}],disabling_technologies=['chemical_synthesis'])
T['state_trait_severe_malaria'].update(modifier={'state_mortality_mult':0.15},tech_modifiers=[{'techs':['chemical_synthesis'],'modifier':{'state_mortality_mult':-0.1}}],disabling_technologies=['advanced_chemical_synthesis'])
# 2. Tsunami harvest condition is disabled in the game: drop the modifier
for t in T.values():
  t['modifier'].pop('state_harvest_condition_tsunami_impact_mult',None)
T['state_trait_aleutian_trench']  # stays: earthquake
# Hazard-only traits on states the hazard trigger excludes do nothing there
unassign('state_trait_hellenic_arc',['STATE_CRETE','STATE_IONIAN_ISLANDS','STATE_THESSALIA'])
unassign('state_trait_vrancea_zone',['STATE_MOLDAVIA','STATE_WALLACHIA'])
unassign('state_trait_tangshan_fault',['STATE_BEIJING','STATE_ZHILI'])
unassign('state_trait_north_anatolian_fault',['STATE_EASTERN_THRACE'])
# 3. Philippines JE awards these harbors as an outcome
unassign('state_trait_port_of_iloilo',['STATE_VISAYAS']); unassign('state_trait_port_of_davao',['STATE_MINDANAO'])
# 4. Wrong resource or geography
T['state_trait_krishna_godavari_basin']['tech_modifiers']=[{'techs':['offshore_extraction'],'modifier':{'building_natural_gas_well_throughput_add':0.2}}]
T['state_trait_bombay_high']['modifier']={}
T['state_trait_bombay_high']['tech_modifiers']=[{'techs':['offshore_extraction'],'modifier':{'building_oil_rig_throughput_add':0.2}}]
unassign('state_trait_volcanic_soil',['STATE_HAITI','STATE_SANTO_DOMINGO','STATE_CAPE_VERDE'])
unassign('state_trait_north_sea_basin',['STATE_NORTHERN_NORWAY'])
T['state_trait_haltenbanken']=dict(T['state_trait_north_sea_basin'],name='Haltenbanken')
A['STATE_NORTHERN_NORWAY'].append('state_trait_haltenbanken')
unassign('state_trait_sui_gas_field',['STATE_SINDH']); del T['state_trait_sui_gas_field']
unassign('state_trait_hassi_messaoud',['STATE_CONSTANTINE'])
unassign('state_trait_appalachian_coal',['STATE_NORTH_CAROLINA'])
unassign('state_trait_pontus',['STATE_KASTAMONU'])
A['STATE_ILLINOIS'].append('state_trait_great_lakes')
for k in ('state_trait_inorganic_synthesis',): pass
# rare earths: one gate (inorganic_synthesis)
for k,t in T.items():
  for tm in t.get('tech_modifiers',[]):
    if any('rare_earth' in x for x in tm['modifier']) and tm['techs']!=['inorganic_synthesis']: tm['techs']=['inorganic_synthesis']
# 5. A named harbor replaces the generic one
named={k for k,t in T.items() if t.get('group')=='harbor' and k!='state_trait_natural_harbors'}
for s,v in A.items():
  if 'state_trait_natural_harbors' in v and named & set(v): v.remove('state_trait_natural_harbors')
# 6. Names
for k,n in {'state_trait_edo_bay':'Tokyo Bay','state_trait_irrwaddy_delta':'Irrawaddy Delta','state_trait_kaiping_coalfield':'Kailuan Coalfield','state_trait_quang_yen_coalfield':'Hon Gai Coalfield','state_trait_russian_forest':'Russian Forests','state_trait_sevastopol_bay':'Sevastopol Bay','state_trait_st_lawrence_river':'St. Lawrence River','state_trait_trondhjemsfjorden':'Trondheimsfjorden'}.items(): T[k]['name']=n
# 7. Drop pairs where every modifier targets a building the state cannot have
S=json.load(open('/dev/stdin'))
have={s['state']:set(s['capped'])|{r['type'] for r in s['resources']}|{'building_'+c for c in s['crops']}|({'building_port','building_shipyard'} if s['coastal'] else set()) for s in S}
resb=set().union(*have.values())
def live(k,s):
  t=T[k]; mods=dict(t.get('modifier',{}))
  for tm in t.get('tech_modifiers',[]): mods.update(tm['modifier'])
  for m in mods:
    b=next((b for b in resb if m.startswith(b+'_')),None)
    if b is None or b in have[s]: return True
  return False
dropped=[]
for s,v in A.items():
  for k in list(v):
    if not live(k,s): v.remove(k); dropped.append((s,k))
print('dropped inert pairs',dropped)
used={k for v in A.values() for k in v}
json.dump(d,open(P,'w'),indent=1,ensure_ascii=False)
print('empty states',[s for s,v in A.items() if not v])
