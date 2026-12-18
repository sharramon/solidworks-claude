---
name: sw-api-errorlog
description: Memory of what does NOT work when driving SolidWorks through its API, and why. Use (1) BEFORE calling a SolidWorks API method, enum or feature option that has no verified recipe in solidworks-native/RECIPES.md - grep its log/ folder for it; (2) AFTER any SolidWorks API call fails, errors, returns None/False, or builds the wrong shape - check past cases first, then diagnose and log it. Classifies each failure as general API behaviour, situation-specific, COM-binding quirk, environment, or AI hallucination.
---

# SolidWorks API error log

## Purpose
Claude does not remember earlier sessions, and it can misremember an API with full confidence. Each failure costs the
user time and can damage a model. This log is the memory that makes **no mistake happen twice**, and the evidence behind every
recipe, so that a future Claude (or a person) can judge whether a recipe still holds on their version and their model.
Success = when a failure recurs, the matching entry is found in seconds and its fix works, and every entry says why, not just what.

`log/` (this folder, one file per entry) is the memory of failures when Claude drives SolidWorks: the **why**.
`../solidworks-native/RECIPES.md` is the **how** that came out of them. Together they make the next attempt right the first time,
so every entry says **why** it failed and **whether it always fails or only in that situation**.

## Before an API call
If RECIPES.md has a verified recipe for the task, use it. Otherwise grep `log/` for the method / enum / feature name
(e.g. `FeatureCut4`, `EditRollback`, `GetPackAndGo`) and follow any Fix. For a call you have never seen work, check the real
signature instead of recalling it: grep the module at `swlib.tlb_module_file()` for `def <Method>(` (argument count, in/out flags).
Enum values: `swlib.enum("sw..._e")` reads the installed swconst.tlb - never from memory, and not from help.solidworks.com
(its enum tables render with JavaScript; a fetch returns an empty page). The online help is still useful for what arguments mean.

## After a failure: check past cases, diagnose, log, retry
0. **Have we seen this before?** Grep RECIPES.md, `log/` and `../sw-version-compat/versions/<year>.md` for the method name AND a key word of the symptom
   (e.g. `OpenDoc6`, `VARIANT`, `returns None`, `wrong side`, `silently`). If an entry matches, apply its fix and say which
   entry (its file name) you used. If that fix did not work this time, update the entry rather than writing a new one.

Do not retry blindly with tweaked arguments. If nothing matches, establish the cause first:
1. Exact symptom: exception text / HRESULT, or return value (None, False, error code), or "built but wrong shape" (expected vs measured).
2. Does the method exist with that signature in the type library? Are the enum values the real ones? If not -> HALLUCINATION.
3. Does the same call work in a minimal case (fresh part, simple sketch)? Yes -> SPECIFIC (model state, geometry, selection, order). No -> GENERAL or BINDING.
4. Does it work from VBA / with late binding / as a property instead of a method? Differs from Python only -> BINDING.

## Classes (pick one, say how sure)
- **GENERAL** - the API itself does not work this way, in any model (e.g. a cut runs against the sketch normal).
- **SPECIFIC** - the call is fine, but failed in this situation: geometry (coincident faces, zero thickness), selection marks, feature order, sketch not closed, rebuild state, a file open/locked.
- **BINDING** - pywin32 / COM bridge quirk: late vs early binding, out-params, VARIANT types, property-vs-method.
- **HALLUCINATION** - Claude used a method, argument, enum value or behaviour that does not exist or was misremembered, or ignored a known entry/recipe. Log these honestly; they are the most useful entries.
- **ENVIRONMENT** - SolidWorks version/licence, permissions, files in use, harness or user policy.
- **UNVERIFIED** - written from memory/docs but not yet run. Upgrade to WORKS or a failure class after first use.
- **WORKS** - a verified success of something that was unverified or tricky; recorded so the pattern is reused.

The list is open. If a failure fits none of these (or forcing it into one would hide the real cause), create a new class:
a short UPPERCASE name and a one-line definition, added here at the same time as it is used, and tell the user in one line.
Do not invent a new class for something an existing one covers.

Confidence: `confirmed` (reproduced or the fix proved it), `likely`, or `guess`.

## Entry format: one NEW FILE per entry
`log/YYYY-MM-DD_<Method>_<short-symptom>.md`, e.g. `log/2026-12-22_AddDimension2_returns-None.md`.
One file per entry means two people adding entries on different machines never edit the same file, so git merges never clash.
Entries up to 2026-12-18 carry a legacy number (E-001..E-025) that recipes cite as `Why: E-019`; new entries are cited by file name
(`Why: log/2026-12-22_AddDimension2_returns-None`). Do not renumber or rename existing entries.
```
### <Method or feature> - <one-line what went wrong>
- Versions: seen on <year>[, also <year>] | fixed in <year>
- Date: YYYY-MM-DD
- Intent: what shape/edit was being made
- Call: the exact call and arguments
- Symptom: exact error text or wrong result (numbers)
- Class: GENERAL | SPECIFIC | BINDING | HALLUCINATION | ENVIRONMENT | UNVERIFIED | WORKS | <new class>  (confidence)
- Why: the root cause, as far as known
- Fix: what works instead (code), or "open"
- Scope note: when it would / would not happen again (and on which versions)
```
Keep entries free of personal names and machine paths: say "a collaborator", "the project folder", "the scratch folder".

## Turn every solved failure into a recipe
Once a failure is solved, add or correct the recipe for that task in RECIPES.md (or, if only one version behaves this way, a line in `../sw-version-compat/versions/<year>.md`) - "to do X, do it this way", marked verified,
with `Why: <entry>` - and fix the helper in `swlib.py` (or the sibling skill's helper) when the mistake can be prevented there.
A successful first run of an unverified recipe flips it to verified. Tell the user in one line when an entry or recipe was added.

## Sharing back
New entries, recipes and version notes go back to the shared repo by pull request (see CONTRIBUTING.md at the repo root):
every user's failures make everyone's next attempt better.
