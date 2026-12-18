### E-010 SetMaterialPropertyValues2 - colour not shown
- Versions: seen on 2027
- Symptom: the colour is stored but never drawn in the assembly
- Class: GENERAL (confirmed)
- Fix: `Extension.CreateRenderMaterial(stock .p2m)` + `rm.AddEntity(comp)` + `AddDisplayStateSpecificRenderMaterial(rm, 2, None, id, id)`; `rm.PrimaryColor` does not take - pick a coloured stock p2m
