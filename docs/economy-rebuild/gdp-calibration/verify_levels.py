"""Compare model GDP before (model.json, pristine history) and after (model_after.json, the mod) per tag."""
import json, csv, math
import gdp as G0
plan = {r['tag']: r for r in csv.DictReader(open('plan_levels.csv', encoding='utf-8'))}
after = json.load(open('model_after.json')); before = json.load(open('model.json'))
def model(Mx, tag):
    rows = [r for r in Mx['rows'] if r['tag'] == tag]
    pop = Mx['pops'][tag]; wf = pop * G0.work_ratio(tag)
    va = sum(0 if (r['root'] in G0.NO_OUTPUT_GROUPS and not r['out']) else 52 * (sum(x * G0.BASE[g] for g, x in r['out'].items()) - sum(x * G0.BASE[g] for g, x in r['inp'].items())) for r in rows)
    jobs = sum(sum(r['emp'].values()) for r in rows); f = min(1, wf / jobs) if jobs else 1
    return va * f + 52 * sum(x * G0.BASE[g] for g, x in G0.SUBS.items()) * max(0, wf - jobs)
res = []; other = []
for t, r in plan.items():
    a, b = model(after, t), model(before, t)
    if r['cls'] not in ('scale', 'scale_floor'):
        if abs(a - b) > 1e-6 * max(1, abs(b)): other.append(t)
        continue
    res.append((t, float(r['ratio_now']), float(r['ratio_now']) * a / b))
print(len(res), 'scaled:', ' '.join(f'{t} {x:.2f}->{y:.2f}' for t, x, y in sorted(res)))
print('got worse:', [t for t, x, y in res if abs(math.log(y)) > abs(math.log(x))]); print('non-scale tags changed:', other)
print('ok class (left alone):', [t for t, r in plan.items() if r['cls'] == 'ok'])
