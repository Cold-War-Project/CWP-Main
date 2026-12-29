#!/usr/bin/env python3
"""Compare landed buildings/methods in economy-spec.json against common/production_methods/*.txt.

Usage:
    python3 check_sync.py tools/econ_rework/economy-spec.json --mod . [--building building_x ...]

Exits 0 when all checked methods in the mod match economy-spec.json, or 1 if any differ.
When no --building is given, reads meta.landed_buildings from economy-spec.json (empty list = 0 checked).
"""
import argparse, json, pathlib, re, sys


def parse_mod_pms(pm_dir):
    pms = {}
    for f in sorted(pm_dir.glob("*.txt")):
        txt = f.read_text(encoding="utf-8-sig", errors="ignore")
        # Strip comments
        lines = [re.sub(r"#.*", "", ln) for ln in txt.splitlines()]
        clean = "\n".join(lines)
        i = 0
        n = len(clean)
        while i < n:
            m = re.match(r"\s*([a-zA-Z0-9_]+)\s*=\s*\{", clean[i:])
            if not m:
                i += 1
                continue
            key = m.group(1)
            start = i + m.end()
            depth = 1
            j = start
            while j < n and depth > 0:
                if clean[j] == "{":
                    depth += 1
                elif clean[j] == "}":
                    depth -= 1
                j += 1
            body = clean[start : j - 1]
            inputs, outputs, jobs = {}, {}, {}
            for km, vm in re.findall(r"goods_input_([a-z0-9_]+)_add\s*=\s*([\-0-9.]+)", body):
                inputs[km] = inputs.get(km, 0.0) + float(vm)
            for km, vm in re.findall(r"goods_output_([a-z0-9_]+)_add\s*=\s*([\-0-9.]+)", body):
                outputs[km] = outputs.get(km, 0.0) + float(vm)
            for km, vm in re.findall(r"building_employment_([a-z0-9_]+)_add\s*=\s*([\-0-9.]+)", body):
                jobs[km] = jobs.get(km, 0.0) + float(vm)
            pms[key] = {"inputs": inputs, "outputs": outputs, "jobs": jobs, "file": f.name}
            i = j
    return pms


def dicts_close(a, b, tol=1e-4):
    keys = set(a) | set(b)
    return all(abs(a.get(k, 0.0) - b.get(k, 0.0)) <= tol for k in keys)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", type=pathlib.Path)
    ap.add_argument("--mod", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--building", nargs="*", default=None)
    args = ap.parse_args()

    D = json.loads(args.spec.read_text(encoding="utf-8"))
    target_bldgs = args.building if args.building is not None else D.get("meta", {}).get("landed_buildings", [])
    if not target_bldgs:
        print("check_sync: no landed buildings listed yet (0 checked, OK).")
        sys.exit(0)

    mod_pms = parse_mod_pms(args.mod / "common" / "production_methods")
    diffs = 0
    checked = 0
    seen = set()
    for b in target_bldgs:
        if b not in D["buildings"]:
            print(f"ERROR: unknown building in target list: {b}")
            diffs += 1
            continue
        for g in D["buildings"][b]["production_method_groups"]:
            for pk in D["production_method_groups"][g]["production_methods"]:
                if pk in seen:
                    continue
                seen.add(pk)
                checked += 1
                spec_pm = D["production_methods"][pk]
                if pk not in mod_pms:
                    print(f"DIFF [{pk}]: missing from common/production_methods/")
                    diffs += 1
                    continue
                mp = mod_pms[pk]
                for field in ("inputs", "outputs", "jobs"):
                    if not dicts_close(spec_pm[field], mp[field]):
                        print(f"DIFF [{pk}] ({mp['file']}) {field}: spec={spec_pm[field]} vs mod={mp[field]}")
                        diffs += 1

    print(f"check_sync: checked {checked} methods across {len(target_bldgs)} buildings; diffs={diffs}")
    sys.exit(1 if diffs else 0)


if __name__ == "__main__":
    main()
