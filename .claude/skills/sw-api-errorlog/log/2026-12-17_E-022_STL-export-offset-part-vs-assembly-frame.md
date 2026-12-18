### E-022 STL export offset + part vs assembly frame - measuring clearance with the head
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: free space under the wing holes, with the robot head, from exported STLs (numpy ray cast)
- Symptom: (1) mount STL was 128.76 mm wide in X but GetPartBox said 137.6, so "STL + box min" is off by up to ~4.4 mm in X; (2) first pass said "nothing below" (inf) because the head was not included, and the mount PART frame is not the assembly frame
- Class: SPECIFIC (confirmed) for (1) - E-012 in practice (loose box on B-splines); HALLUCINATION (likely) for (2) - first ray pass assumed the part frame = assembly frame and forgot the head
- Fix: re-centre X by symmetry (the mount is mirror-symmetric) - Y/Z spans matched the box; read each component's placement with `Component2.Transform2.ArrayData` (p_asm = p_part @ R + t, t in metres); head_mount-1 / top_plate-1 sit at t = (0, 461.82, 24.2) mm, tilted 2.5 deg; the head component at identity.stl. Now `sw-measure/swmeasure.py` (read_stl, component_transform, ray_clearance).
- Scope note: any fit / clearance check against the head
