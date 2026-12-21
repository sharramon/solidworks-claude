"""Measurements a person can model with: hole centres and hole-to-hole distances, X/Y/Z size of features and sketches,
clearance to a mating part. In SolidWorks (exact B-rep) where possible; STL + numpy only for fit against meshes (scans).
All values mm, in the PART frame unless a function says otherwise. Nothing is hard-coded: paths come from the caller.
Status: the B-rep functions (holes, feature_extent, sketch_extent) are UNVERIFIED until their first run - log it (sw-api-errorlog).
The STL functions are the verified wing-clearance method (LOG E-012, E-022)."""
import os, sys, struct, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solidworks-native"))
from swlib import *

# ---------------------------------------------------------------- in SolidWorks (exact)
def _bodies(P):
    return [T(b, "IBody2") for b in (T(P.doc, "IPartDoc").GetBodies2(0, True) or [])]     # swSolidBody = 0, visible only


def holes(P, min_d=0.5, max_d=100.0):
    """Every cylindrical face as a hole or boss: [{d, centre, axis, kind}] (mm). centre = the axis point nearest the part origin,
    so two parallel holes' centres differ only across the axis. kind 'hole' = material outside the cylinder (FaceInSurfaceSense False).
    Split half-cylinders are merged."""
    out = []
    for b in _bodies(P):
        for f in (b.GetFaces() or []):
            f = T(f, "IFace2"); s = T(f.GetSurface(), "ISurface")
            if not s.IsCylinder(): continue
            c = np.array(s.CylinderParams)                     # origin xyz, axis xyz, radius (m)
            o, a, r = c[:3] / MM, c[3:6] / np.linalg.norm(c[3:6]), c[6] / MM
            if a[np.argmax(np.abs(a))] < 0: a = -a             # one sign per axis direction
            o = o - np.dot(o, a) * a                           # axis point nearest the origin
            d = 2 * r
            if not (min_d <= d <= max_d): continue
            kind = "boss" if f.FaceInSurfaceSense() else "hole"
            if any(np.allclose(o, h["centre"], atol=0.01) and np.allclose(a, h["axis"], atol=1e-4) and abs(d - h["d"]) < 0.01 for h in out):
                continue
            out.append({"d": d, "centre": o, "axis": a, "kind": kind})
    return out


def hole_distances(hs):
    """centre-to-centre distance between every pair of PARALLEL holes, measured across their axis: [(i, j, dist, dx, dy, dz)]"""
    res = []
    for (i, h1), (j, h2) in itertools.combinations(enumerate(hs), 2):
        if abs(abs(np.dot(h1["axis"], h2["axis"])) - 1) > 1e-4: continue
        v = h2["centre"] - h1["centre"]; v = v - np.dot(v, h1["axis"]) * h1["axis"]
        res.append((i, j, float(np.linalg.norm(v)), *v))
    return res


def feature_extent(P, name):
    """(min xyz, max xyz, size xyz) mm of the faces a feature made - its X/Y/Z footprint. Box per face, so loose on splines."""
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for f in (P.feature(name).GetFaces() or []):
        bx = np.array(T(f, "IFace2").GetBox()) / MM
        lo = np.minimum(lo, bx[:3]); hi = np.maximum(hi, bx[3:6])
    if not np.isfinite(lo).all(): raise RuntimeError(f"feature '{name}' has no faces (a sketch, plane, or suppressed?)")
    return lo, hi, hi - lo


def sketch_extent(P, name):
    """(min xyz, max xyz, size xyz) mm of a sketch's points (end points, centres) in the part frame. Arcs may bulge past their points."""
    sk = T(P.feature(name).GetSpecificFeature2(), "ISketch")
    m = T(sk.ModelToSketchTransform, "IMathTransform").ArrayData
    R = np.array(m[:9]).reshape(3, 3); t = np.array(m[9:12]); s = m[12]
    pts = []
    for p in (sk.GetSketchPoints2() or []):
        p = T(p, "ISketchPoint"); pts.append(((np.array([p.X, p.Y, p.Z]) - t) / s) @ R.T / MM)
    pts = np.array(pts)
    return pts.min(0), pts.max(0), pts.max(0) - pts.min(0)


def body_extent(P):
    """overall X/Y/Z size of the solid bodies (GetBodyBox: loose on splines)"""
    bx = np.array([np.array(b.GetBodyBox()) / MM for b in _bodies(P)])
    lo, hi = bx[:, :3].min(0), bx[:, 3:6].max(0)
    return lo, hi, hi - lo


# ---------------------------------------------------------------- reporting
def r01(v):
    """round for a report: 0.1 mm"""
    return float(np.round(v, 1))


def hole_table(hs):
    """markdown table: id, kind, d, centre x/y/z, axis"""
    ax = lambda a: "XYZ"[int(np.argmax(np.abs(a)))] if np.max(np.abs(a)) > 0.999 else "(%.2f %.2f %.2f)" % tuple(a)
    rows = ["| # | kind | d | x | y | z | axis |", "|---|---|---|---|---|---|---|"]
    for i, h in enumerate(hs):
        c = h["centre"]; rows.append(f"| {i} | {h['kind']} | {r01(h['d'])} | {r01(c[0])} | {r01(c[1])} | {r01(c[2])} | {ax(h['axis'])} |")
    return "\n".join(rows)


def extent_row(name, ext):
    lo, hi, sz = ext
    return f"| {name} | {r01(sz[0])} | {r01(sz[1])} | {r01(sz[2])} | {r01(lo[0])}..{r01(hi[0])} | {r01(lo[1])}..{r01(hi[1])} | {r01(lo[2])}..{r01(hi[2])} |"


EXTENT_HEADER = "| feature | X size | Y size | Z size | X from..to | Y from..to | Z from..to |\n|---|---|---|---|---|---|---|"


# ---------------------------------------------------------------- meshes (fit against scans / other parts)
def read_stl(path):
    """triangles (n, 3, 3) float, binary or ASCII STL, file units"""
    raw = open(path, "rb").read()
    if len(raw) > 84:
        n = struct.unpack("<I", raw[80:84])[0]
        if 84 + n * 50 == len(raw):
            dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.frombuffer(raw[84:84 + n * 50], dtype=dt)["v"].astype(float)
    v = [list(map(float, l.split()[1:4])) for l in raw.decode(errors="ignore").splitlines() if l.strip().startswith("vertex")]
    return np.array(v).reshape(-1, 3, 3)


def component_transform(asm_doc, comp_name):
    """(R, t_mm) of an assembly component: p_asm = p_part @ R + t (LOG E-022). comp_name like 'head_mount-1'."""
    a = T(asm_doc, "IAssemblyDoc")
    for c in (a.GetComponents(False) or []):
        c = T(c, "IComponent2")
        if c.Name2 == comp_name or c.Name2.endswith("/" + comp_name):
            m = np.array(T(c.Transform2, "IMathTransform").ArrayData)
            return m[:9].reshape(3, 3), m[9:12] / MM
    raise KeyError(comp_name)


def to_frame(tris, R, t):
    """part-frame triangles (mm) -> assembly frame"""
    return (tris.reshape(-1, 3) @ R + t).reshape(-1, 3, 3)


def ray_clearance(tris, origins, direction):
    """free distance from each origin along `direction` to the first triangle hit (inf = nothing). Moller-Trumbore, mm."""
    d = np.asarray(direction, float); d = d / np.linalg.norm(d)
    A, B, C = tris[:, 0], tris[:, 1], tris[:, 2]; e1, e2 = B - A, C - A
    p = np.cross(d, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    out = []
    for o in np.atleast_2d(origins):
        s = o - A; u = (s * p).sum(1) * inv; q = np.cross(s, e1); v = (q @ d) * inv; t = (e2 * q).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
        out.append(t[hit].min() if hit.any() else np.inf)
    return np.array(out)


def mesh_extent(tris):
    v = tris.reshape(-1, 3); return v.min(0), v.max(0), v.max(0) - v.min(0)
