### E-016 editing helpers written from memory, not yet run
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027
- Call: swlib `EditRollback(4, name)` (BeforeFeature) / `EditRollback(1, "")` (End), `SetEquationAndConfigurationOption(i, s, 0, None)`, `DeleteSelection2(1|2)`, `EditSuppress2`, `IsSuppressed2(1, None)`, `GetErrorCode2(None)`
- Class: UNVERIFIED (guess for the enum values)
- Fix: check against the type library / API help on first use, then update this entry
- 2026-12-17 checked against swconst.tlb BEFORE first use: two enum values were wrong -> E-017. Signatures were right.
- 2026-12-17 VERIFIED (WORKS) on head_mount.SLDPRT, after the E-017/E-018/E-019 fixes: `delete()` (DeleteSelection2(2), mirror kept), `clean_equations()` (eqm.Delete), `set_global()` (SetEquation property put + EvaluateAll), `rollback_before()` (EditRollback(3, sketch name)) + `rollback_end()` (EditRollback(1, "")), new sketch + `rect()` dims fully defined (status 3) while rolled back, `save()`. `ext.SetUserPreferenceToggle(5, 0, False)` hides planes for screenshots (marks the doc modified even after restoring).
- Read-only helpers features(), equations(), rebuild_errors(), volume_cm3() VERIFIED on head_mount_v4_native (92 features, 229 equations, 27 globals, 180.04 cm3)
