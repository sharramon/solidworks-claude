"""Find SolidWorks version differences that matter to THIS repo, without starting SolidWorks.

1. Scans every helper (../*/*.py) and recipe (../*/*.md) for the SolidWorks API members and enums they use.
2. Records, for the installed version: each member's classes and argument names (from the generated type library module)
   and each used enum's values (from swconst.tlb)  ->  manifests/sw<year>.json
3. Compares with every other manifest in manifests/ and prints what differs: members missing, arguments changed, enum values changed.

Usage:  python version_check.py            (record this version + compare)
        python version_check.py --build    (also run solidworks-native/check_setup.py --build: needs SolidWorks)
Differences found here are API-level only. Behaviour differences (same call, different result) show up when recipes run:
log them in sw-api-errorlog with the version, and note them in versions/<year>.md."""
import os, sys, re, json, glob, inspect, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILLS, "solidworks-native"))
import swlib

MANIFESTS = os.path.join(HERE, "manifests")
# enums the helpers use as bare numbers (the number is in the code, the enum name is here so it gets checked)
USED_ENUMS = ["swMoveRollbackBarTo_e", "swDeleteSelectionOptions_e", "swEndConditions_e", "swInConfigurationOpts_e",
              "swDimensionType_e", "swDimensionParamType_e", "swDimensionDrivenState_e", "swConstrainedStatus_e", "swBodyType_e",
              "swSaveAsOptions_e", "swOpenDocOptions_e", "swDocumentTypes_e", "swUserPreferenceToggle_e",
              "swUserPreferenceStringValue_e", "swRefPlaneReferenceConstraints_e", "swChamferType_e", "swFeatureChamferOption_e",
              "swSaveAsVersion_e"]


def used_names():
    """API member names (CamelCase after a dot) and enum names (sw..._e) mentioned in helpers and recipes"""
    members, enums = set(), set(USED_ENUMS)
    for f in glob.glob(os.path.join(SKILLS, "*", "*.py")) + glob.glob(os.path.join(SKILLS, "*", "*.md")):
        if os.path.abspath(f) == os.path.abspath(__file__): continue
        txt = open(f, encoding="utf-8", errors="ignore").read()
        members |= {m for m in re.findall(r"\.([A-Z][A-Za-z0-9]+)\b", txt) if not m.isupper()}
        enums |= set(re.findall(r"\b(sw[A-Z]\w*_e)\b", txt))
    return members, enums


def api_classes():
    mod = swlib.mod
    return {n: c for n, c in vars(mod).items() if inspect.isclass(c) and hasattr(c, "_prop_map_get_")}


def record():
    members, enums = used_names()
    classes = api_classes(); api = {}
    for m in sorted(members):
        entry = {}
        for cn, c in classes.items():
            fn = c.__dict__.get(m)
            if inspect.isfunction(fn):
                entry[cn] = ["method"] + [p for p in inspect.signature(fn).parameters if p != "self"]
            elif m in getattr(c, "_prop_map_get_", {}) or m in getattr(c, "_prop_map_put_", {}):
                entry[cn] = ["property"]
        if entry: api[m] = entry
    en = {}
    for e in sorted(enums):
        try: en[e] = swlib.enum(e)
        except KeyError: en[e] = None
    year = swlib.TLB_MAJOR + 1992
    return {"year": year, "tlb_major": swlib.TLB_MAJOR, "api": api, "enums": en,
            "not_in_api": sorted(m for m in members if m not in api)}


def compare(a, b):
    """differences that matter, from a's point of view (a = this version, b = another)"""
    out = []
    for m, ca in a["api"].items():
        cb = b["api"].get(m)
        if cb is None:
            if m in b.get("not_in_api", []) or m not in b["api"]: out.append(f"`{m}`: exists in {a['year']}, missing in {b['year']}")
            continue
        for cls in sorted(set(ca) & set(cb)):
            if ca[cls] != cb[cls]: out.append(f"`{cls}.{m}`: {a['year']} {ca[cls]} vs {b['year']} {cb[cls]}")
    for m in b["api"]:
        if m not in a["api"]: out.append(f"`{m}`: exists in {b['year']}, missing in {a['year']}")
    for e, va in a["enums"].items():
        vb = b["enums"].get(e)
        if e not in b["enums"]: continue
        if va is None or vb is None:
            if va != vb: out.append(f"enum `{e}`: present in only one version")
            continue
        for k in sorted(set(va) | set(vb)):
            if va.get(k) != vb.get(k): out.append(f"enum `{e}.{k}`: {a['year']} {va.get(k)} vs {b['year']} {vb.get(k)}")
    return out


def main():
    os.makedirs(MANIFESTS, exist_ok=True)
    cur = record()
    path = os.path.join(MANIFESTS, f"sw{cur['year']}.json")
    json.dump(cur, open(path, "w", encoding="utf-8"), indent=1, sort_keys=True)
    print(f"## SolidWorks {cur['year']} (type library {cur['tlb_major']})")
    print(f"recorded {len(cur['api'])} API members and {len(cur['enums'])} enums used by this repo -> manifests/{os.path.basename(path)}")
    missing_enums = [e for e, v in cur["enums"].items() if v is None]
    if missing_enums: print(f"enums named in the repo but not in this version's swconst.tlb: {missing_enums}")
    others = [p for p in glob.glob(os.path.join(MANIFESTS, "sw*.json")) if os.path.abspath(p) != os.path.abspath(path)]
    if not others: print("no other version recorded yet: commit this manifest; the next machine with another version compares against it")
    for p in sorted(others):
        other = json.load(open(p, encoding="utf-8"))
        diffs = compare(cur, other)
        print(f"\n### vs SolidWorks {other['year']}: {len(diffs)} difference(s)")
        for d in diffs: print("- " + d)
    print(f"\nnext: update versions/{cur['year']}.md (status, differences, recipes verified on {cur['year']})")
    if "--build" in sys.argv:
        print("\n### check_setup --build")
        r = subprocess.run([sys.executable, os.path.join(SKILLS, "solidworks-native", "check_setup.py"), "--build"])
        if r.returncode: sys.exit(r.returncode)


if __name__ == "__main__":
    main()
