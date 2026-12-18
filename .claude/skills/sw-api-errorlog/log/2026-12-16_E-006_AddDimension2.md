### E-006 AddDimension2 - entity lying on the plane
- Versions: seen on 2027
- Symptom: `AddDimension2` returns None
- Class: GENERAL (confirmed)
- Why: zero distance to the plane cannot be dimensioned
- Fix: COINCIDENT / COLINEAR relation to the plane instead (swlib.rect / circle_dims do this)
