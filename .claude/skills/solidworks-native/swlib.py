"""Small helpers around the SolidWorks COM API (pywin32, early-bound wrappers from the installed SW type library).
Import from a script anywhere:  sys.path.insert(0, <this folder>); from swlib import *
Installed-file lookups (install_dir, enum, tlb_module_file) ask SolidWorks where it is: no hard-coded paths.
The API works in metres; every helper here takes millimetres in MODEL coordinates and converts.
Building: Part(sw, doc).sketch / rect / dim / extrude / cut / loft / mirror (see SKILL.md).
Editing an existing model: attach(path) -> Part, then features(), equations(), set_global(), suppress(), delete(),
rollback_before() / rollback_end(), rebuild_errors(), save_copy()."""
import os, glob
import numpy as np
import pythoncom, pywintypes
import win32com.client
from win32com.client import VARIANT, gencache

def _load_tlb():
    """sldworks.tlb major version = SW year - 1992 (2026 -> 34, 2027 -> 35). Use the newest one registered,
    or the one in the environment variable SW_TLB_MAJOR (e.g. 34 to force 2026 when two versions are installed)."""
    forced = os.environ.get("SW_TLB_MAJOR")
    for major in ([int(forced)] if forced else range(40, 27, -1)):
        try:
            return gencache.EnsureModule("{83A33D31-27C5-11CE-BFD4-00400513BB57}", 0, major, 0), major
        except Exception:
            continue
    raise RuntimeError("no SolidWorks type library registered")
mod, TLB_MAJOR = _load_tlb()
MM = 1e-3
NONE = None                      # typed wrappers take a plain None for "no callout"

def T(o, cls):
    """typed wrapper: late binding confuses SolidWorks properties and methods"""
    if o is None: return None
    return getattr(mod, cls)(getattr(o, "_oleobj_", o))
import re as _re
def signed(e, c):
    """expression for the (positive) distance of a coordinate c whose signed value is expression e"""
    if e is None: return None
    if c > 0: return e
    e = e.strip()
    if e.startswith("-") and _re.fullmatch(r'"\w+"|[\d.]+|\(.*\)', e[1:].strip()): return e[1:].strip()
    return f"-({e})"

def arr(vals): return VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(v) for v in vals])
def byref_int(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)

def app():
    """the running SolidWorks (started if needed) of the SAME version as the loaded type library, so API and program match
    when two versions are installed; falls back to whichever SolidWorks is registered"""
    try:
        o = win32com.client.Dispatch(f"SldWorks.Application.{TLB_MAJOR}")
    except pythoncom.com_error:
        o = win32com.client.Dispatch("SldWorks.Application")
    sw = T(o, "ISldWorks"); sw.Visible = True
    return sw

def attach(path=None):
    """Connect to SolidWorks and return a Part for an existing document: the open one with this path, else open it
    (path=None: the active document). Starts SolidWorks if it is not running."""
    sw = app()
    if path is None:
        doc = T(sw.ActiveDoc, "IModelDoc2")
        if doc is None: raise RuntimeError("no active document in SolidWorks")
    else:
        path = os.path.abspath(path)
        doc = T(sw.GetOpenDocumentByName(path), "IModelDoc2")
        if doc is None:
            typ = {".sldprt": 1, ".sldasm": 2, ".slddrw": 3}[os.path.splitext(path)[1].lower()]
            r = sw.OpenDoc6(path, typ, 1, "", 0, 0)                     # swOpenDocOptions_Silent; out-params come back in a tuple
            doc = T(r[0] if isinstance(r, tuple) else r, "IModelDoc2")
            if doc is None: raise RuntimeError(f"could not open {path} (result {r})")
        sw.ActivateDoc3(os.path.basename(path), False, 0, 0)
    if doc.GetType() != 1: return sw, doc                              # assemblies: raw doc (Part is for parts)
    return Part(sw, doc)


# ---------------------------------------------------------------- finding SolidWorks' own files (no hard-coded paths)
def install_dir(sw=None):
    """SolidWorks install folder, asked from the running SolidWorks (e.g. ...\\SOLIDWORKS Corp\\SOLIDWORKS)"""
    sw = sw or app()
    return os.path.dirname(sw.GetExecutablePath())

def tlb_dir():
    """folder of the loaded version's sldworks.tlb / swconst.tlb, from the registry (SolidWorks need not be running)"""
    p = pythoncom.QueryPathOfRegTypeLib(pywintypes.IID("{83A33D31-27C5-11CE-BFD4-00400513BB57}"), TLB_MAJOR, 0, 0)
    return os.path.dirname(p.rstrip("\x00"))

def tlb_module_file():
    """the generated Python module of the SolidWorks type library: every method with its argument count and in/out flags"""
    return mod.__file__

_ENUMS = {}
def enum(name, sw=None):
    """{member: value} of a SolidWorks enum (e.g. enum("swEndConditions_e")), read from the installed swconst.tlb.
    Use this instead of recalling enum values (LOG E-017)."""
    if not _ENUMS:
        tl = pythoncom.LoadTypeLib(os.path.join(tlb_dir(), "swconst.tlb"))     # same version as the API in use
        for i in range(tl.GetTypeInfoCount()):
            ti = tl.GetTypeInfo(i); ta = ti.GetTypeAttr()
            if ta.typekind == pythoncom.TKIND_ENUM:
                _ENUMS[tl.GetDocumentation(i)[0]] = {ti.GetNames(ti.GetVarDesc(k).memid)[0]: ti.GetVarDesc(k).value for k in range(ta.cVars)}
    if name in _ENUMS: return _ENUMS[name]
    hits = [n for n in _ENUMS if name.lower() in n.lower()]
    raise KeyError(f"no enum {name}; similar: {hits[:10]}")


def new_part(sw):
    t = sw.GetUserPreferenceStringValue(8)            # swDefaultTemplatePart
    if not t or not os.path.exists(t):
        root = os.environ.get("ProgramData", r"C:\ProgramData")
        c = glob.glob(os.path.join(root, "SOLIDWORKS", "**", "*.prtdot"), recursive=True)
        if not c: raise RuntimeError("no part template found: set one in SolidWorks (Options > Default Templates)")
        t = c[0]
    doc = T(sw.NewDocument(t, 0, 0, 0), "IModelDoc2")
    if doc is None: raise RuntimeError("NewDocument failed")
    return doc


class Part:
    def __init__(self, sw, doc):
        self.sw, self.doc = sw, doc
        self.fm, self.sm, self.ext = doc.FeatureManager, doc.SketchManager, doc.Extension
        self.sm.AddToDB = True
        self.sm.DisplayWhenAdded = False
        self._xf = None; self.normals = {}; self.sk_alias = {}
        self.plane_names = {"front": self._std(1), "top": self._std(2), "right": self._std(3)}

    def _std(self, k):                      # the k-th RefPlane feature (Front, Top, Right in the default template)
        n, f = 0, T(self.doc.FirstFeature(), "IFeature")
        while f is not None:
            if f.GetTypeName2() == "RefPlane":
                n += 1
                if n == k: return f.Name
            f = T(f.GetNextFeature(), "IFeature")
        raise RuntimeError("no std plane")

    # ---------------------------------------------------------------- selection
    def clear(self): self.doc.ClearSelection2(True)
    def sel(self, name, typ, append=False, mark=0):
        ok = self.ext.SelectByID2(name, typ, 0, 0, 0, append, mark, NONE, 0)
        if not ok: raise RuntimeError(f"could not select {typ} {name}")
    def sel_at(self, typ, P, append=False, mark=0):
        ok = self.ext.SelectByID2("", typ, P[0] * MM, P[1] * MM, P[2] * MM, append, mark, NONE, 0)
        if not ok: raise RuntimeError(f"nothing ({typ}) at {P}")
    def select_region(self, sketch_name, how="most_edges", mark=4):
        f = T(T(self.doc, "IPartDoc").FeatureByName(sketch_name), "IFeature")
        sk = T(f.GetSpecificFeature2(), "ISketch")
        regs = [T(r, "ISketchRegion") for r in (sk.GetSketchRegions() or [])]
        r = max(regs, key=lambda r_: r_.GetEdgesCount())
        sd = T(T(self.doc.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData"); sd.Mark = mark
        if not r.Select2(False, sd): raise RuntimeError("region select failed")
    def sel_plane(self, p, append=False, mark=0): self.sel(self.plane_names.get(p, p), "PLANE", append, mark)

    # ---------------------------------------------------------------- planes
    def _snap(self):
        """feature names now - pair with _new() to find what an operation created (works under rollback, LOG E-019)"""
        return {n for _, n, _, _ in self.features()}
    def _new(self, before, kind=None):
        """the single feature created since _snap() (optionally of type kind, e.g. 'ProfileFeature')"""
        new = [(n, t) for _, n, t, _ in self.features() if n not in before and (kind is None or t == kind)]
        if len(new) != 1: raise RuntimeError(f"expected one new {kind or 'feature'}, found {new}")
        return self.feature(new[0][0])

    def offset_plane(self, base, dist_mm, name):
        """Plane parallel to base at dist_mm along its normal (front: +Z, top: +Y, right: +X)."""
        self.clear(); self.sel_plane(base)
        before = self._snap()
        flip = 0 if dist_mm >= 0 else 256            # swRefPlaneReferenceConstraint_OptionFlip
        rp = self.fm.InsertRefPlane(8 | flip, abs(dist_mm) * MM, 0, 0, 0, 0)
        if rp is None: raise RuntimeError(f"plane {name} failed")
        f = self._new(before, "RefPlane")
        f.Name = name; self.plane_names[name] = name; self.clear()
        return name

    # ---------------------------------------------------------------- sketches
    def sketch(self, plane, name=None):
        self.clear(); self.sel_plane(plane)
        self._sk_before = self._snap()
        self.sm.InsertSketch(True)
        sk = T(self.doc.GetActiveSketch2(), "ISketch")
        m = T(sk.ModelToSketchTransform, "IMathTransform").ArrayData   # 3x3 rotation (row-major), translation, scale
        R = np.array(m[:9]).reshape(3, 3); t = np.array(m[9:12]); s = m[12]
        self._xf = (R, t, s); self._sk_name = name; self._sk_normal = R[:, 2].copy()
        return sk

    def p(self, P):
        """model point (mm) -> sketch-space point (m); SolidWorks MathTransform: row vector * R * s + t"""
        R, t, s = self._xf
        return (np.asarray(P, float) * MM) @ R * s + t

    def line(self, a, b):
        pa, pb = self.p(a), self.p(b)
        return self.sm.CreateLine(pa[0], pa[1], 0, pb[0], pb[1], 0)
    def polyline(self, pts, close=True):
        pts = list(pts) + ([pts[0]] if close else [])
        return [self.line(a, b) for a, b in zip(pts[:-1], pts[1:])]
    def spline(self, pts):
        flat = []
        for P in pts:
            q = self.p(P); flat += [q[0], q[1], 0.0]
        return self.sm.CreateSpline2(arr(flat), False)
    def circle(self, c, r_mm):
        q = self.p(c)
        return self.sm.CreateCircleByRadius(q[0], q[1], 0, r_mm * MM)
    def arc3(self, a, b, mid):
        qa, qb, qm = self.p(a), self.p(b), self.p(mid)
        return self.sm.Create3PointArc(qa[0], qa[1], 0, qb[0], qb[1], 0, qm[0], qm[1], 0)
    def polygon(self, c, corner, n=6):
        qc, qv = self.p(c), self.p(corner)
        return self.sm.CreatePolygon(qc[0], qc[1], 0, qv[0], qv[1], 0, n, False)
    def end_sketch(self):
        self.sm.InsertSketch(True)
        f = self._new(self._sk_before, "ProfileFeature")     # not FeatureByPositionReverse: wrong under rollback (LOG E-019)
        if self._sk_name:
            f.Name = self._sk_name + " sketch"
            if f.Name != self._sk_name + " sketch": raise RuntimeError(f"could not name sketch {self._sk_name} sketch")
            self.sk_alias[self._sk_name] = f.Name
        self.normals[f.Name] = self._sk_normal
        self.last_sketch = f.Name
        self._xf = None
        return f.Name

    # ---------------------------------------------------------------- features
    def _named(self, f, name, what):
        if f is None: raise RuntimeError(f"{what} '{name}' failed")
        f = T(f, "IFeature"); f.Name = name
        if f.Name != name: raise RuntimeError(f"could not name {what} '{name}' (got {f.Name})")
        self.clear(); return name

    def _dir(self, sketch, toward):
        sketch = self.sk_alias.get(sketch, sketch)
        return toward is not None and float(np.dot(self.normals[sketch], toward)) < 0

    def extrude(self, sketch, name, d1, d2=0.0, toward=None, mid=False, end1=0, end2=0, merge=True, both=False, up_to=None, offset_reverse=False):
        """Boss-extrude. end (swEndConditions_e): 0 blind, 1 through all, 2 through next, 3 up to vertex, 4 up to surface,
        5 offset from surface, 6 mid plane, 7 up to body, 10 up to selection, 11 up to next."""
        self.clear(); self.sel(self.sk_alias.get(sketch, sketch), "SKETCH", False, 0)
        if up_to: self.sel_at(up_to[0], up_to[1], True, 1)
        t1 = 6 if mid else end1
        f = self.fm.FeatureExtrusion3(not both, False, self._dir(sketch, toward), t1, end2 if both else 0, d1 * MM, d2 * MM, False, False, False, False,
                                      0, 0, offset_reverse, False, False, False, merge, True, True, 0, 0, False)
        return self._named(f, name, "extrude")

    def cut(self, sketch, name, d1, d2=0.0, toward=None, end1=0, end2=0, both=False, mid=False, region=None):
        """Cut-extrude. end 1 = through all. (A cut runs against the sketch normal by default, hence the not.)"""
        self.clear()
        if region is not None:            # "most_edges": the sketch region with the longest boundary (e.g. circle minus islands)
            self.select_region(self.sk_alias.get(sketch, sketch), region)
        else:
            self.sel(self.sk_alias.get(sketch, sketch), "SKETCH", False, 0)
        t1 = 6 if mid else end1
        f = self.fm.FeatureCut4(not both, False, not self._dir(sketch, toward), t1, end2 if both else 0, d1 * MM, d2 * MM, False, False, False, False,
                                0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        return self._named(f, name, "cut")

    def loft(self, sketches, name, cut=False):
        self.clear()
        for k, s in enumerate(sketches): self.sel(self.sk_alias.get(s, s), "SKETCH", k > 0, 1)
        if cut:
            f = self.fm.InsertCutBlend(False, True, False, 1, 0, 0, False, 0, 0, 0, True, True)
        else:
            f = self.fm.InsertProtrusionBlend2(False, True, False, 1, 0, 0, 1, 1, True, True, False, 0, 0, 0, True, True, True, 0)
        return self._named(f, name, "loft")

    def mirror(self, features, plane, name):
        self.clear()
        self.sel_plane(plane, False, 2)
        for f in features: self.sel(f, "BODYFEATURE", True, 1)
        f = self.fm.InsertMirrorFeature2(False, False, False, False, 0)
        return self._named(f, name, "mirror")

    # ---------------------------------------------------------------- dimensions, relations, equations
    # Geometry is drawn at its exact value first; dimensions then measure it and equations tie them to global
    # variables, so nothing moves when the equations solve.
    def init_dims(self):
        self.sw.SetUserPreferenceToggle(10, False)     # swInputDimValOnCreate: no value pop-up per dimension
        self.eqm = T(self.doc.GetEquationMgr(), "IEquationMgr")
        self.pending = []                              # (dimension name inside the open sketch, expression)
        self.status = {}

    def var(self, name, value):
        """global variable "name" = value (mm)"""
        i = self.eqm.Add2(-1, f'"{name}" = {value:.4f}', True)
        if i < 0: raise RuntimeError(f"global variable {name} refused")

    def equation(self, lhs, expr):
        i = self.eqm.Add2(-1, f'"{lhs}" = {expr}', True)
        if i < 0: raise RuntimeError(f"equation {lhs} = {expr} refused")

    def link_feature(self, feature, expr, dim="D1", value=1.0):
        """tie a feature / plane dimension (extrude depth, plane offset) to an expression; value = its signed size"""
        self.equation(f"{dim}@{feature}", signed(expr, value))

    def poly(self, pts, close=True):
        """connected lines through model points (end points merged), returns the segments"""
        segs = [self.seg(s) for s in self.polyline(pts, close)]
        n = len(segs)
        for i in range(n if close else n - 1):
            a = T(T(segs[i], "ISketchLine").GetEndPoint2(), "ISketchPoint")
            b = T(T(segs[(i + 1) % n], "ISketchLine").GetStartPoint2(), "ISketchPoint")
            if a.GetID() != b.GetID():
                self.clear(); a.Select4(False, None); b.Select4(True, None); self.doc.SketchAddConstraints("sgMERGEPOINTS"); self.clear()
        return segs

    @staticmethod
    def seg(o): return T(o, "ISketchSegment")

    def _seg_ends(self, s):
        """model-space end points (mm) of a sketch line"""
        ln = T(s, "ISketchLine")
        a, b = T(ln.GetStartPoint2(), "ISketchPoint"), T(ln.GetEndPoint2(), "ISketchPoint")
        return self.s2m([a.X, a.Y, 0]), self.s2m([b.X, b.Y, 0]), a, b

    def s2m(self, q):
        """sketch-space point (m) -> model point (mm)"""
        R, t, s = self._xf
        return ((np.asarray(q, float) - t) / s) @ R.T / MM

    def _place(self, P_mm, off=(0, 0, 0)):
        q = (np.asarray(P_mm, float) + off) * MM
        return q

    def dim(self, picks, at_mm, expr=None):
        """picks: list of objects to select (segments, points) or ('PLANE', name); dimension text near at_mm"""
        self.clear()
        for k, o in enumerate(picks):
            if isinstance(o, tuple) and o[0] == "PLANE":
                self.sel_plane(o[1], True, 0)
            else:
                o.Select4(k > 0, None)
        q = self._place(at_mm)
        dd = self.doc.AddDimension2(q[0], q[1], q[2])
        if dd is None: raise RuntimeError(f"dimension failed at {at_mm}")
        dm = T(T(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        if expr is not None: self.pending.append((dm.Name, expr))
        self.clear()
        return dm

    def relate(self, objs, rel):
        self.clear()
        for k, o in enumerate(objs): o.Select4(k > 0, None)
        self.doc.SketchAddConstraints(rel)
        self.clear()

    def fix_all(self):
        """Fixed relation on every entity of the open sketch: for geometry fitted to scanned / measured data"""
        sk = T(self.doc.GetActiveSketch2(), "ISketch")
        segs = sk.GetSketchSegments() or []
        self.clear()
        for k, s in enumerate(segs): T(s, "ISketchSegment").Select4(k > 0, None)
        self.doc.SketchAddConstraints("sgFIXED")
        self.clear()
        pts = sk.GetSketchPoints2() or []
        for k, pt in enumerate(pts): T(pt, "ISketchPoint").Select4(k > 0, None)
        if pts: self.doc.SketchAddConstraints("sgFIXED")
        self.clear()

    def std_ref_planes(self):
        """the two standard planes perpendicular to the open sketch: [(name, model axis index)]"""
        n = np.abs(self._sk_normal)
        k = int(np.argmax(n))                         # 0: X (right-type plane), 1: Y (top-type), 2: Z (front-type)
        names = {0: ("right", 0), 1: ("top", 1), 2: ("front", 2)}
        return [names[a] for a in range(3) if a != k]

    def _axis_hv(self, d_model):
        """'sgHORIZONTAL2D' if a model direction is the sketch x axis, else 'sgVERTICAL2D'"""
        R = self._xf[0]
        sx = R[:, 0]
        return "sgHORIZONTAL2D" if abs(np.dot(sx, d_model)) > 0.99 else "sgVERTICAL2D"

    def rect(self, a, b, L=None, pos=None, tag=""):
        """Corner rectangle between model points a, b (mm) in the open sketch, fully defined:
        L = {axis: expr} lengths along model axes (0 X, 1 Y, 2 Z); pos = {axis: (signed expr of the low edge, of the high edge)}."""
        L, pos = L or {}, pos or {}
        qa, qb = self.p(a), self.p(b)
        segs = self.sm.CreateCornerRectangle(qa[0], qa[1], 0, qb[0], qb[1], 0)
        lines = [self.seg(s) for s in segs]
        info = []
        for s in lines:
            pa, pb, _, _ = self._seg_ends(s)
            d = pb - pa; ax = int(np.argmax(np.abs(d)))
            info.append((s, pa, pb, ax))
        refs = self.std_ref_planes()
        axes = [ax for _, ax in refs]
        mid = (np.asarray(a, float) + np.asarray(b, float)) / 2
        # lengths: one edge along each in-plane axis
        for ax in axes:
            s, pa, pb, _ = next(i for i in info if i[3] == ax)
            off = np.zeros(3); off[[x for x in axes if x != ax][0]] = 4.0
            self.dim([s], (pa + pb) / 2 + off, L.get(ax))
        # positions: edge perpendicular to the axis nearest its reference plane
        for name, ax in refs:
            cands = [i for i in info if i[3] != ax]           # edges whose coordinate along ax is constant
            s, pa, pb, _ = min(cands, key=lambda i: abs(i[1][ax]))
            c = pa[ax]
            if abs(c) < 1e-6:                                 # edge lies on the plane: collinear with its trace
                self.clear(); s.Select4(False, None); self.sel_plane(name, True, 0); self.doc.SketchAddConstraints("sgCOLINEAR"); self.clear()
                continue
            e = pos.get(ax)                                   # (signed expr of the low edge, of the high edge)
            if e is not None:
                lo, hi = sorted([float(np.asarray(a)[ax]), float(np.asarray(b)[ax])])
                e = e[0] if abs(c - lo) < abs(c - hi) else e[1]
            expr = signed(e, c)
            at = (pa + pb) / 2; at = at.copy(); at[ax] = c / 2
            self.dim([s, ("PLANE", name)], at, expr)
        return lines

    def circle_dims(self, c, r_mm, D_expr=None, pos=None, fix_center=False, equal_to=None):
        """circle with diameter dimension (or Equal to another circle) and centre dims to the reference planes
        (pos = {axis: signed expr}) or a Fixed centre"""
        s = self.seg(self.circle(c, r_mm))
        arc = T(s, "ISketchArc"); cp = T(arc.GetCenterPoint2(), "ISketchPoint")
        if equal_to is not None: self.relate([s, equal_to], "sgSAMELENGTH")
        else:
            at = np.asarray(c, float) + np.array([r_mm + 3, 0, 0]) * 0 + 0
            self.dim([s], np.asarray(c, float) + self._inplane_offset(r_mm + 3), D_expr)
        if fix_center: self.relate([cp], "sgFIXED")
        else:
            for name, ax in self.std_ref_planes():
                v = c[ax]
                if abs(v) < 1e-6:
                    self.clear(); cp.Select4(False, None); self.sel_plane(name, True, 0); self.doc.SketchAddConstraints("sgCOINCIDENT"); self.clear(); continue
                e = (pos or {}).get(ax)
                at = np.asarray(c, float) + self._side(ax, 6.0); at[ax] = v / 2
                self.dim([cp, ("PLANE", name)], at, signed(e, v))
        return s

    def _side(self, ax, d):
        """offset d along the other in-plane axis (to place dimension text beside a point)"""
        o = np.zeros(3); o[[a_ for _, a_ in self.std_ref_planes() if a_ != ax][0]] = d; return o

    def _inplane_offset(self, d):
        ax = self.std_ref_planes()[0][1]; o = np.zeros(3); o[ax] = d; return o

    def hexagon(self, c, af, along_axis, AF_expr=None, pos=None):
        """hexagon (flats parallel to model axis along_axis) with across-flats dim, flat orientation, centre dims"""
        R = af / np.sqrt(3)
        vertex = np.asarray(c, float).copy(); vertex[along_axis] += R          # a vertex on the axis -> flats parallel to it
        qc, qv = self.p(c), self.p(vertex)
        segs = [self.seg(s) for s in self.sm.CreatePolygon(qc[0], qc[1], 0, qv[0], qv[1], 0, 6, False)]
        lines, circ = [], None
        for s in segs:
            if s.GetType() == 0 and not s.ConstructionGeometry: lines.append(s)
            elif s.GetType() == 1: circ = s
        flats = []
        for s in lines:
            pa, pb, _, _ = self._seg_ends(s)
            d = (pb - pa) / np.linalg.norm(pb - pa)
            if abs(d[along_axis]) > 0.99: flats.append((s, pa, pb))
        (s1, a1, b1), (s2, a2, b2) = flats[:2]
        self.relate([s1], self._axis_hv(np.eye(3)[along_axis]))
        self.dim([s1, s2], (a1 + b1) / 2 * 0.5 + (a2 + b2) / 2 * 0.5 + 0, AF_expr)
        cp = T(T(circ, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
        for name, ax in self.std_ref_planes():
            v = c[ax]; e = (pos or {}).get(ax)
            if abs(v) < 1e-6:                                  # centre on the plane
                self.clear(); cp.Select4(False, None); self.sel_plane(name, True, 0); self.doc.SketchAddConstraints("sgCOINCIDENT"); self.clear(); continue
            at = np.asarray(c, float) + self._side(ax, 6.0); at[ax] = v / 2
            self.dim([cp, ("PLANE", name)], at, signed(e, v))
        return lines

    def end_dims(self):
        """after end_sketch: write the pending sketch-dimension equations, record the constrained status"""
        name = self.last_sketch
        for dn, e in self.pending: self.equation(f"{dn}@{name}", e)
        self.pending = []
        f = T(T(self.doc, "IPartDoc").FeatureByName(name), "IFeature")
        sk = T(f.GetSpecificFeature2(), "ISketch")
        st = sk.GetConstrainedStatus()
        self.status[name] = st
        return st

    # ---------------------------------------------------------------- editing an existing model
    def features(self, sketches=True):
        """the feature tree in order: [(index, name, type, suppressed)]"""
        out, f, i = [], T(self.doc.FirstFeature(), "IFeature"), 0
        while f is not None:
            tn = f.GetTypeName2()
            if sketches or tn not in ("ProfileFeature", "3DProfileFeature"):
                sup = f.IsSuppressed2(1, None)
                out.append((i, f.Name, tn, bool(sup[0]) if isinstance(sup, (list, tuple)) and sup else bool(sup)))
            f = T(f.GetNextFeature(), "IFeature"); i += 1
        return out

    def feature(self, name):
        f = T(T(self.doc, "IPartDoc").FeatureByName(name), "IFeature")
        if f is None: raise RuntimeError(f"no feature '{name}'")
        return f

    def equations(self):
        """[(index, text, is_global_variable)], e.g. '"WALL_T" = 4.0000'"""
        self.eqm = T(self.doc.GetEquationMgr(), "IEquationMgr")
        return [(i, self.eqm.Equation(i), bool(self.eqm.GlobalVariable(i))) for i in range(self.eqm.GetCount())]

    def set_global(self, name, value):
        """change an existing global variable (value: number in mm, or an expression string) and rebuild"""
        for i, txt, glob_ in self.equations():
            if glob_ and txt.split("=")[0].strip().strip('"') == name:
                rhs = value if isinstance(value, str) else f"{value:.4f}"
                self.eqm.SetEquation(i, f'"{name}" = {rhs}')       # property put (LOG E-007)
                self.eqm.EvaluateAll(); self.rebuild()
                return self.equations()[i][1]
        raise RuntimeError(f"no global variable {name}")

    def _sel_feature(self, names, append=False):
        self.clear()
        for k, n in enumerate(names):
            if not self.feature(n).Select2(append or k > 0, 0): raise RuntimeError(f"could not select {n}")

    def suppress(self, names, on=True):
        """suppress / unsuppress features (reversible - prefer this to delete while the user decides)"""
        self._sel_feature(names)
        ok = self.doc.EditSuppress2() if on else self.doc.EditUnsuppress2()
        self.clear(); return ok

    def delete(self, names, children=False):
        """delete features (absorbed sketches go with them); children=True also deletes dependants"""
        self._sel_feature(names)
        opt = 2 | (1 if children else 0)   # swDelete_Absorbed = 2, swDelete_Children = 1 (swconst.tlb, see LOG E-017)
        ok = self.ext.DeleteSelection2(opt); self.clear()
        self.clean_equations()             # SolidWorks keeps the deleted dimensions' equations as errors (LOG E-018)
        return ok

    def clean_equations(self):
        """remove equations whose "D#@<feature or sketch>" target no longer exists; returns the removed texts"""
        import re as _r
        feats = {n for _, n, _, _ in self.features()}
        gone = []
        for i, t, g in reversed(self.equations()):
            m = _r.match(r'\s*"D\d+@(.+?)"', t)
            if m and m.group(1) not in feats:
                self.eqm.Delete(i); gone.append(t)
        if gone: self.eqm.EvaluateAll()
        return gone

    def rollback_before(self, name):
        """move the rollback bar to just above feature `name`; new features are then inserted there"""
        return self.fm.EditRollback(3, name)       # swMoveRollbackBarToBeforeFeature = 3 (4 = AfterFeature; LOG E-017)

    def rollback_end(self):
        return self.fm.EditRollback(1, "")         # swMoveRollbackBarToEnd

    def rebuild_errors(self):
        """[(feature, error code)] for features that failed in the last rebuild (empty = clean)"""
        bad, f = [], T(self.doc.FirstFeature(), "IFeature")
        while f is not None:
            code = f.GetErrorCode2()                       # [out] IsWarning comes back in a tuple
            code = code[0] if isinstance(code, (list, tuple)) else code
            if code: bad.append((f.Name, code))
            f = T(f.GetNextFeature(), "IFeature")
        return bad

    def save(self):
        r = self.doc.Save3(1, 0, 0)                 # swSaveAsOptions_Silent -> (ok, errors, warnings)
        return r[0] if isinstance(r, tuple) else r

    def save_copy(self, path):
        """Save As Copy (the open document keeps its name): for a backup before editing, or STEP/STL exports"""
        r = self.ext.SaveAs3(path, 0, 1 | 2, None, None, 0, 0)   # Silent | Copy -> (ok, errors, warnings)
        return r[0] if isinstance(r, tuple) else r

    def rebuild(self): return self.doc.ForceRebuild3(False)
    def volume_cm3(self):
        mp = T(self.ext.CreateMassProperty(), "IMassProperty")
        return mp.Volume * 1e6 if mp is not None else float("nan")
    def bbox(self):
        pd = T(self.doc, "IPartDoc")
        return np.array(pd.GetPartBox(True)) / MM
