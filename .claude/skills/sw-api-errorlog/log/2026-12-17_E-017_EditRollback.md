### E-017 EditRollback / DeleteSelection2 / extrude end codes - enum values recalled wrong
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: editing helpers for the gusset removal / deck fill (caught before the first run)
- Call: `fm.EditRollback(4, name)` meant as "before feature"; `ext.DeleteSelection2(1 | ...)` meant as "absorbed only"; swlib extrude docstring "2 = up to next"
- Symptom: none yet - found by reading swconst.tlb. Would have inserted features one step too late, and deleted every child feature (e.g. the mirror) along with the gussets.
- Class: HALLUCINATION (confirmed) - values written from memory
- Why: real values (swconst.tlb): swMoveRollbackBarTo_e End=1, PreviousPosition=2, BeforeFeature=3, AfterFeature=4. swDeleteSelectionOptions_e Children=1, Absorbed=2, Advanced=4. swEndConditions_e ThroughNext=2, UpToNext=11. swInConfigurationOpts_e ThisConfiguration=1, AllConfiguration=2.
- Fix: swlib corrected. Read enum values from the LOCAL constants library, not memory and not the web (help.solidworks.com renders enum tables with JavaScript; a fetch returns an empty shell):
  `pythoncom.LoadTypeLib(<install dir>\swconst.tlb)`, then for the enum's typeinfo `GetVarDesc(k).value` - now `swlib.enum("sw..._e")`.
- Scope note: any swconst enum - always look it up this way before first use
