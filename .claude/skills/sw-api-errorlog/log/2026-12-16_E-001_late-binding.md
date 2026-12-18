### E-001 late binding - properties and methods mixed up
- Versions: seen on 2027
- Date / SW: 2026-12-16 / 2027 (tlb 35)
- Intent: any call on IModelDoc2 / IFeature etc.
- Call: `win32com.client.Dispatch("SldWorks.Application")` objects used directly
- Symptom: properties called as methods (and the other way round), wrong or missing results
- Class: BINDING (confirmed)
- Why: SolidWorks' IDispatch does not tell late-bound pywin32 which members are properties
- Fix: `gencache.EnsureModule(tlb)` + typed wrappers `T(obj, "IModelDoc2")` (swlib.T). Typed calls take plain `None` for callouts.
- Scope note: always, for every object
