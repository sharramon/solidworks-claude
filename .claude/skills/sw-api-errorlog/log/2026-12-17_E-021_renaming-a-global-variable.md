### E-021 renaming a global variable / feature - WORKS (verified pattern)
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: NUT_AF/NUT_H -> HEAD_AF/HEAD_H and "Nut traps" -> "Bolt head pockets" (bolts now go in from below)
- Call: `var("HEAD_AF", v)`; for each equation using the old name `eqm.SetEquation(i, text.replace(old, new))`; `EvaluateAll`; `eqm.Delete(old global index)`; `feature.Name = new` for the feature and its sketch
- Symptom: none - rebuild clean, volume unchanged by the rename
- Class: WORKS (confirmed) - renaming a feature also rewrites the "D#@<name>" equations that point at it automatically
- Fix: use this pattern; check no equation still contains the old name before deleting the old global
- Scope note: any rename of design variables or features
