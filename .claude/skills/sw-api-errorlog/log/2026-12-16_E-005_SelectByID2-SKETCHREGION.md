### E-005 SelectByID2 SKETCHREGION
- Versions: seen on 2027
- Symptom: selection returns False
- Class: GENERAL (likely)
- Fix: `ISketch.GetSketchRegions()` + `region.Select2(False, selectData)` with Mark 4 (swlib.select_region)
