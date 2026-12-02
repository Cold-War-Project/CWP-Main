# Writes common/state_traits, the traits lines of map_data/state_regions and the trait loc from spec.json.
# usage (from the repo root): python3 tools/state_traits/gen.py tools/state_traits/spec.json && python3 tools/state_traits/validate.py
import json,re,glob,os,sys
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
# assignments
seen=set()
for f in sorted(glob.glob('map_data/state_regions/*.txt')):
  t=rd(f)
  def fix(m):
    s,b=m.group(1),m.group(2)
    seen.add(s)
    tl=A.get(s,[])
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
print('traits',len(T),'new loc',len(new),'replaced loc',len(rep),'states assigned',sum(1 for v in A.values() if v),'unknown states',missing)
