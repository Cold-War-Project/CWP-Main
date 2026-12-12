# Writes common/state_traits, the traits lines of map_data/state_regions and the trait loc from spec.json.
# usage (from the repo root): python3 tools/state_traits/gen.py tools/state_traits/spec.json && python3 tools/state_traits/validate.py
import json,re,glob,os,sys,collections
V=os.path.expanduser('~/forge/vanilla/game')
def rd(f): return open(f,encoding='utf-8-sig').read()
def wr(f,t):
  os.makedirs(os.path.dirname(f),exist_ok=True)
  open(f,'w',encoding='utf-8-sig',newline='\n').write(t)
spec=json.load(open(sys.argv[1]))
T=spec['traits']; A=spec['assign']
# gates: the one place that names technologies. Traits name a gate; this maps it to the tech that unlocks it.
G=spec.get('gates',{})
def gate(x):
  if x not in G: raise SystemExit(f'gate {x} missing from gates')
  return G[x]
FILES=[os.path.basename(f) for f in sorted(glob.glob(V+'/common/state_traits/*.txt'))]
def fmt_mod(m,ind):
  return ''.join(f"{ind}{k} = {v}\n" for k,v in m.items())
def block(k,t):
  s=f"{k} = {{\n\ticon = \"gfx/interface/icons/state_trait_icons/{t['icon']}.dds\"\n"
  if t.get('required_techs_for_colonization'): s+=f"\trequired_techs_for_colonization = {{ {' '.join(map(gate,t['required_techs_for_colonization']))} }}\n"
  if t.get('disabling_technologies'): s+=f"\tdisabling_technologies = {{ {' '.join(map(gate,t['disabling_technologies']))} }}\n"
  if t.get("modifier"): s+="\n\tmodifier = {\n"+fmt_mod(t["modifier"],"\t\t")+"\t}\n"
  for tm in t.get('tech_modifiers',[]):
    s+=f"\n\ttechnology_modifier = {{\n\t\ttechnologies = {{ {' '.join(map(gate,tm['techs']))} }}\n\t\tmodifier = {{\n"+fmt_mod(tm['modifier'],'\t\t\t')+"\t\t}\n\t}\n"
  return s+"}\n"
HDR="# Cold War Project: same-name overwrite of the vanilla file. State traits rebuilt for 1946-2046 (docs/agents/areas/state-traits.md).\n"
byfile={f:[] for f in FILES}
for k,t in T.items():
  f=t.get('file','00_generic_traits.txt')
  if f not in byfile: raise SystemExit(f'bad file {f} for {k}')
  byfile[f].append(k)
for f,ks in byfile.items():
  body=HDR
  cur=None
  for k in ks:
    g=T[k].get('group')
    if g and g!=cur: body+=f"\n### {g}\n"; cur=g
    body+="\n"+block(k,T[k])
  wr('common/state_traits/'+f,body)
wr('common/state_traits/zz_vanilla_state_traits.txt',"# Cold War Project: every vanilla state trait file is overwritten by name in this folder, so no REPLACE: entries are needed here.\n")
# loc
vloc={}
for f in glob.glob(V+'/localization/english/**/*.yml',recursive=True):
  for m in re.finditer(r'^\s+([\w.]+):\d*\s+"(.*)"\s*$',rd(f),re.M): vloc[m.group(1)]=m.group(2)
new=[];rep=[]
for k,t in sorted(T.items()):
  if k in vloc:
    if vloc[k]!=t['name']: rep.append((k,t['name']))
  else: new.append((k,t['name']))
def locf(items): return "l_english:\n"+''.join(f' {k}: "{v}"\n' for k,v in items)
wr('localization/english/cwp/map/cwp_state_traits_l_english.yml',locf(new))
if rep: wr('localization/english/replace/map/cwp_state_traits_l_english.yml',locf(rep))

# ---- trim: each state's candidate list in spec["assign"] is cut to spec["trim"]["max_per_state"] (Jack, 11 Dec 2026:
# most states one or two traits, none with many, a few with none). The rule, in order:
# 1. "locked" traits stay (script hooks: vanilla's is_vulnerable_to_wildfires exempts states with these deserts).
# 2. If no locked trait was kept, the first pick is the state's best trait outside disease_priority and never_alone:
#    rows of family_order in order (a trait with only tech-gated modifiers, which does nothing at start, ranks after
#    every working row: gated_only_last); inside a deposit row (ranked_by_present_modifier) the bigger present-day
#    modifier first; then the state's share of the world's biggest deposit of that resource (discovered + undiscovered);
#    then the total modifier.
# 3. One disease trait stays where the state has one (disease_priority: severe malaria, malaria, tsetse).
# 4. A remaining slot takes the next best trait from second_families whose row is not used yet (never two deposits,
#    two rivers or two farm belts). After a landmark or strait (open_second_after) any row may follow.
# 5. never_alone traits (the generic Natural Harbors and Good Soils) are not kept: a state with nothing else gets none.
TR=spec.get('trim')
def _mods(k,gated=True):
  t=T[k]; m=dict(t.get('modifier',{}))
  if gated:
    for tm in t.get('tech_modifiers',[]):
      for x,v in tm['modifier'].items(): m[x]=m.get(x,0)+v
  return m
def _num(m): return sum(abs(v) for v in m.values() if isinstance(v,(int,float)) and abs(v)<5)
def trim_all():
  if not TR: return dict(A)
  rank={f:i for i,row in enumerate(TR['family_order']) for f in row}
  for k,t in T.items():
    if t.get('group') not in rank: raise SystemExit(f'{k}: group {t.get("group")} not in trim family_order')
  size=collections.defaultdict(dict)
  for f in glob.glob('map_data/state_regions/*.txt'):
    tx=rd(f)
    for m in re.finditer(r'^(STATE_\w+)\s*=\s*\{(.*?)^\}',tx,re.S|re.M):
      b=m.group(2); c=re.search(r'capped_resources\s*=\s*\{([^}]*)\}',b)
      for kk,v in re.findall(r'(building_\w+)\s*=\s*(\d+)',c.group(1) if c else ''): size[m.group(1)][kk]=size[m.group(1)].get(kk,0)+int(v)
      for r in re.finditer(r'resource\s*=\s*\{([^}]*)\}',b):
        rb=r.group(1); ty=re.search(r'type\s*=\s*"?(\w+)',rb).group(1)
        size[m.group(1)][ty]=size[m.group(1)].get(ty,0)+sum(int(x) for x in re.findall(r'(?:un)?discovered_amount\s*=\s*(\d+)',rb))
  world=collections.Counter()
  for s in size.values():
    for b,v in s.items(): world[b]=max(world[b],v)
  present=set(TR.get('ranked_by_present_modifier',[]))
  def key(s,k,order):
    g=T[k]['group']
    share=max([size[s].get(b,0)/world[b] for m in _mods(k) for b in world if m.startswith(b+'_') and world[b]] or [0])
    pm=_num(_mods(k,False)) if g in present else 0
    r=rank[g]
    if TR.get('gated_only_last') and not T[k].get('modifier'): r=rank['disease']-0.5   # does nothing at start: after every working row
    return (r,-pm,-share,-_num(_mods(k)),order.index(k))
  disease=set(TR['disease_priority']); never=set(TR.get('never_alone',[]))
  drow=rank['disease']
  out={}
  for s,v in A.items():
    keep=[k for k in v if k in TR['locked']]
    rows={rank[T[k]['group']] for k in keep}
    cands=sorted([k for k in v if k not in keep and k not in disease and T[k]['group'] not in never],key=lambda k:key(s,k,v))
    if not keep and cands: keep.append(cands[0]); rows.add(rank[T[cands[0]]['group']])
    dis=[k for k in TR['disease_priority'] if k in v]
    if dis and len(keep)<TR['max_per_state']: keep.append(dis[0])
    for k in cands:
      if len(keep)>=TR['max_per_state']: break
      g=T[k]['group']
      open_any=any(T[x]['group'] in TR.get('open_second_after',[]) for x in keep)
      if k in keep or rank[g] in rows or (g not in TR['second_families'] and not open_any): continue
      keep.append(k); rows.add(rank[g])
    out[s]=[k for k in v if k in keep]
  return out
AT=trim_all()
# assignments
seen=set()
for f in sorted(glob.glob('map_data/state_regions/*.txt')):
  t=rd(f)
  def fix(m):
    s,b=m.group(1),m.group(2)
    seen.add(s)
    tl=AT.get(s,[])
    for x in tl:
      if x not in T: raise SystemExit(f'{s}: unknown trait {x}')
    line=f'    traits = {{ {" ".join(chr(34)+x+chr(34) for x in tl)} }}\n' if tl else ''
    if re.search(r'^\s*traits\s*=',b,re.M):
      b2=re.sub(r'^[ \t]*traits\s*=\s*\{[^}]*\}[ \t]*\n',lambda mm: line,b,count=1,flags=re.M)
    else: b2=re.sub(r'(^\s*provinces\s*=\s*\{[^}]*\}\s*\n)',lambda mm: mm.group(1)+line,b,count=1,flags=re.M)
    return f"{s} = {{{b2}}}"
  t2=re.sub(r'^(STATE_\w+)\s*=\s*\{(.*?)^\}',fix,t,flags=re.S|re.M)
  if t2!=t: wr(f,t2)
missing=[s for s in A if s not in seen]
print('traits',len(T),'new loc',len(new),'replaced loc',len(rep),'states assigned',sum(1 for v in AT.values() if v),'per state',sorted(collections.Counter(len(v) for v in AT.values()).items()),'unknown states',missing)
