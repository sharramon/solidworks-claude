### E-002 InsertRefPlane - flip flag and return value
- Versions: seen on 2027
- Date / SW: 2026-12-16 / 2027
- Call: `FeatureManager.InsertRefPlane(8 | flip, d, ...)`
- Symptom: plane on the wrong side; return value is a RefPlane, not the Feature (cannot rename it)
- Class: GENERAL (confirmed)
- Fix: flip = 256; get the feature with `doc.FeatureByPositionReverse(0)`
- Scope note: always
