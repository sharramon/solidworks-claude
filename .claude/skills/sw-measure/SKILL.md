---
name: sw-measure
description: Measure a SolidWorks model in terms a person can model with - hole centre to hole centre, X/Y/Z size and position of features and sketches, wall thickness, clearance to a mating part or a scanned mesh - and report them as a short table. Use whenever reporting dimensions, checking a fit, answering "how big / how far / will it clear", or after an edit to show what changed.
---

# Measure what helps modelling

## Purpose
Measurements exist to support a decision or an edit: does it fit, where does the hole go, what changed. Numbers that a
person cannot find on the model or act on (volumes, raw box corners, odd mesh distances) waste the reader's time and hide
the one number that matters. Success = every number reported maps to a named feature, is rounded to what the data can
support, and answers the question that was asked.

Helper: `swmeasure.py` in this folder (imports `swlib` from `../solidworks-native`). Units mm, the PART frame
(the project's `CLAUDE.md` names its axes, e.g. "X left, Y up, Z forward"). Paths come from the caller.

## What to report (and what not)
Report what a person would put on a drawing, tied to NAMED features, rounded to 0.1 mm (design values follow the
`sw-design-rules` "Numbers"):
- **Holes**: diameter, centre position, and centre-to-centre distance between holes that belong together (a bolt pattern, a hole to its edge).
- **Feature / sketch size**: X, Y, Z size and where it sits (from..to along each axis).
- **Walls**: thickness at named spots (between two faces you can name).
- **Fit**: clearance to the mating part / scan at named spots, with the direction it was measured in.

Do not lead with volume, mass, raw bounding-box corners or "minimum mesh distance somewhere" - those are internal checks.
If one of them matters (e.g. print weight), say why in one line.

## Report format
```
Holes (head_mount, part frame, mm)
| # | kind | d | x | y | z | axis |
|---|---|---|---|---|---|---|
| 0 | hole | 4.5 | 52.0 | 70.0 | -43.6 | Y |
...
Centre to centre: #0-#1 87.2 (along Z), #0-#3 104.0 (along X)

Features
| feature | X size | Y size | Z size | X from..to | Y from..to | Z from..to |
...
```
Then one line per finding that matters ("rear wing holes 87.2 apart, the plate's are 87.0: 0.2 off").

## Recipes
- **Holes**: `hs = holes(P)` -> `hole_table(hs)`, `hole_distances(hs)` (parallel holes only, measured across the axis). Cylindrical faces;
  `kind` from `FaceInSurfaceSense` (False = hole). *unverified* - check the first result against one hole you can see.
- **Feature size**: `extent_row(name, feature_extent(P, name))` under `EXTENT_HEADER`. Union of the feature's face boxes: exact for flat/cylindrical, loose on splines. *unverified*
- **Sketch size**: `sketch_extent(P, "<name> sketch")` from its points (arcs can bulge past them). *unverified*
- **Overall size**: `body_extent(P)` (GetBodyBox, loose on splines - the STL can be ~4 mm smaller; LOG E-022).
- **Clearance to a mating part or scan**: export the part STL (`sw-export-share`), `read_stl`, undo the export shift (E-012: the export moves
  the part by -GetPartBox min; re-centre by symmetry if the box is loose), put every mesh in ONE frame with `component_transform(asm, "name-1")` +
  `to_frame`, then `ray_clearance(tris, origins, direction)`. Include the mating part - a first pass without it reports "nothing there". *verified* - Why: E-012, E-022
- **Exact interference in SolidWorks**: Tools > Evaluate > Interference Detection on the assembly (by hand) is the cross-check for the mesh method.
- **Scans**: a scanned mesh is only as good as the scan (e.g. ±2-4 mm): report clearances to it rounded to 0.5 mm and say so.

## After an edit
Report old -> new for what changed (the feature's size, the hole positions it moved), not a full re-measure of the part.
