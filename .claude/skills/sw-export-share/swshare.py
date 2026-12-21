"""Export and share SolidWorks models: STEP / STL / screenshots, and copies saved for an older SolidWorks version.
Every path is passed in by the caller (relative to the project or from its CLAUDE.md) - nothing is hard-coded here.
Recipes and the failures behind them: ../solidworks-native/RECIPES.md, ../sw-api-errorlog/log/ (E-012, E-020, E-024, E-025)."""
import os, sys, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solidworks-native"))
from swlib import *

# file version numbers for IAdvancedSaveAsOptions.SaveAsPreviousVersion (LOG E-020/E-024): other values are SILENTLY ignored
# verified from 2027: 19000 (2026), 18000 (2025); 17000 was ignored there (three releases back). 2024 from a 2026 install: unverified.
FILE_VERSION = {2024: 17000, 2025: 18000, 2026: 19000, 2027: 20000}


def _doc(path):
    r = attach(path)
    return T(r[1] if isinstance(r, tuple) else r.doc, "IModelDoc2")


def export(path, out_dir, names):
    """Save As Copy of one part/assembly to each file name in `names` (extension picks the format: .step .stl .x_t .jpg ...).
    The open document keeps its name. Returns [(file, ok, size_kB)]."""
    os.makedirs(out_dir, exist_ok=True)
    doc = _doc(path); ext = T(doc.Extension, "IModelDocExtension"); out = []
    for n in names:
        f = os.path.join(out_dir, n)
        r = ext.SaveAs3(f, 0, 1 | 2, None, None, 0, 0)                 # Silent | Copy -> (ok, errors, warnings)
        ok = r[0] if isinstance(r, tuple) else r
        out.append((n, bool(ok), os.path.getsize(f) // 1024 if os.path.exists(f) else None))
    return out


def file_version(path, sw=None):
    """'19000[2026/280]'-style last entry of the file's version history (19000 = SolidWorks 2026)"""
    sw = sw or app(); h = sw.VersionHistory(os.path.abspath(path))
    return h[-1] if h else None


def copy_for_version(files, out_dir, year):
    """Copy SolidWorks files to out_dir and down-save each COPY in place to `year`'s file version, parts first, assemblies last.
    The originals are never opened for writing, so the session is never re-pointed to the copies (LOG E-024).
    Assemblies must reference parts that are also in `files` (same relative layout); check with list_references().
    Returns [(copy, version after)]. Close the copies afterwards (close_docs_in)."""
    ver = FILE_VERSION[year]; sw = app()
    installed = TLB_MAJOR + 1992
    if not (installed - 2 <= year < installed):
        raise ValueError(f"SolidWorks {installed} can save back to {installed - 1} and {installed - 2} only, not {year}: send STEP instead")
    os.makedirs(out_dir, exist_ok=True)
    common = os.path.commonpath([os.path.abspath(f) for f in files]) if len(files) > 1 else os.path.dirname(os.path.abspath(files[0]))
    copies = []
    for f in files:
        dst = os.path.join(out_dir, os.path.relpath(os.path.abspath(f), common))
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(f, dst); copies.append(dst)
    copies.sort(key=lambda p: p.lower().endswith(".sldasm"))          # parts first
    res = []
    for c in copies:
        doc = _doc(c); ext = T(doc.Extension, "IModelDocExtension")
        ao = T(ext.GetAdvancedSaveAsOptions(0), "IAdvancedSaveAsOptions")
        ids, names, paths = ao.GetItemsNameAndPath()
        newp = [os.path.dirname(c) if p.startswith("<") else p for p in paths]   # '<Internal ...>' -> its own folder, else no file (E-024)
        bad = [p for p in newp if not os.path.abspath(p).lower().startswith(os.path.abspath(out_dir).lower())]
        if bad: raise RuntimeError(f"{c} references files outside {out_dir}: {bad} - copy them too, or ReplaceReferencedDocument first")
        ao.ModifyItemsNameAndPath(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_I4, list(ids)),
                                  VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, list(names)),
                                  VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, newp))
        ao.SaveAsPreviousVersion = ver
        ext.SaveAs3(c, 0, 1, None, ao, 0, 0)
        res.append((c, file_version(c, sw)))                          # ALWAYS verify: a wrong number is ignored silently
    return res


def list_references(asm_path):
    """paths of the documents an assembly references (as stored in the file)"""
    sw = app(); deps = sw.GetDocumentDependencies2(os.path.abspath(asm_path), False, True, False)
    return list(deps[1::2]) if deps else []


def close_docs_in(folder):
    """close every open document that lives in `folder` (copies this session made). Never touches anything else (LOG E-015)."""
    sw = app(); folder = os.path.abspath(folder).lower(); d = sw.GetFirstDocument(); names = []
    while d is not None:
        m = T(d, "IModelDoc2"); p = m.GetPathName()
        if p and os.path.abspath(p).lower().startswith(folder): names.append(m.GetTitle())
        d = m.GetNext()
    for n in names: sw.CloseDoc(n)
    return names


def screenshot(path, out_file, view="*Isometric"):
    """named view, zoom to fit, save an image (.jpg/.png/.bmp) of the model window"""
    doc = _doc(path); doc.ShowNamedView2(view, -1); doc.ViewZoomtofit2()
    r = doc.SaveAs3(os.path.abspath(out_file), 0, 1)
    return r[0] if isinstance(r, tuple) else r
