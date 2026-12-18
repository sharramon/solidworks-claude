### E-014 IModelDocExtension.GetPackAndGo - unusable from pywin32
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: Pack and Go the native assembly into master/
- Call: `T(doc.Extension, "IModelDocExtension").GetPackAndGo()`; also raw `InvokeTypes(207, 0, 2|3, ...)`
- Symptom: `'Parameter not optional.'` (method) / `'Invalid number of parameters.'` (property get)
- Class: BINDING (likely) - the type library declares no parameters but the server wants one
- Fix: avoided: copy files + `sw.ReplaceReferencedDocument(asm, old, new)` on the closed assembly, then open and check every `Component2.GetPathName()`. Worked for all 7 components.
- Scope note: open; might work through a VBA macro (`sw.RunMacro2`) if Pack and Go is really needed
