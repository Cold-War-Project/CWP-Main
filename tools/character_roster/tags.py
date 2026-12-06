import sys,glob,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pdx import *
M=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
GOV=('law_monarchy','law_presidential_republic','law_parliamentary_republic','law_council_republic','law_theocracy','law_chiefdom','law_corporate_state','law_colonial_administration')
DIST=('law_autocracy','law_oligarchy','law_technocracy','law_landed_voting','law_wealth_voting','law_census_voting','law_universal_suffrage','law_single_party_state','law_elder_council','law_anarchy')
ARMY=('law_professional_army','law_mass_conscription','law_peasant_levies','law_national_militia')
pk={}
for k,op,v in parse_file(M+'/common/scripted_effects/00_starting_law_packages.txt'):
    if isinstance(v,list): pk[k]=[vv.replace('law_type:','') for kk,oo,vv in walk_keys(v) if kk=='activate_law']
starting=set()
for p in glob.glob(M+'/common/history/states/*.txt'):
    for m in re.finditer(r'country\s*=\s*"?c:([A-Z0-9]{3})',open(p,encoding='utf-8-sig').read()): starting.add(m.group(1))
subj={}
for p in glob.glob(M+'/common/history/diplomacy/*.txt'):
    for k,op,v in walk_keys(parse_file(p)):
        if k=='create_diplomatic_pact' and isinstance(v,list):
            pass
# simple regex for pacts: c:OVR ?= { create_diplomatic_pact = { country = c:SUB type = X } }
for p in glob.glob(M+'/common/history/diplomacy/*.txt'):
    top=parse_file(p)
    for k,op,v in top:
        for tk,o2,tv in v:
            if tk and tk.startswith('c:') and isinstance(tv,list):
                for ck,co,cv in tv:
                    if ck=='create_diplomatic_pact':
                        t=first(cv,'type'); c=first(cv,'country','')
                        if t in ('puppet','dominion','protectorate','colony','vassal','military_occupation','chartered_company','personal_union','tributary','crown_colony','colonial_administration','mandate','occupation') or (t and 'occup' in t) or (t and 'colon' in t):
                            subj[c.replace('c:','')]=(t,tk[2:])
# law -> law group, and law -> the laws in its disallowing_laws (common/laws, the mod replaces the folder)
LAWGROUP={}; DISALLOW={}
for p in sorted(glob.glob(M+'/common/laws/*.txt')):
    for k,op,v in parse_file(p):
        if k and isinstance(v,list):
            k=re.sub(r'^(REPLACE|TRY_REPLACE|REPLACE_OR_CREATE|INJECT|TRY_INJECT|INJECT_OR_CREATE):','',k)
            g=first(v,'group')
            if g: LAWGROUP[k]=g
            d=first(v,'disallowing_laws')
            if isinstance(d,list): DISALLOW[k]=[x for _,_,x in d]
def current(L,group):
    r=[l for l in L if LAWGROUP.get(l)==group]; return r[-1] if r else None
laws={}
# history files in load order (alphabetical: zz_cwp_1946_* run after the country files)
for p in sorted(glob.glob(M+'/common/history/countries/*.txt'),key=os.path.basename):
    top=parse_file(p)
    for k,op,v in top:
        for tk,o2,tv in v:
            if tk and tk.startswith('c:'):
                L=laws.setdefault(tk[2:],{}).setdefault('laws',[])  # several files can hold a tag's block (zz_cwp_1946_*)
                for ck,co,cv in walk_keys(tv):
                    if ck and ck.startswith('effect_starting_laws_') and cv=='yes': L+=pk.get(ck,['?'+ck]); laws[tk[2:]]['pkg']=ck.replace('effect_starting_laws_1946_','')
                    if ck=='activate_law': L.append(cv.replace('law_type:',''))
                    # common/scripted_effects/cwp_1946_school_system_effects.txt: enacts LAW only where no schools law runs
                    if ck=='cwp_1946_school_system' and isinstance(cv,list) and current(L,'lawgroup_education_system') in (None,'law_no_schools'):
                        L.append(first(cv,'LAW'))
def final_laws(tag):
    """The tag's start law in each group: the last one its history enacts (packages expanded)."""
    out={}
    for l in laws.get(tag,{}).get('laws',[]):
        if l in LAWGROUP: out[LAWGROUP[l]]=l
    return out
def law_conflicts(tag):
    """Pairs of start laws the engine rejects at setup ('not permitted to retain'): a law whose
    disallowing_laws lists another start law of the tag."""
    F=set(final_laws(tag).values())
    return [(a,b) for a in sorted(F) for b in DISALLOW.get(a,[]) if b in F]
def last(L,group):
    r=[l for l in L if l in group]; return r[-1] if r else None
def info(tag):
    d=laws.get(tag,{}); L=d.get('laws',[])
    return dict(tag=tag,pkg=d.get('pkg'), gov=last(L,GOV), dist=last(L,DIST), army=last(L,ARMY), subj=subj.get(tag))
GG={'HND','NEW','MYM','SRI','NAM'}
# Parliamentary crowns (docs/agents/areas/constitutional-monarchy.md): the Prime Minister is the ruler, the
# monarch (M) or governor-general (GG) is a background character. Must match cwp_crown_start_var in country
# history and the gov types in common/government_types/cwp_00_monarchies.txt / cwp_0000_dominion_governors.txt.
CROWN={'GBR','DEN','NOR','SWE','NET','BEL','LUX','ITA','GRE','ROM','BUL','THA','JAP','PER'}
DOMINION={'CAN','AST','NZL','SAF','MTB'}
def transfer(i):
    g,d,a,s=i['gov'],i['dist'],i['army'],i['subj']
    if g=='law_monarchy' and i.get('tag') in DOMINION: return 'parliamentary(dominion)'
    if g=='law_monarchy' and i.get('tag') in CROWN: return 'parliamentary(crown)'
    if s and 'occupation' in s[0]: return 'dictatorial(occupation)'
    if g=='law_colonial_administration':
        if s and s[0] in ('dominion','protectorate'): return 'parl?(dominion,franchise)' if d not in ('law_autocracy','law_oligarchy','law_technocracy','law_single_party_state','law_elder_council') else 'dictatorial'
        return 'dictatorial'
    if g=='law_monarchy' and s and 'occupation' not in s[0] and i.get('tag') in GG: return 'dictatorial(governor)'
    if g in ('law_monarchy','law_chiefdom'): return 'hereditary'
    if g in ('law_theocracy','law_corporate_state'): return 'dictatorial'
    if g=='law_council_republic':
        if d in ('law_autocracy','law_oligarchy'): return 'dictatorial'
        if d in ('law_single_party_state','law_technocracy'): return 'presidential'
        return 'parliamentary'
    if g in ('law_presidential_republic','law_parliamentary_republic'):
        if d in ('law_autocracy','law_single_party_state'): return 'dictatorial'
        mil = a in ('law_professional_army','law_mass_conscription')
        base='presidential' if g=='law_presidential_republic' else 'parliamentary'
        if d in ('law_oligarchy','law_technocracy') and mil: return base+'|junta-if-AF-strongest'
        return base
    return '?'
if __name__=='__main__':
    for t in sorted(starting):
        i=info(t); print(t, transfer(i), i)
    print(len(starting))
# --- 1946 ruling-party blocks (common/history/governments) -------------------------------------------------
# A country with a voting franchise and no ruling party at setup runs a start election that replaces its
# history ruling set (docs/agents/areas/start-governments.md). Each block names the party that can hold the
# block's first ruling IG (the strongest one, listed first by convention).
FRANCHISE=('law_landed_voting','law_wealth_voting','law_census_voting','law_universal_suffrage')
def elective(tag):
    return any(l in FRANCHISE for l in final_laws(tag).values())
def gov_blocks():
    """tag -> dict(parties=[py:X keys with set_ruling_party], ruling=[IGs], election=date or None, file)."""
    out={}
    for p in sorted(glob.glob(M+'/common/history/governments/*.txt'),key=os.path.basename):
        for k,op,v in parse_file(p):
            for tk,o2,tv in (v if isinstance(v,list) else []):
                if not (tk and tk.startswith('c:') and isinstance(tv,list)): continue
                b=out.setdefault(tk[2:],dict(parties=[],ruling=[],election=None,file=os.path.basename(p)))
                for ck,co,cv in walk_keys(tv):
                    if ck and ck.startswith('py:') and isinstance(cv,list) and any(x[0]=='set_ruling_party' for x in cv): b['parties'].append(ck[3:])
                    if ck=='set_next_election_date': b['election']=cv
                    if ck=='set_ruling_interest_groups' and isinstance(cv,list): b['ruling']=[x for _,_,x in cv]
    return out
PARTYAVAIL={}
for p in sorted(glob.glob(M+'/common/parties/*.txt')):
    for k,op,v in parse_file(p):
        if k and isinstance(v,list):
            a=first(v,'available_for_interest_group')
            if isinstance(a,list):
                e=first(a,'trigger_else'); PARTYAVAIL[k]=e if isinstance(e,list) else a
def party_available(party,ig,tag,leader_ideology=None):
    """Static reading of the party's available_for_interest_group (franchise branch) for this IG type and IG leader
    ideology: False only where a type or leader-ideology test excludes it; unknown tests count as satisfiable."""
    body=PARTYAVAIL.get(party)
    if body is None: return None
    def ev(items,mode='AND',scope='ig'):
        res=[]
        for k,op,v in items:
            if k=='owner':
                if isinstance(v,list) and any(kk=='c:USA' for kk,_,_ in v): res.append(tag=='USA')
                else: res.append(None)
            elif k=='leader': res.append(ev(v,'AND','leader') if isinstance(v,list) else None)
            elif k=='is_interest_group_type' and scope=='ig': res.append(v==ig)
            elif k=='has_ideology' and scope=='leader': res.append(None if not leader_ideology else v.replace('ideology:','')==leader_ideology)
            elif k in ('OR','AND','NOT','NOR','NAND') and isinstance(v,list):
                r=ev(v,'OR' if k in ('OR','NOR') else 'AND',scope)
                res.append(r if k in ('OR','AND') else (None if r is None else not r))
            else: res.append(None)
        vals=[r for r in res if r is not None]
        if mode=='OR': return True if any(vals) else (None if None in res else (False if vals else True))
        return False if not all(vals) else (None if None in res else True)
    r=ev(body)
    return r is not False
def hist_ruling():
    """tag -> the last set_ruling_interest_groups list in common/history/countries (the set a governments block
    does not override)."""
    out={}
    for p in sorted(glob.glob(M+'/common/history/countries/*.txt'),key=os.path.basename):
        for k,op,v in parse_file(p):
            for tk,o2,tv in (v if isinstance(v,list) else []):
                if tk and tk.startswith('c:') and isinstance(tv,list):
                    for ck,co,cv in walk_keys(tv):
                        if ck=='set_ruling_interest_groups' and isinstance(cv,list): out[tk[2:]]=[x for _,_,x in cv]
    return out
