# Companies founding thresholds: run from the repo root, `python3 -m tools.start_history.company_thresholds`.
# Rerunnable: founding thresholds of company types in raw levels, N(b) = max(5, round(5 / f(b))), f from
# tools/labour_density/factors.tsv. Idempotent: recomputes from the building keys each run.
import re,glob,os,sys
sys.path.insert(0,".")
from tools.start_history.companies import load_factors
f=load_factors(".")
def N(b): return max(5,int(round(5/f.get(b,1.0))))
# scale gate: parameterised
p="common/scripted_triggers/cwp_company_triggers.txt"; s=open(p,encoding="utf-8-sig").read()
s=s.replace("""# (vanilla's COMPANY_MINIMUM_LEVELS_PER_HQ). Usage: cwp_company_scale = { BUILDING = building_steelworks }
cwp_company_scale = {
	country_has_building_type_levels = {
		target = bt:$BUILDING$
		value >= 5
	}
}""","""# (vanilla's COMPANY_MINIMUM_LEVELS_PER_HQ), in raw levels: LEVELS = max(5, round(5 / f)) with the building's
# labour-density factor f (tools/labour_density/factors.tsv), so it is about 5 output-equivalent levels (rounded) and
# never below the 5 raw levels the engine needs to found a company.
# Usage: cwp_company_scale = { BUILDING = building_steelworks LEVELS = 5 }
cwp_company_scale = {
	country_has_building_type_levels = {
		target = bt:$BUILDING$
		value >= $LEVELS$
	}
}""")
open(p,"w",encoding="utf-8-sig").write(s)
n1=n2=n3=0
for p in glob.glob("common/company_types/cwp_*.txt"):
    s=open(p,encoding="utf-8-sig").read()
    def scale(m):
        global n1; n1+=1
        return f"cwp_company_scale = {{ BUILDING = {m.group(1)} LEVELS = {N(m.group(1))} }}"
    s=re.sub(r"cwp_company_scale = \{ BUILDING = (building_\w+)(?: LEVELS = \d+)? \}",scale,s)
    def target(m):
        global n2; n2+=1
        return f"{m.group(1)}{m.group(2)} = {{\n{m.group(3)}level = {N(m.group(2))}"
    s=re.sub(r"(\n\t\t)(building_\w+) = \{\n(\t+)level = \d+",target,s)
    # generic possible: OR of is_building_type + one level >= N -> per-building AND with its own N
    def generic(m):
        global n3; n3+=1
        body=m.group(0)
        bs=re.findall(r"is_building_type = (building_\w+)",body)
        ind="\t\t\t\t"
        if len(bs)==1:
            return f"any_scope_building = {{\n{ind}is_building_type = {bs[0]}\n{ind}level >= {N(bs[0])}\n\t\t\t}}"
        lines=[f"any_scope_building = {{",f"{ind}OR = {{"]+[f"{ind}\tAND = {{ is_building_type = {b} level >= {N(b)} }}" for b in bs]+[f"{ind}}}","\t\t\t}"]
        return "\n".join(lines)
    s=re.sub(r"any_scope_building = \{\n\t\t\t\t(?:OR = \{\n(?:\t\t\t\t\t(?:is_building_type = building_\w+|AND = \{ is_building_type = building_\w+ level >= \d+ \})\n)+\t\t\t\t\}|is_building_type = building_\w+)\n(?:\t\t\t\tlevel >= \d+\n)?\t\t\t\}",generic,s)
    open(p,"w",encoding="utf-8-sig",newline="\n").write(s)
print("scale gates",n1,"ai targets",n2,"generic possibles",n3)
