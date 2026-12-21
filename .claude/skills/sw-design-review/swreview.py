"""Audit a SolidWorks part against the design rules (sw-design-rules) and PROPOSE fixes (this module changes nothing).
Checks: rebuild errors, dangling equations, non-round globals and dimensions, design numbers not tied to a global,
unused globals, sketches not fully defined, default feature names, suppressed features.
Status: UNVERIFIED until its first run (dimension walking: IFeature.GetFirstDisplayDimension / GetNextDisplayDimension,
IDimension.SystemValue / GetType / DrivenState - signatures and enums checked against the type library). Log the first run."""
import os, sys, re
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solidworks-native"))
from swlib import *

DEFAULT_NAME = re.compile(r"^(Sketch|3DSketch|Boss-Extrude|Cut-Extrude|Extrude|Revolve|Cut-Revolve|Fillet|Chamfer|Plane|Axis|Mirror|"
                          r"LPattern|CirPattern|Loft|Cut-Loft|Sweep|Cut-Sweep|Shell|Rib|Draft|Hole|M\d+ .*Hole|Split Line|Boundary-Boss)\d+$")
SKIP_TYPES = {"OriginProfileFeature", "MaterialFolder", "HistoryFolder", "SensorFolder", "DocsFolder", "DetailCabinet",
              "SurfaceBodyFolder", "SolidBodyFolder", "EqnFolder", "CommentsFolder", "FavoriteFolder", "SelectionSetFolder",
              "InkMarkupFolder", "EnvFolder", "BlockFolder", "RefPlane", "OriginPoint", "MateReferenceGroupFolder",
              "DisplayStateFolder", "LiveSectionFolder", "MarkupCommentFolder", "AmbientLight", "DirectionLight", "CameraFolder"}


def round_step(v, angular=False):
    """('ok' | 'quarter' | 'odd', proposal). Linear mm: whole mm or 0.1 steps are ok, 0.25 steps are a last resort.
    Angles (deg): whole degrees ok."""
    if angular:
        return ("ok", v) if abs(v - round(v)) < 1e-6 else ("odd", float(round(v)))
    if abs(v * 10 - round(v * 10)) < 1e-6: return "ok", v
    if abs(v * 4 - round(v * 4)) < 1e-6: return "quarter", float(round(v, 1))
    return "odd", float(round(v, 1))


def _globals(P):
    out = []
    for i, txt, g in P.equations():
        if not g: continue
        lhs, rhs = [s.strip() for s in txt.split("=", 1)]
        out.append((i, lhs.strip('"'), rhs))
    return out


def dimensions(P):
    """[(key 'D1@<feature>', value mm or deg, angular, driven_by_equation, feature type)] for every driving dimension"""
    eq_lhs = {txt.split("=", 1)[0].strip().strip('"') for _, txt, _ in P.equations()}
    out = []
    for _, name, typ, sup in P.features():
        if typ in SKIP_TYPES: continue
        f = P.feature(name); dd = f.GetFirstDisplayDimension()
        while dd is not None:
            dm = T(T(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
            if dm is not None and dm.DrivenState != 1:                       # swDimensionDriven = 1 (reference dimension)
                ang = dm.GetType() == 1                                     # swDimensionParamTypeDoubleAngular = 1
                v = dm.SystemValue * (180 / np.pi if ang else 1 / MM)
                key = f"{dm.Name}@{name}"
                out.append((key, v, ang, key in eq_lhs, typ))
            dd = f.GetNextDisplayDimension(dd)
    return out


def audit(P, keep=()):
    """findings: [(severity, what, where, proposal)]; severity 'fix' (breaks a rule) or 'look' (worth a decision).
    keep: names of globals / dimension keys to leave as they are (standard sizes, purchased-part dims) - from the project's CLAUDE.md."""
    keep = set(keep); F = []
    P.rebuild()
    for n, code in P.rebuild_errors(): F.append(("fix", f"rebuild error {code}", n, "fix before anything else"))
    feats = {n for _, n, _, _ in P.features()}
    for i, txt, _ in P.equations():
        m = re.match(r'\s*"D\d+@(.+?)"', txt)
        if m and m.group(1) not in feats: F.append(("fix", "equation points at a deleted feature", txt, "P.clean_equations()"))
    G = _globals(P); all_rhs = " ".join(txt.split("=", 1)[1] for _, txt, _ in P.equations() if "=" in txt)
    for i, name, rhs in G:
        try: v = float(rhs)
        except ValueError: v = None                                         # an expression: derived, judged by its inputs
        if v is not None and name not in keep:
            st, prop = round_step(v)
            if st == "odd": F.append(("fix", f"global not round: {v:g}", name, f"{prop:g} (say which way and why)"))
            if st == "quarter": F.append(("look", f"global on a 0.25 step: {v:g}", name, f"{prop:g} if 0.1 steps will do"))
        if f'"{name}"' not in all_rhs: F.append(("look", "global not used by any equation", name, "delete if really unused"))
    for key, v, ang, driven, typ in dimensions(P):
        if key in keep: continue
        if not driven:
            st, prop = round_step(v, ang)
            unit = "deg" if ang else "mm"
            if st != "ok": F.append(("fix" if st == "odd" else "look", f"dimension not round: {v:.3f} {unit}", key, f"{prop:g}"))
            F.append(("look", f"design number not tied to a global: {v:g} {unit}", key, "link to a global if it is a design choice"))
    for _, name, typ, sup in P.features():
        if typ == "ProfileFeature":
            st = T(P.feature(name).GetSpecificFeature2(), "ISketch").GetConstrainedStatus()
            if st != 3: F.append(("fix", f"sketch not fully defined (status {st})", name, "dimension it, or Fix it if fitted to scan data"))
        if DEFAULT_NAME.match(name): F.append(("fix", "default name", name, "rename for what it is"))
        if sup: F.append(("look", "suppressed", name, "keep, or delete once decided"))
    return F


def report(F, title="Design review"):
    order = {"fix": 0, "look": 1}
    rows = [f"## {title}", f"{sum(f[0] == 'fix' for f in F)} to fix, {sum(f[0] == 'look' for f in F)} to look at", "",
            "| | what | where | proposal |", "|---|---|---|---|"]
    for s, what, where, prop in sorted(F, key=lambda f: (order[f[0]], f[1])):
        rows.append(f"| {s} | {what} | {where} | {prop} |")
    return "\n".join(rows)
