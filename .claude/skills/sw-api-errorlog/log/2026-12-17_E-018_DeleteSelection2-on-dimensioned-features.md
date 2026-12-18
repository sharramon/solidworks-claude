### E-018 DeleteSelection2 on dimensioned features - equations left dangling
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: delete the 6 wing gussets of head_mount.SLDPRT
- Call: `ext.DeleteSelection2(2)` (absorbed) on "Wing gusset 1a".."3b", then ForceRebuild3
- Symptom: delete returned True, volume 180.04 -> 177.64 cm3 as expected, but the "Equations" folder now reports error code 1
- Class: GENERAL (confirmed) - SolidWorks keeps "D1@<deleted feature>" equations and flags them; it does not remove them
- Why: equations are separate from the dimensions they drive
- Fix: after every delete, remove equations whose "D#@<name>" target no longer exists (swlib.Part.clean_equations), THEN rebuild-check. My script did the cleanup only at the end, so the stage check stopped it (ordering mistake, no damage, not saved)
- Scope note: every deletion of a feature/sketch that had linked dimensions
