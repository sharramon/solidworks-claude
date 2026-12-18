### E-012 STL export position
- Versions: seen on 2027
- Symptom: exported STL shifted relative to the model
- Class: GENERAL (confirmed)
- Why: STL export moves the part to positive space by -GetPartBox min; GetPartBox is loose on B-splines
- Fix: record the box min at export and shift back; or check fit in SolidWorks (interference detection)
