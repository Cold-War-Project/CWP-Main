import re,glob,os,sys
V=os.path.expanduser('~/forge/vanilla/game')
def rd(f): return open(f,encoding='utf-8-sig',errors='replace').read()
mt=set()
for f in glob.glob(V+'/common/modifier_type_definitions/*.txt')+glob.glob('common/modifier_type_definitions/*.txt'):
  mt|=set(re.findall(r'^(?:[A-Z_]+:)?(\w+)\s*=\s*\{',rd(f),re.M))
bld=set(re.findall(r'^(building_\w+)\s*=\s*\{',''.join(rd(f) for f in glob.glob('common/buildings/*.txt')),re.M))
bg=set(re.findall(r'^(bg_\w+)\s*=',''.join(rd(f) for f in glob.glob('common/building_groups/*.txt')),re.M))
goods=set(re.findall(r'^(\w+)\s*=\s*\{',''.join(rd(f) for f in glob.glob('common/goods/*.txt')),re.M))
tech=set(re.findall(r'^(\w+)\s*=\s*\{',''.join(rd(f) for f in glob.glob('common/technology/technologies/*.txt')),re.M))
def valid(k):
  if k not in mt: return False
  if k.startswith('building_group_'):
    return any(k.startswith('building_group_'+g+'_') for g in bg)
  if k.startswith('goods_output_'):
    return any(k=='goods_output_'+g+'_mult' for g in goods)
  if k.startswith('state_building_'):
    return any(k=='state_building_'+b+'_max_level_add' for b in bld)
  if k.startswith('building_') and k not in mt:
    return any(k.startswith(b+'_') for b in bld)
  if k.startswith('building_'):
    return any(k.startswith(b+'_') for b in bld) or not any(k.startswith('building_'+x) for x in ['']) 
  if k in mt: return True
  m=re.match(r'building_group_(bg_\w+?)_(throughput_add|employee_mult|.*)$',k)
  if m: return m.group(1) in bg
  m=re.match(r'state_building_(building_\w+)_max_level_add$',k)
  if m: return m.group(1) in bld
  m=re.match(r'(building_\w+?)_(throughput_add|throughput_mult|employee_mult|.*)$',k)
  if m and m.group(1) in bld: return True
  m=re.match(r'goods_output_(\w+)_mult$',k)
  if m: return m.group(1) in goods
  return False
# effective trait files: mod files override same-name vanilla
mod={os.path.basename(f):f for f in glob.glob('common/state_traits/*.txt')}
files=[f for f in glob.glob(V+'/common/state_traits/*.txt') if os.path.basename(f) not in mod]+list(mod.values())
defs={};errs=[]
for f in files:
  t=rd(f)
  for m in re.finditer(r'^(REPLACE:)?(state_trait_\w+)\s*=\s*\{(.*?)^\}',t,re.S|re.M):
    k=m.group(2);b=m.group(3)
    if m.group(1): defs[k]=(f,b); continue
    if k in defs and not f.startswith('common'): continue
    if k in defs: errs.append(f'duplicate {k} in {f} and {defs[k][0]}')
    defs[k]=(f,b)
for k,(f,b) in defs.items():
  for ic in re.findall(r'icon\s*=\s*"([^"]+)"',b):
    if not (os.path.exists(ic) or os.path.exists(os.path.expanduser("~/.steam/steam/steamapps/common/Victoria 3/game/")+ic)): errs.append(f'{k}: icon missing {ic}')
  for mod_ in re.findall(r'^\s*(\w+)\s*=\s*-?[\d.]+',b,re.M):
    if not valid(mod_): errs.append(f'{k}: invalid modifier {mod_}')
  for tb in re.findall(r'(?:technologies|disabling_technologies|required_techs_for_colonization)\s*=\s*\{([^}]*)\}',b):
    for tt in re.findall(r'"?(\w+)"?',tb):
      if tt not in tech: errs.append(f'{k}: unknown tech {tt}')
used=set()
for f in glob.glob('map_data/state_regions/*.txt'):
  for tb in re.findall(r'traits\s*=\s*\{([^}]*)\}',rd(f)):
    for tt in re.findall(r'"?(state_trait_\w+)"?',tb):
      used.add(tt)
      if tt not in defs: errs.append(f'undefined trait {tt} in {f}')
loc=set()
for f in glob.glob(V+'/localization/english/**/*.yml',recursive=True)+glob.glob('localization/english/**/*.yml',recursive=True):
  loc|=set(re.findall(r'^\s+([\w.]+):',rd(f),re.M))
for k in used:
  if k not in loc: errs.append(f'no loc {k}')
print('\n'.join(sorted(set(errs)))); print(len(defs),'defined',len(used),'used',len(set(errs)),'problems',file=sys.stderr)
