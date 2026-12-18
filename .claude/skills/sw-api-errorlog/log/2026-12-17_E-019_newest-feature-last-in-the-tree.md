### E-019 "newest feature = last in the tree" - wrong under rollback, renamed the WRONG feature
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027 (tlb 35)
- Intent: insert "Deck fill" right after "Deck plate" (rollback bar moved before "Deck ribs long sketch")
- Call: swlib `end_sketch()` -> `doc.FeatureByPositionReverse(0)` then `.Name = "Deck fill sketch"`
- Symptom: the next equation "D1@Deck fill sketch" was refused. Diagnosis showed the new sketch still named "Sketch1" (tree position 43) and the LAST feature of the tree, the "Nut traps" cut (133), renamed to "Deck fill sketch". Silent: the rename itself reported nothing.
- Class: HALLUCINATION (confirmed) - helper assumption written for building top-down (always appending) and carried into editing without re-checking; E-002's fix (FeatureByPositionReverse) has the same assumption
- Why: FeatureByPositionReverse(0) is the last feature in the tree, not the most recently created one. With the rollback bar moved up, new features are inserted above the bar.
- Fix: identify a new feature by diffing the set of feature names before/after the operation (swlib `_snap()` / `_new()`), used by end_sketch and offset_plane. Recovery: closed the unsaved documents (opened by this session) and reran from the saved file.
- Scope note: any helper that names "the newest" feature while the rollback bar is not at the end
