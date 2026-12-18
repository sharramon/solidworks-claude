### E-015 CloseAllDocuments - blocked
- Versions: seen on 2027
- Date / SW: 2026-12-17 / 2027
- Call: `sw.CloseAllDocuments(True)`
- Symptom: tool call denied by the auto-mode safety check
- Class: ENVIRONMENT (confirmed)
- Why: closes every document without saving - could discard the user's unsaved edits
- Fix: list `sw.GetDocuments()` and `CloseDoc(name)` only the documents this session opened and did not modify
- Scope note: always; never close the user's documents
