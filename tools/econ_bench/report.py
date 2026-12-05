"""Markdown + HTML report with inline SVG charts (stdlib only)."""
from __future__ import annotations

import html
import json
import statistics
from pathlib import Path

from . import aggregate as A
from . import benchmarks as B
from . import geo_benchmarks as GB
from . import geo_report as GR

W, H, PAD_L, PAD_R, PAD_T, PAD_B = 300, 190, 44, 12, 26, 26


PROXY_TAGS = ("HND", "PRC", "YUG", "IDS")


def fmt(v, pct=False):
    if v is None:
        return "-"
    if pct:
        return f"{v * 100:.1f}%"
    if abs(v) >= 1e6:
        return f"{v / 1e6:,.0f}M"
    if abs(v) >= 100:
        return f"{v:,.0f}"
    return f"{v:.2f}"


def panel(title: str, years, series: dict, bandfn=None, pct=False, ymin=None) -> str:
    """One small-multiple SVG: benchmark band (grey), run spread p25-p75 (light), median line."""
    pts = [(y, series[y]) for y in years if y in series]
    if not pts:
        return ""
    bands = [(y, bandfn(y)) for y in years] if bandfn else []
    bands = [(y, b) for y, b in bands if b]
    vals = [s["p25"] for _, s in pts] + [s["p75"] for _, s in pts] + [s["median"] for _, s in pts]
    vals += [b[0] for _, b in bands] + [b[1] for _, b in bands]
    lo = min(vals) if ymin is None else ymin
    hi = max(vals)
    if hi == lo:
        hi = lo + 1
    lo, hi = lo - (hi - lo) * 0.05 if ymin is None else lo, hi + (hi - lo) * 0.08
    x0, x1 = min(years), max(years) if max(years) > min(years) else min(years) + 1
    X = lambda y: PAD_L + (y - x0) / (x1 - x0) * (W - PAD_L - PAD_R)
    Y = lambda v: PAD_T + (1 - (v - lo) / (hi - lo)) * (H - PAD_T - PAD_B)
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(title)}">',
           f'<text x="{PAD_L}" y="15" class="t">{html.escape(title)}</text>']
    for i in range(4):  # grid
        v = lo + (hi - lo) * i / 3
        out.append(f'<line x1="{PAD_L}" x2="{W - PAD_R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/>'
                   f'<text x="{PAD_L - 4}" y="{Y(v) + 3:.1f}" class="ax" text-anchor="end">{fmt(v, pct)}</text>')
    step = 10 if x1 - x0 > 15 else 2
    for y in range((x0 // step) * step, x1 + 1, step):
        if y >= x0:
            out.append(f'<text x="{X(y):.1f}" y="{H - 8}" class="ax" text-anchor="middle">{y}</text>')
    if len(bands) >= 2:
        poly = [f"{X(y):.1f},{Y(b[1]):.1f}" for y, b in bands] + [f"{X(y):.1f},{Y(b[0]):.1f}" for y, b in reversed(bands)]
        out.append(f'<polygon points="{" ".join(poly)}" class="bench"><title>historical range</title></polygon>')
    elif len(bands) == 1:
        y, b = bands[0]
        out.append(f'<rect x="{X(y) - 3:.1f}" y="{Y(b[1]):.1f}" width="6" height="{Y(b[0]) - Y(b[1]):.1f}" class="bench"/>')
    if len(pts) >= 2:
        poly = [f"{X(y):.1f},{Y(s['p75']):.1f}" for y, s in pts] + [f"{X(y):.1f},{Y(s['p25']):.1f}" for y, s in reversed(pts)]
        out.append(f'<polygon points="{" ".join(poly)}" class="spread"/>')
        out.append(f'<polyline points="{" ".join(f"{X(y):.1f},{Y(s["median"]):.1f}" for y, s in pts)}" class="med"/>')
    for y, s in pts:  # hover targets
        out.append(f'<circle cx="{X(y):.1f}" cy="{Y(s["median"]):.1f}" r="7" class="hit"><title>{y}: median {fmt(s["median"], pct)} '
                   f'(p25 {fmt(s["p25"], pct)}, p75 {fmt(s["p75"], pct)}, {s["n"]} runs)</title></circle>')
    out.append("</svg>")
    return "".join(out)


CSS = """
:root{--bg:#fcfcfb;--fg:#0b0b0b;--fg2:#52514e;--grid:#e4e3df;--s1:#2a78d6;--bench:#b9b8b2}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#1a1a19;--fg:#f0efec;--fg2:#c3c2b7;--grid:#34332f;--s1:#3987e5;--bench:#5f5e58}}
:root[data-theme="dark"]{--bg:#1a1a19;--fg:#f0efec;--fg2:#c3c2b7;--grid:#34332f;--s1:#3987e5;--bench:#5f5e58}
body{background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,sans-serif;margin:24px auto;max-width:1000px;padding:0 16px}
h1,h2{font-weight:600} table{border-collapse:collapse;font-size:13px;margin:8px 0}
td,th{padding:3px 8px;border-bottom:1px solid var(--grid);text-align:right} td:first-child,th:first-child{text-align:left}
.grid-wrap{display:flex;flex-wrap:wrap;gap:12px} svg{overflow:visible}
.t{font-size:12px;fill:var(--fg);font-weight:600} .ax{font-size:10px;fill:var(--fg2)}
.grid{stroke:var(--grid);stroke-width:1} .bench{fill:var(--bench);opacity:.45}
.spread{fill:var(--s1);opacity:.18} .med{fill:none;stroke:var(--s1);stroke-width:2}
.mrow{display:flex;align-items:center;gap:8px;margin:2px 0}.mlab{width:330px;font-size:13px}.mbar{fill:var(--s1)}
.hit{fill:transparent} .hit:hover{fill:var(--s1);opacity:.5} .legend span{display:inline-block;width:14px;height:10px;margin:0 4px 0 12px;vertical-align:middle}
.low{color:#c24a2a}.high{color:#c27a00}
"""


def GB_band(table, year):
    return B.band(table, None, year)


def _subsistence_section(agg, series, runs, years, last):
    """Share of the workforce in subsistence buildings: world and entities vs the approximate reference
    ceiling, then the highest countries in the last sampled year."""
    have = [y for y in years if any(y in agg["entities"][e]["subsistence_share"] for e in B.GREAT_POWERS)]
    if not have:
        return []
    dec = [y for y in have if y % 10 == 0 or y in (have[0], have[-1])]
    md = ["## Subsistence share of the workforce", "",
          f"Workers in subsistence buildings over the workforce (employed, subsisting, unemployed). Reference in brackets: "
          f"{B.SUBSISTENCE_REFERENCE_NOTE}. Subsistence should sit at or under it. Median of runs.", "",
          "| entity | " + " | ".join(str(y) for y in dec) + " |", "|---|" + "---|" * len(dec)]
    wrow = []
    for y in dec:
        vals = [r[y]["world_subsistence_share"] for r in series.values() if y in r and r[y].get("world_subsistence_share") is not None]
        bd = B.band(B.SUBSISTENCE_CEILING_WORLD, None, y)
        wrow.append((f"{statistics.median(vals) * 100:.0f}%" if vals else "-") + (f" ({bd[0] * 100:.0f}-{bd[1] * 100:.0f})" if bd else ""))
    md.append("| world | " + " | ".join(wrow) + " |")
    for e, tab in B.SUBSISTENCE_CEILING.items():
        row = []
        for y in dec:
            v = agg["entities"].get(e, {}).get("subsistence_share", {}).get(y)
            bd = B.band(B.SUBSISTENCE_CEILING, e, y)
            row.append((f"{v['median'] * 100:.0f}%" if v else "-") + (f" ({bd[0] * 100:.0f}-{bd[1] * 100:.0f})" if bd else ""))
        md.append(f"| {e} | " + " | ".join(row) + " |")
    per = {}
    for r in runs.values():
        for t, c in r.get(last, {}).get("countries", {}).items():
            if c.get("subsistence_share") is not None and c["population"] >= 1_000_000 and "~" not in t:
                per.setdefault(t, []).append(c["subsistence_share"])
    top = sorted(((statistics.median(v), t) for t, v in per.items()), reverse=True)[:12]
    if top:
        md += ["", f"Highest subsistence share in {last} (countries of 1M+ people, median of runs): "
               + ", ".join(f"{t} {s * 100:.0f}%" for s, t in top), ""]
    return md + [""]


def build(outdir: Path) -> Path:
    runs = A.load_runs(outdir)
    if not runs:
        raise SystemExit(f"no samples under {outdir}/run-*/")
    series = A.per_run_series(runs)
    agg = A.aggregate(series)
    rows = A.compare(agg)
    years = agg["years"]
    (outdir / "aggregate.json").write_text(json.dumps({"aggregate": agg, "comparison": rows}, indent=1, default=str))

    metas = [json.loads(p.read_text()) for p in sorted(outdir.glob("run-*/meta.json"))]
    md = [f"# Economy observer report: {outdir.name}", "",
          f"{len(runs)} run(s), sampled years {years[0]} to {years[-1]}. Benchmarks: "
          "`docs/agents/areas/economy-benchmarks.md`. Ratios are median across runs; the band is the historical range.", ""]
    if metas:
        md += ["| run | status | last year | wall min | build |", "|---|---|---|---|---|"]
        md += [f"| {i + 1} | {m.get('status')} | {m.get('last_year')} | {m.get('wall_minutes')} | {m.get('sha')} |" for i, m in enumerate(metas)]
        md.append("")

    # Steel-route gate (arc share of steelworks levels by 1947.1)
    from . import steel_route as SR
    samples = [(rn, d) for rn, ys in runs.items() for _, d in sorted(ys.items())]
    md += SR.section(samples, SR.electric_pms())[0]

    # Labour density: jobs and VA a worker by class, add-on adoption by GDP per head
    from . import labour as LB
    md += LB.section(samples)

    # Funding: deposits supply and demand, implied price, staffing, bank profit (funding.py)
    from . import funding as FD
    md += FD.section(samples)
    # Planner construction in command economies (planner-cap trade-off check)
    from . import construction as CN
    md += CN.section(samples)

    # Headline checks
    md += ["## Headline checks", ""]
    for y in years:
        rc = agg["rank_checks"][y]
        gp = agg["defaults"][y]["great_power_defaults"]
        md.append(f"- {y}: " + "; ".join(f"{k}: {v * 100:.0f}% of runs" for k, v in rc.items())
                  + f"; countries in default (median) {agg['defaults'][y]['median_count']:.0f}"
                  + (f"; **great powers in default in some run: {', '.join(gp)}**" if gp else ""))
    md.append("")

    off = [r for r in rows if r["verdict"] != "ok"]
    md += ["## Off the historical range", "",
           "| metric | entity | year | median | range | runs p25-p75 | off by |", "|---|---|---|---|---|---|---|"]
    pct = lambda m: m.endswith("_share")
    for r in sorted(off, key=lambda r: (r["metric"], r["entity"], r["year"])):
        p = pct(r["metric"])
        md.append(f"| {r['metric']} | {r['entity']} | {r['year']} | {fmt(r['median'], p)} | {fmt(r['low'], p)} to {fmt(r['high'], p)} "
                  f"| {fmt(r['p25'], p)} to {fmt(r['p75'], p)} | x{r['factor']:.2f} |")
    md += ["", f"{len(rows) - len(off)} of {len(rows)} benchmark points are inside the range.", ""]

    # Building drivers for GDP-vs-USA misses, latest year per entity
    md += ["## Buildings behind the GDP deviations", "",
           "Value added (sales minus inputs, per year, game money) compared with the benchmark ratio times the USA's. "
           "A positive surplus means the building type makes the country bigger than history relative to the USA.", ""]
    seen = set()
    for r in sorted((r for r in off if r["metric"] == "gdp_vs_usa"), key=lambda r: -r["year"]):
        if r["entity"] in seen:
            continue
        seen.add(r["entity"])
        tgt = (r["low"] + r["high"]) / 2
        d = A.building_drivers(series, r["entity"], r["year"], tgt)
        md += [f"### {r['entity']} {r['year']}: GDP {fmt(r['median'])} x USA, history {fmt(r['low'])} to {fmt(r['high'])}", "",
               "| building | surplus | value added | USA value added | levels | USA levels |", "|---|---|---|---|---|---|"]
        for x in (d["over"] if r["verdict"] == "high" else d["under"]):
            md.append(f"| {x['building']} | {fmt(x['surplus'])} | {fmt(x['va'])} | {fmt(x['usa_va'])} | {x['levels']:.0f} | {x['usa_levels']:.0f} |")
        md.append("")

    last = years[-1]
    md += [f"## Money-losing building types, {last}", ""]
    for e in B.GREAT_POWERS:
        ls = A.losers(series, e, last)
        if ls:
            md.append(f"- **{e}**: " + ", ".join(f"{x['building']} ({fmt(x['profit'])}/yr, {x['levels']:.0f} levels)" for x in ls))
    md.append("")

    md += [f"## Production methods in use, {last} (share of levels)", ""]
    for e in ("USA", "USSR"):
        top = []
        for rn in series:
            v = series[rn].get(last, {}).get("entities", {}).get(e)
            if v:
                top = [b for b, _ in sorted(v["buildings"].items(), key=lambda kv: -kv[1]["va"])[:8]]
                break
        mix = A.pm_mix(series, e, last, top)
        if mix:
            md.append(f"**{e}**")
            md += [f"- {b}: " + ", ".join(f"{pm} {s * 100:.0f}%" for pm, s in pms) for b, pms in mix.items()]
            md.append("")

    dec = [y for y in years if y % 10 == 0] or years[-1:]
    md += ["## GDP by sector (share of value added, median of runs)", "",
           "Primary = farms, plantations, mines, oil and gas; secondary = manufacturing and power; tertiary = urban "
           "facilities, services, transport and trade. Government, military and construction buildings are left out "
           "(they sell nothing), so tertiary runs low against real GDP. History in brackets where known.", "",
           "| entity | sector | " + " | ".join(str(y) for y in dec) + " |", "|---|---|" + "---|" * len(dec)]
    for e in B.GREAT_POWERS:
        for sec in ("primary", "secondary", "tertiary"):
            row = []
            for y in dec:
                v = agg["entities"][e][f"{sec}_share"].get(y)
                bd = B.band(B.SECTOR_SHARES[sec], e, y) if sec in B.SECTOR_SHARES else None
                row.append((f"{v['median'] * 100:.0f}%" if v else "-") + (f" ({bd[0] * 100:.0f}-{bd[1] * 100:.0f})" if bd else ""))
            md.append(f"| {e} | {sec} | " + " | ".join(row) + " |")
    md.append("")
    for y in sorted({years[0] if years[0] >= 1950 else min((y for y in years if y >= 1950), default=years[0]), last}):
        md += [f"### Largest building types by share of value added, {y}", ""]
        for e in ("USA", "USSR", "UK", "West Germany", "Japan", "China", "India"):
            top = A.top_shares(series, e, y, 10)
            if top:
                md.append(f"- **{e}**: " + ", ".join(f"{b.replace('building_', '')} {v * 100:.0f}%" for b, v in top))
        md.append("")

    # Subsistence income ceiling (P1-1, docs/agents/areas/subsistence.md)
    sy = sorted({years[0], *dec, last})
    md += ["## Subsistence and farm labour (median of runs)", "",
           "Subsistence share = subsisting / workforce; farm share = (subsisting + farm, ranch and plantation employees) / "
           "workforce, historical employment range in brackets (widened 20%, not yet source-checked). Ceiling gap = "
           "P - (W_low - 1) in wealth levels: a country's subsistence peasants' wealth against its employed laborers and "
           "machinists (the market's when it has < 20k of them; gate: max <= "
           f"{B.SUBSISTENCE_CEILING_GAP_MAX:.1f} where >= 100k subsist, famine-guard countries out); over floor = "
           "subsisting workforce in countries more than 1 level over the target "
           f"(gate <= {B.PEASANTS_OVER_FLOOR_MAX * 100:.0f}%); at guard = subsisting workforce at the 14-step famine "
           "guard. Gates use the save's pops; `_script` is the controller's own view (not a gate). Read peasant wealth "
           "with the own-produce SoL (3 + the whole wealth levels the country's ceiling steps cost, 1-15): the ceiling "
           "sets wealth, radicalism follows SoL; "
           "`_at_8_steps` = countries at >= 8 steps (share of subsisting there, their peasant SoL and radicals "
           "share). Starvation, SoL bands, SoL "
           "gap and migration pull need the A/B probe (tools/subsistence/probe).", "",
           "| entity | metric | " + " | ".join(str(y) for y in sy) + " |", "|---|---|" + "---|" * len(sy)]

    def _cell(series_, y, band=None, pct=True):
        v = series_.get(y)
        return (fmt(v["median"], pct) if v else "-") + (f" ({band[0] * 100:.0f}-{band[1] * 100:.0f})" if band else "")

    ws = agg.get("world_subsistence", {})
    for m, pct in (("subsistence_share", True), ("farm_share", True), ("subsistence_ceiling_gap_max", False),
                   ("peasants_over_floor", True), ("subsisting_at_guard", True), ("subsisting_at_8_steps", True),
                   ("peasant_sol_at_8_steps", False), ("radicals_share_at_8_steps", True)):
        row = [_cell({y: ws.get(y, {}).get(m) for y in sy if ws.get(y, {}).get(m)}, y,
                     B.band(B.FARM_SHARE_WORLD, None, y) if m == "farm_share" else None, pct) for y in sy]
        md.append(f"| World | {m} | " + " | ".join(row) + " |")
    for e in B.ENTITIES:
        for m, pct in (("subsistence_share", True), ("farm_share", True), ("subsistence_ceiling_gap", False),
                       ("peasants_over_floor", True), ("subsisting_at_guard", True),
                       ("subsistence_ceiling_gap_script", False), ("peasant_wealth", False), ("wage_pop_wealth", False), ("population", False), ("rural_folk_clout", True),
                       ("radicals_share", True), ("loyalists_share", True), ("peasant_sol", False),
                       ("subsisting_at_8_steps", True), ("peasant_sol_at_8_steps", False),
                       ("radicals_share_at_8_steps", True), ("peasant_starving_share", True),
                       ("peasant_sol_lt5_share", True), ("sol_gap", False), ("migration_pull", False)):
            ser = agg["entities"][e].get(m, {})
            if not ser:
                continue
            row = [_cell(ser, y, B.band(B.FARM_SHARE, e, y) if m == "farm_share" else None, pct) for y in sy]
            md.append(f"| {e} | {m} | " + " | ".join(row) + " |")
    md.append("")

    # Per-country peasant radicals for the four long-run countries, from the recorder's cwp_stat_ variables (the save
    # itself keeps no per-pop radicals count); the proxy rows (country radicals share, subsistence peasants' SoL and
    # sol_over_wealth) stay beside them (docs/agents/areas/subsistence.md).
    md += ["### Peasant radicals and proxy, HND / PRC / YUG / IDS (median of runs)", "",
           "peasant_radicals_share = radicals / peasants (all peasant pops), subs_peasant_radicals_share = the same for "
           "peasants in subsistence buildings: from the yearly recorder (cwp_stat_peasant_radicals_permille, builds from "
           "econ/subsistence-ceiling 2026-12-03); n/a on saves without it. Proxy (the save stores no per-pop radicals "
           "count): radicals_share = radicals / population over the whole country; peasant_sol and sol_over_wealth are "
           "the subsistence peasants' (radicalism follows SoL).", "",
           "| country | metric | " + " | ".join(str(y) for y in sy) + " |", "|---|---|" + "---|" * len(sy)]
    for tag in PROXY_TAGS:
        for m, pct in (("peasant_radicals_share", True), ("subs_peasant_radicals_share", True),
                       ("radicals_share", True), ("peasant_sol", False), ("sol_over_wealth", False)):
            row = []
            for y in sy:
                vals = []
                for yrs in runs.values():
                    for k, c in (yrs.get(y, {}).get("countries") or {}).items():
                        v = (c.get("subs") or {}).get(m)
                        if (k == tag or k.startswith(tag + "~")) and v is not None:
                            vals.append(v)
                row.append(fmt(A.q(sorted(vals), 0.5), pct) if vals
                           else "n/a" if m.endswith("peasant_radicals_share") else "-")
            md.append(f"| {tag} | {m} | " + " | ".join(row) + " |")
    md.append("")

    md += _subsistence_section(agg, series, runs, years, last)
    md += ["## Fiscal state of the great powers (median debt / credit limit)", "",
           "| entity | " + " | ".join(str(y) for y in years) + " |", "|---|" + "---|" * len(years)]
    for e in B.GREAT_POWERS:
        dr = agg["entities"][e]["debt_ratio"]
        md.append(f"| {e} | " + " | ".join(fmt(dr[y]["median"], True) if y in dr else "-" for y in years) + " |")
    md.append("")
    ev = GR.evaluate(runs) if any("geo" in s for r in runs.values() for s in r.values()) else None
    if ev:
        md += GR.markdown(ev)
    (outdir / "REPORT.md").write_text("\n".join(md))

    # HTML with charts
    def bf(table, e):
        return lambda y: B.band(table, e, y)
    sections = []
    for key, (title, table) in B.TABLES.items():
        ps = [panel(e, years, agg["entities"][e][key], bf(table, e), pct=key.endswith("_share"), ymin=0)
              for e in table if agg["entities"].get(e, {}).get(key)]
        sections.append(f"<h2>{html.escape(title)}</h2><div class='grid-wrap'>{''.join(ps)}</div>")
    sections.insert(0, "<h2>USA share of world GDP</h2><div class='grid-wrap'>"
                    + panel("USA", years, agg["usa_world_share"], lambda y: B.band(B.USA_WORLD_SHARE, None, y), pct=True, ymin=0)
                    + "</div>")
    sections.append("<h2>GDP (game money)</h2><div class='grid-wrap'>"
                    + "".join(panel(e, years, agg["entities"][e]["gdp"], ymin=0) for e in B.ENTITIES if agg["entities"][e]["gdp"]) + "</div>")
    sections.append("<h2>Standard of living</h2><div class='grid-wrap'>"
                    + "".join(panel(e, years, agg["entities"][e]["sol"]) for e in B.ENTITIES if agg["entities"][e]["sol"]) + "</div>")
    sections.append("<h2>Debt as a share of the credit limit</h2><div class='grid-wrap'>"
                    + "".join(panel(e, years, agg["entities"][e]["debt_ratio"], pct=True, ymin=0) for e in B.GREAT_POWERS if agg["entities"][e]["debt_ratio"]) + "</div>")
    if ev:
        bars = []
        for c in sorted(ev["checks"], key=lambda c: c["share"]):
            w = c["share"] * 260
            bars.append(f"<div class='mrow'><span class='mlab'>{html.escape(c['title'])}</span>"
                        f"<svg width='300' height='14'><rect x='0' y='2' width='260' height='10' class='bench'/>"
                        f"<rect x='0' y='2' width='{w:.0f}' height='10' rx='2' class='mbar'><title>{c['share'] * 100:.0f}% of years held</title></rect>"
                        f"<text x='266' y='11' class='ax'>{c['share'] * 100:.0f}%</text></svg></div>")
        sections.insert(0, "<h2>Geopolitical milestones: share of years the historical state held</h2>" + "".join(bars))
        cps = []
        for k, c in ev["counts"].items():
            bench = c["bench"]
            cps.append(panel(c["title"], years, c["series"], (lambda y, b=bench: GB_band(b, y)) if bench else None, ymin=0))
        sections.insert(1, "<h2>Geopolitical counts</h2><div class='grid-wrap'>" + "".join(cps) + "</div>")
    legend = ("<p class='legend'><span style='background:var(--s1)'></span>median of runs"
              "<span style='background:var(--s1);opacity:.25'></span>runs p25 to p75"
              "<span style='background:var(--bench);opacity:.6'></span>historical range</p>")
    page = (f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>Economy observer report</title><style>{CSS}</style></head><body><h1>Economy observer report: {html.escape(outdir.name)}</h1>"
            f"<p>{len(runs)} run(s), {years[0]} to {years[-1]}. Hover a point for values. The tables are in REPORT.md.</p>{legend}"
            + "".join(sections) + "</body></html>")
    out = outdir / "report.html"
    out.write_text(page)
    return outdir / "REPORT.md"
