### E-023 new native hardware parts + placing components in the mount frame - WORKS
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: M4x20 hex bolt, M4 nyloc nut, M4 washer as native parts (globals for sizes), 24 instances placed on the 6 wing holes
- Call: `Part(sw, new_part(sw))` + `hexagon()` / `circle_dims()` on "top" + extrude + `link_feature`; `doc.SaveAs3(path, 0, 1)`; assembly `AddComponent5(path, 0, "", False, "", 0,0,0)` then `comp.Transform2 = mu.CreateTransform(arr(R.flatten() + (p_part_m @ R + t) + [1,0,0,0]))` with R,t from head_mount-1's Transform2; `FixComponent()`; old component removed with `Select4` + `DeleteSelection2(0)`; `ViewZoomTo2(box in metres)` for close-ups
- Symptom: none - all sketches status 3, volumes match the nominal sizes (bolt 370.1, nut 149.3, washer 39.3 mm3), 7 -> 30 components
- Class: WORKS (confirmed)
- Scope note: the pattern for any standard hardware; components are Fixed (no mates) - placement follows the mount only if the script is rerun after the wing variables change
