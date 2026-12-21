# SolidWorks API recipes: "to do X, do it this way"

Each recipe is the way that WORKS here. `Why:` points to the failure(s) in `../sw-api-errorlog/log/` that taught it (legacy E-nnn or an entry file name);
read those only if you need the story. Helpers are in `swlib.py`. Units: the API takes metres, swlib helpers take mm.
Status: **verified** = has run successfully in this project; **unverified** = written but not yet run (log it when it is).

When a call fails: search this file, `../sw-api-errorlog/log/` and `../sw-version-compat/versions/<installed year>.md` for the method name and the symptom FIRST (a quick grep), apply the known fix
if there is one, and only then diagnose from scratch (see the sw-api-errorlog skill). Whatever you learn ends up here.

## Connect and open
- **Talk to SolidWorks**: `sw = app()` (early-bound via the installed type library). Wrap every object you call into with
  `T(obj, "IModelDoc2")` / `"IFeature"` / ... Late-bound objects mix up properties and methods. *verified* - Why: E-001
- **Out-parameters**: pass plain `0` for each [out] int and unpack the tuple: `r = sw.OpenDoc6(path, 1, 1, "", 0, 0); doc = r[0]`.
  Same for `Save3`, `SaveAs3`, `ActivateDoc3`. Never `byref_int()`. Callouts take plain `None`. *verified* - Why: E-013, E-001
- **Open / attach to a part**: `P = attach(path)` (uses the open document if it is already open). *verified*
- **Close documents**: only the ones this session opened, by name: `sw.CloseDoc(name)`. Never `CloseAllDocuments`. *verified* - Why: E-015

## Look before you change
- **Feature tree**: `P.features()` (tree order, type, suppressed). **Globals and equations**: `P.equations()`. *verified* - Why: E-016
- **Health**: `P.rebuild()` then `P.rebuild_errors()` must be empty; `P.volume_cm3()` / `P.bbox()` for a before/after comparison only. *verified*
- **Enum values**: `enum("swEndConditions_e")` (swlib) reads the installed `swconst.tlb` (found via `install_dir()`); a partial name lists
  similar enums. Never from memory, and not from help.solidworks.com (its enum tables render with JavaScript; a fetch is empty).
  Known: rollback End=1, BeforeFeature=3, AfterFeature=4; delete Children=1, Absorbed=2; end ThroughNext=2, UpToNext=11. *verified* (the tlb method; the `enum()` wrapper is *unverified*) - Why: E-017
- **Method signatures**: `tlb_module_file()` is the generated Python module of the SolidWorks type library; grep it for `def <Method>(` to see
  arguments and in/out flags (`16396, 3` = byref VARIANT in/out). Check it before a first call. The online API help explains what arguments mean.

## Change a design value
- **Change a global variable**: `P.set_global("WALL_T", 4)` (uses `SetEquation` + `EvaluateAll` + rebuild; `Equation(i, s)` does not stick). *verified* - Why: E-007, E-016
- **Add a global / link a dimension**: `P.var("NAME", value)`; `P.equation('"D1@<sketch name>"', '"NAME"')`; feature depths `P.link_feature(name, '"NAME"')`.
  Add equations only AFTER the sketch/feature has its final name. *verified* - Why: E-007
- **Rename a global**: add the new one, `SetEquation` every equation that uses the old name, `EvaluateAll`, check none still uses it, then delete the old one. *verified* - Why: E-021
- **Rename a feature**: `feature.Name = new`; SolidWorks rewrites the `D#@<name>` equations itself. A sketch and a feature cannot share a name (the rename fails silently): sketches get " sketch" appended. *verified* - Why: E-004, E-021

## Edit the tree in place
- **Insert a feature at a point in the tree**: `P.rollback_before("<feature it must precede>")`, build, `P.rollback_end()`. *verified* - Why: E-016, E-017
- **Find the feature you just made**: diff the feature names before/after (`P._snap()` / `P._new()`), which the helpers do. Never `FeatureByPositionReverse(0)`: that is the last feature in the tree, an old one under rollback. After an edit, assert every pre-existing name still exists. *verified* - Why: E-019
- **Suppress (reversible)**: `P.suppress([...])`. *unverified* - log its first run.
- **Delete a feature**: `P.delete([...])` (Absorbed only, keeps children like a mirror), which also runs `clean_equations()` - SolidWorks leaves the deleted feature's equations behind as errors. Rebuild-check after each delete. *verified* - Why: E-018
- **Stage big edits**: run in stages with a rebuild-error check after each; before saving assert all original feature names still exist except the ones meant to go.

## Sketch
- **Draw, then dimension**: draw at the exact value first, then add dimensions and equations, so nothing jumps when they solve. `SetUserPreferenceToggle(10, False)` stops the dimension pop-up. *verified*
- **Dimension**: select entities with `Select4`, a plane with `SelectByID2`, then `AddDimension2(text point)` (swlib `dim`, `rect(L=, pos=)`, `circle_dims(D_expr=)`, `hexagon(AF_expr=)`). *verified*
- **Point or edge lying ON a plane**: cannot be dimensioned to it (returns None) - use a COINCIDENT / COLINEAR relation. swlib does this. *verified* - Why: E-006
- **Fit to scanned geometry**: Fixed relations on segments AND points (`P.fix_all()`), else the sketch stays under-defined (status 2). Fully defined = `GetConstrainedStatus` 3 (`P.end_dims()`). *verified* - Why: E-008
- **Outlines that should join**: overlap them slightly; touching with a tiny gap leaves a slit in the solid. *verified* - Why: E-009
- **Select a sketch region**: `ISketch.GetSketchRegions()` + `region.Select2(False, selData)` with mark 4 (`P.select_region`). `SelectByID2 "SKETCHREGION"` fails. *verified* - Why: E-005

## Features
- **Extrude / cut**: `P.extrude(...)` / `P.cut(...)`. Arg1 True = single direction, arg3 = reverse; a CUT runs AGAINST the sketch normal, so swlib flips it. *verified* - Why: E-003
- **Offset-from-surface end condition**: select the face with mark 1 and `OffsetReverse=True`. *verified* - Why: E-011
- **Reference plane**: `P.offset_plane(base, mm, name)`. `InsertRefPlane` flip flag = 256 and returns a RefPlane, not the Feature (helper finds the feature by name diff). *verified* - Why: E-002, E-019
- **Chamfer a round edge**: `P.sel_at("EDGE", point on the edge)`, `fm.InsertFeatureChamfer(4, 1, d_m, angle_rad, 0,0,0,0)`; its D1 = distance, D2 = angle. *verified* - Why: E-025
- **Loft / mirror**: `P.loft(...)`, `P.mirror(features, plane, name)`. *verified*
- **Feature order**: anything a cut must trim (e.g. a clearance cut around a mating part) goes BEFORE the cut in the tree.

## Assemblies
- **New standard hardware**: native part with sizes as globals (`hexagon`, `circle_dims`, extrude, `link_feature`), then `AddComponent5(path, 0, "", False, "", 0,0,0)`; place with `comp.Transform2 = mu.CreateTransform(arr(...))` using the reference component's `Transform2`; `FixComponent()`. *verified* - Why: E-023
- **Component placement**: `Component2.Transform2.ArrayData` gives R and t (metres); p_asm = p_part @ R + t. The part frame is NOT the assembly frame. *verified* - Why: E-022
- **Colour a component**: `Extension.CreateRenderMaterial(<coloured stock .p2m>)` + `AddEntity(comp)` + `AddDisplayStateSpecificRenderMaterial(rm, 2, None, id, id)`. `SetMaterialPropertyValues2` is stored but not drawn. *verified* - Why: E-010
- **Copy an assembly with its parts**: copy the files, then `sw.ReplaceReferencedDocument(asm, old, new)` on the closed assembly and check every `GetPathName()`. Pack and Go does not work from pywin32. *verified* - Why: E-014

## Export, share, measure, audit (in their own skills)
- **STL / STEP export, save for an older SolidWorks version, screenshots, zips for someone else**: `../sw-export-share/` (`swshare.py`).
- **Hole centres, feature sizes, wall thickness, clearance to a mating part**: `../sw-measure/` (`swmeasure.py`).
- **Audit a model before sharing (non-round values, under-defined sketches, default names, unused globals)**: `../sw-design-review/` (`swreview.py`).