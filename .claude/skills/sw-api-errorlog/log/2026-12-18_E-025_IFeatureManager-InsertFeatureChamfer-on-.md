### E-025 IFeatureManager.InsertFeatureChamfer on a cylinder edge + single-part down-save to 2026 - WORKS
- Versions: seen on 2027
- Date / SW: 2026-12-18 / 2027 (tlb 35)
- Intent: native printed head spacers (tube OD 7.8 / ID 4.3) with a 0.5 x 45 deg lead-in chamfer on the top outer edge; 2026 copies for a collaborator
- Call: `P.sel_at("EDGE", (3.9, L, 0))` (a point on the circular edge, mm) then `fm.InsertFeatureChamfer(4, 1, 0.5*MM, math.radians(45), 0, 0, 0, 0)` (Options 4 = TangentPropagation, ChamferType 1 = swChamferAngleDistance, from swconst.tlb). Feature found by name diff (`_snap`/`_new`). Its dims are D1 = distance (m), D2 = angle (rad): `"D1@<chamfer name>" = "SPACER_CHAMFER"`. Down-save: file-copy the part, OpenDoc6 the copy, GetAdvancedSaveAsOptions + ModifyItemsNameAndPath ('<...>' -> its folder) + SaveAsPreviousVersion = 19000, SaveAs3 in place, CloseDoc.
- Symptom: none - volumes match nominal (379.9 / 531.6 mm3), sketch status 3, no rebuild errors, VersionHistory -> 19000[2026/280]
- Class: WORKS (confirmed)
- Scope note: STL export of a part drawn on Top runs its axis along Y (SolidWorks Y-up), not Z
